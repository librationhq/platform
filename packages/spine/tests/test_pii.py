# D5 piece 2 · NO REAL PERSON-DATA REACHES THE MODEL. RED-FIRST.
#
# The runtime companion to the STATIC repo-wide scan
# (`test_fictional_register.py`): that one proves no person-data LITERAL
# sits in the tree; this one proves no person-data reaches the model in a
# prompt built from live data at run time. Both read the SAME register
# (`packages/spine/pii.py`), so they cannot drift.
#
# THIS FILE IS SCANNED BY THAT STATIC GUARD TOO, so it must carry no
# literal person-data. The real-looking fixtures are ASSEMBLED at run time
# from fragments — the runtime VALUE matches the register's patterns, the
# SOURCE text does not.
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import pii  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand import contracts as C  # noqa: E402
from packages.spine.understand import pipeline as P  # noqa: E402
from packages.spine.understand.runs import Prompt  # noqa: E402

T = db_util.TENANT


def _asm(*parts: str) -> str:
    """Join fragments so this source file carries no literal person-data
    (it is scanned by the repo-wide register guard). The value is
    real-looking at run time; the source is clean."""
    return "".join(parts)


# non-fiction domain / outside 555-01xx — assembled so no literal matches.
_REAL_EMAIL = _asm("j.smith", "@", "realu", ".edu")
_REAL_PHONE = _asm("415", "-", "867", "-", "5309")
_LOOKALIKE = _asm("x@example", ".edu", ".evil.com")   # extends the domain
_REAL_555 = _asm("212", "-", "555", "-", "4242")      # 555, but not 01xx
# fictional register — CLEAN, may be literal.
_FICTIONAL = "reach the RA at ra@example.edu or 212-555-0134"
# E.164 (PII-1): `+`, the country code, the digits, no separator — how a
# text-message provider writes EVERY number. `_REAL_PHONE`'s own fragments,
# re-spelled. The `+44` one is Ofcom's drama range: outside THIS register
# (NANP 555-01xx only), and a number that reaches nobody if it ever leaked.
_REAL_E164 = _asm("+1", "415", "867", "5309")
_REAL_E164_UK = _asm("+44", "20", "7946", "0958")


