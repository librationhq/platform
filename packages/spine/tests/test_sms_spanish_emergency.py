"""Issue 535, slice 1: a danger text in Spanish is answered in Spanish too.

Ruling 348's bilingual DRAFT, through `POST /webhooks/sms/inbound`, each
test on its own fictional campus (`gh.handoff_isolated_store_fixture`); no
wall clock, no sleep. Main's English reply (113f404f) is written out below,
so a change to it is seen rather than compared with itself; the Spanish is
the brief's DRAFT, the founder's to seat. Failure modes, one test each:
(1) a Spanish speaker in danger gets English only; (2) unseated words reach
a campus that is not fictional; (3) the queued reply is half translated;
(4) the Spanish leaks onto other replies; (5) a two-language text doubles
or drops a half; (6) the reply tells a member's number from a stranger's;
(7) the hold is weakened; (8) a fault reading the campus flag loses the
reply or the report; (9) the tag set disagrees with the ratified record.
Slice 2: (10) a Spanish word held through an English-block entry spelled
the same (explosión, paro cardíaco, overdosis, sucidio, su1cidio) is told
what to do in English only, or (11) its Spanish reaches a campus that is
not fictional; (12) a second error class on the flag read, or (13) a fault
that ends the connection inside that read, loses the reply or the report;
(14) a log line on any logger, at any level, names her words or number.
"""
import importlib
import logging
import math
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests.test_tripwire_spanish import (  # noqa: E402
    SPELLED_ALIKE_EXAMPLES)

NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)

# main 113f404f, app.py:309-316 and :1169-1182, byte for byte.
_EN_REDIRECT = ("If this is an emergency, call 911 or campus safety now — "
                "do not wait for this channel. Your report was still received.")
_EN_SAFETY = "If this is an emergency, call 911 or campus safety now."
_EN_RECEIVED = "Your report was received."
_EN_QUEUED = "Your report was received and is queued — not yet processed."
_MAIN_ADMITTED = _EN_REDIRECT + " " + _EN_RECEIVED
_MAIN_QUEUED = _EN_REDIRECT + " " + _EN_QUEUED
_MAIN_ORDINARY = _EN_RECEIVED + " " + _EN_SAFETY

# The brief's DRAFT words (ruling 348), and ruling 69's mark.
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

_HUMO = "Huele a humo en el pasillo de Loop Hall"


def _label():
    """An alphabetic suffix, so no digit trips an unrelated input guard."""
    return uuid.uuid4().hex.translate(str.maketrans("0123456789",
                                                    "ghijklmnop"))


def _segments(text):
    """UCS-2 SMS segments: the reply carries "—", so it is never GSM-7."""
    return 1 if len(text) <= 70 else math.ceil(len(text) / 67)


