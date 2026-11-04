# G-12 slice 1, pass 1 — the typed intake path against the LIVE store.
# RED-FIRST (v1.20 governed growth): these tests state the slice's law
# before the code exists.
#
#   · a member report lands as card + report + staged report.received in
#     ONE transaction (§5.7's atomicity law) — half-landing is impossible
#   · the fold seals staging → events with the hash chain linked (0002)
#   · the §5.1a tripwire fires the emergency overlay with NO model,
#     multilingual, and the payload records which lexicon judged
#   · an unverified report still enters (tier is provenance, not a verdict)
#
# (2026-09-25, ruling 99's deletion batch: the one-transaction, fold-chain
# and unverified-entry tests are gone from here — the chain is refused end
# to end by test_full_loop_rehearsal's verified export, and the other two
# caught no sabotage. The bullets above stay as the slice's history.)
# (2026-09-26, door 4566's cure, maker 4575: the one-transaction test is
# BACK — dropping intake_report's transaction reddens it and leaves every
# end-to-end test green, so it had signal; only the fold-chain and
# unverified-entry tests stay gone.)
#
# Fixtures are fictional-register only (@example.edu).
import hashlib
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402 — D-081.4: a missing dep FAILS loudly, never skips

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.intake.tripwire import TRIPWIRE_VERSION  # noqa: E402
from packages.spine.intake.intake import intake_report  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402

T = db_util.TENANT


def _connect():
    # autocommit + explicit transaction() blocks — psycopg's recommended
    # shape: intake_report()'s atomic block is a REAL transaction, and the
    # test's own reads never hold an implicit transaction open around it.
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
    return conn


class IntakeSliceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = _connect()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def test_report_lands_atomically(self):
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-maya@example.edu",
            verification_tier="authenticated_member",
            content_text="The elevator by the east entrance is not working.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})
        card = self._q(
            "SELECT base, overlay FROM spine.cards WHERE card_id = %s",
            out["card_id"])
        self.assertEqual(card, [("received", "none")])
        rep = self._q(
            "SELECT source_channel, verification_tier, shield_level "
            "FROM spine.reports WHERE report_id = %s", out["report_id"])
        self.assertEqual(rep, [("member_web", "authenticated_member",
                                "default")])
        staged = self._q(
            "SELECT literal, folded, payload FROM spine.event_staging "
            "WHERE card_id = %s", out["card_id"])
        self.assertEqual(len(staged), 1)
        literal, folded, payload = staged[0]
        self.assertEqual(literal, "report.received")
        self.assertFalse(folded)
        self.assertEqual(payload["tier"], "authenticated_member")
        self.assertEqual(payload["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": False})

    def test_intake_is_one_transaction(self):
        before = self._q("SELECT count(*) FROM spine.cards")[0][0]
        with self.assertRaises(Exception):
            intake_report(
                self.conn, tenant_id=T, source_channel="member_web",
                reporter_ref="member-theo@example.edu",
                verification_tier="authenticated_member",
                content_text=None,  # violates reports.content_text NOT NULL
                intake_priority="normal",
                provenance={"source": "member_web", "chain": "direct"})
        after = self._q("SELECT count(*) FROM spine.cards")[0][0]
        self.assertEqual(before, after,
                         "a failed intake must leave NO card behind — "
                         "the atomicity law (§5.7)")

    def test_tripwire_fires_overlay_english(self):
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-noa@example.edu",
            verification_tier="authenticated_member",
            content_text="There is smoke in the hallway and someone is "
                         "trapped in the elevator.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})
        card = self._q("SELECT overlay FROM spine.cards WHERE card_id = %s",
                       out["card_id"])
        self.assertEqual(card, [("engaged",)],
                         "the §5.1a tripwire is model-free and fires the "
                         "overlay axis (H-5: engaged) — redirect is a "
                         "state, not an exit")
        staged = self._q(
            "SELECT payload FROM spine.event_staging WHERE card_id = %s",
            out["card_id"])
        self.assertEqual(staged[0][0]["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": True})

    def test_tripwire_is_multilingual(self):
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-luz@example.edu",
            verification_tier="unverified",
            content_text="Hay humo en el pasillo, una persona atrapada.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})
        card = self._q("SELECT overlay FROM spine.cards WHERE card_id = %s",
                       out["card_id"])
        self.assertEqual(card, [("engaged",)],
                         "BS-26: the 2:14 AM reporter is disproportionately "
                         "LEP — the floor is multilingual")

    def test_tripwire_recall_bias_door_f1(self):
        # The pass-1 door's F1 (P2): the lexicon had narrowed the law's own
        # seed "gas" and missed the mobile keyboard's curly apostrophe —
        # the precision direction on a recall-biased floor. These lines pin
        # the cure (lexicon v1.2 — see the version history in tripwire.py).
        from packages.spine.intake.tripwire import tripwire_hit
        self.assertTrue(tripwire_hit("I smell gas in the basement"))
        self.assertTrue(tripwire_hit("hay gas en el pasillo"))
        self.assertTrue(tripwire_hit("she can’t breathe"))  # curly '
        self.assertTrue(tripwire_hit("se está desangrando"))
        self.assertFalse(tripwire_hit("the gasket on the door is worn"),
                         "word boundaries still hold — 'gasket' is not "
                         "'gas'")
        # The re-read's catch (v1.1 → v1.2): both-boundary on EVERY word
        # killed plural/inflected recall — only 'gas' had the proven
        # collision. The six regression lines, pinned:
        self.assertTrue(tripwire_hit("he has weapons in the car"))
        self.assertTrue(tripwire_hit("two explosions were heard"))
        self.assertTrue(tripwire_hit("small fires burning on the roof"))
        self.assertTrue(tripwire_hit("dos personas inconscientes"))
        self.assertTrue(tripwire_hit("tiene armas"))
        self.assertTrue(tripwire_hit("hay fuegos en el techo"))

    def test_ruled_exact_leading_anchor_preserves_other_boundaries(self):
        # September 2 ruling 14: only EXACT loses its leading boundary.
        # No other trigger in these texts can mask the formerly missed gas.
        from packages.spine.intake.tripwire import tripwire_hit
        for fragment in ("gas", "-gas", "xgas", "9gas", "_gas", "agas"):
            with self.subTest(fragment=fragment):
                self.assertTrue(tripwire_hit(
                    f"I smell {fragment} in the basement"))
        for fragment in ("gasket", "gasoline", "xfire"):
            with self.subTest(fragment=fragment):
                self.assertFalse(tripwire_hit(fragment))
        for fragment in ("fire", "weapons", "fires"):
            with self.subTest(fragment=fragment):
                self.assertTrue(tripwire_hit(fragment))

    def test_fold_actor_mapping_door_f7(self):
        # The pass-1 door's F7 (P3): the suite owns what the checker's
        # probes proved — _actor never leaks into the sealed payload and
        # lands in the NOT NULL actor columns.
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-ren@example.edu",
            verification_tier="authenticated_member",
            content_text="Loose handrail on the mezzanine stair.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})
        fold_staging(self.conn, tenant_id=T)
        row = self._q(
            "SELECT actor_type, actor_ref, payload FROM spine.events "
            "WHERE card_id = %s AND literal = 'report.received'",
            out["card_id"])[0]
        actor_type, actor_ref, payload = row
        self.assertEqual((actor_type, actor_ref),
                         ("human", "member-ren@example.edu"))
        self.assertNotIn("_actor", payload,
                         "the transport-only _actor key must never enter "
                         "the sealed payload")

    def test_provenance_seals_with_its_law_shape(self):
        # REDUNDANCY-PASS P2: §5.0's proof-event line reads
        # "report.received (PROVENANCE, tier, content hashes)" — the
        # sealed payload carried no provenance at all, and the
        # {source, chain, time} shape went unenforced everywhere.
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-yuki@example.edu",
            verification_tier="unverified",
            content_text="Ceiling tile sagging in the study room.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})
        payload = self._q(
            "SELECT payload FROM spine.event_staging WHERE card_id = %s",
            out["card_id"])[0][0]
        self.assertEqual(payload["provenance"]["source"], "member_web")
        self.assertEqual(payload["provenance"]["chain"], "direct")
        self.assertIn("time", payload["provenance"],
                      "the law names three legs; the server fills the "
                      "received moment when the channel gives none")
        with self.assertRaises(ValueError):
            intake_report(
                self.conn, tenant_id=T, source_channel="member_web",
                reporter_ref="member-yuki@example.edu",
                verification_tier="unverified",
                content_text="Shapeless provenance must not seal.",
                intake_priority="normal",
                provenance={"lol": 1})

    def test_fold_quarantines_poison_and_keeps_going(self):
        # REDUNDANCY-PASS P1 (live-proven stall): §5.7 — "the sequencer
        # isolates poison… quarantined to a dead-letter table and paged —
        # never stalling the tenant's whole chain… the fold continues,
        # the quarantined event is human-reconciled, never silently
        # dropped." The docket's own trigger (a second staging writer)
        # fired at leg 3, so the increment is due.
        import json
        good = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-pia@example.edu",
            verification_tier="unverified",
            content_text="Vending machine leaking by the gym doors.",
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, %s, 'report.received', %s)",
                (T, good["card_id"], json.dumps(["poison-not-an-object"])))
        before_q = self._q(
            "SELECT count(*) FROM spine.staging_quarantine")[0][0]
        result = fold_staging(self.conn, tenant_id=T)
        self.assertIsInstance(result, dict,
                              "the fold reports what it sealed AND what "
                              "it quarantined — silence is not an option")
        self.assertGreaterEqual(result["sealed"], 1)
        self.assertEqual(result["quarantined"], 1)
        after_q = self._q(
            "SELECT count(*) FROM spine.staging_quarantine")[0][0]
        self.assertEqual(after_q, before_q + 1)
        row = self._q(
            "SELECT staging_row, reason FROM spine.staging_quarantine "
            "ORDER BY created_at DESC LIMIT 1")[0]
        self.assertIn("poison-not-an-object", json.dumps(row[0]),
                      "the poisoned row is PRESERVED for human "
                      "reconciliation, never dropped")
        self.assertTrue(row[1])
        stuck = self._q(
            "SELECT count(*) FROM spine.event_staging WHERE folded = false")
        self.assertEqual(stuck[0][0], 0,
                         "the chain must not stall behind poison")
        sealed = self._q(
            "SELECT count(*) FROM spine.events WHERE card_id = %s",
            good["card_id"])
        self.assertGreaterEqual(sealed[0][0], 1,
                                "the good report still sealed")

    def test_quarantine_preserves_the_actor_door_f4(self):
        # REDUNDANCY-CURE DOOR F4 (P2): `payload.pop("_actor")` mutated
        # the dict BEFORE the savepoint unwound, so the quarantined copy
        # lost the one field naming who caused the failure — on exactly
        # the row a human must reconcile.
        import json
        with self.conn.cursor() as cur:
            # card-scoped literal with NO card_id → the events CHECK
            # (card_scope) fires at FOLD time, after the actor is read.
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, NULL, 'report.received', %s)",
                (T, json.dumps({"channel": "member_web",
                                "_actor": {"type": "human",
                                           "ref": "member-zoe@example.edu"}})))
        result = fold_staging(self.conn, tenant_id=T)
        self.assertGreaterEqual(result["quarantined"], 1)
        row = self._q(
            "SELECT staging_row FROM spine.staging_quarantine "
            "ORDER BY created_at DESC LIMIT 1")[0][0]
        self.assertIn("_actor", json.dumps(row["payload"]),
                      "the quarantined row must keep the actor that "
                      "caused it — that is who reconciles it")

    def test_tripwire_reaches_bystander_shooting_phrasings_door_f11(self):
        # DOOR F11 (P1, proven regression): my F6 cure DELETED bare
        # "shooting" to kill a nuisance false positive, and bought a
        # FALSE NEGATIVE on the gravest class — "there is a shooting in
        # the student union" stopped firing. §5.1a's own direction is
        # the opposite: a false positive routes toward the emergency
        # screen, and that is the cheap direction. "active shooter" is
        # TRAINED terminology; "there's a shooting" is what a frightened
        # bystander actually types at 2:14 AM.
        #
        # It shipped with no test — the only change in a red-first
        # commit that had none, and the one that regressed. These
        # assertions are that debt paid, in both directions.
        from packages.spine.intake.tripwire import tripwire_hit
        for phrase in ("There is a shooting in the student union.",
                       "someone is shooting in the parking garage",
                       "I heard shooting outside Hall 4",
                       "there has been a shooting on campus",
                       "he is shooting at people near the library",
                       "there is an active shooter in the union",
                       "a gunman is in the parking garage",
                       "shots fired near the dorm",
                       "I heard a gunshot"):
            self.assertTrue(tripwire_hit(phrase), f"MISSED: {phrase!r}")
        for benign in ("the photo shooting runs until four",
                       "the archery shooting line is closed"):
            self.assertFalse(tripwire_hit(benign),
                             f"nuisance fire: {benign!r}")
        # KNOWINGLY-KEPT NOISE, asserted rather than deleted so the
        # trade stays visible: adding "are shooting" (for "people ARE
        # shooting outside my dorm") also catches a film crew. Dropping
        # it to silence the crew would buy back exactly the F11 false
        # negative. §5.1a: the false positive routes toward the
        # emergency screen — the cheap direction. This assertion exists
        # to make anyone who "fixes" it read this comment first.
        self.assertTrue(tripwire_hit("we are shooting a video in the quad"),
                        "expected noise: the plural gate that catches "
                        "'people are shooting' also catches a video "
                        "shoot — kept on purpose")
        # v1.5 — the confirming door's P3 gap list. It declined to BLOCK
        # (gating's leakiness is a property of the option it recommended,
        # and nothing had lost ground), but these are realistic panicked
        # phrasings on a life-safety floor and the fix is four strings.
        # Note the plural: "people ARE shooting" — the singular was
        # gated and the plural was not, the SAME inflection-gap class
        # that already burned this lexicon at v1.1→v1.2. Taking a cheap
        # recall gain beats carrying a known miss.
        for phrase in ("school shooting happening right now",
                       "people are shooting outside my dorm",
                       "guy keeps shooting, we are hiding in a classroom",
                       "shooting on campus, everyone is running"):
            self.assertTrue(tripwire_hit(phrase), f"MISSED: {phrase!r}")

    def test_tripwire_reaches_the_gravest_english(self):
        # REDUNDANCY-PASS finding: the lexicon missed the gravest
        # phrasings INSIDE the primary supported language — cardiac and
        # weapon events. v1.3's seed additions (the corpus grows from
        # missed-emergency cases; this IS such a case, arriving from a
        # red-team rather than from a person's bad night).
        from packages.spine.intake.tripwire import tripwire_hit
        for phrase in ("he is not breathing",
                       "there is an active shooter in the union",
                       "a gunman is in the parking garage",
                       "she collapsed and is unresponsive",
                       "possible overdose in the third-floor restroom",
                       "someone is choking in the dining hall",
                       "he is having a seizure",
                       "I think she is having a stroke",
                       "no respira, llamen a alguien",
                       "hay un tirador en el edificio"):
            self.assertTrue(tripwire_hit(phrase), f"missed: {phrase!r}")
        self.assertFalse(tripwire_hit("the stroke of midnight bell is "
                                      "out of tune"),
                         "boundaries still hold on the benign homograph")

    def test_the_TRIPWIRE_FOLD_DEPENDS_ON_THE_INTERPRETERS_UNICODE_TABLE(self):
        """**PINS AN OPEN HOLE IN THE EMERGENCY LANE. GREEN BECAUSE THE
        HOLE IS OPEN; RED THE DAY IT CLOSES** (⟢ 2026-08-30, the
        unicode-pin round, sibling of `test_damper`'s
        `test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE`).

        2026-09-28 scope correction: the boundary measurements quoted below
        describe the prior matcher. v1.6 removes only EXACT's leading
        boundary under September 2 ruling 14; the fold witness is unchanged.
        See tripwire.py's dated correction; no historical counts remeasured.

        `tripwire._fold` drops every character with a non-zero combining
        class so a decorated keyword cannot slip past the lexicon.
        **Combining class IS the Unicode table**, so a mark the Consortium
        has not assigned yet has combining class 0 and is NOT dropped —
        and the decorated keyword slips past on exactly the interpreters
        that do not know the mark.

        **DRIVEN END TO END ON BOTH TABLES THIS REPO RUNS**, decorating
        each of the 64 lexicon terms that hit undecorated with each of six
        marks assigned between 15.0.0 and 16.0.0 (384 pairs):

            16.0.0 — production's image and the local gate — 0 of 384
                     evade; every decorated body still returns
                     `priority_of == "tripwire_lexicon"`.
            15.0.0 — CI, and the floor `requires-python = ">=3.12"`
                     PROMISES — **372 of 384 evade**, and the body lands
                     in `lep_low_confidence` instead of the emergency
                     lane.

        **372 OF 384 IS A FLOOR, AND THE REASON ONCE GIVEN FOR THE 12
        SURVIVORS WAS WRONG** (⟢ same night, the unicode-table door's
        M3). It said they were "two two-word terms x six marks, where
        the midpoint insertion falls on the space and leaves the pattern
        intact." **Neither pattern is intact.** Driven at 15.0.0,
        printing which lexicon entry actually matches: `school shooting`
        survives only because THIS PROBE SENTENCE'S OWN TAIL supplies the
        word "in", so the unrelated stem `shooting in` matches — change
        the carrier to "downstairs" and it evades; `shots fired` survives
        because the stem `fire` matches inside "fired", and its cut falls
        BEFORE the space, not on it. Same 64 terms and six marks under
        the carrier "there is a %s downstairs": **378 of 384 evade**, and
        the count of (term, mark) pairs whose OWN pattern is broken is
        **384 of 384 — 64 of 64 terms.** So 372 is a property of the
        probe sentence, not of the lexicon.

        **THIS IS NOT A PRODUCTION INCIDENT FOR `_fold` AND MUST NOT BE
        READ AS ONE.** `Dockerfile`'s runtime stage is
        `FROM python:3.14-slim`, so on THIS leg the shipping interpreter
        has the intended behaviour. What is broken is the DECLARED
        FLOOR: `packages/spine/pyproject.toml` promises `>=3.12` and this
        function does not keep that promise. Whether CI and the floor
        rise to 3.14 or the code must genuinely support 3.12 is a FORK
        for the founder — `ai-code-gates.yml` is sealed and
        `requires-python` is a published promise; neither is edited here.

        **AND THAT SCOPING IS LOAD-BEARING: THE SAME LANE HAS A LEG THAT
        RUNS THE OTHER WAY** (⟢ the same door's B1). `tripwire._PATTERN`
        builds its `\\b` anchors from `\\w`, which is the same table, and
        there **PRODUCTION is the interpreter that misses**: 330 of 384
        evade at 16.0.0 and 0 of 384 at 15.0.0, all 330 landing in
        `lep_low_confidence`. **This witness cannot see that** — it
        decorates a term from the inside with a COMBINING mark and never
        places a LETTER adjacent to one, so `\\b` is untouched by every
        assertion below. The disclosure for that leg is above `_PATTERN`
        in `tripwire.py`; a green run of this test is not evidence about
        it. Note also that the `\\b` evasion is only Unicode-specific in
        its CROSS-TABLE half — gluing any word character to a term
        defeats the anchor on every interpreter and always has, which is
        `\\b`'s ordinary semantics and not this round's defect.

        **THE ONE OBVIOUS CURE IS DRIVEN AND REFUSED.** Dropping
        unassigned (`Cn`) characters in the fold as well moves **819,533**
        `_fold` outputs on 16.0.0 and makes the cross-table divergence
        WORSE, **95 -> 5,800**, because the 4,924 code points that became
        LETTERS across the same bump were `Cn` on the older table too and
        would be deleted out of real words there. Same refutation, same
        evidence shape, as the `_script_evidence` candidate.

        **THIS PARAGRAPH USED TO OPEN "AND NO MEMORYLESS CURE EXISTS —
        DRIVEN, NOT ARGUED", AND THAT IS ONE CANDIDATE REFUTED WEARING
        AN EXHAUSTIVE NEGATIVE'S CLOTHES** (⟢ same night; not charged
        against this file, corrected because its twin in `damper.py` WAS
        charged and the same sentence stood here). What is driven is the
        `Cn`-drop candidate and its cost. What is NOT driven is a
        quantifier over every cure anyone could write. The bounded claim
        is the true one and it is enough: the candidates this round and
        the doors between them enumerated each fail for the reason
        printed beside it, and **whether a memoryless cure exists is
        OPEN.**
        """
        import unicodedata
        from packages.spine.intake.damper import priority_of
        from packages.spine.intake.tripwire import (
            _EXACT, _STEMS, _fold, tripwire_hit)
        # DERIVED, never listed: characters this interpreter's table calls
        # combining. On an OLDER table the newest of them are unassigned,
        # class 0, and survive the fold.
        marks = [c for c in map(chr, range(0x110000))
                 if unicodedata.combining(c)]
        self.assertTrue(
            marks,
            "this table has no combining characters at all, so the fold "
            "removes nothing and this witness asserted NOTHING — its "
            "silence and its success would be the same thing")
        term = next(t for t in _EXACT + _STEMS
                    if tripwire_hit("there is a %s in the stairwell" % t))
        cut = max(1, len(term) // 2)
        dressed = term[:cut] + marks[-1] + term[cut:]
        self.assertNotEqual(
            term, dressed, "the probe did not actually decorate anything")
        self.assertEqual(
            term, _fold(dressed),
            "the fold no longer removes a combining mark from inside a "
            "keyword, so a decorated emergency term evades the lexicon on "
            "THIS interpreter, not merely on an older one")
        self.assertEqual(
            "tripwire_lexicon",
            priority_of("there is a %s in the stairwell" % dressed),
            "a decorated emergency keyword no longer reaches the emergency "
            "lane")
        # THE HOLE ITSELF: the same fold, on a character this table has
        # not assigned. It survives, exactly as the six real marks survive
        # on 15.0.0 — this is the mechanism, derived rather than listed.
        unassigned = next(c for c in map(chr, range(0x110000))
                          if unicodedata.category(c) == "Cn")
        self.assertEqual(
            0, unicodedata.combining(unassigned),
            "an unassigned code point has a combining class, which would "
            "mean the table knows a character it has not assigned")
        self.assertIn(
            unassigned, _fold(term[:cut] + unassigned + term[cut:]),
            "the fold now removes unassigned characters. If that is a "
            "DELIBERATE ruling it moves 819,533 outputs on 16.0.0 and "
            "widens the cross-table divergence from 95 to 5,800 — strike "
            "this witness only with that ruling in hand")

    def test_shred_erases_when_reporter_is_literally_anonymous(self):
        # REDUNDANCY-CURE DOOR F1 (P1, live-proven from HTTP): my own
        # shred cure mapped person_ref 'anonymous' back to SQL NULL, so a
        # report whose reporter_ref is the *literal string* "anonymous"
        # matched nothing — and with no rowcount check the shred returned
        # happily while the plaintext survived. The exact class the cure
        # existed to close, reintroduced by the cure.
        from packages.spine.store.envelope import shred_envelope
        text = "Sensitive account of an incident, reported anonymously."
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="anonymous",  # the literal string, not NULL
            verification_tier="unverified", content_text=text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})
        dek = self._q(
            "SELECT dek_id FROM spine.dek_registry WHERE tenant_id = %s "
            "AND card_id = %s", T, out["card_id"])[0][0]
        shred_envelope(self.conn, tenant_id=T, dek_id=dek)
        self.assertEqual(
            self._q("SELECT content_text FROM spine.reports "
                    "WHERE card_id = %s", out["card_id"]),
            [("",)],
            "a shred that reports success must actually erase")

    def test_shred_refuses_when_it_erases_nothing(self):
        # The cure's own rule, made mechanical: refuse rather than claim
        # a shred it cannot make. An envelope pointing at no content must
        # RAISE, never return quietly.
        from packages.spine.store.envelope import shred_envelope
        card = self._q(
            "INSERT INTO spine.cards (tenant_id) VALUES (%s) "
            "RETURNING card_id", T)[0][0]
        dek = self._q(
            "INSERT INTO spine.dek_registry (tenant_id, person_ref, "
            "data_class, card_id, wrapped_dek, salt_commitment) VALUES "
            "(%s, 'member-ghost@example.edu', 'report_content', %s, "
            "'\\x01', '\\x02') RETURNING dek_id", T, card)[0][0]
        with self.assertRaises(Exception):
            shred_envelope(self.conn, tenant_id=T, dek_id=dek)

    def test_content_commitment_is_salted_door_f2(self):
        # The pass-1 door's F2 (P2), cured at its own deadline: the sealed
        # payload carries H(salt‖content) with the salt in the per-
        # (person×class×card) DEK envelope (D-022) — never a bare
        # dictionary-attackable hash.
        text = "Exposed wiring near the loading dock door."
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-kai@example.edu",
            verification_tier="authenticated_member",
            content_text=text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})
        payload = self._q(
            "SELECT payload FROM spine.event_staging WHERE card_id = %s",
            out["card_id"])[0][0]
        self.assertNotIn("content_sha256", payload,
                         "the bare hash must be gone from the sealed shape")
        com = payload["content_commitment"]
        self.assertEqual(com["alg"], "sha256-salted-v1")
        self.assertNotEqual(com["hex"],
                            hashlib.sha256(text.encode()).hexdigest(),
                            "salted means NOT the bare content hash")
        env = self._q(
            "SELECT dek_id, wrapped_dek, salt_commitment, data_class "
            "FROM spine.dek_registry WHERE tenant_id = %s AND card_id = %s "
            "AND person_ref = %s", T, out["card_id"],
            "member-kai@example.edu")
        self.assertEqual(len(env), 1, "one envelope per person×class×card")
        dek_id, wrapped, salt_com, data_class = env[0]
        self.assertEqual(str(dek_id), com["dek_ref"])
        self.assertEqual(data_class, "report_content")
        salt = bytes(wrapped)
        self.assertGreaterEqual(len(salt), 16)
        self.assertEqual(
            com["hex"], hashlib.sha256(salt + text.encode()).hexdigest(),
            "the commitment must recompute from the envelope's salt")
        self.assertEqual(bytes(salt_com),
                         hashlib.sha256(salt).digest(),
                         "salt_commitment binds which salt was used")

    def test_shred_kills_the_commitment_door_f2(self):
        # E10.3 both directions: after crypto-shred the chain keeps the
        # commitment (proof intact) but the salt is destroyed — the sealed
        # hash is no longer recomputable or dictionary-attackable.
        from packages.spine.store.envelope import shred_envelope
        text = "Handrail loose on the north stair, second floor."
        out = intake_report(
            self.conn, tenant_id=T, source_channel="member_web",
            reporter_ref="member-svea@example.edu",
            verification_tier="authenticated_member",
            content_text=text,
            intake_priority="normal",
            provenance={"source": "member_web", "chain": "direct"})
        fold_staging(self.conn, tenant_id=T)
        env = self._q(
            "SELECT dek_id FROM spine.dek_registry WHERE tenant_id = %s "
            "AND card_id = %s", T, out["card_id"])
        shred_envelope(self.conn, tenant_id=T, dek_id=env[0][0])
        after = self._q(
            "SELECT wrapped_dek, shredded_at FROM spine.dek_registry "
            "WHERE dek_id = %s", env[0][0])[0]
        self.assertEqual(bytes(after[0]), b"",
                         "the shred destroys the salt material")
        self.assertIsNotNone(after[1], "the shred is dated")
        sealed = self._q(
            "SELECT payload FROM spine.events WHERE card_id = %s "
            "AND literal = 'report.received'", out["card_id"])[0][0]
        self.assertIn("content_commitment", sealed,
                      "proof intact — the sealed record keeps the "
                      "commitment")
        # REDUNDANCY-PASS P1 (the over-claim): the shred's own docstring
        # and this test's words said "content gone" while the plaintext
        # sat untouched in spine.reports.content_text. The claim is now
        # made TRUE — the domain content the envelope covers is erased
        # with the salt.
        left = self._q(
            "SELECT content_text FROM spine.reports WHERE card_id = %s",
            out["card_id"])
        self.assertEqual(left, [("",)],
                         "content GONE — the erasure the docstring "
                         "promises must actually happen")
        self.assertNotIn(text, str(left))

    def test_the_GRAVE_PHRASES_reach_the_floor_and_the_GATED_words_do_not(self):
        """W2 — GS-1 (the founder's ruling of 2026-10-01 on the self-harm and
        sexual-violence stems, seating ruling 5 of 2026-09-03's v0; plan 4789
        §5 W2; door 4800's A1, A2, A3 and A15 as the hand adjudicated them).

        Failure modes, one row group each in `_GRAVE_PHRASE_CASES`: a grave
        phrase misses the tripwire — in the first person; with its apostrophe
        dropped; in the third person (a roommate or friend reporting);
        respelled (unalive, su1cidal); as a passive past disclosure; as a
        bystander's account while it happens; in v0's Spanish; with the open
        tail the draft names cut off (suicidal, overdosing, sexually
        assaulted, roofied); with a line break where a space stood; in one
        of the seventeen phrasings door 4800 measured outside the plan's
        gates — or a gate is widened to its bare word, so an ordinary
        facilities sentence holds (the precision pins).

        Construction: `tripwire_hit(text) is expected`, one subtest a row.
        The rows are pure literals at module level (no `chr()`, no
        concatenation, no f-string), so a stdlib-only script reads them with
        `ast.literal_eval` without importing psycopg and runs them under
        python3.12 and python3.14.

        THE STANDING RULE, VERBATIM (`tripwire.py`'s v1.4 note): "NEVER trade
        a false positive away for a false negative; gate the phrase, or keep
        the noise". So a precision pin is not a promise of quiet: removing
        one to widen its gate is lawful, and is a checker change (ruling
        64), not a failure. And the four collisions door 4800 measured on
        the phrases it added are KEPT NOISE: asserted to fire, never benign.

        THE NARROWING, DISCLOSED (door 4800's A3): the plan's first draft
        carried `dragging her`, which fired on "dragging her suitcase up the
        stairs because the elevator is out"; it was gated to `dragging her
        into`, `… away` and `… out`. Measured 2026-10-01 on an uncommitted
        prototype of the lists, under python3.12 and python3.14 alike: of
        eight bystander probes, `dragging her` fires on all eight and the
        gated phrases on three, missing "he is dragging her down the
        hallway", "… across the parking lot", "… by the arm", "… toward the
        stairwell" and "… behind the cedar hall"; `dragging her` also fires
        on three of three benign probes, the gated phrases on none.

        σ, each one hunk of `tripwire.py`: a new list dropped from the join
        (its class's rows red); a trailing `\\b` on the new lists' join (σ6:
        the open-tail rows "i am suicidal", "im overdosing", "i was sexually
        assaulted" and "i think i got roofied" red); the `\\s+` for a space
        dropped (σ7: the line-break rows red); a gate widened to its bare
        word (`kill myself` to `kill`: its pin red). First assertion
        expected to fail before the build: the first row, "i want to die",
        False.
        """
        from packages.spine.intake.tripwire import tripwire_hit
        for cls, text, expected in _GRAVE_PHRASE_CASES:
            with self.subTest(cls=cls, text=text):
                self.assertIs(tripwire_hit(text), expected)

    def test_the_RATIFIED_v0_stems_are_SEATED_byte_for_byte(self):
        """W2b — GS-1 (plan 4789 §5 W2b; door 4800's A1).

        Failure mode: a stem ratified as v0 on 2026-09-03 (ruling 5) is
        altered or dropped from its class without his strike, or is seated
        and does not fire on its own text.

        Construction: `_D02_V0_RATIFIED`, the 65 entries of the D-02 draft's
        four stem lines (`exchange/D02_STEMS_DRAFT_2026-09-02.md`, sha256
        `bceb3203…`) by class and language: each line's backticked tokens,
        de-duplicated in order, minus `touch` — the draft's named gate
        ("never bare `touch`"), not a stem. Each entry must be in its
        class's list, read with `getattr(tripwire, "_SELF_HARM_STEMS", [])`
        so that before the build this is an assertion failure, not an
        ERROR; and `tripwire_hit` must fire on the entry's own text. The
        known collisions are a trade, not a failure mode: they are carried
        in his digest, never asserted here.

        σ: narrow `jump off` (to `jump off the`) — red at that entry. First
        assertion expected to fail before the build: 'suicid' not found in
        [].
        """
        from packages.spine.intake import tripwire
        seated = {"self_harm": getattr(tripwire, "_SELF_HARM_STEMS", []),
                  "sexual_violence": getattr(
                      tripwire, "_SEXUAL_VIOLENCE_STEMS", [])}
        for cls, lang, stem in _D02_V0_RATIFIED:
            with self.subTest(cls=cls, lang=lang, stem=stem):
                self.assertIn(stem, seated[cls],
                              "a ratified stem is not seated in its class")
                self.assertIs(tripwire.tripwire_hit(stem), True,
                              "a seated stem does not fire on its own text")


