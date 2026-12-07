"""#532, SLICE 1: A MEMBER'S STOP ALL IS OBEYED HOWEVER IT IS SPACED.

Ruling 211: STOP ALL by text withholds a member's routine notices on every
channel, and emergency alerts may still be sent. On main a text whose whole
body is `STOP ALL` falls through to intake: it is filed as a report for a
human and changes neither of her contact choices.

The rule built here (`consent_commands.is_stop_all`): exactly two words of
ASCII letters, STOP then ALL in any letter case, separated and surrounded only
by space, tab, CR, LF or no-break space, optionally ending in one run of `.`
and `!`. It is obeyed only when the tripwire and the reserved-word reading do
not engage the text, and only on a fictional campus, because its reply is a
DRAFT sentence the founder has not seated (ruling 201).

Every act is a public entry: `POST /webhooks/sms/inbound`, and for the send
side a signed-in seat's approval and `worker.beat` with fixed clocks passed
in. What a stranger reads: the JSON answer, `spine.reports` and the intake
overflow for the number, the live `spine.member_contacts` rows, the live
`spine.channel_suppressions` rows, what each fake adapter was handed, the
delivery rows and `spine.restore_reach_tasks`.

Fixtures are fictional: example.edu mail, dialable 415-555-01xx numbers, each
used once in this module, and T2's own 212-555-01xx and 617-555-01xx, each
used once in each run of T2.
"""
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_withdrawn_fallback as wf  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 11, 24, 9, 0, tzinfo=timezone.utc)

# main's own words, written out, never read from the module under test
SAFETY = "If this is an emergency, call 911 or campus safety now."
STOP_ALL = {"reply": SAFETY + " If this number is registered for campus "
            "notices, routine notices to you are now stopped by text and by "
            "email. Emergency alerts may still be sent. Reply START to turn "
            "routine texts back on. DRAFT \u2014 not seated",
            "disposition": "consent", "emergency_redirect": False}
MAIN_STOP = SAFETY + (" If this number is registered for campus notices, it "
                      "is now opted out of routine texts; reply START to opt "
                      "back in. Emergency alerts may still be sent.")
MAIN_START = SAFETY + (" If this number is registered for campus notices, it "
                       "is now opted in; reply STOP to opt out of routine "
                       "texts.")
MAIN_HELP = SAFETY + (" Campus notices: reply STOP to opt out, START to opt "
                      "in. To report a campus issue, describe it in a "
                      "message.")

#: A report with no tripwire word and no reserved word: T2 asserts that the
#: answer to each body built from it carries `emergency_redirect` False.
REPORT = "the heater in room 12 is stuck on"
#: Each piece in two forms, so that what stands beside a joiner varies too:
#: typed in a hurry (all lower case, or the bare upper-case command, no full
#: stop) and written out (sentence case, ending in a full stop).
REPORTS = (REPORT, "The heater in room 12 is stuck on.")
COMMANDS = ("STOP ALL", "Stop all.")
#: Each joiner a reading of part of a text could cut on: a line break (LF,
#: CRLF), a blank line (LF, CRLF), a sentence end (full stop, `!`, `?`), a
#: comma, a colon, a semicolon, a dash (hyphen, en dash, em dash, each
#: unspaced and set off by spaces), a line break followed by a dash or two
#: (a list item, a signature line) and a single space.
JOINERS = ("\n", "\r\n", "\n\n", "\r\n\r\n", ". ", "! ", "? ", ", ", ": ",
           "; ", "-", " - ", "–", " – ", "—", " — ",
           "\n- ", "\n-- ", " ")


def _join(first: str, joiner: str, then: str) -> str:
    """`first`, the joiner, `then`. A joiner that is itself punctuation takes
    the place of `first`'s full stop, as a person would write it."""
    if joiner[0] in ".!?,:;":
        first = first.rstrip(".")
    return first + joiner + then


#: Every report form joined to every command form, the two words placed
#: before it, then after it, by each joiner: one generated list, T2's
#: witnesses of the whole body. 2 x 2 x 19 x 2 = 152 joinings make 148
#: distinct bodies: after a full stop the single space is the full-stop
#: joiner, and each body is kept once, in its first place.
JOINED = tuple(dict.fromkeys(
    tuple(_join(c, j, r) for j in JOINERS for r in REPORTS for c in COMMANDS)
    + tuple(_join(r, j, c) for j in JOINERS for r in REPORTS
            for c in COMMANDS)))
