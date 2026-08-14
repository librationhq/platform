# G-19 piece 3 · §5.5 STEP 3 — ENTITIES → PEOPLE. RED-FIRST.
#
# Two doors have now taught the same thing twice: **the defect is never
# in the law I implemented, it is in the axis I did not name.** So the
# witnesses here are weighted toward the ways this answer can be SHORT
# without saying so — a superseded belief counted, a window edge, a
# stale source, an unpopulated class, an entity nobody lives in.
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.criteria.expand import Reached  # noqa: E402
from packages.spine.criteria.people import (  # noqa: E402
    Audience, Recipient, parse_relation_law, resolve_people)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000000002"
CARD = "00000000-0000-4000-8000-00000000c001"
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)
W0 = NOW - timedelta(hours=2)
W1 = NOW + timedelta(hours=6)
FRESH = timedelta(days=2)


from packages.spine.criteria.expand import Expansion as _RealExpansion  # noqa: E402


def _Expansion(reached, **kw):
    """**THE REAL TYPE, NOT A STUB.** The stub defined only `.reached`,
    so step 1's `truncated_at_depth` / `unfollowed` / `unknown_seeds`
    dying at their first consumer was structurally invisible to every
    test here — a door found exactly that. A fake that is narrower than
    the real type hides the integration it exists to exercise."""
    return _RealExpansion(reached=reached, truncated_at_depth=False, **kw)


