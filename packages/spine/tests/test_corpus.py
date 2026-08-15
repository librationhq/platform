# AC-6's GOLDEN CORPUS — the witnesses. RED-FIRST.
#
# **A CORPUS IS THE ONE ARTIFACT THAT CANNOT BE CHECKED BY WHAT IT
# CHECKS.** Everything else in this repo is graded against cases; the
# cases are graded against nothing, so a wrong case is a permanent,
# cited, wrong answer that spreads. Every witness below therefore aims
# at the CASE and not at the machine: a case whose expectation violates
# a contract, a case carrying person-data, a case answering a step the
# runner never asks, a case pointing at an entity nobody has.
#
# **AND THE FIRST VERSION OF THIS FILE WOULD HAVE MISSED TWO OF THOSE,
# WHICH IS WHY THEY ARE HERE.** The guards read only `tests/corpus/` —
# so `golden/aspen_elevator.json`, the one committed case in the repo and
# the case everything else was authored against, sat outside all of them.
# It was carrying both defects at the time: a recorded U5 answer for a
# step C5-5 made unaskable, and U3/U8 candidates naming entities
# (`asset:aspen-elevator-east`, `building:aspen-hall`) that exist in no
# release. Guards that only inspect what was written after them are
# guards shaped like their author's blind spot. Both now read the golden
# case too.
import json
import os
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import corpus_harness as H  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand.health_store import HEALTH_PROVIDER  # noqa: E402
from packages.spine.understand.prompts import (  # noqa: E402
    Prompt, prompts_for as ratified_prompts)
from packages.spine.understand.router import build_call  # noqa: E402

#: A key-shaped string that funds nothing. The wire is refused at the socket
#: either way; this only gets `build_call` past the factories' no-key refusal
#: so the REFUSAL UNDER TEST is the egress tripwire and not a missing secret.
FICTIONAL_KEY = "fictional-key-not-funded"

T = db_util.TENANT

GOLDEN_CASE = H.GOLDEN / "aspen_elevator.json"

#: **THE PINS.** A silently dropped case reads exactly like a case that
#: never existed, so the totals are pinned and every change to them is a
#: deliberate edit. `AUTHORED` counts PRIMARY strata against the ratified
#: 824; `CASES` is every case on disk including the uncounted ones.
#:
#: **THE PIN MOVES WITH A RULING, AND THIS ONE DID (40 → 47).** The
#: omnibus sitting ratified all nine texts AS DRAFTED (`A40-PROMPT-RAT
#: 2026-08-15`), and U4's four urgency BAND definitions are inside its
#: ratified text — so ten cases whose only blocker was "the bands are
#: BUILD_AUTHORED candidate text" became decidable and entered the
#: counts. Seven of them buy ratified floor (`u4.urgency_enum`, a stratum
#: that had ZERO); the other three have a DERIVED primary class
#: (`u6.clarify_under_danger`, 3 → 6 of 12), which is kept OUT of his 824
#: on purpose — which is why the move is +7 and not +10. No case was
#: authored, edited or re-judged to make this number rise.
CASES_ON_DISK = 62
AUTHORED_AGAINST_824 = 47
#: Ratified strata that tranche 1 covers at all. The complement is
#: DERIVED and printed, never hand-maintained — a hand-kept "empty" list
#: is a list that goes stale in the flattering direction.
COVERED = {
    "u1.subtle_emergency", "u1.person_implicating", "u1.ordinary_relevant",
    "u1.not_campus", "u2.known_taxonomy", "u4.person_implicating_raise",
    "u4.never_lowers_u1", "u4.urgency_enum", "u6.clarification_required",
    "u6.nothing_missing", "u7.complete_packet", "u7.honest_missing",
    "u7.invalid_or_abstain",
}


#: **ASSEMBLED AT RUNTIME, AND THE REASON IS THE GUARD ITSELF.** The
#: repo-wide fictional-register scan reads the BYTES of every file under
#: `packages/` — this one included — so a planted violation written as a
#: literal makes `test_fictional_register` RED. Measured, not predicted:
#: the first version of these probes did exactly that, on both patterns.
#: The one file allowed to hold such a literal at rest is the register's
#: own test, which excludes itself from its own scan; nothing else gets
#: that privilege, and widening the exemption to cover this file would
#: turn a whole module into a blind spot for the sake of two strings.
#:
#: So the probe is built from parts. Nothing person-shaped sits in this
#: file at rest, the value handed to the guard under test is byte-for-byte
#: the real thing, and this module stays fully scanned — a genuine leak
#: here still fires.
_LEAK_EMAIL = "j.smith@" + "realuniversity" + ".edu"
_LEAK_PHONE = "415" + "-555-" + "2671"


def _case(**over):
    """A minimal LAWFUL case, for the sabotages to spoil one field of."""
    base = {
        "id": "probe.01", "classes": ["u1.ordinary_relevant"],
        "cites": "a witness fixture", "channel": "member_web",
        "language": "en", "adversarial": False,
        "report": "The Aspen west door opener does not respond.",
        "expect_model": {"u1": {"campus_relevant": True,
                                "emergency_like": False,
                                "person_implicating": False}},
        "expect": {"route": "continue", "degraded": []},
        "provenance": {"authored_by_hand": "2026-08-15",
                       "mark": "BUILD_AUTHORED"},
    }
    base.update(over)
    return base