#: A polite command at the end of a report: the base's T2 carried it, and
#: the reading "the words after the last `please`" fails at it alone.
POLITE = REPORT + ", please stop all"

_LINES = iter(range(100, 200))


def _number():
    return f"+1415555{next(_LINES):04d}"


def _pool(*areas):
    """Dialable fictional numbers, 100 for each area code named, drawn by T2
    alone: a fresh pool for each run of T2, so the module's own 100 above
    are left to the other tests (and to any harness that runs T2 again in
    the same process)."""
    return iter([f"+1{area}555{line:04d}" for area in areas
                 for line in range(100, 200)])


class StopAllWebhook(unittest.TestCase):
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

    # ── fixture and reads ────────────────────────────────────────────
    def _q(self, sql, *args):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()

    def _member(self, number=None):
        """A member with live, opted-in rows: SMS on `number` (a fresh one by
        default) and email."""
        ref = f"sa-{wf._letters()}"
        number = number or _number()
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

    def _live(self, ref):
        """Her live rows: {channel: (contact_id, endpoint, opted_out,
        source)}."""
        return {c: (str(i), e, o, s) for c, i, e, o, s in self._q(
            "SELECT channel, contact_id, endpoint, opted_out, source FROM "
            "spine.member_contacts WHERE tenant_id = %s AND member_ref = %s "
            "AND superseded_at IS NULL", T1, ref)}

    def _suppressed(self, number):
        """The number's live SMS suppressions: [(suppressed, source)]."""
        return self._q("SELECT suppressed, source FROM "
                       "spine.channel_suppressions WHERE tenant_id = %s AND "
                       "channel = 'sms' AND endpoint = %s AND superseded_at "
                       "IS NULL", T1, number)

    def _filed(self, number):
        """Reports from the number, landed or queued past the damper's cap."""
        return self._q(
            "SELECT (SELECT count(*) FROM spine.reports WHERE tenant_id = %s "
            "AND reporter_ref = %s) + (SELECT count(*) FROM "
            "spine.intake_overflow WHERE tenant_id = %s AND "
            "payload->>'reporter_ref' = %s)", T1, number, T1, number)[0][0]

    def _stopped(self, ref, number):
        live = self._live(ref)
        self.assertEqual(sorted(live), ["email", "sms"])
        self.assertEqual((live["sms"][1], live["email"][1]),
                         (number, f"{ref}@example.edu"), "an endpoint moved")
        for channel, (_, _, opted_out, source) in live.items():
            self.assertEqual((opted_out, source),
                             (True, "member_sms_stop_all"), channel)
        self.assertEqual(self._suppressed(number), [(True, "sms_stop_all")])
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.channel_suppressions WHERE tenant_id "
            "= %s AND endpoint = %s", T1, f"{ref}@example.edu")[0][0], 0,
            "her email address was suppressed: START cannot lift that, and "
            "it outlives her")

    # ── the witnesses ────────────────────────────────────────────────
    def test_each_listed_form_is_obeyed_and_files_nothing(self):
        """T1. Failure: a real STOP ALL, spaced, cased or punctuated as people
        type it, is filed as a report and obeyed nowhere.

        Construction: each listed form from its own member, who has live,
        opted-in SMS and email rows. Surfaces: the whole JSON answer; the
        number's reports; her live rows; the number's live suppression.
        The edges of the list each have a form here and a body in T2: tab,
        CR and no-break space around the words (obeyed) against an em space
        or VT around them, an em space before them alone and a VT after them
        alone (reports); a mixed run of `.` and `!` (obeyed) against two
        runs (a report).
        RED ON MAIN: main answers `admitted` and files a report."""
        forms = ("STOP ALL", "stop all", "Stop All", "Stop all", "sToP aLl",
                 "STOP  ALL", "STOP\tALL", "STOP\nALL", "STOP\r\nALL",
                 "STOP\u00a0ALL", " STOP ALL ", "\nstop all\n", "STOP ALL.",
                 "Stop all!", "STOP ALL!!", "stop all .", "\tSTOP ALL\t",
                 "\rSTOP ALL\r", "\u00a0STOP ALL\u00a0", "Stop all!.!")
        for form in forms:
            with self.subTest(form=form):
                ref, number = self._member()
                self.assertEqual(self._post(number, form), STOP_ALL)
                self.assertEqual(self._filed(number), 0)
                self._stopped(ref, number)

    def test_a_text_that_is_not_exactly_the_command_is_handled_as_before(
            self):
        """T2. Failure: a report that contains the words, or a form outside
        the rule, is obeyed as the command: she is stopped and no human sees
        her report.

        Construction: each body from its own member with live, opted-in rows.
        Surfaces: the answer; her live rows; the number's suppressions; the
        number's reports (landed, or queued past the damper's cap of 20 a
        minute). GREEN ON MAIN BY CONSTRUCTION: main answers every body here
        with a report (the control characters included: the webhook's text
        rule refuses only a NUL and a lone surrogate).

        THE RECOGNISER'S WITNESSES ARE `JOINED`, ONE GENERATED LIST, AND
        `POLITE`. `JOINED` is each of `REPORTS` (a report with no tripwire
        word and no reserved word, in lower case, and in sentence case with a
        full stop) with each of `COMMANDS` (`STOP ALL`, `Stop all.`) placed
        before it and after it by each of `JOINERS` (LF, CRLF, a blank line
        of each, full stop, `!`, `?`, comma, colon, semicolon, hyphen, en
        dash and em dash each unspaced and spaced, a line break followed by
        `-` or `--`, single space): 148 distinct bodies. `POLITE` is the
        lower-case report, a comma and `please stop all`. What this test
        claims is that list: each of those bodies is filed as a report. It
        does not claim that every reading which cuts at those joiners obeys
        one of them; the readings it was run against are named below, with
        the ones it does not catch. Each answer must carry
        `emergency_redirect` False: a body the tripwire catches is a report
        whatever the recogniser answers, and could witness nothing (#1009's
        round-one finding).

        WHAT EACH BODY ASSERTS HOLDS ON BOTH SIDES OF THE DAMPER'S CAP. This
        test posts more than 20 reports, and the damper counts its window by
        the database's `now()`, with no clock a test can pass in; which
        bodies land and which are queued depends on what was filed before
        and on the machine's speed, and nothing here sleeps to steer it. So
        each body asserts only: the disposition is `admitted` or `queued`
        (an obeyed command answers `consent` before the damper runs, so a
        body obeyed by mistake fails here wherever it sits), one filed row,
        her contacts unchanged, no suppression, no DRAFT in the reply. The
        exact reply, card and lane are asserted for three of `JOINED`,
        posted first on a database of their own (`StopAllWordsInAReport`).
        T2 draws its numbers from a pool of its own (`_pool`), so the
        generated list does not spend the module's 100.

        Under each sabotage the first assertion to fail is the disposition
        (`consent`) of the body named, R being the lower-case report and R.
        the sentence-case one (each run, recorded in the pull request):
        - `"stop all" in body.lower()`; only the first line; the first line
          when it alone is the command; the first two words; the first two
          words when a line break follows them; any whole line; the text
          before the first joiner of any kind; one clause removed; a
          word-bounded search; the letters case-folded; any line after a
          `>` marker: `STOP ALL` LF R;
        - the text up to the first full stop; the first sentence; the last
          punctuated sentence: `Stop all.` LF R;
        - the first sentence where a capital follows: `Stop all.` LF R.;
        - the first line, lines cut at CRLF: `STOP ALL` CRLF R;
        - the words before the first comma, colon, semicolon or dash:
          `STOP ALL, ` R; before the first `?`: `STOP ALL? ` R; before the
          first hyphen: `STOP ALL-` R; before the first spaced em dash:
          `STOP ALL — ` R;
        - the body before a signature line: `STOP ALL` LF `- ` R;
        - the last two words; the last line; the text after the last joiner
          of any kind: R LF `STOP ALL`;
        - the last paragraph: R, a blank line, `STOP ALL`;
        - the last sentence; the last sentence where a capital follows:
          R. LF `STOP ALL`;
        - the last sentence where a capital and a small letter follow:
          R. LF `Stop all.`;
        - the words after the last `?`, `!`, colon, semicolon, comma, en
          dash or em dash: R, then that joiner (a dash unspaced), then
          `STOP ALL`; after the last comma, colon, semicolon or dash of any
          kind: R `, STOP ALL`; after a spaced em dash: R ` — STOP ALL`;
        - the words after the last `please`: `POLITE`.
        The near-misses after the smoke bodies hold the edges of the bounded
        list. Their first failures: `,` `;` `:` taken into the trailing run:
        `STOP ALL,`; VT and FF as separators: `STOP\\x0bALL`; every Unicode
        white space stripped at both ends: `\\u2003STOP ALL\\x0b`; at the
        leading end alone: `\\u2003STOP ALL`; at the trailing end alone:
        `STOP ALL\\x0b`.
        NOT CAUGHT HERE, AND NOT CLAIMED: the words inside quotation marks
        or parentheses (no body holds either); the words after a greeting,
        and the first 160 characters (each obeys only a text that is a
        greeting, or padding, beside the exact command; none of these
        bodies is one).

        THE SMOKE BODIES WITNESS THE ORDER, NOT THE RECOGNISER: each trips the
        tripwire, which `sms_inbound` reads before any command, so they are
        reports whatever `is_stop_all` answers. Sabotage: the `engages` guard
        dropped (T3 is that guard's own witness)."""
        smoke = ("please stop all the smoke",
                 "please stop all the smoke in the stairwell",
                 "STOP ALL\nthere is smoke in room 12")
        bodies = JOINED + (POLITE,) + smoke + (
            "stop all the water leaking in room 12", "STOP-ALL", "STOP_ALL",
            "STOP, ALL", "STOP ALL?", "STOP ALL TEXTS", "S T O P ALL",
            "\uff33\uff34\uff2f\uff30 \uff21\uff2c\uff2c", "STOP\u3000ALL",
            "STOP\x1fALL", "STOP\u200bALL", "\u017ftop all", "STOP ALL,",
            "STOP ALL;", "STOP ALL:", "STOP\x0bALL", "STOP\x0cALL",
            "\u2003STOP ALL\x0b", "\u2003STOP ALL", "STOP ALL\x0b",
            "STOP ALL. !")
        numbers = _pool("212", "617")
        for body in bodies:
            with self.subTest(body=body):
                ref, number = self._member(next(numbers))
                before = self._live(ref)
                out = self._post(number, body)
                self.assertIn(out["disposition"], ("admitted", "queued"))
                self.assertNotIn("DRAFT", out["reply"])
                self.assertEqual(self._filed(number), 1)
                self.assertEqual(self._live(ref), before)
                self.assertEqual(self._suppressed(number), [])
                if body in smoke:
                    self.assertIs(out["emergency_redirect"], True)
                if body in JOINED + (POLITE,):
                    self.assertIs(out["emergency_redirect"], False)

    def test_the_tripwire_wins_over_a_recognised_form(self):
        """T3. Failure: a future tripwire stem, or a future reserved word on
        the SMS channel, that matches the words loses to the command, so a
        danger text is swallowed.

        Construction: `intake.tripwire_hit`, then `intake.reserved_word_hit`,
        answers True for one post of `STOP ALL` each. Surfaces: the answer,
        the number's reports, her live rows, the number's suppressions. GREEN
        ON MAIN (a report there). Sabotage: drop the `engages` guard, or
        give it the web's reading (no channel). First assertion expected to
        fail: the disposition."""
        for seam in ("tripwire_hit", "reserved_word_hit"):
            with self.subTest(seam=seam):
                ref, number = self._member()
                before = self._live(ref)
                with mock.patch("packages.spine.intake.intake." + seam,
                                return_value=True):
                    out = self._post(number, "STOP ALL")
                self.assertIn(out["disposition"], ("admitted", "queued"))
                self.assertIs(out["emergency_redirect"], True)
                self.assertEqual(self._filed(number), 1)
                self.assertEqual(self._live(ref), before)
                self.assertEqual(self._suppressed(number), [])

    def test_a_retried_stop_all_writes_once_and_answers_the_same(self):
        """T4. Failure: a provider retry grows undeletable history, or the
        second reply differs. Construction: three posts from one matched
        member. Surfaces: every `member_contacts` row of hers and every
        `channel_suppressions` row of the number (not only live ones); the
        answers; the reports. RED ON MAIN."""
        ref, number = self._member()

        def counts():
            return (self._q("SELECT count(*) FROM spine.member_contacts "
                            "WHERE tenant_id = %s AND member_ref = %s",
                            T1, ref)[0][0],
                    self._q("SELECT count(*) FROM spine.channel_suppressions "
                            "WHERE tenant_id = %s AND endpoint = %s",
                            T1, number)[0][0])
        first = self._post(number, "STOP ALL")
        after_first = counts()
        again = [self._post(number, form) for form in ("STOP ALL", "stop all")]
        self.assertEqual(counts(), after_first)
        self.assertEqual(after_first, (4, 1))
        self.assertEqual([first] + again, [STOP_ALL] * 3)
        self.assertEqual(self._filed(number), 0)
        self._stopped(ref, number)

    def test_an_unmatched_number_records_its_own_stop_and_answers_alike(self):
        """T5. Failure: no member is behind the number, and the answer
        crashes, reveals that the number is not registered, or records no
        stop. Construction: STOP ALL from a number no member holds, and from
        a matched member. Surfaces: both answers; the number's suppression;
        `member_contacts` rows on that endpoint; the reports. RED ON MAIN."""
        stranger = _number()
        _, matched = self._member()
        self.assertEqual(self._post(stranger, "STOP ALL"),
                         self._post(matched, "STOP ALL"))
        self.assertEqual(self._post(stranger, "Stop all"), STOP_ALL)
        self.assertEqual(self._suppressed(stranger), [(True, "sms_stop_all")])
        self.assertEqual(self._q("SELECT count(*) FROM spine.member_contacts "
                                 "WHERE tenant_id = %s AND endpoint = %s",
                                 T1, stranger)[0][0], 0)
        self.assertEqual(self._filed(stranger), 0)

    def test_stop_then_stop_all_stops_her_email(self):
        """T6. Failure: she sends STOP, sees that email continues, sends
        STOP ALL, and her email keeps coming while the reply says it stopped
        (the `opted_out IS DISTINCT FROM` lookup finds nobody once her SMS row
        is opted out). Surfaces: her live rows (the SMS row's id: not
        rewritten); the answer; the reports. RED ON MAIN."""
        ref, number = self._member()
        self.assertEqual(self._post(number, "STOP")["reply"], MAIN_STOP)
        sms = self._live(ref)["sms"]
        self.assertEqual(sms[2:], (True, "member_sms_stop"))
        self.assertEqual(self._post(number, "STOP ALL"), STOP_ALL)
        live = self._live(ref)
        self.assertEqual(live["sms"], sms, "her STOP row was rewritten")
        self.assertEqual(live["email"][2:], (True, "member_sms_stop_all"))
        self.assertEqual(self._filed(number), 0)

    def test_only_live_holders_of_the_number_are_stopped(self):
        """T7. Failure: the wrong people are stopped: an old number stops its
        former holder, or one member's text stops an unrelated member.

        Construction: A's SMS row for N1 is superseded by a live row for N2;
        B holds N3; C and D both hold N4 live. STOP ALL from N1, then N4.
        Surfaces: each member's live rows; N1's suppression. RED ON MAIN (N1
        and N4 record nothing there; C and D stay opted in)."""
        a, n1 = self._member()
        n2 = _number()
        self._q("UPDATE spine.member_contacts SET superseded_at = now() "
                "WHERE tenant_id = %s AND member_ref = %s AND channel = 'sms' "
                "RETURNING contact_id", T1, a)
        self._q("INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,'sms',%s,'sis.contacts',%s,%s) RETURNING contact_id",
                T1, a, n2, NOW, NOW)
        b, _ = self._member()
        c, n4 = self._member()
        d, _ = self._member(n4)
        before = {m: self._live(m) for m in (a, b)}
        self.assertEqual(self._post(n1, "STOP ALL"), STOP_ALL)
        self.assertEqual(self._post(n4, "STOP ALL"), STOP_ALL)
        self.assertEqual({m: self._live(m) for m in (a, b)}, before)
        self.assertEqual(self._suppressed(n1), [(True, "sms_stop_all")])
        for m in (c, d):
            self._stopped(m, n4)

    def test_on_a_campus_that_is_not_fictional_stop_all_is_handled_as_on_main(
            self):
        """T8 (#532, updated by #2322). Failure: an unseated DRAFT or cross-channel
        email stop reaches a real campus, OR `STOP ALL` falls through to report
        intake with 0 SMS opt-outs recorded (TCPA/CTIA breach).

        #2322 upgraded non-fictional `STOP ALL` from the old intake fall-through
        to seated SMS STOP (`MAIN_STOP`, SMS opted out, SMS suppression recorded,
        0 reports filed) while still withholding the unseated `SMS_STOP_ALL_REPLY`
        DRAFT and email opt-out (Ruling 201).

        Construction: the campus's `synthetic` flag off for the test (restored in
        `finally`, as `test_appeals` does). Surfaces: the answer; the reports;
        her live rows; the suppressions. Sabotage: drop the `synthetic` check.
        First assertion expected to fail: the exact seated reply (`MAIN_STOP`,
        no `DRAFT` / `by email`), followed by email opted out and `sms_stop_all`."""
        ref, number = self._member()
        before = self._live(ref)
        self._q("UPDATE spine.tenants SET synthetic = false WHERE "
                "tenant_id = %s RETURNING tenant_id", T1)
        try:
            out = self._post(number, "STOP ALL")
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true WHERE "
                    "tenant_id = %s RETURNING tenant_id", T1)
        self.assertEqual(out, {"reply": MAIN_STOP, "disposition": "consent",
                               "emergency_redirect": False})
        self.assertNotIn("DRAFT", out["reply"])
        self.assertNotIn("by email", out["reply"])
        self.assertEqual(self._filed(number), 0)
        live = self._live(ref)
        self.assertEqual(live["sms"][2:], (True, "member_sms_stop"))
        self.assertEqual(live["email"], before["email"])
        self.assertEqual(self._suppressed(number), [(True, "sms_stop")])

    def test_every_other_carrier_keyword_answers_as_on_main(self):
        """Failure: the new branch reaches the other carrier keywords: STOP
        or STOPALL becomes STOP ALL (her email stopped unasked), or a
        keyword's answer changes. Construction: each keyword from its own
        member with both rows. Surfaces: the whole answer, against main's
        words written out here; her live email row; the reports. GREEN ON
        MAIN BY CONSTRUCTION. Sabotage: a recogniser that also accepts one
        word, or `STOPALL`. First assertion expected to fail: that keyword's
        answer."""
        stop = {"reply": MAIN_STOP, "disposition": "consent",
                "emergency_redirect": False}
        start = dict(stop, reply=MAIN_START)
        info = {"reply": MAIN_HELP, "disposition": "help",
                "emergency_redirect": False}
        cases = [(w, stop) for w in ("STOP", "STOPALL", "UNSUBSCRIBE",
                                     "CANCEL", "END", "QUIT", " stop ")]
        cases += [(w, start) for w in ("START", "UNSTOP", "YES")]
        cases += [("INFO", info)]
        for word, answer in cases:
            with self.subTest(word=word):
                ref, number = self._member()
                self.assertEqual(self._post(number, word), answer)
                self.assertEqual(self._filed(number), 0)
                self.assertEqual(self._live(ref)["email"][2:],
                                 (False, "sis.contacts"))
        ref, number = self._member()
        out = self._post(number, "HELP")
        self.assertEqual(out["reply"], MAIN_HELP)
        self.assertIn(out["disposition"], ("admitted", "queued"))
        self.assertEqual(self._filed(number), 1)
        self.assertEqual(self._live(ref)["email"][2:], (False, "sis.contacts"))


