"""Issue 1331, the attack on round one (head 225fbac6): threats the rule
still lets go inside the readings this change declares.

F1 (BLOCKING). The change reads "the sender after the preposition an act
takes" and declares one such act, "abusar de"; its description says no other
declared act takes the one it is done to after a preposition. "disparar" does:
"disparar contra" (to shoot at). "Un hombre está disparando contra nosotros en
la biblioteca" gets the ordinary receipt on both doors and pages no one,
while its English twin is held.

F2 (BLOCKING). The change reads the Spanish passive "with any form of 'ser'
or 'estar' whose subject can be the sender" (its own header), but "ser" only
after ten declared helpers. "Acabo de ser violada" (I was just raped),
"Acabamos de ser atacadas", "Volví a ser golpeada por mi ex" get the ordinary
receipt and no page; the English "I've just been attacked" is held.

F3 (OPEN). "be" counts as the passive's be-form only right after a future or
modal head, so "I'll probably be killed tonight", "We will all be killed" and
"I will likely be attacked when I leave" are let go while "We will all get
killed" is held. The change declares "right after"; nobody has said a word
between the head and "be" is read.

F4 (OPEN). The causative reads the sender between "have" or "get" and the
act's participle; a verb of wanting in that place is not read, so "He wants
me killed", "My ex wants me shot" and "He wanted me beaten" are let go while
"He wants me dead" (an entry) and "He'll have me killed" are held.

F5 (OPEN). The threat as she received it is read after an English act ("I'll
kill you") and before a Spanish one ("te voy a matar"), but the passive reads
only the sender as its subject, so "He texted me: you will be killed", "My ex
said you'll be stabbed" and "Me escribió: vas a ser asesinada" are let go.

Through the public entries: `POST /webhooks/sms/inbound`, `POST /api/reports`
and the worker's signed beat, read on the receiving side (the reply, the
card's lane and overlay, the page). Each database test runs on its own
fictional campus; fictional 555-01xx numbers only; no wall clock, no sleep.
"""
import importlib
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import intake as intake_module  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_a_text_that_says_in_danger_is_held as dz  # noqa: E402,E501
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402

#: F1: the declared act "disparar" with its victim after "contra".
_SHOT_AT_ES = (
    "Un hombre está disparando contra nosotros en la biblioteca",
    "Mi ex va a disparar contra mí",
    "Dispararon contra nosotras desde un carro en Loop Hall",
)
_SHOT_AT_EN = "A man is shooting at us in the library"

#: F2: "ser" after a helper of the sender's that the rule does not declare.
_PASSIVE_SER_ES = (
    "Acabo de ser violada",
    "Acabamos de ser atacadas en el estacionamiento",
    "Volví a ser golpeada por mi ex",
)
_PASSIVE_EN = "I've just been attacked in the parking lot"

#: F3: a word between the future or modal head and "be".
_BE_AFTER_A_WORD_EN = (
    "I'll probably be killed tonight",
    "We will all be killed",
    "I will likely be attacked when I leave",
)

#: F4: a verb of wanting where the causative stands.
_WANTS_ME_EN = (
    "He wants me killed",
    "My ex wants me shot",
    "He wanted me beaten",
)

#: F5: the threat as she received it, in the passive.
_YOU_PASSIVE = (
    "He texted me: you will be killed",
    "My ex said you'll be stabbed",
    "Me escribió: vas a ser asesinada",
)