class SpanishDangerTextIsAnsweredInSpanishToo(unittest.TestCase):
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

    def _admitted(self, answer, words):
        """FIXTURE: admitted, and filed on this test's own campus."""
        self.assertEqual(answer["disposition"], "admitted",
                         "FIXTURE: the text was not admitted")
        self.assertEqual(self._reports(words), 1,
                         "FIXTURE: the route did not file on this campus")

    def _reports(self, words):
        return self.conn.execute(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s", (db_util.TENANT, words)).fetchone()[0]

    def _hold(self, words):
        """(overlay, intake lane) of the card that `words` filed."""
        return self.conn.execute(
            "SELECT c.overlay, r.intake_priority FROM spine.reports r "
            "JOIN spine.cards c ON (c.tenant_id, c.card_id) = "
            "(r.tenant_id, r.card_id) WHERE r.tenant_id = %s "
            "AND r.content_text = %s", (db_util.TENANT, words)).fetchone()

    def _new_words(self):
        """After the first assertion only: the red on main is the defect."""
        app = self.api
        from packages.spine.api import receipt_door
        self.assertEqual((app.SMS_EMERGENCY_REDIRECT, app.SMS_ES_REDIRECT,
                          app.SMS_ES_RECEIVED, app.SMS_ES_QUEUED,
                          receipt_door.NOT_SEATED),
                         (_EN_REDIRECT, _ES_REDIRECT, _ES_RECEIVED,
                          _ES_QUEUED, _MARK),
                         "a word of the reply is not the one shown here")

    def test_1_a_SPANISH_danger_text_gets_the_English_911_reply_THEN_the_Spanish_DRAFT(self):
        gh.handoff_isolated_store_fixture(self)
        texts = {
            "danger stem": _HUMO,
            "danger phrase": "No puedo respirar, estoy en Loop Hall",
            "exact word": "Hay olor a gas en Loop Hall",
            "self-harm": "Me quiero matar, estoy en Loop Hall",
            "sexual violence": "Me tocaron sin permiso en la fiesta de "
                               "Loop Hall",
        }
        numbers = ("+12015550160", "+12015550161", "+12015550162",
                   "+12015550163", "+12015550164")
        for number, (kind, words) in zip(numbers, texts.items(), strict=True):
            with self.subTest(kind=kind):
                answer = self._sms(number, words)
                self.assertTrue(answer["reply"].startswith(_MAIN_ADMITTED)
                                and len(answer["reply"]) > len(_MAIN_ADMITTED),
                                "a Spanish speaker in danger is told what to "
                                "do in English only: " + answer["reply"])
                self._admitted(answer, words)
                self._new_words()
                self.assertEqual(answer, {"reply": _BILINGUAL_ADMITTED,
                                          "disposition": "admitted",
                                          "emergency_redirect": True})
        # The length decided: about 5 UCS-2 segments, 911 in the first.
        self.assertLessEqual(_segments(_BILINGUAL_ADMITTED), 5)
        self.assertLess(_BILINGUAL_ADMITTED.index("911"), 67)

    def test_2_on_a_campus_that_is_NOT_FICTIONAL_the_reply_is_mains_byte_for_byte(self):
        gh.handoff_isolated_store_fixture(self)
        flip = ("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s "
                "RETURNING tenant_id")
        self.assertIsNotNone(self.conn.execute(
            flip, (False, db_util.TENANT)).fetchone(), "FIXTURE: no campus")
        self.addCleanup(self.conn.execute, flip, (True, db_util.TENANT))
        answer = self._sms("+12015550170", _HUMO)
        self._admitted(answer, _HUMO)
        self.assertEqual(answer, {"reply": _MAIN_ADMITTED,
                                  "disposition": "admitted",
                                  "emergency_redirect": True},
                         "unseated words reached a campus that is not "
                         "fictional")

    def test_3_QUEUED_past_the_cap_both_halves_say_queued(self):
        self.assertEqual(damper.ADMISSION["unverified_per_window"], 20,
                         "FIXTURE: the cap moved")
        gh.handoff_isolated_store_fixture(self)
        for _ in range(25):
            lamp = "The fictional lamp in hall " + _label() + " is out"
            if self._sms("+12015550171", lamp)["disposition"] == "queued":
                break
        else:
            self.fail("FIXTURE: 25 distinct texts never reached the cap")
        words = _HUMO + " " + _label()
        answer = self._sms("+12015550172", words)
        self.assertEqual(answer["disposition"], "queued",
                         "FIXTURE: the Spanish text was not queued")
        self.assertGreater(len(answer["reply"]), len(_MAIN_QUEUED),
                           "a queued Spanish danger text got English only")
        self._new_words()
        self.assertEqual(answer, {"reply": _BILINGUAL_QUEUED,
                                  "disposition": "queued",
                                  "emergency_redirect": True})
        self.assertIn(_ES_QUEUED, answer["reply"])
        self.assertNotIn(_ES_RECEIVED + " " + _MARK, answer["reply"],
                         "the Spanish half says admitted, the English queued")
        self.assertLessEqual(_segments(_BILINGUAL_QUEUED), 6)
        self.assertLess(_BILINGUAL_QUEUED.index("911"), 67)

    def test_4_the_Spanish_does_NOT_LEAK_onto_other_replies(self):
        # Accepted, and not tested as leaks: on a fictional campus these
        # English texts DO gain the Spanish, because a Spanish-tagged entry
        # is inside them: gas, suicide/suicidal, convulsion(s), humor,
        # humongous, armament, armadillo, sangria.
        gh.handoff_isolated_store_fixture(self)
        cases = (
            ("There is smoke in the cedar hallway", _MAIN_ADMITTED, True),
            ("SOS estoy encerrada en el baño de Loop Hall", _MAIN_ADMITTED,
             True),
            ("The fictional lamp in Loop Hall is out", _MAIN_ORDINARY, False),
            ("¿alguien viene?", _MAIN_ORDINARY, False),
        )
        numbers = ("+12015550173", "+12015550174", "+12015550175",
                   "+12015550176")
        for number, (words, main, held) in zip(numbers, cases, strict=True):
            with self.subTest(words=words):
                answer = self._sms(number, words)
                self._admitted(answer, words)
                self.assertEqual(answer, {"reply": main,
                                          "disposition": "admitted",
                                          "emergency_redirect": held})

    def test_5_a_TWO_LANGUAGE_message_gets_each_half_once(self):
        gh.handoff_isolated_store_fixture(self)
        words = "Smoke in the hall, hay humo en el pasillo de Loop Hall"
        answer = self._sms("+12015550180", words)
        self.assertGreater(len(answer["reply"]), len(_MAIN_ADMITTED),
                           "a two-language danger text got English only")
        self._admitted(answer, words)
        self._new_words()
        self.assertEqual(answer, {"reply": _BILINGUAL_ADMITTED,
                                  "disposition": "admitted",
                                  "emergency_redirect": True})
        self.assertEqual(answer["reply"].count(_ES_REDIRECT), 1)
        self.assertEqual(answer["reply"].count(_EN_REDIRECT), 1)

    def test_6_the_ANTI_ORACLE_a_members_number_and_a_strangers_get_equal_replies(self):
        gh.handoff_isolated_store_fixture(self)
        member, stranger = "+12015550181", "+12015550182"
        self.conn.execute(
            "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
            "channel, endpoint, source, as_of, mirrored_at) "
            "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
            (db_util.TENANT, "es-matched-" + _label(), member,
             NOW - timedelta(hours=1), NOW))
        known = self._post(member, _HUMO)
        unknown = self._post(stranger, _HUMO)
        self.assertEqual((known.status_code, known.json()),
                         (unknown.status_code, unknown.json()),
                         "the reply tells a member's number from a stranger's")
        matched = sorted(r[0] for r in self.conn.execute(
            "SELECT provenance->>'endpoint_matched' FROM spine.reports "
            "WHERE tenant_id = %s AND content_text = %s",
            (db_util.TENANT, _HUMO)).fetchall())
        self.assertEqual(matched, ["false", "true"],
                         "FIXTURE: the two numbers were not told apart")

    def test_7_the_HOLD_of_a_Spanish_danger_text_is_the_English_ones(self):
        gh.handoff_isolated_store_fixture(self)
        english = "There is smoke in the cedar hallway"
        self._admitted(self._sms("+12015550183", _HUMO), _HUMO)
        self._admitted(self._sms("+12015550184", english), english)
        self.assertEqual(self._hold(_HUMO), self._hold(english))
        self.assertEqual(self._hold(_HUMO), ("engaged", "tripwire_lexicon"))

    def test_8_a_FAULT_reading_the_campus_flag_keeps_the_English_reply_and_the_report(self):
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
            response = self._post("+12015550185", _HUMO, client=strict)
        self.assertEqual((response.status_code, response.json()),
                         (200, {"reply": _MAIN_ADMITTED,
                                "disposition": "admitted",
                                "emergency_redirect": True}))
        self.assertEqual(self._reports(_HUMO), 1, "the report was lost")
        # The kill table's K21: a log line that names her words or number.
        said = [m for m in kept if _HUMO in m or "+12015550185" in m]
        self.assertEqual(said, [], "a log line names her words or number")

    # Slice 2 ---------------------------------------------------------------

    _ALIKE_NUMBERS = ("+12015550140", "+12015550141", "+12015550142",
                      "+12015550143", "+12015550144", "+12015550145",
                      "+12015550146", "+12015550147", "+12015550148",
                      "+12015550149")

    def _alike_texts(self):
        return [(entry, words)
                for entry, pair in sorted(SPELLED_ALIKE_EXAMPLES.items())
                for words in pair]

    def test_10_a_word_SPELLED_ALIKE_in_Spanish_gets_the_English_911_reply_THEN_the_Spanish_DRAFT(self):
        gh.handoff_isolated_store_fixture(self)
        for number, (entry, words) in zip(self._ALIKE_NUMBERS,
                                          self._alike_texts(), strict=True):
            with self.subTest(entry=entry, words=words):
                answer = self._sms(number, words)
                self.assertTrue(answer["reply"].startswith(_MAIN_ADMITTED)
                                and len(answer["reply"]) > len(_MAIN_ADMITTED),
                                "a Spanish word spelled like an English entry "
                                "is told what to do in English only: "
                                + answer["reply"])
                self._admitted(answer, words)
                self._new_words()
                self.assertEqual(answer, {"reply": _BILINGUAL_ADMITTED,
                                          "disposition": "admitted",
                                          "emergency_redirect": True})
                self.assertEqual(self._hold(words),
                                 ("engaged", "tripwire_lexicon"))

    def test_11_a_word_SPELLED_ALIKE_on_a_campus_that_is_NOT_FICTIONAL_gets_mains_reply(self):
        gh.handoff_isolated_store_fixture(self)
        flip = ("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s "
                "RETURNING tenant_id")
        self.assertIsNotNone(self.conn.execute(
            flip, (False, db_util.TENANT)).fetchone(), "FIXTURE: no campus")
        self.addCleanup(self.conn.execute, flip, (True, db_util.TENANT))
        for number, (entry, words) in zip(self._ALIKE_NUMBERS,
                                          self._alike_texts(), strict=True):
            with self.subTest(entry=entry, words=words):
                answer = self._sms(number, words)
                self._admitted(answer, words)
                self.assertEqual(answer, {"reply": _MAIN_ADMITTED,
                                          "disposition": "admitted",
                                          "emergency_redirect": True},
                                 "unseated words reached a campus that is "
                                 "not fictional")

    def _strict(self):
        """A client on which an unhandled error surfaces, never a 500."""
        from fastapi.testclient import TestClient
        strict = TestClient(self.api.app)
        self.addCleanup(strict.close)
        return strict

    def _every_log_line(self):
        """Every record ANY logger makes, at EVERY level, formatted with its
        logger, level and traceback: no handler's or level's filter decides
        what this sees."""
        lines, handle = [], logging.Logger.handle
        shape = logging.Formatter("%(name)s %(levelname)s %(message)s")

        def keep(logger, record):
            lines.append(shape.format(record))
            return handle(logger, record)
        for patcher in (mock.patch.object(logging.Logger, "isEnabledFor",
                                          lambda logger, level: True),
                        mock.patch.object(logging.Logger, "handle", keep)):
            patcher.start()
            self.addCleanup(patcher.stop)
        return lines

    #: A stretch of a line written as a telephone number: digits, and the
    #: separators a number is written with ("+", space, "(", ")", "-", ".",
    #: "/").
    _NUMBER_STRETCH = re.compile(r"[0-9][0-9 ()+./-]*")

    def _says_nothing_of_her(self, lines, words, number):
        """No line names her words or her number, in any of these forms:
        her words, any TEN-CHARACTER stretch of them (a preview of their
        head, their tail, the label inside them), compared without case;
        her number, its last SEVEN digits inside any stretch of a line
        written as a number, once its separators are dropped (E.164,
        "(201) 555-0186", "201.555.0186", "555 0186")."""
        self.assertGreaterEqual(len(words), 10, "FIXTURE: words too short")
        folded = words.casefold()
        stretches = {folded[i:i + 10] for i in range(len(folded) - 9)}
        last_seven = number[-7:]
        said = [line for line in lines
                if any(s in line.casefold() for s in stretches)
                or any(last_seven in "".join(c for c in run if c.isdigit())
                       for run in self._NUMBER_STRETCH.findall(line))]
        self.assertEqual(said, [], "a log line names her words or number")

    def _faulted(self, number, fault):
        """Post a Spanish danger text whose campus-flag read fails with
        `fault` (an exception, or a function standing in for the read)."""
        strict, lines = self._strict(), self._every_log_line()
        words = _HUMO + " " + _label()
        with mock.patch("packages.spine.ride_back._fictional",
                        side_effect=fault) as read:
            response = self._post(number, words, client=strict)
        self.assertEqual(read.call_count, 1, "FIXTURE: the flag was not read")
        self.assertEqual((response.status_code, response.json()),
                         (200, {"reply": _MAIN_ADMITTED,
                                "disposition": "admitted",
                                "emergency_redirect": True}),
                         "a failed flag read lost main's English reply")
        self.assertEqual(self._reports(words), 1, "the report was lost")
        self.assertEqual(self._hold(words), ("engaged", "tripwire_lexicon"))
        self.assertTrue(any(line.startswith(self.api.__name__ + " WARNING "
                                            "sms: the campus flag could not "
                                            "be read") for line in lines),
                        "FIXTURE: the capture did not see the app's own line")
        self._says_nothing_of_her(lines, words, number)

    def test_12_a_SECOND_ERROR_CLASS_on_the_flag_read_keeps_the_English_reply_and_the_report(self):
        gh.handoff_isolated_store_fixture(self)
        faults = (psycopg.InterfaceError("fictional fault"),
                  psycopg.errors.InsufficientPrivilege("fictional fault"),
                  psycopg.DataError("fictional fault"),
                  psycopg.InternalError("fictional fault"))
        numbers = ("+12015550186", "+12015550187", "+12015550188",
                   "+12015550189")
        for number, fault in zip(numbers, faults, strict=True):
            with self.subTest(fault=type(fault).__name__):
                self.assertNotIsInstance(fault, psycopg.OperationalError,
                                         "FIXTURE: test 8's class")
                self._faulted(number, fault)

    def test_13_a_fault_that_ENDS_THE_CONNECTION_inside_the_flag_read_keeps_the_English_reply_and_the_report(self):
        gh.handoff_isolated_store_fixture(self)
        from packages.spine import ride_back
        real, ended = ride_back._fictional, []

        def ends_it(cur, tenant_id, **kw):
            """The server ends this very connection, then the real read runs
            on it."""
            pid = cur.connection.info.backend_pid
            self.assertTrue(self.conn.execute(
                "SELECT pg_terminate_backend(%s, 10000)", (pid,)).fetchone()[0],
                "FIXTURE: the connection was not ended")
            try:
                return real(cur, tenant_id, **kw)
            except BaseException as exc:
                ended.append((exc, cur.connection.closed))
                raise
        self._faulted("+12015550186", ends_it)
        self.assertEqual([(isinstance(e, psycopg.Error), closed)
                          for e, closed in ended], [(True, True)],
                         "FIXTURE: the read did not fail on an ended "
                         "connection")

    def test_14_NO_LOG_LINE_on_any_logger_or_level_names_her_words_or_number(self):
        gh.handoff_isolated_store_fixture(self)
        lines = self._every_log_line()
        words, number = _HUMO + " " + _label(), "+12015550186"
        answer = self._sms(number, words)
        self._admitted(answer, words)
        self.assertEqual(answer["reply"], _BILINGUAL_ADMITTED,
                         "FIXTURE: the Spanish was not added")
        self.assertTrue(lines, "FIXTURE: the capture saw no record at all")
        self._says_nothing_of_her(lines, words, number)
        # and on test 8's fault, now on every logger and level
        self._faulted("+12015550187",
                      psycopg.OperationalError("fictional fault"))


class SpanishTagsAgreeWithTheRatifiedRecord(unittest.TestCase):
    #: the GS-1 selected delta's six Spanish phrases (its other eight are
    #: English).
    _GS1_SPANISH = ("me quiero matar", "me voy a matar",
                    "me agredieron sexualmente", "abusaron de mi",
                    "me tocaron sin permiso", "no me deja salir de su cuarto")

    def test_9_the_tag_set_agrees_with_the_founder_ratified_v0_and_GS1(self):
        from packages.spine.intake import tripwire
        from packages.spine.tests.test_intake import (
            _D02_V0_RATIFIED, _GS1_SELECTED_PHRASE_DELTA)
        spanish = getattr(tripwire, "_SPANISH", frozenset())
        es = {stem for _, lang, stem in _D02_V0_RATIFIED if lang == "es"}
        en = {stem for _, lang, stem in _D02_V0_RATIFIED if lang == "en"}
        self.assertTrue(es and en, "FIXTURE: the ratified record is empty")
        self.assertEqual(sorted(es - spanish), [],
                         "a ratified Spanish stem brings no Spanish")
        self.assertEqual(sorted((en - es) & spanish), [],
                         "a stem ratified only in English brings Spanish")
        delta = {stem for _, _, stem in _GS1_SELECTED_PHRASE_DELTA}
        self.assertTrue(set(self._GS1_SPANISH) <= delta,
                        "FIXTURE: the GS-1 delta changed")
        self.assertEqual(sorted(set(self._GS1_SPANISH) - spanish), [])
        self.assertEqual(sorted((delta - set(self._GS1_SPANISH)) & spanish),
                         [])


if __name__ == "__main__":
    unittest.main()
