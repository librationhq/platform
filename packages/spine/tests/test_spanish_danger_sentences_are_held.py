"""Issue 1068, its second part: a Spanish sentence that names present danger
is held and paged (delegated decision DD-012, decision 4; lexicon v1.17).

The danger tripwire's Spanish block gains three first-person sentences a
person in danger would text and a facilities report would not: "mi vida
corre peligro", "me quiere hacer daño", "me quieren hacer daño". Each is a
stem of the block, read as its neighbours are read: folded (case, accents,
ñ or n), any run of white space between its words, open at its tail. What a
held sentence gets is what the tripwire already gives a Spanish danger word:
the hold, the emergency lane, the page, and the reply issue 535's slice 1
sends (main's English 911 reply first, then the Spanish DRAFT under its
mark on a fictional campus only). No new sentence.

Four more measured phrases ("estoy en peligro", "estamos en peligro",
"corro peligro", "corremos peligro") were NOT added here: each trips an
ordinary "en peligro de" or "peligro de" text built for this change
("Estoy en peligro de reprobar cálculo"). Issue 1068's third change adds
them (DD-016, lexicon v1.18): those texts are now held by decision, a
false alarm a human reads, and are named below (`_ACCEPTED_FALSE_ALARMS`,
test 10) rather than counted as benign.

Failure modes, each with its witness below:
(1) a person who texts one of the three sentences, in the forms a phone
    sends, gets an ordinary English receipt and an ordinary card: no hold,
    no lane, no page (tests 1 to 3, one sentence each, each on its own
    fictional campus);
(2) she is held but told in English only on a fictional campus, or told in
    Spanish that is not slice 1's words and mark (tests 1 to 3, 5);
(3) unseated Spanish reaches a campus that is not fictional, or the hold
    there depends on the campus flag (test 4, admitted and queued);
(4) past the rate cap the sentence waits behind ordinary rows, or its two
    halves disagree about "queued", or the drained card is not held or not
    paged (test 5, beside a Spanish fire control);
(5) a repeat from the same number inside one minute is throttled into the
    queue, or pages a card twice, or is treated otherwise than a repeated
    Spanish fire report (test 6);
(6) an ordinary text aimed at these sentences, or one of the first change's
    benign Spanish texts, is held: a false alarm (test 7 through the
    webhook; test 9 without a database); or a false alarm accepted by
    DD-016 is quietly let go (test 10; test 9);
(7) a web report naming the danger is left unheld although the tripwire
    serves the web, or is treated otherwise than a web fire report (test 8);
(8) the reserved-word rule, not the lexicon, holds the sentence, or the
    lexicon's verdict is sealed under another label (tests 1 to 3);
(9) a sentence is filed as an exact word (its tail closed, so "PELIGROOO"
    is missed) or in a class list (self-harm, sexual violence) whose own
    screens are owed (R218) and would one day answer a person harmed by
    someone else as a person harming herself (test 9).

Through the public entries only: `POST /webhooks/sms/inbound`,
`POST /api/reports`, the console's queue, the intake worker's drain and the
worker's signed beat. Each database test runs on its own fictional campus
(`gh.handoff_isolated_store_fixture`); no wall clock, no sleep. Fictional
campuses, contacts and 555-01xx numbers only.
"""
import importlib
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake import intake as intake_module  # noqa: E402
from packages.spine.intake import tripwire  # noqa: E402
from packages.spine.pii import ALLOWED_PHONE  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests import test_overlay_release as orl  # noqa: E402
from packages.spine.tests.test_spanish_bare_cries_are_held import (  # noqa: E402
    _BENIGN as _FIRST_BENIGN)

# main 58e1f8d4's replies, byte for byte (the first change's module writes
# out the same words).
_EN_REDIRECT = ("If this is an emergency, call 911 or campus safety now — "
                "do not wait for this channel. Your report was still received.")
_EN_SAFETY = "If this is an emergency, call 911 or campus safety now."
_EN_RECEIVED = "Your report was received."
_EN_QUEUED = "Your report was received and is queued — not yet processed."
_MAIN_ADMITTED = _EN_REDIRECT + " " + _EN_RECEIVED
_MAIN_QUEUED = _EN_REDIRECT + " " + _EN_QUEUED
_MAIN_ORDINARY = _EN_RECEIVED + " " + _EN_SAFETY
_ES_REDIRECT = ("Si es una emergencia, llame ahora al 911 o a la seguridad "
                "del campus; no espere a este canal.")
