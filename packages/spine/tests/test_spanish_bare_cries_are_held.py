"""Issue 1068: a bare Spanish cry for help by text is held and paged, as the
English one is (delegated decision DD-012, widening ruling 127 as ruling 349
widened it; the reply is ruling 348's bilingual DRAFT, as issue 535's slice 1
sends it).

A text that is only EMERGENCIA, URGENTE, AUXILIO, SOCORRO or AYUDA is read
as the English bare words are read: the same token rule, after the same fold
(case, accents, compatibility forms), with the opening marks of Spanish
punctuation (¡ ¿) as punctuation. EMERGENCIA and URGENTE join EMERGENCY and
URGENT; AUXILIO, SOCORRO and AYUDA join HELP. So a body mixing the two
classes ("EMERGENCIA AYUDA") is not held, exactly as "EMERGENCY HELP" is not
on main: widening to it is the founder's open question, not this change's.
None of the five stands "anywhere": inside a longer text each stays with the
danger tripwire, as ruling 127 keeps EMERGENCY and URGENT.

Failure modes, each with its witness below:
(1) a person who texts only one of the five words, in any dress, gets an
    ordinary English receipt and an ordinary card: no hold, no lane, no page
    (tests 1 to 5, one word each, each on its own fictional campus);
(2) she is held but told in English only on a fictional campus, or told in
    Spanish that is not slice 1's words and mark (tests 1 to 5, 7);
(3) unseated Spanish reaches a campus that is not fictional, or the hold
    there depends on the campus flag (test 6);
(4) past the rate cap the cry waits behind ordinary rows, or its queued
    reply says "received" in one language and "queued" in the other, or the
    drained card is not held or not paged (test 7);
(5) a fault reading the campus flag loses the report or the English reply
    (test 8);
(6) an ordinary Spanish facilities, housing or scheduling text that uses one
    of the five words inside a sentence, or a name or a street called
    Socorro, is held: a false alarm the ruling did not choose (test 9);
(7) the rule reaches the web, which ruling 127 does not name (test 10);
(8) the token rule is widened past the English one: a mixed body, a word
    glued into another, a dotted form, a plural, or a signature line is held
    (test 11, no database);
(9) a text held for 911 or SOS that also carries a cry as its own word gets
    English only, or a held text with no Spanish word gains the Spanish
    (test 12; and test 7's English control, queued).

Through the public entries only: `POST /webhooks/sms/inbound`,
`POST /api/reports`, the console's queue, the intake worker's drain and the
worker's signed beat. Each database test runs on its own fictional campus
(`gh.handoff_isolated_store_fixture`); no wall clock, no sleep. Fictional
campuses, contacts and 555-01xx numbers only. Main's English reply is written
out below (cf3634b8, app.py:315-317 and :1211-1228), so a change to it is
seen rather than compared with itself.
"""
import importlib
import json
import logging
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake import intake as intake_module  # noqa: E402
from packages.spine.intake import tripwire  # noqa: E402
from packages.spine.pii import ALLOWED_PHONE  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests import test_overlay_release as orl  # noqa: E402

# main cf3634b8, byte for byte.
_EN_REDIRECT = ("If this is an emergency, call 911 or campus safety now — "
                "do not wait for this channel. Your report was still received.")
_EN_SAFETY = "If this is an emergency, call 911 or campus safety now."
_EN_RECEIVED = "Your report was received."
_EN_QUEUED = "Your report was received and is queued — not yet processed."
_MAIN_ADMITTED = _EN_REDIRECT + " " + _EN_RECEIVED
_MAIN_QUEUED = _EN_REDIRECT + " " + _EN_QUEUED
_MAIN_ORDINARY = _EN_RECEIVED + " " + _EN_SAFETY

# Slice 1's DRAFT words (ruling 348) and ruling 69's mark, as slice 1 sends
# them for a Spanish danger word. No new sentence.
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

_CRIES = ("emergencia", "urgente", "auxilio", "socorro", "ayuda")

#: The stressed vowel written with an accent, as a hurried writer may put one
#: (none of the five carries an accent in standard spelling).
_ACCENTED = {"emergencia": "emergéncia", "urgente": "urgénte",
             "auxilio": "auxílio", "socorro": "socórro", "ayuda": "ayúda"}