class ResolvePeople(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, card_id, base) "
                        "VALUES (%s, %s, 'triaged')", (T1, CARD))
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, "
                        "'cedar-hollow', 'Cedar Hollow College', true) "
                        "ON CONFLICT DO NOTHING", (T2,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    _seq = 0

    def _member(self, entity, *, relation="residence", source="sis.housing",
                valid_from=None, valid_to=None, as_of=None, superseded=None):
        type(self)._seq += 1
        ref = f"member-{3000 + type(self)._seq}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, valid_to, source, as_of, "
                "mirrored_at, superseded_at) VALUES "
                "(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (T1, ref, entity, relation,
                 valid_from or NOW - timedelta(days=30), valid_to, source,
                 as_of or NOW - timedelta(hours=1), NOW, superseded))
        return ref

    def _reach(self, *nodes, doubt=False, path=None):
        return _Expansion(tuple(
            Reached(node=n, depth=1,
                    path=path or ((n, "contains", n),), under_doubt=doubt)
            for n in nodes))

    def _resolve(self, expansion, **kw):
        with self.conn.cursor() as cur:
            return resolve_people(
                cur, tenant_id=T1, card_id=CARD, expansion=expansion,
                window_start=kw.get("w0", W0), window_end=kw.get("w1", W1),
                now=kw.get("now", NOW),
                freshness_threshold=kw.get("fresh", FRESH))

    # ── the resolution itself ────────────────────────────────────────
    def test_A_PERSON_IS_REACHED_THROUGH_A_MEMBERSHIP_VALID_IN_THE_WINDOW(self):
        who = self._member("space-a")
        got = self._resolve(self._reach("space-a"))
        self.assertEqual([r.member_ref for r in got.recipients], [who])
        r = got.recipients[0]
        self.assertEqual((r.entity_ref, r.relation, r.source),
                         ("space-a", "residence", "sis.housing"))
        self.assertEqual(r.entity_path, (("space-a", "contains", "space-a"),),
                         "the recipient cannot say which entity path put "
                         "them here")

    def test_A_MEMBERSHIP_OUTSIDE_THE_WINDOW_IS_NOT_REACHED_BOTH_EDGES(self):
        """§5.5 resolves memberships **as-valid-in-the-window**. Both
        edges, because a one-sided window test passes against a filter
        that ignores one of its own bounds."""
        gone = self._member("space-b", valid_from=NOW - timedelta(days=60),
                            valid_to=W0 - timedelta(minutes=1))
        future = self._member("space-b",
                              valid_from=W1 + timedelta(minutes=1))
        here = self._member("space-b")
        got = {r.member_ref for r in self._resolve(self._reach("space-b")).recipients}
        self.assertIn(here, got)
        self.assertNotIn(gone, got)
        self.assertNotIn(future, got)

    def test_A_SUPERSEDED_BELIEF_IS_NOT_A_PERSON_IN_THE_AUDIENCE(self):
        """`0051` made a correction a NEW row plus a supersession stamp,
        so the belief history survives. Counting the superseded row too
        would notify someone on a fact the source has withdrawn — and
        double-count them besides."""
        old = self._member("space-c", superseded=NOW)
        current = self._member("space-c")
        got = {r.member_ref for r in self._resolve(self._reach("space-c")).recipients}
        self.assertIn(current, got)
        self.assertNotIn(old, got, "a withdrawn belief still notifies")

    # ── every way this answer can be SHORT ───────────────────────────
    def test_STALENESS_IS_MARKED_AND_ITS_SOURCE_NAMED(self):
        """§5.5 makes staleness its OWN DOUBT AXIS: data past its
        freshness threshold triggers inclusion-bias. **The bias is step
        2's decision and step 2 is unbuilt**, so this marks and does not
        act — and says which SOURCE went stale, because "some data is
        old" is not an operator's actionable fact."""
        self._member("space-d", source="sis.batch-registrar",
                     as_of=NOW - timedelta(days=9))
        self._member("space-d", source="sis.housing")
        got = self._resolve(self._reach("space-d"))
        stale = {r.member_ref for r in got.recipients if r.stale}
        self.assertEqual(len(stale), 1)
        self.assertEqual(got.stale_sources, ("sis.batch-registrar",))
        self.assertEqual(got.freshness_threshold_seconds,
                         int(FRESH.total_seconds()),
                         "the threshold this ran against is not recorded, "
                         "so a sealed audience cannot be replayed")

    def test_AN_UNPOPULATED_CLASS_IS_A_COVERAGE_GAP_NOT_A_SILENT_ZERO(self):
        """§5.5: *"an empty class can never compute as a silent zero and
        seal as 'assessed'"*. DERIVED from the classes the SCHEMA
        ratifies, so a class ratified tomorrow is warned about the same
        day — a literal list here would go silent about exactly the new
        class it exists to warn about."""
        self._member("space-e", relation="residence")
        got = self._resolve(self._reach("space-e"))
        gaps = dict(got.coverage_gap)
        self.assertIn("role", gaps)
        self.assertNotIn("residence", gaps)
        # **`since` IS CARRIED** — a door found it dropped, and it is
        # exactly what §5.5's floor-4 clock measures from: without it
        # the escalation the law mandates is not computable from this
        # output. Honestly derived, since no history table exists: the
        # moment this tenant's mirror began.
        self.assertIsNotNone(gaps["role"],
                             "the gap has no `since`, so the clock §5.5 "
                             "hangs on it has nothing to measure from")
        # …and a class that gets populated leaves the gap.
        self._member("space-e", relation="role", source="sis.hr")
        self.assertNotIn(
            "role", dict(self._resolve(self._reach("space-e")).coverage_gap))

    def test_AN_ENTITY_NOBODY_LIVES_IN_IS_NAMED_NOT_DROPPED(self):
        """The difference between "asked and nobody was there" and
        "never asked" — which this system has been caught failing to
        distinguish before."""
        self._member("space-f")
        got = self._resolve(self._reach("space-f", "hallway-empty"))
        self.assertEqual(got.entities_without_people, ("hallway-empty",))

    def test_THE_DOUBT_MARGIN_RIDES_THROUGH_TO_THE_PERSON(self):
        """An entity reached at the margin makes a CAUTIOUS recipient. A
        later step must be able to tell them from a certain one; §5.5
        lets an operator narrow with a recorded reason, and this is the
        handle such a narrowing grips."""
        self._member("space-g")
        got = self._resolve(self._reach("space-g", doubt=True))
        self.assertTrue(got.recipients[0].under_doubt)
        self._member("space-h")
        self.assertFalse(
            self._resolve(self._reach("space-h")).recipients[0].under_doubt)

    def test_ANOTHER_TENANTS_PERSON_IS_NEVER_IN_THIS_AUDIENCE(self):
        """**THE FIXTURE THAT MAKES THE TENANT FILTER FALSIFIABLE.** In
        G-18 I recorded in a permanent ledger that a sweep's tenant
        filter was sabotage-proven; a door neutered it and the suite
        stayed green, because **no other-tenant row had ever been
        created in that file**. A sabotage is only a proof if a fixture
        exists that could show the defect."""
        mine = self._member("space-shared")
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,'member-cedar-1','space-shared',"
                "'residence',%s,'sis.housing',%s,%s)",
                (T2, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        got = {r.member_ref for r in
               self._resolve(self._reach("space-shared")).recipients}
        self.assertIn(mine, got)
        self.assertNotIn("member-cedar-1", got,
                         "another campus's resident is in this campus's "
                         "audience")
        # THE ANCHOR: that row really is live and in-window, so its
        # absence is the TENANT filter and nothing else.
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute("SELECT count(*) FROM spine.memberships WHERE "
                        "member_ref = 'member-cedar-1' AND superseded_at "
                        "IS NULL AND valid_from <= %s", (W1,))
            live = cur.fetchone()[0]
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        self.assertEqual(live, 1, "the T2 row is not live in-window, so "
                                  "excluding it proves nothing")

    def test_STEP_ONES_VISIBLE_NARROWINGS_SURVIVE_INTO_THE_AUDIENCE(self):
        """§5.5 makes hitting the depth bound a VISIBLE narrowing that
        carries the floor-4 clock, and `unknown_seeds` are entities the
        release never heard of. **Both reached step 3 and died there** —
        the inseparability property step 1 was built for, broken by its
        first caller. A stub `Expansion` with only `.reached` is what
        made that invisible."""
        self._member("space-carry")
        got = self._resolve(_Expansion(
            self._reach("space-carry").reached,
            unfollowed=("space-BEYOND",), unknown_seeds=("space-TYPO",)))
        self.assertEqual(got.unfollowed, ("space-BEYOND",))
        self.assertEqual(got.unknown_seeds, ("space-TYPO",))

    def test_AN_ENTITY_WHOSE_PEOPLE_WERE_EXCLUDED_IS_NOT_CALLED_EMPTY(self):
        """**The field built to distinguish honestly was stating a
        FALSEHOOD.** `with_people` came only from rows the WHERE clause
        returned, so an entity mid-SIS-re-mirror — old belief
        superseded, replacement not landed — reported byte-identically
        to a broom closet. Three cases, three answers."""
        self._member("space-real")                       # people, included
        self._member("space-excluded", superseded=NOW)   # people, all excluded
        got = self._resolve(self._reach("space-real", "space-excluded",
                                        "hallway-truly-empty"))
        self.assertEqual(got.entities_without_people, ("hallway-truly-empty",))
        self.assertEqual(got.entities_whose_people_were_all_excluded,
                         ("space-excluded",),
                         "an entity whose people were dropped by MY "
                         "predicates is being reported as empty")

    def test_THE_WINDOW_BOUNDARY_CONVENTION_IS_DECLARED_AND_WITNESSED(self):
        """**A door found BOTH equalities unwitnessed and two sabotages
        surviving.** The pair is coherent under exactly one convention —
        **half-open validity `[valid_from, valid_to)` × closed window
        `[start, end]`** — which was stated nowhere, so the obvious
        future tidy-up (normalizing the comparators) ships green in
        either direction: `>=` widens the audience, `<` narrows it.
        Declared here and pinned at both points."""
        ends_at_start = self._member("space-edge1", valid_to=W0)
        starts_at_end = self._member("space-edge2", valid_from=W1)
        got1 = {r.member_ref for r in
                self._resolve(self._reach("space-edge1")).recipients}
        got2 = {r.member_ref for r in
                self._resolve(self._reach("space-edge2")).recipients}
        self.assertNotIn(ends_at_start, got1,
                         "validity is HALF-OPEN: a membership ending "
                         "exactly at the window start is already over")
        self.assertIn(starts_at_end, got2,
                      "the window is CLOSED: a membership starting "
                      "exactly at the window end is inside it")

    def test_A_TIED_SORT_KEY_RESOLVES_TO_THE_SAME_ROWS_EVERY_REPLAY(self):
        """**A CONCLUSION I RECORDED HONESTLY, OVERTAKEN BY MY OWN LATER
        CURE — and the overtaking is the finding.**

        A door observed that the sort key omitted `valid_from`, which IS
        in `0051`'s natural key, so two legal in-window rows for one
        person/place/relation/source (consecutive housing terms; a
        re-mirror with a corrected start) tie on the WHOLE key. It
        predicted replay-instability: the same call recording a
        DIFFERENT reason. I put `valid_from` in the sort, then sabotaged
        it three times and every sabotage survived — and the honest
        reason, which I wrote down instead of claiming a proof, was that
        the effect was **unobservable**: `Recipient` carried nothing
        that distinguished two tied rows, so they were byte-identical.

        **§5.6's P0 cure ended that.** Sealing references instead of
        inline person-data meant `Recipient` had to carry
        `membership_ref` — and the moment it did, the tied rows became
        distinguishable and the door's prediction became REACHABLE.
        This test failed on the cure's first run, which is how I learned
        it: a witness whose passing depended on an absence, correctly
        reporting that the absence was gone.

        This now asserts the property the door actually cared about —
        that a replay records the SAME reasons — instead of the
        byte-equality that only held while the API was blind.

        **AND THE SABOTAGE STILL SURVIVES: a FOURTH honest negative on
        this one point.** Removing `valid_from` from the ORDER BY leaves
        this GREEN, because at fixture size Postgres returns a seq scan
        in stable physical order, so the tie never resolves differently
        no matter what the sort key omits. What CHANGED is only that the
        instability is now *expressible* in the result; what has still
        never been *demonstrated* is the instability itself. `valid_from`
        stays in the sort because `0051` makes it part of the natural key
        and a total order is the cheap correct thing — **not because any
        test here proves it load-bearing.** I am not claiming a proof I
        could not produce; a plan that reorders this table is the
        experiment that would settle it, and I have not built one."""
        ref = "member-terms-1"
        with self.conn.cursor() as cur:
            for vf in (NOW - timedelta(days=20), NOW - timedelta(days=200)):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-terms','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (T1, ref, vf, NOW - timedelta(hours=1), NOW))
        replays = []
        for _ in range(4):
            got = self._resolve(self._reach("space-terms"))
            rows = [r for r in got.recipients if r.member_ref == ref]
            self.assertEqual(len(rows), 2,
                             "the tie was not built, so this witness sees "
                             "nothing")
            replays.append([r.membership_ref for r in rows])
        self.assertEqual(len({tuple(r) for r in replays}), 1,
                         "the same call recorded a different REASON on a "
                         "replay — an audience that cannot be reproduced "
                         "cannot be approved")
        self.assertEqual(len(set(replays[0])), 2,
                         "both slots hold the same row, so this cannot "
                         "see an ordering change at all")

    def test_AN_ACTIVE_CARD_MEANS_A_CARD_THAT_EXISTS_AND_IS_NOT_CLOSED(self):
        """**"ACTIVE" MEANT NON-EMPTY-STRING AND A DOOR SAID SO** — it
        passed `'not-a-card-at-all'`, a nonexistent uuid, and a single
        SPACE, all accepted, on the guard that cures the
        where-will-this-person-be map. `card_id` was never used in a
        query. Derived from the ratified `TERMINALS`, so §5.9 adding one
        tightens this the same day."""
        from packages.spine.statespec.model import TERMINALS
        self._member("space-card")
        exp = self._reach("space-card")
        for bad in (" ", "00000000-0000-4000-8000-0000dead0001"):
            with self.subTest(card=bad), self.assertRaises(ValueError):
                with self.conn.cursor() as cur:
                    resolve_people(cur, tenant_id=T1, card_id=bad,
                                   expansion=exp, window_start=W0,
                                   window_end=W1, now=NOW,
                                   freshness_threshold=FRESH)
        tracks = {"resolved": ("verified_resolved", "protect_complete"),
                  "closed_unverified": ("closed_unverified", "none"),
                  "closed_not_campus": ("none", "none"),
                  "merged": ("none", "none")}
        self.assertEqual(sorted(tracks), sorted(b.value for b in TERMINALS),
                         "a terminal was added or removed in §5.9")
        for base, (resolve, protect) in sorted(tracks.items()):
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id, base, "
                            "resolve, protect) VALUES (%s,%s,%s,%s) "
                            "RETURNING card_id", (T1, base, resolve, protect))
                closed = str(cur.fetchone()[0])
            with self.subTest(base=base), self.assertRaises(ValueError):
                with self.conn.cursor() as cur:
                    resolve_people(cur, tenant_id=T1, card_id=closed,
                                   expansion=exp, window_start=W0,
                                   window_end=W1, now=NOW,
                                   freshness_threshold=FRESH)
        # THE ANCHOR: the live card still works, or "refuses everything"
        # would pass this.
        self.assertTrue(self._resolve(exp).recipients)

    def test_A_CASE_SKEWED_REF_IS_A_NAMED_MISS_NOT_A_SILENT_ONE(self):
        """Nothing gives `graph.nodes.node_id` and
        `spine.memberships.entity_ref` a SHARED normalization law, so a
        case-skewed mirror row degraded into "nobody lives there". Named
        now — **without inventing a normalization rule nobody
        ratified**, because joining case-insensitively would silently
        change who is notified."""
        self._member("Space-Case")
        got = self._resolve(self._reach("space-case"))
        self.assertEqual(got.recipients, ())
        self.assertEqual(got.possible_ref_case_mismatch, ("space-case",))
        self.assertEqual(got.entities_without_people, ("space-case",))

    def test_A_RESHAPED_RELATION_LAW_REFUSES_INSTEAD_OF_GOING_QUIET(self):
        """**THE ANTI-SILENT-ZERO MECHANISM MUST NOT BECOME A SILENT
        ZERO.** A door measured three ways to break this parser
        invisibly: a class named outside `[a-z_]+` DROPPED, an unrelated
        `AND` clause inventing a PHANTOM class, and a retyped column
        returning `()` — taking the whole `coverage_gap` warning offline
        while raising nothing.

        Witnessed on hand-written constraint text, because reshaping the
        live ratified constraint would mutate the schema and poison
        every sibling test — and my first sabotage of this SURVIVED for
        exactly that reason: no fixture could reach it."""
        good = ("CHECK ((relation = ANY (ARRAY['residence'::text,"
                "'registration'::text,'role'::text])))")
        self.assertEqual(parse_relation_law(good),
                         ("registration", "residence", "role"))
        for bad, why in (
                ("CHECK ((relation = ANY (ARRAY['a'::text])) AND "
                 "(source <> 'unknown'::text))", "an extra AND clause"),
                ("CHECK (((relation)::text = ANY ((ARRAY['a'::character "
                 "varying])::text[])))", "the column retyped"),
                ("CHECK ((relation IN ('a', 'b')))", "a different spelling"),
                ("CHECK ((relation = ANY (ARRAY[lower('A')::text])))",
                 "a computed member")):
            with self.subTest(shape=why), self.assertRaises(ValueError):
                parse_relation_law(bad)

    def test_THE_CARD_BINDING_SURVIVES_INTO_THE_AUDIENCE(self):
        """`resolve_people` requires a card precisely to bind the read to
        a card context (§5.5's anti-locating guard) — and a door found
        **the binding did not survive into the value**, so a caller
        could concatenate two assessments and dedupe them into one
        person-set. `dedupe()` refuses an unbound audience now, which is
        only a law if step 3 actually carries the binding: sabotaging
        the carry survived a witness that lived in the dedupe suite,
        because that suite never calls this function."""
        self._member("space-bound")
        got = self._resolve(self._reach("space-bound"))
        self.assertEqual(got.card_id, CARD)
        self.assertEqual(got.tenant_id, T1)
        from packages.spine.criteria.people import dedupe
        self.assertEqual(len(dedupe(got).people), 1,
                         "the audience step 3 produced cannot be deduped "
                         "— the binding it needs is missing")

    def test_THE_RULE_VERSIONS_SURVIVE_INTO_THE_AUDIENCE(self):
        """§5.5 step 5's trace is *"edge path + membership source + RULE
        VERSIONS"* and a door found the third dying at step 3 — so step
        6 could not have filled `impact_snapshots.criteria_version` or
        `graph_release_ref`, both NOT NULL, from the value it is handed.

        **THIS WITNESS LIVES HERE** because the dedupe suite never calls
        `resolve_people`, so a sabotage of the carry survived it. A
        witness must call the thing it judges."""
        self._member("space-versions")
        exp = self._reach("space-versions")
        object.__setattr__(exp, "release_id", "meridian-ridge-graph/v1") \
            if hasattr(exp, "__dict__") else None
        exp = _Expansion(exp.reached, release_id="meridian-ridge-graph/v1",
                         ontology_release="synthetic-campus-ontology/v0",
                         rules_applied=(("contains", "fwd"),))
        got = self._resolve(exp)
        self.assertEqual(got.release_id, "meridian-ridge-graph/v1",
                         "the graph release died at step 3 — step 6 has "
                         "no NOT NULL value to seal")
        self.assertEqual(got.ontology_release, "synthetic-campus-ontology/v0")
        self.assertEqual(got.rules_applied, (("contains", "fwd"),),
                         "the rules that produced the reached set are "
                         "gone, so the trace has no rule versions")

    # ── the input boundary, which is where two doors found the defect ─
    def test_EVERY_INPUT_THAT_COULD_SILENTLY_SHORTEN_THE_ANSWER_REFUSES(self):
        """**GUARD EVERY NARROWING AXIS, NOT THE ONE THAT HAS A NAME.**
        A door found three unnamed silent-zero axes in step 1 after I
        had carefully guarded the one with a name."""
        naive = datetime(2026, 8, 4, 12, 0)
        with self.assertRaises(ValueError):      # backwards window
            self._resolve(self._reach("space-a"), w0=W1, w1=W0)
        with self.assertRaises(TypeError):       # naive clock
            self._resolve(self._reach("space-a"), now=naive)
        with self.assertRaises(TypeError):
            self._resolve(self._reach("space-a"), w0=naive)
        with self.assertRaises(ValueError):      # threshold that makes all stale
            self._resolve(self._reach("space-a"), fresh=timedelta(0))
        with self.assertRaises(ValueError):      # nothing reached
            self._resolve(_Expansion(()))

    def test_A_PERSON_MEMBERSHIP_READ_REQUIRES_AN_ACTIVE_CARD(self):
        """§5.5's anti-locating guard, third clause: *"person-membership
        reads outside an active card context are access-logged
        anomalies (§7.4)"*. This repo had built NONE of that clause. The
        signature now cannot be called without a card — the half that is
        enforceable. **The other half is still missing: there is no
        access log and no anomaly surface in this schema**, so a read by
        some other path is logged nowhere. Said, not implied."""
        with self.conn.cursor() as cur:
            with self.assertRaises(ValueError):
                resolve_people(cur, tenant_id=T1, card_id="",
                               expansion=self._reach("space-a"),
                               window_start=W0, window_end=W1, now=NOW,
                               freshness_threshold=FRESH)
            # THE ANCHOR for the missing half: no access/anomaly surface
            # exists, so this witness is not quietly standing in for one.
            cur.execute(
                "SELECT count(*) FROM pg_class c JOIN pg_namespace n ON "
                "n.oid = c.relnamespace WHERE n.nspname = 'spine' AND "
                "c.relkind = 'r' AND (c.relname LIKE '%%access%%' OR "
                "c.relname LIKE '%%anomal%%' OR c.relname LIKE '%%audit%%')")
            self.assertEqual(
                cur.fetchone()[0], 0,
                "an access/anomaly surface now exists — §7.4's half of "
                "the guard is buildable, so build it and rewrite this")

    def test_THE_AUDIENCE_IS_NOT_A_STORED_PERSON_LOCATION_SURFACE(self):
        """A `Recipient` carries a person AND a place, which is the map
        §5.5 forbids as a QUERY SURFACE — and which §5.5 simultaneously
        REQUIRES as an inclusion-reason trace. The reconciliation is
        that this one is computed inside a card and stored nowhere:
        `0051`'s law still holds after this module runs."""
        self._member("space-i")
        self._resolve(self._reach("space-i"))
        with self.conn.cursor() as cur:
            cur.execute(
                "WITH RECURSIVE reaches AS ("
                "  SELECT DISTINCT rw.ev_class AS rel FROM pg_depend d "
                "  JOIN pg_rewrite rw ON rw.oid = d.objid "
                "  WHERE d.refobjid = 'spine.memberships'::regclass "
                "    AND d.classid = 'pg_rewrite'::regclass "
                "  UNION SELECT rw.ev_class FROM reaches r "
                "  JOIN pg_depend d ON d.refobjid = r.rel "
                "  JOIN pg_rewrite rw ON rw.oid = d.objid "
                "  WHERE d.classid = 'pg_rewrite'::regclass "
                "    AND rw.ev_class <> r.rel) "
                "SELECT count(*) FROM reaches r JOIN pg_class c "
                "ON c.oid = r.rel "
                "WHERE c.oid <> 'spine.memberships'::regclass")
            self.assertEqual(cur.fetchone()[0], 0,
                             "step 3 left a relation depending on the "
                             "mirror — the map became queryable")

    # ── THE THIRD SWEEP'S CURES ──────────────────────────────────────
    # Each of the four below names a production line that could be
    # DELETED with this whole family — and with notify, send-worker,
    # workorder, tenancy and migrations beside it — still GREEN.

    def test_A_DEPTH_TRUNCATION_SURVIVES_INTO_THE_AUDIENCE(self):
        """**THE ONE NARROWING THE SIBLING ABOVE COULD NOT SET.**
        `STEP_ONES_VISIBLE_NARROWINGS_SURVIVE_INTO_THE_AUDIENCE` carries
        `unfollowed` and `unknown_seeds` through and asserts both — but
        the local `_Expansion` helper pins `truncated_at_depth=False`,
        so the one field §5.5 hangs the floor-4 stale-escalation clock
        on was the one no fixture here could raise. Deleting
        `truncated_at_depth=...` from `resolve_people`'s `Audience(...)`
        left this family green.

        What it costs: `seal_assessment` reads THIS field for the
        `impact.assessed` payload, so the sealed event would say
        `truncated_at_depth: false` about a walk that stopped short — a
        reason recorded that is FALSE about the thing it describes, in a
        row that is INSERT-only under an `ENABLE ALWAYS` trigger."""
        self._member("space-truncated")
        got = self._resolve(_RealExpansion(
            reached=self._reach("space-truncated").reached,
            truncated_at_depth=True, unfollowed=("space-beyond",)))
        self.assertTrue(got.truncated_at_depth,
                        "step 1 said the walk hit its bound and step 3 "
                        "handed on a complete-looking assessment")
        # THE POSITIVE CONTROL, and it is not decoration: without it
        # `truncated_at_depth=True` hardcoded in the constructor would
        # satisfy the assertion above.
        self.assertFalse(
            self._resolve(self._reach("space-truncated")).truncated_at_depth,
            "a COMPLETE walk is being reported as truncated, which sends "
            "an operator to look at an assessment that is not short")

    def test_A_NAIVE_CLOCK_IS_REFUSED_BY_THE_GUARD_NOT_BY_ARITHMETIC(self):
        """**THE SIBLING PROVES A `TypeError`; PYTHON RAISES ONE ANYWAY.**
        `EVERY_INPUT_THAT_COULD_SILENTLY_SHORTEN_THE_ANSWER_REFUSES`
        asserts `assertRaises(TypeError)` for a naive clock — and
        `now - as_of` raises exactly that on its own, from inside the
        row loop, after the tenant guard, the card guard and the
        membership query have all run. Deleting the `tzinfo is None`
        refusal left that witness green: it was measuring the language,
        not this file.

        The identity of the refusal is the whole point of an input
        boundary. An incidental `TypeError` names no clock, and the day
        the arithmetic is reordered (or `stale` is computed lazily) the
        naive clock stops raising at all and is instead compared in
        whatever zone the session carries — which silently changes who
        is in the audience.

        **THE WINDOW BOUNDS ARE ASSERTED AS A PAIR, and that is not
        laziness.** `window_end <= window_start` runs FIRST, so a lone
        naive bound raises from the comparison and can never reach its
        own guard; two naive bounds compare cleanly and do."""
        who = self._member("space-clock")
        naive = datetime(2026, 8, 4, 12, 0)
        naive_end = naive + timedelta(hours=8)
        for name, kw in (("now", {"now": naive}),
                         ("window_start", {"w0": naive, "w1": naive_end})):
            with self.subTest(clock=name):
                with self.assertRaises(TypeError) as caught:
                    self._resolve(self._reach("space-clock"), **kw)
                self.assertIn("timezone-AWARE", str(caught.exception),
                              "the naive clock reached the arithmetic and "
                              "raised there; the input boundary never "
                              "spoke")
                self.assertIn(name, str(caught.exception),
                              "the refusal does not say WHICH clock was "
                              "naive, which is the whole of its job")
        # POSITIVE CONTROL: the same three clocks, aware, reach the
        # person — so "refuses every clock" cannot pass the loop above.
        self.assertEqual(
            [r.member_ref
             for r in self._resolve(self._reach("space-clock")).recipients],
            [who])

    def test_A_SESSION_THAT_CANNOT_SEE_THIS_TENANT_REFUSES(self):
        """**THE GUARD THAT SUPPLIES THE REASON — and the first record
        of this witness claimed a harm that is FALSE OF THIS SITE.**

        Deleting `assert_session_tenant` from step 3 leaves this family
        and eleven neighbouring modules GREEN, so the line genuinely
        holds nothing today and the witness below is owed. **What it
        does NOT do is produce an empty audience.** That headline —
        "nobody notified" — is `tenancy.py`'s class claim, and a door
        drove the mutation as a genuine NOSUPERUSER NOBYPASSRLS role to
        check it against THIS shape: `assert_active_card` runs on the
        very next line, `spine.cards` is FORCE RLS too, and it fails
        closed. `resolve_people` still REFUSES — with *"card does not
        exist in this tenant"*.

        So the true cost of the deleted line is the REASON, not the
        answer: an operator is told a card is missing from a campus
        that has it, instead of being told the session carries the
        wrong tenant. Belt and braces, and the braces are the message.
        Smaller than "nobody notified", real in the one place §5.5 asks
        a human to ratify a number, and recorded as what it is.

        **THE "NOBODY NOTIFIED" CONSEQUENCE IS TRUE ONE MODULE OVER**,
        at `assign/store.py::stale_assignments` — the guard with no
        following lookup, where §5.4's *"delay never becomes a quiet
        veto"* really does become one. Witnessed there, in
        `test_tenancy_guard.py`, not claimed here."""
        self._member("space-session")
        exp = self._reach("space-session")
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T2,))
            with self.assertRaises(ValueError) as caught:
                self._resolve(exp)
            self.assertIn("different campus", str(caught.exception))
            with self.conn.cursor() as cur:   # `nullif(…, '')` ⇒ NULL
                cur.execute("SELECT set_config('app.tenant_id', '', false)")
            with self.assertRaises(ValueError) as caught:
                self._resolve(exp)
            self.assertIn("no tenant context", str(caught.exception))
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
        # POSITIVE CONTROL: with the session restored the same call
        # resolves people, so "refuses everything" cannot pass this.
        self.assertTrue(self._resolve(exp).recipients)

    # ── RP-f: STEP 3's `valid_from` SORT KEY — UNWITNESSED, AND THE
    #    SECOND HONEST NEGATIVE ON IT, THIS TIME WITH THE EXPERIMENT
    #    WRITTEN DOWN SO THE NEXT HAND STARTS FROM A MEASUREMENT.
    #
    # The line is real and it is unwitnessed: dropping `valid_from` from
    # `resolve_people`'s `ORDER BY` leaves this family and eleven
    # neighbouring modules GREEN, while `people.py` CLAIMS in prose that
    # the tie was cured — a guard that cannot fail beside a comment that
    # says proven. `0051` puts the column in the natural key because
    # consecutive housing terms and a re-mirrored corrected start are
    # both ordinary, and the order decides `inclusion_traces.reason_refs`,
    # sealed INSERT-only under an `ENABLE ALWAYS` trigger.
    #
    # **WHAT WAS TRIED, AND THE NUMBERS.** The sibling one test up says
    # what would settle it is "a plan that reorders this table". That
    # plan exists — `SET enable_indexscan/indexonlyscan/bitmapscan =
    # off` forces a Seq Scan + plain Sort, EXPLAIN confirmed
    # (`Sort Key: member_ref, relation, source`, no `valid_from`) — and
    # it settles the SIBLING law one file over: step 4's `target_kind`
    # witness reddens on it, twice measured. **It does not settle this
    # one.** Four tied rows, then eight, inserted so heap order (ctid
    # dumped and checked) disagrees with `valid_from` order: under the
    # mutation the executor still returned exactly `valid_from` ascending
    # both times. Run ALONE the same witness DOES redden; run inside its
    # class it does not. The mutated query's order is UNSPECIFIED, and in
    # this fixture it coincides with the lawful one by a mechanism I did
    # not identify within this arc.
    #
    # So no witness is shipped. A test that reddens standalone and
    # passes in its own suite is a coin flip on executor internals, and
    # shipping one would be the third arc in a row to land a cure whose
    # RED depends on something other than the line it names. The column
    # stays in the sort because `0051` makes it part of the key and a
    # total order is the cheap correct thing. DOCKETED with the above as
    # the starting point, not as a fresh question.

    def test_A_MEMBERSHIP_EXACTLY_AT_THE_FRESHNESS_THRESHOLD_IS_FRESH(self):
        """**THE DOUBT AXIS HAS A BOUNDARY AND NOTHING PINNED IT.**
        `stale = (now - as_of) > freshness_threshold` can be turned into
        `>=` with this whole family green, so which side of its own
        threshold a membership falls on was never a stated law.

        §5.5 makes staleness *its own doubt axis*, and the flag survives
        `dedupe` into `Person.stale` and into
        `corroborated_by_one_reason` — both sealed into
        `inclusion_traces`. The convention is declared here, in the same
        shape as the window's: **the threshold is the last FRESH moment**
        — data exactly as old as the threshold has not yet passed it, so
        `>` is the comparator and inclusion-bias is not triggered by an
        equality nobody chose."""
        at = self._member("space-fresh-edge", as_of=NOW - FRESH)
        past = self._member("space-fresh-edge",
                            as_of=NOW - FRESH - timedelta(microseconds=1))
        got = {r.member_ref: r.stale
               for r in self._resolve(self._reach("space-fresh-edge"))
               .recipients}
        self.assertEqual(
            got, {at: False, past: True},
            "the freshness threshold is not a boundary anybody declared: "
            "one microsecond decides a doubt axis that is sealed "
            "immutable, and the two rows either side of it must disagree")

    # **A DEAD DUPLICATE, DOCKETED AND DELIBERATELY NOT REMOVED.**
    # `resolve_people` carries its own `if not card_id or not
    # card_id.strip()` check immediately above `assert_active_card`,
    # which refuses the same inputs — a sweep deleted it and this family
    # plus eleven neighbouring modules stayed GREEN. That violates the
    # referee's own stated law (*"ONE REFEREE FOR ALL COPIES OF A
    # LAW"*), and the instinct is to delete the copy.
    #
    # It is NOT deleted here, and the reason is the boundary of this
    # arc: **this round is test-hardening only.** Removing a production
    # line — even a provably dead one — is a production change and is
    # owed its own arc and its own door. Docketed as exactly that:
    # `people.py:350-353`, a dead duplicate of `assert_active_card`'s
    # first clause.

    def test_A_DROPPED_CLASS_IS_REFUSED_EVEN_WHEN_OTHERS_SURVIVE(self):
        """**THE SIBLING'S FOUR SHAPES ALL EMPTY THE LIST, so the
        backstop caught them and the leg never had to.**
        `A_RESHAPED_RELATION_LAW_REFUSES_INSTEAD_OF_GOING_QUIET` drives
        `ARRAY[lower('A')::text]` — a SINGLE computed member — and the
        per-item refusal can be turned into a silent `continue` with
        that witness still green, because the resulting class list is
        EMPTY and `if not classes` raises instead.

        A MIXED array is the shape the docstring actually describes: *"a
        class named outside `[a-z_]+` was DROPPED"*. One literal
        survives, the computed member vanishes, the list is non-empty,
        nothing raises — and `coverage_gap` goes permanently quiet about
        exactly the class it exists to warn about."""
        mixed = ("CHECK ((relation = ANY (ARRAY['residence'::text,"
                 "lower('A')::text])))")
        with self.assertRaises(ValueError) as caught:
            parse_relation_law(mixed)
        self.assertIn("lower", str(caught.exception),
                      "the refusal does not name the member it could not "
                      "read, so an operator cannot see which class went "
                      "missing")
        # POSITIVE CONTROL: the same array with both members literal is
        # accepted whole — a parser that refused everything would pass
        # the assertion above.
        self.assertEqual(
            parse_relation_law("CHECK ((relation = ANY (ARRAY["
                               "'residence'::text,'role'::text])))"),
            ("residence", "role"))


if __name__ == "__main__":
    unittest.main()