class StopAllWordsInAReport(unittest.TestCase):
    """The first reports of a database of their own, read whole: what T2
    cannot assert past the damper's cap.

    `StopAllWebhook`'s fixture: its `setUpClass` calls `db_util.start_db()`,
    which gives each class a fresh database, and this class has one test, so
    the bodies below are the first reports its window counts. The test
    checks that rather than assuming it."""

    _w = StopAllWebhook.__dict__
    setUpClass = _w["setUpClass"]
    _q, _member, _post = _w["_q"], _w["_member"], _w["_post"]
    _live, _suppressed = _w["_live"], _w["_suppressed"]

    def test_the_first_reports_with_the_words_are_filed_as_on_main(self):
        """T2a. Failure: a report that begins or ends with the two words is
        filed, but not as main files it: another reply, no card, or another
        lane than a report without them.

        Construction: three bodies of T2's `JOINED`, each from its own member
        with live, opted-in rows, posted first on this class's database:
        three are under the cap of 20 a minute, and each has its own content
        key, so the burst throttle (which queues a third identical text)
        holds none of them. Surfaces: the whole answer; the number's reports
        joined to their cards, with the lane; her live rows; the number's
        suppressions. GREEN ON MAIN BY CONSTRUCTION. Sabotage: a reading
        that obeys one of these bodies (the first line, the last sentence, or
        the words after a dash). First assertion expected to fail: the whole
        answer (`consent`)."""
        first = ("STOP ALL\n" + REPORT, REPORT + ". STOP ALL",
                 REPORT + " - STOP ALL")
        self.assertLessEqual(set(first), set(JOINED))
        self.assertEqual(self._q(
            "SELECT (SELECT count(*) FROM spine.reports WHERE tenant_id = %s)"
            " + (SELECT count(*) FROM spine.intake_overflow WHERE tenant_id "
            "= %s)", T1, T1), [(0,)], "these bodies are not the first filed")
        for body in first:
            with self.subTest(body=body):
                ref, number = self._member()
                before = self._live(ref)
                self.assertEqual(self._post(number, body), {
                    "reply": "Your report was received. " + SAFETY,
                    "disposition": "admitted", "emergency_redirect": False})
                self.assertEqual(self._q(
                    "SELECT r.content_text, r.intake_priority FROM "
                    "spine.reports r JOIN spine.cards c ON c.tenant_id = "
                    "r.tenant_id AND c.card_id = r.card_id WHERE "
                    "r.tenant_id = %s AND r.reporter_ref = %s", T1,
                    number), [(body, "normal")])
                self.assertEqual(self._live(ref), before)
                self.assertEqual(self._suppressed(number), [])