def _forms(word):
    """The dresses of one word: upper, lower, capitalised, accented, the
    Spanish opening marks, closing punctuation, surrounding white space."""
    up, cap = word.upper(), word.capitalize()
    return (up, word, cap, _ACCENTED[word].upper(), "¡" + up + "!",
            "¿" + word + "?", cap + ".", "  " + up + "  ", "\t" + cap + "\n",
            "¡¡" + _ACCENTED[word] + "!!")


#: Ordinary Spanish texts that carry one of the five words, or a word built
#: on one, inside more text: maintenance, housing, scheduling, money, a
#: person's name, a street, "primeros auxilios", "ayuda" as a noun and as a
#: verb. Each is proved, as a FIXTURE line, not to trip main's danger
#: tripwire, so a hold could only come from this change.
_BENIGN = (
    "Necesito ayuda con el aire acondicionado del cuarto",
    "¿Me pueden ayudar? La llave del baño gotea",
    "Gracias por la ayuda con la mudanza de ayer",
    "La ayuda financiera de la residencia no ha llegado",
    "Busco ayuda para mover un escritorio al tercer piso",
    "Pido ayuda con la tarea de cálculo",
    "La mesa de ayuda no contesta el teléfono",
    "Ayuda con el horario de clases, por favor",
    "Ayuda: ¿cómo cambio mi contraseña del portal?",
    "Ayúdame a reservar la sala de estudio para mañana",
    "Ayudante de laboratorio busca a quien perdió una chaqueta",
    "Necesito ayuda urgente con la beca",
    "El botiquín de primeros auxilios del laboratorio está vacío",
    "Faltan vendas en la caja de primeros auxilios del gimnasio",
    "Curso de primeros auxilios el martes en la biblioteca",
    "El auxilio económico para libros se paga el viernes",
    "La auxiliar de limpieza no vino hoy al edificio norte",
    "La ayuda de vivienda y el auxilio de transporte se pagan juntos",
    "Socorro Pérez dejó su mochila en la recepción",
    "María del Socorro pregunta por el horario de la lavandería",
    "Gracias, Socorro, por la ayuda",
    "El bache de la calle Socorro sigue sin arreglar",
    "La parada del autobús en avenida Socorro no tiene luz",
    "¿Dónde se instala el puesto de socorro de la feria del campus?",
    "Socorrista de la piscina: ¿cuál es el horario de verano?",
    "La salida de emergencia del pasillo B tiene el letrero apagado",
    "La luz de emergencia de la escalera parpadea",
    "Simulacro de emergencia el jueves: ¿a qué hora empieza?",
    "El plan de emergencia del edificio no está en el tablero",
    "Emergencias médicas del campus cambió de oficina",
    "No es urgente, pero la ventana del aula no cierra bien",
    "Pedido urgente de papel para la impresora de la oficina",
    "Urgente: cambiar el foco del pasillo antes del examen",
    "Es urgente arreglar la cerradura del casillero",
    "URGENTE la impresora del tercer piso no imprime",
    "El elevador de Loop Hall hace un ruido raro",
    "Se fue el agua caliente en la residencia norte",
    "Hay una fuga de agua debajo del lavabo",
    "La calefacción no prende en el salón doce",
    "¿A qué hora abre la cafetería el sábado?",
    "Quiero cambiar mi cita con el consejero al viernes",
    "La reunión del comité se movió a las tres",
    "Se rompió una silla en el auditorio",
    "El wifi de la biblioteca está muy lento",
    "Hay basura acumulada junto al contenedor del patio",
    "La lámpara del pasillo de Cedar Hall está fundida",
)


def _numbers(first):
    """555-01xx numbers, one per text, starting at 01`first`; each is checked
    against the fiction range the register reads (`pii.ALLOWED_PHONE`)."""
    for n in range(first, 100):
        number = "+1201555" + "01%02d" % n
        assert ALLOWED_PHONE.search(number.encode()), "not a fictional number"
        yield number


