"""#1009's attack, round one (issue 532, slice 1), by a reviewer who built
none of it: does the witness that keeps a report from being swallowed as
STOP ALL fail when the recogniser is broken the way it says it would?

The product's recogniser (`consent_commands.is_stop_all`) is right on this
head: an independent oracle of the description's bounded list agreed with it
on every code point inserted at every position of `STOP ALL`, every
replacement of each letter and of the space, and 400,000 random compositions.
What these tests read is the witness that is meant to hold it there,
`test_sms_stop_all.StopAllWebhook.
test_a_text_that_is_not_exactly_the_command_is_handled_as_before` (T2).

  F1 BLOCKING. T2's docstring names two sabotages it guards ("a recogniser
      that reads `"stop all" in body.lower()`, or only the first line") and
      says its first assertion to fail is the disposition of the smoke text.
      Its three smoke bodies cannot fail for any recogniser: each one
      engages the tripwire, and `sms_inbound` asks `engages` before it obeys
      the command, so the smoke text is filed as a report whatever
      `is_stop_all` answers. Its only body whose first line is the command
      is a smoke body, so under the first-line sabotage T2 passes whole (the
      maker's own K17 was killed by T1's `STOP\\nALL` form, never by T2).
      And three readings that swallow a report holding no tripwire word, the
      first line when it alone is the command, the last two words, the last
      paragraph, pass every test of the module, because no body in T2
      begins or ends with the command around a report the tripwire does not
      catch. A text like "STOP ALL" on its first line above "the heater in
      room 12 is stuck on", or "the heater in room 12 is stuck on, please
      stop all", would then be obeyed: her report filed nowhere, no card, no
      human, and her texts and email stopped. Where:
      `packages/spine/tests/test_sms_stop_all.py`, T2's `smoke` and `bodies`
      (lines 180 to 187) and its docstring (lines 169 to 179); the code it
      is meant to hold is `packages/spine/consent_commands.py::is_stop_all`.
      The cure is in the witness: bodies in T2 that hold no tripwire word
      and carry the command on their first line, as their last two words,
      and as their last paragraph; and a docstring that names the sabotage
      each body kills.

  W1 A PASSING WITNESS, NOT A FINDING. The change's one transaction around
      the act (`api/app.py::_sms_stop_all`) is what keeps her reachable, and
      nothing witnessed it (the maker's K24, its limit 5). Interrupted
      at the INSERT of her email row, the act leaves both rows as they were
      and no suppression, and the provider's retry completes it. Without
      the transaction (run, by construction, at each of the act's
      statements) an interruption after the supersede leaves one or both
      of her rows superseded with no live replacement; the retry finds no
      live SMS row on the number, so nobody to stop, and nothing restores
      the row: an emergency alert then has no address to reach her on that
      channel. It passes on this head and fails with the transaction
      removed; it may be dropped without changing the verdict.

  F2 OPEN (round two, on the cure `f6568d86`). F1 is cured: T2 now carries
      a report with the words on its first line, as its last two words and
      as its last paragraph, and each of F1's readings fails it. Two more
      readings that swallow a report still pass every test of the module:
      the last sentence (the words after a full stop, `!` or `?`), and the
      words after a comma, colon, semicolon or dash. Under them "the heater
      in room 12 is stuck on. Stop all." and "the heater in room 12 is
      stuck on - stop all" are obeyed: no report, no card, her texts and
      email stopped. This head files both as reports, so nobody is worse
      off than on main; the gap is in the witness, for a recogniser nobody
      has written. Where: `packages/spine/tests/test_sms_stop_all.py`, T2's
      `whole` bodies, none of which joins a report to the two words by a
      sentence end or by a dash. A cure that converges is a family rather
      than more examples: one report with no tripwire word, joined to the
      words before and after it by each joiner a reading could cut on.

Each sabotage is injected by construction (a patch of the recogniser the
webhook calls, through `consent_commands`'s own attribute), and the witness
runs whole through its own class fixture, on a database it builds itself;
nothing waits on the machine's speed. Every endpoint is fictional
(`example.edu`, dialable 415-555-01xx and 213-555-01xx).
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
SAFETY = "If this is an emergency, call 911 or campus safety now."
#: the composed STOP ALL answer, written out (never read from the code)
STOP_ALL = {"reply": SAFETY + " If this number is registered for campus "
            "notices, routine notices to you are now stopped by text and by "
            "email. Emergency alerts may still be sent. Reply START to turn "
            "routine texts back on. DRAFT \u2014 not seated",
            "disposition": "consent", "emergency_redirect": False}

WITNESS = "packages.spine.tests.test_sms_stop_all"
CLASS = WITNESS + ".StopAllWebhook"
T2 = CLASS + ".test_a_text_that_is_not_exactly_the_command_is_handled_as_before"

#: The recogniser as it stands, read once, before any patch.
_REAL = cc.is_stop_all


def _first_line(body: str) -> bool:
    """The sabotage T2's docstring names, as the maker's K17 wrote it: only
    the first line is read."""
    return _REAL(body.strip(cc.SEP).split("\n")[0])


def _first_line_when_alone(body: str) -> bool:
    """The first line, when that line alone is the command; otherwise the
    whole body, so every listed form of T1 is still obeyed."""
    return _REAL(body.strip(cc.SEP).split("\n")[0]) or _REAL(body)


def _last_two_words(body: str) -> bool:
    """The last two words of the message, after the listed punctuation."""
    words = cc._SEP_RUN.split(body.strip(cc.SEP).rstrip(".!").strip(cc.SEP))
    return _REAL(" ".join(words[-2:]))


def _last_paragraph(body: str) -> bool:
    """What follows the last blank line (a reply quote or a report above)."""
    tail = body.strip(cc.SEP).replace("\r\n", "\n").split("\n\n")[-1]
    return _REAL(tail)


def _last_sentence(body: str) -> bool:
    """The last sentence: what follows the last full stop, `!` or `?`."""
    return (_REAL(re.split(r"(?<=[.!?])\s+", body.strip(cc.SEP))[-1])
            or _REAL(body))


def _after_a_dash(body: str) -> bool:
    """The words after the last comma, colon, semicolon or dash."""
    return (_REAL(re.split("[,:;\\-\u2013\u2014]", body)[-1])
            or _REAL(body))


class TheWitnessOfTheWholeBody(unittest.TestCase):
    """F1. No database of its own: each run builds the witness's own."""

    def _run(self, name: str, sabotage):
        witness = importlib.import_module(WITNESS)
        # the witness draws its numbers from one module-level iterator; a
        # fresh one per run, since each run builds a fresh database
        witness._LINES = iter(range(100, 200))
        suite = unittest.defaultTestLoader.loadTestsFromName(name)
        result = unittest.TestResult()
        with mock.patch("packages.spine.consent_commands.is_stop_all",
                        sabotage):
            suite.run(result)
        failing = sorted({str(t) for t, _ in result.failures})
        print(f"F1 {name.rsplit('.', 1)[-1]} under {sabotage.__name__}: ran "
              f"{result.testsRun}, failures {len(result.failures)}, errors "
              f"{len(result.errors)}: {failing}", flush=True)
        self.assertEqual(result.errors, [],
                         "the witness errored: it did not run as a test")
        return result

    def test_F1a_T2_fails_under_the_first_line_sabotage_its_docstring_names(
            self):
        """BLOCKING. T2 claims the first-line reader as its sabotage; with
        it, every one of T2's subtests passes, because its one first-line
        body engages the tripwire and is a report whatever the recogniser
        says."""
        result = self._run(T2, _first_line)
        self.assertEqual(result.testsRun, 1)
        self.assertNotEqual(
            result.failures, [],
            "T2 PASSED with the recogniser reading only the first line, the "
            "sabotage its own docstring names: its smoke bodies engage the "
            "tripwire, so they can never witness the recogniser, and no other "
            "body of T2 carries the command on its first line")

    def test_F1b_a_report_that_begins_or_ends_with_the_words_is_witnessed(
            self):
        """BLOCKING. Each reading here obeys every listed form of T1 and
        swallows a report holding no tripwire word that begins or ends with
        the two words. The module's witnesses must fail under each."""
        for sabotage in (_first_line_when_alone, _last_two_words,
                         _last_paragraph):
            with self.subTest(sabotage=sabotage.__name__):
                result = self._run(CLASS, sabotage)
                self.assertNotEqual(
                    result.failures, [],
                    f"every witness of StopAllWebhook PASSED under "
                    f"{sabotage.__name__}: a report that "
                    f"{'begins' if 'first' in sabotage.__name__ else 'ends'} "
                    "with STOP ALL and holds no tripwire word would be obeyed "
                    "as the command, filed nowhere, and nobody would see it")