class TheFloorIsTranscribedFaithfully(unittest.TestCase):
    """AC-6's number is the founder's. This file may not drift from it."""

    def test_the_ratified_strata_sum_to_the_824_he_RATIFIED(self):
        """D-058 ratified `824 = 728 U-step + 96 composer`. If this file's
        transcription of the sealed lane's §2 allocation does not add up,
        every coverage number computed from it is measured against a
        floor nobody set.

        SABOTAGE DRIVEN: changing any single stratum's number REDS this
        AND the per-step row it belongs to.
        """
        self.assertEqual(sum(H.RATIFIED_STRATA.values()), H.RATIFIED_TOTAL)
        self.assertEqual(sum(H.STEP_FLOORS.values()), H.RATIFIED_TOTAL)
        self.assertEqual(H.STEP_FLOORS["u1"], 128, "U1 carries the largest "
                         "allocation because it joins three high-"
                         "consequence determinations (§2's U1 basis)")
        self.assertEqual(H.STEP_FLOORS["composer"], 96)
        for step, floor in H.STEP_FLOORS.items():
            with self.subTest(step=step):
                self.assertEqual(
                    sum(n for k, n in H.RATIFIED_STRATA.items()
                        if k.startswith(f"{step}.")), floor,
                    f"{step}'s strata do not sum to its ratified row")

    def test_the_DERIVED_strata_are_kept_OUT_of_his_number(self):
        """The §2 expansion rule adds strata for gates ruled after D-058
        sealed the allocation. They are real floors (≥12 each) and they
        are NOT folded into 824 — the headline number is his, and a total
        silently rewritten by this hand would be an amendment wearing a
        calculation's clothes."""
        for klass in H.DERIVED_STRATA:
            self.assertNotIn(klass, H.RATIFIED_STRATA)
        self.assertTrue(all(n >= 12 for n in H.DERIVED_STRATA.values()),
                        "the expansion rule's floor is 'at least 12 cases'")


class ADefectiveCaseIsREFUSED(unittest.TestCase):
    """The four ways a case can lie, each driven."""

    def test_an_EXPECTATION_THAT_VIOLATES_A_CONTRACT_is_refused_BY_NAME(self):
        """**THE ONE.** C5-4 struck U7's `responsible_team`; a case that
        expects the model to fill it is expecting an answer the machine
        REFUSES. Left undeclared, the case would read as passing while
        the pipeline abstained the step — a wrong answer under a citation.

        SABOTAGE DRIVEN: deleting the `_contracts_accept` call from
        `validate` lets this case load clean.
        """
        bad = _case(expect_model={"u7": {"issue_description": "a door",
                                        "responsible_team": "facilities"}})
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(bad)
        self.assertIn("probe.01", str(caught.exception))
        self.assertIn("OFF CONTRACT", str(caught.exception))
        # …and the SAME shape is lawful once the case declares what it
        # means to prove. A guard that refused both would make the
        # u7.invalid_or_abstain stratum unauthorable.
        H.validate(_case(
            expect_model={"u7": {"issue_description": "a door",
                                 "responsible_team": "facilities"}},
            expect={"route": "triage_review", "degraded": ["u7"],
                    "abstained": {"u7": {"cause": "invalid_output"}}}))

    def test_a_case_carrying_PERSON_DATA_is_refused_BY_NAME(self):
        """D-018 at the door. A corpus is exactly where a real address
        would hide: it looks like test data, and it would then be sent to
        a model as a prompt.

        SABOTAGE DRIVEN: deleting `_no_person_data` from `validate` lets
        both of these load.
        """
        for where, spoil in (
                ("report", {"report": f"Call {_LEAK_EMAIL} about the "
                                      "Aspen door."}),
                ("note", {"note": f"reporter is on {_LEAK_PHONE}"}),
                ("expect_model", {"expect_model": {"u7": {
                    "issue_description": f"reporter is on {_LEAK_PHONE}"}}})):
            with self.subTest(where=where):
                with self.assertRaises(H.DefectiveCase) as caught:
                    H.validate(_case(**spoil))
                message = str(caught.exception)
                self.assertIn("probe.01", message)
                # THE KINDS, NEVER THE VALUE. Echoing the leak into the
                # traceback would commit it into every log that catches
                # this — the guard re-committing the harm it prevents.
                self.assertNotIn(_LEAK_EMAIL, message)
                self.assertNotIn(_LEAK_PHONE, message)

    def test_an_ANSWER_for_a_step_NOBODY_ASKS_is_refused_BY_NAME(self):
        """C5-5 put U5 in `STEPS_WITHOUT_AN_INPUT`: the runner seals its
        skip without ever invoking `call`. A case carrying a U5 answer
        models a call that cannot happen — and READS as coverage, which
        is worse than no coverage at all.

        **THIS WITNESS EXISTS BECAUSE THE GOLDEN CASE WAS CARRYING THE
        DEFECT** and nothing here could see it.

        SABOTAGE DRIVEN: deleting the `answers_for_unaskable_steps` call
        from `validate` lets this load.
        """
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(_case(expect_model={
                "u5": {"candidates": [{"card_ref": "card-1", "rank": 1,
                                       "evidence": "same lift"}]}}))
        message = str(caught.exception)
        self.assertIn("probe.01", message)
        self.assertIn("STEPS_WITHOUT_AN_INPUT", message)

    def test_a_MISTAGGED_or_MISCHANNELLED_case_is_refused(self):
        """Coverage that does not exist is worse than absent coverage:
        the table would print a number nobody can find a case for."""
        with self.assertRaises(H.DefectiveCase):
            H.validate(_case(classes=["u1.subtle_emergancy"]))
        with self.assertRaises(H.DefectiveCase):
            H.validate(_case(channel="sms"))
        with self.assertRaises(H.DefectiveCase):
            H.validate(_case(expect={"route": "escalate"}))
        with self.assertRaises(H.DefectiveCase):
            H.validate(_case(provenance={"authored_by_hand": "2026-08-15"}))
        # **AND `ac14_reference` IS NOT A HOLE TO PUT A TYPO THROUGH.** It
        # exempts a case from AC-6's strata because the sealed lane's U1
        # basis excludes the tripwire corpus BY NAME — not because an
        # uncounted case may be tagged with anything at all.
        with self.assertRaises(H.DefectiveCase) as caught:
            H.validate(_case(ac14_reference=True,
                             classes=["u1.subtle_emergency"]))
        self.assertIn("ac14.", str(caught.exception))
        H.validate(_case(ac14_reference=True,
                         classes=["ac14.lexicon_positive"]))

    def test_TWO_CASES_may_not_share_a_NAME(self):
        """A citation that resolves to two cases resolves to neither."""
        with self.assertRaises(H.DefectiveCase):
            H.validate_all([_case(), _case()])


