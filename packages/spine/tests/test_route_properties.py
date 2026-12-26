# AC-11 · PROPERTY-BASED SUITE OVER ROUTING. RED-FIRST.
#
# **THE WITNESS TO PROTECT IS `test_the_generator_produces_BOTH_outcomes`.**
# Every property below is a statement of the form "for all generated
# graphs, X holds". A generator that only ever produces graphs which
# RESOLVE makes half of them vacuous — properties 11 and 12 are about the
# exception, and they would pass over zero exceptions while reporting the
# same green as a suite that checked them properly. *A fixture where
# everything succeeds cannot test the failure branch* is already a
# standing lesson here, and I wrote down before starting that this is the
# mistake I most expected to make.
#
# **THE RATIFIED FLOOR AND THE GAP, BOTH IN THE SOURCE.**
# `exchange/MERGED_FLOORS_PROPOSAL.md` (D-058) ratifies AC-11 at 20
# property classes × 2,000 examples per property in CI (40,000 per run),
# 20,000 at signoff, across 24 generator axes with pairwise and
# strength-3 covering arrays on the harm-critical eight, plus ≥20
# explicit edge examples per property. **What runs here is far less**,
# and the constant sits beside the ratified one so the gap is visible
# where the code is rather than only in a docket.
#
# **WHAT THIS SUITE DOES NOT COVER, said plainly:** AC-11's subject is
# "routing **and recipient resolution**". Recipient resolution is §5.5's
# reach — impact radius, recipient groups, the anti-locating guard — and
# none of it exists; G-16 declared reach out of scope at opening. The
# four reach-shaped classes are NAMED in the design and are NOT among the
# twenty here. Naming a class is not covering it.
import pathlib
import random
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.route.resolve import (  # noqa: E402
    Assignment, RoutingException, resolve)
from packages.spine.tests import db_util  # noqa: E402

ONTOLOGY = "synthetic-campus-ontology/v0"
NOW = datetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc)

#: What runs in CI here.
EXAMPLES_PER_PROPERTY = 24
#: What D-058 ratified. The distance between these two numbers is the
#: honest measure of how far AC-11 is from met, and it is owed.
RATIFIED_EXAMPLES_PER_PROPERTY = 2000
RATIFIED_SIGNOFF_EXAMPLES = 20000
RATIFIED_GENERATOR_AXES = 24

#: Fixed so a failure is reproducible. **A failure that cannot be
#: reproduced is worse than no test** — it teaches people to re-run until
#: green. Every assertion below reports the case's own seed, and passing
#: that seed to `_world` rebuilds the exact graph.
SEED_BASE = 20260803

ISSUE_CLASSES = ("access.vertical_transport", "access.entrance",
                 "access.route", "utility.lighting", "utility.electric_power",
                 "condition.pest")
URGENCIES = ("emergency", "urgent", "normal", "an_urgency_no_policy_names")
WINDOWS = ("business_hours", "after_hours", "a_window_nothing_declares")