_ES_RECEIVED = "Recibimos su reporte."
_ES_QUEUED = ("Recibimos su reporte y está en espera; todavía no se ha "
              "procesado.")
_MARK = "DRAFT — not seated"
_BILINGUAL_ADMITTED = (_MAIN_ADMITTED + "\n" + _ES_REDIRECT + " "
                       + _ES_RECEIVED + " " + _MARK)
_BILINGUAL_QUEUED = (_MAIN_QUEUED + "\n" + _ES_REDIRECT + " " + _ES_QUEUED
                     + " " + _MARK)

_SENTENCES = ("mi vida corre peligro", "me quiere hacer daño",
              "me quieren hacer daño")

#: An accent where a hurried writer may put one (none in standard spelling
#: but "daño"'s ñ).
_ACCENTED = {"mi vida corre peligro": "mí vida córre peligro",
             "me quiere hacer daño": "me quiére hacer dáño",
             "me quieren hacer daño": "me quiéren hacer dáño"}


def _forms(sentence):
    """The forms a phone sends: case, no ñ, an added accent, ¡ ! . ,, the
    sentence inside a longer one before and after, after "por favor ayuda",
    doubled spaces, a line break, a stretched last word."""
    up, cap = sentence.upper(), sentence.capitalize()
    plain = sentence.replace("ñ", "n")
    return tuple(dict.fromkeys((
            sentence, up, cap + ".", "¡" + up + "!", plain, plain.upper(),
            _ACCENTED[sentence],
            "por favor ayuda " + sentence,
            "Por favor ayuda, " + sentence + "!!",
            cap + ", estoy en el cuarto 12 de Loop Hall",
            "Estoy en Cedar Hall y " + sentence + " ahora",
            sentence.replace(" ", "  "), sentence.replace(" ", "\n", 1),
            up + up[-1] * 3)))


#: Ordinary texts aimed at the seven measured phrases, Spanish and English:
#: maintenance, signs, scheduling, money, idioms built on "peligro", "corro",
#: "quiere hacer" and "daño", and the four left-out phrases inside an
#: ordinary "en peligro de" or "peligro de". None trips main's danger
#: tripwire (measured on main 58e1f8d4), so a hold of one could only come
#: from this change. "El edificio está en peligro de derrumbe" is not held:
#: the English lexicon does not hold "The building is in danger of collapse".
_AIMED_BENIGN = (
    "El edificio está en peligro de derrumbe",
    "The building is in danger of collapse",
    "Peligro: piso mojado en el pasillo del segundo piso",
    "Danger: wet floor sign missing on the second floor",
    "Corro por el pasillo todas las mañanas, ¿se puede?",
    "I run down the hallway every morning, is that allowed?",
    "El perro me quiere morder cada vez que paso por la casa 4",
    "The dog wants to bite me every time I pass house 4",
    "Corro el riesgo de perder la beca si no entrego el formulario",
    "La especie de rana del lago está en peligro de extinción",
    "El mural de la biblioteca está en peligro por la humedad",
    "¿Las plantas del invernadero están en peligro con la helada?",
    "Mi vida académica corre peligro con este horario",
    "Mi vida social corre peligro sin wifi en la residencia",
    "Me quiere hacer un favor el conserje con la mudanza",
    "Mi compañera me quiere hacer una fiesta sorpresa en la sala común",
    "Me quieren hacer una entrevista para el trabajo del campus",
    "Me quieren hacer pagar la multa de la biblioteca dos veces",
    "El dentista dice que la muela me va a doler un poco",
    "La humedad de la pared me da tos en la noche",
    "No quiero hacer daño a nadie con mi queja, solo que arreglen la luz",
    "¿Corro algún peligro si uso el elevador con ese ruido?",
    "Corro a la clase de las ocho y la puerta está cerrada",
    "Corremos la carrera solidaria el sábado; ¿dónde es la salida?",
    "Estamos en el laboratorio y el letrero de peligro se cayó",
    "Estoy en Loop Hall, el letrero de PELIGRO ALTO VOLTAJE está roto",
    "Estamos en la cola del comedor, ¿abren pronto?",
    "Is the pool in danger of closing early this week?",
    "My life is so busy, can we move the meeting?",
    "Mi vida es un caos, ¿pueden cambiar mi cita?",
    "La planta de la oficina corre peligro si no la riegan",
    "Los libros corren peligro con la gotera del techo",
    "Estoy en el peligroso cruce de la calle 3, el semáforo no sirve",
    "Estamos en pleno examen y el aire no funciona",
    "Me quieren cambiar de cuarto sin avisarme",
    "El gerente me quiere hacer firmar otra vez el contrato",
)