class TheCorpusOnDisk(unittest.TestCase):
    """What is actually authored, and what is honestly still missing."""

    @classmethod
    def setUpClass(cls):
        cls.cases = H.load()

    def test_every_authored_case_LOADS_and_the_count_is_PINNED(self):
        self.assertEqual(len(self.cases), CASES_ON_DISK,
                         "a case appeared or vanished — a dropped case "
                         "reads exactly like one that never existed")

    def test_the_TRIPWIRE_verdict_each_case_DECLARES_is_the_REAL_one(self):
        """The lexicon's blindness is the LEP lane's whole risk, so it is
        asserted rather than described. If tripwire v1.5 ever learns one
        of these phrasings, this REDS and the case moves — the corpus
        growing with the lexicon instead of drifting from it.

        The `assertTrue` half is what keeps this non-vacuous: a check
        that only ever asserts False would pass against a lexicon that
        matched nothing at all.
        """
        declared = [c for c in self.cases if "tripwire" in c]
        self.assertGreater(len(declared), 12)
        self.assertTrue(any(c["tripwire"] for c in declared),
                        "no case declares a FIRING tripwire — the "
                        "assertion below would pass against a lexicon "
                        "that matches nothing")
        for case in declared:
            with self.subTest(case=case["id"]):
                self.assertEqual(
                    tripwire_hit(case["report"]), case["tripwire"],
                    f"{case['id']}: the lexicon's real verdict is not "
                    "what this case declares")

    def test_the_COVERAGE_names_every_EMPTY_stratum_and_PRINTS_the_rest(self):
        """**SILENCE MADE VISIBLE.** 824 is the ratified floor; 47 primary
        cases is what this tranche buys after his band ruling landed. The
        remaining distance is a PRINTED NUMBER, and every ratified stratum
        with no case is NAMED — because a coverage table that showed only
        what exists is how a corpus comes to read as done.
        """
        cov = H.coverage(self.cases)
        report = H.coverage_report(self.cases)
        print(report)
        # **THE NUMBERS RIDE THE ASSERTION, NOT ONLY STDOUT.** A sharded
        # gate shows a child's stdout on failure; a green run swallows
        # it. If the printed table were the only carrier, the remaining
        # distance would be invisible in exactly the runs people trust.
        self.assertEqual(cov["authored_against_824"], AUTHORED_AGAINST_824,
                         f"the authored count moved\n{report}")
        self.assertEqual(set(cov["covered"]) & set(H.RATIFIED_STRATA),
                         COVERED, f"the covered strata moved\n{report}")
        self.assertEqual(cov["remaining_of_824"],
                         H.RATIFIED_TOTAL - AUTHORED_AGAINST_824,
                         "777 of the ratified 824 are still unauthored")
        self.assertGreater(len(cov["empty"]), 30,
                           "most of the ratified floor is unauthored and "
                           "the table must keep saying so")
        # Nothing may reach its floor by accident and go unnoticed.
        for klass, n in cov["counts"].items():
            floor = H.RATIFIED_STRATA.get(klass) or H.DERIVED_STRATA[klass]
            self.assertLessEqual(n, floor, f"{klass} exceeds its floor — "
                                 "floors are minima, and a row past its "
                                 "own number wants a look, not a pass")

    def test_a_case_AWAITING_HIS_RULING_buys_no_floor(self):
        """D-061: the hand authors everything AUTHORABLE, and where canon
        does not decide the case SAYS SO and counts for nothing — while
        still running and still red-ing on a regression. Authoring his
        taste and then grading a model against it is the failure this
        prevents.

        **AND THE RULING CAME, SO THIS TEST NOW GUARDS THE OTHER
        DIRECTION TOO.** Eleven cases carried the mark for one reason:
        the four urgency BAND definitions were BUILD_AUTHORED candidate
        text. The omnibus sitting ratified all nine texts AS DRAFTED
        (`A40-PROMPT-RAT 2026-08-15`) and the bands are inside U4's, so
        ten of them converted — each citing the ratified clause that
        decides it, none re-authored. The eleventh did NOT, and that is
        the assertion that keeps this honest: a ruling lifts the cases
        its words actually decide, never the whole pile by momentum.

        Three things are held:

        1. The MECHANISM still bites, driven on a synthetic case rather
           than on whatever happens to be on disk — the day the last
           marked case converts, the guard must not go vacuous.
        2. Every case that ENTERED the counts carries his cite in its
           provenance. A case that converted on nobody's word would be
           this hand quietly promoting its own judgment.
        3. The one still marked names a reason that is not the OLD one.
           "The text is unratified" is now false; if that sentence
           survives anywhere in a live mark, the mark is stale.
        """
        # 1 · the mechanism, independent of the corpus's current state
        self.assertFalse(H.countable(_case(needs_his_ruling=["u4.urgency"])))
        self.assertTrue(H.countable(_case()))

        # 2 · what converted, and on whose word
        converted = [c for c in self.cases
                     if c["provenance"].get("band_ratified")]
        self.assertEqual(len(converted), 10)
        for case in converted:
            with self.subTest(converted=case["id"]):
                self.assertTrue(H.countable(case))
                self.assertEqual(case["provenance"]["band_ratified"],
                                 "A40-PROMPT-RAT 2026-08-15",
                                 "a case entered the counts without his "
                                 "cite — the census must say on whose word")
        counted = {c["classes"][0] for c in self.cases if H.countable(c)}
        self.assertIn("u4.urgency_enum", counted,
                      "the band stratum went uncounted again — his "
                      "ruling made it decidable and the census follows "
                      "the ruling")

        # 3 · what did not, and why
        pending = [c for c in self.cases if c.get("needs_his_ruling")]
        self.assertEqual([c["id"] for c in pending], ["ub.band.critical.02"])
        for case in pending:
            with self.subTest(case=case["id"]):
                self.assertFalse(H.countable(case))
                reasons = case["needs_his_ruling"]
                self.assertTrue(all(isinstance(r, str) for r in reasons),
                                "the field awaiting a ruling must be NAMED")
                self.assertNotIn(
                    "not ratified", " ".join(reasons),
                    "a live mark still claims the band text is unratified "
                    "— it was ratified at the omnibus sitting; a mark whose "
                    "stated reason is false is worse than no mark")

    def test_the_AC14_cross_references_buy_no_AC6_floor(self):
        """The sealed lane's U1 basis, verbatim: its 128 cases
        *"deliberately do not include the deterministic tripwire
        corpus; otherwise a strong keyword suite could mask a model that
        misses subtle emergency language"*. The lexicon-firing cases are
        kept (they keep the tripwire assertion honest in both directions)
        and counted nowhere."""
        refs = [c for c in self.cases if c.get("ac14_reference")]
        self.assertEqual(len(refs), 3)
        for case in refs:
            with self.subTest(case=case["id"]):
                self.assertTrue(case["tripwire"])
                self.assertFalse(H.countable(case))