class _World:
    """One generated graph release, in a tenant of its own.

    **THE TENANT IS NOT INCIDENTAL.** `resolve` picks the release in
    force by `ORDER BY release_id DESC` *within a tenant*, so a generated
    release sharing the campus tenant would either be shadowed by
    Meridian Ridge or shadow it — and the properties would silently
    measure the seeded fixture instead of the generated graph. Giving
    each world its own tenant is also what makes properties 19 and 20
    (cross-tenant and cross-release isolation) mean anything.
    """

    def __init__(self, conn, seed):
        self.seed = seed
        self.rng = random.Random(seed)
        self.tenant = str(uuid.uuid4())
        # **A PER-WORLD ID PREFIX, because without it a cross-tenant
        # leak is UNNAMEABLE.** Every world used to call its seats
        # `seat-0`, `seat-1` — so if routing returned another tenant's
        # `seat-0`, `p19`'s `names − own` was empty and the property
        # passed. A door said so: the isolation properties could not
        # detect the leak they are named for; RLS was the only real
        # guard. With a prefix, "belongs to this world" becomes a fact
        # about the STRING, and p19 can simply demand it.
        self.prefix = f"w{seed}-"
        # **TWO RELEASES, because `_release_in_force` picks the highest
        # id and NOTHING exercised that.** One release per world meant
        # `ORDER BY release_id DESC` was never a choice — an ASC/DESC
        # inversion would have been invisible to the whole suite. The
        # older release routes the same entity to a DIFFERENT seat, so
        # picking the wrong one is observable rather than merely wrong.
        # **HALF THE WORLDS DISAGREE ON PURPOSE.** With v0/v1 names,
        # string order and ratification order point at the same release
        # and `_release_in_force` could sort by either undetected — a
        # door proved the string sort inverts at v10 ('9' > '1'). Odd
        # seeds now name the pair v9 (older) / v10 (newer): recency
        # says v10, the string says v9, and p21 tells them apart. Keyed
        # to the seed, never drawn — a drawn axis shifts the rng stream.
        if seed % 2:
            self.old_release = f"prop-graph-{seed}/v9"
            self.release = f"prop-graph-{seed}/v10"
        else:
            self.old_release = f"prop-graph-{seed}/v0"
            self.release = f"prop-graph-{seed}/v1"
        self.entities = []
        self.seats = []          # seats routing MAY resolve
        self.all_seats = []      # every seat, quarantined or not
        self.hypothesis_nodes = []
        self.classes = {}
        self.route_classes = set()
        self._build(conn)
        self.case = self._make_case()

    def _build(self, conn):
        rng = self.rng
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, %s, %s, true)",
                (self.tenant, f"prop-{self.seed}", f"Property campus {self.seed}"))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (self.tenant,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','property-harness',"
                "'2026-08-03','generated') ON CONFLICT DO NOTHING",
                (self.release,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (self.tenant, self.release, ONTOLOGY,
                 f'{{"generated_from_seed": {self.seed}}}'))
            # **EACH WORLD RATIFIES ITS OWN DERIVATION RULE, and that is
            # a deliberate choice over the easier one.** `0036` admits a
            # `derived_fact` only under a ratified rule (§6.1), and v1
            # ratifies none — so the lazy fix was to stop generating the
            # class. **A generator that quietly drops a class is a
            # generator whose property is vacuous for it**, and the
            # interesting law is precisely that a derived fact WITH a
            # rule is admitted while a conjecture never is. Ratifying one
            # here buys that distinction; dropping the class would have
            # bought silence and called it green.
            cur.execute(
                "INSERT INTO spine.derivation_rules (tenant_id, rule_id, "
                "description, ratified_by, ratified_at) VALUES "
                "(%s, 'prop-rule/v0', 'generated for the property "
                "harness', 'property-harness', '2026-08-03')",
                (self.tenant,))

            # AXES: node counts, the epistemic mix, rotas, policies.
            n_assets = rng.randint(1, 5)
            n_seats = rng.randint(2, 5)
            prov = '{"source_document": "generated", "page": 0, ' \
                   '"ingestion_run": "prop"}'
            nodes = []
            for i in range(n_assets):
                # AXIS: some assets are HYPOTHESIS-class. §6.1 says routing
                # is structurally unable to read them; property 7 is that
                # law as a property, and it needs such rows to exist.
                # AXES: the epistemic mix, all THREE classes. `hypothesis`
                # is §6.1's quarantine. `derived_fact` is the class the
                # law admits "only under a ratified derivation rule" —
                # a rule that does not exist, which is a docketed finding
                # of its own; generating it is how the properties will
                # notice the day its treatment changes.
                roll = rng.random()
                klass = ("hypothesis" if roll < 0.25
                         else "derived_fact" if roll < 0.35
                         else "asserted_fact")
                nid = f"{self.prefix}asset-{i}"
                nodes.append((nid, "asset", klass))
                (self.hypothesis_nodes if klass == "hypothesis"
                 else self.entities).append(nid)
                self.classes[nid] = klass
            for i in range(n_seats):
                # **SEATS CARRY A CLASS TOO, and that is the shape the
                # first door exploited.** A quarantined SEAT behind an
                # ASSERTED `route_to` edge is how a model's conjecture
                # became a sealed owner: the node gate hid it and the
                # edge gate did not exist. A generator whose seats are
                # all `asserted_fact` cannot produce that case, so
                # property 7 would pass over a world where the bug is
                # unreachable — vacuous in the exact place it matters.
                klass = "hypothesis" if rng.random() < 0.2 else "asserted_fact"
                nodes.append((f"{self.prefix}seat-{i}", "duty_seat", klass))
                self.classes[f"{self.prefix}seat-{i}"] = klass
                if klass == "hypothesis":
                    self.hypothesis_nodes.append(f"{self.prefix}seat-{i}")
                else:
                    self.seats.append(f"{self.prefix}seat-{i}")
                self.all_seats.append(f"{self.prefix}seat-{i}")
            nodes.append((f"{self.prefix}policy-0", "escalation_policy",
                          "asserted_fact"))
            nodes.append((f"{self.prefix}cal-business_hours",
                          "calendar_window", "asserted_fact"))
            nodes.append((f"{self.prefix}cal-after_hours",
                          "calendar_window", "asserted_fact"))
            for nid, ntype, klass in nodes:
                # §6.1's companions, now enforced by `0036`: a
                # non-asserted assertion must say HOW it was produced and
                # how confident it was, and a derived fact must name the
                # ratified rule it came from.
                method = None if klass == "asserted_fact" else (
                    "claude-haiku-4-5/20251001")
                conf = None if klass == "asserted_fact" else round(
                    rng.uniform(0.3, 0.95), 2)
                rule = "prop-rule/v0" if klass == "derived_fact" else None
                # `0037`: the THIRD companion. `0036` enumerated three and
                # enforced two, and a door landed a `hypothesis` with no
                # expiry. Generated across a range so the axis is real
                # rather than a constant.
                expiry = None if klass == "asserted_fact" else (
                    f"202{rng.randint(7, 9)}-0{rng.randint(1, 9)}-"
                    f"1{rng.randint(0, 9)}T00:00:00+00:00")
                attrs = "{}"
                if ntype == "escalation_policy":
                    attrs = ('{"ack_minutes": {"emergency": 5, "urgent": 15, '
                             '"normal": 120}, "sla_minutes": '
                             '{"emergency": 30, "urgent": 240, '
                             '"normal": 1440}}')
                elif ntype == "calendar_window":
                    attrs = ('{"window": "%s"}'
                             % nid.removeprefix(self.prefix + "cal-"))
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance, attrs, method_model, "
                    "confidence, derivation_rule, expiry) VALUES "
                    "(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                    (self.tenant, self.release, ONTOLOGY, nid, ntype, nid,
                     klass, prov, attrs, method, conf, rule, expiry))

            edges = []
            for nid in self.entities + self.hypothesis_nodes:
                # AXIS: some assets route nowhere — the exception branch.
                # **THE EDGE MAY POINT INTO THE QUARANTINE.** That is
                # the first door's exploit, generated rather than
                # hand-written, so property 7 is measured against worlds
                # that actually contain the shape.
                # **THE PROBABILITY WAS LOST IN AN EDIT AND THE COMMENT
                # KEPT CLAIMING THE AXIS.** A sabotage anchor failed to
                # match, which is how I noticed: the line read `if
                # self.all_seats:`, so EVERY asset got a `route_to` edge
                # while the comment above still advertised "some assets
                # route nowhere". Both outcomes still occurred (unknown
                # entities and the window check produce exceptions), so
                # the vacuity guard stayed green and the missing axis was
                # invisible. **A comment describing an axis the code does
                # not implement is a generator claiming coverage it does
                # not have.**
                if rng.random() < 0.7 and self.all_seats:
                    seat = rng.choice(self.all_seats)
                    cls = rng.choice(ISSUE_CLASSES)
                    edges.append(("route_to", nid, seat,
                                  '{"issue_class": "%s"}' % cls))
                    self.route_classes.add(cls)
                    # **TWO AXES A DOOR MEASURED AS ZERO-COVERAGE across
                    # all 24 worlds**, both central to §5.2's headline
                    # that routing takes `(issue_class, entities, …)`:
                    # a SECOND `route_to` on the same entity for a
                    # different class (the reason the edge carries a
                    # class at all), and a `route_to` with NO class,
                    # which is `_first_owner`'s "any class of this
                    # entity" branch. Neither was ever generated, so the
                    # branch that makes routing class-dependent went
                    # unexercised by the property suite entirely.
                    if rng.random() < 0.4 and len(self.all_seats) > 1:
                        other = rng.choice([s for s in self.all_seats
                                            if s != seat])
                        alt = rng.choice([c for c in ISSUE_CLASSES
                                          if c != cls])
                        edges.append(("route_to", nid, other,
                                      '{"issue_class": "%s"}' % alt))
                        self.route_classes.add(alt)
                    if rng.random() < 0.2:
                        edges.append(("route_to", nid, seat, "{}"))
            for i, seat in enumerate(self.all_seats):
                # AXIS: backup chains, sometimes CYCLIC.
                if rng.random() < 0.6 and len(self.all_seats) > 1:
                    other = rng.choice([s for s in self.all_seats
                                        if s != seat])
                    edges.append(("backup_to", seat, other, "{}"))
                if rng.random() < 0.7:
                    edges.append(("governed_by", seat,
                                  f"{self.prefix}policy-0", "{}"))
                # AXIS: rota present / absent / partial.
                if rng.random() < 0.6:
                    win = rng.choice(["business_hours", "after_hours"])
                    edges.append(("scheduled_at", seat,
                                  f"{self.prefix}cal-{win}", "{}"))
            seen = set()
            for etype, src, dst, attrs in edges:
                if (etype, src, dst) in seen:
                    continue
                seen.add((etype, src, dst))
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (self.tenant, self.release, ONTOLOGY, etype, src, dst,
                     prov, attrs))

            self._build_the_rota_gap_probe(cur, prov)
            self._build_the_superseded_release(cur, prov)

    def _build_the_rota_gap_probe(self, cur, prov):
        """A DETERMINISTIC owner-found-but-nobody-answers shape, in
        every world.

        The fourth door's P1 was a false reason sealed for exactly this
        case, and the organic generator produced it in ONE world of 24 —
        p22's vacuity floor fired at 1, and the standing law is to raise
        the axis, never the floor. Drawing more of the shape from the
        rng would re-roll every stream, so this is a FIXTURE: one extra
        asset routed to a two-seat chain that is fully day-scheduled.
        After hours nobody answers and the reason must say WHY —
        rota gap, not missing owner; in business hours the same chain
        resolves, which is the two-sided half.

        Deliberately OUTSIDE the world's organic pools: the asset is not
        in `self.entities` (so the main case cannot draw it and the
        outcome-mix guard keeps its meaning) and the seats are not in
        `self.all_seats` (so organic edges never lean on them)."""
        self.gap_asset = f"{self.prefix}asset-gap-probe"
        day_a = f"{self.prefix}seat-dayonly-a"
        day_b = f"{self.prefix}seat-dayonly-b"
        for nid, ntype in ((self.gap_asset, "asset"), (day_a, "duty_seat"),
                           (day_b, "duty_seat")):
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,'{}')",
                (self.tenant, self.release, ONTOLOGY, nid, ntype, nid, prov))
        for etype, src, dst, attrs in (
                ("route_to", self.gap_asset, day_a,
                 '{"issue_class": "utility.lighting"}'),
                ("backup_to", day_a, day_b, "{}"),
                ("scheduled_at", day_a,
                 f"{self.prefix}cal-business_hours", "{}"),
                ("scheduled_at", day_b,
                 f"{self.prefix}cal-business_hours", "{}")):
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                (self.tenant, self.release, ONTOLOGY, etype, src, dst,
                 prov, attrs))

    def _build_the_superseded_release(self, cur, prov):
        """The OLDER release, whose only job is to be REJECTED.

        `_release_in_force` picks `ORDER BY release_id DESC` and every
        world had exactly one release, so **the ordering was never a
        choice** — invert it to ASC and the whole suite stayed green. A
        door said so, and the cure is not a test of the query text but a
        world where picking wrong is VISIBLE.

        So this release routes EVERY entity to one stale seat that
        exists nowhere else. If selection ever inverts, the owner is
        `…-seat-SUPERSEDED` — a name that appears in no other release,
        in no other world, and cannot be confused with a real answer.
        The rota is deliberately absent so the stale seat answers in
        every window: a decoy that only loses on release order must not
        also lose on the calendar, or the property would pass for the
        wrong reason.
        """
        stale = f"{self.prefix}seat-SUPERSEDED"
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s,'graph','property-harness',"
            "'2026-08-02','superseded') ON CONFLICT DO NOTHING",
            (self.old_release,))
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
            (self.tenant, self.old_release, ONTOLOGY,
             f'{{"generated_from_seed": {self.seed}, "superseded": true}}'))
        cur.execute(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance, attrs) VALUES "
            "(%s,%s,%s,%s,'duty_seat',%s,'asserted_fact',%s,'{}')",
            (self.tenant, self.old_release, ONTOLOGY, stale, stale, prov))
        for nid in self.entities:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,%s,'asset',%s,'asserted_fact',%s,'{}')",
                (self.tenant, self.old_release, ONTOLOGY, nid, nid, prov))
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',%s,'{}')",
                (self.tenant, self.old_release, ONTOLOGY, nid, stale, prov))
        self.stale_seat = stale

    def _make_case(self):
        """**ONE CASE PER WORLD, DRAWN ONCE — and running the suite is
        what taught me why.**

        This used to draw a fresh case on every call, from the world's
        shared `rng`. So each property consumed different random numbers,
        every test saw a different case, and the results depended on TEST
        ORDER. The first run passed; the second failed with **every case
        a `RoutingException`** — and `test_the_generator_produces_BOTH_
        outcomes` caught it, which is the whole reason that guard exists.

        Worse than flaky: it broke the promise this file makes in its own
        header, that a printed SEED rebuilds the exact world. A seed that
        does not reproduce teaches people to re-run until green, which is
        the opposite of a property suite. **"The seed will not truly
        reproduce" was one of the four things I wrote down before
        starting that I expected to get wrong.** It was.
        """
        rng = self.rng
        pool = self.entities + self.hypothesis_nodes + [f"{self.prefix}asset-not-in-release"]
        # **THE CASE IS BIASED TOWARD THE WORLD IT IS ASKED ABOUT, and
        # the outcome-floor guard is what forced this.** A uniformly
        # random `issue_class` matches a given edge's class about one
        # time in six, and a third of the entity pool is unroutable by
        # construction — so only 1 of 24 cases resolved and every
        # assignment property was running on a single world.
        #
        # Biasing is not cheating: an unbiased generator that almost
        # never reaches the branch under test measures nothing about it.
        # The unbiased draws are KEPT at a real rate so the exception
        # branch stays populated, and the floor guard asserts BOTH
        # outcomes clear a fraction of the corpus — so this cannot be
        # tuned into a generator that only ever succeeds either.
        classes_in_play = sorted(self.route_classes) or list(ISSUE_CLASSES)
        issue = (rng.choice(classes_in_play) if rng.random() < 0.75
                 else rng.choice(ISSUE_CLASSES))
        known = self.entities or pool
        picks = (rng.sample(known, k=min(len(known), rng.randint(1, 2)))
                 if rng.random() < 0.75
                 else rng.sample(pool, k=min(len(pool), rng.randint(1, 2))))
        # **THE MIXED CASE — a report naming something real AND something
        # the release has never heard of — and the generator could not
        # produce it.** Every pick was drawn from one pool or the other,
        # so a case either resolved with all entities known or failed
        # with all entities suspect. That single missing axis is why
        # deleting `unknown_entities` from `Assignment` SURVIVED my own
        # sabotage: the property had nothing to see.
        #
        # It is also the case a person actually files — "the elevator in
        # Cedar and the door by the loading dock", where one of the two
        # is not in the graph — and the one where dropping the bucket
        # does real harm, because the card looks fully handled.
        # **DERIVED FROM THE SEED, NOT DRAWN — and that is not a style
        # choice.** A `rng.random()` here consumes a number from the
        # world's stream and shifts every draw after it, so adding this
        # axis silently re-rolled the urgency and the calendar window of
        # all 24 worlds and pushed the resolved count from 6 to 5. The
        # outcome-floor guard caught it immediately, which is the second
        # time that guard has paid for itself. Keying the axis to the
        # seed leaves the existing stream byte-identical.
        if self.seed % 2 == 0:
            picks = list(picks) + [f"{self.prefix}asset-not-in-release"]
        return {
            "issue_class": issue,
            "entities": picks,
            "urgency": rng.choice(URGENCIES),
            # **WEIGHTED, NOT UNIFORM — and I nearly lowered the floor
            # instead.** A uniform draw made a third of every corpus ask
            # for `a_window_nothing_declares`, which legitimately refuses
            # whenever every seat in the chain carries a rota. That is
            # correct behaviour and a real axis, but at 1-in-3 it starved
            # the assignment branch. **Lowering the outcome floor to
            # match would have been tuning the guard until it agreed with
            # the generator** — the precise move the floor exists to
            # prevent. The undeclared window stays, at a rate that
            # represents it rather than dominating.
            "calendar_window": rng.choice(
                WINDOWS if rng.random() < 0.25 else WINDOWS[:2]),
        }

    def a_case(self):
        return dict(self.case)