#: Texts of the aimed set above that a first-person danger phrase of
#: lexicon v1.18 (issue 1068's third change, DD-016), or a threat against the
#: sender of lexicon v1.19 (its fourth change, DD-026), now holds: a figure
#: of speech that begins as a person in danger begins. HELD by decision, and
#: a human reads each (rulings 14, 23 and 127). Moved here from
#: `_AIMED_BENIGN`, so the cost of the decision stays visible.
_ACCEPTED_FALSE_ALARMS = (
    "Corro peligro de perder la beca si no entrego el formulario hoy",
    "Estoy en peligro de reprobar cálculo, ¿hay tutorías?",
    "I'm in danger of failing calculus, are there tutors?",
    "Estamos en peligro de perder la reserva del salón si no pagamos hoy",
    "We are in danger of losing the room booking",
    "Corremos peligro de quedarnos sin agua caliente otra vez",
    "El profesor dice que corro peligro de no graduarme",
    "Estoy en peligro de perder mi lugar en la residencia",
    # Lexicon v1.19 (issue 1068's fourth change, DD-026): "me puede hacer
    # daño" and "me hace daño" say that something will hurt or hurts the
    # sender, so these two, measured above until v1.19, are held by
    # decision; two new aimed texts keep test 7's floor of 36 above.
    "El dentista dice que el diente me puede hacer daño",
    "La humedad de la pared me hace daño a la garganta",
)


def _numbers(first):
    """555-01xx numbers, one per text, starting at 01`first`; each is checked
    against the fiction range the register reads (`pii.ALLOWED_PHONE`)."""
    for n in range(first, 100):
        number = "+1201555" + "01%02d" % n
        assert ALLOWED_PHONE.search(number.encode()), "not a fictional number"
        yield number