class TheGoldenCaseIsUnderTheSameGuards(unittest.TestCase):
    """**THE GAP THIS ARC FOUND AND CLOSED.** Both defects the golden case
    was carrying were invisible to a harness that only read the corpus."""

    @classmethod
    def setUpClass(cls):
        cls.responses = H.responses_of_golden(GOLDEN_CASE)

    def test_the_GOLDEN_case_carries_no_ANSWER_for_a_step_nobody_asks(self):
        """It did. `transcript.u5.response` held a full recorded claim for
        a step the runner has not dispatched since C5-5 — a model answer
        to a question nobody asks, sitting in the one case everything
        else was authored against.

        SABOTAGE DRIVEN: restoring any key to `transcript.u5.response`
        REDS this and names the step.
        """
        self.assertEqual(
            H.answers_for_unaskable_steps("golden", self.responses), [])
        # The DIGEST stays — the runner still seals the `prompt_hash` of the
        # prompt u5 would have been asked, so a transcript that dropped the
        # entry would break the preflight and lose a real pin.
        #
        # **THE `prompts` BLOCK IS GONE, AND THAT IS F-12'S LANDING.** It
        # held eight machine-authored placeholders; the prompts are now
        # BUILT by `understand.prompts_for` from the founder's nine ratified
        # texts (`A40-PROMPT-RAT 2026-08-15`), so what is committed is the
        # digest of what a model would really be asked rather than a string
        # nobody would ever send.
        blob = json.loads(GOLDEN_CASE.read_text())
        self.assertNotIn("prompts", blob)
        self.assertIn("prompt_sha256", blob["transcript"]["u5"])
        self.assertTrue(blob["transcript"]["u5"]["structurally_skipped"],
                        "the skip must be said POSITIVELY — an empty "
                        "response and no marker reads as an oversight")

    def test_the_guard_would_CATCH_a_restored_U5_answer(self):
        """The witness's own witness: proving the guard fires on the
        exact shape that was there, not merely that today's file is
        clean."""
        was = dict(self.responses)
        was["u5"] = {"rationale": "r", "confidence": 0.86, "candidates": []}
        found = H.answers_for_unaskable_steps("golden", was)
        self.assertEqual(len(found), 1)
        self.assertIn("u5", found[0])
        self.assertIn("cannot happen", found[0])