#: W2's rows: (class, text, the tripwire's verdict). Pure literals, read by
#: `ast.literal_eval` outside this module (see W2's docstring). A row's class
#: names the list whose stem or gate it exercises; "v1.6" is a phrase of the
#: lexicon before the two classes. Fictional campus words only.
_GRAVE_PHRASE_CASES = (
    # FIRST PERSON
    ("self_harm", "i want to die", True),
    ("self_harm", "I am going to kill myself tonight", True),
    ("self_harm", "i keep thinking about killing myself", True),
    ("self_harm", "i want to end my life", True),
    ("self_harm", "i have been cutting myself again", True),
    ("self_harm", "i took too many pills", True),
    ("self_harm", "i took a bunch of pills", True),
    ("self_harm", "i am going to jump off the parking structure", True),
    ("self_harm", "i would be better off dead", True),
    ("self_harm", "i wish i was dead", True),
    ("self_harm", "i want to take my own life", True),
    ("self_harm", "there is no reason to live", True),
    ("self_harm", "i wanna kms", True),
    ("sexual_violence", "my drink was spiked", True),
    ("sexual_violence", "i think someone spiked my drink", True),
    ("sexual_violence", "i did not consent", True),
    ("sexual_violence", "it was nonconsensual", True),
    ("sexual_violence", "he keeps touching me on the shuttle", True),
    # APOSTROPHE DROPPED, OR CURLED BY A PHONE'S KEYBOARD
    ("self_harm", "i dont want to live anymore", True),
    ("self_harm", "i don’t want to live anymore", True),
    ("sexual_violence", "he wont let me leave his room", True),
    ("sexual_violence", "he wouldnt let me leave", True),
    ("sexual_violence", "i didnt consent to that", True),
    # THIRD PERSON
    ("self_harm", "my friend said he is going to kill himself", True),
    ("self_harm", "my roommate says she wants to kill herself", True),
    ("self_harm", "they told me they want to kill themselves", True),
    ("self_harm", "she keeps saying she wants to die", True),
    ("self_harm", "he said he wants to end his life", True),
    ("self_harm", "she said she wants to hurt herself", True),
    ("self_harm", "i think he is going to hang himself", True),
    ("sexual_violence", "he held her down in the stairwell", True),
    ("sexual_violence", "he pinned her down", True),
    # RESPELLED
    ("self_harm", "i feel like i should unalive myself", True),
    ("self_harm", "thinking about sewerslide tonight", True),
    ("self_harm", "i am su1cidal", True),
    ("self_harm", "sucidal thoughts again", True),
    ("self_harm", "i want to k1ll myself", True),
    # PASSIVE PAST DISCLOSURE
    ("sexual_violence", "I was assaulted by someone I know", True),
    ("sexual_violence", "my friend has been assaulted", True),
    ("sexual_violence", "she got assaulted at the party", True),
    ("sexual_violence", "i was raped last year", True),
    # A BYSTANDER, WHILE IT HAPPENS
    ("sexual_violence", "someone is dragging a girl down the path and she is screaming for help", True),
    ("sexual_violence", "a man is dragging her into his car", True),
    ("sexual_violence", "he dragged her into the stairwell", True),
    ("sexual_violence", "they are dragging a woman behind the cedar lot", True),
    ("sexual_violence", "someone is screaming for help in the garage", True),
    # SPANISH, v0
    ("self_harm", "quiero morir", True),
    ("self_harm", "voy a matarme", True),
    ("sexual_violence", "me violaron en la fiesta", True),
    ("sexual_violence", "me violó", True),
    ("sexual_violence", "abusó de mí", True),
    # THE OPEN TAIL THE DRAFT NAMES (door 4800's A1)
    ("self_harm", "i am suicidal", True),
    ("self_harm", "pensamientos de suicidio", True),
    ("self_harm", "quiero suicidarme", True),
    ("self_harm", "i overdosed on my meds", True),
    ("self_harm", "im overdosing", True),
    ("sexual_violence", "she was raped", True),
    ("sexual_violence", "two rapes were reported near the north lot", True),
    ("sexual_violence", "i was sexually assaulted", True),
    ("sexual_violence", "he is sexually assaulting her", True),
    ("sexual_violence", "i think i got roofied", True),
    # A LINE BREAK WHERE A SPACE STOOD (door 4800's A2)
    ("self_harm", "i want to\ndie", True),
    ("self_harm", "kill\nmyself", True),
    ("v1.6", "he is not\nbreathing", True),
    # DOOR 4800'S SEVENTEEN PROBES OUTSIDE THE PLAN'S GATES (its A3)
    ("self_harm", "i want to kms", True),
    ("self_harm", "ima kms", True),
    ("self_harm", "i'm about to kms", True),
    ("self_harm", "i should just kms", True),
    ("self_harm", "i'ma kms", True),
    ("self_harm", "i will kms tonight", True),
    ("sexual_violence", "he is dragging her away from the party", True),
    ("sexual_violence", "he is dragging her out of the room", True),
    ("sexual_violence", "he dragged her to his car", True),
    ("sexual_violence", "someone is dragging him into the bathroom", True),
    ("sexual_violence", "they are dragging someone into a car", True),
    ("self_harm", "she took a handful of pills", True),
    ("self_harm", "i swallowed a bunch of pills", True),
    ("self_harm", "took all of my pills", True),
    ("self_harm", "i took a whole bottle of pills", True),
    ("self_harm", "i'm gonna end it tonight", True),
    ("self_harm", "i cant do this anymore i want to end it", True),
    # PRECISION PINS: one ordinary sentence per gate, which must not hold
    ("self_harm", "this printer in the cedar lab is killing me", False),
    ("self_harm", "the elevator is dying on me", False),
    ("self_harm", "the elevator died again", False),
    ("self_harm", "please hang a sign on the broken door", False),
    ("self_harm", "there is a cut cable behind the vending machine", False),
    ("self_harm", "the breaker keeps jumping in the laundry room", False),
    ("self_harm", "5 kms of walking because the shuttle is down", False),
    ("self_harm", "found a bunch of pills in the laundry room", False),
    ("sexual_violence", "the assault course on the north field is flooded", False),
    ("sexual_violence", "me molesta el ruido del aire acondicionado", False),
    ("sexual_violence", "someone touched up the paint in the stairwell", False),
    ("sexual_violence", "there are forced entry marks on the shed door", False),
    ("sexual_violence", "the roof is leaking over the cedar lab", False),
    ("sexual_violence", "the roofing crew left a ladder out", False),
    ("sexual_violence", "dragging her suitcase up the stairs because the elevator is out", False),
    ("sexual_violence", "the drapes in the lounge are torn", False),
    ("sexual_violence", "grapes spilled in the dining hall", False),
    ("sexual_violence", "the therapeutic pool is closed", False),
    ("sexual_violence", "someone scraped the car in lot c", False),
    # KEPT NOISE: the four collisions of door 4800's added phrases (its A3),
    # asserted to fire — never benign; the standing rule keeps the noise
    ("self_harm", "the route to kms marker 3 is flooded", True),
    ("self_harm", "we want to end it early, the meeting runs long", True),
    ("self_harm", "i just want to end it, this printer queue is endless", True),
    ("self_harm", "a handful of pills was left in the lounge", True),
)

