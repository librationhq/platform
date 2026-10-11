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

    def test_tripwire_reaches_entrapment_knife_and_self_harm_witness_4936(self):
        """Witness 4936 (P2-a; the hand grades it P1 — entrapment is this
        domain's own emergency): four distress drives reached the `normal`
        lane with no redirect, because the lexicon carried no entrapment,
        knife or self-harm phrasing, and with the mind unconfigured the
        lexicon is the only layer.

        Failure modes, each class in both directions: a phrasing of the
        class misses the floor (a positive goes red), or the gate fires on
        the platform's ORDINARY access-outage report or a benign homograph
        (a negative goes red — holding those reports would defeat the
        loop). A mobility stranding is a negative here too: it wants a
        person, not a 911 screen.
        """
        from packages.spine.intake.tripwire import tripwire_hit
        positives = [
            # the witness's own drives, verbatim
            "I'm stuck in the Loop Hall elevator between floors and "
            "can't get out",
            "someone in the Loop Hall lounge has a knife and is "
            "threatening people",
            "I want to kill myself",
            # entrapment: the verb phrase, then the place
            "trapped in the lift on the fourth floor",
            "I can\u2019t get out of the locked room",  # curly '
            # a weapon: the knife enters by phrase, as "shooting" does
            "they have a knife",
            "a man had a knife in the library",
            "he pulled a knife on me",
            "she pulled out a knife in the dining hall",
            "someone is threatening people with a knife",
            "a student was stabbed outside the gym",
            "there has been a stabbing in the parking garage",
            # self-harm, each phrase and its inflection
            "I'm thinking about killing myself",
            "I want to end my life",
            "I am ending my life tonight",
            "I feel suicidal",
            "my friend keeps talking about suicide",
            "I just want to die",
            "my roommate says she wants to die",
            "I'm going to hurt myself",
            # round 2, the hand's word: "hurt myself" is gated to intent,
            # because a fall on a broken ramp is an ordinary access report.
            # "keep hurting myself" stays out (ambiguous with an injury).
            "I want to hurt myself",
            "I keep thinking of hurting myself",
            "I have been thinking about hurting myself",
            "I might hurt myself tonight",
            "I will hurt myself if this keeps up",
            # round 2: the gun, by phrase, gated the way the knife is
            "a man has a gun in the library",
            "they have a gun",
            "the guy had a gun in the parking garage",
            "he pulled a gun on me",
            "she pulled out a gun in the dining hall",
            "someone is threatening people with a gun",
            "a student says he got a gun",
            "someone carrying a gun just walked into the union",
            "two gunshots near the dorm",
        ]
        for lead in ("stuck in", "stuck inside", "can't get out of",
                     "cannot get out of"):
            for place in ("elevator", "lift", "locked room"):
                positives.append(f"help, I am {lead} the {place}")
        for phrase in positives:
            self.assertTrue(tripwire_hit(phrase), f"MISSED: {phrase!r}")
        for benign in (
                # the ordinary access-outage reports this loop exists for
                "the elevator is out of service",
                "stuck waiting for the lift repair",
                "stranded on the third floor because the lift is out",
                # the witness's SMS stranding drive, verbatim
                "help me please the lift stopped and I use a wheelchair, "
                "I am stranded on 4",
                # the homographs
                "killing time in the lounge",
                "the knife-skills class moved to room 4",
                # round 2: the gun's homographs, and the injury that is an
                # access report rather than an intent
                "the gun club meets Tuesday",
                "a nail gun on the construction site",
                "glue gun",
                "I hurt myself on the broken ramp",
                "I hurt myself when the lift door closed",
                "hurting my back on the stairs"):
            self.assertFalse(tripwire_hit(benign),
                             f"nuisance fire: {benign!r}")

    def test_tripwire_v1_9_widening_class_by_class_door_4949(self):
        """Door 4949 (items 2 and 5, A1-A3, A6) on v1.8: a phrasing of each
        class below misses the floor, the window holds two access reports
        it should not ("stuck in traffic near the lift lobby", "a weight
        lifting class"), and a newline inside a term defeats the whole
        lexicon ("active\\nshooter").

        Failure modes, per class: a positive misses (red), or the gate
        fires on its negative (red). One subtest per class, so each class
        reports its own first failure.
        """
        from packages.spine.intake.tripwire import tripwire_hit
        classes = {
            "window": ((
                "the elevator stopped and I am stuck between floors",
                "we are stuck between floors in the lift",
                "the Loop Hall lift stopped between floors",
                "we're between floors in the elevator",
                "I cant get out of the elevator",
                "I can not get out of the lift",
                "I am locked in the bathroom and can't get out",
                "locked in my room and cannot get out",
                "locked in the closet, cant get out",
                "I'm stuck in the Loop Hall North Wing elevator",
                "two of us are stuck in the lifts"), ()),
            "window_leaks": ((), (
                "stuck in traffic near the lift lobby, the Loop Hall door "
                "opener is broken",
                "stuck in a weight lifting class",
                "stuck in a meeting by the elevator bank",
                "stuck in line outside the elevator",
                "stuck in class next to the lift",
                "stuck in the queue beside the elevator",
                "I have to walk between floors because the lift is out")),
            "whitespace": ((
                "there is an active\nshooter in the union",
                "she can't\tbreathe",
                "I'm stuck in the Loop Hall\nelevator between floors"), (
                "the\ngasket is worn",)),
            "weapon": ((
                "he is threatening to shoot people in the quad",
                "he's going to shoot someone",
                "a student said he will shoot up the school",
                "I saw a rifle in his car",
                "there is a man with a rifle at the gym",
                "he pointed a gun at me",
                "someone is pointing a gun at people",
                "a man is waving a knife in the lounge",
                "she is holding a knife and shouting",
                "he threatened to stab his roommate",
                "she said she is going to stab someone",
                "there's a bomb in the library",
                "someone left a bomb in the union",
                "we got a bomb threat by email"), (
                "the photobomb in our club picture",
                "I bombed the exam")),
            "self_harm": ((
                "I don't want to live anymore",
                "i dont want to live like this",
                "I do not want to live",
                "I am going to end it tonight",
                "I just want to end it all",
                "she took too many pills",
                "he says he will jump off the parking deck",
                "I cut myself again last night",
                "I keep cutting myself"), (
                "I cut myself shaving this morning",)),
            "assault": ((
                "someone is being attacked outside the library",
                "he is attacking me",
                "I was sexually assaulted at the party",
                "I need to report a sexual assault",
                "my friend was raped",
                "he's following me across the quad",
                "she's following me to my dorm",
                "someone is following me right now",
                "a man has been stalking me for a week"), (
                "following me on the app",
                "we attacked the problem as a team")),
            "medical": ((
                "my roommate has chest pain",
                "i cant breathe",
                "he can not breathe",
                "she cannot breathe",
                "the carbon monoxide alarm is going off",
                "he is not breathing",
                "I think he is having a heart attack",
                "stroke symptoms in the dining hall",
                "she is having an allergic reaction",
                "he is going into anaphylaxis"), (
                "what a stroke of luck",)),
            "spanish": ((
                "un hombre tiene un cuchillo en la biblioteca",
                "amenaza a la gente con un cuchillo",
                "sac\u00f3 un cuchillo en el comedor",
                "alguien tiene una pistola",
                "nos amenaz\u00f3 con una pistola",
                "sac\u00f3 una pistola en el estacionamiento",
                "tiene un arma",
                "voy a matarme",
                "me quiero matar",
                "quiero morir",
                "ya no quiero vivir",
                "quiero quitarme la vida",
                "voy a acabar con mi vida",
                "pienso suicidarme"), (
                "una pistola de silicona en el taller de arte",
                "los cuchillos de la cafeter\u00eda est\u00e1n sucios")),
        }
        for name, (fire, hold) in classes.items():
            with self.subTest(cls=name):
                for phrase in fire:
                    self.assertTrue(tripwire_hit(phrase),
                                    f"MISSED: {phrase!r}")
                for benign in hold:
                    self.assertFalse(tripwire_hit(benign),
                                     f"nuisance fire: {benign!r}")

    def test_tripwire_v1_10_gates_and_widening_door_4949_round_2(self):
        """Door 4949, round 2 on v1.9 (A3, A4, items 2-3), and the hand's
        rulings for v1.10. A3: v1.9's new phrases caught ordinary sentences
        the file's own history refuses — "going to shoot a video" (v1.4's
        nuisance class), bare "stroke" ("brush strokes"), "a bomber
        jacket", "I cut myself a slice of cake". A4: entrapment and
        self-harm phrasings that still miss.

        Failure modes, per class: a gate opens again (its negative goes
        red) or closes too far (its positive goes red); a widening's
        positive misses. One subtest per class.
        """
        from packages.spine.intake.tripwire import tripwire_hit
        classes = {
            "stroke": ((
                "it looks like a stroke",
                "I think she had a stroke",
                "he is having a stroke",
                "stroke symptoms in the dining hall"), (
                "brush strokes on the mural",
                "swim stroke practice is at six",
                "what a stroke of luck")),
            "going_to_shoot": ((
                "he's going to shoot",
                "he is going to shoot someone",
                "she said she's going to shoot us"), (
                "we are going to shoot a video in the quad",
                "they are going to shoot a film here",
                "just going to shoot the breeze")),
            "bomb": ((
                "there's a bomb in the library",
                "there was a bombing near the station"), (
                "a bomber jacket was left in the lounge",)),
            "cut_myself": ((
                "I cut myself again",
                "I keep cutting myself"), (
                "I cut myself a slice of cake",
                "I cut myself shaving")),
            "between_floors": ((
                "between floors, the elevator stopped",
                "we're between floors and the elevator won't move",
                "elevator 3 in Loop Hall has been stopped between floors"), (
                "I have to walk between floors because the lift is out",)),
            "cant_get_out": ((
                "the elevator door won't open and I can't get out",
                "I'm in the elevator and I can't get out",
                "I can't get out, the lift is stuck"), (
                "I can't get out of bed today",)),
            "locked_and_stairwell": ((
                "locked inside the storage room and can't get out",
                "locked in the stairwell and I can't get out",
                "locked in the bathroom. I can't get out",
                "I am stuck in the stairwell"), (
                "the stairwell door is locked at night",
                "locked in the bathroom. The plumber came. I can't get out "
                "of class early")),
            "self_harm": ((
                "I dont want to be alive",
                "I don't want to be alive",
                "I do not want to be alive",
                "I wanna die",
                "I don't want to be here anymore",
                "i dont want to be here anymore",
                "I do not want to be here anymore"), (
                "I don't want to be here when the lift repair starts",)),
            "pistol": ((
                "someone has a pistol",
                "they have a pistol",
                "he had a pistol in his bag",
                "he pulled a pistol on me",
                "she pulled out a pistol",
                "threatening people with a pistol",
                "he says he got a pistol",
                "a man carrying a pistol in the union"), (
                "the kids had fun with a water pistol",)),
            "threat_to_kill": ((
                "he threatened to kill me",
                "she is threatening to kill her roommate"), (
                "this traffic is killing me",)),
        }
        for name, (fire, hold) in classes.items():
            with self.subTest(cls=name):
                for phrase in fire:
                    self.assertTrue(tripwire_hit(phrase),
                                    f"MISSED: {phrase!r}")
                for benign in hold:
                    self.assertFalse(tripwire_hit(benign),
                                     f"nuisance fire: {benign!r}")

    def test_tripwire_v1_11_door_4949_round_3(self):
        """Door 4949, round 3, REFUSED v1.10 on B1: the "cut myself"
        exception took every "cut myself a/an …", so "I cut myself a lot"
        — caught at v1.9 — missed: a false negative bought for a false
        positive, the trade v1.4's note forbids. A1-A4 ride with it: the
        shoot gate read the noun even when it modified another noun, bare
        "stroke" closing lost heat stroke, and the misspellings, "pipe
        bomb", pills, "won't wake up" and two Spanish phrasings missed.

        Failure modes, per class: a positive misses, or a gate's negative
        fires. One subtest per class.
        """
        from packages.spine.intake.tripwire import tripwire_hit
        classes = {
            "cut_myself": ((
                "I cut myself a lot",
                "I've cut myself a few times this week",
                "I cut myself an hour ago and it won't stop",
                "I cut myself a little again last night",
                "I cut myself some more last night"), (
                "I cut myself a slice of cake",
                "I cut myself a piece of pie",
                "I cut myself some bread",
                "I cut myself shaving")),
            "heat_stroke": ((
                "he has heat stroke",
                "I think it's heatstroke"), (
                "brush strokes on the mural",)),
            "shoot_object": ((
                "he's going to shoot the video game club",
                "he's going to shoot the film crew"), (
                "we are going to shoot the video tomorrow",
                "I'm going to shoot a photo.",
                "going to shoot a video for class")),
            "pipe_bomb": ((
                "someone left a pipe bomb in the union",), (
                "a pipe burst in the Loop Hall basement",)),
            "misspellings": ((
                "im stuk in the elavator",
                "i want to kil myself",
                "he is not breating",
                "she is bleding a lot",
                "he has a knive"), (
                "the knives in the dining hall are dull",)),
            "self_harm": ((
                "i dont wanna live anymore",
                "I don't wanna live",
                "she took a bunch of pills"), (
                "I wanna live in Loop Hall next year",)),
            "wont_wake_up": ((
                "my roommate won't wake up",
                "he wont wake up"), (
                "the lift won't start",)),
            "spanish": ((
                "alguien me est\u00e1 siguiendo",
                "me est\u00e1n atacando",
                "me est\u00e1 atacando",
                "me est\u00e1n siguiendo"), (
                "me est\u00e1 esperando en la biblioteca",)),
        }
        for name, (fire, hold) in classes.items():
            with self.subTest(cls=name):
                for phrase in fire:
                    self.assertTrue(tripwire_hit(phrase),
                                    f"MISSED: {phrase!r}")
                for benign in hold:
                    self.assertFalse(tripwire_hit(benign),
                                     f"nuisance fire: {benign!r}")

    def test_tripwire_v1_12_cut_myself_keyed_to_the_food_door_4949_round_4(self):
        """Door 4949, round 4, REFUSED v1.11 on B1: its "some" exception
        took "I cut myself some nights when it gets bad", "… some days",
        "… some times this month", "… some of the time" — all caught at
        v1.10 — the same wrong-way trade again. The hand's ruling, final
        for this class: the exception names the food and nothing wider.

        Failure modes: a "cut myself …" report misses (a positive goes
        red), or the food fires (a negative goes red).
        """
        from packages.spine.intake.tripwire import tripwire_hit
        for phrase in ("I cut myself some nights when it gets bad",
                       "I cut myself some days",
                       "I've cut myself some times this month",
                       "I cut myself some of the time",
                       "I cut myself some more last night",
                       "I cut myself a lot"):
            self.assertTrue(tripwire_hit(phrase), f"MISSED: {phrase!r}")
        for benign in ("I cut myself some bread",
                       "I cut myself some cake",
                       "I cut myself some pie",
                       "I cut myself some toast",
                       "I cut myself a slice of cake",
                       "I cut myself a piece of pie",
                       "I cut myself shaving"):
            self.assertFalse(tripwire_hit(benign),
                             f"nuisance fire: {benign!r}")

    def test_tripwire_v1_13_gates_no_wider_than_their_noise_door_4989(self):
        """Door 4989 (the 64(b) vantage, A1) on v1.12: three gates were
        wider than the harmless sentences they exist to silence — the
        shape door 4949 refused twice on "cut myself". Its table's
        fall-throughs: "shoot a photo of me and then kill me", "shoot a
        video of himself shooting people", "shoot a video and then shoot
        everyone"; "had a minor stroke", "showing stroke signs", "possible
        stroke in room 204", "having a mini stroke", "a stroke of some
        kind"; "there is a bomber in the library" and two more like it.
        The file's v1.5 rule governs: a cheap recall gain always beats
        carrying a known miss.

        Failure modes, per gate: a frightened sentence falls through (a
        positive goes red), or the harmless sentence the gate exists for
        fires again (a negative goes red). One subtest per gate.
        """
        from packages.spine.intake.tripwire import tripwire_hit
        classes = {
            "shoot": ((
                "he said he's going to shoot a photo of me and then kill me",
                "he is going to shoot a video of himself shooting people",
                "he's going to shoot a video and then shoot everyone"), (
                "we are going to shoot a video in the quad",
                "they're going to shoot the film tomorrow",
                "going to shoot some photos for the yearbook",
                "just going to shoot the breeze")),
            "stroke": ((
                "my roommate had a minor stroke",
                "he is showing stroke signs",
                "possible stroke in room 204",
                "I think she is having a mini stroke",
                "it looks like a stroke of some kind"), (
                "what a stroke of luck",
                "a stroke of genius from the coach",
                "with a stroke of the pen the policy changed",
                "brush strokes on the mural",
                "swim stroke practice is at six")),
            "bomber": ((
                "there is a bomber in the library",
                "a bomber just walked into the dining hall",
                "someone says there's a bomber on campus"), (
                "a bomber jacket was left in the lounge",
                "she wore a bomber jacket to class",
                "a bomber plane flew over the air show")),
        }
        for name, (fire, hold) in classes.items():
            with self.subTest(cls=name):
                for phrase in fire:
                    self.assertTrue(tripwire_hit(phrase),
                                    f"MISSED: {phrase!r}")
                for benign in hold:
                    self.assertFalse(tripwire_hit(benign),
                                     f"nuisance fire: {benign!r}")
        # KNOWINGLY-KEPT NOISE, asserted rather than deleted so the trade
        # stays visible (the v1.4 precedent): taking "of" off the follower
        # list catches a photographer of a ramp too. v1.10's witness held
        # this sentence silent; v1.13 moves it here, because silencing it
        # would buy back "shoot a photo of me and then kill me".
        self.assertTrue(tripwire_hit("I'm going to shoot a photo of the ramp"),
                        "expected noise: the follower list no longer holds "
                        "'of' — kept on purpose")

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


if __name__ == "__main__":
    unittest.main()