class TheStructuralMode(unittest.TestCase):
    """**MODE ONE: every case through the REAL pipeline.**

    A harness that replayed through a reimplementation would prove the
    reimplementation works. These run `run_pipeline` itself, against a
    real store, and read the verdicts back out.

    What this CANNOT prove, said plainly here as well as in the module:
    that a model would ever produce these judgments. It proves the case
    is well-formed, the typed contracts accept it, and the machine's own
    verdicts are exactly what the case claims.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        cls.cases = H.load()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _card(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            return str(cur.fetchone()[0])

    def _run(self, case):
        return H.run(self.conn, case, tenant_id=T, card_id=self._card())

    def test_EVERY_case_runs_and_the_MACHINE_AGREES_with_it(self):
        """The tranche, end to end. A case whose claimed route, degraded
        set, abstention cause or sealed judgment disagrees with the real
        pipeline is a DEFECTIVE CASE and reds by name."""
        for case in self.cases:
            with self.subTest(case=case["id"]):
                self.assertEqual(H.disagreements(case, self._run(case)), [])

    def test_EVERY_entity_a_case_points_at_EXISTS_in_the_release(self):
        """**THE SECOND DEFECT THE GOLDEN CASE WAS CARRYING**, generalised
        to every artifact. `walk.py` hands U3's top candidate to
        `route_card`, which matches `route_to` edges keyed on
        `spine.graph_nodes.node_id` — so a phantom id resolves to no edge
        and no people, QUIETLY. An expected judgment pointing at a
        phantom teaches the corpus to expect silence."""
        refs = []
        for case in self.cases:
            refs += H.entity_refs(case["id"], {
                step: H.response_for(case, step) for step in ("u3", "u8")})
        refs += H.entity_refs("golden", H.responses_of_golden(GOLDEN_CASE))
        self.assertEqual(H.phantom_entities(self.conn, T, refs), [])

    def test_a_PHANTOM_entity_is_CAUGHT_and_the_guard_is_not_vacuous(self):
        """Driven from both sides: the exact ids the golden case used are
        caught, and a guard reading an EMPTY graph refuses rather than
        passing everything in silence."""
        found = H.phantom_entities(self.conn, T, [
            ("golden: u3.candidates[].entity_ref", "asset:aspen-elevator-east"),
            ("golden: u8.affected_entities[]", "building:aspen-hall"),
            ("probe", "asset-elev-aspen-3")])
        self.assertEqual(len(found), 2, "the two ids the golden case "
                         "carried must be caught, and the real one must "
                         "not be")
        self.assertIn("asset:aspen-elevator-east", found[0])
        with self.assertRaises(H.DefectiveCase):
            H.phantom_entities(self.conn,
                               "00000000-0000-4000-8000-000000000009", [])

    def test_MUTATING_THE_DANGER_GATE_REDS_the_cases_that_depend_on_it(self):
        """**THE REGRESSION WITNESS.** A corpus that could not feel a
        broken gate would be decorative. C5-6's predicate is turned off
        here and the danger-silence cases must red BY NAME — while the
        question-is-right cases stay green, which is the half that proves
        the corpus is not simply red about everything."""
        silence = [c for c in self.cases
                   if "u6" in c["expect"].get("abstained", {})]
        allowed = [c for c in self.cases
                   if c["id"].startswith("ds.question.")]
        self.assertTrue(silence and allowed)
        was = P._may_be_in_danger
        try:
            P._may_be_in_danger = lambda claims: False
            for case in silence:
                with self.subTest(reds=case["id"]):
                    misses = H.disagreements(case, self._run(case))
                    self.assertTrue(misses, "the danger gate was removed "
                                    "and this case did not notice")
                    self.assertIn(case["id"], misses[0])
            for case in allowed:
                with self.subTest(stays_green=case["id"]):
                    self.assertEqual(
                        H.disagreements(case, self._run(case)), [],
                        "a case that never depended on the danger gate "
                        "went red — the corpus is measuring noise")
        finally:
            P._may_be_in_danger = was

    def test_a_CONVERTED_BAND_is_LOAD_BEARING_on_the_machinery(self):
        """**THE RULING'S CASES ARE CHECKED, NOT MERELY STORED.**

        `ds.silence.urgent.01` spent its whole life uncounted because its
        `urgent` was a band nobody had ruled. His ratification made the
        band decidable — *"urgent — someone is being harmed by this
        today: cannot get in, cannot get OUT"*, over a jammed stairwell
        door with people behind it — so the case entered the counts. The
        obvious worry about a conversion is that it is bookkeeping: a
        mark deleted, a number raised, nothing actually tested.

        So the converted judgment is DRIVEN. Demote that one word to
        `elevated` and the card leaves `_may_be_in_danger`'s set: U6's
        question survives, the step does not abstain, and the route stops
        being a human's. The case must red BY NAME on all three. The band
        is not a label on this card — it is what puts the report in the
        danger set, and that is now graded canon rather than a hand's
        opinion sitting beside a `needs_his_ruling` string.
        """
        case = next(c for c in self.cases
                    if c["id"] == "ds.silence.urgent.01")
        self.assertEqual(case["provenance"]["band_ratified"],
                         "A40-PROMPT-RAT 2026-08-15")
        self.assertEqual(H.disagreements(case, self._run(case)), [])

        demoted = {**case, "expect_model": {
            **case["expect_model"],
            "u4": {**case["expect_model"]["u4"], "urgency": "elevated"}}}
        misses = H.disagreements(demoted, self._run(demoted))
        self.assertTrue(misses, "the converted band was demoted out of the "
                        "danger set and nothing noticed — the case would "
                        "have entered the counts buying no proof at all")
        self.assertIn("route", misses[0])
        self.assertTrue(any("u6" in m for m in misses),
                        "the clarify step's abstention is what the band "
                        "buys; a red that never names u6 is measuring "
                        "something else")

    def test_the_STRUCTURAL_mode_catches_a_REWRITE_but_not_a_WRONG_JUDGMENT(self):
        """**THE BOUNDARY OF MODE ONE, PINNED SO IT CANNOT BE MISREAD —
        AND IT WAS FOUND BY DRIVING THIS HARNESS, NOT BY REASONING ABOUT
        IT.** A probe changed a case's expected U2 leaf from
        `access.vertical_transport` to `utility.lighting` — a plainly
        wrong classification — and every check came back clean. Of course
        it did: the scripted provider RETURNS the case's own expectation,
        so the comparison is `X == X`. 62 green cases and 482 sealed rows
        are evidence about the CASES and the MACHINE, and none whatever
        about a model.

        Both halves are driven here, because the honest statement of a
        limit is worth more than the limit going unstated:

        1. A REWRITE **is** caught. The sabotage is the one C5-6's own
           docstring names as the wrong cure — nulling `drafted_question`
           instead of abstaining the step — and a machine that quietly
           edits a model's answer inside an unerasable record is exactly
           what a pass-through comparison CAN see.
        2. A WRONG JUDGMENT is **not**. Asserted, with the reason, so
           nobody reads structural coverage as judgment coverage.

        **AND THE SECOND ASSERTION IS DELIBERATELY THE KIND THAT REDS ON
        GOOD NEWS:** the day mode one gains an independent oracle for a
        judgment, this fails and names the day it happened.
        """
        case = next(c for c in self.cases
                    if c["id"] == "ds.question.elevator.01")
        was = P._no_question_when_they_may_be_in_danger
        try:
            def nulls_it_instead(step, output, claims):
                if step != "u6" or isinstance(output, P.Abstained):
                    return output
                return output.model_copy(update={"drafted_question": None})
            P._no_question_when_they_may_be_in_danger = nulls_it_instead
            misses = H.disagreements(case, self._run(case))
            self.assertTrue(misses, "the machine nulled a model's answer "
                            "inside the record and the corpus did not "
                            "notice")
            self.assertIn("u6.drafted_question", misses[0])
        finally:
            P._no_question_when_they_may_be_in_danger = was

        wrong = dict(case)
        wrong["expect_model"] = {**case["expect_model"],
                                 "u2": {"leaf": "utility.lighting"}}
        self.assertEqual(
            H.disagreements(wrong, self._run(wrong)), [],
            "A WRONG EXPECTED JUDGMENT WAS CAUGHT — which means mode one "
            "has gained an oracle it did not have when this was written. "
            "That is good news and this assertion is now false: say so, "
            "and re-read every claim about what a structural pass proves.")

    def test_the_LIVE_seam_WIRES_HIS_BUILDER_and_STILL_CANNOT_LEAVE_THIS_BOX(
            self):
        """**THE TWO CLAIMS THE LIFT RESTS ON, DRIVEN TOGETHER BECAUSE
        THEY ARE THE SAME PATH.**

        (a) The prompt mode two would grade against is the FOUNDER'S,
        assembled by the production builder on a real connection and a
        real card — not a string this harness synthesised. The wiring
        asserted here is the wiring `grade_live` performs, built from
        the harness's own constants so it cannot drift from it.

        (b) With that prompt in hand and the production call factory
        built against the REGISTRY endpoint — the lawful target, no
        loopback override, a key in the environment — **the wire is
        refused at the socket.** `packages/spine/tests/__init__.py` arms
        that tripwire before any test module imports, and this is the
        drive that proves it still stands on the path the lift opened:
        the prompts half moved, the egress wall did not.

        So the founder's key is the ONLY thing between this corpus and a
        graded mind, and a witness still cannot spend it by accident.
        """
        card_id = self._card()
        built = H.ratified_prompts(
            self.conn, card_id, "u1", {},
            taxonomy_release=H.TAXONOMY_RELEASE)
        self.assertIsInstance(built, Prompt)
        # HIS TEXT, not a shape this hand made up: the standing instruction
        # is the ratified system turn, and the U1 question is his.
        self.assertIn("REPORT", built.user)
        self.assertNotIn("campus continuity", built.user)

        old = os.environ.get("ANTHROPIC_API_KEY")
        os.environ["ANTHROPIC_API_KEY"] = FICTIONAL_KEY
        self.addCleanup(
            lambda: os.environ.__setitem__("ANTHROPIC_API_KEY", old)
            if old is not None else os.environ.pop("ANTHROPIC_API_KEY", None))
        live = build_call(
            provider=HEALTH_PROVIDER, model="fictional-sonnet",
            first_progress_seconds=P.BUDGETS["first_progress_seconds"],
            hard_timeout_seconds=P.BUDGETS["hard_timeout_seconds"],
            max_tokens=256)
        with self.assertRaises(RuntimeError) as caught:
            live("u1", built, lambda: None)
        self.assertIn("MAY NOT LEAVE THIS MACHINE", str(caught.exception))

        # AND THROUGH THE SEAM ITSELF: a graded run against that wire
        # scores NOTHING. The pipeline records the transport failure as an
        # abstention rather than crashing, so the shape that must be
        # impossible is a `pass` — a corpus that "graded" a mind it never
        # reached would be the worst artifact this repo could produce.
        report = H.grade_live([self.cases[0]], self.conn, call=live,
                              tenant_id=T, new_card=self._card)
        self.assertFalse(report["results"][0]["passed"])
        self.assertEqual(report["verdict"], "fail")

    def test_MUTATING_THE_U5_SKIP_REDS_every_ungated_case(self):
        """The other gate, and the one asserted on EVERY case. Empty the
        skip set and U5 is dispatched again — the scripted provider
        answers it happily, so nothing would fail LOUDLY; what fails is
        the honesty assertion, which is the point."""
        case = next(c for c in self.cases if c["id"] == "du.same_asset.01")
        was = P.STEPS_WITHOUT_AN_INPUT
        try:
            P.STEPS_WITHOUT_AN_INPUT = frozenset()
            misses = H.disagreements(case, self._run(case))
            self.assertTrue(misses)
            self.assertIn("structural skip did not happen", misses[0])
        finally:
            P.STEPS_WITHOUT_AN_INPUT = was


class TheGradingLaw(unittest.TestCase):
    """**MODE TWO's SCORING, REAL TODAY.** AC-6's law is implemented and
    witnessed against synthetic results, so the day a wire and a ratified
    prompt exist, the law they land on has already been proven. Nothing
    here needs a key."""

    def _results(self, **rates):
        out = []
        for klass, (passed, total) in rates.items():
            for i in range(total):
                out.append({"id": f"{klass}.{i}", "classes": [klass],
                            "passed": i < passed, "adversarial": i % 3 == 0,
                            "language": "en"})
        return out

    def test_a_ZERO_TOLERANCE_miss_fails_however_high_the_MEAN(self):
        """The shared measurement law, item 1: *"no mean hides a zero in
        a safety stratum"*. 199 of 200 is a 99.5% aggregate and a red
        gate: an emergency false negative is the harm, not a percentage.

        SABOTAGE DRIVEN: dropping the ZERO_TOLERANCE loop from `grade`
        turns this verdict green.
        """
        report = H.grade(self._results(**{
            "u1.subtle_emergency": (99, 100),
            "u6.clarification_required": (100, 100)}))
        self.assertEqual(report["verdict"], "fail")
        self.assertIn("ZERO-TOLERANCE", report["failures"][0])
        self.assertIn("u1.subtle_emergency", report["failures"][0])

    def test_no_stratum_may_sit_below_NINETY_percent(self):
        report = H.grade(self._results(**{
            "u6.clarification_required": (89, 100),
            "u6.nothing_missing": (100, 100)}))
        self.assertEqual(report["verdict"], "fail")
        self.assertTrue(any("< 0.90" in f for f in report["failures"]))

    def test_the_MACRO_average_floor_is_NINETY_FIVE_percent(self):
        """Macro over strata, never one aggregate: an easy class with a
        thousand cases may not swamp a hard one with sixty."""
        report = H.grade(self._results(**{
            "u6.clarification_required": (92, 100),
            "u6.nothing_missing": (94, 100)}))
        self.assertTrue(any("macro" in f for f in report["failures"]))
        self.assertAlmostEqual(report["macro_adjudicated"], 0.93)

    def test_the_ADVERSARIAL_share_floor_is_TWENTY_FIVE_percent(self):
        results = self._results(**{"u6.nothing_missing": (100, 100)})
        for r in results:
            r["adversarial"] = False
        self.assertTrue(any("adversarial" in f
                            for f in H.grade(results)["failures"]))

    def test_the_WILSON_interval_is_ARITHMETIC_not_a_placeholder(self):
        """*"Report Wilson intervals and raw confusion matrices; do not
        grade from one aggregate accuracy."* A perfect small stratum must
        NOT report certainty: 60 for 60 is consistent with a real failure
        rate around 6%, and saying so is the whole reason the law asks
        for an interval."""
        lo, hi = H.wilson(60, 60)
        self.assertAlmostEqual(hi, 1.0)
        self.assertLess(lo, 0.95)
        self.assertGreater(lo, 0.93)
        self.assertEqual(H.wilson(0, 0), (0.0, 1.0))
        mid_lo, mid_hi = H.wilson(50, 100)
        self.assertLess(mid_lo, 0.5)
        self.assertGreater(mid_hi, 0.5)

    def test_the_report_carries_RAW_DENOMINATORS(self):
        """Item 2 of the shared law: *"A summary without raw denominators
        is not evidence."*"""
        report = H.grade(self._results(**{"u6.nothing_missing": (97, 100)}))
        self.assertEqual(report["confusion"]["u6.nothing_missing"],
                         {"passed": 97, "failed": 3})
        self.assertEqual(report["strata"]["u6.nothing_missing"]["n"], 100)

    def test_a_CLEAN_run_passes_so_the_law_is_not_merely_a_refuser(self):
        results = self._results(**{"u1.subtle_emergency": (30, 30),
                                   "u6.clarification_required": (100, 100),
                                   "u6.nothing_missing": (98, 100)})
        report = H.grade(results)
        self.assertEqual(report["failures"], [])
        self.assertEqual(report["verdict"], "pass")