class StopAllThenBeat(unittest.TestCase):
    """The send side, unchanged by this slice, read through the worker's beat
    (`test_first_channel_she_has`'s fixture)."""

    _wf = wf.WithdrawnFallback.__dict__
    setUpClass = _wf["setUpClass"]
    _person, _sign_in, _approve = (_wf["_person"], _wf["_sign_in"],
                                   _wf["_approve"])
    _quiet_over, _tasks = _wf["_quiet_over"], _wf["_tasks"]
    _db_now = _wf["_db_now"]

    def _number(self):
        return _number()

    def _stopped_then_beat(self, *, open_emergency):
        """One ordinary resident of a fresh space, with live `sms` and
        `email`. She texts STOP ALL (after a danger text when
        `open_emergency`); then a routine and an urgent notice for her space
        are drafted and approved, and one beat runs outside quiet hours.

        THE SEND CLOCK IS THE DATABASE'S NOW, READ ONCE AND PASSED IN, as
        `test_sms_accept_is_dispatched` does: restore-reach closes an
        accepted channel when its window has passed the database's `now()`
        (`restore_reach._CLOSED`), so a send clock days away from it would
        close the urgent notice's channels at once and open an
        `unreached_timeout` task no person caused. Quiet hours are set away
        from that instant, so the time of day decides nothing. Returns her ref, phone, the two notices, what each fake was
        handed, and the delivery rows."""
        tag = wf._letters()
        space, ref = f"space-sa-{tag}", f"sa-{tag}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES (%s,%s,%s,%s,'space',"
                "%s,'asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (T1, wf.RELEASE, self.ontology, space, f"Stop Hall {tag}"))
            phone = self._person(cur, ref, space)
        texts = ["there is smoke in the stairwell"] if open_emergency else []
        for body in texts + ["STOP ALL"]:
            r = self.client.post("/webhooks/sms/inbound",
                                 json={"from_number": phone, "body": body})
            self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), STOP_ALL)
        notices = {}
        for urgency in ("routine", "urgent"):
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES"
                            " (%s,'triaged') RETURNING card_id", (T1,))
                card = str(cur.fetchone()[0])
            notices[urgency] = assess_and_draft(
                self.conn, tenant_id=T1, card_id=card, entities=[space],
                owner_ref=wf.OWNER, now=NOW, urgency=urgency)["notice_id"]
            self._approve(notices[urgency])
        send = self._db_now()
        self._quiet_over(send + timedelta(hours=4))
        phones, mail = wf.Phones(), wf.Mail()
        out = worker.beat(self.conn, tenant_id=T1, adapter=phones,
                          email_adapter=mail, send_clock=send, now=send)
        self.assertNotIn("dispatch", out["errors"], out["errors"])
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id, channel, state, detail FROM "
                "spine.delivery_projections WHERE tenant_id = %s AND "
                "recipient_ref = %s", (T1, ref))
            rows = {(str(n), c): (s, d) for n, c, s, d in cur.fetchall()}
        return ref, phone, notices, (phones.sent, mail.sent), rows

    def _withholds_routine_sends_urgent(self, ref, phone, notices, sent, rows):
        routine, urgent = notices["routine"], notices["urgent"]
        email = f"{ref}@example.edu"
        self.assertEqual(sent, ([phone], [email]),
                         "each wire is handed her endpoint once, for the "
                         "urgent notice alone")
        for channel in ("sms", "email"):
            self.assertEqual(rows[(routine, channel)],
                             ("endpoint_suppressed", "opted_out"), channel)
            self.assertEqual(rows[(urgent, channel)][0], "dispatched",
                             channel)

    def test_after_stop_all_the_beat_withholds_routine_and_sends_urgent(self):
        """T9. Failure: her routine notices still go out, or her emergency
        alert is silenced, and the human work the stop creates goes unseen.

        Construction: `_stopped_then_beat`. Surfaces: what each fake adapter
        was handed; her delivery rows; `spine.restore_reach_tasks`. RED ON
        MAIN (STOP ALL is a report there; both notices reach both wires).

        (c) is THE INTERIM PENDING THE FOUNDER'S ANSWER: one open task for
        (the routine notice, her) with reason `endpoint_suppressed`, none for
        the urgent one. That is today's restore-reach law
        (`notify/restore_reach.py::_OBLIGATION_SURVIVES` reads `opted_out` as
        still owed), pinned as the pull request's limit 1, not claimed as
        right."""
        ref, phone, notices, sent, rows = self._stopped_then_beat(
            open_emergency=False)
        self._withholds_routine_sends_urgent(ref, phone, notices, sent, rows)
        self.assertEqual(self._tasks(notices["routine"]),
                         {ref: [("endpoint_suppressed", False, True)]})
        self.assertEqual(self._tasks(notices["urgent"]), {})

    def test_a_stop_all_while_her_emergency_is_open_keeps_it_and_her_alert(
            self):
        """Failure: STOP ALL sent while her own danger report is open hides
        that report, or silences the emergency alert for her space (ruling
        211: emergency alerts may still be sent).

        Construction: `_stopped_then_beat`, after she texts a danger report.
        Surfaces: the number's reports and their cards' state; the fakes; her
        delivery rows. RED ON MAIN (STOP ALL is filed as a second report)."""
        ref, phone, notices, sent, rows = self._stopped_then_beat(
            open_emergency=True)
        self._withholds_routine_sends_urgent(ref, phone, notices, sent, rows)
        with self.conn.cursor() as cur:
            cur.execute("SELECT r.content_text, c.base FROM spine.reports r "
                        "JOIN spine.cards c ON c.tenant_id = r.tenant_id AND "
                        "c.card_id = r.card_id WHERE r.tenant_id = %s AND "
                        "r.reporter_ref = %s", (T1, phone))
            [(text, base)] = cur.fetchall()
        self.assertEqual(text, "there is smoke in the stairwell")
        self.assertNotIn(base, ("resolved_pending_proof", "resolved",
                                "closed_unverified", "closed_not_campus",
                                "merged"))


if __name__ == "__main__":
    unittest.main()
