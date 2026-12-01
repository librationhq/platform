"""Issue 532, the whole-body witness of STOP ALL (branch
`buildout/stop-all-whole-body-joiners`, head 2483f626), attacked in round one
by a reviewer who built none of it.

The witness under attack is `test_sms_stop_all`'s T2
(`test_a_text_that_is_not_exactly_the_command_is_handled_as_before`) and T2a
(`StopAllWordsInAReport`). Its claim, in T2's docstring: "A reading that
obeys the part of a text it cuts at one of those joiners obeys one of these
bodies", the joiners being a line break, a blank line, a full stop, `!`,
`?`, a comma, a colon, a semicolon, a hyphen, an en dash, an em dash and a
single space.

  FINDING BLOCKING. The generated list `JOINED` varies the joiner and
      nothing else: one report written all in lower case, the command always
      bare upper-case `STOP ALL` with no punctuation of its own, each dash in
      one spacing only (the em dash unspaced), and the line break as LF
      only. A reading that cuts at one of the named joiners, but whose cut
      depends on what stands next to the joiner, obeys none of these bodies,
      and every witness of the module passes under it. Five, each run:
      - the first sentence, by the common splitter that ends a sentence at
        `.` `!` `?` only where a capital letter follows: "Stop all. The
        heater in room 12 is stuck on." is obeyed;
      - the last sentence, by a splitter that cuts only before a
        sentence-case word: "the heater in room 12 is stuck on. Stop all."
        (the text #1009's round-two finding names) is obeyed;
      - the words after an em dash set off by spaces (what a phone's smart
        punctuation makes of a typed ` -- `): "The heater in room 12 is stuck
        on \u2014 stop all" is obeyed;
      - the first line, lines cut at CRLF (the module's own T1 obeys
        `STOP\\r\\nALL`, so CRLF arrives): "STOP ALL" CRLF "the heater in room
        12 is stuck on" is obeyed;
      - the body with a trailing signature stripped (a line break where a
        dash follows): "STOP ALL" LF "- the heater in room 12 is stuck on"
        is obeyed.
      Under each, she gets the STOP ALL answer, no report is filed, no card
      opens, no human sees it, and her texts and email are stopped; the
      plain test below shows it through the webhook. The product on this head
      files every one of these texts as a report: nobody is worse off than
      on main today, but the witness this change adds to keep it so passes
      with the recogniser broken in exactly the way its docstring says it
      guards. Where: `packages/spine/tests/test_sms_stop_all.py`, `REPORT`,
      `JOINERS` and `JOINED` (lines 61 to 72) and T2's docstring (lines 199
      to 207); the code it is meant to hold is
      `packages/spine/consent_commands.py::is_stop_all`.

  FINDING BLOCKING. The change narrows the witness it says it widens. The
      base's T2 carried "the heater in room 12 is stuck on, please stop all";
      this head dropped it (it is in neither `JOINED` nor T2a, and the pull
      request does not say so). The reading "the words after the last
      `please`" fails the base's T2 at that body and passes every witness on
      this head; under it that text is obeyed, filed nowhere, and her texts
      and email stopped. Where: `packages/spine/tests/test_sms_stop_all.py`,
      T2's `bodies` (line 254), against 1c0e3015's `whole`.

Each reading is injected by construction (a patch of the recogniser the
webhook calls, through `consent_commands`'s own attribute), as the module
`test_sms_stop_all_attack_1009` does, and the witness classes run whole on
databases they build themselves; nothing waits on the machine's speed. Every
endpoint is fictional (`example.edu`, dialable 213-555-01xx here; the
witness draws its own 415-555-01xx).
"""
import importlib
import os
import pathlib
import re
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import consent_commands as cc  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)

WITNESS = "packages.spine.tests.test_sms_stop_all"
CLASSES = (WITNESS + ".StopAllWebhook", WITNESS + ".StopAllWordsInAReport")

#: The recogniser as it stands, read once, before any patch.
_REAL = cc.is_stop_all


def _first_sentence_before_a_capital(body: str) -> bool:
    """The first sentence: a sentence ends at `.` `!` or `?` and white
    space, where a capital letter follows. Otherwise the whole body."""
    return (_REAL(re.split(r"(?<=[.!?])\s+(?=[A-Z])",
                           body.strip(cc.SEP))[0]) or _REAL(body))


def _last_sentence_before_a_sentence_case_word(body: str) -> bool:
    """The last sentence: a sentence ends at `.` `!` or `?` and white
    space, where a capital and a small letter follow."""
    return (_REAL(re.split(r"(?<=[.!?])\s+(?=[A-Z][a-z])",
                           body.strip(cc.SEP))[-1]) or _REAL(body))


def _after_a_spaced_em_dash(body: str) -> bool:
    """The words after the last em dash set off by white space."""
    return _REAL(re.split("\\s\u2014\\s", body)[-1]) or _REAL(body)


def _first_line_cut_at_crlf(body: str) -> bool:
    """The first line, lines cut at CRLF."""
    return _REAL(body.split("\r\n")[0]) or _REAL(body)


def _before_a_signature_line(body: str) -> bool:
    """The body with a trailing signature stripped: everything from a line
    that begins with `--` or a dash."""
    return (_REAL(re.split("\r?\n[ \t]*(?:--|[-\u2013\u2014])", body)[0])
            or _REAL(body))


def _after_the_last_please(body: str) -> bool:
    """The words after the last `please`: a polite command at the end."""
    return _REAL(re.split(r"(?i)\bplease\b", body)[-1]) or _REAL(body)