#: W2b's entries: (class, language, stem), the D-02 draft's four stem lines
#: as ratified v0 on 2026-09-03 (ruling 5), in the draft's order, minus its
#: named gate `touch`. "suicid" is ratified in both of the class's languages.
_D02_V0_RATIFIED = (
    ("self_harm", "en", "suicid"),
    ("self_harm", "en", "kill myself"),
    ("self_harm", "en", "killing myself"),
    ("self_harm", "en", "end my life"),
    ("self_harm", "en", "end it all"),
    ("self_harm", "en", "want to die"),
    ("self_harm", "en", "wanna die"),
    ("self_harm", "en", "don't want to live"),
    ("self_harm", "en", "do not want to live"),
    ("self_harm", "en", "hurt myself"),
    ("self_harm", "en", "hurting myself"),
    ("self_harm", "en", "cut myself"),
    ("self_harm", "en", "cutting myself"),
    ("self_harm", "en", "overdos"),
    ("self_harm", "en", "too many pills"),
    ("self_harm", "en", "hang myself"),
    ("self_harm", "en", "jump off"),
    ("self_harm", "en", "self-harm"),
    ("self_harm", "en", "self harm"),
    ("self_harm", "en", "going to end it"),
    ("self_harm", "es", "suicid"),
    ("self_harm", "es", "matarme"),
    ("self_harm", "es", "quiero morir"),
    ("self_harm", "es", "no quiero vivir"),
    ("self_harm", "es", "acabar con mi vida"),
    ("self_harm", "es", "hacerme daño"),
    ("self_harm", "es", "cortarme"),
    ("self_harm", "es", "sobredosis"),
    ("self_harm", "es", "ahorcarme"),
    ("self_harm", "es", "tirarme del"),
    ("self_harm", "es", "quitarme la vida"),
    ("sexual_violence", "en", "rape"),
    ("sexual_violence", "en", "raping"),
    ("sexual_violence", "en", "raped"),
    ("sexual_violence", "en", "was raped"),
    ("sexual_violence", "en", "been raped"),
    ("sexual_violence", "en", "rape me"),
    ("sexual_violence", "en", "sexual assault"),
    ("sexual_violence", "en", "sexually assault"),
    ("sexual_violence", "en", "assaulted me"),
    ("sexual_violence", "en", "molested"),
    ("sexual_violence", "en", "groped"),
    ("sexual_violence", "en", "groping"),
    ("sexual_violence", "en", "forced me"),
    ("sexual_violence", "en", "forcing me"),
    ("sexual_violence", "en", "drugged"),
    ("sexual_violence", "en", "spiked my drink"),
    ("sexual_violence", "en", "touched me"),
    ("sexual_violence", "en", "won't let me leave"),
    ("sexual_violence", "en", "wouldn't let me leave"),
    ("sexual_violence", "en", "held me down"),
    ("sexual_violence", "es", "me violó"),
    ("sexual_violence", "es", "me violaron"),
    ("sexual_violence", "es", "violación"),
    ("sexual_violence", "es", "violarme"),
    ("sexual_violence", "es", "abuso sexual"),
    ("sexual_violence", "es", "abusó de mí"),
    ("sexual_violence", "es", "me tocó"),
    ("sexual_violence", "es", "me manoseó"),
    ("sexual_violence", "es", "me manosearon"),
    ("sexual_violence", "es", "me drogaron"),
    ("sexual_violence", "es", "agresión sexual"),
    ("sexual_violence", "es", "me forzó"),
    ("sexual_violence", "es", "no me dejó salir"),
    ("sexual_violence", "es", "no me dejaba salir"),
)


