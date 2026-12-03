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

from packages.spine.route.apply import (  # noqa: E402
    override, route_card)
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

    def test_a_QUARANTINED_seat_behind_an_ASSERTED_edge_NEVER_OWNS(self):
        """**THE WITNESS THE DESIGN PROMISED AND I NEVER BUILT — and its
        absence is exactly why the eleventh re-creation shipped.**

        The design said, in writing: *"the behavioural witness inserts a
        `hypothesis` node that WOULD resolve an owner and proves routing
        returns `routing_exception`."* I built the privilege witness and
        the view witness and stopped. A door built this one and measured:

            visible through graph.nodes (the gate): 0
            RESOLVED OWNER: zz-conjectured-seat

        — the gate hiding the node while routing returned it as the
        owner, and `route_card` then SEALING it into an append-only
        table. A model's conjecture as the accountable owner of a real
        card, which is the precise thing §6.1 exists to forbid.

        The hole was that `graph.nodes` filtered the class and
        `graph.edges` did not, while routing reaches an owner THROUGH AN
        EDGE and never asks the destination what it is. Cured in `0033`
        at the VIEW — an edge whose endpoints are not both visible is not
        an edge routing sees — because `_first_owner`,
        `_answering_in_window`, `_chain` and `_one_hop` all had the
        identical hole and fixing one would have left three.
        """
        with self.conn.cursor() as cur:
            prov = '{"source_document":"witness","page":0,' \
                   '"ingestion_run":"w"}'
            for node_id, klass, ntype in (
                    ("zz-conjectured-seat", "hypothesis", "duty_seat"),
                    ("zz-witness-asset", "asserted_fact", "asset")):
                # `0036` requires a conjecture to carry its method and
                # confidence; an `asserted_fact` carries them in its
                # provenance instead.
                inference = (None, None, None) if klass == "asserted_fact" else (
                    "claude-haiku-4-5/20251001", 0.71,
                    "2027-01-01T00:00:00+00:00")
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, method_model, confidence, "
                    "expiry) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, "meridian-ridge-graph/v0", ONTOLOGY, node_id,
                     ntype, node_id, klass, prov, *inference))
            # The edge is ASSERTED. Only its destination is quarantined —
            # which is the shape that defeated the node-level gate.
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to','zz-witness-asset',"
                "'zz-conjectured-seat','asserted_fact',%s,"
                '\'{"issue_class": "access.entrance"}\') '
                "ON CONFLICT DO NOTHING",
                (T1, "meridian-ridge-graph/v0", ONTOLOGY, prov))

        got = self._resolve(issue_class="access.entrance",
                            entities=["zz-witness-asset"])
        self.assertIsInstance(
            got, RoutingException,
            f"a hypothesis-class seat was resolved as owner "
            f"({getattr(got, 'owner_ref', None)!r}) — a model's conjecture "
            "is about to be sealed as the accountable owner of a card")
        self.assertNotIn(
            "zz-conjectured-seat",
            [n for hop in got.partial_path for n in hop],
            "the quarantined seat is absent from the outcome but present "
            "in the recorded path, so the record still names it")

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



class RouteCalendarTest(unittest.TestCase):
    """§5.2's fourth input, which was accepted and ignored until now."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _resolve(self, window, **kw):
        with self.conn.cursor() as cur:
            return resolve(cur, tenant_id=T1, urgency="urgent",
                           calendar_window=window, now=NOW, **kw)

    def test_AFTER_HOURS_falls_past_a_dark_desk_to_the_on_call_seat(self):
        """At 2 a.m. the vertical-transport desk is closed. A routing
        decision that cheerfully assigns a closed desk is a card nobody
        picks up until morning — which is the whole reason §5.2 takes a
        calendar at all."""
        day = self._resolve("business_hours",
                            issue_class="access.vertical_transport",
                            entities=["asset-elev-aspen-3"])
        night = self._resolve("after_hours",
                              issue_class="access.vertical_transport",
                              entities=["asset-elev-aspen-3"])
        self.assertEqual(day.owner_ref, "seat-vertical-transport")
        self.assertEqual(night.owner_ref, "seat-facilities-oncall")
        self.assertNotEqual(
            day.owner_ref, night.owner_ref,
            "the calendar changes nothing, so the parameter is decoration "
            "again and this test is measuring its own fixture")

    def test_the_fall_to_an_open_desk_is_RECORDED_in_the_rule_path(self):
        """An operator seeing `seat-facilities-oncall` on an elevator
        card must be able to see WHY it was not the lift desk."""
        night = self._resolve("after_hours",
                              issue_class="access.vertical_transport",
                              entities=["asset-elev-aspen-3"])
        hops = [(s, e, d) for s, e, d in night.rule_path if e == "backup_to"]
        self.assertTrue(
            hops, "the owner changed because of the calendar and the rule "
                  "path does not say so — the decision is unexplainable")

    def test_an_UNSCHEDULED_seat_answers_in_EVERY_window(self):
        """The release semantic, asserted rather than left in a comment:
        silence means no restriction, not never-on-duty. The doors desk
        backs up to `seat-access-coordinator`, which carries no
        `scheduled_at` at all."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM graph.edges WHERE release_id = "
                "'meridian-ridge-graph/v0' AND src_node = "
                "'seat-access-coordinator' AND edge_type = 'scheduled_at'")
            self.assertEqual(cur.fetchone()[0], 0,
                             "the coordinator gained a rota, so this test no "
                             "longer measures the unscheduled case")
        night = self._resolve("after_hours", issue_class="access.entrance",
                              entities=["asset-opener-aspen-w"])
        self.assertEqual(night.owner_ref, "seat-access-coordinator")


