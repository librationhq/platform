"""Issue 532, the whole-body witness of STOP ALL (branch
`buildout/stop-all-whole-body-joiners`, head 09074a7a), attacked in the
confirm round by a reviewer who built none of it.

Round one's two findings are cured: T2's generated list now varies what
stands beside each joiner (the report and the command each in two letter
cases, with and without a full stop; each dash spaced and unspaced; LF and
CRLF), the please body is back, and `test_sms_stop_all_attack_532_joiners`
passes unedited. T2 now claims that list, and keeps it.

  FINDING OPEN. The list still holds one thing fixed beside every joiner:
      the report, eight words long. A reading that cuts at a joiner the list
      names, and weighs the other piece by its length (a recogniser that
      forgives a short courtesy, "STOP ALL, thanks" or "Hi. STOP ALL"),
      obeys none of the list's bodies, and every witness passes under it.
      Four, each run:
      - the first segment, cut at a line break, a sentence end, a comma,
        colon, semicolon or dash, when one to three words follow it:
        "STOP ALL. Lift 3 stuck" is obeyed;
      - the last segment after such a joiner, when one to three words
        precede it: "Lift 3 stuck. STOP ALL" is obeyed;
      - the first line, when the rest is under 30 characters: "STOP ALL"
        LF "Lift 3 stuck on floor 2" is obeyed;
      - the last line, when what precedes it is under 30 characters:
        "Lift 3 stuck on floor 2" LF "STOP ALL" is obeyed.
      Under each, a person who reports a stuck lift beside the two words
      gets the STOP ALL answer: no report, no card, no human, and her texts
      and email stopped. This head files every one of these texts as a
      report (the plain test below drives each through the webhook), so
      nobody is worse off than on main; the gap is in the witness, for a
      recogniser nobody has written, and T2's docstring does not claim it.
      Where: `packages/spine/tests/test_sms_stop_all.py`, `REPORTS` (one
      report, in two forms) and `JOINED`; the code it is meant to hold is
      `packages/spine/consent_commands.py::is_stop_all`. A cure that
      converges: a one-word report among `REPORTS` (a length bound that
      lets any report through lets one word through), with T2's number
      pool widened to match.

Each reading is injected by construction (a patch of the recogniser the
webhook calls, through `consent_commands`'s own attribute), as
`test_sms_stop_all_attack_532_joiners` does, and the witness classes run
whole on databases they build themselves; nothing waits on the machine's
speed. Every endpoint is fictional (`example.edu`, dialable 213-555-0180 to
0199 here; the witness draws its own).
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
from packages.spine.intake.intake import engages  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)

WITNESS = "packages.spine.tests.test_sms_stop_all"
CLASSES = (WITNESS + ".StopAllWebhook", WITNESS + ".StopAllWordsInAReport")

#: The recogniser as it stands, read once, before any patch.
_REAL = cc.is_stop_all
#: The joiners T2's docstring names: a line break, a sentence end, a comma,
#: a colon, a semicolon, a hyphen, an en dash, an em dash.
_JOINER = "[\r\n.!?,:;\\-–—]"


def _words(text: str) -> int:
    return len(re.findall(r"\w+", text))


def _first_segment_with_a_short_tail(body: str) -> bool:
    """The first segment, cut at a named joiner, when one to three words
    follow it ("STOP ALL, thanks")."""
    parts = re.split(_JOINER + "+", body.strip(cc.SEP), maxsplit=1)
    return ((len(parts) == 2 and _REAL(parts[0])
             and 1 <= _words(parts[1]) <= 3) or _REAL(body))


def _last_segment_after_a_short_preamble(body: str) -> bool:
    """The last segment after a named joiner, when one to three words
    precede it ("Hi. STOP ALL")."""
    m = re.match("(?s)(.*)" + _JOINER + "+([^\r\n.!?,:;\\-–—]*)$",
                 body.strip(cc.SEP).rstrip(".!").strip(cc.SEP))
    return ((m is not None and _REAL(m.group(2))
             and 1 <= _words(m.group(1)) <= 3) or _REAL(body))


def _first_line_above_a_short_line(body: str) -> bool:
    """The first line, when the rest is under 30 characters (a sign-off)."""
    lines = body.strip(cc.SEP).split("\n", 1)
    return ((len(lines) == 2 and _REAL(lines[0])
             and len(lines[1].strip()) < 30) or _REAL(body))


def _last_line_below_a_short_line(body: str) -> bool:
    """The last line, when what precedes it is under 30 characters."""
    lines = body.strip(cc.SEP).rsplit("\n", 1)
    return ((len(lines) == 2 and _REAL(lines[1])
             and len(lines[0].strip()) < 30) or _REAL(body))


#: Each reading, with a report a person could text that it swallows.
READINGS = (
    (_first_segment_with_a_short_tail, "STOP ALL. Lift 3 stuck"),
    (_last_segment_after_a_short_preamble, "Lift 3 stuck. STOP ALL"),
    (_first_line_above_a_short_line, "STOP ALL\nLift 3 stuck on floor 2"),
    (_last_line_below_a_short_line, "Lift 3 stuck on floor 2\nSTOP ALL"),
)


class AShortReportBesideTheWordsIsSwallowedUnderItsReading(unittest.TestCase):
    """Plain. Through the public entry, on a database of its own: each text
    is a report on this head, and its reading would swallow it."""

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
        cls.lines = iter(range(180, 200))

    def _q(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()

    def _member(self):
        number = f"+1213555{next(self.lines):04d}"
        ref = f"sa532c-{number[-4:]}"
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
        with the reading patched in. No text trips the tripwire or a
        reserved word, so the recogniser alone decides. Surfaces: the
        answer, the number's reports (landed or queued), her live rows."""
        for reading, text in READINGS:
            with self.subTest(reading=reading.__name__):
                self.assertFalse(engages(text, "member_sms"))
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