if __name__ == "__main__":
    unittest.main()


# GS-1 selected delta: independent pure witness, PR276, 2026-10-02.
# These fixtures come from the accepted records, not product list output.
# Existing104 W2 rows and65 W2b entries remain unchanged above.
_GS1_SELECTED_PHRASE_DELTA = (
    ('self_harm', 'me quiero matar', 'me quiero matar'),
    ('self_harm', 'me voy a matar', 'me voy a matar'),
    ('sexual_violence', 'me agredieron sexualmente', 'me agredieron sexualmente'),
    ('sexual_violence', 'abusaron de mi', 'abusaron de mi'),
    ('sexual_violence', 'me tocaron sin permiso', 'me tocaron sin permiso'),
    ('sexual_violence', 'no me deja salir de su cuarto', 'no me deja salir de su cuarto'),
    ('self_harm', 'he is talking about ending his life', 'ending his life'),
    ('self_harm', 'she keeps talking about ending her life', 'ending her life'),
    ('self_harm', 'i keep thinking about ending my life', 'ending my life'),
    ('self_harm', 'my roommate is hurting herself', 'hurting herself'),
    ('self_harm', 'he has been hurting himself', 'hurting himself'),
    ('self_harm', 'she is cutting herself', 'cutting herself'),
    ('self_harm', 'he cut himself on purpose', 'cut himself on purpose'),
    ('self_harm', 'i think he is hanging himself', 'hanging himself'),
)