class PiiDetectorTest(unittest.TestCase):
    """No DB — the register rules, in isolation."""

    def test_the_fictional_register_is_clean(self):
        self.assertEqual(pii.non_fictional_pii(_FICTIONAL), [])
        self.assertEqual(pii.non_fictional_pii("a@example.edu"), [])
        # Built at run time: the tree's check holds phone literals to the dialable form, and this is a spelling.
        self.assertEqual(pii.non_fictional_pii(_asm("(212) ", "555", "-0199")), [])
        # the register also reserves example.com/org/net (RFC-2606).
        self.assertEqual(pii.non_fictional_pii("dean@example.org"), [])

    def test_a_real_email_domain_is_caught(self):
        self.assertEqual(pii.non_fictional_pii(_REAL_EMAIL), ["email"])
        # a look-alike that EXTENDS the fictional domain is still real.
        self.assertEqual(pii.non_fictional_pii(_LOOKALIKE), ["email"])

    def test_a_real_phone_is_caught(self):
        self.assertEqual(pii.non_fictional_pii(_REAL_PHONE), ["phone"])
        # right exchange, wrong last-four band is still outside the register.
        self.assertEqual(pii.non_fictional_pii(_REAL_555), ["phone"])

    def test_the_Q39_NANP_band_as_ruled(self):
        """The founder's Q-39 ruling (2026-08-08): a bare 10-digit run is
        a phone only when it starts [2-9]. An epoch no longer over-refuses;
        a bare-pasted real NANP number is still caught."""
        self.assertEqual(pii.non_fictional_pii("1754640300"), [],
                         "a 2026 Unix epoch must not read as a phone")
        self.assertEqual(pii.non_fictional_pii("0123456789"), [],
                         "a leading-0 run is not a valid NANP number")
        bare_real = _asm("415", "867", "5309")   # starts 4 — a real shape
        self.assertEqual(pii.non_fictional_pii(bare_real), ["phone"],
                         "a bare-pasted NANP number must still be caught")

    def test_a_uuid_or_digest_never_false_matches_a_phone(self):
        self.assertEqual(
            pii.non_fictional_pii("00000000-0000-4000-8000-000000000001"), [])
        self.assertEqual(
            pii.non_fictional_pii(
                "245e655f6e8202920641c8a69673bb5b9477ef779f1b94ac"), [])

    def test_both_kinds_are_reported_distinct_and_sorted(self):
        self.assertEqual(
            pii.non_fictional_pii(f"{_REAL_EMAIL} and {_REAL_PHONE}"),
            ["email", "phone"])

    def test_the_precondition_raises_and_NEVER_echoes_the_value(self):
        with self.assertRaises(pii.PersonalDataInPrompt) as caught:
            pii.assert_no_person_data({"u2": f"contact {_REAL_EMAIL}"}, [])
        msg = str(caught.exception)
        self.assertIn("email", msg)
        self.assertIn("u2", msg)
        # THE LEAK THIS GUARDS AGAINST MUST NOT RE-APPEAR IN THE MESSAGE.
        self.assertNotIn(_REAL_EMAIL, msg)
        self.assertNotIn("realu", msg)

    def test_a_dirty_input_ref_is_refused_too(self):
        with self.assertRaises(pii.PersonalDataInPrompt) as caught:
            pii.assert_no_person_data({}, [f"report:{_REAL_PHONE}"])
        self.assertEqual(caught.exception.where, "input_ref")
        self.assertNotIn(_REAL_PHONE, str(caught.exception))

    def test_clean_prompts_pass_the_precondition(self):
        pii.assert_no_person_data(
            {s: f"{_FICTIONAL} — step {s}" for s in C.STEPS},
            ["report:1", "member:00000000-0000-4000-8000-000000000009"])

    # ── PII-1 · E.164 (investigator 4748's plan §5, W4 and W5) ─────────
    # Every subtest is labelled by its SETTING, never by its value, and
    # every failure message is the assertion's own: a label that printed
    # the string would print the number.
    def test_a_number_in_E164_is_caught_WHEREVER_it_sits(self):
        """W4. The failure mode: an unseparated `+` number is invisible to
        the register, so the prompt guard, the notice guard and the typed-
        line guard all admit it. Each setting is one a provider or a
        person really puts it in: bare, prose, a form-encoded webhook body,
        glued to field names on both sides, behind a dialling scheme, and
        a country other than +1."""
        for setting, text in (
                ("bare", _REAL_E164),
                ("prose", f"call me back on {_REAL_E164} tonight."),
                ("form body", f"To={_REAL_E164}&Body=door+stuck"),
                ("glued to field names", f"Caller{_REAL_E164}Digits"),
                ("tel URI", f"tel:{_REAL_E164}"),
                ("sms URI", f"sms:{_REAL_E164}"),
                ("+44", _REAL_E164_UK)):
            with self.subTest(setting):
                self.assertEqual(pii.non_fictional_pii(text), ["phone"])
                self.assertTrue(pii.addresses_a_person(text))

    def test_an_E164_number_in_a_prompt_RAISES_and_is_NEVER_echoed(self):
        """W4, the guard where the model is: the precondition refuses the
        prompt, names the kind and the step, and never the value."""
        with self.assertRaises(pii.PersonalDataInPrompt) as caught:
            pii.assert_no_person_data(
                {"u2": f"reach me on {_REAL_E164} please"}, [])
        msg = str(caught.exception)
        self.assertIn("phone", msg)
        self.assertIn("u2", msg)
        self.assertTrue(_REAL_E164[2:] not in msg,
                        "the raise re-leaked the value it caught")

    def test_a_number_that_only_CONTAINS_the_fiction_is_NOT_fiction(self):
        """W5, the refused side. The failure mode: the admission rule
        admits any telephone hit that merely CONTAINS 555-01xx — a real-
        shaped ten whose area code ends 55 and whose exchange is 501 (the
        fiction digits straddle the two), its E.164 spelling, the fiction
        digits behind another country's code, and the fiction with one
        digit more. Every one is ASSEMBLED: as a literal each would refuse
        this file's own landing once the rule is whole."""
        straddle = _asm("255", "501", "4242")
        for label, text in (
                ("straddle, bare ten", straddle),
                ("straddle, E.164", "+1" + straddle),
                ("+44 then the fiction seven", _asm("+44", "555", "0142")),
                ("+44, space-grouped", _asm("+44 ", "555 ", "0142")),
                ("the fiction and one digit more",
                 _asm("+1", "555", "0142", "3"))):
            with self.subTest(label):
                self.assertEqual(pii.non_fictional_pii(text), ["phone"])

    def test_the_fiction_in_EVERY_SPELLING_is_admitted_and_ADDRESSES(self):
        """W5, the admitted side, and the half that keeps the rule
        believable: every way this repository writes its fiction stays
        admitted, AND still reads as a way to reach a person
        (`addresses_a_person` applies no exemption, by design). The two
        E.164 forms — `+1` with an area code, and the fixtures' own short
        `+1` 555-01xx — are unseen today, so their second assertion fails
        until the pattern can see them."""
        for label, text in (
                ("E.164 with an area code", "+12125550134"),
                # Built at run time, being spellings (the tree's check holds literals to the dialable form).
                ("E.164, the fixtures' short form", _asm("+1", "555", "0151")),
                ("bare ten", _asm("212", "555", "0134")),
                ("parens", _asm("(212) ", "555", "-0199")),
                ("+1, dashed, short", _asm("+1-", "555", "-0142")),
                ("long-distance 1-", _asm("1-617-", "555", "-0142")),
                ("+1, space-grouped", _asm("+1 212 ", "555", " 0134"))):
            with self.subTest(label):
                self.assertEqual(pii.non_fictional_pii(text), [])
                self.assertTrue(pii.addresses_a_person(text))


