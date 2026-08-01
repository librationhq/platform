# G-14 · §5.1's eight steps — the TYPED edge. RED-FIRST.
#
# The law this pins, verbatim from §5.1: "No U-step has tools; **no
# U-step output reaches the action plane except through the typed
# decision layer (E5.2 — this is the injection firewall, by
# architecture)**." And: a timeout or refusal "⇒ the step yields
# `abstained` and the card routes to triage_review with everything
# gathered so far shown to the operator *as claims* — the system
# degrades to a good inbox, never to silence."
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from pydantic import ValidationError  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand.runs import prompt_hash, record_run  # noqa: E402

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
                suggested_groups=["residents"],
                recipients=["member-a@example.edu"])   # <- the smuggle

    def test_u8_is_a_hypothesis_and_can_hold_no_recipient_list(self):
        # §5.1's own words: "A claim for §5.5's deterministic engine —
        # never a recipient list."
        self.assertNotIn("recipients", C.U8ImpactHypothesis.model_fields)
        for field in C.U8ImpactHypothesis.model_fields:
            self.assertNotIn("recipient", field.replace("suggested_groups", ""))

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
        self.assertTrue(C.reconcile_person_implicating(u1_no, u4_yes),
                        "U4 must be able to RAISE")
        self.assertTrue(
            C.reconcile_person_implicating(u1_yes, u4_no),
            "U4 LOWERED U1's determination — that un-shields a person "
            "already judged to need shielding (TRV-1/TCR-1)")
        self.assertFalse(C.reconcile_person_implicating(u1_no, u4_no))

    def test_an_abstaining_step_is_never_read_as_saying_no(self):
        # The direction that costs someone: a step that did not answer
        # must not be counted as having answered "not person-implicating".
        u1_yes = C.U1Relevance(rationale="names a person", confidence=0.9,
                               campus_relevant=True, emergency_like=False,
                               person_implicating=True)
        self.assertTrue(C.reconcile_person_implicating(
            u1_yes, C.Abstained(cause="hard_timeout")))
        self.assertFalse(C.reconcile_person_implicating(
            C.Abstained(cause="breaker_open"),
            C.Abstained(cause="breaker_open")))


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
        run_id = record_run(
            self.conn, tenant_id=T, card_id=str(self.card), step="u1",
            model_id="claude-haiku-4-5", model_version="20251001",
            prompt="…", input_refs=["report:1"], output=self._claim(),
            confidence=0.9)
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
        record_run(self.conn, tenant_id=T, card_id=str(self.card), step="u3",
                   model_id="claude-sonnet-5", model_version="20250929",
                   prompt="…", input_refs=[],
                   output=C.Abstained(cause="first_progress",
                                      detail="no token in 4s"))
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
                record_run(self.conn, tenant_id=T, card_id=str(self.card),
                           step="u1", model_id="m", model_version="v",
                           prompt="…", input_refs=[], output=self._claim())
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
        record_run(self.conn, tenant_id=T, card_id=str(self.card), step="u1",
                   model_id="m", model_version="v",
                   prompt="the member said: my name is fictional",
                   input_refs=[], output=self._claim())
        stored = self._q("SELECT prompt_hash FROM spine.ai_runs "
                         "WHERE card_id = %s", self.card)[0][0]
        self.assertEqual(bytes(stored),
                         prompt_hash("the member said: my name is fictional"))
        self.assertNotIn(b"fictional", bytes(stored))

    def test_an_unknown_step_is_refused_at_the_door(self):
        with self.assertRaises(ValueError):
            record_run(self.conn, tenant_id=T, card_id=str(self.card),
                       step="u9", model_id="m", model_version="v",
                       prompt="…", input_refs=[], output=self._claim())


if __name__ == "__main__":
    unittest.main()