class TheWitnessUnderAReadingThatWeighsTheOtherPiece(unittest.TestCase):
    """No database of its own: each run builds the witness's own. Each
    reading is run once, here; the plain test pins that each run was a real
    run, so the marked test can fail only for its own reason."""

    @classmethod
    def setUpClass(cls):
        cls.runs = {}
        witness = importlib.import_module(WITNESS)
        # the witness draws its own numbers from one module-level iterator:
        # a fresh one per run, since each run builds fresh databases, and
        # the witness's own put back after
        own = witness._LINES
        try:
            for reading, _ in READINGS:
                witness._LINES = iter(range(100, 200))
                suite = unittest.defaultTestLoader.loadTestsFromNames(CLASSES)
                result = unittest.TestResult()
                with mock.patch("packages.spine.consent_commands.is_stop_all",
                                reading):
                    suite.run(result)
                print(f"532 confirm: witness under {reading.__name__}: ran "
                      f"{result.testsRun}, failures {len(result.failures)}, "
                      f"errors {len(result.errors)}", flush=True)
                cls.runs[reading.__name__] = result
        finally:
            witness._LINES = own

    def test_each_reading_ran_the_witness_whole(self):
        """Plain: under each reading both witness classes ran all their
        tests (ten on this head), none errored, and none was skipped."""
        self.assertEqual(len(self.runs), len(READINGS))
        for name, result in self.runs.items():
            with self.subTest(reading=name):
                self.assertGreaterEqual(result.testsRun, 10)
                self.assertEqual((result.errors, result.skipped), ([], []))

    @unittest.expectedFailure
    def test_a_reading_that_weighs_the_other_piece_fails_the_witness(self):
        """OPEN. Each reading cuts at a joiner T2 names and obeys a short
        report a person could text; the module's witnesses must fail under
        each. Today every one of them passes under all four.

        EXPECTED_FAILURE: #532 T2's generated list carries a report of one word beside the two words at each joiner (or each reading here fails the witness another way); then remove this mark.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_sms_stop_all.py
        """
        passed = sorted(name for name, result in self.runs.items()
                        if not result.failures)
        self.assertEqual(
            passed, [],
            "every witness of STOP ALL PASSED under these readings: a short "
            "report beside the two words would be obeyed as the command, "
            "filed nowhere, and her texts and email stopped")


if __name__ == "__main__":
    unittest.main()
