"""Issue 1068, its second change, round one: the attack on "a Spanish sentence
that names present danger is held and paged" (lexicon v1.17, DD-012).

One OPEN finding, an expected failure. It leaves nobody worse off than main:
the gap was on main before this change, which neither touches it nor makes it
reachable.

O1. Spanish places the pronoun either after the verb ("quiero hacerme daño")
    or before it ("me quiero hacer daño"); both are ordinary, and a phone
    sends either. The lexicon holds the self-harm sentences only in the first
    order (`hacerme daño`, `quitarme la vida` in `_SELF_HARM_STEMS`). Texted
    in the second order, the same sentence gets an ordinary receipt, an
    unheld card and no page, while its English twin ("I want to hurt
    myself", "hurt myself") is held. The lexicon already enters both orders
    for one sentence ("matarme" and "me quiero matar", "me voy a matar").

Through the public entries only: `POST /webhooks/sms/inbound`, the cards and
the staged events the intake writes, and the worker's signed beat. Its own
fictional campus (`gh.handoff_isolated_store_fixture`); no wall clock, no
sleep. Fictional campus, contact and 555-01xx numbers only.
"""
import importlib
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests import test_overlay_release as orl  # noqa: E402

#: (the pronoun before the verb, the same sentence with it after the verb)
_PAIRS = (("Por favor ayuda, me quiero hacer daño",
           "Por favor ayuda, quiero hacerme daño"),
          ("me voy a hacer daño esta noche",
           "voy a hacerme daño esta noche"),
          ("Me quiero quitar la vida",
           "Quiero quitarme la vida"))


class SpanishDangerSentencesAttackRoundOne(unittest.TestCase):
    _authority = living.LivingLoop._authority
    _overlay_of = orl.SmsDistressCardIsSeenByTheHumanOnCall._overlay_of

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _sms(self, number, words):
        response = self.client.post("/webhooks/sms/inbound", json={
            "from_number": number, "body": words})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _card(self, words):
        rows = self.conn.execute(
            "SELECT card_id::text, intake_priority FROM spine.reports "
            "WHERE tenant_id = %s AND content_text = %s",
            (db_util.TENANT, words)).fetchall()
        self.assertEqual(len(rows), 1,
                         f"FIXTURE: {words!r} was not filed once on this campus")
        return rows[0]

    def _pages(self, card):
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'page.sent'",
            (db_util.TENANT, card)).fetchone()[0]

    @unittest.expectedFailure
    def test_O1_self_harm_with_the_pronoun_BEFORE_the_verb_is_held_and_paged_as_with_it_after(self):  # noqa: E501
        """OPEN (on main before this change; the change adds third-person
        sentences to `_STEMS` and leaves the self-harm block as it was). A
        Spanish speaker texts "me quiero hacer daño", "me voy a hacer daño"
        or "me quiero quitar la vida": an ordinary English receipt, an
        ordinary card, no page to the human on call. The same words with the
        pronoun after the verb, texted in the same run, are held, laned,
        paged once and answered in English and Spanish.
        EXPECTED_FAILURE: #1068 (DD-012), the Spanish self-harm block of the danger tripwire gains the forms with the pronoun before the verb ("me quiero hacer daño", "me voy a hacer daño", "me quiero quitar la vida"), classified, with the lexicon's version and its pins, so each is held as its twin is
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_tripwire_spanish.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_sms_inbound.py
        """
        gh.handoff_isolated_store_fixture(self)
        self.sign, _ca, _ca_path = self._authority()
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
            "VALUES(%s,%s)", (db_util.TENANT, "fictional-attack-1068b-oncall"))
        numbers = ("+12015550140", "+12015550141", "+12015550142",
                   "+12015550143", "+12015550144", "+12015550145")
        texts = [w for pair in _PAIRS for w in pair]
        answers = dict(zip(texts, (self._sms(n, w)
                                   for n, w in zip(numbers, texts))))
        beat = gh.cutc_beat(self, None, "fictional-attack-1068b",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(words):
            card, lane = self._card(words)
            return (answers[words], self._overlay_of(card), lane,
                    self._pages(card))
        for before, after in _PAIRS:
            self.assertEqual(seen(after)[1:], ("engaged", "tripwire_lexicon", 1),
                             f"FIXTURE: {after!r} is not held and paged")
        self.assertEqual(
            {before: seen(before) for before, _after in _PAIRS},
            {before: seen(after) for before, after in _PAIRS},
            "a Spanish speaker who says she will hurt herself, with the "
            "pronoun before the verb, got an ordinary receipt and no human "
            "was paged")


if __name__ == "__main__":
    unittest.main()
