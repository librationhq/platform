# G-19 piece 6 · §5.5 STEP 6 — THE SEAL. The last step, and the only
# IRREVERSIBLE one.
#
# `spine.impact_snapshots` is INSERT-only with an ENABLE ALWAYS trigger
# covering UPDATE, DELETE **and** TRUNCATE. Every refusal witnessed here
# exists because the alternative is a wrong record that cannot be
# corrected — the number an operator is asked to ratify, forever.
import json
import pathlib
import sys
import hashlib
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.criteria.people import (
    NO_DOUBT_EXPANSION_CEILING, NO_MAGNITUDE_SEEDS, SEC_5_6_THRESHOLDS,
    not_consumed,
    _assert_lawful_threshold, _assert_no_free_prose,  # noqa: E402
    Audience, Recipient, dedupe, seal_assessment)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)
RELEASE = "meridian-ridge-graph/v0"   # seeded, and FK'd from the snapshot


def _opaque(*parts):
    """An opaque, stable stand-in for a membership row id — carrying no
    person and no place, exactly as the real UUID carries neither."""
    return hashlib.blake2b("::".join(parts).encode(), digest_size=8).hexdigest()


def _r(member, entity="space-a", *, declared=False, source="sis.housing",
       as_of=None,
       high_need=False):
    return Recipient(
        member_ref=member, entity_ref=entity,
        entity_path=((entity, "contains", entity),), relation="residence",
        source="member.declaration" if declared else source,
        as_of=as_of if as_of is not None else NOW - timedelta(hours=1),
        declared=declared, high_need=high_need,
        # §5.6: the sealed trace holds THIS, not the person and not the
        # place. **The first version of this fixture built it as
        # `ref::{member}::{entity}` — and the anti-locating witness
        # below CAUGHT IT**, because a reference that spells out the
        # person beside the place IS the map, whatever it is named. Real
        # refs are row UUIDs, so these are opaque and merely distinct.
        membership_ref=_opaque(member, entity))