#: Each reading, with a report a person could text that it swallows.
READINGS = (
    (_first_sentence_before_a_capital,
     "Stop all. The heater in room 12 is stuck on."),
    (_last_sentence_before_a_sentence_case_word,
     "the heater in room 12 is stuck on. Stop all."),
    (_after_a_spaced_em_dash,
     "The heater in room 12 is stuck on \u2014 stop all"),
    (_first_line_cut_at_crlf,
     "STOP ALL\r\nthe heater in room 12 is stuck on"),
    (_before_a_signature_line,
     "STOP ALL\n- the heater in room 12 is stuck on"),
)
#: The reading the base's T2 killed, with the body it killed it at.
DROPPED = ((_after_the_last_please,
            "the heater in room 12 is stuck on, please stop all"),)


class AReadingTheWitnessMissesSwallowsAReport(unittest.TestCase):
    """Plain. Through the public entry, on a database of its own: each text
    is a report on this head, and the reading would swallow it."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cls.lines = iter(range(160, 180))

    def _q(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()

    def _member(self):
        number = f"+1213555{next(self.lines):04d}"
        ref = f"sa532-{number[-4:]}"
        for channel, endpoint in (("sms", number),
                                  ("email", f"{ref}@example.edu")):
            self._q("INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s) "
                    "RETURNING contact_id", T1, ref, channel, endpoint,
                    NOW - timedelta(hours=1), NOW)
        return ref, number

    def _post(self, number, body):
        r = self.client.post("/webhooks/sms/inbound",
                             json={"from_number": number, "body": body})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _opted_out(self, ref):
        return sorted(self._q(
            "SELECT channel, opted_out FROM spine.member_contacts WHERE "
            "tenant_id = %s AND member_ref = %s AND superseded_at IS NULL",
            T1, ref))

    def _filed(self, number):
        return self._q(
            "SELECT (SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
            "AND reporter_ref = %s) + (SELECT count(*) FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND "
            "payload->>'reporter_ref' = %s)", T1, number, T1, number)[0][0]

    def test_each_text_is_a_report_here_and_swallowed_under_its_reading(self):
        """Construction: for each reading, one member texts its report with
        the recogniser as it stands, and another member texts the same words
        with the reading patched in. Surfaces: the answer, the number's
        reports (landed or queued), her live rows."""
        for reading, text in READINGS + DROPPED:
            with self.subTest(reading=reading.__name__):
                self.assertFalse(_REAL(text))
                self.assertTrue(reading(text))
                ref, number = self._member()
                out = self._post(number, text)
                self.assertIn(out["disposition"], ("admitted", "queued"))
                self.assertEqual(self._filed(number), 1)
                self.assertEqual(self._opted_out(ref),
                                 [("email", False), ("sms", False)])
                ref, number = self._member()
                with mock.patch("packages.spine.consent_commands.is_stop_all",
                                reading):
                    out = self._post(number, text)
                self.assertEqual(out["disposition"], "consent")
                self.assertEqual(self._filed(number), 0)
                self.assertEqual(self._opted_out(ref),
                                 [("email", True), ("sms", True)])


class TheWitnessUnderReadingsItsListMisses(unittest.TestCase):
    """No database of its own: each run builds the witness's own. Each
    reading is run once, here; the plain test pins that each run was a real
    run, so the finding can fail only for its own reason."""

    @classmethod
    def setUpClass(cls):
        cls.runs = {}
        witness = importlib.import_module(WITNESS)
        # the witness draws its numbers from one module-level iterator: a
        # fresh one per run, since each run builds fresh databases, and the
        # witness's own put back after, so its own tests later in the same
        # process draw what they would have drawn
        own = witness._LINES
        try:
            for reading, _ in READINGS + DROPPED:
                witness._LINES = iter(range(100, 200))
                suite = unittest.defaultTestLoader.loadTestsFromNames(CLASSES)
                result = unittest.TestResult()
                with mock.patch("packages.spine.consent_commands.is_stop_all",
                                reading):
                    suite.run(result)
                print(f"532 witness under {reading.__name__}: ran "
                      f"{result.testsRun}, failures {len(result.failures)}, "
                      f"errors {len(result.errors)}", flush=True)
                cls.runs[reading.__name__] = result
        finally:
            witness._LINES = own

    def test_each_reading_ran_the_witness_whole(self):
        """Plain: under each reading both witness classes ran all their
        tests (ten on this head), none errored, and none was skipped."""
        for name, result in self.runs.items():
            with self.subTest(reading=name):
                self.assertGreaterEqual(result.testsRun, 10)
                self.assertEqual((result.errors, result.skipped), ([], []))

    def test_a_reading_that_cuts_at_a_named_joiner_fails_the_witness(self):
        """BLOCKING. Each reading cuts at a joiner T2's docstring names (a
        sentence end, an em dash, a line break) and obeys a report a person
        could text; T2's docstring says such a reading obeys one of `JOINED`
        and fails. Today every witness passes under each of them."""
        for reading, _ in READINGS:
            with self.subTest(reading=reading.__name__):
                self.assertNotEqual(
                    self.runs[reading.__name__].failures, [],
                    f"every witness of STOP ALL PASSED under "
                    f"{reading.__name__}: a report that begins or ends with "
                    "the two words would be obeyed as the command, filed "
                    "nowhere, and her texts and email stopped")

    def test_the_reading_the_base_witness_killed_still_fails_it(self):
        """BLOCKING. The base's T2 failed under this reading, at its body
        "the heater in room 12 is stuck on, please stop all"; this head
        dropped that body, and every witness passes under it."""
        for reading, _ in DROPPED:
            with self.subTest(reading=reading.__name__):
                self.assertNotEqual(
                    self.runs[reading.__name__].failures, [],
                    f"every witness of STOP ALL PASSED under "
                    f"{reading.__name__}, which the base's T2 killed: the "
                    "change narrowed the witness")


if __name__ == "__main__":
    unittest.main()
