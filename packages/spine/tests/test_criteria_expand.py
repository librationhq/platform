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
from datetime import datetime, timedelta, timezone

from packages.spine.criteria.people import (
    NO_DOUBT_EXPANSION_CEILING, NO_MAGNITUDE_SEEDS, dedupe,
    resolve_people, seal_assessment)
from packages.spine.criteria.expand import expand, expansion_rules  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

#: A fixed instant. The seal refuses a naive datetime, and
#: `spine.memberships.as_of` is `timestamptz`.
_NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)
T1 = db_util.TENANT
RELEASE = "meridian-ridge-graph/v1"
#: doubt-F1's own release (`TheMarginsWholeValueDomain` below) — separate
#: because `spine.graph_edges` is INSERT-only and its edges must not widen
#: this file's other reach sets.
F1_RELEASE = "meridian-ridge-graph/v1-f1-margin"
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
                         "space-far-wing", "space-unnamed-adjacency"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s)",
                    (T1, RELEASE, cls.ontology, node, node, prov))
            # `attrs->>'relation'` is where an adjacency says WHICH
            # adjacency it is — the ontology's `relations` key lists the
            # legal values, the EDGE carries the actual one.
            for etype, src, dst, attrs in (
                    # fwd: contains
                    ("contains", "space-aspen-3f", "room-301", "{}"),
                    ("contains", "room-301", "room-302", "{}"),
                    # doubt_only: adjacent_to — §5.5's floor below
                    ("adjacent_to", "space-aspen-3f", "space-aspen-2f",
                     '{"relation": "below"}'),
                    # rev: depends_on is followed dst→src
                    ("depends_on", "route-north-accessible",
                     "asset-elevator-a", "{}"),
                    # routing_never: an OWNERSHIP edge. Traversing it for
                    # impact would make a manager an affected person.
                    ("escalates_to", "space-aspen-3f", "seat-facilities-mgr", "{}"),
                    # none: connects_to must not expand
                    ("connects_to", "space-aspen-3f", "space-far-wing", "{}"),
                    # BOTH WAYS to room-301: a certain `contains` and a
                    # doubtful `adjacent_to`. Seeded here rather than
                    # inside a test because `spine.graph_edges` is
                    # INSERT-ONLY (0031, ENABLE ALWAYS) — a test that
                    # mutates a ratified registry cannot clean up after
                    # itself and poisons every sibling that follows.
                    ("adjacent_to", "space-aspen-3f", "room-301",
                     '{"relation": "shares_wall"}'),
                    # **C5-9's SHAPE, AND IT IS WHAT THE SCHEMA ALLOWS.**
                    # `spine.graph_edges.attrs` is `jsonb NOT NULL
                    # DEFAULT '{}'` with NO constraint requiring a
                    # `relation` key (0031), so a lawful `adjacent_to`
                    # row that names no relation is an ordinary
                    # ingestion product — a floor plan that records the
                    # adjacency and not its kind. Two of them, because
                    # the pair discriminates FOLLOWED-and-recorded from
                    # recorded-for-anything-the-margin-touched:
                    #   3f → space-unnamed-adjacency reaches a node
                    #        NOTHING ELSE reaches;
                    #   301 → 302 reaches a node the ratified `contains`
                    #        already claimed one edge earlier.
                    ("adjacent_to", "space-aspen-3f",
                     "space-unnamed-adjacency", "{}"),
                    ("adjacent_to", "room-301", "room-302", "{}")):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',%s,%s)",
                    (T1, RELEASE, cls.ontology, etype, src, dst, prov,
                     attrs))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _expand(self, seeds, depth, doubt=False, doubt_relations=None):
        with self.conn.cursor() as cur:
            return expand(cur, tenant_id=T1, release_id=RELEASE,
                          ontology_release=self.ontology, seeds=seeds,
                          max_depth=depth, doubt=doubt,
                          doubt_relations=doubt_relations)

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
        # The EDGE as stored — (src, type, dst) — not the direction we
        # walked it. A door noted a `rev` traversal recording
        # `depends_on:route` while the row reads
        # `route --depends_on--> elevator`, leaving an auditor unable to
        # reconstruct the edge from the trace.
        self.assertEqual(deep.path,
                         (("space-aspen-3f", "contains", "room-301"),
                          ("room-301", "contains", "room-302")))
        # …and a REV traversal records the edge in its stored direction,
        # not the walk's.
        rev = self._expand(["asset-elevator-a"], depth=1)
        route = [r for r in rev.reached
                 if r.node == "route-north-accessible"][0]
        self.assertEqual(route.path,
                         (("route-north-accessible", "depends_on",
                           "asset-elevator-a"),))
        self.assertIn(("contains", "fwd"), full.rules_applied,
                      "the rules actually applied are not recorded, so a "
                      "snapshot cannot say which law produced this set")

    def test_AN_EMPTY_RULE_SET_REFUSES_INSTEAD_OF_RETURNING_THE_SEEDS(self):
        """A release ratifying no edge rules would expand nothing and
        look like a complete assessment of a campus with no dependencies
        — the silent-zero shape §5.5 forbids for `coverage_gap`."""
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError):
                expand(cur, tenant_id=T1, release_id=RELEASE,
                       ontology_release="no-such-ontology/v0",
                       seeds=["space-aspen-3f"], max_depth=2)

    # ── THE INPUT BOUNDARY A DOOR FOUND MISSING ENTIRELY ─────────────
    def test_A_SEED_THE_RELEASE_NEVER_HEARD_OF_IS_NAMED_NOT_SWALLOWED(self):
        """**A door seeded a model's CONJECTURE and a TYPO.** Both
        entered `reached` indistinguishable from real entities, both
        expanded to nothing, and the result said
        `truncated_at_depth=False` — a complete-looking assessment of a
        campus. `0033` exists precisely to keep a `hypothesis` out of
        criteria evaluation, and `resolve.py::_partition_known` already
        had this check against this same gated view."""
        got = self._expand(["space-aspen-3f", "ghost-typo-9"], depth=2)
        self.assertEqual(got.unknown_seeds, ("ghost-typo-9",))
        self.assertNotIn("ghost-typo-9", set(got.nodes),
                         "a name the release never heard of is in the "
                         "affected set, wearing an empty path")
        self.assertIn("room-301", set(got.nodes),
                      "the real seed stopped expanding too")

    def test_A_WRONG_RELEASE_OR_TENANT_REFUSES_INSTEAD_OF_LOOKING_COMPLETE(self):
        """`graph.*` belts on `spine.current_tenant()`, which is NULL
        when the GUC is unset — so a forgotten `SET app.tenant_id` made
        every edge query return zero rows while the result claimed no
        truncation. A door measured both axes."""
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError):
                expand(cur, tenant_id=T1, release_id="no-such-release/v9",
                       ontology_release=self.ontology,
                       seeds=["space-aspen-3f"], max_depth=2)
        other = "00000000-0000-4000-8000-0000000000ff"
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError):
                expand(cur, tenant_id=other, release_id=RELEASE,
                       ontology_release=self.ontology,
                       seeds=["space-aspen-3f"], max_depth=2)
        with self.assertRaises(ValueError):
            self._expand([], depth=2)

    def test_A_MARK_THE_ENGINE_CANNOT_HONOUR_REFUSES(self):
        """A door ratified `fwd_bidirectional` and an edge with NO mark;
        both were silently not traversed, `rules_applied` empty, no
        word. `0052` widened the view so a new KEY could not be silently
        dropped — and the MARK, which is what actually decides
        traversal, still could be.

        Ratified under its OWN release id: `spine.ontology_types` is
        INSERT-ONLY (`0005`, ENABLE ALWAYS), so a probe row cannot be
        cleaned up and would poison every sibling test. A fresh release
        is read by nothing else."""
        probe = "probe-ontology-unknown-mark/v0"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'ontology','founder (G-19)',"
                "'2026-08-04','probe: a mark the engine cannot honour') "
                "ON CONFLICT DO NOTHING", (probe,))
            for name, meta in (("probe_sideways", '{"expands": "sideways"}'),
                               ("probe_unmarked", '{}')):
                cur.execute(
                    "INSERT INTO spine.ontology_types (release_id, kind, "
                    "name, meta) VALUES (%s,'edge',%s,%s)",
                    (probe, name, meta))
            for bad in ("probe_sideways", "probe_unmarked"):
                with self.subTest(edge_type=bad):
                    with self.assertRaises(ValueError):
                        expansion_rules(cur, probe)
                        raise AssertionError("no refusal")
            # THE ANCHOR: the REAL ontology still loads, or the refusal
            # above is about something other than the unknown mark.
            self.assertIn("contains", expansion_rules(cur, self.ontology))

    def test_A_COMPLETE_ASSESSMENT_DOES_NOT_RAISE_A_FALSE_TRUNCATION(self):
        """§5.5 puts the floor-4 stale-escalation clock on this marker,
        and that clock escalates up the tenant's named chain when
        unworked. A door found a LEAF frontier and a fully-explored
        CYCLE both reported as truncations — an operator sent to look at
        a complete assessment."""
        leaf = self._expand(["room-301"], depth=1)
        self.assertIn("room-302", set(leaf.nodes))
        self.assertFalse(leaf.truncated_at_depth,
                         "the bound was reported hit where nothing lay "
                         "beyond the frontier")
        # …and the ANCHOR: a bound that really does cut still reports.
        self.assertTrue(self._expand(["space-aspen-3f"],
                                     depth=1).truncated_at_depth)

    def test_A_CERTAIN_PATH_IS_NOT_LABELLED_A_DOUBT_INCLUSION(self):
        """A door found `adjacent_to` < `contains` alphabetically, so a
        node reachable BOTH ways was always claimed by the doubt edge
        and `seen` blocked the certain path from correcting it. An
        entity a ratified `contains` puts in the set was presented as a
        cautious inclusion — exactly the handle an operator narrowing
        would grip. `room-301` is reachable both ways in the fixture."""
        got = self._expand(["space-aspen-3f"], depth=1, doubt=True)
        room = [r for r in got.reached if r.node == "room-301"][0]
        self.assertFalse(
            room.under_doubt,
            "a ratified `contains` edge reaches this room, so it is a "
            "CERTAIN inclusion — labelling it a doubt inclusion hands an "
            "operator a reason to narrow")
        self.assertEqual(room.path[0][1], "contains")
        # …and the ANCHOR: a node reachable ONLY through doubt still
        # carries the flag, or this witness is measuring nothing.
        below = [r for r in got.reached if r.node == "space-aspen-2f"][0]
        self.assertTrue(below.under_doubt)

    def test_A_DOUBT_MARGIN_NOBODY_RATIFIED_IS_REFUSED(self):
        """§5.5's worked example is *"water intrusion: include floor
        below"*, and `adjacent_to` carries `relations: [below, above,
        shares_wall, shares_chase, same_surface]`. **That key is the
        LEGAL SET, not a per-issue rule** — the issue-class → relations
        mapping exists NOWHERE in this repo, so the caller supplies the
        relations its rule chose and the engine refuses one the ontology
        never ratified. A margin nobody ratified is an audience widened
        by a rule that does not exist."""
        with self.assertRaises(ValueError):
            self._expand(["space-aspen-3f"], depth=1, doubt=True,
                         doubt_relations=("underneath-ish",))
        # …and a RATIFIED one is accepted, or the refusal proves nothing.
        self._expand(["space-aspen-3f"], depth=1, doubt=True,
                     doubt_relations=("below",))

    def test_THE_DOUBT_MARGIN_NARROWS_TO_THE_RELATIONS_ASKED_FOR(self):
        """`0052` widened the view to carry `relations`, and a door
        found NOTHING READ IT — the engine followed every `adjacent_to`
        edge regardless. The L6 entry's "necessary" was true of the
        plumbing and not of the law. It is read now."""
        got = self._expand(["space-aspen-3f"], depth=1, doubt=True,
                           doubt_relations=("shares_wall",))
        self.assertNotIn("space-aspen-2f", set(got.nodes),
                         "the floor BELOW came in on a shares_wall "
                         "margin — the relations filter is not applied")
        below = self._expand(["space-aspen-3f"], depth=1, doubt=True,
                             doubt_relations=("below",))
        self.assertIn("space-aspen-2f", set(below.nodes))
        # …and no filter at all keeps §5.5's inclusion-at-the-margin.
        self.assertIn("space-aspen-2f",
                      set(self._expand(["space-aspen-3f"], depth=1,
                                       doubt=True).nodes))

    def test_AN_UNNAMED_ADJACENCY_AT_THE_MARGIN_IS_FOLLOWED_AND_SAYS_SO(self):
        """**THE FOUNDER'S C5-9 RULING, VERBATIM:** *"§5.5's default
        wins at the margin: an unnamed adjacency is FOLLOWED and the
        trace records that it was included WITHOUT a named relation.
        Errs toward reaching a person."*

        **THE DEFECT IT CURES.** The relations filter was
        `attrs->>'relation' = ANY(%s)`, and SQL's `= ANY` is FALSE
        against NULL — so a lawful adjacency naming no relation was
        dropped with no marker, no `unfollowed` entry, and no record of
        any kind. §5.5 says *"inclusion is the default at the margin"*
        and *"narrowing without an operator act is forbidden here in
        every form"*: the drop was a silent narrowing of WHO IS
        NOTIFIED, decided by an absent jsonb key.

        **THE PERSON IS THE POINT**, so this witness carries one all
        the way through step 3 rather than stopping at a node id.

        **WHY THE RECORD IS NODE-SCOPED AND RIDES BESIDE `unfollowed`
        RATHER THAN AS A FIFTH FLAG ON `Person`:** the fact is about
        the EDGE that put an entity in the set, and `Person`'s four
        flags each carry a ruled per-axis aggregation (`under_doubt`
        ANDs, `high_need` ORs) that nobody has ruled for this one.
        `unfollowed`/`unknown_seeds` are the shape that already exists
        for "a §5.5 fact about the traversal, sealed with the
        assessment", so this joins them and invents nothing.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,'member-c5-9',"
                "'space-unnamed-adjacency','residence',%s,'sis.housing',"
                "%s,%s)",
                (T1, _NOW - timedelta(days=30), _NOW - timedelta(hours=1),
                 _NOW))
        # A caller whose (step 2, unbuilt) rule chose ONE relation —
        # §5.5's own worked example, "water intrusion: include floor
        # below". The adjacency that names nothing is not `below`, and
        # under the old filter that is exactly why it vanished.
        got = self._expand(["space-aspen-3f"], depth=1, doubt=True,
                           doubt_relations=("below",))
        self.assertIn(
            "space-unnamed-adjacency", set(got.nodes),
            "a lawful adjacency that names no relation was DROPPED at "
            "the margin — §5.5's default is inclusion, and the ruling "
            "makes the unnamed case follow it")
        # …and the RECORD, which is the half a reader can act on: not
        # an absence, a fact.
        self.assertEqual(
            ("space-unnamed-adjacency",),
            got.included_without_named_relation,
            "the entity was included and the record does not say it "
            "came in WITHOUT a named relation — an operator narrowing "
            "cannot tell it from a ratified `below`")
        # THE NEGATIVE, in the same breath: the ruling widens the
        # UNNAMED case and NOT the filter. `space-aspen-2f` names
        # `below` and IS asked for; `room-301`'s `shares_wall` is not
        # asked for and is reached only by the certain `contains`.
        self.assertIn("space-aspen-2f", set(got.nodes))
        self.assertNotIn("space-aspen-2f", got.included_without_named_relation,
                         "a NAMED relation was recorded as unnamed")
        # **THE ISOLATING ANCHOR: recorded only where the unnamed edge
        # actually PUT the entity in the set.** `room-302` carries an
        # unnamed adjacency from `room-301` AND a ratified `contains`
        # from it; certain edges are walked first, so the `contains`
        # claims it. Claiming it here would repeat, one field over, the
        # defect a door already cured for `under_doubt`: presenting an
        # entity a ratified edge reached as a cautious inclusion.
        deep = self._expand(["space-aspen-3f"], depth=2, doubt=True,
                            doubt_relations=("below",))
        self.assertIn("room-302", set(deep.nodes))
        self.assertNotIn(
            "room-302", deep.included_without_named_relation,
            "a ratified `contains` put this entity in the set — the "
            "unnamed adjacency recorded a claim it did not decide")
        # AN ABSENCE MUST NOT LIE: with NO filter at all nothing was at
        # risk of being dropped, but the edge still named no relation.
        # A record that spoke only under a filter would read "no
        # unnamed adjacency was followed" on a run where one was.
        wide = self._expand(["space-aspen-3f"], depth=1, doubt=True)
        self.assertEqual(("space-unnamed-adjacency",),
                         wide.included_without_named_relation)
        # …and with the margin OFF the edge is not walked at all, so
        # the field is empty because nothing happened — not because the
        # record is a constant.
        off = self._expand(["space-aspen-3f"], depth=1)
        self.assertNotIn("space-unnamed-adjacency", set(off.nodes))
        self.assertEqual((), off.included_without_named_relation)
        # ── AND THE PERSON, THROUGH STEP 3 AND INTO THE STAGED ROW ──
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                        "VALUES (%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            audience = resolve_people(
                cur, tenant_id=T1, card_id=card, expansion=got,
                window_start=_NOW - timedelta(days=1),
                window_end=_NOW + timedelta(days=1), now=_NOW,
                freshness_threshold=timedelta(days=2))
        audience = dedupe(audience)
        self.assertIn(
            "member-c5-9", {p.member_ref for p in audience.people},
            "the margin's default reached nobody — the person on the "
            "unnamed adjacency is who this ruling is about")
        self.assertEqual(("space-unnamed-adjacency",),
                         audience.included_without_named_relation,
                         "step 1's record died at step 3, the seam a "
                         "door already found broken for the other "
                         "visible narrowings")
        seal_assessment(
            self.conn, audience=audience, criteria_version="criteria/v1",
            registry_thresholds={
                "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING})
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = 'impact.assessed' AND card_id = %s",
                        (card,))
            payload = cur.fetchone()[0]
        self.assertEqual(
            ["space-unnamed-adjacency"],
            payload["included_without_named_relation"],
            "the staged row cannot say the margin's default was what "
            "reached this person. **CORRECTED 2026-08-21 (the "
            "doubt-margin pass, F3): the old wording said `spine."
            "impact_snapshots` and the staged event are INSERT-only, "
            "so it never will — and neither half held.** Measured: "
            "`spine.event_staging` carries NO insert-only trigger "
            "(0002 creates the table; the 23 `*_insert_only` triggers "
            "in the corpus do not include it), `store/fold.py:283,308` "
            "UPDATEs it (`SET folded = true`), and six test modules "
            "DELETE from it (four by a literal `DELETE FROM "
            "spine.event_staging`; `test_api.py` and `test_drain_worker.py` "
            "inside an f-string loop over a table tuple — the door's B2: "
            "the first draft said five). And `spine.impact_snapshots` — which IS "
            "insert-only (0006, ENABLE ALWAYS) — has no "
            "`included_without_named_relation` column at all, so its "
            "immutability was never what protected this field. What "
            "does: the payload folds into `spine.events`, which is "
            "insert-only under 0002's ENABLE ALWAYS trigger. Permanence "
            "begins at the FOLD, not at the staging INSERT.")
        # CORRECTION 2026-10-13 (STAGING-1, maker 5100; door 5102's A3), to
        # the message above, which describes the tree of 2026-08-21: since
        # migration 0129 (number provisional) `spine.event_staging` carries
        # a keeper, `staging_rows_are_kept` / `staging_never_truncated` — no
        # UPDATE but the fold's flip of `folded` false -> true, no DELETE,
        # no TRUNCATE, for every writer short of the owner's DISABLE TRIGGER
        # and a superuser — and no test module deletes from it any more.
        # "Permanence begins at the FOLD" stands for the chain (ruling 262);
        # the staged copy is now kept from its INSERT too. Prose only: the
        # assertion above is unchanged.

    def test_A_DOUBT_EDGE_IS_TRAVERSED_BOTH_WAYS(self):
        """Stated, not guessed: an adjacency relates two spaces whichever
        way the row was written, and §5.5 makes inclusion the default at
        the margin. The first version walked doubt edges `fwd` by an
        undocumented guess — in the module that refused to guess a
        direction for `terminal`."""
        got = self._expand(["space-aspen-2f"], depth=1, doubt=True)
        self.assertIn("space-aspen-3f", set(got.nodes),
                      "the adjacency is only reachable from the end the "
                      "row happens to be written from")

    def test_THE_LAW_IS_RECORDED_NOT_ONLY_THE_OUTCOME(self):
        """A door found `rules_applied` empty on every silent-narrowing
        case: the object could say which laws FIRED and not which law
        produced it. A snapshot needs both, plus the releases."""
        got = self._expand(["space-aspen-3f"], depth=1)
        self.assertIn(("contains", "fwd"), got.rules_applied)
        considered = dict(got.rules_considered)
        self.assertIn("escalates_to", considered,
                      "the record of the law in force is empty")
        self.assertEqual(considered["escalates_to"], "routing_never",
                         "a rule in force is missing from the record")
        self.assertNotIn("escalates_to", dict(got.rules_applied))
        self.assertEqual(got.release_id, RELEASE)
        self.assertEqual(got.ontology_release, self.ontology)

    def test_THE_BOUND_THE_TRAVERSAL_RAN_WITH_IS_THE_BOUND_SEALED(self):
        """**THE SEAM A DOOR BROKE WITH A SABOTAGE THAT SURVIVED.** It
        replaced `resolve_people`'s `thresholds=dict(expansion.thresholds)`
        with a hardcoded set no traversal ever consumed — depth 999,
        doubt on — and 81 tests stayed green. The seal's witnesses build
        their thresholds BY HAND, the expand witnesses stop at what
        `expand()` RETURNS, and nothing ran the chain, so the piece's
        whole thesis ("the step that consumes a threshold records it")
        rested on a link no test held.

        This is that link: a real traversal, its real result carried
        through resolution and dedupe, into the immutable row — and the
        bound sealed must be the bound the traversal ran with."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,'member-e2e','room-301',"
                "'residence',%s,'sis.housing',%s,%s)",
                (T1, _NOW - timedelta(days=30), _NOW - timedelta(hours=1),
                 _NOW))
        # **BOTH HALVES OF WHAT THE TRAVERSAL RECORDS, and the doubt
        # half is here because a door's second sabotage survived the
        # first version.** It pinned `depth_bound` and then asserted
        # only `assertFalse(sealed["doubt_expansion"]["doubt"])` — a
        # NEGATIVE that a hardcoded constant satisfies. Replacing the
        # doubt half at the seam with a frozen `{"doubt": False,
        # "relations": None}` left 86 tests green, so a real margin
        # expansion sealed permanently as "no doubt expansion ran, no
        # relation filter applied". §5.5 makes narrowing a floor-1
        # verdict and `Person.under_doubt` is "a handle an operator
        # narrowing would grip": an operator reading the immutable
        # record could not tell a cautious audience from a certain one.
        #
        # **A FRESH CARD PER RUN**, so the read needs no ordering at
        # all — the first version selected `ORDER BY created_at DESC`
        # across seals on one card, and `created_at` is transaction-start
        # time, which is tie-breakable in principle. A proof-witness
        # should not depend on a planner.
        for depth, doubt, relations in ((1, False, None),
                                        (2, False, None),
                                        (2, True, None),
                                        (2, True, ("below",))):
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                            "VALUES (%s,'triaged') RETURNING card_id", (T1,))
                card = str(cur.fetchone()[0])
            got = self._expand(["space-aspen-3f"], depth, doubt=doubt,
                               doubt_relations=relations)
            with self.conn.cursor() as cur:
                audience = resolve_people(
                    cur, tenant_id=T1, card_id=card, expansion=got,
                    window_start=_NOW - timedelta(days=1),
                    window_end=_NOW + timedelta(days=1), now=_NOW,
                    freshness_threshold=timedelta(days=2))
            seal_assessment(
                self.conn, audience=dedupe(audience),
                criteria_version="criteria/v1",
                registry_thresholds={
                    "magnitude_seeds": NO_MAGNITUDE_SEEDS,
                    "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING})
            with self.conn.cursor() as cur:
                cur.execute("SELECT threshold_versions FROM "
                            "spine.impact_snapshots WHERE card_id = %s",
                            (card,))
                sealed, = cur.fetchone()
            self.assertEqual(
                sealed["depth_bound"], depth,
                "the sealed depth bound is not the one this traversal "
                "consumed — the sealed row describes a computation that "
                "never happened, permanently")
            self.assertEqual(
                sealed["doubt_expansion"],
                {"doubt": doubt,
                 "relations": list(relations) if relations else None},
                "the sealed doubt expansion is not the one this "
                "traversal ran with — an operator cannot tell a "
                "cautious audience from a certain one")

    def test_THE_RESULT_RECORDS_THE_BOUNDS_THE_TRAVERSAL_CONSUMED(self):
        """§5.6 seals *"the full Registry-threshold version set the
        computation consumed (depth bound, doubt-expansion ceiling …) —
        a threshold retuned between approval and replay must break the
        digest, or byte-reproducibility is a fiction."*

        **THESE WERE PARAMETERS THAT NEVER APPEARED IN THE RESULT**, so
        a depth bound retuned from 3 to 2 replayed as a smaller audience
        with nothing in the sealed row to say a threshold had moved.
        **Two sabotages of the fix survived before this existed**: the
        seal's witnesses build their thresholds by hand, so nothing
        connected what `expand()` consumed to what got sealed. The step
        that consumes a threshold is the step that must record it, and
        this is where that is checked."""
        for depth in (0, 2, 5):
            got = self._expand(["space-a"], depth)
            self.assertEqual(got.thresholds["depth_bound"], depth,
                             "the result records a depth bound the "
                             "traversal did not run with")

    def test_AN_UNRESTRICTED_MARGIN_IS_NOT_AN_EMPTY_ONE(self):
        """`doubt_relations=None` means EVERY ratified relation — a
        materially wider audience than a named list, and wider still
        than none. If the record flattened `None` into `[]`, a margin
        retuned from `["below"]` to unrestricted would replay bigger
        with the sealed row claiming the same bound.

        **This is `doubt_expansion`, NOT §5.6's "doubt-expansion
        ceiling".** A door refused the first version for filing the
        switch under the ratified ceiling's name: that ceiling is
        GROUNDWORK §7d row 9 (10% of tenant population, D-048), nothing
        here measures a population, and the misfiling silently satisfied
        the seal's referee for a threshold that should have been refused
        as absent."""
        wide = self._expand(["space-a"], 2, doubt=True)
        narrow = self._expand(["space-a"], 2, doubt=True,
                              doubt_relations=("below",))
        off = self._expand(["space-a"], 2)
        self.assertIsNone(
            wide.thresholds["doubt_expansion"]["relations"],
            "an unrestricted margin recorded itself as a list, which "
            "reads as a narrowing nobody applied")
        self.assertEqual(
            narrow.thresholds["doubt_expansion"]["relations"],
            ["below"])
        self.assertNotEqual(wide.thresholds["doubt_expansion"],
                            narrow.thresholds["doubt_expansion"])
        self.assertFalse(
            off.thresholds["doubt_expansion"]["doubt"],
            "a run with no doubt expansion recorded one")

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
        # **THE REGEX REQUIRED `[a-z_]+` AFTER THE DOT, AND A DOOR
        # WALKED PAST IT WITH AN F-STRING** — `f"… FROM spine.{_t}"`
        # splits into `Constant("… FROM spine.")` + `FormattedValue`, so
        # nothing followed the dot and nothing matched. **The module's
        # own SQL is written as interpolated f-strings**, so this was
        # not a contrived attack; it was the file's house style. The
        # schema name alone is the tell now.
        offenders = sorted({frag[m.start():m.start() + 40]
                            for frag in sql
                            for m in re.finditer(r"\bspine\.", frag)})
        # `spine.current_tenant()` is a FUNCTION — the tenancy anchor
        # every RLS policy in the system calls — not a relation, and it
        # returns no campus data. It is excluded BY NAME, which needs an
        # anchor proving why: the CATALOG is asked whether it is a
        # function and whether any relation wears that name. An
        # exclusion by name without an anchor is how a base table gets
        # waved through later under a familiar-looking prefix.
        allowed_functions = {"spine.current_tenant"}
        with self.conn.cursor() as cur:
            for fn in sorted(allowed_functions):
                cur.execute("SELECT count(*) FROM pg_proc p JOIN pg_namespace n "
                            "ON n.oid = p.pronamespace WHERE n.nspname || '.' "
                            "|| p.proname = %s", (fn,))
                self.assertEqual(cur.fetchone()[0], 1,
                                 f"{fn} is not a function, so excluding it "
                                 "from the base-table law is unjustified")
                cur.execute("SELECT to_regclass(%s) IS NULL", (fn,))
                self.assertTrue(cur.fetchone()[0],
                                f"{fn} names a RELATION as well — the "
                                "exclusion would wave a table through")
        offenders = [o for o in offenders
                     if not any(o.startswith(fn + "(")
                                for fn in allowed_functions)]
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
        # **EXACT EQUALITY LET A DOOR SMUGGLE FOUR EDGE TYPES IN ONE
        # STRING** — `"member_of;occupies;uses_route;uses_service"
        # .split(";")` is not EQUAL to any edge type, so the check
        # passed while the engine skipped them by name. Containment is
        # the law: an edge type's name has no business appearing
        # anywhere in this module's code, however it is later chopped up.
        # Docstrings are subtracted so prose may still explain the rules.
        tree = ast.parse(SOURCE)
        docstrings = {ast.get_docstring(n, clean=False)
                      for n in ast.walk(tree)
                      if isinstance(n, (ast.Module, ast.ClassDef,
                                        ast.FunctionDef, ast.AsyncFunctionDef))}
        literals = [n.value for n in ast.walk(tree)
                    if isinstance(n, ast.Constant) and isinstance(n.value, str)
                    and n.value not in docstrings]
        smuggled = sorted({e for e in edge_types
                           for lit in literals if e in lit})
        self.assertEqual(
            [], smuggled,
            f"the engine names {smuggled} in its own source. The rules "
            "are the ontology's; a literal here is a hand-maintained "
            "list wearing a law's clothes")

    # ── THE THIRD SWEEP'S CURES ──────────────────────────────────────
    def test_AN_EMPTY_RULE_SET_REFUSES_ON_A_RELEASE_THAT_EXISTS(self):
        """**THE SIBLING NAMED A RELEASE THAT DOES NOT EXIST, so the
        refusal it witnessed was the RELEASE check three lines up.**
        `AN_EMPTY_RULE_SET_REFUSES_INSTEAD_OF_RETURNING_THE_SEEDS` passes
        `ontology_release="no-such-ontology/v0"` against a real
        `release_id`, and `expand()` refuses that pair at
        `graph.releases` before `expansion_rules` is ever called —
        `if not rules:` can be deleted whole with that witness green.
        The suite proved that SOMETHING refuses, never that this leg
        does.

        The reachable shape is a graph release the tenant CAN see, whose
        pinned ontology ratifies entity types and no edge ones — which is
        exactly what a first ingestion of a campus looks like before the
        edge law lands. Without this leg that walk returns the seeds and
        reports a complete assessment of a campus with no dependencies."""
        onto, graph = "edgeless-ontology/v0", "edgeless-graph/v0"
        with self.conn.cursor() as cur:
            for rid, kind in ((onto, "ontology"), (graph, "graph")):
                cur.execute(
                    "INSERT INTO spine.releases (release_id, kind, "
                    "ratified_by, ratified_at, note) VALUES "
                    "(%s,%s,'founder (sweep 3)','2026-08-14',%s) "
                    "ON CONFLICT DO NOTHING", (rid, kind, "edgeless fixture"))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s) "
                "ON CONFLICT DO NOTHING",
                (T1, graph, onto, '{"source": "edgeless fixture"}'))
            # THE ANCHOR: this release really is visible, so the refusal
            # below cannot be the release check wearing this test's name.
            cur.execute("SELECT count(*) FROM graph.releases WHERE "
                        "release_id = %s AND ontology_release = %s",
                        (graph, onto))
            self.assertEqual(cur.fetchone()[0], 1)
            self.assertEqual(expansion_rules(cur, onto), {},
                             "the fixture ratifies an edge rule, so the "
                             "empty-rule leg is not what runs below")
            with self.assertRaises(ValueError) as caught:
                expand(cur, tenant_id=T1, release_id=graph,
                       ontology_release=onto, seeds=["space-aspen-3f"],
                       max_depth=2)
        self.assertIn("ratifies no edge rules", str(caught.exception),
                      "the refusal came from somewhere else — the "
                      "empty-rule-set leg is still unwitnessed")
        # POSITIVE CONTROL: the ordinary release still expands.
        self.assertTrue(self._expand(["space-aspen-3f"], depth=2).reached)

    def test_A_NEGATIVE_DEPTH_IS_NOT_A_BOUND(self):
        """`expand()` refuses one and nothing witnessed it. A negative
        bound is not a tighter bound: the loop breaks before its first
        step, so the walk returns the SEEDS ONLY — and, because the
        frontier does have somewhere to go, stamps `truncated_at_depth`
        on them. That is a one-entity assessment wearing the marker
        §5.5 puts the floor-4 clock on, produced by an argument nobody
        meant to pass."""
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError) as caught:
                expand(cur, tenant_id=T1, release_id=RELEASE,
                       ontology_release=self.ontology,
                       seeds=["space-aspen-3f"], max_depth=-1)
        self.assertIn("negative depth", str(caught.exception))
        # POSITIVE CONTROL: ZERO is a lawful bound — seeds only, and the
        # module's own threshold comment says so — so this must not have
        # been cured by refusing every small number.
        seeds_only = self._expand(["space-aspen-3f"], depth=0)
        self.assertEqual(seeds_only.nodes, ("space-aspen-3f",))
        self.assertEqual(seeds_only.thresholds["depth_bound"], 0)

    def test_A_TERMINAL_EDGE_WITH_NOTHING_TO_RECEIVE_IT_IS_A_TRIPWIRE(self):
        """**A PERSON-ATTACHING VOCABULARY WITH THREE HOMES AND NOTHING
        COMPARING THEM.** The ontology ratifies which edges are
        `terminal` — the ones that attach a PERSON — and `occupies`
        carries its own `source_kinds`. `spine.memberships`' CHECK
        ratifies which member relations exist to receive them. And
        `expand.py`'s own comment records, in prose, that **`uses_route`
        and `uses_service` are received by NOTHING** — so a person the
        ontology attaches to an affected route or service is unreachable
        by step 3, and no `coverage_gap` can say so, because that
        warning is derived from the CHECK and a class absent from the
        CHECK cannot be reported empty.

        **THAT GAP IS THE MAKERS', IS DOCKETED IN `fix_plan.md`, AND
        THIS DOES NOT CLOSE IT.** WHICH relation should receive a new
        terminal edge is a mapping nobody has ratified; inventing one
        here would decide who gets notified by a rule no human wrote.
        (An earlier draft of this docstring also cited `0050`'s header
        as declaring the route/service gap. **It does not** — `0050`
        contains no occurrence of `route`, `service` or `uses_`; what it
        declares is the MEETING/SCHEDULE absence, a different decision,
        cited on its own below. A false citation in a tripwire is the
        same defect class the tripwire is for.)

        What was missing is the TRIPWIRE. `test_memberships.py` pins the
        RECEIVING side — `schedule` is refused, by decision, witnessed —
        and **nothing pinned the ONTOLOGY side**. So the day a sixth
        terminal edge is ratified, or `occupies.source_kinds` widens, the
        engine would gain a lawful ratified edge type that reaches
        nobody, in silence: verbatim the shape `0100` cured for report
        channels one organ over. It goes red here instead, and a human
        decides what receives it."""
        from packages.spine.criteria.people import parse_relation_law
        with self.conn.cursor() as cur:
            cur.execute("SELECT edge_type, rule FROM graph.edge_expansion "
                        "WHERE release_id = %s AND expands = 'terminal' "
                        "ORDER BY edge_type", (self.ontology,))
            rows = cur.fetchall()
            cur.execute(
                "SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conrelid = 'spine.memberships'::regclass AND conname "
                "= 'memberships_relation_is_a_named_sis_relation'")
            receiving = set(parse_relation_law(cur.fetchone()[0]))
        terminal = {name: rule for name, rule in rows}
        # THE EMPTY-EXTRACTION CONTROL: a query that found nothing would
        # make every set comparison below vacuously true.
        self.assertTrue(terminal, "no terminal edge was extracted, so this "
                                  "tripwire is comparing empty to empty")
        self.assertTrue(receiving, "no member relation was extracted")
        self.assertEqual(
            sorted(terminal), ["declared_depends_on", "member_of",
                               "occupies", "uses_route", "uses_service"],
            "the ratified TERMINAL set moved. Each of these attaches a "
            "PERSON, and step 3 reaches people only through "
            "`spine.memberships` (member_of · occupies) while step 4 "
            "reaches them through `spine.declared_dependencies`. A new "
            "one needs a receiver decided by a human before it can be "
            "ratified quietly into an engine that will not traverse it")
        self.assertEqual(
            sorted(terminal["occupies"].get("source_kinds", [])),
            ["registration", "residence", "role", "schedule"],
            "`occupies.source_kinds` moved in the ontology while the "
            "memberships CHECK did not — the two homes of the SAME "
            "vocabulary")
        # …and the ONE value they disagree on today is `schedule`, which
        # `0050`'s header declares absent BY DECISION (meeting times are
        # the gravest half of the where-will-this-person-be map) and
        # `test_memberships.py` witnesses as refused. Named here so the
        # divergence is a recorded fact rather than a discovery every
        # future reader makes again.
        self.assertEqual(
            sorted(set(terminal["occupies"]["source_kinds"]) - receiving),
            ["schedule"],
            "the ontology and the mirror now disagree about a DIFFERENT "
            "member relation than the one `0050` declared absent")
        # The prose is the third home, and **THIS LIMB IS WEAKER THAN ITS
        # FIRST MESSAGE CLAIMED.** It said the hand-off comment "that
        # says which step receives each one" would go red if it fell out
        # of date — and a door showed it does not: `SOURCE` is the whole
        # module, so deleting the hand-off block leaves the five-edge
        # list twenty lines up still naming every edge, and this stays
        # green. Scoping it to the block does not help either, since both
        # live in the same run of `#:` lines above `_TERMINAL`.
        #
        # So it is reworded to what it actually measures, which is still
        # worth measuring: a NEWLY RATIFIED terminal edge appears in the
        # module NOWHERE, and this catches that. Whether the hand-off
        # PROSE is up to date is not machine-checked by anything here,
        # and is not claimed to be.
        for edge in terminal:
            with self.subTest(edge=edge):
                self.assertIn(
                    edge, SOURCE,
                    "a ratified terminal edge this module does not name "
                    "ANYWHERE — the engine defers all five out of step 1 "
                    "and its record does not know this one exists")


