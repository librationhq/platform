# G-16 piece 1 · THE GRAPH RELEASE AND ITS CLASS GATE. RED-FIRST.
#
# **THE WITNESS TO PROTECT IS
# `test_the_class_gate_is_a_PRIVILEGE_not_a_filter`.** Every other test
# here would pass against a system whose quarantine is a `WHERE` clause,
# because a view that returns no `hypothesis` rows looks identical
# whether the reader *cannot* reach them or merely *did not this time*.
# §6.1 does not say routing should not read the hypothesis namespace; it
# says routing is **structurally unable to** — and only the privilege
# system can answer that question.
#
# G-15's fifth door already charged this campaign for the difference: a
# reader that HAD to hold `content_text` had one query that walked around
# the view's CASE. The lesson is written into the design and into the
# migration header, and this file is where it is enforced.
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
ONTOLOGY = "synthetic-campus-ontology/v0"
#: **A FIXTURE RELEASE OF ITS OWN.** This file used to build
#: `meridian-ridge-graph/v0` — and then `0032` seeded a release by that
#: exact name, so the fixture's INSERT would have collided on the primary
#: key. The apply harness could not see it (it applies migrations, it does
#: not run tests) and the migration lint could not either. A test that
#: builds its own world must NAME that world distinctly, or it is one
#: seed away from fighting production data for an identifier.
RELEASE = "test-graph-fixture/v0"
#: The release `0032` actually ships, asserted below rather than assumed.
SEEDED = "meridian-ridge-graph/v0"
OWNER_ROLE = "spine_graph_owner"
READER_ROLE = "spine_routing_reader"

#: §6.1's quarantined namespace. Named once, here, so a test that means
#: "the class that must be unreachable" says so rather than repeating a
#: string literal a rename could silently strand.
QUARANTINED = "hypothesis"


class GraphReleaseTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (G-16)', "
                "'2026-08-03', 'the synthetic campus, piece 1')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
                (T1, RELEASE, ONTOLOGY,
                 '{"source": "synthetic fixture", "ingestion_run": "g16-p1"}'))
            for node_id, node_type, label, klass in (
                    ("campus-main", "campus", "Meridian Ridge", "asserted_fact"),
                    ("zone-north", "site_zone", "North Zone", "asserted_fact"),
                    ("zone-guess", "site_zone", "A Zone The Model Inferred",
                     QUARANTINED)):
                # **A CONJECTURE MUST SAY HOW IT WAS PRODUCED.** `0036`
                # requires `method_model` and `confidence` on every
                # non-`asserted_fact` row, because §6.1 promises a
                # hypothesis can be "compared, challenged, and disproven
                # as a first-class claim" and none of that is possible
                # without them. This fixture used to insert a quarantined
                # node with neither, and the new CHECK refused it — the
                # law catching a test rather than the other way round.
                inference = (None, None, None) if klass == "asserted_fact" else (
                    "claude-haiku-4-5/20251001", 0.62,
                    "2027-01-01T00:00:00+00:00")
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, method_model, confidence, expiry) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (T1, RELEASE, ONTOLOGY, node_id, node_type, label, klass,
                     '{"source_document": "campus-plan.pdf", "page": 3,'
                     ' "ingestion_run": "g16-p1"}', *inference))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,'contains','campus-main','zone-north',"
                "'asserted_fact',%s)",
                (T1, RELEASE, ONTOLOGY,
                 '{"source_document": "campus-plan.pdf", "page": 3,'
                 ' "ingestion_run": "g16-p1"}'))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # ---------------------------------------------------- THE CLASS GATE

    def test_the_class_gate_is_a_PRIVILEGE_not_a_filter(self):
        """**THE ONE THAT MATTERS.** §6.1: the `hypothesis` namespace is
        one that routing is "**structurally unable to read**". A `WHERE
        epistemic_class <> 'hypothesis'` cannot make that sentence true —
        it makes a *promise* that holds until somebody writes a second
        query. The privilege system can make it true, and it is the only
        thing that can.

        TWO-SIDED ON PURPOSE, because "denied" alone is equally true of a
        role that holds no grant at all and could therefore never do its
        job: the READER is refused every base table AND the OWNER holds
        them, so this proves a gate rather than an absence.
        """
        with self.conn.cursor() as cur:
            for table in ("spine.graph_nodes", "spine.graph_edges",
                          "spine.graph_releases"):
                cur.execute("SELECT has_table_privilege(%s, %s, 'SELECT')",
                            (READER_ROLE, table))
                self.assertFalse(
                    cur.fetchone()[0],
                    f"{READER_ROLE} can reach {table} directly, so the "
                    "quarantine is only as good as every query anyone "
                    "writes from now on — which is what §6.1 says it must "
                    "NOT be")
                cur.execute("SELECT has_table_privilege(%s, %s, 'SELECT')",
                            (OWNER_ROLE, table))
                self.assertTrue(
                    cur.fetchone()[0],
                    f"{OWNER_ROLE} cannot reach {table} either, so the "
                    "DEFINER view has nothing to define over and this "
                    "'gate' is just a broken surface")

    def test_a_QUARANTINED_node_is_INVISIBLE_through_the_routing_view(self):
        """The behavioural half. The privilege check above proves the
        reader cannot go around the view; this proves the view itself
        withholds — and that it withholds the RIGHT row, by showing the
        asserted sibling beside it."""
        with self.conn.cursor() as cur:
            cur.execute("SET LOCAL ROLE " + READER_ROLE)
            cur.execute("SELECT node_id FROM graph.nodes ORDER BY node_id")
            visible = [r[0] for r in cur.fetchall()]
            cur.execute("RESET ROLE")
        self.assertIn("zone-north", visible,
                      "an asserted_fact node is missing, so this test "
                      "cannot tell a working gate from a broken view")
        self.assertNotIn(
            "zone-guess", visible,
            "a model's CONJECTURE is being served to routing as though "
            "the graph asserted it — §6.1's quarantine, breached")

    def test_an_edge_with_a_QUARANTINED_ENDPOINT_is_invisible_BOTH_WAYS(self):
        """`0033` requires BOTH endpoints visible. The behavioural
        witness in `test_route.py` only exercises a quarantined
        DESTINATION — the shape that let a conjectured seat become an
        owner — and I proved that gap by deleting the `src_node` check
        and watching it SURVIVE 0/2.

        The source side is a real and separate property: an edge whose
        SOURCE is a conjecture is itself a conjecture, and a caller
        enumerating `graph.edges` would otherwise see relationships the
        graph never asserted. Routing happens not to reach that shape
        today (an unknown source lands in `unknown_entities` first), but
        *cure a class, then walk every sibling* — and a view's property
        is not "whatever the current caller happens to need".
        """
        with self.conn.cursor() as cur:
            for node_id, klass in (("q-src", QUARANTINED),
                                   ("q-dst", QUARANTINED),
                                   ("q-real", "asserted_fact")):
                inference = (None, None, None) if klass == "asserted_fact" else (
                    "claude-haiku-4-5/20251001", 0.55,
                    "2027-01-01T00:00:00+00:00")
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, method_model, confidence, expiry) "
                    "VALUES (%s,%s,%s,%s,'duty_seat',%s,%s,'{}',%s,%s,%s) "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, ONTOLOGY, node_id, node_id, klass,
                     *inference))
            for src, dst in (("q-src", "q-real"), ("q-real", "q-dst")):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,'backup_to',%s,%s,'asserted_fact','{}') "
                    "ON CONFLICT DO NOTHING",
                    (T1, RELEASE, ONTOLOGY, src, dst))
            cur.execute(
                "SELECT src_node, dst_node FROM graph.edges WHERE "
                "release_id = %s AND (src_node LIKE 'q-%%' OR dst_node "
                "LIKE 'q-%%')", (RELEASE,))
            visible = cur.fetchall()
            cur.execute(
                "SELECT count(*) FROM spine.graph_edges WHERE release_id = "
                "%s AND (src_node LIKE 'q-%%' OR dst_node LIKE 'q-%%')",
                (RELEASE,))
            in_base = cur.fetchone()[0]
        self.assertEqual(in_base, 2,
                         "the probe edges are not in the base table, so this "
                         "test is measuring nothing")
        self.assertEqual(
            visible, [],
            f"an edge touching the quarantine is visible through the "
            f"routing view: {visible}. Both directions matter — an edge "
            "FROM a conjecture asserts a relationship the graph never did")

    def test_the_type_gate_holds_even_under_REPLICA_mode(self):
        """**"Cannot be inserted at all" was true of every ordinary path
        and false under one superuser setting.**

        A door walked every normal route — straight INSERT, `ON CONFLICT`,
        NULL `ontology_release`, forging the GENERATED column, the owner
        role — and got zero bypass rows. Then it set
        `session_replication_role = replica`, which disables referential
        integrity triggers, and the unratified node landed.

        The sting is that `0031` had ALREADY defended the sibling: the
        INSERT-only triggers carry `ENABLE ALWAYS` for exactly this
        attacker, with a catalog assertion to prove it. I hardened one
        guard against replica mode and left the one beside it open, in
        the commit that quotes "cure a class, then walk every sibling".

        `replica` is superuser-only and is the standard way to skip FK
        checks during a bulk load — which is precisely how a compiled
        graph release would arrive.
        """
        with self.conn.cursor() as cur:
            cur.execute("SET session_replication_role = replica")
            try:
                with self.assertRaises(psycopg.errors.ForeignKeyViolation):
                    cur.execute(
                        "INSERT INTO spine.graph_nodes (tenant_id, "
                        "release_id, ontology_release, node_id, node_type, "
                        "label, epistemic_class, provenance) VALUES "
                        "(%s,%s,%s,'replica-probe','not_a_ratified_type',"
                        "'x','asserted_fact','{}')",
                        (T1, RELEASE, ONTOLOGY))
            finally:
                cur.execute("RESET session_replication_role")

    def test_the_internal_RI_TRIGGERS_are_ALL_still_ALWAYS(self):
        """**THE CATALOG TRIPWIRE THAT WAS MISSING, and its absence is
        why the regression was invisible.**

        A door proved `0034` was a SNAPSHOT rather than a law: it
        hardened the internal `RI_ConstraintTrigger_*` triggers that
        existed at migration time, and **a foreign key added afterwards
        comes back `tgenabled = 'O'`** — origin-only, bypassed in replica
        mode. I re-measured: 26 read `A` after 0034, and one
        `ADD CONSTRAINT … FOREIGN KEY` later produced two reading `O`.
        The door also dumped and restored, and all 26 reverted.

        The sting is that the NAMED covenant triggers already had exactly
        this test (`test_the_insert_only_triggers_are_ENABLE_ALWAYS`) —
        and `apply_harness.py`'s replica probes exercise those, which
        `pg_dump` DOES preserve. So the suite looked like it covered
        replica mode while the FK hardening, the actual subject of 0034,
        had no detector at all. *Cure a class, then walk every sibling*
        — and a sibling with a guard is exactly where you notice the one
        without.

        `0035` makes it self-maintaining via an event trigger; this
        asserts the result rather than trusting the mechanism.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT c.relname, tg.tgname, tg.tgenabled "
                "FROM pg_trigger tg JOIN pg_class c ON c.oid = tg.tgrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND tg.tgisinternal "
                "AND c.relname IN ('graph_nodes','graph_edges',"
                "'graph_releases')")
            rows = cur.fetchall()
        self.assertGreater(
            len(rows), 10,
            f"only {len(rows)} internal RI triggers found on the graph "
            "tables — the foreign keys have gone, or this query stopped "
            "matching, and either way the check below is vacuous")
        weak = [(t, g, e) for t, g, e in rows if e != "A"]
        self.assertEqual(
            weak, [],
            f"internal RI trigger(s) are not ENABLE ALWAYS: {weak}. Under "
            "`session_replication_role = replica` those foreign keys stop "
            "being enforced, and an unratified node type lands silently. "
            "If a migration just added a foreign key, `0035`'s event "
            "trigger should have hardened it — check that it still exists")

    def test_the_hardening_is_IDEMPOTENT_and_re_establishable(self):
        """`0035`'s answer to "a dump does not preserve this" is a
        function an operator can re-run. A cure nobody can invoke twice
        is a cure that fails the second time it is needed."""
        with self.conn.cursor() as cur:
            for _ in range(2):
                cur.execute("SELECT spine.harden_graph_ri()")
            cur.execute(
                "SELECT count(*) FROM pg_trigger tg JOIN pg_class c "
                "ON c.oid = tg.tgrelid JOIN pg_namespace n ON n.oid = "
                "c.relnamespace WHERE n.nspname = 'spine' AND "
                "tg.tgisinternal AND tg.tgenabled <> 'A' AND c.relname IN "
                "('graph_nodes','graph_edges','graph_releases')")
            self.assertEqual(cur.fetchone()[0], 0)

    def test_a_FOREIGN_KEY_ADDED_LATER_is_hardened_AUTOMATICALLY(self):
        """**THE PROPERTY `0034` CLAIMED AND DID NOT HAVE.** A future
        migration adding a foreign key to a graph table must not silently
        re-open replica-mode bypass. The event trigger is what makes the
        hardening a law rather than a moment; this proves it fires."""
        with self.conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE spine.graph_edges ADD CONSTRAINT "
                "later_fk_probe FOREIGN KEY (tenant_id) REFERENCES "
                "spine.tenants (tenant_id)")
            try:
                # **SCOPED TO THE CHILD SIDE, and the first version of
                # this test was not — which made it fail against a cure
                # that works.** One foreign key creates FOUR internal
                # triggers: two on the referencing table (`graph_edges`,
                # enforcing the reference on INSERT/UPDATE) and two on the
                # REFERENCED table (`spine.tenants`, enforcing it on
                # DELETE/UPDATE of the parent). I asserted all four were
                # `A` and measured `['O','O','A','A']` — the two on the
                # graph table hardened exactly as intended, the two on
                # `spine.tenants` untouched because `harden_graph_ri`
                # deliberately scopes to the graph tables.
                #
                # **THE PARENT SIDE IS OUT OF SCOPE, AND SAYING SO IS THE
                # POINT.** Those triggers guard "no deleting a tenant a
                # graph row still references" — a real but different
                # hazard, on a table this migration does not own. Widening
                # the function to harden other schemas' triggers because a
                # test was easier to write that way is how a cure grows
                # blast radius nobody reviewed.
                cur.execute(
                    "SELECT tg.tgenabled FROM pg_trigger tg "
                    "JOIN pg_class c ON c.oid = tg.tgrelid "
                    "WHERE c.relname = 'graph_edges' AND tg.tgconstraint "
                    "IN (SELECT oid FROM pg_constraint WHERE conname = "
                    "'later_fk_probe')")
                states = {r[0] for r in cur.fetchall()}
            finally:
                cur.execute("ALTER TABLE spine.graph_edges DROP CONSTRAINT "
                            "later_fk_probe")
        self.assertEqual(
            states, {"A"},
            f"a foreign key added after the hardening came back {states} "
            "instead of ALWAYS on the graph table — 0035's event trigger "
            "did not fire, so the guard is a snapshot again and the next "
            "migration re-opens replica-mode bypass with nothing to say so")

    def test_a_DERIVED_FACT_cannot_exist_without_a_RATIFIED_RULE(self):
        """**§6.1's parenthetical, enforced where the law puts it.**

        *"v1 releases admit `asserted_fact` (and `derived_fact` **only
        under a ratified derivation rule**) … The release **validator**
        enforces the class gate."* Before `0036` a `derived_fact` duty
        seat behind an asserted edge **resolved live as the owner of a
        card** — an inference the graph never ratified, accountable for
        someone's report. A door found it independently while I did.

        **MY FIRST CURE WAS AT THE WRONG LAYER** and re-reading the
        clause is what caught it: I had prepared a narrowing of the
        routing views, but "releases ADMIT" governs what a release may
        CONTAIN. A narrowed view hides the row from routing and leaves it
        inside a ratified release — symptom cured, law unmet.

        So the gate is a KEY: `spine.derivation_rules` is empty in v1,
        and **the emptiness is the enforcement**. No filter is hiding
        anything; there is simply nothing lawful for a derived fact to
        reference.
        """
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, method_model, confidence, "
                    "expiry) VALUES (%s,%s,%s,'derived-no-rule','duty_seat',"
                    "'x','derived_fact','{}','some-model',0.9,"
                    "'2027-01-01T00:00:00+00:00')",
                    (T1, RELEASE, ONTOLOGY))
            # And naming a rule that was never ratified is refused too —
            # by the FOREIGN KEY, so "ratified" means a row exists, not
            # that a string looked plausible.
            with self.assertRaises(psycopg.errors.ForeignKeyViolation):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, method_model, confidence, "
                    "expiry, derivation_rule) VALUES (%s,%s,%s,"
                    "'derived-fake-rule','duty_seat','x','derived_fact','{}',"
                    "'m',0.9,'2027-01-01T00:00:00+00:00',"
                    "'a-rule-nobody-ratified')",
                    (T1, RELEASE, ONTOLOGY))

    def test_v1_ratifies_NO_derivation_rule_so_the_class_is_CLOSED(self):
        """The emptiness IS the enforcement, so it gets asserted rather
        than assumed. If a rule is ever ratified this test fails, which
        is correct: that is a governance event and should not pass
        silently."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.derivation_rules")
            self.assertEqual(
                cur.fetchone()[0], 0,
                "a derivation rule exists. If that was ratified "
                "deliberately, record it and update this test; if it "
                "appeared by accident, `derived_fact` rows can now be "
                "created and routed")

    def test_a_CONJECTURE_must_say_how_it_was_PRODUCED(self):
        """§6.1: every assertion carries its class *with provenance,
        method/model, confidence, and expiry*. `0031` had provenance and
        none of the other three.

        It matters least for the seed (all `asserted_fact`, where the
        source document IS the method) and most for the class the law
        exists to house: FH-6 promises a hypothesis can be "stored,
        compared, challenged, and disproven as a first-class claim", and
        **none of that is possible without the method that produced it or
        the confidence it carried.** A quarantine with nowhere to record
        them is a holding pen.
        """
        with self.conn.cursor() as cur:
            with self.assertRaises(psycopg.errors.CheckViolation):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,'bare-conjecture','duty_seat','x',"
                    "'hypothesis','{}')", (T1, RELEASE, ONTOLOGY))

    def test_a_CONJECTURE_must_carry_ALL_THREE_companions(self):
        """**`0036` ENUMERATED THREE AND ENFORCED TWO, and I only found
        out because a door landed the third.**

        `0036`'s own header says a hypothesis is not a first-class claim
        without "the method that produced it, the confidence it carried,
        **or the date it goes stale**". Its CHECK then required
        `method_model` and `confidence` and said nothing about `expiry`.
        **The constraint drifted from the comment directly above it, in
        one commit** — the comment was the specification, and nobody
        diffed it against the code because they were the same file.

        Then I added the CHECK in `0037` and **still did not write this
        witness**: removing the new constraint SURVIVED my own sabotage
        0/2, because nothing asserted it. Enforcing a law and witnessing
        it are two acts, and doing the first makes the second feel done.

        Each companion is tested on its own, so a future edit that drops
        exactly one is caught by name rather than by a general failure.
        """
        cases = {
            "method_model": ("no-method", None, 0.5, "2027-01-01T00:00:00+00:00"),
            "confidence": ("no-confidence", "m", None, "2027-01-01T00:00:00+00:00"),
            "expiry": ("no-expiry", "m", 0.5, None),
        }
        for missing, (node_id, method, conf, expiry) in cases.items():
            with self.subTest(missing=missing):
                with self.conn.cursor() as cur, self.assertRaises(
                        psycopg.errors.CheckViolation):
                    cur.execute(
                        "INSERT INTO spine.graph_nodes (tenant_id, "
                        "release_id, ontology_release, node_id, node_type, "
                        "label, epistemic_class, provenance, method_model, "
                        "confidence, expiry) VALUES "
                        "(%s,%s,%s,%s,'duty_seat','x','hypothesis','{}',"
                        "%s,%s,%s)",
                        (T1, RELEASE, ONTOLOGY, node_id, method, conf, expiry))

    def test_a_confidence_outside_ZERO_TO_ONE_is_REFUSED(self):
        """A door landed `confidence = 47.0` and `confidence = -3`. Every
        fixture in the repo uses a probability, so the intended domain was
        never in doubt — it was simply never written where the database
        could enforce it. **An unvalidated confidence cannot be compared
        across claims, thresholded, or calibrated**, which are the three
        things a confidence is for."""
        for bad in (47.0, -3, 1.0001):
            with self.subTest(confidence=bad):
                with self.conn.cursor() as cur, self.assertRaises(
                        psycopg.errors.CheckViolation):
                    cur.execute(
                        "INSERT INTO spine.graph_nodes (tenant_id, "
                        "release_id, ontology_release, node_id, node_type, "
                        "label, epistemic_class, provenance, method_model, "
                        "confidence, expiry) VALUES "
                        "(%s,%s,%s,%s,'duty_seat','x','hypothesis','{}','m',"
                        "%s,'2027-01-01T00:00:00+00:00')",
                        (T1, RELEASE, ONTOLOGY, f"bad-conf-{bad}", bad))

    def test_the_view_is_DEFINER_and_BARRIER_after_apply(self):
        """`CREATE OR REPLACE VIEW` erases reloptions — measured on PG
        18.4 during G-15 — so this asks the catalog what is true NOW
        rather than trusting that the migration said the words once."""
        # **DERIVED OVER EVERY VIEW IN `graph`, not the two that existed
        # when this was written.** `0052` replaced `graph.edge_expansion`
        # and erased its `security_invoker=false` — the exact erasure
        # this test's own docstring names — and nothing went red,
        # because the loop was a LITERAL LIST of `("nodes", "edges")`.
        # A door measured the NULL reloptions in the live catalog.
        # `0053` re-issues the option; this asks the catalog about every
        # view in the schema, so the next one added is covered the day
        # it exists.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT c.relname, coalesce(c.reloptions, '{}') "
                "FROM pg_class c JOIN pg_namespace n "
                "ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'graph' AND c.relkind = 'v' "
                "ORDER BY 1")
            views = cur.fetchall()
        self.assertTrue(views, "no graph views exist, so this witness "
                               "cannot fail")
        for view, opts in views:
            self.assertIn("security_invoker=false", opts,
                          f"graph.{view} is INVOKER, so the reader's "
                          "own (absent) privileges apply and the view "
                          "returns nothing to anyone")
        # The BARRIER is asked of the views that project ROW data. A
        # door noted `edge_expansion` never carried one: it projects
        # GLOBAL platform vocabulary with no tenant belt to push a leaky
        # qualifier below, so a barrier there guards nothing — stated
        # rather than quietly excluded, and anchored by asserting the
        # row-projecting views all have it.
        row_views = [(v, o) for v, o in views if v != "edge_expansion"]
        self.assertTrue(row_views)
        for view, opts in row_views:
            self.assertIn("security_barrier=true", opts,
                          f"graph.{view} has no barrier, so a caller's "
                          "cheap leaky qualifier can be pushed below "
                          "the class filter and probe the quarantine")

    def test_NEITHER_role_can_carry_SUPERUSER_or_BYPASSRLS(self):
        """A role is the one thing in a migration that can quietly carry
        god-mode; the weakening lint flags `CREATE ROLE` for exactly this
        and the allowlist entry promises this check exists."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT rolname, rolsuper, rolbypassrls FROM "
                        "pg_roles WHERE rolname IN (%s, %s) ORDER BY rolname",
                        (OWNER_ROLE, READER_ROLE))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 2, "a role is missing entirely")
        for name, is_super, bypasses in rows:
            self.assertFalse(is_super, f"{name} is SUPERUSER")
            self.assertFalse(bypasses, f"{name} carries BYPASSRLS, so every "
                                       "tenant policy in this schema is "
                                       "decoration for it")

    # ------------------------------------------- THE TYPE SYSTEM'S TEETH

    def test_a_node_of_an_UNRATIFIED_type_cannot_be_INSERTED(self):
        """The ontology is not advice. A node type outside the ratified
        release is refused BY THE DATABASE, by name — the `node_kind`
        generated column exists so the composite FK can aim at the
        ontology's 'entity' half, which is `0010`'s trick reused."""
        with self.conn.cursor() as cur, self.assertRaises(
                psycopg.errors.ForeignKeyViolation):
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,'x','not_a_ratified_type','X','asserted_fact','{}')",
                (T1, RELEASE, ONTOLOGY))

    def test_an_edge_of_an_UNRATIFIED_type_cannot_be_INSERTED(self):
        """CURE A CLASS, THEN WALK EVERY SIBLING: nodes and edges carry
        the same law, so both get the same witness."""
        with self.conn.cursor() as cur, self.assertRaises(
                psycopg.errors.ForeignKeyViolation):
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,'not_a_ratified_edge','campus-main','zone-north',"
                "'asserted_fact','{}')", (T1, RELEASE, ONTOLOGY))

    def test_an_edge_cannot_DANGLE_off_a_node_that_is_not_in_this_release(self):
        with self.conn.cursor() as cur, self.assertRaises(
                psycopg.errors.ForeignKeyViolation):
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,'contains','campus-main','no-such-node',"
                "'asserted_fact','{}')", (T1, RELEASE, ONTOLOGY))

    def test_a_release_cannot_MIX_two_ontologies(self):
        """The `UNIQUE (tenant_id, release_id, ontology_release)` is the
        FK target that makes "one ontology per graph release" a key fact
        rather than a convention. A node claiming a different ontology
        than its release pinned is refused."""
        with self.conn.cursor() as cur, self.assertRaises(
                psycopg.errors.ForeignKeyViolation):
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,'issue-taxonomy/v0','y','campus','Y',"
                "'asserted_fact','{}')", (T1, RELEASE))

    # --------------------------------------------------- IMMUTABLE AT REST

    def test_a_ratified_release_is_IMMUTABLE_at_rest(self):
        """§6.1: "a ratified release act, never an in-place upgrade". The
        covenant class this reuses refused my own cleanup DELETE during
        G-15, which is how I know it is real."""
        for sql in ("UPDATE spine.graph_nodes SET label = 'edited'",
                    "DELETE FROM spine.graph_nodes",
                    "UPDATE spine.graph_edges SET edge_type = 'contains'",
                    "DELETE FROM spine.graph_edges"):
            with self.subTest(sql=sql):
                with self.conn.cursor() as cur, self.assertRaises(
                        psycopg.errors.RaiseException):
                    cur.execute(sql)

    def test_the_insert_only_triggers_are_ENABLE_ALWAYS(self):
        """**FOUND BY MY OWN SABOTAGE MISFIRING, which is the only reason
        it exists.** I removed the `ENABLE ALWAYS` line to prove the
        immutability witness discriminated, and it SURVIVED 0/2 — because
        the `CREATE TRIGGER` was still there and a normal session still
        hits it. The mutant was malformed; the gap it revealed is not.

        `ENABLE ALWAYS` is what makes the covenant hold under
        `session_replication_role = replica`, which a superuser can set.
        Without it the trigger is `O` (origin-only) and a privileged
        session can rewrite a ratified release with no error at all —
        exactly the in-place upgrade §6.1 forbids, and invisible to every
        test that only tries a normal UPDATE.

        `tgenabled = 'A'` is the catalog's own word for it. Ask the
        catalog, not the migration text: the migration says what was
        intended once, the catalog says what is true now.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT c.relname, t.tgname, t.tgenabled FROM pg_trigger t "
                "JOIN pg_class c ON c.oid = t.tgrelid "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND NOT t.tgisinternal "
                "AND c.relname IN ('graph_nodes','graph_edges',"
                "'graph_releases') ORDER BY c.relname")
            rows = cur.fetchall()
        self.assertEqual(
            len(rows), 3,
            f"expected one insert-only trigger on each of the three graph "
            f"tables, found {rows} — a table with no trigger is mutable at "
            "rest whatever its migration says")
        for table, trigger, enabled in rows:
            self.assertEqual(
                enabled, "A",
                f"{table}.{trigger} is tgenabled={enabled!r}, not 'A' "
                "(ALWAYS): under session_replication_role = replica a "
                "ratified release can be rewritten in place, silently")

    def test_the_SEEDED_campus_release_is_not_EMPTY(self):
        """**A SEED THAT INSERTS NOTHING SUCCEEDS SILENTLY.** `0032`'s
        rows are `SELECT … FROM spine.tenants WHERE slug =
        'meridian-ridge'`, and a slug that matched nothing would insert
        zero rows, commit, and report a clean apply. Every routing test
        built on it would then pass over an empty graph — the same empty
        witness the readability probe nearly shipped, one layer down.

        The bounds are deliberately loose. This pins that the campus
        EXISTS, not its exact shape; pinning counts would make every
        future release edit a test edit, which is how a corpus check
        becomes a chore people delete.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.graph_nodes "
                "        WHERE release_id = %s),"
                "       (SELECT count(*) FROM spine.graph_edges "
                "        WHERE release_id = %s)", (SEEDED, SEEDED))
            nodes, edges = cur.fetchone()
        self.assertGreater(nodes, 15,
                           "the seeded campus has almost no nodes — 0032's "
                           "tenant match found nothing and every routing "
                           "test above it is measuring an empty graph")
        self.assertGreater(edges, 25,
                           "the seeded campus has almost no edges, so no "
                           "traversal it claims to exercise is real")

    def test_a_RATIFIED_RELEASE_cannot_carry_PROSE_in_an_ID_POSITION(self):
        """**0043's law, and it exists because a rider crashed the wire
        with it.** `spine.graph_nodes.node_id` was `text NOT NULL` with
        no shape, so "the graph guarantees its ids are ids" was an
        assumption. A release seeded with `node_id = 'Aspen West Door'`
        made `compose_packet` — and the never-decommissioned manual
        path — die with an uncaught ValueError: zero rows, no typed
        refusal, on the path an operator falls back to.

        The cure is at the release, not the reader: a store that
        ratifies releases refuses prose in an id position at WRITE
        time. **This witness is written because the law shipped without
        one and my own sabotage proved it — enforcing a law and
        witnessing it are two acts.**"""
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        insert = (
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, "
            "epistemic_class, provenance, attrs) VALUES "
            "(%s, %s, %s, %s, 'asset', 'probe', 'asserted_fact', %s, '{}')")
        prov = '{"source": "the node-id law witness"}'
        for prose in ("Aspen West Door", "asset with a space",
                      "x" * 65):
            with self.assertRaises(psycopg.errors.CheckViolation,
                                   msg=f"a release admitted {prose!r} as "
                                       "a node id"):
                with self.conn.transaction():
                    with self.conn.cursor() as cur:
                        cur.execute(insert, (T1, SEEDED, ONTOLOGY, prose,
                                             prov))
        # Two-sided: a lawful id is ADMITTED, or the CHECK is simply
        # refusing everything and proves nothing about shape.
        #
        # **ROLLED BACK, NOT DELETED** — and the difference is a law:
        # `spine.graph_nodes` is INSERT-only at rest, so the covenant
        # refuses the cleanup a lesser fixture would reach for. The
        # probe proves admission by getting past the CHECK; the
        # rollback leaves the ratified release exactly as it was.
        class _Rollback(Exception):
            pass

        try:
            with self.conn.transaction():
                with self.conn.cursor() as cur:
                    cur.execute(insert, (T1, SEEDED, ONTOLOGY,
                                         "asset-node-id-law-probe", prov))
                raise _Rollback
        except _Rollback:
            pass
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.graph_nodes WHERE "
                        "tenant_id = %s AND node_id = "
                        "'asset-node-id-law-probe'", (T1,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "the probe row survived its rollback and is "
                             "now part of a ratified release")

    def test_the_seed_has_a_class_that_routes_NOWHERE(self):
        """`routing_exception` must be a reachable, tested path with a
        partial path shown (§5.2). A fixture in which everything resolves
        cannot exercise it, and an untestable branch becomes decorative.
        `asset-hvac-cedar` is in the release and has no `route_to`."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT EXISTS (SELECT 1 FROM spine.graph_nodes "
                "  WHERE release_id = %s AND node_id = 'asset-hvac-cedar'),"
                "       EXISTS (SELECT 1 FROM spine.graph_edges "
                "  WHERE release_id = %s AND src_node = 'asset-hvac-cedar' "
                "    AND edge_type = 'route_to')", (SEEDED, SEEDED))
            exists, routes = cur.fetchone()
        self.assertTrue(exists, "the deliberately-unowned asset is gone, so "
                                "routing_exception has nothing to fire on")
        self.assertFalse(routes, "the deliberately-unowned asset now routes "
                                 "somewhere — routing_exception is no longer "
                                 "exercised by this release and its branch "
                                 "is untested")

    # ------------------------------- ROUTING'S EDGE SET IS DERIVED, NOT PICKED

    def test_routings_edge_set_is_DERIVABLE_from_the_ratified_ontology(self):
        """**THE FINDING THAT SHAPES PIECE 2, PINNED HERE SO PIECE 2
        CANNOT QUIETLY IGNORE IT.**

        `0005` gave every edge type an expansion law in `meta`, and four
        carry `{"expands": "routing_never"}` — `route_to`, `backup_to`,
        `escalates_to`, `governed_by` — under a comment that says why:
        *"routing/policy never traversed for impact"*. So the SAME field
        partitions both traversals in complementary directions: impact
        walks every edge EXCEPT those, and routing walks EXACTLY those.

        This test does not assert the four names as a list — that would
        be the hand-picked thing it exists to prevent. It asserts the
        PARTITION: the routing set is non-empty, the impact set is
        non-empty, they are disjoint, and together they are every ratified
        edge type. A fifth `routing_never` edge in a future release
        changes the answer and breaks nothing here, which is the point.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT name, (meta->>'expands') = 'routing_never' "
                "FROM spine.ontology_types "
                "WHERE release_id = %s AND kind = 'edge'", (ONTOLOGY,))
            rows = cur.fetchall()
        routing = {n for n, is_routing in rows if is_routing}
        impact = {n for n, is_routing in rows if not is_routing}
        self.assertTrue(routing, "no edge type is marked routing_never, so "
                                 "routing has nothing to traverse and this "
                                 "partition is vacuous")
        self.assertTrue(impact, "every edge is routing_never, which would "
                                "leave impact computation nothing to walk")
        # **THE FIRST TWO ASSERTIONS HERE WERE TAUTOLOGIES and a door
        # said so.** `routing` and `impact` were computed as the two
        # halves of one boolean in this very test, so "disjoint" and
        # "covering" could not fail for ANY data — they restated the
        # comprehension above them. The real derivation proof is the
        # fifth-edge test, which does discriminate; these now ask the
        # database independently instead of asking themselves.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.ontology_types WHERE "
                "release_id = %s AND kind = 'edge' AND meta->>'expands' "
                "IS NULL", (ONTOLOGY,))
            unclassified = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.ontology_types WHERE "
                "release_id = %s AND kind = 'edge'", (ONTOLOGY,))
            total = cur.fetchone()[0]
        self.assertEqual(
            unclassified, 0,
            "an edge type carries NO `expands` law, so it falls into "
            "neither traversal — impact will not walk it and routing will "
            "not either, and nothing anywhere says so")
        self.assertEqual(
            len(routing) + len(impact), total,
            "the two traversals do not account for every ratified edge "
            "type")


if __name__ == "__main__":
    unittest.main()