class SpanishBareCriesAreHeldAndPaged(unittest.TestCase):
    _authority = living.LivingLoop._authority
    _overlay_of = orl.SmsDistressCardIsSeenByTheHumanOnCall._overlay_of

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _post(self, number, words, client=None):
        return (client or self.client).post("/webhooks/sms/inbound", json={
            "from_number": number, "body": words})

    def _sms(self, number, words):
        response = self._post(number, words)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _card(self, words):
        rows = self.conn.execute(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s", (db_util.TENANT, words)).fetchall()
        self.assertEqual(len(rows), 1,
                         f"FIXTURE: {words!r} was not filed once on this campus")
        return rows[0][0]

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

    def _every_dress_is_held_laned_sealed_answered_and_paged(self, word, first):
        """One word in every dress, through the webhook, on its own fictional
        campus; then one signed beat of the worker."""
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-spanish-cry-oncall")
        texts = list(zip(_numbers(first), _forms(word)))
        answers = [self._sms(number, words) for number, words in texts]
        # 1. the hold's own answer, first: the reply's flag
        self.assertEqual([a["emergency_redirect"] for a in answers],
                         [True] * len(texts),
                         f"a texted bare {word!r} got an ordinary receipt: "
                         "a machine answered and no human was told")
        # 2. the reply: main's English 911 reply, then slice 1's Spanish
        for (_number, words), answer in zip(texts, answers):
            self.assertEqual(answer, {"reply": _BILINGUAL_ADMITTED,
                                      "disposition": "admitted",
                                      "emergency_redirect": True}, words)
        # 3. the card: held, in the emergency lane
        cards = [self._card(words) for _number, words in texts]
        self.assertEqual([(self._overlay_of(c), self._lane(c)) for c in cards],
                         [("engaged", "tripwire_lexicon")] * len(cards))
        # 4. the record: the reserved-word verdict, never the word
        for card in cards:
            staged = self._received(card)
            self.assertEqual(
                (staged.get("reserved_word"), staged["tripwire"]["hit"]),
                ({"version": tripwire.RESERVED_WORD_VERSION, "hit": True},
                 False), card)
            self.assertNotIn(word, json.dumps(staged).lower())
        # 5. the console's queue: the emergency lane
        gh.handoff_login(self)
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        lanes = {r["card_id"]: r["intake_priority"]
                 for r in queue.json()["rows"]}
        self.assertEqual([lanes.get(c) for c in cards],
                         ["tripwire_lexicon"] * len(cards))
        # 6. one signed beat pages each card once; no sender number in a page
        beat = gh.cutc_beat(self, None, "fictional-spanish-cry-" + word,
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

    def test_1_a_texted_bare_EMERGENCIA_in_every_dress_is_held_laned_answered_and_paged(self):
        self._every_dress_is_held_laned_sealed_answered_and_paged(
            "emergencia", 10)

    def test_2_a_texted_bare_URGENTE_in_every_dress_is_held_laned_answered_and_paged(self):
        self._every_dress_is_held_laned_sealed_answered_and_paged(
            "urgente", 20)

    def test_3_a_texted_bare_AUXILIO_in_every_dress_is_held_laned_answered_and_paged(self):
        self._every_dress_is_held_laned_sealed_answered_and_paged(
            "auxilio", 30)

    def test_4_a_texted_bare_SOCORRO_in_every_dress_is_held_laned_answered_and_paged(self):
        self._every_dress_is_held_laned_sealed_answered_and_paged(
            "socorro", 40)

    def test_5_a_texted_bare_AYUDA_in_every_dress_is_held_laned_answered_and_paged(self):
        self._every_dress_is_held_laned_sealed_answered_and_paged(
            "ayuda", 50)

    def test_6_on_a_campus_that_is_NOT_FICTIONAL_the_cry_is_held_and_the_reply_is_mains(self):
        gh.handoff_isolated_store_fixture(self)
        flip = ("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s "
                "RETURNING tenant_id")
        self.assertIsNotNone(self.conn.execute(
            flip, (False, db_util.TENANT)).fetchone(), "FIXTURE: no campus")
        self.addCleanup(self.conn.execute, flip, (True, db_util.TENANT))
        words = [w.upper() for w in _CRIES]
        answers = [self._sms(n, w) for n, w in zip(_numbers(60), words)]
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
        self._to_cap("+12015550166")
        queued = "SOCORRO"
        answer = self._sms("+12015550167", " " + queued)
        self.assertEqual(answer, {"reply": _MAIN_QUEUED,
                                  "disposition": "queued",
                                  "emergency_redirect": True})
        self.assertEqual(self._queued(" " + queued),
                         ("tripwire_lexicon", None))

    def test_7_PAST_the_CAP_each_cry_waits_beside_EMERGENCY_both_halves_say_queued_and_it_drains_held_and_paged(self):
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-spanish-cry-queued-oncall")
        self._to_cap("+12015550170")
        control = "EMERGENCY"
        self.assertEqual(self._sms("+12015550171", control), {
            "reply": _MAIN_QUEUED, "disposition": "queued",
            "emergency_redirect": True}, "FIXTURE: the English control")
        lane = self._queued(control)
        self.assertEqual(lane, ("tripwire_lexicon", None),
                         "FIXTURE: the English control's lane")
        words = ["¡" + w.upper() + "!" for w in _CRIES]
        answers = [self._sms(n, w) for n, w in zip(_numbers(72), words)]
        self.assertEqual([self._queued(w) for w in words], [lane] * len(words),
                         "a queued Spanish cry waits behind ordinary rows "
                         "while EMERGENCY waits first")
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
                         "a drained Spanish cry is not held")
        beat = gh.cutc_beat(self, None, "fictional-spanish-cry-queued",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual([self._page_count(c) for c in cards],
                         [1] * len(cards))

    def test_8_a_FAULT_reading_the_campus_flag_keeps_the_hold_the_report_and_the_English_reply(self):
        gh.handoff_isolated_store_fixture(self)
        from fastapi.testclient import TestClient
        strict = TestClient(self.api.app)  # an unhandled error surfaces
        self.addCleanup(strict.close)
        kept, log = [], logging.getLogger(self.api.__name__)
        keep = logging.Handler()
        keep.emit = lambda record: kept.append(record.getMessage())
        log.addHandler(keep)
        self.addCleanup(log.removeHandler, keep)
        with mock.patch("packages.spine.ride_back._fictional",
                        side_effect=psycopg.OperationalError(
                            "fictional fault")):
            response = self._post("+12015550180", "AYUDA", client=strict)
        self.assertEqual((response.status_code, response.json()),
                         (200, {"reply": _MAIN_ADMITTED,
                                "disposition": "admitted",
                                "emergency_redirect": True}))
        self.assertEqual(self._overlay_of(self._card("AYUDA")), "engaged")
        said = [m for m in kept if "AYUDA" in m or "+12015550180" in m]
        self.assertEqual(said, [], "a log line names her words or number")

    def test_9_an_ORDINARY_SPANISH_TEXT_carrying_a_cry_inside_it_is_NOT_held(self):
        self.assertGreaterEqual(len(_BENIGN), 40, "FIXTURE: the benign set")
        for words in _BENIGN:
            self.assertIs(tripwire.tripwire_hit(words), False,
                          f"FIXTURE: main's danger tripwire fires on {words!r}")
        gh.handoff_isolated_store_fixture(self)
        numbers = list(_numbers(0))
        for k, words in enumerate(_BENIGN):
            with self.subTest(words=words):
                answer = self._sms(numbers[k % len(numbers)], words)
                self.assertIs(answer["emergency_redirect"], False,
                              "an ordinary Spanish text was held")
                self.assertNotIn(_ES_REDIRECT, answer["reply"])
                if answer["disposition"] == "admitted":
                    self.assertEqual(answer["reply"], _MAIN_ORDINARY)
                    card = self._card(words)
                    self.assertEqual(self._overlay_of(card), "none")
                    self.assertNotEqual(self._lane(card), "tripwire_lexicon")
                else:
                    self.assertNotEqual(self._queued(words)[0],
                                        "tripwire_lexicon")

    def test_10_a_WEB_report_that_is_ONLY_a_cry_is_NOT_held_the_ruling_names_texts(self):
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
            "VALUES(%s,%s)", (db_util.TENANT, "fictional-spanish-web-oncall"))
        filed = []
        for word in _CRIES:
            text = word.upper()
            self.assertIs(tripwire.tripwire_hit(text), False,
                          f"FIXTURE: the danger tripwire fires on {text!r}")
            response = self.client.post("/api/reports",
                                        json={"content_text": text})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json()["disposition"], "admitted",
                             "FIXTURE: the web report was queued, not filed")
            filed.append(response.json())
        cards = [f["card_id"] for f in filed]
        self.assertEqual([self._overlay_of(c) for c in cards],
                         ["none"] * len(cards),
                         "a web report was held for a word the rule gives "
                         "only to texts")
        self.assertEqual([f["emergency_redirect"] for f in filed],
                         [False] * len(cards))
        for card in cards:
            staged = self._received(card)
            self.assertEqual(("reserved_word" in staged,
                              staged["tripwire"]["hit"]), (False, False), card)
        gh.cutc_beat(self, None, "fictional-spanish-cry-web")
        self.assertEqual(gh.cutc_pages(self), [])

    def test_12_a_HELD_text_with_a_cry_as_its_own_word_gets_the_Spanish_and_one_without_gets_mains(self):
        gh.handoff_isolated_store_fixture(self)
        cases = (
            ("911 ayuda", _BILINGUAL_ADMITTED),
            ("Socorro, SOS", _BILINGUAL_ADMITTED),
            ("SOS en el pasillo de Loop Hall", _MAIN_ADMITTED),
            ("EMERGENCY", _MAIN_ADMITTED),
        )
        for number, (words, reply) in zip(_numbers(84), cases):
            with self.subTest(words=words):
                self.assertEqual(self._sms(number, words),
                                 {"reply": reply, "disposition": "admitted",
                                  "emergency_redirect": True})
                self.assertEqual(self._overlay_of(self._card(words)),
                                 "engaged")


