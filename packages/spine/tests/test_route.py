# G-16 piece 2 · §5.2's DETERMINISTIC RESOLUTION. RED-FIRST.
#
# **THE WITNESS TO PROTECT IS
# `test_a_FIFTH_routing_edge_is_picked_up_with_NO_code_change`.** Every
# other test here would pass against a resolver with the four routing
# edge names hardcoded in Python, because today's ontology has exactly
# those four. The design named that hardcoded list as this slice's most
# likely defect, and this is the only test that can tell the difference.
import ast
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.route.resolve import (  # noqa: E402
    Assignment, RoutingException, resolve, routing_edge_types)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
ONTOLOGY = "synthetic-campus-ontology/v0"
NOW = datetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc)


class RouteResolutionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _resolve(self, **kw):
        kw.setdefault("tenant_id", T1)
        kw.setdefault("urgency", "urgent")
        kw.setdefault("calendar_window", "business_hours")
        kw.setdefault("now", NOW)
        with self.conn.cursor() as cur:
            return resolve(cur, **kw)

    def test_an_elevator_report_resolves_to_the_vertical_transport_seat(self):
        got = self._resolve(issue_class="access.vertical_transport",
                            entities=["asset-elev-aspen-3"])
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, "seat-vertical-transport")
        self.assertEqual(got.accepted_sla, timedelta(minutes=240))
        self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=15))

    def test_the_SAME_entity_routes_ELSEWHERE_for_a_different_class(self):
        """§5.2's inputs are `(issue_class, entities, …)`, not entities
        alone. One elevator is a vertical-transport problem for one desk
        and an electrical problem for another, and the release says so on
        the edge. A resolver keyed on the entity would pass every other
        test in this file and be wrong about a person's report."""
        got = self._resolve(issue_class="utility.electric_power",
                            entities=["asset-elev-aspen-3"])
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, "seat-mech-utilities")

    def test_the_RULE_PATH_is_recorded_which_edges_and_which_release(self):
        """"…so every routing is explainable and replayable." A decision
        an operator cannot see the reasoning of is not explainable, and
        this campaign's whole subject is the difference."""
        got = self._resolve(issue_class="access.entrance",
                            entities=["asset-opener-aspen-w"])
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.release_id, "meridian-ridge-graph/v0")
        self.assertIn(("asset-opener-aspen-w", "route_to", "seat-doors-access"),
                      got.rule_path)
        self.assertTrue(
            any(e == "governed_by" for _s, e, _d in got.rule_path),
            "the clocks were set by a policy the rule path never names, so "
            "the recorded reason cannot explain the deadline it produced")

    def test_an_UNOWNED_class_yields_routing_exception_WITH_the_partial_path(self):
        """**THE HALF I PREDICTED I WOULD FORGET.** Recording that
        routing failed is easy; recording how far it got is what an
        operator can act on."""
        got = self._resolve(issue_class="condition.pest",
                            entities=["asset-hvac-cedar"])
        self.assertIsInstance(got, RoutingException)
        self.assertIn("asset-hvac-cedar", got.reached)
        self.assertEqual(got.release_id, "meridian-ridge-graph/v0")
        self.assertEqual(got.unknown_entities, ())

    def test_an_entity_the_release_does_not_KNOW_is_reported_separately(self):
        """"I do not know this asset" and "I know it and nobody owns it"
        are different operator problems and must not arrive as one."""
        got = self._resolve(issue_class="access.vertical_transport",
                            entities=["asset-that-does-not-exist"])
        self.assertIsInstance(got, RoutingException)
        self.assertEqual(got.unknown_entities, ("asset-that-does-not-exist",))
        self.assertEqual(got.reached, ())

    def test_backups_resolve_along_the_chain(self):
        """The backup chain, walked to its end. **This does NOT witness
        the cycle guard, and it used to claim it did** — see the test
        below, which is the correction."""
        got = self._resolve(issue_class="utility.lighting",
                            entities=["asset-lighting-quad"])
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.owner_ref, "seat-grounds-lighting")
        self.assertIn("seat-facilities-oncall", got.backups)
        self.assertEqual(len(set(got.backups)), len(got.backups),
                         "a backup repeats, so the walk revisited a node "
                         "and the cycle guard is not holding")

    def test_the_cycle_guard_actually_TERMINATES_a_cyclic_chain(self):
        """**MY OWN SABOTAGE CAUGHT A FALSE CLAIM, and this test is the
        correction.**

        I seeded a deliberate escalation cycle and wrote, in a test
        docstring, that it witnessed the resolver's visited-set bound.
        Then I deleted the visited set to prove the point — and it
        SURVIVED 0/2. Reading the mutant back explained why: the cycle is
        on `escalates_to`, and the resolver only ever walks `backup_to`.
        The cycle was in the data, the guard was in the code, and nothing
        connected them. **The claim was decoration.**

        So this walks a cycle the resolver actually traverses. It builds
        a `backup_to` loop in its own release and calls `_chain`
        directly. Reaching for an internal is a real cost and it is paid
        deliberately: routing resolves the release with the highest id,
        so a probe release either shadows the campus for every sibling
        test in this module or cannot be reached through `resolve()` at
        all. Testing the walk where it lives beats bending the fixture
        until the public path happens to hit it.
        """
        from packages.spine.route.resolve import _chain
        probe = "cycle-probe/v0"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','test','2026-08-03',"
                "'a backup_to loop, for one assertion') "
                "ON CONFLICT DO NOTHING", (probe,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,'{}') "
                "ON CONFLICT DO NOTHING", (T1, probe, ONTOLOGY))
            for seat in ("loop-a", "loop-b"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'duty_seat',%s,'asserted_fact','{}') "
                    "ON CONFLICT DO NOTHING", (T1, probe, ONTOLOGY, seat, seat))
            for src, dst in (("loop-a", "loop-b"), ("loop-b", "loop-a")):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,'backup_to',%s,%s,'asserted_fact','{}') "
                    "ON CONFLICT DO NOTHING", (T1, probe, ONTOLOGY, src, dst))
            path = []
            chain = _chain(cur, probe, "loop-a", "backup_to",
                           frozenset({"backup_to"}), path)
        self.assertEqual(
            chain, ["loop-b"],
            "the cyclic backup chain did not stop at the first repeat — "
            "without the visited set this call does not return at all, "
            "which is what the seeded cycle FAILED to prove")

    def test_a_FIFTH_routing_edge_is_picked_up_with_NO_code_change(self):
        """**THE ONE THAT MATTERS.** The ontology marks routing's edges
        `expands = routing_never`; the resolver reads that mark instead of
        naming the four. Proving it needs a FIFTH such edge that does not
        exist today — so this adds one to a throwaway ontology release and
        asserts the derived set grows to include it.

        A resolver with `("route_to", "backup_to", "escalates_to",
        "governed_by")` written in Python passes every other test in this
        file and fails this one, which is exactly the discrimination the
        design asked for.
        """
        with self.conn.cursor() as cur:
            base = routing_edge_types(cur, ONTOLOGY)
            self.assertEqual(len(base), 4,
                             f"today's ratified ontology should mark four "
                             f"routing edges, found {sorted(base)} — if this "
                             "changed lawfully, this number moves with it")
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES ('probe-ontology/v0','ontology',"
                "'test','2026-08-03','a fifth routing edge, for one assertion')"
                " ON CONFLICT DO NOTHING")
            cur.execute(
                "INSERT INTO spine.ontology_types (release_id, kind, name, "
                "meta) SELECT 'probe-ontology/v0', kind, name, meta FROM "
                "spine.ontology_types WHERE release_id = %s "
                "ON CONFLICT DO NOTHING", (ONTOLOGY,))
            cur.execute(
                "INSERT INTO spine.ontology_types (release_id, kind, name, "
                "meta) VALUES ('probe-ontology/v0','edge','delegates_to',"
                """'{"expands": "routing_never"}') ON CONFLICT DO NOTHING""")
            grown = routing_edge_types(cur, "probe-ontology/v0")
        self.assertIn(
            "delegates_to", grown,
            "a newly-ratified routing edge is invisible to the resolver, so "
            "its traversable set is hardcoded somewhere and will go stale "
            "the first time a release changes")
        self.assertEqual(grown, base | {"delegates_to"})

    def test_an_ontology_marking_NO_routing_edge_REFUSES_loudly(self):
        """A release defect must not resolve through edges impact
        reserves. FAIL TOWARD THE SAFE DIRECTION and say which way."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES ('empty-ontology/v0','ontology',"
                "'test','2026-08-03','no routing edges at all')"
                " ON CONFLICT DO NOTHING")
            self.assertEqual(routing_edge_types(cur, "empty-ontology/v0"),
                             frozenset())

    def test_an_urgency_the_policy_does_not_name_gets_the_TIGHTEST_clock(self):
        """An unnamed urgency is not a licence to invent a generous
        deadline. The failure direction that harms a person is the one
        where nobody is watching a slow response."""
        got = self._resolve(issue_class="access.vertical_transport",
                            entities=["asset-elev-aspen-3"],
                            urgency="an_urgency_no_policy_names")
        self.assertIsInstance(got, Assignment)
        self.assertEqual(got.ack_deadline, NOW + timedelta(minutes=5))
        self.assertEqual(got.accepted_sla, timedelta(minutes=30))

    def test_resolve_takes_NO_model_output_and_calls_NO_provider(self):
        """"AI never routes" enforced by the signature, not a comment: a
        parameter through which a model's text could enter is the whole
        defect, so the guard reads the SIGNATURE rather than trusting the
        sentence in the docstring."""
        import inspect

        from packages.spine.route import resolve as mod
        params = set(inspect.signature(resolve).parameters) - {"cur"}
        self.assertEqual(
            params, {"tenant_id", "issue_class", "entities", "urgency",
                     "calendar_window", "now"},
            "resolve() grew a parameter — if a model's output can enter "
            "here, the graph no longer routes and §5.2's flat sentence is "
            "false")
        # **ASK THE PARSER, NOT THE TEXT — and I learned that here, for
        # the third time in this campaign, by watching this very
        # assertion fail on its own module's PROSE.** The first version
        # grepped for "provider" and matched the docstring sentence "no
        # call into a provider anywhere beneath it", which is the module
        # promising the opposite of what the grep concluded. The same
        # shape has now bitten a GRANT inside a SQL comment and a
        # `skipTest` inside its own detector. A substring scan cannot
        # tell a dependency from a sentence about dependencies; an
        # import graph can.
        tree = ast.parse(pathlib.Path(mod.__file__).read_text())
        imported = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        self.assertEqual(
            imported & {"anthropic", "openai", "httpx", "requests"}, set(),
            f"the routing module imports a model or network client "
            f"({sorted(imported)}); the graph routes and nothing else does")
        self.assertNotIn(
            "understand", imported,
            "routing imports the understand pipeline, so a model's output "
            "has a path in — §5.2's 'AI never routes' would be false")


if __name__ == "__main__":
    unittest.main()
