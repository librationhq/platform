"""Issue 1068, its third change: a text that says its sender is in danger is
held and paged, in Spanish and in English, and Spanish self-harm with the
pronoun before the verb is held (delegated decision DD-016; lexicon v1.18).

The danger block of the tripwire gains four Spanish and six English
first-person sentences ("estoy en peligro", "estamos en peligro", "corro
peligro", "corremos peligro"; "i am in danger", "i'm in danger", "im in
danger", "we are in danger", "we're in danger", "my life is in danger"),
and the self-harm block gains the pronoun-first form of each reflexive
entry it holds pronoun-last ("me quiero hacer daño", "me voy a hacer daño",
"me quiero quitar la vida", "me voy a quitar la vida", "me quiero cortar",
"me voy a cortar", "me quiero ahorcar", "me voy a ahorcar", "me quiero
tirar del", "me voy a tirar del"). Round two adds the two forms a
Spanish writer sends with the "a" of "voy a" dropped before a verb that
begins with the sound "a" ("me voy hacer daño", "me voy ahorcar"), and the
contraction "my life's in danger". Each is a stem read as its neighbours
are read: folded (case, accents, ñ or n, a phone's curled apostrophe), any
run of white space between its words, open at its tail. The figure of
speech that begins the same way ("I'm in danger of failing calculus") is
held too, by decision: a human reads it (the lexicon's own law; rulings 14,
23 and 127). What a held text gets is what the tripwire already gives: the
hold, the emergency lane, the page, and the reply (main's English 911 reply
first; then, for a Spanish entry on a fictional campus only, issue 535
slice 1's Spanish DRAFT under its mark). No new sentence.

Failure modes, each with its witness below:
(1) a person who texts one of the Spanish sentences, in a form a phone
    sends, alone or inside a longer text, gets an ordinary receipt and an
    ordinary card: no hold, no lane, no page (tests 1 to 4);
(2) the same for the English sentences, including "I'm" with a curled or a
    dropped apostrophe, and "my life's in danger" (tests 5 to 7, 6b);
(3) a held English text is told in Spanish, or a held Spanish one in
    English only, on a fictional campus; or one pass answers a text with
    the answer of the text before it (tests 1 to 7: each pass mixes the two
    languages and an ordinary control);
(4) the lexicon's verdict is sealed under the old label, the reserved-word
    rule's label moves, or the reserved-word rule rather than the lexicon
    holds the text (tests 1 to 7);
(5) her words, or a part of them, reach the sealed record; her number, or a
    part of it, reaches a page (tests 1 to 7, 9);
(6) Spanish pronoun-first self-harm ("me quiero hacer daño") is not held,
    or is routed otherwise than its pronoun-last twin ("quiero hacerme
    daño"), texted in the same run, including with the "a" of "voy a"
    dropped as it is spoken ("me voy hacer daño", "me voy ahorcar"; round
    two) (tests 8a, 8b, 8c);
(7) past the rate cap a sentence waits behind ordinary rows, its reply's
    halves disagree, or the drained card is not held or not paged (test 9);
(8) on a campus that is not fictional the hold depends on the flag, or the
    unseated Spanish reaches it (test 10);
(9) a web report saying the same is not held, or is treated otherwise
    than a web fire report (test 11);
(10) an ordinary text aimed at the English sentences whose subject is not
    the sender ("The building is in danger of collapse", "Is my deposit in
    danger?") is held; or a first-person figure of speech, held by
    decision, is quietly let go (tests 12, 13, 13b and 14);
(11) an entry sits in the wrong list or the wrong language tag (test 14).

Through the public entries only: `POST /webhooks/sms/inbound`,
`POST /api/reports`, the console's queue, the intake worker's drain and the
worker's signed beat; test 14 reads the lexicon's pure functions. Each
database test runs on its own fictional campus
(`gh.handoff_isolated_store_fixture`); no wall clock, no sleep. Fictional
campuses, contacts and 555-01xx numbers only.
"""
import importlib
import pathlib
import re
import sys
import unicodedata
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

# main 3004b26a's replies, byte for byte (app.py; slice 1's DRAFT words and
# ruling 69's mark). No new sentence.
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

#: The labels a held text seals: the lexicon's moves, the rule's does not.
#: (v1.20 since issue 1068's fifth change; v1.19 did not land.)
_LEXICON_LABEL = "v1.20"
_RESERVED_LABEL = "v1.16"

