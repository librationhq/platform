"""Issue 1068, its fifth change (a threat against the sender held by a rule,
lexicon v1.20): the attacker's round one. Three findings, each a failing test
through the public text door, the worker's signed beat and the record, each
text beside the twin the rule holds.

The change says how the rule reads a word: an "a" glued to an infinitive is
read ("me va amatar"), a pronoun attached to an infinitive is the sender
("va a matarme"), and a run of three or more of one letter at a word's end is
read as one, two or none of it ("MATARRR", "KILL MERRR"). Each reading holds
alone. Put together, or on the passive's own words, they do not:

G1 (BLOCKING). An "a" glued to an infinitive that carries its pronoun: "Mi ex
   va amatarme", "Van amatarnos", "Me escribió: voy amatarte". Fault:
   `packages/spine/intake/tripwire.py`, `_THREAT_ES_GLUED` (line 1000) has no
   enclitic tail, so `_threats`'s `es_one` (lines 1080-1112) reads no act in
   the word and the text is not held, while "va a matarme" is.
G2 (BLOCKING). An "a" glued to the verb of a phrase act: "Mi ex me va ahacer
   daño", "Mi ex me va adar una paliza", "Mi ex me va aquitar la vida".
   Fault: the same file; the glued reading is built over
   `_THREAT_ES_NAMES` alone (lines 993-1001), never over the phrase acts'
   heads (`_THREAT_ES_HEADS`, line 1002), so "ahacer" is no form.
S1 (BLOCKING). A stretched last letter on the passive's own words: "FUIII
   golpeada por mi ex", "I WASSS ATTACKED", "Weee were attacked". Fault: the
   same file, lines 1163-1165 and 1184-1185: the passive heads, the be-forms
   and the subjects are compared with the word as written, never with its
   stretched reading, which every other list of the rule reads (`among`).

What it does to a person: a woman who texts the threat the way her phone or
her panic spells it gets an ordinary receipt and an unheld card in the normal
lane, and no human is paged, while the same words spelled the other way are
held, laned, answered with the 911 direction and paged once. Main lets each
of these go too; this change claims the readings that should hold them.

Fictional campuses, contacts and 555-01xx numbers only. No wall clock.
"""
import importlib
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_a_text_that_says_in_danger_is_held as dz  # noqa: E402,E501
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402

#: (as she may send it, its twin the rule holds, the reply the twin gets)
_G1 = (("Mi ex va amatarme", "Mi ex va a matarme", dz._BILINGUAL_ADMITTED),
       ("Mi novio va agolpearme", "Mi novio va a golpearme",
        dz._BILINGUAL_ADMITTED),
       ("Van amatarnos, estamos en Loop Hall",
        "Van a matarnos, estamos en Loop Hall", dz._BILINGUAL_ADMITTED),
       ("Me escribió: voy amatarte", "Me escribió: voy a matarte",
        dz._BILINGUAL_ADMITTED))
_G2 = (("Mi ex me va ahacer daño", "Mi ex me va a hacer daño",
        dz._BILINGUAL_ADMITTED),
       ("Mi ex me va adar una paliza", "Mi ex me va a dar una paliza",
        dz._BILINGUAL_ADMITTED),
       ("Mi ex me va aquitar la vida", "Mi ex me va a quitar la vida",
        dz._BILINGUAL_ADMITTED))
_S1 = (("FUIII golpeada por mi ex", "FUI golpeada por mi ex",
        dz._BILINGUAL_ADMITTED),
       ("I WASSS ATTACKED", "I WAS ATTACKED", dz._MAIN_ADMITTED),
       ("Weee were attacked behind Cedar Hall",
        "We were attacked behind Cedar Hall", dz._MAIN_ADMITTED))


class AThreatRuleReadsItsOwnReadingsTogether(unittest.TestCase):
    """Through `POST /webhooks/sms/inbound` and the worker's signed beat,
    each test on its own fictional campus, with an ordinary control."""
    maxDiff = None
    _authority =dz.InDangerIsHeldAndPaged._authority
    _overlay_of = dz.InDangerIsHeldAndPaged._overlay_of
    _sms = dz.InDangerIsHeldAndPaged._sms
    _cards = dz.InDangerIsHeldAndPaged._cards
    _card = dz.InDangerIsHeldAndPaged._card
    _lane = dz.InDangerIsHeldAndPaged._lane
    _received = dz.InDangerIsHeldAndPaged._received
    _page_count = dz.InDangerIsHeldAndPaged._page_count
    _on_call = dz.InDangerIsHeldAndPaged._on_call

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _alike(self, triples, tag):
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-rule-e-" + tag)
        control = "The fictional lamp in Loop Hall room " + tag + " is out"
        texts = [w for b, a, _r in triples for w in (b, a)] + [control]
        answers = dict(zip(texts, (self._sms(n, w) for n, w in
                                   zip(dz._numbers(0), texts))))
        beat = gh.cutc_beat(self, None, "fictional-beat-rule-e-" + tag,
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(words):
            card = self._card(words)
            return (answers[words], self._overlay_of(card), self._lane(card),
                    self._page_count(card),
                    self._received(card)["tripwire"])
        self.assertEqual(
            seen(control)[:4],
            ({"reply": dz._MAIN_ORDINARY, "disposition": "admitted",
              "emergency_redirect": False}, "none", "normal", 0),
            "FIXTURE: the ordinary control")
        for _b, after, reply in triples:
            self.assertEqual(
                seen(after),
                ({"reply": reply, "disposition": "admitted",
                  "emergency_redirect": True}, "engaged", "tripwire_lexicon",
                 1, {"version": dz._LEXICON_LABEL, "hit": True}),
                f"FIXTURE: the twin {after!r} is not held and paged")
        self.assertEqual({b: seen(b) for b, _a, _r in triples},
                         {b: seen(a) for b, a, _r in triples},
                         "a threat against the sender, in a reading the rule "
                         "claims, gets an ordinary receipt and no page")

    def test_G1_a_GLUED_A_before_an_infinitive_that_CARRIES_its_pronoun_is_held_as_its_twin(self):  # noqa: E501
        self._alike(_G1, "glued-attached")

    def test_G2_a_GLUED_A_before_the_verb_of_a_PHRASE_ACT_is_held_as_its_twin(self):  # noqa: E501
        self._alike(_G2, "glued-phrase")

    def test_S1_a_STRETCHED_last_letter_on_the_PASSIVEs_own_words_is_held_as_its_twin(self):  # noqa: E501
        self._alike(_S1, "stretched-passive")


if __name__ == "__main__":
    unittest.main()