class TheWholeBodyBeyondTheNamedReadings(unittest.TestCase):
    """F2. No database of its own: each run builds the witness's own. Each
    reading is run once, here; the plain test pins that each run was a real
    run, so the marked test can fail only for its own reason."""

    @classmethod
    def setUpClass(cls):
        cls.runs = {}
        for sabotage in (_last_sentence, _after_a_dash):
            witness = importlib.import_module(WITNESS)
            witness._LINES = iter(range(100, 200))
            suite = unittest.defaultTestLoader.loadTestsFromName(CLASS)
            result = unittest.TestResult()
            with mock.patch("packages.spine.consent_commands.is_stop_all",
                            sabotage):
                suite.run(result)
            print(f"F2 StopAllWebhook under {sabotage.__name__}: ran "
                  f"{result.testsRun}, failures {len(result.failures)}, "
                  f"errors {len(result.errors)}", flush=True)
            cls.runs[sabotage.__name__] = result

    def test_F2_each_reading_ran_the_witness_whole(self):
        """Plain: under each reading the witness's class ran all its tests,
        none errored, and none was skipped."""
        for name, result in self.runs.items():
            with self.subTest(sabotage=name):
                self.assertEqual((result.testsRun, result.errors,
                                  result.skipped), (9, [], []))

    @unittest.expectedFailure
    def test_F2_a_report_ending_after_a_sentence_or_a_dash_is_witnessed(
            self):
        """OPEN. Under the last-sentence and the after-a-dash readings, the
        module's witnesses must fail; today every one of them passes.

        EXPECTED_FAILURE: #532 T2 carries a report with no tripwire word that ends with the two words after a sentence end, and one that ends with them after a dash; then remove this mark.
        EXPECTED_FAILURE_PATH: packages/spine/tests/test_sms_stop_all.py
        """
        for name, result in self.runs.items():
            with self.subTest(sabotage=name):
                self.assertNotEqual(
                    result.failures, [],
                    f"every witness of StopAllWebhook PASSED under {name}: a "
                    "report that ends with STOP ALL after a sentence end or a "
                    "dash and holds no tripwire word would be obeyed as the "
                    "command, filed nowhere")