class TheMarginsWholeValueDomain(unittest.TestCase):
    """doubt-F1, the cured class ONE VALUE-DOMAIN OVER, on the same line.

    C5-9's cure widened the relations filter for SQL NULL — *"an unnamed
    adjacency is FOLLOWED and the trace records that it was included
    WITHOUT a named relation"* — and STOPPED THERE: an edge whose
    `attrs->>'relation'` is the EMPTY STRING (names nothing, exactly as
    NULL does) or an UNRATIFIABLE value (a word the ontology's `relations`
    key never ruled) still compared FALSE against `= ANY(...)` and was
    dropped with nothing said. Same line, same silent narrowing of WHO IS
    NOTIFIED, decided by a jsonb value's spelling instead of its absence.

    The cure is the ruling's own: every value that carries NO RATIFIED
    NAME takes the SAME path NULL takes — FOLLOWED, and RECORDED in
    `included_without_named_relation`, filter or no filter. The one case
    that stays excluded under a narrowing is the one C5-9 deliberately
    left: a RATIFIED name the caller did not ask for.

    Its own database and release, because `spine.graph_edges` is
    INSERT-only (0031, ENABLE ALWAYS) — edges seeded for this class would
    permanently widen every sibling witness's reach sets.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (doubt-"
                "F1)', '2026-08-20', 'the margin value-domain fixture')",
                (F1_RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, F1_RELEASE, cls.ontology,
                 '{"source": "synthetic fixture", "ingestion_run": "f1"}'))
            prov = ('{"source_document": "campus-plan.pdf", "page": 9,'
                    ' "ingestion_run": "f1"}')
            for node in ("f1-seed", "f1-empty", "f1-unruled", "f1-below",
                         "f1-sharewall"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',%s)",
                    (T1, F1_RELEASE, cls.ontology, node, node, prov))
            for dst, attrs in (
                    # the CURED case, for the control: no key at all
                    # …deliberately NOT seeded here; C5-9's own witness
                    # holds it. These are F1's two:
                    ("f1-empty", '{"relation": ""}'),
                    ("f1-unruled", '{"relation": "sideways-ish"}'),
                    # …and the two RATIFIED names, one asked-for and one
                    # not, so the filter's lawful narrowing stays proven:
                    ("f1-below", '{"relation": "below"}'),
                    ("f1-sharewall", '{"relation": "shares_wall"}')):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s,%s,%s,'adjacent_to','f1-seed',%s,"
                    "'asserted_fact',%s,%s)",
                    (T1, F1_RELEASE, cls.ontology, dst, prov, attrs))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _expand(self, doubt_relations=None):
        with self.conn.cursor() as cur:
            return expand(cur, tenant_id=T1, release_id=F1_RELEASE,
                          ontology_release=self.ontology, seeds=["f1-seed"],
                          max_depth=1, doubt=True,
                          doubt_relations=doubt_relations)

    def test_an_EMPTY_or_UNRULED_relation_takes_NULLs_path_under_a_filter(
            self):
        """The filter narrows to `below`. The `''` edge and the
        `sideways-ish` edge carry no RATIFIED name, so the margin's
        default wins for them exactly as it does for NULL: FOLLOWED, and
        RECORDED. The ratified-but-unasked `shares_wall` stays excluded —
        C5-9's second limb, untouched, is the control that this cure
        widened the NAMELESS cases and not the filter."""
        got = self._expand(doubt_relations=("below",))
        reached = set(got.nodes)
        self.assertIn("f1-empty", reached,
                      "an EMPTY relation value was DROPPED at the margin "
                      "— the cured class, one value-domain over (doubt-F1)")
        self.assertIn("f1-unruled", reached,
                      "an UNRATIFIABLE relation value was DROPPED at the "
                      "margin — a jsonb spelling decided who is notified")
        self.assertIn("f1-below", reached)
        self.assertNotIn(
            "f1-sharewall", reached,
            "a RATIFIED name the caller did not ask for was included — "
            "the cure widened the filter instead of the nameless cases")
        self.assertEqual(
            got.included_without_named_relation,
            ("f1-empty", "f1-unruled"),
            "the nameless inclusions are not RECORDED — an operator "
            "narrowing cannot tell them from a ratified `below`")

    def test_the_RECORD_speaks_with_NO_filter_too(self):
        """C5-9's own witness already holds this for NULL: the record is
        populated whether or not a narrowing was in force. The same must
        hold for F1's two — with no filter nothing is dropped, but `''`
        and `sideways-ish` still carry no ratified name, and a record
        that spoke only under a filter would read 'nothing came in
        nameless' on a run where two did."""
        got = self._expand(doubt_relations=None)
        reached = set(got.nodes)
        for node in ("f1-empty", "f1-unruled", "f1-below", "f1-sharewall"):
            self.assertIn(node, reached)
        self.assertEqual(
            got.included_without_named_relation,
            ("f1-empty", "f1-unruled"),
            "the unfiltered margin does not record the nameless "
            "inclusions — the absence lies")


if __name__ == "__main__":
    unittest.main()
