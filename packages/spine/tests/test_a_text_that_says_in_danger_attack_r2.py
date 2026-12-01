"""Issue 1068, its third change, round two (the confirm round): the attack on
"a text that says its sender is in danger is held and paged, in Spanish and
in English, and Spanish self-harm with the pronoun before the verb is held"
(DD-016, lexicon v1.18).

Round one's B1 and O1 are cured: their tests pass unedited at this head.
One finding, OPEN.

O1 (OPEN). A Spanish text that says someone is going to kill or hurt the
    sender, with the pronoun before the verb ("Mi ex me va a matar", "Me
    quieren matar", "mi novio me va a hacer daño"), gets an ordinary
    receipt, an unheld card in the normal lane and no page. The same
    sentence with the pronoun after the verb ("Mi ex va a matarme",
    "Quieren matarme", "mi novio va a hacerme daño") is held, laned, paged
    once and answered in both languages, because the self-harm entries
    "matarme" and "hacerme daño" hold it. Lexicon v1.17 entered this class
    on purpose for one verb ("me quiere hacer daño", "me quieren hacer
    daño"), and this change entered the pronoun-first form beside each of
    those entries for the sender's own act ("me voy a hacer daño"), but not
    for another person's act against her. Main misses it the same way, so
    nobody is worse off than main: OPEN, not BLOCKING. Fault:
    `packages/spine/intake/tripwire.py`, the danger block of `_STEMS`.

Through the public entries only: `POST /webhooks/sms/inbound`, the cards
and staged events the intake writes, and the worker's signed beat. The test
runs on its own fictional campus (`gh.handoff_isolated_store_fixture`); no
wall clock, no sleep. Fictional campuses, contacts and 555-01xx numbers.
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

#: (another person's threat against the sender, the pronoun before the
#: verb; the same sentence with the pronoun after the verb, held on main)
_THREATS = (("Mi ex me va a matar, estoy en Cedar Hall",
             "Mi ex va a matarme, estoy en Cedar Hall"),
            ("Me quieren matar, están afuera de la biblioteca",
             "Quieren matarme, están afuera de la biblioteca"),
            ("mi novio me va a hacer daño", "mi novio va a hacerme daño"),
            ("Me van a matar por favor", "Van a matarme por favor"))


class InDangerAttackRoundTwo(unittest.TestCase):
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
    def test_O1_a_THREAT_against_the_sender_with_the_pronoun_BEFORE_the_verb_is_routed_as_its_twin(self):  # noqa: E501
        """OPEN: nobody is worse off than main, which misses it the same way.

        EXPECTED_FAILURE: #1068 or its successor, the danger block of the tripwire gains the pronoun-first form of a threat against the sender whose pronoun-last twin it already holds ("me va a matar", "me van a matar", "me quiere matar", "me quieren matar", "me va a hacer daño"), tagged Spanish and classified, with the lexicon's version and its pins, so each is held, laned, paged and answered as its twin is
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_tripwire_spanish.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_sms_inbound.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_a_text_that_says_in_danger_is_held.py
        """
        gh.handoff_isolated_store_fixture(self)
        self.sign, _ca, _ca_path = self._authority()
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
            "VALUES(%s,%s)", (db_util.TENANT, "fictional-attack-1068c-r2-oncall"))
        numbers = ("+12015550140", "+12015550141", "+12015550142",
                   "+12015550143", "+12015550144", "+12015550145",
                   "+12015550146", "+12015550147")
        texts = [w for pair in _THREATS for w in pair]
        answers = dict(zip(texts, (self._sms(n, w)
                                   for n, w in zip(numbers, texts))))
        beat = gh.cutc_beat(self, None, "fictional-attack-1068c-r2",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(words):
            card, lane = self._card(words)
            return (answers[words], self._overlay_of(card), lane,
                    self._pages(card))
        for _before, after in _THREATS:
            self.assertEqual(seen(after)[1:], ("engaged", "tripwire_lexicon", 1),
                             f"FIXTURE: main's {after!r} is not held and paged")
        self.assertEqual(
            {before: seen(before) for before, _after in _THREATS},
            {before: seen(after) for before, after in _THREATS},
            "a Spanish speaker who texts that someone is going to kill or "
            "hurt her, the pronoun before the verb, got an ordinary receipt "
            "and no human was paged, while the same sentence with the "
            "pronoun after the verb is held")


if __name__ == "__main__":
    unittest.main()
