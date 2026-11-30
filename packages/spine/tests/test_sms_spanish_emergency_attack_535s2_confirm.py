"""Attack on issue 535, slice 2 (head 1f1bea3d), the confirm round.

FINDING BLOCKING: the log witness reads only a record's formatted line, never
the fields a record carries. Decision 7(c) of the slice's charge asks that
nothing about her text is logged beyond what main logs. The description says
tests 12, 13 and 14 of `test_sms_spanish_emergency` "see every record every
logger makes, at every level" and check "that none holds" a ten-character
stretch of her words or her number's last seven digits. But
`_every_log_line` (that module, lines 342-357) keeps only
`"%(name)s %(levelname)s %(message)s"` with its traceback, and
`_says_nothing_of_her` (lines 364-379) reads only that string. A record
logged as `log.debug("sms inbound", extra={"sms_from": number})` carries her
number as a field, the stdlib way to log structured data. Any handler that
writes the record's fields (a JSON formatter, or a format string that names
the field) puts her number in the log. The three witnesses never see it and
pass.

Each test below runs the candidate's own tests 12, 13 and 14, each once.
A wrapper around the route's `submit_report` logs one such record at DEBUG,
on a logger of its own, for every text the route files. The product's bytes
are untouched, and the wrapper then calls the real `submit_report`. A
handler on that logger names the field, so the test can show what such a
handler writes. Each test asserts that at least one witness fails. Today
none does, so each test here fails.

A cure, rehearsed and not committed: `_every_log_line` also appends each
record's attributes that a plain `LogRecord` does not have (its `extra`
fields). With it, both tests here pass, and so do `test_sms_spanish_emergency`
(14) and the round-one attacker's module (2). No wall clock, no sleep;
fictional numbers and places only.
"""
import importlib
import logging
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import test_sms_spanish_emergency as witness  # noqa: E402

#: the candidate's three log witnesses (test_sms_spanish_emergency.py).
_WITNESSES = (
    "test_12_a_SECOND_ERROR_CLASS_on_the_flag_read_keeps_the_English_reply"
    "_and_the_report",
    "test_13_a_fault_that_ENDS_THE_CONNECTION_inside_the_flag_read_keeps_"
    "the_English_reply_and_the_report",
    "test_14_NO_LOG_LINE_on_any_logger_or_level_names_her_words_or_number",
)

_LOGGER = "libration.attack535s2confirm"


class _Written(logging.Handler):
    """What a handler that writes the record's fields would write."""

    def __init__(self, shape):
        super().__init__(logging.DEBUG)
        self.setFormatter(logging.Formatter(shape))
        self.written = []

    def emit(self, record):
        self.written.append(self.format(record))


class TheLogWitnessReadsTheFieldsARecordCarries(unittest.TestCase):
    def _witnesses_with(self, field):
        """Run each of the three witnesses once. For every text the route
        files, a DEBUG record on a logger of its own carries `field` (her
        number or her words) as an extra field. Returns the names of the
        witnesses that FAILED, every (field, words, number) logged, and the
        lines a handler naming that field wrote."""
        app = importlib.import_module("packages.spine.api.app")
        real, said, caught = app.submit_report, [], []
        log = logging.getLogger(_LOGGER)
        written = _Written("%(name)s %(message)s field=%(sms_field)s")
        log.addHandler(written)
        self.addCleanup(log.removeHandler, written)

        def leaky(conn, **kw):
            value = field(kw["content_text"], kw["reporter_ref"])
            said.append((value, kw["content_text"], kw["reporter_ref"]))
            log.debug("sms inbound", extra={"sms_field": value})
            return real(conn, **kw)
        for name in _WITNESSES:
            result, before = unittest.TestResult(), len(said)
            with mock.patch.object(app, "submit_report", leaky):
                unittest.TestSuite(
                    [witness.SpanishDangerTextIsAnsweredInSpanishToo(name)]
                ).run(result)
            self.assertEqual(result.testsRun, 1, "FIXTURE: " + name)
            self.assertEqual(
                [str(e[1]).splitlines()[-1] for e in result.errors], [],
                "FIXTURE: the witness errored: " + name)
            self.assertGreater(len(said), before,
                               "FIXTURE: the record was not on her path in "
                               + name)
            if result.failures:
                caught.append(name)
        return caught, said, written.written

    def test_a_DEBUG_record_carrying_her_NUMBER_as_a_field_is_caught(self):
        caught, said, written = self._witnesses_with(
            lambda words, number: number)
        for value, _words, number in said:
            self.assertEqual(value, number, "FIXTURE: the field is her number")
        self.assertTrue(any(said[0][2] in line for line in written),
                        "FIXTURE: a handler naming the field writes her "
                        "number")
        self.assertTrue(caught,
                        "tests 12 to 14 pass while a DEBUG record carries "
                        "her number as a field, and a handler that writes "
                        "it logs: " + written[0])

    def test_a_DEBUG_record_carrying_her_WORDS_as_a_field_is_caught(self):
        caught, said, written = self._witnesses_with(
            lambda words, number: words)
        for value, words, _number in said:
            self.assertEqual(value, words, "FIXTURE: the field is her words")
        self.assertTrue(any(said[0][1] in line for line in written),
                        "FIXTURE: a handler naming the field writes her "
                        "words")
        self.assertTrue(caught,
                        "tests 12 to 14 pass while a DEBUG record carries "
                        "her words as a field, and a handler that writes "
                        "them logs: " + written[0])


if __name__ == "__main__":
    unittest.main()