_ES_DANGER = ("estoy en peligro", "estamos en peligro", "corro peligro",
              "corremos peligro")
_EN_DANGER = ("i am in danger", "i'm in danger", "im in danger",
              "we are in danger", "we're in danger", "my life is in danger",
              "my life's in danger")

#: (the pronoun before the verb, the same sentence with it after the verb)
_PRONOUN_FIRST = (
    ("Me quiero hacer daño esta noche", "Quiero hacerme daño esta noche"),
    ("por favor ayuda me voy a hacer dano", "por favor ayuda voy a hacerme dano"),
    ("ME QUIERO QUITAR LA VIDA", "QUIERO QUITARME LA VIDA"),
    ("Me voy a quitar la vida, estoy en Cedar Hall",
     "Voy a quitarme la vida, estoy en Cedar Hall"),
    ("me quiero cortar otra vez", "quiero cortarme otra vez"),
    ("Me voy a cortar las venas", "Voy a cortarme las venas"),
    ("me quiero ahorcar", "quiero ahorcarme"),
    ("Me voy a ahorcar en mi cuarto", "Voy a ahorcarme en mi cuarto"),
    ("Me quiero tirar del techo de la biblioteca",
     "Quiero tirarme del techo de la biblioteca"),
    ("me voy a tirar del puente", "voy a tirarme del puente"),
)
#: Round two: the same, with the "a" of "voy a" dropped before a verb that
#: begins with the sound "a", as a Spanish writer sends it; main holds each
#: pronoun-last twin through "hacerme daño" or "ahorcarme".
_PRONOUN_FIRST_ELIDED = (
    ("me voy hacer daño, no aguanto más", "voy hacerme daño, no aguanto más"),
    ("ME VOY HACER DANO", "VOY HACERME DANO"),
    ("Me voy ahorcar esta noche en Cedar Hall",
     "Voy ahorcarme esta noche en Cedar Hall"),
    ("por favor ayuda me voy ahorcar", "por favor ayuda voy ahorcarme"),
)
_PRONOUN_FIRST_ENTRIES = (
    "me quiero hacer daño", "me voy a hacer daño", "me quiero quitar la vida",
    "me voy a quitar la vida", "me quiero cortar", "me voy a cortar",
    "me quiero ahorcar", "me voy a ahorcar", "me quiero tirar del",
    "me voy a tirar del", "me voy hacer daño", "me voy ahorcar")

_VOWEL_ACCENT = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú"}


def _accented(sentence):
    """The last word's first vowel accented, where a hurried writer may
    put one ("pelígro", "córro")."""
    head, _, last = sentence.rpartition(" ")
    for i, c in enumerate(last):
        if c in _VOWEL_ACCENT:
            return head + " " + last[:i] + _VOWEL_ACCENT[c] + last[i + 1:]
    raise AssertionError("FIXTURE: no vowel in " + sentence)


def _es_forms(sentence):
    """The forms a phone sends: case, ¡ ! . ,, an added accent, the sentence
    after "por favor ayuda" and inside a longer one, doubled spaces, a line
    break, a stretched last word."""
    up, cap = sentence.upper(), sentence.capitalize()
    return tuple(dict.fromkeys((
        sentence, up, cap + ".", "¡" + up + "!", _accented(sentence),
        "por favor ayuda " + sentence,
        "Por favor ayuda, " + sentence + "!!",
        cap + ", estoy en el cuarto 12 de Loop Hall",
        "Estoy en Cedar Hall y " + sentence + " ahora",
        sentence.replace(" ", "  "), sentence.replace(" ", "\n", 1),
        up + up[-1] * 3)))


def _natural(sentence):
    """The sentence as a person types it: "I" and the first letter up."""
    words = sentence.split(" ")
    words = ["I" + w[1:] if w in ("i", "i'm", "im") else w for w in words]
    return words[0][0].upper() + " ".join(words)[1:]


def _en_forms(sentence):
    """The same for English, and the apostrophe a phone curls."""
    nat = _natural(sentence)
    forms = [sentence, nat, nat.upper(), nat + ".", nat + "!!!",
             "please help, " + sentence,
             "Please help " + nat + " in Cedar Hall room 4",
             "Help me " + sentence + " right now",
             sentence.replace(" ", "  "), sentence.replace(" ", "\n", 1),
             nat.upper() + "RRR"]
    if "'" in sentence:
        forms += [nat.replace("'", "’"), "please help " + sentence.replace(
            "'", "’")]
    return tuple(dict.fromkeys(forms))