class AnInterruptedStopAll(unittest.TestCase):
    """W1. A PASSING WITNESS, NOT A FINDING (the module docstring's W1)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        # the provider sees what a crashed request answers: a 500
        cls.client = TestClient(app, raise_server_exceptions=False)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))

    def _q(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()

    def _post(self, number):
        return self.client.post("/webhooks/sms/inbound",
                                json={"from_number": number,
                                      "body": "STOP ALL"})

    def _live(self, ref):
        return sorted(self._q(
            "SELECT channel, opted_out, source FROM spine.member_contacts "
            "WHERE tenant_id = %s AND member_ref = %s AND superseded_at IS "
            "NULL", T1, ref))

    def _suppressed(self, number):
        return self._q(
            "SELECT suppressed, source FROM spine.channel_suppressions WHERE "
            "tenant_id = %s AND channel = 'sms' AND endpoint = %s AND "
            "superseded_at IS NULL", T1, number)

    def test_W1_an_act_interrupted_between_her_two_rows_is_all_or_nothing(
            self):
        """Construction: a member with live, opted-in SMS and email rows; an
        injected failure on the act's own INSERT of her email row (matched
        by the act's source word, so only the webhook's statement), as a
        connection that dies there would fail. Surfaces: the answer the
        provider sees, her live rows, the number's live suppression, the
        reports; then the provider's retry with nothing injected. Sabotage:
        the maker's K24 (`conn.transaction()` removed from `_sms_stop_all`).
        First assertion expected to fail: her live rows after the 500."""
        ref = "sa-interrupted"
        number = f"+1213555{150:04d}"
        for channel, endpoint in (("sms", number),
                                  ("email", f"{ref}@example.edu")):
            self._q("INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s) "
                    "RETURNING contact_id", T1, ref, channel, endpoint,
                    NOW - timedelta(hours=1), NOW)
        before = self._live(ref)
        self.assertEqual(before, [("email", False, "sis.contacts"),
                                  ("sms", False, "sis.contacts")])
        real = psycopg.Cursor.execute

        def execute(cur, query, params=None, **kw):
            if (isinstance(query, str) and "member_sms_stop_all" in query
                    and params and params[2] == "email"):
                raise psycopg.OperationalError(
                    "injected: the connection died between her two rows")
            return real(cur, query, params, **kw)
        with mock.patch.object(psycopg.Cursor, "execute", execute):
            interrupted = self._post(number)
        self.assertEqual(interrupted.status_code, 500, interrupted.text)
        self.assertEqual(self._live(ref), before,
                         "an interrupted STOP ALL left her half stopped")
        self.assertEqual(self._suppressed(number), [])
        retried = self._post(number)
        self.assertEqual((retried.status_code, retried.json()),
                         (200, STOP_ALL))
        self.assertEqual(self._live(ref),
                         [("email", True, "member_sms_stop_all"),
                          ("sms", True, "member_sms_stop_all")])
        self.assertEqual(self._suppressed(number), [(True, "sms_stop_all")])
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s AND "
            "reporter_ref = %s", T1, number)[0][0], 0)


if __name__ == "__main__":
    unittest.main()