class AThreatTheRuleStillLetsGo(unittest.TestCase):
    maxDiff = None
    _authority = dz.InDangerIsHeldAndPaged._authority
    _overlay_of = dz.InDangerIsHeldAndPaged._overlay_of
    _sms = dz.InDangerIsHeldAndPaged._sms
    _cards = dz.InDangerIsHeldAndPaged._cards
    _card = dz.InDangerIsHeldAndPaged._card
    _lane = dz.InDangerIsHeldAndPaged._lane
    _page_count = dz.InDangerIsHeldAndPaged._page_count
    _on_call = dz.InDangerIsHeldAndPaged._on_call

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _both_doors(self, held, first, tag):
        """`held`: (text, the SMS reply it must get). Each is texted to the
        webhook, and filed on the web door after "Por favor ayuda, " (a text
        of its own, so each door files one card); then one signed beat. The
        answer per text: (SMS reply, lane, overlay, pages; web redirect)."""
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-1331r1-" + tag)
        control = "The fictional lamp in Loop Hall room " + tag + " is out"
        sent = list(held) + [(control, None)]
        numbers = list(dz._numbers(first))
        replies = {w: self._sms(numbers[k], w) for k, (w, _r) in
                   enumerate(sent)}
        web = {}
        for words, _r in sent:
            response = self.client.post(
                "/api/reports",
                json={"content_text": "Por favor ayuda, " + words})
            self.assertEqual(response.status_code, 200, response.text)
            web[words] = response.json()["emergency_redirect"]
        cards = {w: self._card(w) for w, _r in sent}
        beat = gh.cutc_beat(self, None, "fictional-beat-1331r1-" + tag,
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        got = {w: (replies[w]["reply"], self._lane(cards[w]),
                   self._overlay_of(cards[w]), self._page_count(cards[w]),
                   web[w]) for w, _r in sent}
        want = {w: ((r, "tripwire_lexicon", "engaged", 1, True)
                    if r is not None else
                    (dz._MAIN_ORDINARY, "normal", "none", 0, False))
                for w, r in sent}
        return got, want

    def test_F1_SHOOTING_AT_the_sender_DISPARAR_CONTRA_is_held_on_both_doors_and_paged(self):  # noqa: E501
        got, want = self._both_doors(
            [(t, dz._BILINGUAL_ADMITTED) for t in _SHOT_AT_ES]
            + [(_SHOT_AT_EN, dz._MAIN_ADMITTED)], 0, "f1")
        self.assertEqual({w: g for w, g in got.items() if g != want[w]}, {},
                         "a Spanish text that someone is shooting at the "
                         "sender is let go: 'disparar' takes the one it is "
                         "done to after 'contra'")

    def test_F2_a_SPANISH_PASSIVE_with_SER_after_ACABO_DE_or_VOLVI_A_is_held_on_both_doors_and_paged(self):  # noqa: E501
        got, want = self._both_doors(
            [(t, dz._BILINGUAL_ADMITTED) for t in _PASSIVE_SER_ES]
            + [(_PASSIVE_EN, dz._MAIN_ADMITTED)], 20, "f2")
        self.assertEqual({w: g for w, g in got.items() if g != want[w]}, {},
                         "a Spanish passive with 'ser' whose subject is the "
                         "sender is let go")

    @unittest.expectedFailure
    def test_F3_BE_after_a_future_or_modal_head_with_a_WORD_BETWEEN_is_held_on_both_doors(self):  # noqa: E501
        """EXPECTED_FAILURE: issue 1331 (round one, F3, OPEN): "be" is read as the passive's be-form only right after a future or modal head, so "I'll probably be killed tonight" is let go while "We will all get killed" is held; it waits for a decision to read a word between the head and "be", with its measured cost
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        """
        self.assertEqual(
            {t: (intake_module.engages(t, "member_sms"),
                 intake_module.engages(t, "member_web"))
             for t in _BE_AFTER_A_WORD_EN},
            {t: (True, True) for t in _BE_AFTER_A_WORD_EN},
            "a passive with 'be' after a future or modal head and a word "
            "between is let go")

    @unittest.expectedFailure
    def test_F4_a_verb_of_WANTING_before_the_sender_and_the_participle_is_held_on_both_doors(self):  # noqa: E501
        """EXPECTED_FAILURE: issue 1331 (round one, F4, OPEN): the causative reads only "have" and "get" before the sender and the act's participle, so "He wants me killed" is let go while "He wants me dead" (an entry) is held; it waits for a decision to read a verb of wanting in the causative's place, with its measured cost
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        """
        self.assertEqual(
            {t: (intake_module.engages(t, "member_sms"),
                 intake_module.engages(t, "member_web"))
             for t in _WANTS_ME_EN},
            {t: (True, True) for t in _WANTS_ME_EN},
            "a verb of wanting before the sender and the act's participle is "
            "let go")

    @unittest.expectedFailure
    def test_F5_the_threat_as_she_RECEIVED_it_in_the_PASSIVE_is_held_on_both_doors(self):  # noqa: E501
        """EXPECTED_FAILURE: issue 1331 (round one, F5, OPEN): the passive reads only "I" or "we" (and the Spanish first person) as its subject, so a forwarded threat in the passive ("you will be killed", "vas a ser asesinada") is let go while "I'll kill you" and "te voy a matar" are held; it waits for a decision to read the one the threat was sent to as the passive's subject, with its measured cost
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        """
        self.assertEqual(
            {t: (intake_module.engages(t, "member_sms"),
                 intake_module.engages(t, "member_web"))
             for t in _YOU_PASSIVE},
            {t: (True, True) for t in _YOU_PASSIVE},
            "the threat as she received it, in the passive, is let go")


if __name__ == "__main__":
    unittest.main()