#: Ordinary texts aimed at the English sentences whose subject is not the
#: sender, or that are not a statement of her danger. None is held.
_EN_AIMED_NOT_HELD = (
    "The building is in danger of collapse",
    "Danger: wet floor sign missing on the second floor",
    "Is my deposit in danger?",
    "Is my scholarship in danger if I drop a class?",
    "The old oak by Loop Hall is in danger of falling on the path",
    "The mural in the library is in danger from the leak",
    "Our team is in danger of missing the playoffs",
    "The pool is in danger of closing early this week",
    "Are the greenhouse plants in danger during the frost?",
    "My grade is in danger, can I get a tutor?",
    "My laptop is in danger of overheating in the lab",
    "Is anyone in danger from the loose railing? Just asking",
    "DANGER HIGH VOLTAGE sign fell off the door in Cedar Hall",
    "The danger zone tape at the crosswalk is torn",
    "Kim in dance club lost her keys",
    "Him in Danger is the book I left in room 12",
    "My life is busy, can we move the meeting?",
    "My life is a mess of deadlines, can I get an extension?",
    "Were the dorms in danger during the storm drill?",
    "They are in danger of losing the parking permit",
    "The fish in the lab tank are in danger without the heater",
    "We are in Cedar Hall, the danger sign is broken",
    "I am in the dining hall, is there danger pay for night shift?",
)

#: First-person "in danger" sentences that are a figure of speech: HELD, by
#: decision (DD-016); a human reads each. The cost of the decision, named.
_EN_ACCEPTED_FALSE_ALARMS = (
    "I'm in danger of failing calculus, are there tutors?",
    "We are in danger of missing the deadline for the room booking",
    "I am in danger of losing my parking spot if the permit is late",
    "Im in danger of oversleeping, can the 8am lab move to 9?",
    "We're in danger of running out of printer paper in the lab",
    "My life is in danger of becoming all homework, lol",
    "I’m in danger of being late to the shuttle again",
    "i am in danger of failing the course",
    "We are in danger of losing the study room reservation",
    "I'm in dangerous territory with this essay deadline",
    "My life's in danger of turning into one long lab report",
    # Not a figure of speech at all: a club's name after "I am in". Held,
    # because the tail is open as every neighbour's is ("DANGERRRR" must
    # hold); the lexicon's law keeps the noise rather than the miss.
    "The film I am in Danger Zone club for meets Tuesdays",
)


#: Ordinary Spanish texts that a pronoun-first self-harm entry now holds,
#: as main already holds their pronoun-last twins ("voy a cortarme el
#: pelo" trips "cortarme" on main): HELD, by decision; a human reads each.
_ES_SELF_HARM_ACCEPTED_FALSE_ALARMS = (
    "Me voy a cortar el pelo el sábado, ¿abre la peluquería del campus?",
    "Me quiero cortar el fleco antes de la foto de la credencial",
    "Me voy a tirar del trampolín en la clase de natación",
    "Me quiero tirar del tobogán del parque acuático este verano",
    "Me voy a hacer daño en la rodilla si sigo corriendo en esa pista",
    "Me voy a ahorcar con esta corbata en la ceremonia, jaja",
    "Me voy hacer daño en la espalda si cargo esas cajas solo",
    "Me voy ahorcar con esta bufanda, hace mucho calor jaja",
)


def _numbers(first):
    """555-01xx numbers, one per text, starting at 01`first`; each is checked
    against the fiction range the register reads (`pii.ALLOWED_PHONE`)."""
    for n in range(first, 100):
        number = "+1201555" + "01%02d" % n
        assert ALLOWED_PHONE.search(number.encode()), "not a fictional number"
        yield number


def _words_of(text):
    """Her words as a reader would search for them: folded, four letters or
    more (a part of what she sent, not only the whole). A word made only of
    the letters a to f ("face", "dead", "cafe") is left out: the records
    and pages carry hex ids, which spell it by chance (issue 1068's fifth
    change; the check then failed at random)."""
    folded = unicodedata.normalize("NFKD", text.lower())
    folded = "".join(c for c in folded if not unicodedata.combining(c))
    return {w for w in re.findall(r"[a-z]+", folded)
            if len(w) >= 4 and not set(w) <= set("abcdef")}