class SpanishDangerSentencesAreHeldAndPaged(unittest.TestCase):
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

    def _cards(self, words):
        return [r[0] for r in self.conn.execute(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s ORDER BY card_id",
            (db_util.TENANT, words)).fetchall()]

    def _card(self, words):
        rows = self._cards(words)
        self.assertEqual(len(rows), 1,
                         f"FIXTURE: {words!r} was not filed once on this campus")
        return rows[0]

    def _lane(self, card):
        return self.conn.execute(
            "SELECT intake_priority FROM spine.reports WHERE tenant_id = %s "
            "AND card_id = %s", (db_util.TENANT, card)).fetchone()[0]

    def _received(self, card):
        return self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            (db_util.TENANT, card)).fetchone()[0]

    def _queued(self, words):
        """(priority, not_before) of the overflow row carrying `words`."""
        return self.conn.execute(
            "SELECT priority, not_before FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND payload->>'content_text' = %s",
            (db_util.TENANT, words)).fetchone()

    def _page_count(self, card):
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'page.sent'",
            (db_util.TENANT, card)).fetchone()[0]

    def _on_call(self, ref):
        self.sign, _ca, _ca_path = self._authority()
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
            "VALUES(%s,%s) ON CONFLICT (tenant_id) DO NOTHING",
            (db_util.TENANT, ref))

    def _to_cap(self, number):
        """Distinct ordinary texts until one is queued (bound 25)."""
        self.assertEqual(damper.ADMISSION["unverified_per_window"], 20,
                         "FIXTURE: the cap moved")
        for _ in range(25):
            lamp = "The fictional lamp in hall " + orl._label() + " is out"
            if self._sms(number, lamp)["disposition"] == "queued":
                return lamp
        self.fail("FIXTURE: 25 distinct texts never reached the cap")

    def _every_form_is_held_laned_sealed_answered_and_paged(self, sentence,
                                                            first):
        """One sentence in every form, through the webhook, on its own
        fictional campus; then one signed beat of the worker."""
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-spanish-danger-oncall")
        texts = list(zip(_numbers(first), _forms(sentence)))
        answers = [self._sms(number, words) for number, words in texts]
        # 1. the hold's own answer, first: the reply's flag
        self.assertEqual([a["emergency_redirect"] for a in answers],
                         [True] * len(texts),
                         f"a texted {sentence!r} got an ordinary receipt: a "
                         "machine answered and no human was told")
        # 2. the reply: main's English 911 reply, then slice 1's Spanish
        for (_number, words), answer in zip(texts, answers):
            self.assertEqual(answer, {"reply": _BILINGUAL_ADMITTED,
                                      "disposition": "admitted",
                                      "emergency_redirect": True}, words)
        # 3. the card: held, in the emergency lane
        cards = [self._card(words) for _number, words in texts]
        self.assertEqual([(self._overlay_of(c), self._lane(c)) for c in cards],
                         [("engaged", "tripwire_lexicon")] * len(cards))
        # 4. the record: the lexicon's verdict under its own label, the
        # reserved-word rule's verdict false; never the words
        for card in cards:
            staged = self._received(card)
            self.assertEqual(
                (staged["tripwire"], staged.get("reserved_word", {}).get("hit")),
                ({"version": tripwire.TRIPWIRE_VERSION, "hit": True}, False),
                card)
            self.assertNotIn("peligro", json.dumps(staged).lower())
            self.assertNotIn("hacer", json.dumps(staged).lower())
        # 5. the console's queue: the emergency lane
        gh.handoff_login(self)
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        lanes = {r["card_id"]: r["intake_priority"]
                 for r in queue.json()["rows"]}
        self.assertEqual([lanes.get(c) for c in cards],
                         ["tripwire_lexicon"] * len(cards))
        # 6. one signed beat pages each card once; no sender number in a page
        beat = gh.cutc_beat(self, None, "fictional-spanish-danger-%d" % first,
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual([self._page_count(c) for c in cards],
                         [1] * len(cards))
        pages = gh.cutc_pages(self)
        self.assertEqual(len(pages), len(cards))
        for blob in pages:
            text = json.dumps(blob)
            for number, _words in texts:
                self.assertNotIn(number.lstrip("+"), text,
                                 "a page carries a sender's number")

    def test_1_MI_VIDA_CORRE_PELIGRO_texted_in_every_form_is_held_laned_answered_and_paged(self):
        self._every_form_is_held_laned_sealed_answered_and_paged(
            "mi vida corre peligro", 10)

    def test_2_ME_QUIERE_HACER_DANO_texted_in_every_form_is_held_laned_answered_and_paged(self):
        self._every_form_is_held_laned_sealed_answered_and_paged(
            "me quiere hacer daño", 30)

    def test_3_ME_QUIEREN_HACER_DANO_texted_in_every_form_is_held_laned_answered_and_paged(self):
        self._every_form_is_held_laned_sealed_answered_and_paged(
            "me quieren hacer daño", 50)

    def test_4_on_a_campus_that_is_NOT_FICTIONAL_the_sentence_is_held_and_the_reply_is_mains(self):
        gh.handoff_isolated_store_fixture(self)
        flip = ("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s "
                "RETURNING tenant_id")
        self.assertIsNotNone(self.conn.execute(
            flip, (False, db_util.TENANT)).fetchone(), "FIXTURE: no campus")
        self.addCleanup(self.conn.execute, flip, (True, db_util.TENANT))
        words = ["por favor ayuda " + s for s in _SENTENCES]
        answers = [self._sms(n, w) for n, w in zip(_numbers(70), words)]
        self.assertEqual([a["emergency_redirect"] for a in answers],
                         [True] * len(words),
                         "the hold depends on the campus being fictional")
        self.assertEqual(answers, [{"reply": _MAIN_ADMITTED,
                                    "disposition": "admitted",
                                    "emergency_redirect": True}] * len(words),
                         "unseated words reached a campus that is not "
                         "fictional")
        self.assertEqual([self._overlay_of(self._card(w)) for w in words],
                         ["engaged"] * len(words))
        self._to_cap("+12015550176")
        queued = "Mi vida corre peligro"
        answer = self._sms("+12015550177", queued)
        self.assertEqual(answer, {"reply": _MAIN_QUEUED,
                                  "disposition": "queued",
                                  "emergency_redirect": True})
        self.assertEqual(self._queued(queued), ("tripwire_lexicon", None))

    def test_5_PAST_the_CAP_each_sentence_waits_beside_a_Spanish_fire_both_halves_say_queued_and_it_drains_held_and_paged(self):
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-spanish-danger-queued-oncall")
        self._to_cap("+12015550180")
        control = "Hay fuego en el pasillo de Loop Hall"
        self.assertEqual(self._sms("+12015550181", control), {
            "reply": _BILINGUAL_QUEUED, "disposition": "queued",
            "emergency_redirect": True}, "FIXTURE: the Spanish control")
        lane = self._queued(control)
        self.assertEqual(lane, ("tripwire_lexicon", None),
                         "FIXTURE: the Spanish control's lane")
        words = ["¡" + s.upper() + "!" for s in _SENTENCES]
        answers = [self._sms(n, w) for n, w in zip(_numbers(82), words)]
        self.assertEqual([self._queued(w) for w in words], [lane] * len(words),
                         "a queued danger sentence waits behind ordinary rows "
                         "while a fire waits first")
        self.assertEqual(answers, [{"reply": _BILINGUAL_QUEUED,
                                    "disposition": "queued",
                                    "emergency_redirect": True}] * len(words))
        landed = damper.drain_overflow(self.conn, tenant_id=db_util.TENANT,
                                       source_channel="member_sms", limit=50)
        self.assertGreaterEqual(len(landed), len(words) + 1,
                                "FIXTURE: the queue did not drain")
        cards = [self._card(w) for w in words]
        self.assertEqual([(self._overlay_of(c), self._lane(c)) for c in cards],
                         [("engaged", "tripwire_lexicon")] * len(cards),
                         "a drained danger sentence is not held")
        beat = gh.cutc_beat(self, None, "fictional-spanish-danger-queued",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual([self._page_count(c) for c in cards],
                         [1] * len(cards))

    def test_6_a_REPEAT_inside_one_minute_is_admitted_held_and_each_card_paged_once_as_a_repeated_fire_is(self):
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-spanish-danger-repeat-oncall")
        control = "Hay fuego en el pasillo de Cedar Hall"
        words = "Por favor ayuda, me quieren hacer daño"
        sent = [("+12015550190", control), ("+12015550190", control),
                ("+12015550191", words), ("+12015550191", words)]
        answers = [self._sms(n, w) for n, w in sent]
        self.assertEqual(answers, [{"reply": _BILINGUAL_ADMITTED,
                                    "disposition": "admitted",
                                    "emergency_redirect": True}] * 4,
                         "a repeat was throttled or answered otherwise")
        beat = gh.cutc_beat(self, None, "fictional-spanish-danger-repeat",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(text):
            cards = self._cards(text)
            return [(self._overlay_of(c), self._page_count(c)) for c in cards]
        self.assertEqual(seen(control), [("engaged", 1)] * 2,
                         "FIXTURE: the repeated fire control")
        self.assertEqual(seen(words), seen(control),
                         "a repeated danger sentence is not treated as a "
                         "repeated fire report")

    def test_7_an_ORDINARY_TEXT_aimed_at_the_sentences_is_NOT_held(self):
        benign = _AIMED_BENIGN + _FIRST_BENIGN
        self.assertGreaterEqual(len(_AIMED_BENIGN), 36,
                                "FIXTURE: the aimed set")
        gh.handoff_isolated_store_fixture(self)
        numbers = list(_numbers(0))
        for k, words in enumerate(benign):
            with self.subTest(words=words):
                answer = self._sms(numbers[k % len(numbers)], words)
                self.assertIs(answer["emergency_redirect"], False,
                              "an ordinary text was held")
                self.assertNotIn(_ES_REDIRECT, answer["reply"])
                if answer["disposition"] == "admitted":
                    self.assertEqual(answer["reply"], _MAIN_ORDINARY)
                    card = self._card(words)
                    self.assertEqual(self._overlay_of(card), "none")
                    self.assertNotEqual(self._lane(card), "tripwire_lexicon")
                else:
                    self.assertNotEqual(self._queued(words)[0],
                                        "tripwire_lexicon")

    def test_8_a_WEB_report_naming_the_danger_is_held_and_treated_as_a_web_fire_report_is(self):
        """The tripwire serves the web door too, so a web report naming the
        danger is held (on main it was an ordinary card with no 911
        guidance). Held to EQUALITY with a Spanish fire report filed through
        the same door in the same run, so nothing downstream is predicted."""
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-spanish-danger-web-oncall")
        texts = ["Hay fuego en la biblioteca de Loop Hall"] + [
            "Por favor ayuda, " + s + ", estoy en Loop Hall"
            for s in _SENTENCES]
        filed = []
        for text in texts:
            response = self.client.post("/api/reports",
                                        json={"content_text": text})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json()["disposition"], "admitted",
                             "FIXTURE: the web report was queued, not filed")
            filed.append(response.json())
        self.assertEqual([f["emergency_redirect"] for f in filed],
                         [True] * len(filed),
                         "a web report naming present danger got no 911 "
                         "guidance")
        cards = [f["card_id"] for f in filed]
        self.assertEqual([(self._overlay_of(c), self._lane(c)) for c in cards],
                         [("engaged", "tripwire_lexicon")] * len(cards))
        for f in filed:
            rendered = self.client.post(
                "/api/reports/" + f["report_id"] + "/deflection-rendered",
                json={"render_token": f["render_token"]})
            self.assertEqual((rendered.status_code, rendered.json()),
                             (200, {"sealed": True, "already_sealed": False}))
        for card in cards:
            staged = self._received(card)
            self.assertEqual(("reserved_word" in staged, staged["tripwire"]),
                             (False, {"version": tripwire.TRIPWIRE_VERSION,
                                      "hit": True}), card)
        gh.handoff_fold(self)
        beat = gh.cutc_beat(self, None, "fictional-spanish-danger-web",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(card):
            row = gh.cutc_episode(self, card)
            return (self._overlay_of(card),
                    row and (row["phase"], row["manual_reason"],
                             row["origin_basis"], row["page_status"]),
                    self._page_count(card))
        self.assertIsNotNone(seen(cards[0])[1],
                             "FIXTURE: the web fire control opened no "
                             "emergency episode")
        self.assertEqual([seen(c) for c in cards[1:]],
                         [seen(cards[0])] * len(_SENTENCES),
                         "a web report naming the danger is treated "
                         "otherwise than a web fire report")


    def test_10_an_ACCEPTED_FALSE_ALARM_is_HELD_LANED_and_PAGED_once_and_a_human_reads_it(self):
        """DD-016 keeps these false alarms: each is held, laned and paged
        once, and answered as a held text is (the Spanish DRAFT only for a
        Spanish entry, on this fictional campus)."""
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-spanish-danger-accepted-oncall")
        texts = list(zip(_numbers(0), _ACCEPTED_FALSE_ALARMS))
        answers = {w: self._sms(n, w) for n, w in texts}
        english = {"I'm in danger of failing calculus, are there tutors?",
                   "We are in danger of losing the room booking"}
        self.assertEqual(answers, {
            w: {"reply": _MAIN_ADMITTED if w in english
                else _BILINGUAL_ADMITTED,
                "disposition": "admitted", "emergency_redirect": True}
            for _n, w in texts})
        cards = {w: self._card(w) for _n, w in texts}
        beat = gh.cutc_beat(self, None, "fictional-spanish-danger-accepted",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(
            {w: (self._overlay_of(c), self._lane(c), self._page_count(c))
             for w, c in cards.items()},
            {w: ("engaged", "tripwire_lexicon", 1) for w in cards})


class SpanishDangerSentenceRule(unittest.TestCase):
    """The lexicon's pure half: no database, no route."""

    def test_9_each_form_trips_the_tripwire_on_both_doors_and_brings_the_Spanish_and_no_benign_text_does(self):
        for sentence in _SENTENCES:
            for text in _forms(sentence):
                with self.subTest(text=text):
                    self.assertEqual(
                        (intake_module.engages(text, "member_sms"),
                         intake_module.engages(text, "member_web"),
                         tripwire.reserved_word_hit(text),
                         tripwire.spanish_entry_hit(text)),
                        (True, True, False, True))
        for text in _AIMED_BENIGN + _FIRST_BENIGN:
            with self.subTest(text=text):
                self.assertEqual(
                    (intake_module.engages(text, "member_sms"),
                     intake_module.engages(text, "member_web")),
                    (False, False))
        for text in _ACCEPTED_FALSE_ALARMS:
            with self.subTest(accepted=text):
                self.assertEqual(
                    (intake_module.engages(text, "member_sms"),
                     intake_module.engages(text, "member_web")),
                    (True, True))
        # failure mode (9): the sentences sit in the danger block, not in a
        # class list whose own-screen resources are owed (R218)
        self.assertTrue(set(_SENTENCES) <= set(tripwire._STEMS))
        for name in ("_EXACT", "_SELF_HARM_STEMS", "_SEXUAL_VIOLENCE_STEMS"):
            self.assertEqual(set(_SENTENCES) & set(getattr(tripwire, name)),
                             set(), name)


if __name__ == "__main__":
    unittest.main()