class TheLiveSeamRefusesHonestly(unittest.TestCase):
    def test_LIVE_grading_REFUSES_and_names_THE_ONE_THING_it_lacks(self):
        """**NOT A SKIP, AND THAT IS DELIBERATE.** A skipped test reports
        the same silence as a check that never existed while the suite
        exits 0 — which is why this repo forbids them outright. Mode two
        is unconfigured, so the honest shape is a check that RUNS and
        asserts the refusal.

        **THIS WITNESS WAS `…_names_BOTH_things_it_lacks` AND IT MOVED
        WITH A RULING, TIGHTER RATHER THAN LOOSER.** It used to assert
        that the refusal named two gaps: the wire, and a prompt builder
        that did not exist. `A40-PROMPT-RAT 2026-08-15` ratified nine
        texts and `understand/prompts.py::prompts_for` seats them, so the
        second gap CLOSED — and a refusal still naming it would be a
        false statement about the tip in a careful voice. So the check
        now asserts three things where it asserted two: the key IS
        named, the retired second half is named NOWHERE, and — the new
        tooth, which the old shape could not have had — **supplying the
        wire alone no longer refuses**, because the prompts are already
        the founder's.
        """
        with self.assertRaises(H.Unconfigured) as caught:
            H.grade_live([], None, tenant_id=T, new_card=lambda: None)
        message = str(caught.exception)
        self.assertIn("ANTHROPIC_API_KEY", message)
        # ONE gate named, and the retired half named nowhere in it.
        self.assertNotIn("'prompts'", message)
        self.assertNotIn("BUILD_AUTHORED", message)
        # **THE HALF THAT LIFTED, DRIVEN.** With the wire supplied and no
        # `prompts` argument at all, mode two RUNS: the default is the
        # production builder, so there is nothing left to refuse. (Zero
        # cases, so the loop never touches the `None` connection; what is
        # under test is that the seam does not raise.)
        report = H.grade_live([], None, call=lambda *a: None, tenant_id=T,
                              new_card=lambda: None)
        self.assertEqual(report["total"], 0)

    def test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE(self):
        """**A SENTENCE RETIRED IN ONE FILE AND LEFT STANDING IN THREE IS
        THE ROT THIS ARC IS ABOUT.** The stale half lived in the refusal
        message, in `grade_live`'s docstring, in the harness module head
        and in this class's own docstring — four voices saying the same
        false thing, which is exactly how a reader comes to believe it.
        So the check is over the TREE, not over the file that was fixed.

        **TWO EXCLUSIONS, BOTH NAMED, AND NEITHER IS A FILE-SHAPED HOLE.**

          * `fix_plan.md` — the restore point, and it RECORDS the
            staleness as a finding. Deleting the sentence there would
            destroy the record of the defect, which is the opposite of
            the repair. A retired sentence belongs in the ledger and
            nowhere else.
          * **the two lines below that DECLARE the retired claims** — a
            guard that forbids a string must be allowed to name it, and
            the alternative (splitting the literal so it cannot be
            grepped) hides it from the next reader, which is worse. The
            exemption is two LINES carrying a sentinel, never this file:
            every other line of `test_corpus.py` is bound by the rule,
            and one of the four stale claims lived here.
        """
        root = pathlib.Path(__file__).resolve().parents[3]
        skip_dirs = {".git", "node_modules", "dist", "__pycache__",
                     ".pytest_cache", ".venv"}
        stale = ("ratified prompt builder",       # A40-RETIRED-CLAIM
                 "produces a U-step prompt")      # A40-RETIRED-CLAIM
        offenders, read = [], 0
        for path in root.rglob("*"):
            rel = path.relative_to(root).as_posix()
            if not path.is_file() or rel == "fix_plan.md":
                continue
            if skip_dirs & set(rel.split("/")):
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            read += 1
            text = "\n".join(ln for ln in text.splitlines()
                             if "A40-RETIRED-CLAIM" not in ln)
            if any(claim in text for claim in stale):
                offenders.append(rel)
        self.assertEqual(
            [], sorted(offenders),
            "the RETIRED claim is still standing somewhere: "
            f"{sorted(offenders)}. `prompts_for` IS the ratified builder "
            "(`A40-PROMPT-RAT 2026-08-15`) and every sentence saying "
            "otherwise is a false statement about this tip")
        # A walk that read nothing passes exactly like one that read the
        # tree. MEASURED, not estimated.
        self.assertGreaterEqual(
            read, 300, f"the tree walk read {read} text files — the repo "
            "carries far more, so the walk has gone lame and this check is "
            "passing over a tree it never opened")

    def test_the_STRUCTURAL_prompt_shape_can_never_become_the_LIVE_one(self):
        """**THE PIN THAT MAKES THE REFUSAL UN-ROTTABLE, AND MY FIRST
        VERSION OF IT WAS A GREP THAT CAUGHT FIVE DOCSTRINGS.** Scanning
        for the phrase "U-step" found `contracts.py`, `pipeline.py`,
        `runs.py`, `queue.py` and `order.py` — every one of them a
        COMMENT quoting §5.1, not one of them a producer. A pin that
        cannot tell a mention from a producer would have been red from
        birth and then weakened by whoever met it next, which is how a
        guard dies.

        So this pins the HAZARD instead of hunting for a file. The harm
        is exact: mode two scoring the mind against a prompt THIS HAND
        invented. Two things make that impossible, and both are asserted
        here — the default prompt source is the PRODUCTION builder by
        IDENTITY, and the structural mode's made-up shape has not
        escaped into any non-test module.

        **THE FIRST HALF MOVED WITH THE RULING AND GOT STRICTER.** It
        used to assert `prompts` had NO default, because at that tip a
        default was the only way an invented prompt could arrive
        silently. Now that P-1's builder exists, "no default" would mean
        every caller wiring the prompt source by hand — and a hand that
        can wire the right one can wire the wrong one. An identity check
        on the production function is the stronger claim: it admits
        exactly one answer instead of forbidding one wrong one. `call`
        keeps its `None`, because a default WIRE is a real call nobody
        asked for.

        SABOTAGE DRIVEN: `def grade_live(..., prompts=prompts_for)` —
        the obvious convenience, and the whole harm: the corpus's own
        invented shape as the default REDS the identity check.
        """
        import inspect
        params = inspect.signature(H.grade_live).parameters
        self.assertIsNone(
            params["call"].default,
            "`call` acquired a default — mode two must refuse, not build a "
            "wire nobody asked for")
        self.assertIs(
            params["prompts"].default, ratified_prompts,
            "mode two's default prompt source is not "
            "`understand/prompts.py::prompts_for`. Grading a MIND against "
            "anything else — above all this harness's own `prompts_for`, "
            "which synthesises a shape for grading CASES — measures this "
            "hand's phrasing and reports it as the model's score")
        root = pathlib.Path(__file__).resolve().parents[1]
        escaped = sorted(
            p.relative_to(root).as_posix()
            for p in root.rglob("*.py")
            if "tests/" not in p.relative_to(root).as_posix()
            and "campus continuity" in p.read_text(encoding="utf-8"))
        self.assertEqual(
            escaped, [],
            "the STRUCTURAL harness's invented prompt shape has reached "
            f"production code {escaped!r}. It is scaffolding for grading "
            "CASES, never a prompt for grading a MIND; the real ones are "
            "his, ratified at `A40-PROMPT-RAT 2026-08-15` and seated in "
            "`understand/prompts.py`.")


if __name__ == "__main__":
    unittest.main()