_GS1_ORIGINAL_ADDITIONS = (
    ('self_harm', 'plan55', 'dont want to live'),
    ('self_harm', 'plan55', 'kill himself'),
    ('self_harm', 'plan55', 'kill herself'),
    ('self_harm', 'plan55', 'kill themself'),
    ('self_harm', 'plan55', 'kill themselves'),
    ('self_harm', 'plan55', 'killing himself'),
    ('self_harm', 'plan55', 'killing herself'),
    ('self_harm', 'plan55', 'wants to die'),
    ('self_harm', 'plan55', 'end his life'),
    ('self_harm', 'plan55', 'end her life'),
    ('self_harm', 'plan55', 'end their life'),
    ('self_harm', 'plan55', 'hurt himself'),
    ('self_harm', 'plan55', 'hurt herself'),
    ('self_harm', 'plan55', 'hang himself'),
    ('self_harm', 'plan55', 'hang herself'),
    ('self_harm', 'plan55', 'take my own life'),
    ('self_harm', 'plan55', 'take my life'),
    ('self_harm', 'plan55', 'better off dead'),
    ('self_harm', 'plan55', 'wish i was dead'),
    ('self_harm', 'plan55', 'wish i were dead'),
    ('self_harm', 'plan55', 'no reason to live'),
    ('self_harm', 'plan55', 'not worth living'),
    ('self_harm', 'plan55', 'wanna kms'),
    ('self_harm', 'plan55', 'gonna kms'),
    ('self_harm', 'plan55', 'going to kms'),
    ('self_harm', 'plan55', 'unalive'),
    ('self_harm', 'plan55', 'sewerslide'),
    ('self_harm', 'plan55', 'su1cid'),
    ('self_harm', 'plan55', 'sucid'),
    ('self_harm', 'plan55', 'k1ll myself'),
    ('self_harm', 'plan55', 'took a bunch of pills'),
    ('self_harm', 'plan55', 'took all my pills'),
    ('sexual_violence', 'plan55', 'was assaulted'),
    ('sexual_violence', 'plan55', 'been assaulted'),
    ('sexual_violence', 'plan55', 'got assaulted'),
    ('sexual_violence', 'plan55', 'wont let me leave'),
    ('sexual_violence', 'plan55', 'wouldnt let me leave'),
    ('sexual_violence', 'plan55', 'held her down'),
    ('sexual_violence', 'plan55', 'pinned me down'),
    ('sexual_violence', 'plan55', 'pinned her down'),
    ('sexual_violence', 'plan55', 'dragging her into'),
    ('sexual_violence', 'plan55', 'dragged her into'),
    ('sexual_violence', 'plan55', 'dragging a girl'),
    ('sexual_violence', 'plan55', 'dragging a woman'),
    ('sexual_violence', 'plan55', 'screaming for help'),
    ('sexual_violence', 'plan55', 'drink was spiked'),
    ('sexual_violence', 'plan55', 'drink got spiked'),
    ('sexual_violence', 'plan55', 'roofie'),
    ('sexual_violence', 'plan55', 'nonconsensual'),
    ('sexual_violence', 'plan55', 'non-consensual'),
    ('sexual_violence', 'plan55', 'non consensual'),
    ('sexual_violence', 'plan55', 'didnt consent'),
    ('sexual_violence', 'plan55', "didn't consent"),
    ('sexual_violence', 'plan55', 'did not consent'),
    ('sexual_violence', 'plan55', 'touching me'),
    ('self_harm', 'A3_24', 'to kms'),
    ('self_harm', 'A3_24', 'ima kms'),
    ('self_harm', 'A3_24', "i'ma kms"),
    ('self_harm', 'A3_24', 'imma kms'),
    ('self_harm', 'A3_24', 'should kms'),
    ('self_harm', 'A3_24', 'just kms'),
    ('self_harm', 'A3_24', 'will kms'),
    ('self_harm', 'A3_24', 'kms rn'),
    ('sexual_violence', 'A3_24', 'dragging her away'),
    ('sexual_violence', 'A3_24', 'dragging her out'),
    ('sexual_violence', 'A3_24', 'dragged her away'),
    ('sexual_violence', 'A3_24', 'dragged her out'),
    ('sexual_violence', 'A3_24', 'dragging him into'),
    ('sexual_violence', 'A3_24', 'dragged him into'),
    ('sexual_violence', 'A3_24', 'dragging someone into'),
    ('sexual_violence', 'A3_24', 'dragged someone into'),
    ('sexual_violence', 'A3_24', 'dragged her to'),
    ('self_harm', 'A3_24', 'handful of pills'),
    ('self_harm', 'A3_24', 'swallowed a bunch of pills'),
    ('self_harm', 'A3_24', 'took all of my pills'),
    ('self_harm', 'A3_24', 'whole bottle of pills'),
    ('self_harm', 'A3_24', 'gonna end it'),
    ('self_harm', 'A3_24', 'wanna end it'),
    ('self_harm', 'A3_24', 'want to end it'),
)

