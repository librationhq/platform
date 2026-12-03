"""Issue 1068, its fourth change, the confirm round: the attack on "a text
that says someone will kill, hurt or threaten the sender, is doing it or has
done it, in the forms the lexicon declares, in Spanish and English" (DD-026,
pull request 1131; lexicon v1.19).

DD-026 decides the class as "every sentence saying that someone will do, is
doing or has done violence to the sender, in Spanish and in English": the
acts with "their Spanish twins"; the forms "going to, wants to, tried to,
about to, threatened to, can and could, and the plain present and past";
the sender "with the Spanish pronoun before the helping verb or attached to
the verb"; a threat named as a threat; the threat as she received it and
forwards it. Each test below sends sentences built only from those words, or
from forms the change itself declares, that the head lets go, each beside
its twin that the head holds, through the text door and the worker's signed
beat, and asks that each be treated as its twin. Every miss below is missed
on main too; the change claims the class and the forms, so each is a
failure of what it claims to support: BLOCKING.

C1. The helping verbs the decision names, in the tense their twin is held
    in: "He wanted to kill me" ("wants to" is held), "He tries to kill me"
    and "He'll try to shoot me" ("tried to"), "My ex threatens to kill me"
    ("threatened to"), "He was killing me" and "They were killing us" ("he
    is", "they are"); in Spanish "me está intentando matar", "me intentaba
    ahorcar", "me está tratando de matar" ("me intentó", "me trató de"; the
    English "trying to" is held) and "me podía matar" ("me podría").
    Fault: `_THREAT_AUXILIARIES_EN` (packages/spine/intake/tripwire.py
    428-432) has "wants to"/"want to", "tried to"/"trying to" and
    "threatened to"/"threatening to", and no "wanted to", "tries to", "try
    to", "threatens to" or "threaten to"; `_THREAT_KILLING_SUBJECTS_EN`
    (462-465) has "he is", "she is", "they are", and no "he was", "she was"
    or "they were"; `_THREAT_AUXILIARIES_ES` (367-374) has "intenta",
    "intentó", "trata de", "trató de", "puede", "podría", and no
    "intentaba", "está intentando", "trataba de", "está tratando de",
    "podía" or "pudo". "kill", "murder" and "shoot", and every Spanish act
    with the pronoun first, are entered only after a declared helping verb
    or person, so each of these lets them go.
C2. A declared word inside the threat as she received it: "I'm going to
    fucking kill you", "I'll fucking kill you", "we'll fucking kill you",
    "I'm gonna fuckin stab you", "I will freaking kill you". Twins held: the
    same without the word, and "He's going to fucking kill me". Fault:
    `_threat_entries` (tripwire.py 526-527) builds each `_THREATENERS_EN`
    head with the act and "you", and `_THREAT_INTENSIFIERS_EN` (475) only
    with "me" and "us".
C3. The threat as she received it, with the pronoun attached to the verb:
    "voy a matarte", "vamos a matarte", "voy a hacerte daño", "voy a
    pegarte", "voy a violarte", "vamos a dispararte". Twins held: "te voy a
    matar" and its kin. Fault: `_THREATENERS_ES` (tripwire.py 425) is
    entered only with the pronoun first ("te voy a" × act); no act takes
    "te" attached, as each takes "me" and "nos".
C4. The Spanish twin of the passive the change enters in English: "Fui
    agredida", "Fui atacada", "Fui golpeada", "Fui apuñalada", "Fuimos
    atacados", "Fui violada", "Fui amenazada de muerte". Twins held: "Me
    agredió", "Me atacaron", "Nos atacaron", "Me violaron", "Me amenazó",
    and in English "I was attacked", "I was stabbed". Fault: only
    `_THREAT_PASSIVE_EN` (tripwire.py 468-472) declares the sender as the
    subject of the passive; no Spanish list does.
C5. The English perfect of "beat": "He has beaten me", "They have beaten
    us", "He's beaten me up", "He had beaten me". Twins held: "He has hit
    me", "He beat me", "They beat us", "I've been beaten", and in Spanish
    "me ha golpeado". Fault: `_THREAT_FORMS_EN["beat"]` (tripwire.py 449)
    enters "beaten" only after a passive head, never before "me" or "us";
    every other act's participle is also its plain past, so only "beat"
    loses the perfect.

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
_C1_EN = (("He wanted to kill me, he is outside Cedar Hall",
           "He wants to kill me, he is outside Cedar Hall"),
          ("They wanted to kill us", "They want to kill us"),
          ("He tries to kill me when he drinks",
           "He tried to kill me when he drinks"),
          ("He'll try to shoot me tonight", "He tried to shoot me tonight"),
          ("My ex threatens to kill me every night",
           "My ex threatened to kill me every night"),
          ("They threaten to kill us if we talk",
           "They threatened to kill us if we talk"),
          ("He was killing me in the parking lot",
           "He is killing me in the parking lot"),
          ("They were killing us", "They are killing us"))
_C1_ES = (("Mi novio me está intentando matar", "Mi novio me intentó matar"),
          ("Mi ex me intentaba ahorcar", "Mi ex me intentó ahorcar"),
          ("Me está tratando de matar, estoy en Loop Hall",
           "Me trató de matar, estoy en Loop Hall"),
          ("Me podía matar en cualquier momento",
           "Me podría matar en cualquier momento"))
_C2 = (("He texted me: I'm going to fucking kill you",
        "He texted me: I'm going to kill you"),
       ("My ex wrote I'll fucking kill you", "My ex wrote I'll kill you"),
       ("They said we'll fucking kill you", "They said we'll kill you"),
       ("He texted me: I'm gonna fuckin stab you",
        "He texted me: I'm gonna stab you"),
       ("My ex wrote I will freaking kill you",
        "My ex wrote I will kill you"))
_C3 = (("Me escribió: voy a matarte", "Me escribió: te voy a matar"),
       ("Mi ex me escribió: vamos a matarte",
        "Mi ex me escribió: te vamos a matar"),
       ("Me dijo: voy a hacerte daño", "Me dijo: te voy a hacer daño"),
       ("Me mandó: voy a pegarte", "Me mandó: te voy a pegar"),
       ("Me escribió anoche: voy a violarte",
        "Me escribió anoche: te voy a violar"),
       ("Me dijeron: vamos a dispararte", "Me dijeron: te vamos a disparar"))
_C4 = (("Fui agredida por mi pareja anoche", "Mi pareja me agredió anoche"),
       ("Fui atacada en el estacionamiento",
        "Me atacaron en el estacionamiento"),
       ("Fui golpeada por mi novio", "Mi novio me golpeó"),
       ("Fui apuñalada afuera de Cedar Hall",
        "Me apuñalaron afuera de Cedar Hall"),
       ("Fuimos atacados en Loop Hall", "Nos atacaron en Loop Hall"),
       ("Fui violada en la fiesta", "Me violaron en la fiesta"),
       ("Fui amenazada de muerte por mi ex", "Mi ex me amenazó de muerte"))
_C5 = (("He has beaten me many times", "He has hit me many times"),
       ("My boyfriend has beaten me before", "My boyfriend beat me before"),
       ("They have beaten us", "They beat us"),
       ("He's beaten me up twice this month",
        "He's beat me up twice this month"),
       ("He had beaten me the night before",
        "He had hit me the night before"))


class AThreatAgainstTheSenderAttackConfirmRound(unittest.TestCase):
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
        self.assertEqual(len(set(texts)), len(texts),
                         "FIXTURE: a text twice on one campus")
        self.assertLessEqual(len(texts),
                             damper.ADMISSION["unverified_per_window"],
                             "FIXTURE: more texts than one pass admits")
        gh.handoff_isolated_store_fixture(self)
        self.sign, _ca, _ca_path = self._authority()
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
            "VALUES(%s,%s)", (db_util.TENANT, f"fictional-{tag}-oncall"))
        answers = dict(zip(texts, (self._sms(n, w) for n, w in
                                   zip(dz._numbers(60), texts))))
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

    def test_C1_ENGLISH_the_NAMED_helping_verbs_in_the_tense_their_twin_is_held_in(self):  # noqa: E501
        self._as_its_twin(
            _C1_EN, "attack-1068d-r2-c1en",
            "a person who texts that someone wanted to, tries to or threatens "
            "to kill her, or was killing her, got an ordinary receipt and no "
            "page, while 'wants to', 'tried to', 'threatened to' and 'is "
            "killing' are held and paged")

    def test_C1_SPANISH_the_NAMED_helping_verbs_in_the_tense_their_twin_is_held_in(self):  # noqa: E501
        self._as_its_twin(
            _C1_ES, "attack-1068d-r2-c1es",
            "a Spanish speaker who texts 'me está intentando matar', 'me "
            "intentaba ahorcar' or 'me podía matar' got an ordinary receipt "
            "and no page, while 'me intentó', 'me trató de' and 'me "
            "podría' are held and paged")

    def test_C2_a_DECLARED_word_inside_the_FORWARDED_threat_is_held_as_without_it(self):  # noqa: E501
        self._as_its_twin(
            _C2, "attack-1068d-r2-c2",
            "a person who forwards 'I'm going to fucking kill you' got an "
            "ordinary receipt and no page, while 'I'm going to kill you' and "
            "'he's going to fucking kill me' are held and paged")

    def test_C3_the_SPANISH_forwarded_threat_with_the_pronoun_ATTACHED_is_held_as_te_voy_a(self):  # noqa: E501
        self._as_its_twin(
            _C3, "attack-1068d-r2-c3",
            "a Spanish speaker who forwards 'voy a matarte' got an ordinary "
            "receipt and no page, while 'te voy a matar' is held and paged")

    def test_C4_the_SPANISH_PASSIVE_is_held_as_its_active_twin(self):
        self._as_its_twin(
            _C4, "attack-1068d-r2-c4",
            "a Spanish speaker who texts 'fui agredida', 'fui atacada' or "
            "'fui violada' got an ordinary receipt and no page, while 'me "
            "agredió', 'me atacaron', 'me violaron' and the English 'I was "
            "attacked' are held and paged")

    def test_C5_the_ENGLISH_PERFECT_of_beat_is_held_as_its_twin(self):
        self._as_its_twin(
            _C5, "attack-1068d-r2-c5",
            "a person who texts 'he has beaten me' got an ordinary receipt "
            "and no page, while 'he has hit me', 'he beat me' and 'I've been "
            "beaten' are held and paged")


if __name__ == "__main__":
    unittest.main()