class SealAssessment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            return str(cur.fetchone()[0])

    def _aud(self, recipients, **kw):
        kw.setdefault("tenant_id", T1)
        kw.setdefault("card_id", self._card())
        kw.setdefault("release_id", RELEASE)
        kw.setdefault("ontology_release", "synthetic-campus-ontology/v0")
        kw.setdefault("freshness_threshold_seconds", 172800)
        # The bounds `expand()` consumed, as it now records them. The
        # fixture states them rather than defaulting them, because a
        # default here would let the seal's §5.6 referee pass on a value
        # no step ever produced.
        kw.setdefault("thresholds", {
            "depth_bound": 3,
            "doubt_expansion": {"doubt": False, "relations": None}})
        return Audience(recipients=recipients, **kw)

    def _seal(self, audience, version="criteria/v1", **registry):
        registry.setdefault("magnitude_seeds", NO_MAGNITUDE_SEEDS)
        registry.setdefault("doubt_expansion_ceiling",
                            NO_DOUBT_EXPANSION_CEILING)
        return seal_assessment(self.conn, audience=audience,
                               criteria_version=version,
                               registry_thresholds=registry)

    # ── the guards a door found unwitnessed ──────────────────────────
    def test_THE_SEALED_EVENT_COUNTS_PEOPLE_NOT_ROWS(self):
        """The snapshot's `recipient_count` was witnessed; **the EVENT
        payload's was not**, and they are computed from different
        objects. §5.5's magnitude bands say *">25 MEMBERS"*, so a
        payload counting membership ROWS would report a person with
        three reasons as three people — inflating an anomaly band that
        exists to catch a poisoned feed."""
        aud = dedupe(self._aud((
            _r("dup-person", "space-a"), _r("dup-person", "space-b"),
            _r("other-person", "space-a"))))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "card_id = %s AND literal = 'impact.assessed'",
                        (aud.card_id,))
            payload, = cur.fetchone()
        self.assertEqual(payload["recipient_count"], 2,
                         "the event counted membership ROWS, not PEOPLE "
                         "— §5.5's bands are stated in members")

    def test_THE_SEAL_REFUSES_WITH_NO_SESSION_TENANT(self):
        """The seal calls `assert_session_tenant`, and nothing witnessed
        it here. Without a session tenant the RLS policy on
        `spine.impact_snapshots` matches nothing, so the INSERT fails on
        a policy violation rather than announcing the real cause — and
        on the READ side an unset tenant is the SILENT ZERO the guard
        exists for."""
        # **THE FIRST VERSION OF THIS WITNESS ASSERTED AGAINST A
        # PRECONDITION IT NEVER ESTABLISHED**, in two ways at once: it
        # named `spine.tenant_id` (the GUC is `app.tenant_id`) and it
        # passed `true` for `is_local`, which scopes the setting to the
        # current transaction — and in autocommit that transaction ends
        # before the next statement. The seal ran with the tenant fully
        # set and, correctly, did not refuse. **The witness reported a
        # missing guard that was there all along.**
        aud = dedupe(self._aud((_r("member-1"),)))
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id','',false)")
        try:
            with self.assertRaises(Exception) as caught:
                self._seal(aud)
        finally:
            with self.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                            (T1,))
        self.assertIn("tenant", str(caught.exception).lower(),
                      "it failed for some other reason, so this witness "
                      "does not show the guard runs")

    # ── §5.6's threshold set (door finding #6) ───────────────────────
    def test_THE_SEALED_THRESHOLDS_DO_NOT_DEPEND_ON_KEY_ORDER(self):
        """**ASSERT THE PROPERTY, NOT THE PROXY.** The proxy was
        `json.dumps(..., sort_keys=True)`, and a sabotage removing it
        survived — because for a `jsonb` column Postgres canonicalizes
        key order regardless, so the Python sort was inert. What §5.6
        actually needs is that two identical threshold sets seal
        EQUAL and a retuned one seals DIFFERENT, whatever order the
        writer happened to build the dict in."""
        base = {"depth_bound": 3,
                "doubt_expansion": {"doubt": False, "relations": None}}
        shuffled = {k: base[k] for k in reversed(list(base))}
        sealed = []
        for thresholds in (base, shuffled, {**base, "depth_bound": 2}):
            aud = dedupe(self._aud((_r("m-order"),), thresholds=thresholds))
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT threshold_versions FROM "
                            "spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                sealed.append(cur.fetchone()[0])
        self.assertEqual(sealed[0], sealed[1],
                         "the same thresholds sealed differently because "
                         "the writer built the dict in another order")
        self.assertNotEqual(sealed[0], sealed[2],
                            "a RETUNED depth bound sealed identically — "
                            "§5.6's whole reason for recording these")

    def test_AN_EMPTY_THRESHOLD_IS_REFUSED_LIKE_A_MISSING_ONE(self):
        """**A SABOTAGE SURVIVED AND BOUGHT THIS.** The referee tested
        `is None`, so a caller passing `{}` for the magnitude seeds
        sealed a row whose absence said nothing about itself — which is
        the same unreadable record as omitting the key, in an immutable
        row. `0` stays lawful for the depth bound: seeds-only is a real
        traversal."""
        aud = dedupe(self._aud((_r("member-1"),)))
        # **`0` AND `False` TOO, which a door sealed past the first
        # version.** It exempted every name via `isinstance(x, int)` —
        # and `isinstance(False, int)` is True in Python — so a
        # magnitude absence of `0` or `False` sealed as an absence that
        # says nothing about itself, in a row nobody can correct.
        for seeds in (0, False):
            with self.assertRaises(ValueError) as caught:
                self._seal(aud, magnitude_seeds=seeds)
            self.assertIn("magnitude_seeds", str(caught.exception))
        # …and a free-form caller payload is refused by shape: this
        # column has no reference indirection, so anything sealed here
        # can never shred.
        with self.assertRaises(ValueError) as caught:
            self._seal(aud, magnitude_seeds={"note": "arbitrary text"})
        self.assertIn("free text", str(caught.exception))
        self.assertIn("magnitude_seeds.note", str(caught.exception),
                      "the refusal does not say WHERE the free text is, "
                      "which is the whole value of a recursive law")
        zero = dedupe(self._aud((_r("member-1"),), thresholds={
            "depth_bound": 0,
            "doubt_expansion": {"doubt": False, "relations": None}}))
        self._seal(zero)  # a bound of 0 is lawful and must not be refused

    def test_A_RECIPIENT_WITH_NO_AS_OF_IS_REFUSED_NOT_SUBSTITUTED(self):
        """**NO FIXTURE COULD SHOW THIS, so a sabotage of the refusal
        survived.** Digesting a missing `as_of` as `""` made two
        unknown-freshness recipients digest identically to each other
        and to any future one — the digest could not tell "we do not
        know when this was true" from "this is the same evidence"."""
        bad = dedupe(self._aud((_r("member-1", as_of="not-a-time"),)))
        with self.assertRaises(ValueError) as caught:
            self._seal(bad)
        self.assertIn("as_of", str(caught.exception))

    def test_THE_SEAL_CARRIES_EVERY_THRESHOLD_SECTION_5_6_NAMES(self):
        """§5.6: *"the full Registry-threshold version set the
        computation consumed (depth bound, doubt-expansion ceiling,
        magnitude seeds) — a threshold retuned between approval and
        replay must break the digest, or byte-reproducibility is a
        fiction."* Every one of the three was absent from the sealed
        row: the first two because `expand()` took them as parameters
        and never put them in its RESULT, the third because no
        magnitude-seed registry exists to consume.

        **The referee is over §5.6's LIST, not over the module's.** A
        threshold a step starts consuming arrives in the seal without
        an edit here; a threshold the LAW names and nobody supplies is
        refused."""
        aud = dedupe(self._aud((_r("member-1"),)))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT threshold_versions FROM "
                        "spine.impact_snapshots WHERE card_id = %s",
                        (aud.card_id,))
            sealed, = cur.fetchone()
        for name in SEC_5_6_THRESHOLDS:
            self.assertIn(name, sealed,
                          f"§5.6 names {name} and the sealed row has no "
                          f"such key — the row is immutable, so this is "
                          f"unrecoverable after the fact")
        self.assertEqual(sealed["depth_bound"], 3,
                         "the depth bound sealed is not the one the "
                         "traversal consumed")
        self.assertEqual(sealed["magnitude_seeds"], NO_MAGNITUDE_SEEDS,
                         "the absence is not RECORDED as an absence — a "
                         "reader cannot tell 'consumed none' from 'we "
                         "forgot to write it'")

    def test_A_THRESHOLD_THE_LAW_NAMES_AND_NOBODY_SUPPLIES_IS_REFUSED(self):
        """The referee has to REFUSE, not warn: the row is INSERT-only
        with an `ENABLE ALWAYS` trigger, so a snapshot sealed without
        its bounds can never be corrected."""
        aud = dedupe(self._aud((_r("member-1"),), thresholds={}))
        with self.assertRaises(ValueError) as caught:
            self._seal(aud)
        self.assertIn("depth_bound", str(caught.exception))
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots "
                        "WHERE card_id = %s", (aud.card_id,))
            self.assertEqual(cur.fetchone()[0], 0,
                             "it refused AND still sealed a row")

    def test_THE_RATIFIED_DOUBT_CEILING_IS_DECLARED_ABSENT_NOT_SUBSTITUTED(self):
        """**A door refused the first version for filing the doubt
        SWITCH under the ratified CEILING's name.** GROUNDWORK §7d row 9
        ratifies *"Doubt-expansion ceiling (fraction of tenant
        population) — 10%"* (D-048), and §5.6 states it as an expansion
        exceeding a fraction of the tenant's population needing
        ratification before send. Nothing in this engine measures a
        population. Under the law's name, the switch ALSO made the
        referee dead code for that key — the dict is always non-empty,
        so the one threshold most needing refusal was silently
        satisfied."""
        aud = dedupe(self._aud((_r("member-1"),)))
        with self.assertRaises(ValueError) as caught:
            seal_assessment(self.conn, audience=aud,
                            criteria_version="criteria/v1",
                            registry_thresholds={
                                "magnitude_seeds": NO_MAGNITUDE_SEEDS})
        self.assertIn("doubt_expansion_ceiling", str(caught.exception))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT threshold_versions FROM "
                        "spine.impact_snapshots WHERE card_id = %s",
                        (aud.card_id,))
            sealed, = cur.fetchone()
        self.assertFalse(sealed["doubt_expansion_ceiling"]["consumed"])
        self.assertIn("10%",
                      sealed["doubt_expansion_ceiling"]["ratified_value"],
                      "the declared absence does not cite the ratified "
                      "value it is not consuming — which is how the "
                      "first version came to claim no registry existed")
        self.assertIn("GROUNDWORK",
                      sealed["magnitude_seeds"]["ratified_value"])
        self.assertIsNot(sealed["doubt_expansion"], None,
                         "the switch this engine DID consume is gone")

    def test_THE_CONTENT_LAW_HOLDS_ON_BOTH_CHANNELS(self):
        """**THE CURE RE-CREATED ITS OWN DEFECT ONE FIELD OVER**, which
        this repo has a migration named for. The shape law ran over
        `registry_thresholds` only — and `Audience.thresholds` is a
        public dict on a public dataclass, copied into the seal
        unfiltered. A door sealed the SAME key with the SAME free-form
        payload my own test asserts is refused, straight through the
        sibling channel, into an INSERT-only row. **The test certifying
        the guard could not see its own bypass** — the one-sided-test
        root cause I had diagnosed in `is_name_shaped` one commit
        earlier."""
        payload = {"note": "arbitrary free text a caller chose",
                   "anything": [1, {"nested": "prose"}]}
        aud = dedupe(self._aud((_r("member-1"),), thresholds={
            "depth_bound": 3,
            "doubt_expansion": {"doubt": False, "relations": None},
            "magnitude_seeds": payload}))
        with self.assertRaises(ValueError) as caught:
            seal_assessment(
                self.conn, audience=aud, criteria_version="criteria/v1",
                registry_thresholds={
                    "doubt_expansion_ceiling": NO_DOUBT_EXPANSION_CEILING})
        self.assertIn("magnitude_seeds", str(caught.exception))

    def test_A_DECLARED_ABSENCE_MUST_ACTUALLY_DECLARE_SOMETHING(self):
        """The law checked key NAMES, so any three-key dict passed. A
        door sealed `why` as a nested list, sealed an "absence" whose
        `consumed` was True, and sealed `not_consumed(ratified="",
        why="")` — an absence citing nothing, which is exactly the
        falsehood that made the first door refuse this piece."""
        aud = dedupe(self._aud((_r("member-1"),)))
        for bad in (
                {"consumed": False, "ratified_value": "x",
                 "why": {"not": ["even", "a", "string"]}},
                {"consumed": True, "ratified_value": "x", "why": "y"},
                {"consumed": False, "ratified_value": "", "why": ""},
                {"consumed": False, "ratified_value": "   ", "why": "y"}):
            with self.assertRaises(ValueError) as caught:
                self._seal(aud, magnitude_seeds=bad)
            self.assertIn("magnitude_seeds", str(caught.exception))

    def test_THE_LAWS_THREE_NAMES_COME_FROM_THE_LAW(self):
        """`SEC_5_6_THRESHOLDS` is a literal list, justified as a
        QUOTATION of §5.6 — the one place an enumeration belongs. A
        door accepted the justification and named the gap: nothing
        pinned it, and its only consumer iterated the constant against
        a row that same constant produced — the implementation checked
        against itself. `damper.py` carries the precedent: "hand-verified
        once is free to drift silently; this is not." So the names are
        read back out of ARCHITECTURE.md's own sentence."""
        text = (pathlib.Path(__file__).resolve().parents[3]
                / "ARCHITECTURE.md").read_text()
        # **ANCHORED INSIDE §5.6**, not at the first match in the
        # file: a door inserted a decoy restatement earlier in the
        # document and this passed while §5.6 itself said something
        # else. A whole-file substring search binds to whichever
        # occurrence comes first, which is not necessarily the law.
        section = text.index("### 5.6 Notify")
        i = text.index("full Registry-threshold version set", section)
        # The parenthetical, up to the em-dash that begins the rationale
        # — not up to the first ")", which runs on into a sentence that
        # has commas of its own and made a count-based check read 4.
        listed = text[text.index("(", i) + 1:text.index("—", i)]
        names = [n.strip().replace(" ", "_").replace("-", "_")
                 for n in listed.replace("\n", " ").split(",")]
        self.assertEqual(
            list(SEC_5_6_THRESHOLDS), names,
            "the module's quotation of §5.6 no longer matches §5.6's "
            "own sentence — a threshold the law names is one the "
            "seal's referee cannot see")

    def test_NO_KEY_ESCAPES_THE_CONTENT_LAW(self):
        """**THE GUARD STOPPED AT THE BOUNDARY OF THE DEMONSTRATION,
        TWICE.** A door proved a bypass on `magnitude_seeds`; the first
        cure guarded that channel, the second guarded that name and its
        two siblings — and free content stayed reachable through EVERY
        other key, including three the engine writes itself, and
        including registry keys an earlier refused version DID check.

        So this walks the keys the whitelist missed, through both
        channels, and it does not name §5.6's three at all — a law
        stated over three names is what it is testing the absence of."""
        aud = dedupe(self._aud((_r("member-1"),)))
        prose = {"note": "arbitrary free text a caller chose",
                 "anything": [1, {"nested": "prose"}]}
        # ① the values the engine writes itself, each by its REACHABLE
        #    path. `ontology_release` and `rules_applied` are overwritten
        #    from the TYPED FIELDS, so prose reaches the row through the
        #    field and not through the dict — which is how the door
        #    measured it, and why attacking the dict entry proves
        #    nothing about them.
        bad = dedupe(self._aud((_r("member-1"),), thresholds={
            "depth_bound": 3,
            "doubt_expansion": prose}))
        with self.assertRaises(ValueError) as caught:
            self._seal(bad)
        self.assertIn("doubt_expansion", str(caught.exception))

        field = dedupe(self._aud(
            (_r("member-1"),),
            ontology_release="a release named in a whole sentence"))
        with self.assertRaises(ValueError) as caught:
            self._seal(field)
        self.assertIn("ontology_release", str(caught.exception))

        rules = dedupe(self._aud(
            (_r("member-1"),),
            rules_applied=(("a rule named in prose", "v0"),)))
        with self.assertRaises(ValueError) as caught:
            self._seal(rules)
        self.assertIn("rules_applied", str(caught.exception))
        # ② an EXTRA key, through either channel — the registry case is
        #    a regression the narrowing introduced.
        with self.assertRaises(ValueError):
            self._seal(aud, extra_seed=prose)
        extra = dedupe(self._aud((_r("member-1"),), thresholds={
            "depth_bound": 3,
            "doubt_expansion": {"doubt": False, "relations": None},
            "some_other_threshold": prose}))
        with self.assertRaises(ValueError):
            self._seal(extra)
        # ③ a free-text KEY, not just a free-text value
        keyed = dedupe(self._aud((_r("member-1"),), thresholds={
            "depth_bound": 3,
            "doubt_expansion": {"doubt": False, "relations": None},
            "a key with spaces in it": 1}))
        with self.assertRaises(ValueError):
            self._seal(keyed)

    def test_A_BARE_BOOLEAN_IS_NOT_A_THRESHOLD(self):
        """**A REGRESSION THE TOTAL LAW INTRODUCED.** Making the law
        universal meant admitting `bool` as a leaf — `doubt_expansion`
        nests one — and that let a TOP-LEVEL `magnitude_seeds: true`
        through, which the previous version refused. An absence of
        `true` says nothing about itself, in a row that cannot be
        corrected; that is the defect `not_consumed()` exists to
        prevent, closed for `0` and `False` one round earlier."""
        aud = dedupe(self._aud((_r("member-1"),)))
        for seeds in (True, False):
            with self.assertRaises(ValueError) as caught:
                self._seal(aud, magnitude_seeds=seeds)
            self.assertIn("magnitude_seeds", str(caught.exception))
        # …and a NESTED bool stays lawful, where a bool means something.
        self._seal(dedupe(self._aud((_r("member-1"),), thresholds={
            "depth_bound": 3,
            "doubt_expansion": {"doubt": True, "relations": ["below"]}})))

    def test_THE_PROSE_BOUND_IS_ON_THE_ROW_NOT_ONLY_THE_FIELD(self):
        """The 500-character cap read as a bound on quantity and bounded
        one field at a time: a door sealed 50 lawful declarations —
        48,522 characters of caller prose — into one immutable row, each
        field inside its cap."""
        aud = dedupe(self._aud((_r("member-1"),)))
        # ① many keys and NO prose — the count limb alone. The first
        #    version used 50 fat declarations, whose prose tripped the
        #    other limb first, so dropping the count check stayed green:
        #    **a two-limb guard needs a case only each limb can catch.**
        with self.assertRaises(ValueError) as caught:
            self._seal(aud, **{f"seed-{i}": i for i in range(40)})
        self.assertIn("thresholds", str(caught.exception))
        # ② FEW keys, much prose — the limb the first version of this
        #    witness could not see, because 50 keys tripped the COUNT
        #    before the prose was ever summed. Two limbs, two cases.
        with self.assertRaises(ValueError) as caught:
            self._seal(aud, **{f"seed-{i}": not_consumed(
                ratified="x" * 450, why="y" * 450) for i in range(6)})
        self.assertIn("characters of citation prose",
                      str(caught.exception))
        # ③ ONE key, no citations, few keys — the volume limb alone.
        #    A door sealed 309,764 characters this way, six times what
        #    motivated the guard: 5,000 name-shaped leaves inside a
        #    single key, which is neither a key the count limb sees nor
        #    a citation the prose limb sums. **The row bound did not
        #    bound the row.**
        with self.assertRaises(ValueError) as caught:
            self._seal(dedupe(self._aud((_r("member-1"),), thresholds={
                "depth_bound": 3,
                "doubt_expansion": {"doubt": False, "relations": None},
                "joined": ["token_" + "x" * 50 for _ in range(5000)]})))
        self.assertIn("serialized bytes", str(caught.exception))
        # ④ a declaration with `ratified_value` and no `why` REFUSES —
        #    it used to raise `KeyError` from inside the volume sum,
        #    which fails closed but is not the refusal a caller catches.
        with self.assertRaises(ValueError):
            self._seal(aud, odd={"ratified_value": "AB1234"})
        # …and a handful of ordinary declarations still seals.
        self._seal(aud, extra=not_consumed(
            ratified="GROUNDWORK §7d row 7 — envelope tolerance",
            why="the B-5 envelope check is approval-side and unbuilt"))

    def test_A_THRESHOLD_CANNOT_NEST_WITHOUT_BOUND(self):
        """The recursion has a depth cap and nothing witnessed it — a
        sabotage raising it to 10,000 survived. A threshold is a bound;
        it has no reason to be a tree, and an unbounded recursion over
        caller-supplied structure is a way to spend the process before
        the refusal ever lands."""
        deep = 1
        for _ in range(8):
            deep = {"a": deep}
        aud = dedupe(self._aud((_r("member-1"),), thresholds={
            "depth_bound": 3,
            "doubt_expansion": {"doubt": False, "relations": None},
            "nested": deep}))
        with self.assertRaises(ValueError) as caught:
            self._seal(aud)
        self.assertIn("nests deeper", str(caught.exception))
        # …and the shapes a real threshold needs still pass: a list of
        # [name, version] pairs is three levels down.
        ok = dedupe(self._aud((_r("member-1"),), thresholds={
            "depth_bound": 3,
            "doubt_expansion": {"doubt": True, "relations": ["below"]},
            "pairs": [["adjacent_to", "v0"], ["contains", "v0"]]}))
        self._seal(ok)

    def test_THE_ENGINES_OWN_VALUES_PASS_THE_LAW_IT_IMPOSES(self):
        """**A LAW THAT REFUSED THE ENGINE'S OWN OUTPUT WOULD BE THE
        DEFECT IT GUARDS AGAINST.** Every value the seal writes itself —
        the traversal's bounds, the ontology release, the rules applied,
        the freshness threshold — must satisfy the law now stated over
        all of them, or the sentence in `0062` is false again."""
        aud = dedupe(self._aud((_r("member-1"),)))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT threshold_versions FROM "
                        "spine.impact_snapshots WHERE card_id = %s",
                        (aud.card_id,))
            sealed, = cur.fetchone()
        self.assertGreaterEqual(len(sealed), 6)
        for name, value in sealed.items():
            _assert_no_free_prose("<key>", name)
            _assert_lawful_threshold(name, value)

    def test_A_NAIVE_AS_OF_IS_REFUSED_NOT_LOCALIZED(self):
        """A naive `datetime` HAS `astimezone`, and
        `naive.astimezone(UTC)` reads it in the HOST's local zone — so
        the digest this piece cured of session-timezone dependence
        stayed host-dependent one layer down, under a comment saying no
        session setting could move it. A door found it; a sabotage of
        the fix then survived, because no fixture carried a naive
        `as_of` for it to bite."""
        naive = datetime(2026, 8, 5, 4, 0)   # no tzinfo
        self.assertIsNone(naive.tzinfo)
        bad = dedupe(self._aud((_r("member-1", as_of=naive),)))
        with self.assertRaises(ValueError) as caught:
            self._seal(bad)
        self.assertIn("as_of", str(caught.exception))

    def test_A_CALLER_DICT_CANNOT_SHADOW_WHAT_THE_STEP_RECORDED(self):
        """**THIS WITNESS ASSERTED THE INVERSION, WITH ITS OWN FIXTURE
        LABELS BACKWARDS.** A door found the seal's comment promising
        "adds only what it alone knows" while `update()` overwrote, and
        I switched to `setdefault()` — which measured, strictly WEAKENED
        the code: no step writes these keys into `.thresholds`, so
        `setdefault` protected nothing and its only reachable effect was
        to let a caller-supplied dict entry SHADOW the typed field the
        step actually wrote. The old test named the typed field
        "what-the-seal-would-write" and the dict entry
        "what-the-step-consumed" — exactly inverted — and asserted the
        shadow held.

        The typed field IS what the step consumed. `ontology_release` is
        the release `union_declared_dependencies` refuses to let drift,
        because `high_need` would otherwise "come from a law the reached
        set was never computed under". A false one is material."""
        aud = dedupe(self._aud(
            (_r("member-1"),),
            ontology_release="the-release-the-step-actually-ran-under",
            thresholds={
                "depth_bound": 3,
                "doubt_expansion": {"doubt": False, "relations": None},
                "ontology_release": "a-release-nothing-ran-under"}))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT threshold_versions FROM "
                        "spine.impact_snapshots WHERE card_id = %s",
                        (aud.card_id,))
            sealed, = cur.fetchone()
        self.assertEqual(sealed["ontology_release"],
                         "the-release-the-step-actually-ran-under",
                         "a caller-supplied dict entry shadowed the "
                         "typed field the step wrote")

    def test_A_STEP_AND_THE_CALLER_CANNOT_BOTH_SUPPLY_A_THRESHOLD(self):
        """If both supplied one, the seal would silently pick — and the
        sealed row would name a threshold that may not be the one the
        computation ran with."""
        aud = dedupe(self._aud((_r("member-1"),)))
        with self.assertRaises(ValueError) as caught:
            self._seal(aud, depth_bound=9)
        self.assertIn("depth_bound", str(caught.exception))

    def test_THE_DOUBT_CEILING_DISTINGUISHES_EVERY_RELATION_FROM_A_LIST(self):
        """`relations=None` means EVERY lawful relation — a materially
        wider audience than a named list. If the seal flattened the two
        into one shape, a margin retuned from `["below"]` to
        unrestricted would replay bigger with nothing in the row to say
        a threshold moved."""
        seen = []
        for relations in (None, ["below"]):
            aud = dedupe(self._aud((_r("m-ceiling"),), thresholds={
                "depth_bound": 3,
                "doubt_expansion": {"doubt": True,
                                            "relations": relations}}))
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT threshold_versions FROM "
                            "spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                seen.append(cur.fetchone()[0]["doubt_expansion"])
        self.assertNotEqual(seen[0], seen[1],
                            "an unrestricted margin and a one-relation "
                            "margin sealed identically")

    # ── the seal itself ──────────────────────────────────────────────
    def test_THE_SNAPSHOT_AND_ITS_SEAL_LAND_TOGETHER(self):
        aud = dedupe(self._aud((_r("member-1"), _r("member-2"))))
        sid = self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_count, criteria_version, "
                        "graph_release_ref, length(memberships_digest) "
                        "FROM spine.impact_snapshots WHERE snapshot_id = %s",
                        (sid,))
            count, version, release, dlen = cur.fetchone()
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = 'impact.assessed' AND card_id = %s",
                        (aud.card_id,))
            payload = cur.fetchone()[0]
        self.assertEqual((count, version, release, dlen),
                         (2, "criteria/v1", RELEASE, 32))
        self.assertEqual(payload["snapshot_id"], sid)

    def test_RECIPIENT_COUNT_COUNTS_PEOPLE_NOT_REASONS(self):
        """§5.5's magnitude guard parks a delta *">5% of the audience or
        >25 MEMBERS"*, and `0006` gave the column no comment saying
        which. One member reached by a membership AND by their own
        declaration is ONE — the duplicate a door pinned."""
        aud = dedupe(self._aud((
            _r("member-1"), _r("member-1", "asset-x", declared=True),
            _r("member-2"))))
        self.assertEqual(len(aud.recipients), 3)
        sid = self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_count FROM spine.impact_snapshots "
                        "WHERE snapshot_id = %s", (sid,))
            self.assertEqual(cur.fetchone()[0], 2,
                             "the sealed count is REASONS — one person is "
                             "counted twice for having two of them, and "
                             "this row is immutable")

    def test_AN_UNDEDUPED_AUDIENCE_IS_REFUSED(self):
        """`people` is `None` until step 5 runs. Sealing then would
        write a count of REASONS into a column that means PEOPLE — into
        a row no UPDATE, DELETE or TRUNCATE can correct."""
        with self.assertRaises(ValueError) as caught:
            self._seal(self._aud((_r("member-1"),)))
        self.assertIn("deduped", str(caught.exception))

    def test_EVERY_WAY_THE_ANSWER_IS_SHORT_RIDES_IN_THE_SEAL(self):
        """**DERIVED OVER THE AUDIENCE, NOT A LIST.** §5.5 makes each of
        these a VISIBLE narrowing; a seal recording only the count makes
        them un-auditable the moment the row is immutable."""
        aud = dedupe(self._aud(
            (_r("member-1"),), truncated_at_depth=True,
            unfollowed=("space-beyond",), unknown_seeds=("space-typo",),
            coverage_gap=(("role", NOW),), stale_sources=("sis.batch",),
            entities_without_people=("hallway",),
            entities_whose_people_were_all_excluded=("space-y",),
            entities_whose_declarations_were_all_revoked=("asset-x",),
            possible_ref_case_mismatch=("Space-A",),
            included_without_named_relation=("space-unnamed",)))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "literal = 'impact.assessed' AND card_id = %s",
                        (aud.card_id,))
            payload = cur.fetchone()[0]
        for field, expected in (
                ("truncated_at_depth", True),
                ("unfollowed", ["space-beyond"]),
                ("unknown_seeds", ["space-typo"]),
                ("coverage_gap", ["role"]),
                ("stale_sources", ["sis.batch"]),
                ("entities_without_people", ["hallway"]),
                ("entities_whose_people_were_all_excluded", ["space-y"]),
                ("entities_whose_declarations_were_all_revoked", ["asset-x"]),
                ("possible_ref_case_mismatch", ["Space-A"]),
                # **THE ONE THAT IS NOT A SHORTNESS**, riding the same
                # rail for the same reason: C5-9's margin default put
                # somebody in the set whom no chosen relation named, and
                # an operator ratifying a narrowing must be able to see
                # that before the row goes immutable.
                ("included_without_named_relation", ["space-unnamed"])):
            with self.subTest(field=field):
                self.assertEqual(payload[field], expected,
                                 f"{field} is not in the seal — §5.5 makes "
                                 "it a visible narrowing and the row is "
                                 "immutable")

    def test_THE_TRACE_CARRIES_EVERY_REASON_AND_THE_CORROBORATION(self):
        """§5.5 step 5: each recipient carries an inclusion-reason
        trace. Sealed, so a person can be told why — or an auditor can
        see that no single reason was clean on both axes."""
        aud = dedupe(self._aud((
            _r("member-1"), _r("member-1", "asset-x", declared=True,
                               high_need=True))))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                        "WHERE card_id = %s", (aud.card_id,))
            traces = cur.fetchone()[0]
        self.assertEqual(len(traces), 1)
        # **REFERENCES, NOT INLINE PERSON-DATA (§5.6).** The trace
        # carries row ids and the shape of the reasoning — never the
        # person↔place pair, which a door rebuilt into the forbidden map
        # from this column with one CREATE VIEW, permanently, because
        # the row is INSERT-only and the D-023.1 shred clock can never
        # reach inline data.
        self.assertEqual(len(traces[0]["reason_refs"]), 2,
                         "the sealed trace kept one reference — the other "
                         "half of why this person was notified is gone")
        self.assertNotIn("member_ref", json.dumps(traces),
                         "the sealed trace names a PERSON inline")
        self.assertNotIn("space-a", json.dumps(traces),
                         "the sealed trace names a PLACE inline — with a "
                         "person beside it that is the map §5.5 forbids")
        self.assertTrue(traces[0]["high_need"])
        self.assertTrue(traces[0]["declared"])
        # **THIS LINE ASSERTS THE KEY AND NOT THE ANSWER.** Sealing a
        # constant `False` into it left this witness green — see
        # `THE_SEALED_CORROBORATION_IS_THE_ANSWER_AND_NOT_THE_KEY`
        # below, which pins the value in both directions. Kept, and
        # now labelled with what it actually measures.
        self.assertIn("corroborated_by_one_reason", traces[0])

    # ── the input boundary, where every door has found the defect ────
    def test_EVERY_MISSING_NOT_NULL_REFUSES_RATHER_THAN_GUESSING(self):
        aud = dedupe(self._aud((_r("member-1"),)))
        from dataclasses import replace
        with self.assertRaises(ValueError):          # no graph release
            self._seal(replace(aud, release_id=""))
        with self.assertRaises(ValueError):          # no card binding
            self._seal(replace(aud, card_id=""))
        for bad in ("has a space", "", "x" * 65):
            with self.subTest(version=bad[:12]), self.assertRaises(ValueError):
                self._seal(aud, version=bad)

    def test_A_ONE_IDENTITY_SWAP_UNDER_CONSTANT_COUNT_BREAKS_THE_DIGEST(self):
        """**§5.6's negative acceptance criterion, verbatim:** *"a
        one-identity swap under constant count and sample must FAIL
        approval verification."* A door swapped one DECLARATION HOLDER
        for another — same count, same everything else — and got a
        byte-identical digest, because `0057` had scoped the digest to
        memberships by reasoning from the column's NAME."""
        a = dedupe(self._aud((_r("m-1"), _r("m-2"),
                              _r("m-3", "asset-x", declared=True))))
        b = dedupe(self._aud((_r("m-1"), _r("m-2"),
                              _r("m-4", "asset-x", declared=True))))
        seen = []
        for aud in (a, b):
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT memberships_digest, recipient_count "
                            "FROM spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                d, n = cur.fetchone()
                seen.append((bytes(d), n))
        self.assertEqual(seen[0][1], seen[1][1], "the counts differ, so "
                                                 "this is not a swap under "
                                                 "CONSTANT count")
        self.assertNotEqual(seen[0][0], seen[1][0],
                            "two different audiences of equal size digest "
                            "identically — the approval binds a summary "
                            "and not the recipient SET")

    def test_THE_DIGEST_IS_THE_SAME_IN_EVERY_SESSION_TIMEZONE(self):
        """**THE FIRST VERSION OF THIS WITNESS COULD NOT SEE ITS OWN
        SABOTAGE.** It set `TimeZone` on the session and digested an
        audience built by `_r()` — whose `as_of` is a Python datetime
        that never went near the database. Restoring the defect
        (`.isoformat()` in place of `.astimezone(UTC).isoformat()`)
        left it GREEN, because a session setting cannot reach a value
        the session never rendered.

        So the `as_of` here is READ BACK OUT OF POSTGRES, which is where
        the defect lives: `as_of` is `timestamptz`, psycopg returns it
        as an aware datetime in the SESSION's zone, and `isoformat()`
        then writes that zone into the digest. Nothing in this repo pins
        `TimeZone` and the snapshot records none — so a verifier on a
        differently-configured session would call a truthful audience
        tampered with."""
        digests = []
        for zone in ("UTC", "America/New_York", "Asia/Kolkata"):
            with self.conn.cursor() as cur:
                # SET takes no bind parameters; `zone` is a literal from the
                # loop above, never input.
                cur.execute(f"SET TimeZone = '{zone}'")
                cur.execute("SELECT %s::timestamptz", (NOW,))
                as_of_from_pg, = cur.fetchone()
            self.assertEqual(as_of_from_pg, NOW,
                             "psycopg returned a different INSTANT, so "
                             "this witness is measuring a data bug and "
                             "not a rendering one")
            aud = dedupe(self._aud((_r("m-tz", as_of=as_of_from_pg),)))
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT memberships_digest FROM "
                            "spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                digests.append(bytes(cur.fetchone()[0]))
            with self.conn.cursor() as cur:
                cur.execute("RESET TimeZone")
        self.assertEqual(len(set(digests)), 1,
                         "the same instant digested differently per "
                         "session timezone — an unrecorded connection "
                         "setting decides whether a sealed proof verifies")

    def test_THE_DIGEST_COMMITS_TO_THE_MEMBERSHIP_EVIDENCE(self):
        """§5.5's *"memberships-as-of"*. Same evidence → same digest,
        whatever order the rows arrived in; different evidence → a
        different one. **Declared reasons are OUT by decision** (`0057`):
        they are reproducible by `0055`'s immutability instead, and the
        residual — this digest cannot DETECT a declaration change — is
        stated rather than implied."""
        a = dedupe(self._aud((_r("m-1"), _r("m-2"))))
        b = dedupe(self._aud((_r("m-2"), _r("m-1"))))   # same, reordered
        c = dedupe(self._aud((_r("m-1"), _r("m-3"))))   # different
        d = dedupe(self._aud((_r("m-1"), _r("m-2"),
                              _r("m-9", "asset-x", declared=True))))
        digests = {}
        for name, aud in (("a", a), ("b", b), ("c", c), ("d", d)):
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT memberships_digest FROM "
                            "spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                digests[name] = bytes(cur.fetchone()[0])
        self.assertEqual(digests["a"], digests["b"],
                         "row ORDER changed the digest — the same evidence "
                         "must commit to the same value")
        self.assertNotEqual(digests["a"], digests["c"],
                            "different membership evidence digests the "
                            "same, so the commitment proves nothing")
        self.assertNotEqual(
            digests["a"], digests["d"],
            "a DECLARED reason did NOT move the digest — §5.6's negative "
            "AC is that a one-identity swap under constant count must "
            "FAIL verification, and excluding declarations made it "
            "succeed for the high_need class")

    def test_THE_SEALED_ROW_CANNOT_BE_CORRECTED(self):
        """The reason every refusal above exists."""
        aud = dedupe(self._aud((_r("member-1"),)))
        sid = self._seal(aud)
        for sql in ("UPDATE spine.impact_snapshots SET recipient_count = 99 "
                    "WHERE snapshot_id = %s",
                    "DELETE FROM spine.impact_snapshots WHERE snapshot_id = %s"):
            with self.subTest(sql=sql.split()[0]):
                with self.conn.cursor() as cur:
                    with self.assertRaises(psycopg.errors.RaiseException):
                        cur.execute(sql, (sid,))

    # ── THE THIRD SWEEP'S CURES ──────────────────────────────────────
    def test_AN_ASSESSMENT_WITHOUT_A_TENANT_IS_REFUSED(self):
        """**"EVERY MISSING NOT NULL" WAS THREE OF FOUR.**
        `EVERY_MISSING_NOT_NULL_REFUSES_RATHER_THAN_GUESSING` drives
        `release_id`, `card_id` and `criteria_version` — and
        `impact_snapshots.tenant_id` is `NOT NULL` too. Deleting the
        `if not audience.tenant_id` refusal left this family and eleven
        neighbouring modules green.

        It is not a duplicate of the session guard: that one runs INSIDE
        the transaction, after the digest, the traces and the whole
        threshold referee have been computed — and it compares the
        SESSION to the audience, so an audience naming no tenant at all
        is a different fact from a session pointed at the wrong one."""
        from dataclasses import replace
        aud = dedupe(self._aud((_r("member-1"),)))
        with self.assertRaises(ValueError) as caught:
            self._seal(replace(aud, tenant_id=""))
        # **THE MESSAGE, NOT THE TYPE — and the first version of this
        # witness asserted `"tenant" in ...`, which the SESSION guard's
        # own refusal also satisfies.** Deleting the line this test names
        # left it green, because `assert_session_tenant` then refuses the
        # mismatch between a live session and an empty audience. That is
        # a different fact and a later one: it fires INSIDE the
        # transaction, after the digest, the traces and the whole
        # threshold referee, and it is about the SESSION.
        self.assertIn("an assessment names its tenant",
                      str(caught.exception),
                      "the refusal came from the session guard, so this "
                      "witness does not show the input boundary holds")
        # POSITIVE CONTROL: the same audience, tenant intact, seals.
        self.assertTrue(self._seal(aud))

    def test_THE_SEALED_CORROBORATION_IS_THE_ANSWER_AND_NOT_THE_KEY(self):
        """**`assertIn("corroborated_by_one_reason", traces[0])` CANNOT
        FAIL ON A WRONG ANSWER.** Sealing a constant `False` into that
        field left `THE_TRACE_CARRIES_EVERY_REASON_AND_THE_CORROBORATION`
        green, because the assertion tests the KEY.

        The flag is the one thing in the sealed trace that distinguishes
        *"one path was clean on BOTH axes"* from *"the two ANDs above
        were satisfied by two different partial reasons"* — the
        conjunction `Person`'s own docstring says no single reason
        supports. Sealed immutable, and read by whoever is asked to
        ratify the audience. Both directions."""
        from dataclasses import replace
        clean = dedupe(self._aud((_r("member-clean"),)))
        # Reason A: certain, on stale data. Reason B: fresh, at the
        # doubt margin. Each AND holds; no ONE reason is clean.
        assembled = dedupe(self._aud((
            replace(_r("member-split"), stale=True, under_doubt=False),
            replace(_r("member-split", "asset-x"), stale=False,
                    under_doubt=True))))
        for aud, expected in ((clean, True), (assembled, False)):
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT inclusion_traces FROM "
                            "spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                traces = cur.fetchone()[0]
            with self.subTest(corroborated=expected):
                self.assertEqual(
                    traces[0]["corroborated_by_one_reason"], expected,
                    "the sealed trace reports a corroboration the "
                    "audience does not have (or withholds one it does) "
                    "— in a row that cannot be corrected")

    def test_THE_SEALED_TRACE_NAMES_THE_EDGES_THAT_REACHED_THE_PERSON(self):
        """`edge_types` is the only part of the sealed trace that says
        HOW the walk arrived, and **nothing asserted it** — the field
        could be sealed as `[]` for every person with this family green.

        §5.6 forbids the person↔place pair inline, so the edge TYPES are
        what survives of the path: an auditor asking *"was this person
        reached by a ratified `contains` or at the `adjacent_to`
        margin?"* has this list and nothing else."""
        from dataclasses import replace
        two_ways = replace(_r("member-edges", "space-b"),
                           entity_path=(("space-a", "adjacent_to", "space-b"),
                                        ("space-b", "contains", "room-9")))
        aud = dedupe(self._aud((_r("member-edges"), two_ways)))
        self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT inclusion_traces FROM spine.impact_snapshots "
                        "WHERE card_id = %s", (aud.card_id,))
            traces = cur.fetchone()[0]
        self.assertEqual(traces[0]["edge_types"],
                         ["adjacent_to", "contains"],
                         "the sealed trace cannot say which edges reached "
                         "this person, so the doubt margin is invisible to "
                         "everyone who reads the row")

    def test_A_THRESHOLD_SHAPE_THE_ROW_CANNOT_HOLD_IS_A_NAMED_REFUSAL(self):
        """**THE CONTENT LAW'S LAST BRANCH, AND ITS NESTED KEYS.**
        `NO_KEY_ESCAPES_THE_CONTENT_LAW` drives a free-text key at the
        TOP level, which `seal_assessment` checks itself one line before
        it calls the law — so `_assert_no_free_prose`'s own recursion
        into DICT KEYS could be deleted with that witness green. And no
        witness anywhere drove a value of a type the law does not
        model.

        The type branch matters for a reason the module states in its
        own comment: every refusal here is a `ValueError`, because a
        caller writing `except ValueError` around the seal must be able
        to handle a refusal. Without it a `datetime` threshold reaches
        `json.dumps` fifty lines later and leaves as a `TypeError` —
        the exact shape `assert_active_card` was cured of."""
        aud = dedupe(self._aud((_r("member-1"),)))
        base = {"depth_bound": 3,
                "doubt_expansion": {"doubt": False, "relations": None}}
        # ① a free-text key NESTED one level down
        nested = dedupe(self._aud((_r("member-1"),), thresholds={
            **base, "registry": {"a key with spaces in it": 1}}))
        with self.assertRaises(ValueError) as caught:
            self._seal(nested)
        self.assertIn("a key with spaces in it", str(caught.exception))
        # ② a leaf of a type this immutable row has no shape for
        with self.assertRaises(ValueError) as caught:
            self._seal(aud, placed=NOW)
        self.assertIn("datetime", str(caught.exception))
        # POSITIVE CONTROL: the same two channels carrying lawful
        # content still seal, so "refuse every nesting" cannot pass.
        self._seal(dedupe(self._aud((_r("member-1"),), thresholds={
            **base, "registry": {"seed_version": "v3", "count": 12}})))

    def test_THE_DIGEST_COMMITS_TO_HOW_THE_PERSON_WAS_REACHED(self):
        """**`str(r.declared)` CAN BE DROPPED FROM THE DIGEST MATERIAL
        WITH THIS WHOLE FAMILY GREEN**, because every other witness that
        varies `declared` varies the member too — and
        `A_ONE_IDENTITY_SWAP_UNDER_CONSTANT_COUNT_BREAKS_THE_DIGEST` is
        then satisfied by the changed `member_ref` alone.

        `source` does not cover it: `spine.memberships.source` is
        `[!-~]{1,64}` with **no vocabulary CHECK** (measured), so a
        mirrored SIS row may lawfully carry the string
        `member.declaration` while being nothing of the kind. Two
        recipients identical in every sealed field except *whether the
        person asked to be told* would then digest byte-identically —
        §5.6's negative acceptance criterion, on the flag §5.5 uses to
        tell a member's own standing request from a registrar row."""
        digests = {}
        for label, r in (
                ("declared", _r("m-same", declared=True)),
                # …the SAME source string, from the mirror, NOT declared.
                ("mirrored", _r("m-same", source="member.declaration"))):
            aud = dedupe(self._aud((r,)))
            self._seal(aud)
            with self.conn.cursor() as cur:
                cur.execute("SELECT memberships_digest, recipient_count FROM "
                            "spine.impact_snapshots WHERE card_id = %s",
                            (aud.card_id,))
                d, n = cur.fetchone()
            digests[label] = (bytes(d), n)
        self.assertEqual(digests["declared"][1], digests["mirrored"][1],
                         "the counts differ, so this is not a swap under "
                         "CONSTANT count")
        self.assertNotEqual(
            digests["declared"][0], digests["mirrored"][0],
            "a member's own standing request and a mirror row wearing its "
            "source string digest identically — the approval binds a "
            "recipient set that cannot tell them apart")

    def test_THE_SNAPSHOT_DOES_NOT_SURVIVE_A_SEAL_THAT_FAILED(self):
        """**"LAND TOGETHER" WAS WITNESSED ON THE HAPPY PATH ONLY.**
        `THE_SNAPSHOT_AND_ITS_SEAL_LAND_TOGETHER` asserts both rows
        exist after a seal that worked; it never makes one fail.
        Replacing `with conn.transaction():` with `if True:` left it —
        and eleven other modules — green.

        The module's own comment says what that costs: *"A card that
        moved with no event is an unexplained state change in an
        append-only system... Both are worse than neither."* On an
        AUTOCOMMIT connection each statement commits on its own, so the
        snapshot — INSERT-only, under an `ENABLE ALWAYS` trigger —
        would be stranded forever with nothing to explain it.

        The lever is a NUL in a narrowing field: `unfollowed` rides the
        EVENT payload and nothing else, and PostgreSQL's `jsonb` refuses
        `\\u0000`. So the first INSERT succeeds and the second cannot."""
        aud = dedupe(self._aud((_r("member-atomic"),),
                               unfollowed=("space-beyond\u0000",)))
        with self.assertRaises(psycopg.Error):
            self._seal(aud)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots "
                        "WHERE card_id = %s", (aud.card_id,))
            self.assertEqual(
                cur.fetchone()[0], 0,
                "the snapshot survived a seal whose event never landed — "
                "an immutable record of an assessment with nothing to say "
                "it happened")
            cur.execute("SELECT count(*) FROM spine.event_staging WHERE "
                        "literal = 'impact.assessed' AND card_id = %s",
                        (aud.card_id,))
            self.assertEqual(cur.fetchone()[0], 0)
        # POSITIVE CONTROL: the same audience without the NUL lands
        # BOTH rows, so this cannot be passing on a seal that never ran.
        good = dedupe(self._aud((_r("member-atomic"),),
                                unfollowed=("space-beyond",)))
        self._seal(good)
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.impact_snapshots "
                        "WHERE card_id = %s", (good.card_id,))
            self.assertEqual(cur.fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