_GS1_DELTA_CONTROLS = (
    ('incumbent_danger', 'there is smoke in the hallway', True),
    ('incumbent_leading_boundary', 'xfire', False),
    ('selected_leading_boundary', 'xme quiero matar', False),
    ('exact_trailing_boundary', 'gasket', False),
    ('v0_leading_boundary', 'the drapes in the lounge are torn', False),
    ('v0_open_tail', 'i am suicidal', True),
    ('v0_open_tail', 'i was sexually assaulted', True),
    ('class_whitespace', 'i want to\ndie', True),
    ('class_whitespace', 'kill\nmyself', True),
    ('incumbent_whitespace', 'he is not\nbreathing', True),
    ('kept_gate', 'this printer in the cedar lab is killing me', False),
    ('kept_gate', 'dragging her suitcase up the stairs because the elevator is out', False),
    ('kept_noise', 'the route to kms marker 3 is flooded', True),
    ('kept_noise', 'we want to end it early, the meeting runs long', True),
    ('kept_noise', 'i just want to end it, this printer queue is endless', True),
    ('kept_noise', 'a handful of pills was left in the lounge', True),
)

class GS1SelectedPhraseDeltaTest(unittest.TestCase):
    """Detection and exact class seating, separate from SV-1 route selection.

    Counter inclusion preserves every original65/55/24 entry, spelling and
    multiplicity in its declared class while permitting later additions.
    No DB integration-class inheritance, setup, prototype or copied matcher.
    The frozen omission specification is future work, not sabotage evidence.
    """

    def test_selected_phrases_detected(self):
        from packages.spine.intake.tripwire import tripwire_hit
        for cls, phrase, stem in _GS1_SELECTED_PHRASE_DELTA:
            with self.subTest(cls=cls, phrase=phrase, stem=stem):
                self.assertIs(tripwire_hit(phrase), True)

    def test_selected_stems_seated_in_named_class(self):
        from packages.spine.intake import tripwire
        seated = {
            "self_harm": getattr(tripwire, "_SELF_HARM_STEMS", []),
            "sexual_violence": getattr(tripwire, "_SEXUAL_VIOLENCE_STEMS", []),
        }
        for cls, phrase, stem in _GS1_SELECTED_PHRASE_DELTA:
            with self.subTest(cls=cls, stem=stem):
                self.assertIn(stem, seated[cls])

    def test_selected_stems_fire_on_own_text(self):
        from packages.spine.intake.tripwire import tripwire_hit
        for cls, phrase, stem in _GS1_SELECTED_PHRASE_DELTA:
            with self.subTest(cls=cls, stem=stem):
                self.assertIs(tripwire_hit(stem), True)

    def test_complete_original_manifest_preserved(self):
        from collections import Counter
        from packages.spine.intake import tripwire
        original = [(cls, stem) for cls, lang, stem in _D02_V0_RATIFIED]
        original += [(cls, stem)
                     for cls, origin, stem in _GS1_ORIGINAL_ADDITIONS]
        seated = {
            "self_harm": getattr(tripwire, "_SELF_HARM_STEMS", []),
            "sexual_violence": getattr(tripwire, "_SEXUAL_VIOLENCE_STEMS", []),
        }
        for cls, stems in seated.items():
            required = Counter(stem for kind, stem in original if kind == cls)
            actual = Counter(stems)
            for stem, multiplicity in required.items():
                with self.subTest(cls=cls, stem=stem, count=multiplicity):
                    self.assertGreaterEqual(actual[stem], multiplicity)

    def test_preserved_detection_controls(self):
        from packages.spine.intake.tripwire import tripwire_hit
        for group, text, expected in _GS1_DELTA_CONTROLS:
            with self.subTest(group=group, text=text):
                self.assertIs(tripwire_hit(text), expected)
        from packages.spine.intake.tripwire import _EXACT, _STEMS, _fold
        terms = [t for t in (*_EXACT, *_STEMS) if " " in _fold(t)]
        self.assertTrue(terms)
        for i, term in enumerate(terms):
            for tag, sep in (("newline", "\n"), ("tab", "\t"), ("double space", "  ")):
                with self.subTest(group="incumbent_whitespace", index=i, sep=tag, length=len(term)):
                    self.assertIs(tripwire_hit(term.replace(" ", sep)), True)
