"""Attack on issue 535, slice 2 (head 98c8c638), round one.

FINDING BLOCKING: the log witness passes with a log line that names her.
The slice's charge (decision 7, gap (c)) asks that, on a log line on another
logger or at another level, nothing about her text is logged beyond what main
logs. Tests 12, 13 and 14 of `test_sms_spanish_emergency` see every record of
every logger at every level, but `_says_nothing_of_her` (that module, lines
358-363) looks only for her WHOLE words, the label at their END, her number
in E.164 and its last seven digits. A line on another logger, at DEBUG, that
names the HEAD of her words (a preview, `%.24s`) or her number in national
form, "(201) 555-0186", matches none of them: all three witnesses still pass,
so a change that adds such a line would land green and her words or number
would reach whoever reads the logs.

Each test below runs the candidate's own tests 12, 13 and 14, each once,
with one such line added to the request path by a wrapper around the route's
`submit_report` (the product's bytes untouched; the wrapper then calls the
real one), and asserts that at least one witness fails. Today none does, so
each test here fails. A witness that also looks for any ten-character window
of her words, and for her number's last seven digits among a line's digits,
makes both pass (rehearsed, with `test_sms_spanish_emergency` still green). No wall clock, no sleep; fictional numbers and places
only.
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


def _preview(content_text, reporter_ref):
    return "sms preview %.24s" % content_text


def _national(content_text, reporter_ref):
    digits = reporter_ref[-10:]
    return "sms from (%s) %s-%s" % (digits[:3], digits[3:6], digits[6:])


class TheLogWitnessSeesALineThatNamesHer(unittest.TestCase):
    def _witnesses_with(self, leak):
        """Run each of the three witnesses once, with `leak`'s line logged at
        DEBUG on a logger of its own for every text the route files. Returns
        the names of the witnesses that FAILED, and every line the leak
        wrote."""
        app = importlib.import_module("packages.spine.api.app")
        real, said, caught = app.submit_report, [], []

        def leaky(conn, **kw):
            line = leak(kw["content_text"], kw["reporter_ref"])
            said.append((line, kw["content_text"], kw["reporter_ref"]))
            logging.getLogger("libration.attack535s2").debug(line)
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
                               "FIXTURE: the line was not on her path in "
                               + name)
            if result.failures:
                caught.append(name)
        return caught, said

    def test_a_DEBUG_line_naming_the_HEAD_of_her_words_is_caught(self):
        caught, said = self._witnesses_with(_preview)
        for line, words, _number in said:
            self.assertIn(words[:24], line, "FIXTURE: the line names her")
            self.assertNotIn(words, line, "FIXTURE: the head only")
        self.assertTrue(caught,
                        "tests 12 to 14 pass with a DEBUG line on another "
                        "logger that names the first 24 characters of her "
                        "words: " + said[0][0])

    def test_a_DEBUG_line_naming_her_number_in_NATIONAL_form_is_caught(self):
        caught, said = self._witnesses_with(_national)
        for line, _words, number in said:
            self.assertEqual("".join(c for c in line if c.isdigit()),
                             number[-10:], "FIXTURE: the line names her number")
            self.assertNotIn(number[-7:], line, "FIXTURE: another form")
        self.assertTrue(caught,
                        "tests 12 to 14 pass with a DEBUG line on another "
                        "logger that names her number as " + said[0][0][9:])


if __name__ == "__main__":
    unittest.main()
