"""Attack on pull request #1012 (issue 535, slice 1), round one.

The finding: a Spanish word that trips the danger tripwire through an entry
of the lexicon's ENGLISH block is held, laned and paged as on main, and on
the fictional campus, where this change now answers the Spanish-tagged
entries in Spanish too, it is answered in English only. Ruling 348 asks for
the bilingual DRAFT message when "a Spanish word ... trips the tripwire".
The tag set classifies by the block an entry was written in, plus "gas";
its test module counts gas, suicid and convulsion as Spanish because they
are spelled the same in both languages, and "explosion" is spelled the same
(explosión, after the fold) and is not counted. Nobody is worse off than on
main, which answers her in English only, so each test is OPEN: an expected
failure naming what it waits for.

Through `POST /webhooks/sms/inbound`, each test on its own fictional campus
(`gh.handoff_isolated_store_fixture`). Main's English and the DRAFT Spanish
are literals here (main 113f404f, app.py:309-316 and :1169-1182; the
candidate's three DRAFT constants), never the product's constants compared
with themselves. No wall clock, no sleep; fictional numbers and places only.
"""
import importlib
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402

# main 113f404f: SMS_EMERGENCY_REDIRECT + " " + the admitted receipt.
_EN_ADMITTED = ("If this is an emergency, call 911 or campus safety now — "
                "do not wait for this channel. Your report was still "
                "received. Your report was received.")
# the candidate's DRAFT (ruling 348), beneath main's English, under its mark.
_BILINGUAL_ADMITTED = (_EN_ADMITTED + "\n"
                       "Si es una emergencia, llame ahora al 911 o a la "
                       "seguridad del campus; no espere a este canal. "
                       "Recibimos su reporte. DRAFT — not seated")


class SpanishWordHeldThroughAnEnglishBlockEntry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _answer(self, number, words):
        """Post on a fresh fictional campus; the fixture is that the text is
        held and admitted, and that main's English leads, as on main."""
        gh.handoff_isolated_store_fixture(self)
        response = self.client.post("/webhooks/sms/inbound", json={
            "from_number": number, "body": words})
        self.assertEqual(response.status_code, 200, response.text)
        answer = response.json()
        self.assertEqual((answer["disposition"],
                          answer["emergency_redirect"]), ("admitted", True),
                         "FIXTURE: the text is held and admitted")
        self.assertTrue(answer["reply"].startswith(_EN_ADMITTED),
                        "FIXTURE: main's English leads the reply")
        return answer

    @unittest.expectedFailure
    def test_OPEN_a_SPANISH_EXPLOSION_is_held_and_answered_in_English_only(self):
        """OPEN (attack on #1012, round one). "Hubo una explosión en el
        laboratorio de Loop Hall" trips `explosion`, an entry of `_STEMS`'s
        English block, so it is held and paged; `_SPANISH`
        (`intake/tripwire.py`) does not tag it, so the person who wrote it
        in Spanish is told what to do in English only, while "hay humo"
        from her neighbour brings the Spanish. The same holds for
        "explosiones". Not worse than main, which answers both in English.
        EXPECTED_FAILURE: #535, a Spanish word held through an English-block entry spelled the same in Spanish (explosion) brings ruling 348's bilingual DRAFT on the fictional campus, or the founder rules that it stays English only
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_tripwire_spanish.py
        """
        answer = self._answer(
            "+12015550190", "Hubo una explosión en el laboratorio de Loop Hall")
        self.assertEqual(answer["reply"], _BILINGUAL_ADMITTED,
                         "a Spanish danger text held by the tripwire is told "
                         "what to do in English only")

    @unittest.expectedFailure
    def test_OPEN_a_SPANISH_CARDIAC_ARREST_is_held_and_answered_in_English_only(self):
        """OPEN (attack on #1012, round one). "Mi compañero tiene un paro
        cardíaco en Loop Hall" trips the English stem `cardiac` (cardíaco
        folds to cardiaco), so it is held and paged; `_SPANISH`
        (`intake/tripwire.py`) does not tag it, so she is answered in
        English only. The same class holds "overdosis" (`overdos`) and the
        misspelt "sucidio" (`sucid`). Not worse than main.
        EXPECTED_FAILURE: #535, a Spanish word held through an English-block stem it shares (cardiac in cardíaco) brings ruling 348's bilingual DRAFT on the fictional campus, or the founder rules that it stays English only
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_tripwire_spanish.py
        """
        answer = self._answer(
            "+12015550191", "Mi compañero tiene un paro cardíaco en Loop Hall")
        self.assertEqual(answer["reply"], _BILINGUAL_ADMITTED,
                         "a Spanish danger text held by the tripwire is told "
                         "what to do in English only")


if __name__ == "__main__":
    unittest.main()
