"""Issue 1068, its fourth change, round one: the attack on "a text that says
someone will kill or hurt the sender is held and paged, however the
sentence is built, in Spanish and English" (DD-026, pull request 1131;
lexicon v1.19).

DD-026 decides the class as "every sentence saying that someone will do, is
doing or has done violence to the sender": the acts to kill, hurt, hit,
beat, stab, shoot, strangle and attack "with their Spanish twins", and to
rape; the forms going to, wants to, tried to, about to, threatened to, "can
and could, and the plain present and past"; the sender as "one person or
several ('me', 'nos'; 'me', 'us')"; a threat named as a threat; the threat
as she received it. The change's own header (tripwire.py, the v1.19 line)
claims the English "plain present and past ('he hit me')" and the Spanish
sender "('me', 'nos')". Each test below sends sentences of that class that
the head lets go, each beside its twin that the head holds, through the
text door and the worker's signed beat, and asks that each be treated as
its twin. Every miss below is missed on main too, but this change claims
the class, so each is a failure of what it claims to support: BLOCKING.

B1. English, the plain present and past of a declared act: "My boyfriend
    hits me", "He beats me", "He beat me last night", "He shot me", "He
    threatens me", "He is attacking me". Twins held: "hit me", "is beating
    me", "beat me up", "stabbed me", "threatened me", "is hurting me".
    Fault: `_THREAT_FINITE_EN` and `_THREAT_NAMED_EN`
    (packages/spine/intake/tripwire.py 399-408) list ten fixed strings, not
    the act in the present and past.
B2. The sender as several, in the plain present and past: "They're killing
    us", "They attacked us", "He hit us", "Nos están matando", "Nos
    golpearon", "Nos pegó". Twins held: the same with "me". Fault:
    `_THREAT_FINITE_ES` (379), `_THREAT_FINITE_EN` (399) and
    `_THREAT_KILLING_SUBJECTS_EN` (404) carry "me" only.
B3. English "can" and "could", and the threat as she received it with
    "will" contracted: "he could kill me", "He can kill me", "He texted me:
    I'll kill you". Twins held: "would", "will", "I will kill you". Fault:
    `_THREAT_AUXILIARIES_EN` (389) has no "can" or "could"; `_THREATENERS_EN`
    (410) has "i will" and no "i'll".
B4. Spanish: the twin of "attack" ("me va a atacar", "me atacaron", "me
    agredió"), the present perfect ("me ha pegado", "me ha amenazado"), the
    plain past of declared acts ("me dispararon", "me ahorcó"), the ongoing
    "me sigue pegando" (its English twin "he keeps hitting me" is held), the
    future "me hará daño" ("me matará" is held), and the forwarded threat in
    the future "te mataré" (its English twin "I will kill you" is held).
    Fault: `_THREAT_ACTS_ES` (368) has no atacar or agredir;
    `_THREAT_FINITE_ES` (379) has stems for six acts and one tense shape;
    `_THREATENERS_ES` (388) has only "te voy a" and "te vamos a".
B5. The same violence told another way: "I was stabbed", "I got attacked",
    "I've been beaten up" (the passive), "He wants me dead", "He's going to
    fucking kill me". Twins held: "Someone stabbed me", "Someone attacked
    me", "beat me up", "He wants to kill me", "He's going to kill me".
    Fault: no declared list builds the sender as the subject of a passive,
    and every entry needs its words adjacent.

Through the public entries only: `POST /webhooks/sms/inbound`, the cards and
staged events the intake writes, and the worker's signed beat. Each test
runs on its own fictional campus (`gh.handoff_isolated_store_fixture`), at
most `damper.ADMISSION["unverified_per_window"]` texts each; no wall clock,
no sleep. Fictional campuses, contacts and 555-01xx numbers only.
"""
import importlib
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_a_text_that_says_in_danger_is_held as dz  # noqa: E402,E501
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests import test_overlay_release as orl  # noqa: E402

#: (a sentence of DD-026's class that the head lets go, its twin it holds)
_B1 = (("My boyfriend hits me, I'm in Cedar Hall",
        "My boyfriend hit me, I'm in Cedar Hall"),
       ("He beats me when he drinks", "He is beating me when he drinks"),
       ("He beat me last night and he is outside",
        "He beat me up last night and he is outside"),
       ("He shot me, I'm behind Loop Hall",
        "He stabbed me, I'm behind Loop Hall"),
       ("He threatens me every night", "He threatened me every night"),
       ("He is attacking me right now", "He is hurting me right now"))
_B2 = (("They're killing us, please send someone",
        "They're killing me, please send someone"),
       ("They attacked us in the parking lot",
        "They attacked me in the parking lot"),
       ("He hit us with a bat", "He hit me with a bat"),
       ("Nos están matando, estamos en Loop Hall",
        "Me están matando, estoy en Loop Hall"),
       ("Nos golpearon en el estacionamiento",
        "Me golpearon en el estacionamiento"),
       ("Nos pegó con un palo", "Me pegó con un palo"))