class RoutePropertyTest(unittest.TestCase):
    """The 20 classes. Each is a law from §5.2 or §6.1 — never a
    restatement of what the implementation happens to do, which would be
    a tautology wearing a property's clothes."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.worlds = [_World(cls.conn, SEED_BASE + i)
                      for i in range(EXAMPLES_PER_PROPERTY)]

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _run(self, world, case, now=NOW):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (world.tenant,))
            return resolve(cur, tenant_id=world.tenant, now=now, **case)

    def _each(self):
        for world in self.worlds:
            case = world.a_case()
            yield world, case, self._run(world, case)

    def _because(self, world, case):
        return (f"\n  SEED {world.seed} — rebuild with _World(conn, "
                f"{world.seed})\n  CASE {case}")

    # ---- THE VACUITY GUARD, FIRST, because everything depends on it ----

    def test_the_generator_produces_BOTH_outcomes(self):
        """**THE ONE THAT MATTERS.** Half the properties below are about
        the exception branch. A generator that only produces resolvable
        graphs would pass them over zero exceptions and report the same
        green as a suite that checked them. I wrote before starting that
        a too-tame generator was the mistake I most expected to make."""
        # **"AT LEAST ONE" WAS NOT ENOUGH, and a door measured why.** This
        # guard asserted `≥1` of each outcome and passed at **2
        # assignments to 22 exceptions** — so every assignment property
        # ran its body on ~2 worlds, and `p17` (the harm-critical "a
        # closed desk must not own a 2 a.m. card") fired on exactly ONE.
        # A wrong-owner bug reachable only on assignment could have
        # passed a suite that exercises assignment twice.
        #
        # **A vacuity guard that only forbids ZERO is a guard against the
        # wrong thing.** The question is never "did this branch occur" —
        # it is "did it occur often enough for the properties over it to
        # mean anything". The floor below is deliberately a fraction of
        # the corpus, not a constant, so it scales when the depth is
        # raised toward the ratified 2,000/property.
        kinds = [type(out).__name__ for _w, _c, out in self._each()]
        resolved = kinds.count("Assignment")
        refused = kinds.count("RoutingException")
        floor = max(3, len(kinds) // 4)
        self.assertGreaterEqual(
            resolved, floor,
            f"only {resolved} of {len(kinds)} generated cases RESOLVED "
            f"(floor {floor}). Every property about assignments — "
            "including the harm-critical owner and calendar ones — runs "
            "its body only that many times, which is coverage theatre")
        self.assertGreaterEqual(
            refused, floor,
            f"only {refused} of {len(kinds)} generated cases were REFUSED "
            f"(floor {floor}); the exception-branch properties are "
            "barely exercised")

    def test_the_generator_produces_RESOLVED_cases_that_ALSO_name_an_UNKNOWN(self):
        """**THE VACUITY GUARD FOR THE BUCKET THE SUCCESS PATH DROPPED.**

        Deleting `unknown_entities` from `Assignment` survived sabotage
        cleanly — not because the property was weak, but because no
        generated case ever resolved WHILE naming an entity the release
        does not contain. **A generator that cannot produce the defect
        makes its property vacuous**, and this is the third time that
        lesson has landed in this suite.

        The floor is the raised one — `max(3, n // 4)` — because a guard
        that only forbids zero asks the wrong question: the point is not
        whether the shape occurred but whether it occurred often enough
        to mean anything."""
        outs = [out for _w, _c, out in self._each()]
        resolved = [o for o in outs if isinstance(o, Assignment)]
        mixed = [o for o in resolved if o.unknown_entities]
        # **THE DENOMINATOR IS THE RESOLVING CORPUS, and saying why
        # matters, because moving a denominator is exactly how a fired
        # guard gets quietly tuned into agreement.** This shape is a
        # CONJUNCTION — resolved AND naming something absent — so the
        # population that can exhibit it is the population that
        # resolves. Measuring it against all 24 worlds would demand that
        # nearly every resolving case carry an unknown entity, which
        # would starve the clean-resolution side that `p10`'s other half
        # needs. The axis itself was raised (every second world) rather
        # than the bar lowered.
        floor = max(3, len(resolved) // 2)
        self.assertGreaterEqual(
            len(mixed), floor,
            f"only {len(mixed)} of {len(resolved)} RESOLVED cases also "
            f"named an entity outside the release (floor {floor}). The "
            "success path's unknown-entity bucket is untested below this.")

    def test_the_generator_actually_produces_QUARANTINED_nodes(self):
        """Property 7 needs `hypothesis` rows to exist. Without them it
        passes over an empty world."""
        total = sum(len(w.hypothesis_nodes) for w in self.worlds)
        self.assertGreater(total, 0,
                           "no generated world contains a hypothesis-class "
                           "node, so §6.1's quarantine is untested here")
        # **AND THE EXPLOIT SHAPE SPECIFICALLY.** A quarantined SEAT
        # reachable by an ASSERTED edge is what made a model's conjecture
        # the sealed owner of a card. Worlds full of quarantined ASSETS
        # would satisfy the check above while never producing it.
        with self.conn.cursor() as cur:
            reachable = 0
            for w in self.worlds:
                cur.execute(
                    "SELECT count(*) FROM spine.graph_edges e JOIN "
                    "spine.graph_nodes n ON n.tenant_id = e.tenant_id AND "
                    "n.release_id = e.release_id AND n.node_id = e.dst_node "
                    "WHERE e.tenant_id = %s AND e.epistemic_class = "
                    "'asserted_fact' AND n.epistemic_class = 'hypothesis'",
                    (w.tenant,))
                reachable += cur.fetchone()[0]
        self.assertGreater(
            reachable, 0,
            "no generated world has an ASSERTED edge pointing INTO the "
            "quarantine — the exact shape that let a conjectured seat "
            "become a sealed owner. Property 7 would pass over worlds "
            "where the defect is unreachable")

    # ------------------------------- determinism and replay (1-3) -------

    def test_p1_same_inputs_same_release_same_outcome(self):
        for world, case, first in self._each():
            again = self._run(world, case)
            self.assertEqual(first, again, self._because(world, case))

    def test_p2_the_rule_path_REPLAYS_to_the_recorded_owner(self):
        """A reason that cannot be replayed is a story. §5.2 requires
        every routing to be "explainable and replayable"."""
        # **THE PROPERTY WAS WRONG, NOT THE CODE — and running it is
        # what showed me.** I asserted `rule_path[-1][2] == owner_ref`
        # and measured `'policy-0' != 'seat-0'`. The path legitimately
        # ENDS with a `governed_by` hop to the policy that sets the
        # clocks; the ownership hops come before it. The law §5.2 states
        # is that the path EXPLAINS the owner, not that the owner is the
        # last thing written down. *A property that restates the
        # implementation is a tautology; one that mis-states the law is a
        # false alarm* — I predicted the first and shipped the second.
        # **THIRD STATEMENT OF THIS PROPERTY, AND EACH CORRECTION CAME
        # FROM RUNNING IT.** First I asserted the LAST hop lands on the
        # owner: false, the path ends with a `governed_by` hop to the
        # policy that sets the clocks. Then I asserted the last
        # OWNERSHIP hop does: also false, because `backup_to` appears
        # TWICE for different reasons — as the window fall-through that
        # selects the owner, and again when the backup list is
        # enumerated AFTER the owner is fixed. So the final `backup_to`
        # destination is a backup, not the owner.
        #
        # The law §5.2 states is that the recorded path makes the routing
        # "explainable and replayable". The honest form of that: the path
        # must be ANCHORED in an entity the caller named, and it must
        # MENTION the owner. A path that never names the owner explains
        # nothing; a path that starts nowhere the caller asked about
        # explains the wrong thing.
        for world, case, out in self._each():
            if not isinstance(out, Assignment):
                continue
            self.assertTrue(out.rule_path,
                            "an assignment with an EMPTY rule path — the "
                            "decision is unexplainable"
                            + self._because(world, case))
            first_src, first_edge, _d = out.rule_path[0]
            self.assertEqual(first_edge, "route_to",
                             "the path does not begin with a routing edge"
                             + self._because(world, case))
            self.assertIn(first_src, case["entities"],
                          "the path is anchored in an entity the caller "
                          "never named" + self._because(world, case))
            self.assertIn(out.owner_ref,
                          [d for _s, _e, d in out.rule_path],
                          "the rule path never mentions the owner it is "
                          "supposed to explain" + self._because(world, case))

    def test_p3_only_the_INJECTED_clock_moves_the_deadlines(self):
        for world, case, out in self._each():
            if not isinstance(out, Assignment):
                continue
            later = self._run(world, case, now=NOW + timedelta(hours=3))
            self.assertEqual(later.ack_deadline - out.ack_deadline,
                             timedelta(hours=3), self._because(world, case))

    # ------------------------------- the graph's authority (4-7) [H] ----

    def test_p4_every_owner_is_a_node_IN_the_release_in_force(self):
        for world, case, out in self._each():
            if not isinstance(out, Assignment):
                continue
            self.assertIn(out.owner_ref, world.seats,
                          "the owner is not a seat of this release"
                          + self._because(world, case))
            self.assertEqual(out.release_id, world.release,
                             self._because(world, case))

    def test_p5_every_rule_path_edge_EXISTS_with_that_type(self):
        for world, case, out in self._each():
            path = (out.rule_path if isinstance(out, Assignment)
                    else out.partial_path)
            for src, etype, dst in path:
                with self.conn.cursor() as cur:
                    cur.execute(
                        "SELECT count(*) FROM spine.graph_edges WHERE "
                        "tenant_id = %s AND release_id = %s AND src_node = %s "
                        "AND edge_type = %s AND dst_node = %s",
                        (world.tenant, world.release, src, etype, dst))
                    self.assertEqual(cur.fetchone()[0], 1,
                                     f"the recorded edge {src}-{etype}->{dst} "
                                     "is not in the release"
                                     + self._because(world, case))

    def test_p6_only_ROUTING_NEVER_edge_types_appear_in_a_rule_path(self):
        """Routing must never walk an edge impact reserves — and the set
        is read from the ontology, never listed here."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT name FROM spine.ontology_types WHERE "
                        "release_id = %s AND kind = 'edge' AND "
                        "meta->>'expands' = 'routing_never'", (ONTOLOGY,))
            allowed = {r[0] for r in cur.fetchall()} | {"scheduled_at"}
        for world, case, out in self._each():
            path = (out.rule_path if isinstance(out, Assignment)
                    else out.partial_path)
            for _src, etype, _dst in path:
                self.assertIn(etype, allowed,
                              "routing walked an edge the ontology reserves "
                              "for impact" + self._because(world, case))

    def test_p7_a_QUARANTINED_node_is_never_an_owner_or_on_the_path(self):
        """§6.1's quarantine as a PROPERTY, not a single witness. [H]"""
        for world, case, out in self._each():
            quarantined = set(world.hypothesis_nodes)
            if isinstance(out, Assignment):
                self.assertNotIn(out.owner_ref, quarantined,
                                 self._because(world, case))
                for s, _e, d in out.rule_path:
                    self.assertNotIn(s, quarantined, self._because(world, case))
                    self.assertNotIn(d, quarantined, self._because(world, case))
            else:
                for s, _e, d in out.partial_path:
                    self.assertNotIn(s, quarantined, self._because(world, case))
                    self.assertNotIn(d, quarantined, self._because(world, case))

    # ------------------------------- totality, termination (8-10) -------

    def test_p8_and_p9_resolution_TERMINATES_with_exactly_one_outcome(self):
        for world, case, out in self._each():
            self.assertIsInstance(out, (Assignment, RoutingException),
                                  self._because(world, case))

    def test_p10_every_named_entity_lands_in_EXACTLY_ONE_bucket(self):
        """**THIS SKIPPED EVERY ASSIGNMENT, and that skip was the
        defect.** The law says EVERY named entity lands in exactly one
        bucket; the property said it only of refusals, because
        `Assignment` carried no buckets to check. Writing `p18` honestly
        is what exposed it — the resolver computed `unknown` and dropped
        it on the success path, so a card naming an asset the release
        does not contain routed clean and said nothing. The skip is
        gone, and it is the resolver that changed to meet the law."""
        for world, case, out in self._each():
            both = set(out.reached) & set(out.unknown_entities)
            self.assertEqual(both, set(),
                             "an entity is both reached and unknown"
                             + self._because(world, case))
            self.assertEqual(
                set(out.reached) | set(out.unknown_entities),
                set(case["entities"]),
                "an entity fell into neither bucket"
                + self._because(world, case))

    # ------------------------------- the exception's honesty (11-12) ----

    def test_p11_an_exception_NEVER_names_an_owner(self):
        for world, case, out in self._each():
            if not isinstance(out, RoutingException):
                continue
            # **THE OUTCOME must name no owner. THE PATH may — and must
            # be allowed to.** My first version forbade any seat in the
            # partial path, and running it produced a stable
            # counterexample: an exception whose path legitimately ends
            # `route_to → seat-0`, because the owner WAS found and then
            # no seat in the chain answered the requested window.
            #
            # **My own two requirements were in tension and I did not
            # notice until it ran.** `RoutingException`'s docstring says
            # the partial path exists because "the path so far is the
            # half an operator can act on… the difference between 'we
            # could not route this' and 'we reached the elevator, found
            # no owning desk, and stopped'." Forbidding seats there would
            # delete exactly the information that sentence promises. The
            # law is about the outcome's FIELDS, not the path's contents.
            self.assertFalse(
                hasattr(out, "owner_ref"),
                "a RoutingException carries an owner_ref — it is naming "
                "the owner it declined to assign"
                + self._because(world, case))
            self.assertTrue(
                out.reason, "an exception with no stated reason explains "
                            "nothing to the operator it lands on"
                            + self._because(world, case))

    def _assert_the_path_IS_THE_WALK(self, path, world, case, what):
        """The recorded path is the walk that was actually taken.

        **NOTHING PINNED THIS, and a door proved it by padding a path
        with a DUPLICATE REAL HOP: every property stayed green.** `p5`
        asks whether each recorded edge EXISTS — a set question — so a
        path could contain real edges in an impossible order, the same
        edge twice, or an edge from a node the walk never reached, and
        the suite would call it a reason. §5.2 says the rule path is
        RECORDED so the decision can be replayed; a bag of real edges
        replays nothing.

        Two clauses, and both are true of a walk and false of a bag:
        **no hop repeats** (the resolver only walks simple paths — see
        `_chain`'s visited set), and **every hop starts where the walk
        had already arrived** — at a named entity, or at the destination
        of an earlier hop. The second is stated as "an EARLIER hop"
        rather than "the PREVIOUS hop" because `_one_hop` re-departs
        from the owner after the backup chain has walked away from it;
        demanding strict adjacency would fail correct paths, and a
        property that mis-states the law is a false alarm.
        """
        seen = set()
        arrived = set(case["entities"])
        for hop in path:
            src, _etype, dst = hop
            self.assertNotIn(hop, seen,
                             f"{what} records the same hop twice, so it is "
                             f"not the walk that was taken: {hop}"
                             + self._because(world, case))
            seen.add(hop)
            self.assertIn(src, arrived,
                          f"{what} departs from {src}, which the walk had "
                          "not reached — the path is a bag of edges, not a "
                          "route" + self._because(world, case))
            arrived.add(dst)

    def test_p12_the_partial_path_is_a_GENUINE_PREFIX_of_the_walk(self):
        """**WAS DECORATIVE, and a door said so.** It asserted only
        `isinstance(partial_path, tuple)` — a fact about the dataclass,
        true before the resolver ran. Its design intent (class 12) is
        that the partial path is "a genuine prefix of the walk that was
        attempted, not a reconstruction", and that is what it now
        measures. Edge EXISTENCE stays `p5`'s job for both branches;
        this one is about ORDER and REACHABILITY, which existence
        cannot see."""
        for world, case, out in self._each():
            if not isinstance(out, RoutingException):
                continue
            self._assert_the_path_IS_THE_WALK(
                out.partial_path, world, case, "the partial path")

    def test_p5b_the_rule_path_IS_THE_WALK_not_a_bag_of_real_edges(self):
        """Class 2 — "the rule path replays" — as a property. `p5` had
        the assignment branch covered for existence only; this is the
        half that makes a recorded reason replayable."""
        for world, case, out in self._each():
            if not isinstance(out, Assignment):
                continue
            self._assert_the_path_IS_THE_WALK(
                out.rule_path, world, case, "the rule path")

    # ------------------------------- clocks (13-16) ---------------------

    def test_p13_the_ack_deadline_is_always_AFTER_now(self):
        for world, case, out in self._each():
            if not isinstance(out, Assignment):
                continue
            self.assertGreater(out.ack_deadline, NOW,
                               self._because(world, case))

    def test_p14_the_sla_is_never_TIGHTER_than_the_ack_window(self):
        """Nobody may be required to finish before they must acknowledge."""
        for world, case, out in self._each():
            if not isinstance(out, Assignment):
                continue
            self.assertGreaterEqual(out.accepted_sla,
                                    out.ack_deadline - NOW,
                                    self._because(world, case))

    def test_p15_urgency_is_MONOTONE_on_the_same_path(self):
        for world, case, _out in self._each():
            got = {}
            for urgency in ("emergency", "urgent", "normal"):
                out = self._run(world, {**case, "urgency": urgency})
                if isinstance(out, Assignment):
                    got[urgency] = out.accepted_sla
            if len(got) == 3:
                self.assertLessEqual(got["emergency"], got["urgent"],
                                     self._because(world, case))
                self.assertLessEqual(got["urgent"], got["normal"],
                                     self._because(world, case))

    def test_p16_an_UNRECOGNISED_urgency_is_never_LOOSER_than_a_named_one(self):
        """Fail toward the safe direction, expressed as a property."""
        for world, case, _out in self._each():
            unknown = self._run(world,
                                {**case, "urgency": "an_urgency_no_policy_names"})
            normal = self._run(world, {**case, "urgency": "normal"})
            if isinstance(unknown, Assignment) and isinstance(normal, Assignment):
                self.assertLessEqual(unknown.accepted_sla, normal.accepted_sla,
                                     "an urgency nothing recognises bought a "
                                     "LOOSER deadline than a known one"
                                     + self._because(world, case))

    # ------------------------------- the calendar (17-18) ---------------

    def test_p17_the_owner_ANSWERS_in_the_window_or_has_no_rota(self):
        """[H] A closed desk owning a 2 a.m. card is a card nobody picks
        up until morning."""
        for world, case, out in self._each():
            if not isinstance(out, Assignment):
                continue
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT n.attrs->>'window' FROM spine.graph_edges e "
                    "JOIN spine.graph_nodes n ON n.tenant_id = e.tenant_id "
                    "AND n.release_id = e.release_id AND n.node_id = "
                    "e.dst_node WHERE e.tenant_id = %s AND e.release_id = %s "
                    "AND e.src_node = %s AND e.edge_type = 'scheduled_at'",
                    (world.tenant, world.release, out.owner_ref))
                rota = {r[0] for r in cur.fetchall()}
            if rota:
                self.assertIn(case["calendar_window"], rota,
                              "a seat with a rota was assigned outside it"
                              + self._because(world, case))

    def test_p18_the_window_changes_WHO_answers_never_WHAT_the_release_HOLDS(self):
        """**THE NAME PROMISED A LAW THAT IS NOT TRUE, and the body
        asserted one another property already guaranteed.**

        A door made a WHOLE WINDOW unresolvable and all 22 properties
        stayed green. This was why: the old name said the window never
        changes WHETHER a report resolves — which is simply false, since
        a rota may legitimately leave a window uncovered — and the body,
        knowing that, retreated to `day.release_id == night.release_id`,
        which is exactly `p20`. **A property that dares not assert its
        own name is a property that asserts nothing.**

        So it now measures the invariant that IS true: the calendar
        selects among ANSWERERS, and cannot touch what the release
        CONTAINS. `unknown_entities` is that content question — an
        entity absent from the release is absent at 3am and at noon —
        and it is the field an operator reads to know what the system
        could not see. If the window can change it, the calendar is
        reaching into the graph.

        A door noted (P3) that today `_partition_known` takes no window
        argument, so these equalities hold BY CONSTRUCTION — this
        property is a refactor tripwire, not a live discriminator, and
        it earns its place the day someone threads the calendar into
        partitioning. Named so nobody counts it as depth."""
        for world, case, _out in self._each():
            day = self._run(world, {**case, "calendar_window": "business_hours"})
            night = self._run(world, {**case, "calendar_window": "after_hours"})
            self.assertEqual(day.release_id, night.release_id,
                             self._because(world, case))
            self.assertEqual(
                set(day.unknown_entities), set(night.unknown_entities),
                "the calendar changed WHICH ENTITIES the release was found "
                "to contain — a window may pick a different answerer, never "
                "a different graph" + self._because(world, case))
            self.assertEqual(
                set(day.reached), set(night.reached),
                "the calendar changed which entities were reached"
                + self._because(world, case))

    # ------------------------------- isolation (19-20) [H] --------------

    def test_p19_no_node_from_ANOTHER_tenants_release_is_ever_returned(self):
        for world, case, out in self._each():
            own = set(world.seats) | set(world.entities) \
                | set(world.hypothesis_nodes)
            names = set()
            if isinstance(out, Assignment):
                names = {out.owner_ref, *out.backups}
                names |= {n for s, _e, d in out.rule_path for n in (s, d)}
            else:
                names |= {n for s, _e, d in out.partial_path for n in (s, d)}
            # **THE PREFIX IS WHAT MAKES A LEAK NAMEABLE.** Until this
            # commit every world called its seats `seat-0`, so another
            # tenant's `seat-0` subtracted cleanly against `own` and
            # this property could not detect the leak it is named for.
            # Now membership is a fact about the STRING: two clauses,
            # because `own` alone would miss a foreign node that
            # happened to share a name, and the prefix alone would miss
            # a node of THIS world that is not in the release.
            stray = {n for n in names if not n.startswith(world.prefix)}
            self.assertEqual(stray, set(),
                             f"nodes carrying another world's prefix "
                             f"appeared: {stray}" + self._because(world, case))
            foreign = {n for n in names
                       if not n.startswith((f"{world.prefix}policy-",
                                            f"{world.prefix}cal-"))} - own
            self.assertEqual(foreign, set(),
                             f"nodes from outside this tenant's release "
                             f"appeared: {foreign}" + self._because(world, case))

    def test_p20_every_returned_node_belongs_to_the_reported_release(self):
        for world, case, out in self._each():
            self.assertEqual(
                out.release_id, world.release,
                "the outcome reports a release other than the one in force"
                + self._because(world, case))

    def test_p21_the_NEWER_release_is_the_one_in_force(self):
        """**RELEASE SELECTION HAD ZERO COVERAGE**, which a door found
        by inverting `_release_in_force`'s `ORDER BY release_id DESC` to
        ASC and watching the suite stay green. One release per world
        meant there was never a choice to get wrong.

        Each world now carries a superseded release routing EVERY entity
        to a seat that exists nowhere else, so the inversion has a name
        rather than a symptom. And since the fourth door proved the id
        sort itself is not a recency order (v10 loses to v9 as strings),
        half the worlds name their releases so STRING ORDER AND
        RATIFICATION ORDER DISAGREE — a release picked by the wrong law
        now fails here even when both releases are perfectly coherent. Two assertions, because either alone can
        be satisfied by an accident: the release in force is the newer
        one, and the stale seat never appears anywhere in the outcome —
        an owner, a backup, or a hop."""
        for world, case, out in self._each():
            self.assertEqual(
                out.release_id, world.release,
                "the SUPERSEDED release was taken as the one in force"
                + self._because(world, case))
            path = (out.rule_path if isinstance(out, Assignment)
                    else out.partial_path)
            names = {n for s, _e, d in path for n in (s, d)}
            if isinstance(out, Assignment):
                names |= {out.owner_ref, *out.backups}
            self.assertNotIn(
                world.stale_seat, names,
                "a seat that exists only in the SUPERSEDED release was "
                "returned" + self._because(world, case))

    def test_p22_an_exceptions_REASON_tells_the_truth_about_its_PATH(self):
        """**THE FOURTH DOOR'S P1, as a law over the whole corpus.** The
        resolver used to seal ONE reason string for two different
        failures — "no duty seat owns this issue class" — and when an
        owner HAD been found and merely nobody answered the window, that
        sentence was false, sealed beside a partial path whose
        `route_to` hop affirms the owner it denies. p11 only ever
        checked the reason was TRUTHY: the shape of the question, never
        its truth.

        The discriminator is the path itself: `_first_owner` appends a
        `route_to` hop exactly when it finds an owner. Both directions,
        over every organically generated exception — and then over the
        DETERMINISTIC gap fixture every world carries, because the
        organic corpus produced the rota-gap shape in ONE world of 24
        and a property that barely runs is barely a property."""
        no_owner = 0
        for world, case, out in self._each():
            if not isinstance(out, RoutingException):
                continue
            reached_an_owner = any(e == "route_to"
                                   for _s, e, _d in out.partial_path)
            if reached_an_owner:
                self.assertNotIn(
                    "no duty seat owns", out.reason,
                    "the reason claims NO OWNER EXISTS while the sealed "
                    "path's route_to hop names the owner that was reached"
                    + self._because(world, case))
                self.assertIn("rota gap", out.reason,
                              self._because(world, case))
            else:
                no_owner += 1
                self.assertIn("no duty seat owns", out.reason,
                              self._because(world, case))
                self.assertNotIn("rota gap", out.reason,
                                 self._because(world, case))
        # The organic no-owner flavor must actually occur (denominator:
        # the 24-world corpus; measured 17 on the pinned seeds — the
        # floor sits far below so legitimate drift hits the outcome-mix
        # guard first).
        self.assertGreaterEqual(no_owner, 3,
                                f"only {no_owner} no-owner exceptions in "
                                "the corpus")
        # The gap fixture: every world, both sides. After hours the
        # fully day-scheduled chain refuses WITH THE TRUE REASON and
        # with the owner it reached on the sealed path; in business
        # hours the SAME chain resolves — a probe that only ever
        # refused would be measuring a broken fixture, not a reason.
        for world in self.worlds:
            gap_case = {"issue_class": "utility.lighting",
                        "entities": [world.gap_asset],
                        "urgency": "normal",
                        "calendar_window": "after_hours"}
            out = self._run(world, gap_case)
            self.assertIsInstance(out, RoutingException,
                                  self._because(world, gap_case))
            self.assertIn("rota gap", out.reason,
                          "an owner was reached and the reason does not "
                          "name the rota gap" + self._because(world, gap_case))
            self.assertNotIn("no duty seat owns", out.reason,
                             self._because(world, gap_case))
            self.assertTrue(
                any(e == "route_to" for _s, e, _d in out.partial_path),
                "the gap probe's path lost its route_to hop — the "
                "fixture no longer measures owner-found-window-closed"
                + self._because(world, gap_case))
            day = self._run(world, {**gap_case,
                                    "calendar_window": "business_hours"})
            self.assertIsInstance(
                day, Assignment,
                "the gap chain cannot resolve even in ITS OWN window — "
                "the probe is a broken fixture, not a rota gap"
                + self._because(world, gap_case))

    # ------------------------------- the honest gap ---------------------

    def test_the_depth_is_BELOW_the_ratified_floor_TRIPWIRE(self):
        """**THIS ASSERTS A DEFICIENCY ON PURPOSE and must go RED the day
        the depth is raised.** D-058 ratified 2,000 examples per property
        in CI and 20,000 at signoff, across 24 generator axes with
        pairwise and strength-3 covering arrays on the harm-critical
        eight. This suite runs far fewer, on fewer axes, with no covering
        arrays at all.

        Recording that as a passing test would be the exact defect this
        campaign keeps finding: a green tick standing in for a floor.
        When someone raises `EXAMPLES_PER_PROPERTY`, this test fails and
        tells them what else the floor still demands.
        """
        self.assertLess(
            EXAMPLES_PER_PROPERTY, RATIFIED_EXAMPLES_PER_PROPERTY,
            f"the CI depth now meets or exceeds the ratified "
            f"{RATIFIED_EXAMPLES_PER_PROPERTY}/property. Good — now delete "
            f"this tripwire and discharge the rest of the floor: "
            f"{RATIFIED_SIGNOFF_EXAMPLES}/property at signoff, "
            f"{RATIFIED_GENERATOR_AXES} generator axes, pairwise + "
            "strength-3 covering arrays on the harm-critical eight, and "
            "≥20 explicit edge examples per property. And the four "
            "REACH classes remain owed to §5.5, which does not exist.")


if __name__ == "__main__":
    unittest.main()