class PiiPipelineTest(unittest.TestCase):
    """The precondition where it lives: the understand pass."""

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
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            self.card = str(cur.fetchone()[0])

    def _scalar(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            row = cur.fetchone()
            return row[0] if row else None

    def _run(self, prompts, call):
        return P.run_pipeline(
            self.conn, tenant_id=T, card_id=self.card, call=call,
            prompts=prompts, input_refs=["report:1"],
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

    def test_a_poisoned_prompt_stops_before_the_card_moves_or_the_model_runs(self):
        """The load-bearing law: real person-data in a prompt raises as a
        precondition — the card never leaves `received`, no `ai_runs` row
        is sealed, and the model is never called."""
        prompts = {s: f"prompt for {s}" for s in C.STEPS}
        prompts["u2"] = f"summarize the report from {_REAL_EMAIL}"

        calls = []
        def spy(step, prompt, on_progress):
            calls.append(step)
            raise AssertionError("the model was called with person-data upstream")

        with self.assertRaises(pii.PersonalDataInPrompt) as caught:
            self._run(prompts, spy)

        self.assertEqual(calls, [], "the model must NOT be called")
        self.assertEqual(
            self._scalar("SELECT base FROM spine.cards WHERE tenant_id = %s "
                         "AND card_id = %s", T, self.card),
            "received",
            "a data-integrity breach must not advance the card one state")
        self.assertEqual(
            self._scalar("SELECT count(*) FROM spine.ai_runs WHERE card_id = %s",
                         self.card),
            0, "no unerasable row may be sealed for a refused pass")
        self.assertNotIn(_REAL_EMAIL, str(caught.exception),
                         "the raise must not re-leak the value it caught")

    def test_a_prompt_built_from_a_LATER_ROUND_is_CHECKED_TOO(self):
        """**THE COVERAGE THE UP-FRONT CHECK COULD NEVER HAVE HAD.**
        §5.1 gives U6/U7/U8 the *card so far*, so a late prompt is
        assembled from a PRIOR STEP'S OUTPUT — and a model's paraphrase
        of a report is new bytes (W5-1). Person-data can therefore enter
        the pass long after the precondition ran. The guard fires on the
        round that carries it, before that round is submitted.

        **THE RESIDUE IS NOW CURED, AND THIS WITNESS IS WHAT CAUGHT THE
        CURE LANDING.** It used to PIN the stranding — *"a late breach
        strands the card off `received`"* — as a named residue. F-11 says
        why that was never good enough: a card in `understanding` is off
        its start state so nothing re-runs it, and absent from
        `triage_review` so `spine.card_triage_signals` — the §5.1a floor's
        queue — has never heard of it. The report reached us and left the
        board, silently, which is a safety defect and not a bookkeeping
        one.

        `run_pipeline` now LANDS the card for a human before re-raising
        (`_land_for_a_human`), using the shape the spend gate already used.
        The three things that must all still be true are asserted below:
        the model was never asked with a dirty prompt, the exception still
        reaches the caller, and the value is still never echoed.
        """
        calls = []

        def spy(step, prompt, on_progress):
            calls.append(step)
            on_progress()
            return {"rationale": "because", "confidence": 0.8,
                    "campus_relevant": True, "emergency_like": False,
                    "person_implicating": False}

        def prompts(step, card_so_far):
            if step == "u1":
                return f"{_FICTIONAL} — step u1"
            # the reporter's own callback number, carried forward by a
            # step that read it out of the report.
            return f"step {step} — reach them on {_REAL_PHONE}"

        with self.assertRaises(pii.PersonalDataInPrompt) as caught:
            self._run(prompts, spy)

        self.assertEqual(calls, ["u1"],
                         "a prompt built from an earlier step's output "
                         "reached the model carrying person-data")
        self.assertEqual(caught.exception.where, "prompt")
        self.assertNotIn(_REAL_PHONE, str(caught.exception),
                         "the raise must not re-leak the value it caught")
        self.assertEqual(
            self._scalar("SELECT count(*) FROM spine.ai_runs WHERE "
                         "card_id = %s", self.card),
            1, "only the clean round-one step may seal a row")
        self.assertEqual(
            self._scalar("SELECT base FROM spine.cards WHERE tenant_id = %s "
                         "AND card_id = %s", T, self.card),
            "triage_review",
            "F-11: a card whose pass died mid-flight must reach a PERSON. "
            "Left in `understanding` it is off its start state so nothing "
            "re-runs it, and out of the §5.1a floor's queue so nobody ever "
            "sees it — the report reached us and left the board")
        # `triage_review` IS the queue's own predicate — `console.queue` and
        # `order.py` both filter cards on that base, so landing there is
        # what "an operator can see it" means. (`spine.card_triage_signals`
        # is owned by `spine_console_owner` and reads EMPTY from this
        # session whatever the card's state, so it is not a reader this
        # witness can assert through — measured, not assumed.)
        #
        # AND IT IS EXPLAINED. §5.7: a card that moved with no event is an
        # unexplained state change in an append-only system. The payload
        # names the exception's TYPE — never its message, and never a
        # `cause`, because none of the nine means "this pass could not be
        # assembled" and minting the tenth is his (P-4's shape).
        self.assertEqual(
            self._scalar(
                "SELECT payload->>'build_failed' FROM spine.event_staging "
                "WHERE card_id = %s AND literal = "
                "'understand.pipeline_degraded'", self.card),
            "PersonalDataInPrompt")

    def test_clean_fictional_prompts_reach_the_model(self):
        """The mirror: a fictional-register prompt is not a breach, so the
        precondition passes and the pass dispatches."""
        calls = []
        def spy(step, prompt, on_progress):
            calls.append(step)
            on_progress()
            return {"rationale": "because", "confidence": 0.8,
                    "campus_relevant": True, "emergency_like": False,
                    "person_implicating": False}

        prompts = {s: f"{_FICTIONAL} — step {s}" for s in C.STEPS}
        try:
            self._run(prompts, spy)
        except pii.PersonalDataInPrompt:  # pragma: no cover
            self.fail("a fictional-register prompt was wrongly refused")
        except Exception:
            pass  # any downstream abstain is fine; the precondition passed
        self.assertTrue(calls, "the fictional prompt must reach the model")

    # ── C5-3 · THE SYSTEM TURN IS A PROMPT TOO ────────────────────────
    def test_the_SYSTEM_TURN_is_CHECKED_and_the_raise_NAMES_WHICH_HALF(self):
        """**THE SPLIT COULD HAVE OPENED A HOLE STRAIGHT THROUGH THIS
        GUARD.** `assert_no_person_data` walks a `{label: str}` map, and
        a `Prompt` is a two-string tuple: the standing instruction is
        bytes bound for the wire exactly like the user turn, and a check
        that saw only one half would let a builder that pastes a contact
        into the standing instruction sail past the one precondition
        that exists to stop it.

        Both halves are checked, and the label names WHICH — while the
        message still never echoes the value.

        SABOTAGE DRIVEN: dropping the `.system` entry from
        `pipeline._pii_view` REDS this; the user-turn half of the pair
        below stays green, which is what makes it isolating.
        """
        for half, prompt in (
                ("system", Prompt(f"you may write to {_REAL_EMAIL}", "clean")),
                ("user", Prompt("clean", f"call me on {_REAL_PHONE}"))):
            with self.subTest(half):
                self.setUp()
                prompts = {s: f"prompt for {s}" for s in C.STEPS}
                prompts["u2"] = prompt

                def spy(step, p, on_progress):
                    raise AssertionError("the model was called with "
                                         "person-data upstream")

                with self.assertRaises(pii.PersonalDataInPrompt) as caught:
                    self._run(prompts, spy)
                self.assertIn(f"u2.{half}", str(caught.exception))
                self.assertNotIn(_REAL_EMAIL, str(caught.exception))
                self.assertNotIn(_REAL_PHONE, str(caught.exception))
                self.assertEqual(
                    self._scalar("SELECT base FROM spine.cards WHERE "
                                 "tenant_id = %s AND card_id = %s",
                                 T, self.card), "received")

    def test_a_CLEAN_SPLIT_PROMPT_reaches_the_model_as_TWO_TURNS(self):
        """The mirror, and the proof the check is not simply refusing
        every `Prompt` it cannot read."""
        seen = []

        def spy(step, prompt, on_progress):
            seen.append(prompt)
            on_progress()
            return {"rationale": "because", "confidence": 0.8,
                    "campus_relevant": True, "emergency_like": False,
                    "person_implicating": False}

        prompts = {s: Prompt("standing instruction", f"{_FICTIONAL} — {s}")
                   for s in C.STEPS}
        try:
            self._run(prompts, spy)
        except pii.PersonalDataInPrompt:  # pragma: no cover
            self.fail("a fictional-register split prompt was wrongly refused")
        except Exception:
            pass
        self.assertTrue(seen)
        self.assertIsInstance(seen[0], Prompt)


if __name__ == "__main__":
    unittest.main()