class RouteSealAndStateTest(unittest.TestCase):
    """§5.2's seals and the statespec it must drive rather than copy."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _triaged_card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s, 'triaged') RETURNING card_id", (T1,))
            return str(cur.fetchone()[0])

    def _card(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, resolve, protect FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, card_id))
            return cur.fetchone()

    def _events(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT literal, payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "ORDER BY created_at", (T1, card_id))
            return cur.fetchall()

    def _elevate(self, card_id):
        """One ELEVATED report on the card. Everything else about the
        card stays as `_triaged_card` made it, so elevation is the only
        discriminator between these witnesses and their siblings."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, shield_level, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'unverified', 'elevated', "
                "'a matter under shield', '{}', 'normal')", (T1, card_id))

    def _implicated_refs(self, card_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT implicated_refs FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T1, card_id))
            return cur.fetchone()[0]

    def test_an_ELEVATED_card_is_never_HANDED_to_its_resolved_chain(self):
        """**W6-3's existence-scoping, the routing half (0038).**

        The resolved chain — owner + backups, the seats that would have
        RECEIVED the card — is the presumptive implicated chain of an
        elevated report. Handing the card to that chain is the maximal
        existence leak: the implicated person learns "a report about me
        exists" from the very console that promised care. So the machine
        refuses, seals the reason WITH the scope and the scope's basis
        (presumed, never confirmed), records the scope on the card for
        the queue's read-time predicate, and leaves placement to a named
        human — whose §5.2 override this gate deliberately cannot bind."""
        card = self._triaged_card()
        self._elevate(card)
        out = route_card(self.conn, tenant_id=T1, card_id=card,
                         issue_class="access.entrance",
                         entities=["asset-opener-aspen-w"], urgency="urgent",
                         calendar_window="business_hours", now=NOW)
        self.assertIsInstance(out, RoutingException,
                              "an elevated card was HANDED to its own "
                              "presumptive implicated chain")
        self.assertIn("presumptively implicated", out.reason)
        self.assertEqual(out.partial_path, (),
                         "the refusal's return value walks the chain hop "
                         "by hop — the scope belongs in the sealed record, "
                         "once, not in a return value")
        self.assertEqual(self._card(card)[0], "routing_exception")
        lit, payload = self._events(card)[0]
        self.assertEqual(lit, "route.exception")
        self.assertIn("seat-doors-access", payload["implicated_scope"],
                      "the seat that would have received the card is not "
                      "in the sealed scope — the scoping protects nobody")
        self.assertEqual(payload["implicated_scope_basis"],
                         "presumed_from_resolved_chain",
                         "the scope is sealed as a FACT — presumed shown "
                         "as confirmed, in the record that cannot be "
                         "repaired")
        refs = self._implicated_refs(card)
        self.assertEqual(sorted(refs), payload["implicated_scope"],
                         "the card's recorded scope and the sealed scope "
                         "disagree — the queue will enforce one story and "
                         "the audit will read another")

    def test_a_DEFAULT_card_on_the_same_graph_still_ROUTES_with_no_scope(self):
        """The two-sided half: elevation is the discriminator, and a
        card carrying an ordinary report keeps the ordinary outcome. A
        gate that refused every card would pass the witness above."""
        card = self._triaged_card()
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, shield_level, "
                "content_text, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'unverified', 'default', "
                "'an ordinary matter', '{}', 'normal')", (T1, card))
        out = route_card(self.conn, tenant_id=T1, card_id=card,
                         issue_class="access.entrance",
                         entities=["asset-opener-aspen-w"], urgency="urgent",
                         calendar_window="business_hours", now=NOW)
        self.assertIsInstance(out, Assignment)
        self.assertIsNone(self._implicated_refs(card),
                          "a scope was recorded on a card nothing shields")

    def test_an_ELEVATED_card_with_NO_owner_is_a_PLAIN_exception(self):
        """The derivation rule's boundary: only seats that would have
        RECEIVED the card are scoped. No owner resolved means no chain
        would have received it — the refusal is the ordinary one, with
        no scope invented for it."""
        card = self._triaged_card()
        self._elevate(card)
        out = route_card(self.conn, tenant_id=T1, card_id=card,
                         issue_class="condition.pest",
                         entities=["asset-hvac-cedar"], urgency="normal",
                         calendar_window="business_hours", now=NOW)
        self.assertIsInstance(out, RoutingException)
        self.assertNotIn("presumptively implicated", out.reason)
        _lit, payload = self._events(card)[0]
        self.assertNotIn("implicated_scope", payload)
        self.assertIsNone(self._implicated_refs(card))

    def test_a_resolved_route_moves_the_card_AND_seals_its_reason(self):
        card = self._triaged_card()
        out = route_card(self.conn, tenant_id=T1, card_id=card,
                         issue_class="access.entrance",
                         entities=["asset-opener-aspen-w"], urgency="urgent",
                         calendar_window="business_hours", now=NOW)
        self.assertIsInstance(out, Assignment)
        self.assertEqual(self._card(card),
                         ("active", "owner_assigned", "impact_assessing"))
        events = self._events(card)
        self.assertEqual([lit for lit, _ in events], ["route.resolved"])
        payload = events[0][1]
        self.assertEqual(payload["owner_ref"], "seat-doors-access")
        self.assertTrue(payload["rule_path"],
                        "the rule path was returned to the caller and not "
                        "SEALED — a reason that lives only in a return value "
                        "explains nothing to whoever reads the record later")

    def test_a_SUCCESSFUL_route_seals_the_entity_it_COULD_NOT_SEE(self):
        """**THE SEALED SUCCESS RECORD CLAIMED A COMPLETENESS IT DID NOT
        HAVE**, and a property suite found it by asking an honest
        question about calendars.

        `_partition_known` splits the named entities into what the
        release contains and what it does not, before routing. The
        refusal branch always sealed both halves. The success branch
        sealed NEITHER — so a report naming one owned asset and one the
        release has never heard of routed cleanly, moved the card, and
        sealed a record saying nothing about the second. In a table that
        forbids repair.

        The card then looks fully handled to everyone downstream, and
        the person who reported the invisible asset is the one who
        pays. *Presumed* is not *confirmed*: "this was routed" and "the
        part of this we could see was routed" are different sentences,
        and only one of them was true."""
        card = self._triaged_card()
        out = route_card(self.conn, tenant_id=T1, card_id=card,
                         issue_class="access.entrance",
                         entities=["asset-opener-aspen-w",
                                   "asset-nothing-here-knows-this"],
                         urgency="urgent", calendar_window="business_hours",
                         now=NOW)
        self.assertIsInstance(out, Assignment)
        payload = self._events(card)[0][1]
        self.assertIn("asset-nothing-here-knows-this",
                      payload["unknown_entities"],
                      "the routing succeeded and the sealed record does not "
                      "say that one of the named entities was never found")
        self.assertIn("asset-opener-aspen-w", payload["reached"])
        self.assertNotIn("asset-nothing-here-knows-this", payload["reached"],
                         "an entity the release does not contain was sealed "
                         "as REACHED")

    def test_an_unresolvable_route_seals_route_exception_with_its_path(self):
        card = self._triaged_card()
        out = route_card(self.conn, tenant_id=T1, card_id=card,
                         issue_class="condition.pest",
                         entities=["asset-hvac-cedar"], urgency="normal",
                         calendar_window="business_hours", now=NOW)
        self.assertIsInstance(out, RoutingException)
        self.assertEqual(self._card(card)[0], "routing_exception")
        lit, payload = self._events(card)[0]
        self.assertEqual(lit, "route.exception")
        self.assertIn("asset-hvac-cedar", payload["reached"])

    def test_atomicity_holds_in_the_OTHER_statement_order_too(self):
        """**THE SECOND LEG, and the test above is blind without it.**

        `test_the_card_MOVE_and_its_EVENT_are_atomic` fails the CAS and
        checks no event was staged — but the code RAISES before it ever
        reaches the INSERT, so that path never needed a transaction at
        all. I proved it by deleting `conn.transaction()`: the mutant
        SURVIVED 0/2. *A single-leg atomicity witness is blind in one
        statement order* was already a standing lesson here and I wrote
        the blind version anyway.

        (2026-09-25, the deletion batch: that first leg is no longer
        above. Its no-event assertion was folded into
        `test_console_holds.Holds.test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED`
        on INV-4541's ledger; this leg stays, the only witness of σ 043.)

        This is the order the transaction actually protects: the card
        moves, then the INSERT fails. `spine.event_literals` is a CLOSED
        vocabulary with an FK, so a literal outside it makes the second
        statement fail for real — no mocking of the database, just an
        illegal literal meeting the constraint that exists to refuse it.
        The card must be back in `triaged`.
        """
        from unittest import mock

        card = self._triaged_card()
        with mock.patch("packages.spine.route.apply._literal",
                        return_value="route.not_a_ratified_literal"):
            with self.assertRaises(psycopg.errors.ForeignKeyViolation):
                route_card(self.conn, tenant_id=T1, card_id=card,
                           issue_class="access.entrance",
                           entities=["asset-opener-aspen-w"],
                           urgency="urgent",
                           calendar_window="business_hours", now=NOW)
        self.assertEqual(
            self._card(card)[0], "triaged",
            "the event INSERT failed and the card STAYED MOVED — an "
            "unexplained state change in an append-only system, which "
            "§5.7 calls worse than neither half happening")
        self.assertEqual(self._events(card), [],
                         "an event survived a rolled-back move")

    def test_the_target_state_comes_FROM_the_statespec_not_from_this_code(self):
        """The state machine is law and already explorer-proven. If the
        SQL carried its own copy, the two could disagree — and the copy
        that moves real cards would win while the proven one became
        decoration."""
        from packages.spine.route.apply import _guard_and_effect
        after = _guard_and_effect("routing_success", "triaged")
        card = self._triaged_card()
        route_card(self.conn, tenant_id=T1, card_id=card,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW)
        self.assertEqual(
            self._card(card),
            (after.base.value, after.resolve.value, after.protect.value),
            "the card landed somewhere the statespec did not say it would")

    def test_the_statespec_REFUSES_routing_from_a_state_it_does_not_rule(self):
        from packages.spine.route.apply import _guard_and_effect
        with self.assertRaises(ValueError):
            _guard_and_effect("routing_success", "received")

    def test_the_ENGINE_refuses_WHOLE_an_effect_it_cannot_write(self):
        """R-1 (door 4471 A3), failure mode E4, written before the engine
        was widened. The engine writes the card's scalar axes and appends
        owed slots; an effect that moves the escalation axis (its waiting
        task is `escalation.py`'s) or an existing slot's status (0003's
        `discharge_is_sealed` needs a reason and a name) cannot be written
        here, and half of it would be a seal with no move. RED on the base:
        the default-axes fiction admitted `stale_escalate`, wrote the
        fiction's `none` over the card's real resolve and protect, staged
        `report.stale_escalated`, and never raised the axis it names."""
        from packages.spine.route.apply import commit_action
        card = self._triaged_card()
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base = 'active', "
                        "resolve = 'owner_assigned', protect = 'guiding' "
                        "WHERE tenant_id = %s AND card_id = %s", (T1, card))
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, "
                        "audience_idx) VALUES (%s, %s, 0)", (T1, card))

        def world():
            with self.conn.cursor() as cur:
                cur.execute("SELECT c.base, c.resolve, c.protect, "
                            "c.stale_pending, a.status FROM spine.cards c "
                            "JOIN spine.audiences a ON a.tenant_id = "
                            "c.tenant_id AND a.card_id = c.card_id "
                            "WHERE c.tenant_id = %s AND c.card_id = %s",
                            (T1, card))
                return cur.fetchone(), self._events(card)

        before = world()
        self.assertEqual(before, (("active", "owner_assigned", "guiding",
                                   False, "unserved"), []))
        for action in ("stale_escalate", "discharge_audience_0"):
            with self.subTest(action=action):
                with self.assertRaises(ValueError):
                    commit_action(self.conn, T1, card, action,
                                  {"_actor": {"type": "system_job",
                                              "ref": "r1.witness"}},
                                  expect_base="active")
                self.assertEqual(world(), before,
                                 f"{action} was half-applied: the card or "
                                 "its seals moved without the axis it names")

    def test_a_human_OVERRIDE_records_its_reason_and_a_named_actor(self):
        card = self._triaged_card()
        route_card(self.conn, tenant_id=T1, card_id=card,
                   issue_class="condition.pest",
                   entities=["asset-hvac-cedar"], urgency="normal",
                   calendar_window="business_hours", now=NOW)
        override(self.conn, tenant_id=T1, card_id=card,
                 owner_ref="seat-mech-utilities",
                 actor_ref="operator:r.okafor@example.edu",
                 reason="HVAC pest ingress is mechanical here; assigning by "
                        "hand until the release carries the edge")
        self.assertEqual(self._card(card),
                         ("active", "owner_assigned", "impact_assessing"))
        lit, payload = self._events(card)[-1]
        self.assertEqual(lit, "route.resolved")
        self.assertEqual(payload["_actor"]["type"], "human",
                         "an operator's decision is sealed as a system job, "
                         "so the record cannot tell who actually decided")
        self.assertIn("mechanical", payload["override_reason"])

    def test_an_override_with_NO_reason_is_REFUSED(self):
        """"Override recorded with reason" is not "a reason may be
        supplied". A field that may be empty teaches every caller it is
        optional."""
        card = self._triaged_card()
        route_card(self.conn, tenant_id=T1, card_id=card,
                   issue_class="condition.pest",
                   entities=["asset-hvac-cedar"], urgency="normal",
                   calendar_window="business_hours", now=NOW)
        for bad in ("", "   "):
            with self.subTest(reason=bad), self.assertRaises(ValueError):
                override(self.conn, tenant_id=T1, card_id=card,
                         owner_ref="seat-mech-utilities",
                         actor_ref="operator:r.okafor@example.edu",
                         reason=bad)
        with self.assertRaises(ValueError):
            override(self.conn, tenant_id=T1, card_id=card,
                     owner_ref="seat-mech-utilities", actor_ref="",
                     reason="a real reason but nobody named")
        self.assertEqual(self._card(card)[0], "routing_exception",
                         "a refused override moved the card anyway")

    def test_the_literal_is_READ_from_the_statespec_not_chosen_here(self):
        """`manual_route` seals `route.resolved` — not a `route.overridden`
        I would have invented. The model already said so, and
        `event_literals` is a CLOSED vocabulary that would have refused my
        invention at the database."""
        from packages.spine.route.apply import _literal
        self.assertEqual(_literal("manual_route"), "route.resolved")
        self.assertEqual(_literal("routing_exception"), "route.exception")

    # ── F-010 (A) · THE ROUTING SEAL CARRIES WHAT IT ROUTED ON ───────────
    def test_ALL_THREE_branches_SEAL_the_leaf_and_the_run_OVERRIDE_NEITHER(
            self):
        """**F-010 (A), the founder's ruling of 2026-09-02: routing seals
        the leaf.** All THREE of this act's sealing branches carry it,
        because the leaf is a fact of the ROUTING ACT and not of its
        outcome: a card that excepted was still routed on a leaf, and a
        record that forgets which one cannot be repaired.

        The run reference rides beside it (his ruling 22 the same day —
        *"the routing seal also carries the run's reference so a backfill
        is provable"*), and the two absences below are as load-bearing as
        the presences: `override` seals NEITHER, because an operator
        naming an OWNER has not named a CLASS; and a caller that carries
        no run seals a NULL rather than a guess, the discipline
        `ai_runs.provider` already has."""
        run = "3f6c1e28-0000-4000-8000-0000000000aa"

        # (1) the Assignment branch → route.resolved
        won = self._triaged_card()
        out = route_card(self.conn, tenant_id=T1, card_id=won,
                         issue_class="access.entrance",
                         entities=["asset-opener-aspen-w"], urgency="urgent",
                         calendar_window="business_hours", now=NOW,
                         issue_class_run=run)
        self.assertIsInstance(out, Assignment)
        lit, payload = self._events(won)[0]
        self.assertEqual(lit, "route.resolved")
        self.assertEqual(payload["issue_class"], "access.entrance")
        self.assertEqual(payload["issue_class_run"], run)

        # (2) the ELEVATED refusal branch → route.exception
        shielded = self._triaged_card()
        self._elevate(shielded)
        route_card(self.conn, tenant_id=T1, card_id=shielded,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW,
                   issue_class_run=run)
        lit, payload = self._events(shielded)[0]
        self.assertEqual(lit, "route.exception")
        self.assertEqual(payload["issue_class"], "access.entrance",
                         "the elevated refusal forgot the leaf it refused "
                         "ON — the card was still routed on one")
        self.assertEqual(payload["issue_class_run"], run)

        # (3) the unresolved branch → route.exception
        lost = self._triaged_card()
        out = route_card(self.conn, tenant_id=T1, card_id=lost,
                         issue_class="condition.security_hardware",
                         entities=["asset-opener-aspen-w"], urgency="urgent",
                         calendar_window="business_hours", now=NOW,
                         issue_class_run=run)
        self.assertIsInstance(out, RoutingException)
        lit, payload = self._events(lost)[0]
        self.assertEqual(lit, "route.exception")
        self.assertEqual(payload["issue_class"],
                         "condition.security_hardware")
        self.assertEqual(payload["issue_class_run"], run)

        # (4) §5.2's OVERRIDE seals NEITHER — and it seals the SAME
        #     literal a success does, which is why every reader of these
        #     payloads must select on the KEY and never on the literal.
        override(self.conn, tenant_id=T1, card_id=lost,
                 owner_ref="seat-locksmith-day", actor_ref="dean-rivera",
                 reason="placed by hand after the machine excepted")
        lit, payload = self._events(lost)[-1]
        self.assertEqual(lit, "route.resolved")
        self.assertNotIn("issue_class", payload,
                         "an operator naming an OWNER sealed an issue "
                         "CLASS the human never gave")
        self.assertNotIn("issue_class_run", payload)

        # (5) THE LEGACY SHAPE: no run named → a NULL, never a guess.
        #     `worker.py::_route_ratified` routes on a leaf a NAMED HUMAN
        #     ratified; there is no run to name and the record says so.
        plain = self._triaged_card()
        route_card(self.conn, tenant_id=T1, card_id=plain,
                   issue_class="access.entrance",
                   entities=["asset-opener-aspen-w"], urgency="urgent",
                   calendar_window="business_hours", now=NOW)
        lit, payload = self._events(plain)[0]
        self.assertIn("issue_class_run", payload,
                      "the key must be PRESENT and null — an absent key "
                      "cannot be told from a pre-arc seal")
        self.assertIsNone(payload["issue_class_run"])
        self.assertEqual(payload["issue_class"], "access.entrance",
                         "the leaf is sealed whoever chose it")

    def test_route_card_catches_up_already_acknowledged_assignment(self):
        """`routing_success` opens the resolve track at `acknowledged` when
        the card already carries an acknowledged assignment from a pre-track
        state, and leaves an unacknowledged card at `owner_assigned`."""
        from packages.spine.assign.store import acknowledge, assign_card

        seat = "seat-route-ack-day"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt('meridian-sandbox', gen_salt('bf'))) "
                "ON CONFLICT DO NOTHING", (T1, seat, seat))

        acked = self._triaged_card()
        aid = assign_card(self.conn, tenant_id=T1, card_id=acked,
                          assignee_ref=seat, assigned_by="dispatch.rivera",
                          ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        acknowledge(self.conn, tenant_id=T1, card_id=acked,
                    assignment_id=aid, now=NOW + timedelta(minutes=4))
        out = route_card(self.conn, tenant_id=T1, card_id=acked,
                         issue_class="access.entrance",
                         entities=["asset-opener-aspen-w"], urgency="urgent",
                         calendar_window="business_hours",
                         now=NOW + timedelta(minutes=5))
        self.assertIsInstance(out, Assignment)
        self.assertEqual(self._card(acked),
                         ("active", "acknowledged", "impact_assessing"))

        unacked = self._triaged_card()
        assign_card(self.conn, tenant_id=T1, card_id=unacked,
                    assignee_ref=seat, assigned_by="dispatch.rivera",
                    ack_deadline=NOW + timedelta(minutes=30), now=NOW)
        out = route_card(self.conn, tenant_id=T1, card_id=unacked,
                         issue_class="access.entrance",
                         entities=["asset-opener-aspen-w"], urgency="urgent",
                         calendar_window="business_hours",
                         now=NOW + timedelta(minutes=5))
        self.assertIsInstance(out, Assignment)
        self.assertEqual(self._card(unacked),
                         ("active", "owner_assigned", "impact_assessing"))


if __name__ == "__main__":
    unittest.main()
