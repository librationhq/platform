"""Issue 1068, its third change, round one: the attack on "a text that says
its sender is in danger is held and paged, in Spanish and in English, and
Spanish self-harm with the pronoun before the verb is held" (DD-016,
lexicon v1.18).

One BLOCKING finding and one OPEN finding.

B1 (BLOCKING). The change claims that Spanish self-harm written with the
    pronoun before the verb is held and routed exactly as its twin with the
    pronoun after the verb. It enters the pronoun-first forms with their
    auxiliary spelled out ("me voy a hacer daño", "me voy a ahorcar").
    Before a verb that begins with the sound "a", Spanish writers commonly
    drop the "a" of "voy a" ("me voy hacer daño", "me voy ahorcar"). The
    pronoun-last twins ("voy hacerme daño", "voy ahorcarme") are held and
    paged on main, because their entries ("hacerme daño", "ahorcarme") do
    not carry the auxiliary. So, after the change, a Spanish speaker who
    writes that she will hurt herself, pronoun first, the way she says it,
    gets an ordinary receipt and no human is paged. Her twin is held.
    No neighbour on main misses this form: "me voy a matar" cannot drop
    its "a". Fault: `packages/spine/intake/tripwire.py`, the v1.18 block of
    `_SELF_HARM_STEMS`.

O1 (OPEN). The contraction of the new entry "my life is in danger", "my
    life's in danger" (straight or curled apostrophe), is not held. Main
    enters both forms of each contractible entry ("isn't breathing" and
    "is not breathing", "can't breathe" and "cannot breathe"), and this
    change enters both for "i am" and "we are". It leaves nobody worse off
    than main, which held neither form.

Through the public entries only: `POST /webhooks/sms/inbound`, the cards
and staged events the intake writes, and the worker's signed beat. Each
test runs on its own fictional campus (`gh.handoff_isolated_store_fixture`);
no wall clock, no sleep. Fictional campuses, contacts and 555-01xx numbers.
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

#: main 3004b26a's English 911 reply (app.py).
_EN_REDIRECT = ("If this is an emergency, call 911 or campus safety now — "
                "do not wait for this channel. Your report was still received.")

#: (the pronoun before the verb, with the "a" of "voy a" dropped before a
#: verb that begins with the sound "a"; the same sentence, pronoun after)
_ELIDED = (("Me voy hacer daño esta noche", "Voy hacerme daño esta noche"),
           ("por favor ayuda me voy hacer dano",
            "por favor ayuda voy hacerme dano"),
           ("Me voy ahorcar en mi cuarto", "Voy ahorcarme en mi cuarto"))

#: the contraction of the new English entry, as a phone sends it
_EN_FORMS = ("Please help my life's in danger", "please help my life’s in danger")


class InDangerAttackRoundOne(unittest.TestCase):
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

    def _seat(self, ref):
        self.sign, _ca, _ca_path = self._authority()
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
            "VALUES(%s,%s)", (db_util.TENANT, ref))

    def test_B1_self_harm_pronoun_first_with_the_a_of_VOY_A_dropped_is_routed_as_its_twin(self):  # noqa: E501
        gh.handoff_isolated_store_fixture(self)
        self._seat("fictional-attack-1068c-oncall")
        numbers = ("+12015550150", "+12015550151", "+12015550152",
                   "+12015550153", "+12015550154", "+12015550155")
        texts = [w for pair in _ELIDED for w in pair]
        answers = dict(zip(texts, (self._sms(n, w)
                                   for n, w in zip(numbers, texts))))
        beat = gh.cutc_beat(self, None, "fictional-attack-1068c",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(words):
            card, lane = self._card(words)
            return (answers[words], self._overlay_of(card), lane,
                    self._pages(card))
        for _before, after in _ELIDED:
            self.assertEqual(seen(after)[1:], ("engaged", "tripwire_lexicon", 1),
                             f"FIXTURE: main's {after!r} is not held and paged")
        self.assertEqual(
            {before: seen(before) for before, _after in _ELIDED},
            {before: seen(after) for before, after in _ELIDED},
            "a Spanish speaker who says she will hurt herself, pronoun first, "
            "with the 'a' of 'voy a' dropped as it is spoken, got an ordinary "
            "receipt and no human was paged, while her twin is held")

    @unittest.expectedFailure
    def test_O1_MY_LIFES_IN_DANGER_the_contraction_of_a_new_entry_is_held_and_paged(self):  # noqa: E501
        """OPEN: nobody is worse off than main, which held neither form.

        EXPECTED_FAILURE: #1068, the danger block of the tripwire gains "my life's in danger", the contraction of its v1.18 entry "my life is in danger", classified, with the lexicon's version and its pins, so the text is held, laned, paged and answered as "my life is in danger" is
        EXPECTED_FAILURE_PATH: packages/spine/intake/tripwire.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_tripwire_spanish.py
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_sms_inbound.py
        """
        gh.handoff_isolated_store_fixture(self)
        self._seat("fictional-attack-1068c-open-oncall")
        control = "Please help my life is in danger"
        texts = (control,) + _EN_FORMS
        numbers = ("+12015550160", "+12015550161", "+12015550162")
        answers = dict(zip(texts, (self._sms(n, w)
                                   for n, w in zip(numbers, texts))))
        beat = gh.cutc_beat(self, None, "fictional-attack-1068c-open",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(words):
            card, lane = self._card(words)
            return (answers[words]["emergency_redirect"],
                    answers[words]["reply"].startswith(_EN_REDIRECT),
                    self._overlay_of(card), lane, self._pages(card))
        self.assertEqual(seen(control), (True, True, "engaged",
                                         "tripwire_lexicon", 1),
                         "FIXTURE: the change's 'my life is in danger'")
        self.assertEqual({w: seen(w) for w in _EN_FORMS},
                         {w: seen(control) for w in _EN_FORMS},
                         "a person who texts that she is in danger, in a form "
                         "a phone sends, got an ordinary receipt")


if __name__ == "__main__":
    unittest.main()
