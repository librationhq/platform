"""Issue 1331, the confirm round's attack (head e42ca1c4): two neighbours of
the readings round two declares, let go on both doors with no page.

F1 (OPEN). Round two reads the threat as she received it as the passive's
subject through seven declared words: you, u, ya, youre, youll, youve, youd.
The texting form of "you're" most threats are written in, "ur", is not one of
them, so "He texted me: ur gonna get killed" gets the ordinary receipt and
pages no one, while "He texted me: youre gonna get killed" is held. Nobody has
said "ur" is read.

F2 (OPEN). Round two reads the Spanish passive through the declared forms of
"ser" and "estar". Spanish says "I got hurt" with "quedar", "resultar" or
"salir" and the participle ("Quedé herida", "Resulté herida en el ataque",
"Salí golpeada del estacionamiento"): each gets the ordinary receipt and no
page, while "I got hurt" (the English "get" passive) is held. Nobody has said
a copula other than "ser" or "estar" is read.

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

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_a_text_that_says_in_danger_is_held as dz  # noqa: E402,E501
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402

#: F1: "ur" as the passive's subject; its twin with "youre" is held.
_UR_PASSIVE = (
    "He texted me: ur gonna get killed",
    "My ex said ur going to be shot tonight",
    "He wrote ur about to get stabbed",
)
_YOURE_PASSIVE = "He texted me: youre gonna get killed"

#: F2: the Spanish passive with "quedar", "resultar" or "salir"; its English
#: twin with "get" is held.
_COPULA_ES = (
    "Quedé herida",
    "Resulté herida en el ataque",
    "Salí golpeada del estacionamiento",
)
_GOT_HURT_EN = "I got hurt"


class NeighboursTheRuleStillLetsGo(unittest.TestCase):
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
        webhook, and filed on the web door after "Please help, " (a text of
        its own, so each door files one card); then one signed beat. The
        answer per text: (SMS reply, lane, overlay, pages; web redirect)."""
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-1331r2-" + tag)
        control = "The fictional lamp in Elm Hall room " + tag + " is out"
        sent = list(held) + [(control, None)]
        numbers = list(dz._numbers(first))
        replies = {w: self._sms(numbers[k], w) for k, (w, _r) in
                   enumerate(sent)}
        web = {}
        for words, _r in sent:
            response = self.client.post(
                "/api/reports", json={"content_text": "Please help, " + words})
            self.assertEqual(response.status_code, 200, response.text)
            web[words] = response.json()["emergency_redirect"]
        cards = {w: self._card(w) for w, _r in sent}
        beat = gh.cutc_beat(self, None, "fictional-beat-1331r2-" + tag,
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

    @unittest.expectedFailure
    def test_F1_UR_as_the_subject_of_the_threat_she_received_in_the_passive_is_held_on_both_doors_and_paged(self):  # noqa: E501
        """EXPECTED_FAILURE: issue 1331 (confirm round, F1, OPEN): the threat as she received it is read as the passive's subject only through you, u, ya, youre, youll, youve and youd, so "He texted me: ur gonna get killed" gets the ordinary receipt and no page while "He texted me: youre gonna get killed" is held; it waits for a decision to read "ur" (you're) among `_THREAT_PASSIVE_FORWARDED_EN`, with its measured cost
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        """
        got, want = self._both_doors(
            [(t, dz._MAIN_ADMITTED) for t in _UR_PASSIVE]
            + [(_YOURE_PASSIVE, dz._MAIN_ADMITTED)], 60, "f1")
        self.assertEqual({w: g for w, g in got.items() if g != want[w]}, {},
                         "the threat as she received it, written 'ur', is "
                         "let go")

    @unittest.expectedFailure
    def test_F2_a_SPANISH_PASSIVE_with_QUEDAR_RESULTAR_or_SALIR_is_held_on_both_doors_and_paged(self):  # noqa: E501
        """EXPECTED_FAILURE: issue 1331 (confirm round, F2, OPEN): the Spanish passive is read only through the declared forms of "ser" and "estar", so "Quedé herida", "Resulté herida en el ataque" and "Salí golpeada del estacionamiento" get the ordinary receipt and no page while "I got hurt" is held; it waits for a decision to read "quedar", "resultar" and "salir" before an act's participle as `_THREAT_PASSIVE_BE_ES` reads "estar", with its measured cost
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        """
        got, want = self._both_doors(
            [(t, dz._BILINGUAL_ADMITTED) for t in _COPULA_ES]
            + [(_GOT_HURT_EN, dz._MAIN_ADMITTED)], 70, "f2")
        self.assertEqual({w: g for w, g in got.items() if g != want[w]}, {},
                         "a Spanish passive with 'quedar', 'resultar' or "
                         "'salir' is let go")


if __name__ == "__main__":
    unittest.main()