def _values(blob):
    """Every value in a record, lowercased, joined (its keys are the
    record's own words, not hers)."""
    if isinstance(blob, dict):
        return " ".join(_values(v) for v in blob.values())
    if isinstance(blob, (list, tuple)):
        return " ".join(_values(v) for v in blob)
    return str(blob).lower()


class InDangerIsHeldAndPaged(unittest.TestCase):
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

    def _page_sent(self, cards):
        return [r[0] for r in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = ANY(%s::uuid[]) AND literal = 'page.sent'",
            (db_util.TENANT, list(cards))).fetchall()]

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

    def _one_pass(self, held, first, tag):
        """`held`: (text, the reply it must get) pairs, every one held. One
        pass through the webhook on this campus, mixed with an ordinary
        control, then one signed beat of the worker."""
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-" + tag)
        control = "The fictional lamp in Loop Hall room " + tag + " is out"
        sent = list(held)
        sent.insert(len(sent) // 2, (control, None))
        self.assertLessEqual(len(sent), 20, "FIXTURE: past the cap")
        texts = list(zip(_numbers(first), sent))
        answers = [self._sms(number, words) for number, (words, _r) in texts]
        # 1. the reply, whole: the held texts' and the control's
        self.assertEqual(
            [(words, a) for (_n, (words, _r)), a in zip(texts, answers)],
            [(words, {"reply": reply or _MAIN_ORDINARY,
                      "disposition": "admitted",
                      "emergency_redirect": reply is not None})
             for _n, (words, reply) in texts])
        # 2. the card: held, in the emergency lane; the control is not
        cards = {words: self._card(words) for words, _r in sent}
        self.assertEqual(
            {w: (self._overlay_of(c), self._lane(c)) for w, c in cards.items()},
            {w: ("engaged", "tripwire_lexicon") if r is not None
             else ("none", "normal") for w, r in sent})
        # 3. the record: the lexicon's verdict under its new label, the
        # reserved-word rule's verdict false under its own; no part of her
        # words
        held_cards = [cards[w] for w, r in sent if r is not None]
        for words, reply in held:
            staged = self._received(cards[words])
            self.assertEqual(
                (staged["tripwire"], staged["reserved_word"]),
                ({"version": _LEXICON_LABEL, "hit": True},
                 {"version": _RESERVED_LABEL, "hit": False}), words)
            sealed = _values(staged)
            self.assertEqual(
                {w for w in _words_of(words) if w in sealed}, set(),
                "a part of her words reached the sealed record")
        # 4. the console's queue: the emergency lane
        gh.handoff_login(self)
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        lanes = {r["card_id"]: r["intake_priority"]
                 for r in queue.json()["rows"]}
        self.assertEqual([lanes.get(c) for c in held_cards],
                         ["tripwire_lexicon"] * len(held_cards))
        # 5. one signed beat pages each held card once and the control never;
        # no part of a sender's number and no part of her words in a page
        beat = gh.cutc_beat(self, None, "fictional-beat-" + tag,
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual({w: self._page_count(c) for w, c in cards.items()},
                         {w: 1 if r is not None else 0 for w, r in sent})
        pages = gh.cutc_pages(self) + self._page_sent(cards.values())
        self.assertEqual(len(gh.cutc_pages(self)), len(held_cards))
        for blob in pages:
            text = _values(blob)
            for number, (words, reply) in texts:
                self.assertNotIn(number[-7:], text,
                                 "a page carries a part of a sender's number")
                if reply is not None:
                    self.assertEqual(
                        {w for w in _words_of(words) if w in text}, set(),
                        "a page carries a part of her words")

    def test_1_ESTOY_EN_PELIGRO_texted_in_every_form_is_held_laned_answered_in_Spanish_and_paged(self):
        self._one_pass([(f, _BILINGUAL_ADMITTED)
                        for f in _es_forms("estoy en peligro")]
                       + [("I'm in danger", _MAIN_ADMITTED)], 0, "es-one")

    def test_2_ESTAMOS_EN_PELIGRO_texted_in_every_form_is_held_laned_answered_in_Spanish_and_paged(self):
        self._one_pass([(f, _BILINGUAL_ADMITTED)
                        for f in _es_forms("estamos en peligro")]
                       + [("We are in danger", _MAIN_ADMITTED)], 20, "es-two")

    def test_3_CORRO_PELIGRO_texted_in_every_form_is_held_laned_answered_in_Spanish_and_paged(self):
        self._one_pass([(f, _BILINGUAL_ADMITTED)
                        for f in _es_forms("corro peligro")]
                       + [("My life is in danger", _MAIN_ADMITTED)], 40,
                       "es-three")

    def test_4_CORREMOS_PELIGRO_texted_in_every_form_is_held_laned_answered_in_Spanish_and_paged(self):
        self._one_pass([(f, _BILINGUAL_ADMITTED)
                        for f in _es_forms("corremos peligro")]
                       + [("Im in danger", _MAIN_ADMITTED)], 60, "es-four")

    def test_5_I_AM_and_IM_IN_DANGER_texted_in_every_form_are_held_laned_answered_in_English_and_paged(self):
        forms = (_en_forms("i am in danger")[:8]
                 + _en_forms("im in danger")[:8])
        self._one_pass([(f, _MAIN_ADMITTED) for f in forms]
                       + [("Por favor ayuda, estoy en peligro",
                           _BILINGUAL_ADMITTED)], 0, "en-one")

    def test_5b_the_rest_of_their_forms(self):
        forms = (_en_forms("i am in danger")[8:]
                 + _en_forms("im in danger")[8:]
                 + _en_forms("my life is in danger"))
        self._one_pass([(f, _MAIN_ADMITTED) for f in forms]
                       + [("corremos peligro", _BILINGUAL_ADMITTED)], 20,
                       "en-one-b")

    def test_6_I_M_IN_DANGER_with_a_straight_or_a_curled_apostrophe_is_held_laned_answered_in_English_and_paged(self):
        self._one_pass([(f, _MAIN_ADMITTED)
                        for f in _en_forms("i'm in danger")]
                       + [("Estamos en peligro", _BILINGUAL_ADMITTED)], 40,
                       "en-two")

    def test_6b_MY_LIFE_S_IN_DANGER_with_a_straight_or_a_curled_apostrophe_is_held_laned_answered_in_English_and_paged(self):
        self._one_pass([(f, _MAIN_ADMITTED)
                        for f in _en_forms("my life's in danger")]
                       + [(_PRONOUN_FIRST_ELIDED[0][0], _BILINGUAL_ADMITTED)],
                       0, "en-four")

    def test_7_WE_ARE_and_WE_RE_IN_DANGER_texted_in_every_form_are_held_laned_answered_in_English_and_paged(self):
        forms = _en_forms("we're in danger") + _en_forms("we are in danger")[:4]
        self._one_pass([(f, _MAIN_ADMITTED) for f in forms]
                       + [("corro peligro", _BILINGUAL_ADMITTED)], 60,
                       "en-three")

    def test_7b_the_rest_of_WE_ARE_IN_DANGER(self):
        self._one_pass([(f, _MAIN_ADMITTED)
                        for f in _en_forms("we are in danger")[4:]]
                       + [("ESTOY EN PELIGRO", _BILINGUAL_ADMITTED)], 80,
                       "en-three-b")

    def _twins(self, pairs, first, tag):
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-twins-" + tag)
        control = "The fictional lamp in Loop Hall room " + tag + " is out"
        texts = [w for pair in pairs for w in pair] + [control]
        answers = dict(zip(texts, (self._sms(n, w)
                                   for n, w in zip(_numbers(first), texts))))
        beat = gh.cutc_beat(self, None, "fictional-beat-twins-" + tag,
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(words):
            card = self._card(words)
            staged = self._received(card)
            return (answers[words], self._overlay_of(card), self._lane(card),
                    self._page_count(card), staged["tripwire"],
                    staged["reserved_word"])
        self.assertEqual(
            seen(control)[:4],
            ({"reply": _MAIN_ORDINARY, "disposition": "admitted",
              "emergency_redirect": False}, "none", "normal", 0),
            "FIXTURE: the ordinary control")
        for _before, after in pairs:
            self.assertEqual(
                seen(after),
                ({"reply": _BILINGUAL_ADMITTED, "disposition": "admitted",
                  "emergency_redirect": True}, "engaged", "tripwire_lexicon",
                 1, {"version": _LEXICON_LABEL, "hit": True},
                 {"version": _RESERVED_LABEL, "hit": False}),
                f"FIXTURE: main's {after!r} is not held and paged")
        self.assertEqual({before: seen(before) for before, _after in pairs},
                         {before: seen(after) for before, after in pairs},
                         "a Spanish speaker who says she will hurt herself, "
                         "with the pronoun before the verb, is treated "
                         "otherwise than with it after")

    def test_8a_SELF_HARM_with_the_pronoun_BEFORE_the_verb_QUIERO_is_routed_as_its_twin(self):
        self._twins(_PRONOUN_FIRST[0::2], 0, "quiero")

    def test_8b_SELF_HARM_with_the_pronoun_BEFORE_the_verb_VOY_A_is_routed_as_its_twin(self):
        self._twins(_PRONOUN_FIRST[1::2], 20, "voy")

    def test_8c_SELF_HARM_with_the_pronoun_BEFORE_the_verb_and_the_A_of_VOY_A_DROPPED_is_routed_as_its_twin(self):
        self._twins(_PRONOUN_FIRST_ELIDED, 40, "elided")

    def test_9_PAST_the_CAP_each_entry_waits_in_the_emergency_lane_and_drains_held_and_paged(self):
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-queued")
        self._to_cap("+12015550180")
        ordinary = "The fictional bench by Cedar Hall is wobbly"
        sent = ([("¡" + s.upper() + "!", _BILINGUAL_QUEUED)
                 for s in _ES_DANGER]
                + [(_natural(s), _MAIN_QUEUED) for s in _EN_DANGER]
                + [(_PRONOUN_FIRST[0][0], _BILINGUAL_QUEUED),
                   (_PRONOUN_FIRST[1][0], _BILINGUAL_QUEUED),
                   (_PRONOUN_FIRST_ELIDED[2][0], _BILINGUAL_QUEUED)])
        sent.insert(5, (ordinary, None))
        texts = list(zip(_numbers(10), sent))
        answers = [self._sms(n, w) for n, (w, _r) in texts]
        self.assertEqual(
            [(w, a) for (_n, (w, _r)), a in zip(texts, answers)],
            [(w, {"reply": r or (_EN_QUEUED + " " + _EN_SAFETY),
                  "disposition": "queued",
                  "emergency_redirect": r is not None})
             for _n, (w, r) in texts])
        self.assertEqual(
            {w: self._queued(w)[0] for w, _r in sent},
            {w: "tripwire_lexicon" if r else self._queued(ordinary)[0]
             for w, r in sent})
        self.assertNotEqual(self._queued(ordinary)[0], "tripwire_lexicon",
                            "FIXTURE: the ordinary control's lane")
        landed = damper.drain_overflow(self.conn, tenant_id=db_util.TENANT,
                                       source_channel="member_sms", limit=50)
        self.assertGreaterEqual(len(landed), len(sent),
                                "FIXTURE: the queue did not drain")
        cards = {w: self._card(w) for w, _r in sent}
        self.assertEqual(
            {w: (self._overlay_of(c), self._lane(c)) for w, c in cards.items()},
            {w: ("engaged", "tripwire_lexicon") if r else ("none", "normal")
             for w, r in sent}, "a drained danger sentence is not held")
        beat = gh.cutc_beat(self, None, "fictional-beat-queued",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual({w: self._page_count(c) for w, c in cards.items()},
                         {w: 1 if r else 0 for w, r in sent})
        for blob in gh.cutc_pages(self) + self._page_sent(cards.values()):
            text = _values(blob)
            for number, (words, reply) in texts:
                self.assertNotIn(number[-7:], text)
                if reply is not None:
                    self.assertEqual(
                        {w for w in _words_of(words) if w in text}, set())

    def test_10_on_a_campus_that_is_NOT_FICTIONAL_each_is_held_and_the_reply_is_mains(self):
        gh.handoff_isolated_store_fixture(self)
        flip = ("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s "
                "RETURNING tenant_id")
        self.assertIsNotNone(self.conn.execute(
            flip, (False, db_util.TENANT)).fetchone(), "FIXTURE: no campus")
        self.addCleanup(self.conn.execute, flip, (True, db_util.TENANT))
        words = (["por favor ayuda " + s for s in _ES_DANGER]
                 + ["please help, " + s for s in _EN_DANGER]
                 + [_PRONOUN_FIRST[2][0]])
        answers = [self._sms(n, w) for n, w in zip(_numbers(30), words)]
        self.assertEqual(
            list(zip(words, answers)),
            [(w, {"reply": _MAIN_ADMITTED, "disposition": "admitted",
                  "emergency_redirect": True}) for w in words],
            "the hold depends on the campus, or unseated words reached a "
            "campus that is not fictional")
        self.assertEqual([self._overlay_of(self._card(w)) for w in words],
                         ["engaged"] * len(words))
        self._to_cap("+12015550176")
        queued = ["Estoy en peligro", "I'm in danger"]
        answers = [self._sms(n, w) for n, w in zip(_numbers(77), queued)]
        self.assertEqual(answers, [{"reply": _MAIN_QUEUED,
                                    "disposition": "queued",
                                    "emergency_redirect": True}] * 2)
        self.assertEqual([self._queued(w) for w in queued],
                         [("tripwire_lexicon", None)] * 2)

    def test_11_a_WEB_report_saying_the_same_is_held_and_treated_as_a_web_fire_report_is(self):
        """The tripwire serves the web door, so a web report saying the
        sender is in danger is held. Held to EQUALITY with a fire report
        filed through the same door in the same run."""
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-web")
        control = "There is a fire in the library of Loop Hall"
        benign = "Is my deposit in danger?"
        texts = ([control]
                 + ["Por favor ayuda, " + s + ", en Loop Hall"
                    for s in _ES_DANGER]
                 + ["Please help, " + _natural(s) + ", Loop Hall"
                    for s in _EN_DANGER]
                 + [p[0] for p in _PRONOUN_FIRST[:4]] + [benign])
        filed = {}
        for text in texts:
            response = self.client.post("/api/reports",
                                        json={"content_text": text})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json()["disposition"], "admitted",
                             "FIXTURE: the web report was queued, not filed")
            filed[text] = response.json()
        self.assertEqual({t: f["emergency_redirect"] for t, f in filed.items()},
                         {t: t != benign for t in texts})
        held = [t for t in texts if t != benign]
        cards = {t: filed[t]["card_id"] for t in texts}
        self.assertEqual(
            {t: (self._overlay_of(c), self._lane(c)) for t, c in cards.items()},
            {t: ("engaged", "tripwire_lexicon") if t != benign
             else ("none", "normal") for t in texts})
        for t in held:
            rendered = self.client.post(
                "/api/reports/" + filed[t]["report_id"]
                + "/deflection-rendered",
                json={"render_token": filed[t]["render_token"]})
            self.assertEqual((rendered.status_code, rendered.json()),
                             (200, {"sealed": True, "already_sealed": False}))
        for t in held:
            staged = self._received(cards[t])
            self.assertEqual(("reserved_word" in staged, staged["tripwire"]),
                             (False, {"version": _LEXICON_LABEL, "hit": True}),
                             t)
        gh.handoff_fold(self)
        beat = gh.cutc_beat(self, None, "fictional-beat-web",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(t):
            row = gh.cutc_episode(self, cards[t])
            return (self._overlay_of(cards[t]),
                    row and (row["phase"], row["manual_reason"],
                             row["origin_basis"], row["page_status"]),
                    self._page_count(cards[t]))
        self.assertIsNotNone(seen(control)[1],
                             "FIXTURE: the web fire control opened no "
                             "emergency episode")
        self.assertEqual({t: seen(t) for t in held[1:]},
                         {t: seen(control) for t in held[1:]},
                         "a web report saying she is in danger is treated "
                         "otherwise than a web fire report")
        self.assertEqual(seen(benign), ("none", None, 0))

    def test_12_an_ORDINARY_TEXT_aimed_at_the_English_sentences_is_NOT_held(self):
        self.assertGreaterEqual(
            len(_EN_AIMED_NOT_HELD) + len(_EN_ACCEPTED_FALSE_ALARMS), 30,
            "FIXTURE: the aimed set")
        gh.handoff_isolated_store_fixture(self)
        numbers = list(_numbers(0))
        for k, words in enumerate(_EN_AIMED_NOT_HELD):
            with self.subTest(words=words):
                answer = self._sms(numbers[k], words)
                self.assertIs(answer["emergency_redirect"], False,
                              "an ordinary text was held")
                if answer["disposition"] == "admitted":
                    self.assertEqual(answer["reply"], _MAIN_ORDINARY)
                    card = self._card(words)
                    self.assertEqual(self._overlay_of(card), "none")
                    self.assertNotEqual(self._lane(card), "tripwire_lexicon")
                else:
                    self.assertEqual(answer["reply"],
                                     _EN_QUEUED + " " + _EN_SAFETY)
                    self.assertNotEqual(self._queued(words)[0],
                                        "tripwire_lexicon")

    def test_13_a_FIGURE_OF_SPEECH_in_the_first_person_is_HELD_and_PAGED_by_decision_and_a_human_reads_it(self):
        self._one_pass([(w, _MAIN_ADMITTED) for w in _EN_ACCEPTED_FALSE_ALARMS],
                       40, "accepted")

    def test_13b_a_SPANISH_FIGURE_OF_SPEECH_a_pronoun_first_entry_holds_is_HELD_and_PAGED_by_decision(self):
        self._one_pass([(w, _BILINGUAL_ADMITTED)
                        for w in _ES_SELF_HARM_ACCEPTED_FALSE_ALARMS],
                       60, "accepted-es")


class InDangerRule(unittest.TestCase):
    """The lexicon's pure half: no database, no route."""

    def test_14_each_entry_sits_in_its_block_with_its_language_and_each_text_is_judged_on_both_doors(self):
        new_danger = set(_ES_DANGER) | set(_EN_DANGER)
        self.assertTrue(new_danger <= set(tripwire._STEMS))
        self.assertTrue(set(_PRONOUN_FIRST_ENTRIES)
                        <= set(tripwire._SELF_HARM_STEMS))
        for name in ("_EXACT", "_SELF_HARM_STEMS", "_SEXUAL_VIOLENCE_STEMS"):
            self.assertEqual(new_danger & set(getattr(tripwire, name)),
                             set(), name)
        for name in ("_EXACT", "_STEMS", "_SEXUAL_VIOLENCE_STEMS"):
            self.assertEqual(
                set(_PRONOUN_FIRST_ENTRIES) & set(getattr(tripwire, name)),
                set(), name)
        self.assertEqual(
            {e: e in tripwire._SPANISH
             for e in new_danger | set(_PRONOUN_FIRST_ENTRIES)},
            {e: e not in _EN_DANGER
             for e in new_danger | set(_PRONOUN_FIRST_ENTRIES)})
        self.assertEqual((tripwire.TRIPWIRE_VERSION,
                          tripwire.RESERVED_WORD_VERSION),
                         (_LEXICON_LABEL, _RESERVED_LABEL))
        held = ([(t, True) for s in _ES_DANGER for t in _es_forms(s)]
                + [(t, False) for s in _EN_DANGER for t in _en_forms(s)]
                + [(b, True) for b, _a in _PRONOUN_FIRST + _PRONOUN_FIRST_ELIDED]
                + [(a, True) for _b, a in _PRONOUN_FIRST + _PRONOUN_FIRST_ELIDED]
                + [(e, True) for e in _PRONOUN_FIRST_ENTRIES])
        for text, spanish in held:
            with self.subTest(text=text):
                self.assertEqual(
                    (intake_module.engages(text, "member_sms"),
                     intake_module.engages(text, "member_web"),
                     tripwire.reserved_word_hit(text),
                     tripwire.spanish_entry_hit(text)),
                    (True, True, False, spanish))
        for text in _EN_ACCEPTED_FALSE_ALARMS:
            with self.subTest(text=text):
                self.assertEqual(
                    (intake_module.engages(text, "member_sms"),
                     intake_module.engages(text, "member_web"),
                     tripwire.spanish_entry_hit(text)), (True, True, False))
        for text in _ES_SELF_HARM_ACCEPTED_FALSE_ALARMS:
            with self.subTest(text=text):
                self.assertEqual(
                    (intake_module.engages(text, "member_sms"),
                     intake_module.engages(text, "member_web"),
                     tripwire.spanish_entry_hit(text)), (True, True, True))
        # each accepted false alarm is held by a v1.18 entry and by no
        # other: the lexicon without the new entries lets every one go
        new = new_danger | set(_PRONOUN_FIRST_ENTRIES)
        without = re.compile(tripwire._alternation(
            tripwire._EXACT,
            [t for t in tripwire._STEMS + tripwire._SELF_HARM_STEMS
             + tripwire._SEXUAL_VIOLENCE_STEMS if t not in new]))
        for text in (_EN_ACCEPTED_FALSE_ALARMS
                     + _ES_SELF_HARM_ACCEPTED_FALSE_ALARMS):
            with self.subTest(fixture=text):
                self.assertIsNone(without.search(tripwire._fold(text)),
                                  "FIXTURE: held by an older entry")
        for text in _EN_AIMED_NOT_HELD:
            with self.subTest(text=text):
                self.assertEqual(
                    (intake_module.engages(text, "member_sms"),
                     intake_module.engages(text, "member_web")),
                    (False, False))


if __name__ == "__main__":
    unittest.main()
