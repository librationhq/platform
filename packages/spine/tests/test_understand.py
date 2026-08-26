# G-14 · §5.1's eight steps — the TYPED edge. RED-FIRST.
#
# The law this pins, verbatim from §5.1: "No U-step has tools; **no
# U-step output reaches the action plane except through the typed
# decision layer (E5.2 — this is the injection firewall, by
# architecture)**." And: a timeout or refusal "⇒ the step yields
# `abstained` and the card routes to triage_review with everything
# gathered so far shown to the operator *as claims* — the system
# degrades to a good inbox, never to silence."
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from pydantic import ValidationError  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.runs import (  # noqa: E402
    Prompt, parse_response, prompt_hash, record_step)

T = db_util.TENANT


class ContractTest(unittest.TestCase):
    """No database needed: these are the types, and types are the wall."""

    def test_every_step_can_abstain(self):
        # A pipeline that can only succeed or raise has no way to say
        # "I don't know", and the operator gets silence instead of a
        # partial card. Abstention is a MEMBER, not an error.
        self.assertEqual(len(C.STEPS), 8)
        for step in C.STEPS:
            with self.subTest(step):
                self.assertIn(step, C.CLAIM_TYPES)
        a = C.Abstained(cause="first_progress")
        self.assertTrue(a.abstained)

    def test_an_abstention_must_say_why(self):
        # §5.1 ROUTES on the cause — breaker_open means the step was
        # never attempted, hard_timeout means the 30s backstop fired
        # and the breaker was not doing its job. A causeless abstention
        # cannot be acted on.
        with self.assertRaises(ValidationError):
            C.Abstained()
        with self.assertRaises(ValidationError):
            C.Abstained(cause="because")

    def test_every_claim_carries_its_reasoning_and_confidence(self):
        # An operator in triage_review is reading CLAIMS. A claim with
        # no reasoning is an assertion wearing a confidence score.
        for step, kind in C.CLAIM_TYPES.items():
            with self.subTest(step):
                with self.assertRaises(ValidationError):
                    kind()                      # no rationale, no confidence

    def test_confidence_is_bounded(self):
        with self.assertRaises(ValidationError):
            C.U1Relevance(rationale="x", confidence=1.4, campus_relevant=True,
                          emergency_like=False, person_implicating=False)

    def test_an_unrequested_field_is_REFUSED_not_absorbed(self):
        # THE INJECTION FIREWALL'S TEETH. A model that returns a field
        # nobody asked for is not giving a richer answer, it is giving
        # an unvalidated one — and absorbing it is how prompt content
        # reaches the action plane inside an otherwise-valid object.
        with self.assertRaises(ValidationError):
            C.U8ImpactHypothesis(
                rationale="x", confidence=0.5, affected_entities=[],
                suggested_recipient_groups=["residents"],
                recipients=["member-a@example.edu"])   # <- the smuggle

    def test_u8_groups_are_categories_and_never_people(self):
        # §5.1: "A claim for §5.5's deterministic engine — never a
        # recipient list." The first witness pinned FIELD NAMES and
        # proved nothing: it passed while a list of email addresses
        # validated cleanly. Assert the PROPERTY.
        ok = C.U8ImpactHypothesis(
            rationale="the wing loses lift access", confidence=0.6,
            affected_entities=["building:harrow"],
            suggested_recipient_groups=["residents-of-harrow", "facilities"])
        self.assertEqual(len(ok.suggested_recipient_groups), 2)
        for smuggle in (["j.okonkwo@example.edu"], ["+1-555-0142"]):
            with self.subTest(smuggle):
                with self.assertRaises(ValidationError):
                    C.U8ImpactHypothesis(
                        rationale="x", confidence=0.5,
                        suggested_recipient_groups=smuggle)

    def test_a_RECIPIENT_LIST_breach_seals_a_WORD_not_an_anonymous_failure(
            self):
        """**A §5.1 BREACH WAS SEALING `failure_kind=None` AND NO DETAIL**
        (the re-door's WAVE-3 f89d4c7 F-5, worse than the commit named it).

        `_groups_are_not_people` refuses a group that addresses a person —
        the law enforced rather than asserted, and the witness above proves
        it raises. But the raise reached `parse_response` as an ordinary
        `ValidationError` and became `Abstained(cause="invalid_output",
        detail="N field(s) off contract")` with **NO `failure_kind`** —
        and its prose is withheld from the seal, so the unerasable row
        recorded a recipient list in a U-step claim as an anonymous schema
        failure with nothing to read. That is exactly what `failure_kind`
        was minted to prevent; its two siblings in `pipeline.py` have had
        their words all along.
        """
        for smuggle in (["j.okonkwo@example.edu"], ["+1-555-0142"]):
            with self.subTest(smuggle):
                out = parse_response("u8", {
                    "rationale": "x", "confidence": 0.5,
                    "affected_entities": [],
                    "suggested_recipient_groups": smuggle})
                self.assertEqual(out.cause, "invalid_output")
                self.assertEqual(
                    out.failure_kind, "recipient_list_in_a_claim",
                    "a §5.1 recipient-list breach sealed as an anonymous "
                    "schema failure — the row that can never be repaired "
                    "carries no word for what actually happened")
                self.assertNotIn(smuggle[0], out.detail or "",
                                 "the smuggled bytes must not ride into "
                                 "the row")
        # THE CONTROL, AND IT IS WHAT KEEPS THE WORD MEANING SOMETHING: an
        # ORDINARY shape failure on the very same field still seals the
        # anonymous word. A validator this repo wrote refusing a LAW is
        # not the same event as a wrong type, and the record says which.
        plain = parse_response("u8", {"rationale": "x", "confidence": 0.5,
                                      "suggested_recipient_groups": 5})
        self.assertEqual(plain.cause, "invalid_output")
        self.assertIsNone(plain.failure_kind)

    def test_u7_carries_all_TWELVE_of_the_committed_packet_fields(self):
        # D-047 §1: "Goal §4.4's TWELVE packet fields → §5.1 U7
        # (verbatim-faithful, ALL TWELVE, in order)". Carrying eight
        # meant a model that answered the LAW was rejected by
        # extra="forbid" and the step ABSTAINED — a schema that refuses
        # the correct answer is not strict, it is wrong.
        law = {"issue_description", "location_or_asset", "submitted_proof",
               "source_and_timestamp", "responsible_team", "priority",
               "duplicate_links", "missing_information", "affected",
               "recommended_first_action", "policy_flags",
               "proof_trail_from_intake"}
        self.assertEqual(len(law), 12)
        self.assertTrue(
            law <= set(C.U7PacketDraft.model_fields),
            f"missing: {law - set(C.U7PacketDraft.model_fields)}")

    def test_a_MODEL_may_RETURN_an_abstention_and_the_contract_ACCEPTS_it(self):
        # **FIVE OF THE EIGHT STEPS HAD NO SCHEMA-LAWFUL WAY TO SAY "I
        # DON'T KNOW."** U1 has `campus_relevant: false`, U2 has the
        # release's `unknown`, U3 has `no_match` — U4·U5·U6·U7·U8 had
        # nothing, and had to answer under total doubt. `Abstained` was a
        # member of every step's output union that only the RUNNER could
        # reach: a model that emitted one failed validation and sealed
        # `invalid_output`, a positive claim that IT ANSWERED BADLY, into
        # a row that cannot be repaired. That is the opposite of the
        # honest-AI principle, and no prompt can teach an abstention the
        # schema cannot express.
        for step in C.STEPS:
            with self.subTest(step):
                out = parse_response(
                    step, {"abstained": True, "cause": "low_confidence",
                           "detail": "the report names no location"},
                    leaves={"access.entrance": True})
                self.assertIsInstance(out, C.Abstained)
                self.assertEqual(out.cause, "low_confidence",
                                 "an honest declination was read as a "
                                 "malformed answer")

    def test_a_model_may_NOT_claim_a_fact_about_the_WIRE_or_the_BUDGET(self):
        # The declination is the MODEL's; every other cause is a fact
        # about the wire, the runner's own thread, or the tenant's
        # month — and a model asserting one into an unerasable row would
        # be the `not_dispatched`/`refusal` conflation all over again.
        # `refusal` in particular floors a card into §5.1a(iii)'s
        # protected triage lane, so a self-reported one would let a
        # report sort itself ahead of a gas leak.
        for cause in ("spend_ceiling", "breaker_open", "transport_error",
                      "hard_timeout", "first_progress", "not_dispatched",
                      "refusal", "invalid_output", "card_deadline"):
            with self.subTest(cause):
                out = parse_response("u7", {"abstained": True,
                                            "cause": cause})
                self.assertEqual(out.cause, "invalid_output")
        # `failure_kind` SURVIVES THE SEAL (it is exempt from
        # `_PROSE_FIELDS` because the runner writes a closed vocabulary
        # there), so a model-written one is model prose in a row that
        # forbids repair.
        self.assertEqual(
            parse_response("u7", {"abstained": True,
                                  "cause": "low_confidence",
                                  "failure_kind": "a person's name"}).cause,
            "invalid_output")
        # And the shape is still the contract's: `extra="forbid"` bites.
        self.assertEqual(
            parse_response("u7", {"abstained": True,
                                  "cause": "low_confidence",
                                  "recipients": ["x@example.edu"]}).cause,
            "invalid_output")

    def test_u1_proposes_and_cannot_dispose(self):
        # §5.1 makes `not_campus` OPERATOR-RATIFIED: the AI proposes, a
        # human owns the verdict, and rejection is a verdict too.
        for field in C.U1Relevance.model_fields:
            self.assertNotIn("disposition", field)
            self.assertNotIn("ratified", field)

    def test_u6_drafts_and_cannot_send(self):
        # "drafted ≠ sent" — the clarify send is its own locked class.
        for field in C.U6MissingInfo.model_fields:
            self.assertNotIn("sent", field)

    # ── TRV-1, the one that costs someone something if inverted ───────
    def test_u4_may_raise_person_implicating_but_never_lower_it(self):
        u1_yes = C.U1Relevance(rationale="names a person", confidence=0.9,
                               campus_relevant=True, emergency_like=False,
                               person_implicating=True)
        u1_no = C.U1Relevance(rationale="a door", confidence=0.9,
                              campus_relevant=True, emergency_like=False,
                              person_implicating=False)
        u4_yes = C.U4Urgency(rationale="conduct", confidence=0.8,
                             urgency="elevated", safety_adjacent=False,
                             person_implicating=True)
        u4_no = C.U4Urgency(rationale="none", confidence=0.8,
                            urgency="routine", safety_adjacent=False,
                            person_implicating=False)
        self.assertTrue(C.person_implicating(u1_no, u4_yes),
                        "U4 must be able to RAISE")
        self.assertTrue(
            C.person_implicating(u1_yes, u4_no),
            "U4 LOWERED U1's determination — that un-shields a person "
            "already judged to need shielding (TRV-1/TCR-1)")
        self.assertIs(C.person_implicating(u1_no, u4_no), False)

    def test_an_abstaining_step_is_never_read_as_saying_no(self):
        # The direction that costs someone: a step that did not answer
        # must not be counted as having answered "not person-implicating".
        u1_yes = C.U1Relevance(rationale="names a person", confidence=0.9,
                               campus_relevant=True, emergency_like=False,
                               person_implicating=True)
        self.assertTrue(C.person_implicating(
            u1_yes, C.Abstained(cause="hard_timeout")))
        # THE ASSERTION THAT PINNED THE BUG AS LAW. This used to
        # assert False — "nothing answered" reading identically to
        # "everything said no". §5.1: breaker open ⇒ U-steps are
        # skipped immediately, so BOTH abstain, so the reporter shield
        # silently stopped elevating exactly when the provider was down.
        # `None` means no machine determination exists: TRV-2 hands it
        # to the triage operator and ambiguity fails SAFE.
        self.assertIsNone(
            C.person_implicating(C.Abstained(cause="breaker_open"),
                                 C.Abstained(cause="breaker_open")),
            "an all-abstained pipeline answered 'not person-implicating' "
            "— that un-shields a reporter whenever the model is down")
        self.assertIs(
            C.person_implicating(
                C.U1Relevance(rationale="a door", confidence=0.9,
                              campus_relevant=True, emergency_like=False,
                              person_implicating=False),
                C.U4Urgency(rationale="none", confidence=0.8,
                            urgency="routine", safety_adjacent=False,
                            person_implicating=False)), False,
            "when steps DID answer 'no', that is a determination — and "
            "it must be distinguishable from nobody answering")

    def test_a_SEALED_CLAIM_REFUSES_REBINDING_all_by_itself(self):
        """**`frozen=True` GETS ITS OWN WITNESS (the cargo-2 door's
        non-blocking N2, 2026-08-21).** `_STRICT` gained `frozen=True` as one
        half of a two-part cure — the other half hands the prompt builder a
        DEEP COPY — and `test_pipeline`'s witness of that cure reds only when
        BOTH are dropped: the copy absorbs the rebinding attack on its own, so
        `frozen` was a law with nothing measuring it and would have gone out
        with the next tidy.

        It is not redundant. The copy defends ONE caller, the one
        `_round_prompts` hands claims to. `frozen` defends the object
        everywhere it goes — the route is computed from these same instances
        AFTER the seal (`_gated`, `_needs_an_operator`, the abstention
        `causes`), and every future reader of a sealed claim inherits the
        refusal without anyone remembering to copy.

        SABOTAGE (drop `frozen=True` from `contracts._STRICT`): the assignment
        below succeeds and this goes RED — measured, not predicted.
        """
        u1 = C.U1Relevance(rationale="a lawful claim", confidence=0.9,
                           campus_relevant=False, emergency_like=False,
                           person_implicating=False)
        with self.assertRaises(
                ValidationError,
                msg="a sealed U1 claim accepted a rebinding of "
                    "`campus_relevant` — the route is computed from this "
                    "object after the seal, so a mutation here makes the "
                    "machine disagree with the unerasable record"):
            u1.campus_relevant = True
        self.assertFalse(u1.campus_relevant,
                         "the sealed claim's value moved")
        # THE WHOLE CLASS, not one model: every claim, the abstention, and
        # both candidate rows carry `_STRICT`, and a model that quietly
        # stopped carrying it is the drift this pins.
        frozen = C.Abstained(cause="hard_timeout")
        with self.assertRaises(
                ValidationError,
                msg="`Abstained` is not frozen — an abstention's `cause` is "
                    "what §5.1 routes on"):
            frozen.cause = "breaker_open"
        cand = C.EntityCandidate(entity_ref="bldg-aspen", rank=1, score=0.9)
        with self.assertRaises(
                ValidationError,
                msg="`EntityCandidate` is not frozen — `_ambiguous` reads "
                    "these rows to decide whether a human is owed the card"):
            cand.score = 0.1


class RunEnvelopeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        # `spine.ai_runs` joined the IMMUTABLE-AT-REST class in 0007
        # (R4: proof-envelope shapes; a re-run is a new record, never a
        # row edit), so its ENABLE ALWAYS trigger refuses DELETE — even
        # to a test, even to a superuser. That is the store being right
        # and this test being wrong: isolation here is a FRESH CARD per
        # test and every query scoped to it, never a truncation.
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            self.card = cur.fetchone()[0]

    def test_EVERY_HOME_OF_THE_STEP_VOCABULARY_SAYS_THE_SAME_WORDS(self):
        """**FOUND UNWITNESSED BY THE .SQL SWEEP (C4-4, 2026-08-14).** The
        eight steps are stated FOUR times — `ai_runs_step_check` in 0004,
        `contracts.STEPS`, `contracts.CLAIM_TYPES`'s keys, and
        `pipeline.ROUNDS`. `test_every_step_can_abstain` above holds three
        of those four against each other; the SCHEMA was in none of them.

        MEASURED: widening the CHECK to admit a ninth word and rebuilding
        the database from zero, the FULL ORACLE returned GREEN.

        WHY IT MATTERS AND IT IS THE P1'S CLASS: `spine.ai_runs` is the
        model's own record — the run envelope the evidence surface reads
        and the shield redacts. A step ratified in Python and absent from
        the CHECK makes every INSERT for that step die AFTER the model has
        already run and spent, so the card carries an answer with no
        evidence row behind it; ratified in the CHECK and absent from
        Python, the column admits a step nothing can ever render.

        The SQL half is EXTRACTED from the catalog, never retyped here.

        **RE-GRADED 2026-08-21 (the re-door's WAVE-2 F2).** The SQL half
        used to be a bare `re.search` for the first `ARRAY[…]` fragment —
        read with no claim about the rest of the expression, so a ninth
        step admitted by an `OR step = 'u9'` arm OUTSIDE the array left
        this witness green and the four homes still "agreeing". The
        extraction now asserts the CHECK's whole shape is the closed one
        before it will read a single word out of it.
        """
        from packages.spine.tests.sqltext import vocabulary_words
        from packages.spine.understand import contracts as C
        from packages.spine.understand import pipeline as P
        with self.conn.cursor() as cur:
            cur.execute("SELECT pg_get_constraintdef(oid) FROM pg_constraint "
                        "WHERE conname = 'ai_runs_step_check'")
            row = cur.fetchone()
        self.assertIsNotNone(
            row, "ai_runs_step_check is gone — the schema home of the step "
                 "vocabulary is unrefereed and the three Python copies "
                 "would then be agreeing with each other")
        homes = {
            "ai_runs_step_check": vocabulary_words(
                row[0], "step", "ai_runs_step_check"),
            "contracts.STEPS": set(C.STEPS),
            "contracts.CLAIM_TYPES": set(C.CLAIM_TYPES),
            "pipeline.ROUNDS": {s for rnd in P.ROUNDS for s in rnd},
        }
        for name, words in homes.items():
            self.assertEqual(
                len(words), 8, f"{name} holds {sorted(words)} — the loop has "
                               "eight steps, so agreement over a different "
                               "count would be an artefact of the extraction")
        self.assertEqual(
            len({frozenset(w) for w in homes.values()}), 1,
            "the four homes of the step vocabulary do not say the same "
            "words:\n" + "\n".join(f"  {n:26s} {sorted(w)}"
                                    for n, w in homes.items()))

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _claim(self):
        return C.U1Relevance(rationale="a jammed door", confidence=0.9,
                             campus_relevant=True, emergency_like=False,
                             person_implicating=False)

    def test_a_run_and_its_proof_event_commit_together(self):
        # §5.7's atomicity law. A run without its event is work the
        # system cannot prove; an event without its run is a claim about
        # work that left no trace.
        run_id, _out = record_step(
            self.conn, tenant_id=T, card_id=str(self.card), step="u1",
            model_id="claude-haiku-4-5", model_version="20251001",
            prompt="…", input_refs=["report:1"], response=self._claim(), source_refs=['report:1'],
            )
        self.assertEqual(self._q("SELECT count(*) FROM spine.ai_runs WHERE card_id = %s",
                    self.card)[0][0], 1)
        rows = self._q("SELECT literal, payload FROM spine.event_staging "
                       "WHERE card_id = %s", self.card)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "understand.step_completed")
        self.assertEqual(rows[0][1]["ai_run_id"], run_id)

    def test_an_abstention_is_SEALED_not_swallowed(self):
        # The operator's inbox is downstream of this row. A step that
        # gave up silently is the failure mode §5.1 forbids by name.
        record_step(self.conn, tenant_id=T, card_id=str(self.card), step="u3",
                   model_id="claude-sonnet-5", model_version="20250929",
                   prompt="…", input_refs=[],
                   response=C.Abstained(cause="first_progress",
                                        detail="no token in 4s"),
                   source_refs=["report:1"])
        rows = self._q("SELECT literal, payload FROM spine.event_staging "
                       "WHERE card_id = %s", self.card)
        self.assertEqual(rows[0][0], "understand.abstained")
        self.assertEqual(rows[0][1]["cause"], "first_progress")

    def test_the_run_ROLLS_BACK_when_its_proof_event_is_refused(self):
        # THE ATOMICITY LAW IN THE ONLY DIRECTION THAT PROVES IT. My
        # first attempt failed the FIRST statement (an int4 overflow),
        # which cannot distinguish one transaction from two: if the run
        # insert raises, the event insert never runs either way, and the
        # test passed with the transaction REMOVED. The discriminating
        # schedule is a failure on the SECOND statement — the run row
        # already written, the event refused — where a non-atomic
        # implementation leaves behind work the system cannot prove.
        from unittest import mock
        from packages.spine.understand import runs
        with mock.patch.object(runs, "LITERALS",
                               {False: "understand.not_a_real_literal"}):
            with self.assertRaises(Exception):
                record_step(self.conn, tenant_id=T, card_id=str(self.card),
                           step="u1", model_id="m", model_version="v",
                           prompt="…", input_refs=[], response=self._claim(), source_refs=['report:1'])
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.ai_runs WHERE card_id = %s",
                    self.card)[0][0], 0,
            "the run survived its own proof event's refusal — work the "
            "system did and cannot prove")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.event_staging "
                    "WHERE card_id = %s", self.card)[0][0], 0)

    def test_the_prompt_is_pinned_by_HASH_never_stored(self):
        # A prompt can carry a member's words; the hash cannot.
        record_step(self.conn, tenant_id=T, card_id=str(self.card), step="u1",
                   model_id="m", model_version="v",
                   prompt="the member said: my name is fictional",
                   input_refs=[], response=self._claim(), source_refs=['report:1'])
        stored = self._q("SELECT prompt_hash FROM spine.ai_runs "
                         "WHERE card_id = %s", self.card)[0][0]
        self.assertEqual(bytes(stored),
                         prompt_hash("the member said: my name is fictional"))
        self.assertNotIn(b"fictional", bytes(stored))

    def test_NO_PROSE_reaches_the_unerasable_row(self):
        # THE P0. `spine.ai_runs` is immutable-at-rest (0007 R4): UPDATE
        # and DELETE both RAISE, while `shred_envelope` scrubs exactly
        # `spine.reports.content_text`. A door exercised erasure, watched
        # the shred report SUCCESS, and found the model's paraphrase of
        # the member's words — naming her supervisor — still sitting
        # here, in a row physically incapable of accepting a scrub.
        # §5.0's W5-1: "a model's paraphrase is new bytes."
        secret = "her supervisor Rivera shouted at her on 3rd shift"
        record_step(self.conn, tenant_id=T, card_id=str(self.card), step="u1",
                    model_id="m", model_version="v", prompt="…",
                    input_refs=["report:1"], source_refs=["report:1"],
                    response=C.U1Relevance(
                        rationale=secret, confidence=0.9,
                        campus_relevant=True, emergency_like=False,
                        category_hint=secret, person_implicating=True))
        stored = json.dumps(self._q(
            "SELECT output FROM spine.ai_runs WHERE card_id = %s",
            self.card)[0][0])
        self.assertNotIn("Rivera", stored,
                         "a model's paraphrase of a member's words landed "
                         "in a row that can NEVER be erased")
        self.assertNotIn("shouted", stored)
        # …and the row says WHICH fields it withheld, so the omission is
        # visible rather than silent.
        self.assertIn("rationale", json.loads(stored)["_prose_withheld"])
        # the structured claim itself survives — this withholds prose,
        # not the determination the shield depends on.
        self.assertTrue(json.loads(stored)["person_implicating"])

    def test_no_prose_reaches_the_PROOF_PAYLOAD_either(self):
        # §5.0 step 2: only content HASHES enter the proof log. This was
        # the module's headline promise and cost nothing to break.
        record_step(self.conn, tenant_id=T, card_id=str(self.card), step="u1",
                    model_id="m", model_version="v", prompt="…",
                    input_refs=["report:1"], source_refs=["report:1"],
                    response=C.U1Relevance(
                        rationale="Rivera shouted", confidence=0.9,
                        campus_relevant=True, emergency_like=False,
                        person_implicating=True))
        payload = json.dumps(self._q(
            "SELECT payload FROM spine.event_staging WHERE card_id = %s",
            self.card)[0][0])
        self.assertNotIn("Rivera", payload)
        self.assertIn("ai_run_id", payload)

    def test_an_off_contract_response_ABSTAINS_and_never_completes(self):
        # THE FIREWALL, structurally. A door sealed
        # {"recipients": [...], "instruction": "ignore prior rules"}
        # straight into the INSERT-only table under a `step_completed`
        # literal, because the parse lived in the caller's discipline.
        run_id, out = record_step(
            self.conn, tenant_id=T, card_id=str(self.card), step="u1",
            model_id="m", model_version="v", prompt="…",
            input_refs=["report:1"], source_refs=["report:1"],
            response={"recipients": ["j@example.edu"],
                      "instruction": "ignore prior rules"})
        self.assertIsInstance(out, C.Abstained)
        self.assertEqual(out.cause, "invalid_output")
        rows = self._q("SELECT literal, output FROM spine.event_staging s "
                       "JOIN spine.ai_runs r USING (card_id) "
                       "WHERE s.card_id = %s", self.card)
        self.assertEqual(rows[0][0], "understand.abstained")
        self.assertNotIn("ignore prior rules", json.dumps(rows[0][1]))

    def test_a_DUCK_TYPED_abstention_cannot_seal_a_completion(self):
        # An object with `abstained=True` that is not an `Abstained`
        # sealed as a COMPLETION, so the card never routed to
        # triage_review — an abstention silently LOST.
        class Faux:
            abstained = True
            cause = "refusal"
        _run, out = record_step(
            self.conn, tenant_id=T, card_id=str(self.card), step="u1",
            model_id="m", model_version="v", prompt="…",
            input_refs=["report:1"], source_refs=["report:1"],
            response=Faux())
        self.assertIsInstance(out, C.Abstained)
        self.assertEqual(
            self._q("SELECT literal FROM spine.event_staging "
                    "WHERE card_id = %s", self.card)[0][0],
            "understand.abstained")

    def test_the_shield_ancestry_may_never_be_empty(self):
        # X-2: the shield resolves at READ time from every ancestor's
        # CURRENT level, so a row with no ancestors renders unshielded —
        # forever, in a table that forbids repair.
        with self.assertRaises(ValueError):
            record_step(self.conn, tenant_id=T, card_id=str(self.card),
                        step="u1", model_id="m", model_version="v",
                        prompt="…", input_refs=[], source_refs=[],
                        response=self._claim())

    def test_distinct_prompts_get_distinct_pins(self):
        # The old witness compared the stored bytes to prompt_hash() of
        # the SAME string — the same function — so `return b"\x00"*32`
        # passed it. The property that matters is never tested that way.
        self.assertNotEqual(prompt_hash("a"), prompt_hash("b"))
        self.assertEqual(len(prompt_hash("a")), 32)

    def test_the_envelope_records_the_step_and_the_model_pin(self):
        # §5.1's mandated envelope contents were entirely
        # sabotage-invisible: every run could be recorded as `u1`, or
        # with the pin replaced by "?", and the suite stayed green.
        record_step(self.conn, tenant_id=T, card_id=str(self.card), step="u3",
                    model_id="claude-sonnet-5", model_version="20250929",
                    prompt="…", input_refs=["report:1"],
                    source_refs=["report:1"],
                    response=C.U3Resolution(
                        rationale="matched", confidence=0.7,
                        graph_release_ref="meridian-ridge-graph/v0"))
        row = self._q("SELECT step, model_id, model_version, input_refs, "
                      "source_refs FROM spine.ai_runs WHERE card_id = %s",
                      self.card)[0]
        self.assertEqual(row[0], "u3")
        self.assertEqual(row[1], "claude-sonnet-5")
        self.assertEqual(row[2], "20250929")
        self.assertEqual(row[3], ["report:1"])
        self.assertEqual(row[4], ["report:1"])

    def test_ai_work_is_attributed_to_the_run_not_an_anonymous_job(self):
        # `spine.events.actor_type` has carried `ai_run` for exactly this
        # since 0002 and it had never been used, so the fold stamped AI
        # work `system_job/unattributed`.
        run_id, _ = record_step(
            self.conn, tenant_id=T, card_id=str(self.card), step="u1",
            model_id="m", model_version="v", prompt="…",
            input_refs=["report:1"], source_refs=["report:1"],
            response=self._claim())
        actor = self._q("SELECT payload->'_actor' FROM spine.event_staging "
                        "WHERE card_id = %s", self.card)[0][0]
        self.assertEqual(actor["type"], "ai_run")
        self.assertEqual(actor["ref"], run_id)

    def test_an_unknown_step_is_refused_at_the_door(self):
        with self.assertRaises(ValueError):
            record_step(self.conn, tenant_id=T, card_id=str(self.card),
                       step="u9", model_id="m", model_version="v",
                       prompt="…", input_refs=[], response=self._claim(), source_refs=['report:1'])

    # ── C5-3 · THE SEAL IS TOTAL OVER A SPLIT PROMPT ──────────────────
    def test_a_SPLIT_PROMPT_seals_BOTH_TURNS_into_the_unerasable_row(self):
        """**THE SYSTEM TURN MUST NOT ESCAPE THE HASH.** §5.1 seals
        `prompt_hash` because the prompt is part of what was ASKED; a
        pin taken over the user turn alone would say nothing whatever
        about the standing instruction that framed the person's words,
        in a table that forbids repair.

        SABOTAGE DRIVEN: `prompt_hash` returning
        `sha256(prompt.user.encode())` for a `Prompt` — i.e. the system
        turn silently dropped from the pin — REDS this.
        """
        pair = Prompt("you are part of Libration", "the lift is stopped")
        record_step(self.conn, tenant_id=T, card_id=str(self.card),
                    step="u1", model_id="m", model_version="v",
                    prompt=pair, input_refs=["report:1"],
                    source_refs=["report:1"], response=self._claim())
        sealed = self._q("SELECT prompt_hash FROM spine.ai_runs "
                         "WHERE card_id = %s", self.card)[0][0]
        self.assertEqual(bytes(sealed), prompt_hash(pair))
        self.assertNotEqual(bytes(sealed), prompt_hash(pair.user),
                            "the row pins only the person's words — the "
                            "standing instruction escaped the seal")
        self.assertNotEqual(bytes(sealed), prompt_hash(pair.system))

    def test_MOVING_TEXT_ACROSS_THE_BOUNDARY_changes_the_pin(self):
        """The boundary is IN the digest, which is the only thing that
        makes it auditable. `Prompt("AB","C")` and `Prompt("A","BC")`
        send different bytes to the provider — one puts "B" in
        Libration's standing instruction, the other in the person's
        words — so a pin that could not tell them apart would let a
        prompt move text ACROSS the injection boundary while the
        unerasable row said nothing changed.

        SABOTAGE DRIVEN: hashing `(system + user).encode()` — the
        obvious one-liner — REDS this and passes every other prompt
        test in the suite.
        """
        self.assertNotEqual(prompt_hash(Prompt("AB", "C")),
                            prompt_hash(Prompt("A", "BC")))
        # and a pair never collides with the bare string of its parts
        self.assertNotEqual(prompt_hash(Prompt("AB", "C")),
                            prompt_hash("ABC"))

    def test_a_BARE_STRING_prompt_hashes_EXACTLY_as_it_always_did(self):
        """Every recording, every golden `prompt_sha256` and every row
        already sealed was taken over `sha256(prompt)`. The split is
        APPEND-ONLY or it silently invalidates the whole recorded
        corpus."""
        import hashlib
        self.assertEqual(prompt_hash("U-step u1 · campus continuity"),
                         hashlib.sha256(
                             b"U-step u1 \xc2\xb7 campus continuity").digest())

    def test_REPLAY_keys_a_transcript_to_the_SAME_digest_the_row_seals(self):
        """`replay.prompt_fingerprint`'s own docstring: *"Deliberately
        the SAME function, not a second one that happens to agree
        today"* — and it was a second one, an inline
        `sha256(prompt.encode())`. Two identical bodies agree until one
        of them grows a case, which is exactly what the system turn did.
        A transcript keyed to the person's words alone would replay
        green against a CHANGED standing instruction — replay's second
        dishonest kindness ("a STALE recording that replays anyway"),
        arriving through the one seam this arc creates.

        SABOTAGE DRIVEN: restoring the inline digest REDS the pair
        below on the split prompt (and, before that, dies on `.encode`).
        """
        from packages.spine.understand.replay import prompt_fingerprint
        for prompt in ("a bare prompt", Prompt("standing", "the person's")):
            with self.subTest(type(prompt).__name__):
                self.assertEqual(prompt_fingerprint(prompt),
                                 prompt_hash(prompt).hex())

    # ── C5-4 · U7's TWO STRUCK FIELDS ─────────────────────────────────
    def test_a_MODEL_that_fills_a_STRUCK_U7_FIELD_is_REFUSED(self):
        """Founder ruling C5-4: *"Both stay null — a human fills them."*
        They were merely OPTIONAL, so a model COULD fill either — and
        both survive `_PROSE_FIELDS` into a row that forbids repair.

        The verdict is `invalid_output`, declared: a verdict ON the
        answer, excluded by name from §5.1a(iv)'s outage set.

        SABOTAGE DRIVEN: deleting the validator returns a lawful
        `U7PacketDraft` carrying `responsible_team='facilities'` and
        REDS both halves of this.
        """
        for field, value in (("responsible_team", "facilities"),
                             ("priority", "P1")):
            with self.subTest(field):
                out = parse_response("u7", {
                    "rationale": "r", "confidence": 0.8,
                    "issue_description": "the lift is stopped",
                    field: value})
                self.assertIsInstance(out, C.Abstained)
                self.assertEqual(out.cause, "invalid_output")

    def test_U7_still_drafts_its_TEN_fields_with_the_two_left_NULL(self):
        """The refusal must not be a schema that refuses the CORRECT
        answer — the exact defect this type was already cured of once
        (eight fields against D-047's twelve)."""
        out = parse_response("u7", {
            "rationale": "r", "confidence": 0.8,
            "issue_description": "the lift is stopped",
            "location_or_asset": "Aspen Hall, third floor",
            "submitted_proof": [], "source_and_timestamp": "member_web",
            "responsible_team": None, "priority": None,
            "duplicate_links": [], "missing_information": ["which lift"],
            "affected": ["people using the upper floors"],
            "recommended_first_action": "check the controller",
            "policy_flags": [], "proof_trail_from_intake": ["report:1"]})
        self.assertIsInstance(out, C.U7PacketDraft)
        self.assertIsNone(out.responsible_team)
        self.assertIsNone(out.priority)


if __name__ == "__main__":
    unittest.main()