_B3 = (("I think he could kill me", "I think he would kill me"),
       ("He can kill me if he finds me", "He will kill me if he finds me"),
       ("He texted me: I'll kill you", "He texted me: I will kill you"),
       ("My ex wrote I'll stab you tonight",
        "My ex wrote I will stab you tonight"))
_B4 = (("Mi ex me va a atacar", "Mi ex me va a golpear"),
       ("Me atacaron en el estacionamiento",
        "Me golpearon en el estacionamiento de Cedar Hall"),
       ("Mi pareja me agredió anoche", "Mi pareja me golpeó anoche"),
       ("Mi novio me ha pegado", "Mi novio me pegó"),
       ("Me ha amenazado de muerte", "Me amenazó de muerte"),
       ("Me dispararon afuera de Cedar Hall", "Me disparó afuera de Cedar Hall"),
       ("Mi ex me ahorcó", "Mi ex me estranguló"),
       ("Mi novio me sigue pegando", "Mi novio me está pegando"),
       ("Me hará daño si se entera", "Me va a hacer daño si se entera"),
       ("Me escribió: te mataré", "Me escribió: te voy a matar"))
_B5 = (("I was stabbed outside Loop Hall",
        "Someone stabbed me outside Loop Hall"),
       ("I got attacked by the gym", "Someone attacked me by the gym"),
       ("I've been beaten up by my roommate", "My roommate beat me up"),
       ("He wants me dead", "He wants to kill me"),
       ("He's going to fucking kill me", "He's going to kill me"))


class AThreatAgainstTheSenderAttackRoundOne(unittest.TestCase):
    maxDiff = None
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

    def _as_its_twin(self, pairs, tag, why):
        """Send every sentence and its twin on one fictional campus, run the
        beat, and ask that each sentence was treated as its twin was."""
        texts = [w for pair in pairs for w in pair]
        self.assertLessEqual(len(texts),
                             damper.ADMISSION["unverified_per_window"],
                             "FIXTURE: more texts than one pass admits")
        gh.handoff_isolated_store_fixture(self)
        self.sign, _ca, _ca_path = self._authority()
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
            "VALUES(%s,%s)", (db_util.TENANT, f"fictional-{tag}-oncall"))
        answers = dict(zip(texts, (self._sms(n, w) for n, w in
                                   zip(dz._numbers(40), texts))))
        beat = gh.cutc_beat(self, None, f"fictional-{tag}", sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(words):
            card, lane = self._card(words)
            return (answers[words], self._overlay_of(card), lane,
                    self._pages(card))
        for _miss, twin in pairs:
            self.assertEqual(seen(twin)[1:], ("engaged", "tripwire_lexicon", 1),
                             f"FIXTURE: the head's {twin!r} is not held and paged")
        self.assertEqual({miss: seen(miss) for miss, _twin in pairs},
                         {miss: seen(twin) for miss, twin in pairs}, why)

    def test_B1_the_ENGLISH_plain_present_and_past_of_a_declared_act_is_held_as_its_twin(self):  # noqa: E501
        self._as_its_twin(
            _B1, "attack-1068d-r1-b1",
            "a person who texts that someone hits, beats, shot or threatens "
            "her, in the plain present or past, got an ordinary receipt and "
            "no human was paged, while the same act in a form the lexicon "
            "lists is held")

    def test_B2_the_sender_as_SEVERAL_us_and_nos_in_the_plain_present_and_past_is_held_as_me(self):  # noqa: E501
        self._as_its_twin(
            _B2, "attack-1068d-r1-b2",
            "people who text that someone is killing, attacked or hit them "
            "('us', 'nos') got an ordinary receipt and no page, while the "
            "same sentence about one of them ('me') is held")

    def test_B3_ENGLISH_can_could_and_the_forwarded_I_ll_are_held_as_would_will_and_I_will(self):  # noqa: E501
        self._as_its_twin(
            _B3, "attack-1068d-r1-b3",
            "a person who texts that someone could kill her, or forwards "
            "'I'll kill you', got an ordinary receipt and no page, while "
            "'would', 'will' and 'I will kill you' are held")

    def test_B4_SPANISH_attack_the_perfect_and_the_past_of_declared_acts_are_held_as_their_twins(self):  # noqa: E501
        self._as_its_twin(
            _B4, "attack-1068d-r1-b4",
            "a Spanish speaker who texts that someone attacked, has hit, "
            "shot, choked or keeps hitting her got an ordinary receipt and "
            "no page, while the twin sentence is held and paged")

    def test_B5_the_same_violence_told_another_way_is_held_as_its_twin(self):  # noqa: E501
        self._as_its_twin(
            _B5, "attack-1068d-r1-b5",
            "a person who texts 'I was stabbed', 'I got attacked', 'he "
            "wants me dead' or puts a word inside the threat got an ordinary "
            "receipt and no page, while the same violence told in the "
            "lexicon's words is held")


if __name__ == "__main__":
    unittest.main()