#: (channel, text, held). Mirrors main's `_RESERVED_WORD_CASES` for the
#: English words (test_sms_inbound), row for row where Spanish has the row.
_SPANISH_CASES = (
    # HELD: every word a cry of one class, or 911 or SOS apart
    ("member_sms", "AYUDA AYUDA", True),
    ("member_sms", "socorro auxilio", True),
    ("member_sms", "Ayuda, socorro!", True),
    ("member_sms", "emergencia urgente", True),
    ("member_sms", "EMERGENCY EMERGENCIA", True),
    ("member_sms", "HELP AYUDA", True),
    ("member_sms", "ＡＹＵＤＡ", True),
    ("member_sms", "ayuda_", True),
    ("member_sms", "911 ayuda", True),
    ("member_sms", "SOCORRO SOS", True),
    # NOT HELD: the two classes mixed, as EMERGENCY HELP is not held
    ("member_sms", "EMERGENCIA AYUDA", False),
    ("member_sms", "AYUDA EMERGENCIA", False),
    ("member_sms", "URGENTE SOCORRO", False),
    ("member_sms", "EMERGENCY AYUDA", False),
    ("member_sms", "HELP EMERGENCIA", False),
    # NOT HELD: within more text, glued, dotted, plural, or a signature
    ("member_sms", "ayuda por favor", False),
    ("member_sms", "AYUDA\nEnviado desde mi teléfono", False),
    ("member_sms", "ayudas", False),
    ("member_sms", "ayudame", False),
    ("member_sms", "A.Y.U.D.A.", False),
    ("member_sms", "A Y U D A", False),
    ("member_sms", "EMERGENCIAS", False),
    ("member_sms", "socorrista", False),
    ("member_sms", "auxiliar", False),
    ("member_sms", "urgentemente", False),
    ("member_sms", "¡", False),
    # THE WEB IS UNTOUCHED
    ("member_web", "AYUDA", False),
    ("member_web", "EMERGENCIA", False),
    ("member_web", "SOCORRO", False),
)


class SpanishCryRule(unittest.TestCase):
    """The rule's pure half: no database, no route."""

    def test_11_the_token_rule_reads_a_Spanish_cry_as_it_reads_an_English_one(self):
        for word in _CRIES:
            for text in _forms(word):
                with self.subTest(text=text):
                    self.assertIs(intake_module.engages(text, "member_sms"),
                                  True)
        for channel, text, held in _SPANISH_CASES:
            with self.subTest(channel=channel, text=text):
                self.assertIs(intake_module.engages(text, channel), held)


if __name__ == "__main__":
    unittest.main()
