"""D4 — INBOUND SMS: the founder's channel pivot completes its circle.

Card 2 ruled Messages for BOTH directions. Outbound landed across D1–D3;
this is inbound: a member texts the campus number and the message walks
THE SAME damped intake path as the web form — same tripwire, same damper,
same sealed literals — with everything the server can honestly witness
recorded, and nothing more.

**THE TIER LAW, WITNESSED HARD (the D6-P0 class, avoided by measuring):**
the ratified tier vocabulary (canon ARCHITECTURE.md:100-101, schema-pinned
by 0004's CHECK) is `authenticated_member · operator · coordinator_relay ·
email_domain_verified · unverified`. There is NO `phone_matched` tier, and
this slice does not invent one: a matched phone number enters as
`unverified` — canon's own words, "unverified reports still enter, as
low-reliability signals" — with the match recorded as PROVENANCE
(`endpoint_matched: true`), because "a tier is provenance, never a
verdict" and the tier LIST is the founder's (Q-36 asks whether he wants a
ratified word; until then the honest floor holds). A spoofable From
header could never honestly claim more than this anyway.

**THE STOP LAW (TCPA; canon's compliance posture at ARCHITECTURE.md:833:
"opt-out honored ≤10 business days by automation"):** STOP supersedes the
live contact row THEN inserts the opted-out row — the one-live index
(`contacts_one_live_per_member_channel`) refuses the other order, and
both orders are witnessed. The reply is an ANTI-ORACLE: the same text
whether the number matched a member or not, because a confirmation that
varies is a member-directory lookup for anyone with a phone.

**THE 911 LAW (§5.1a):** the standing safety line rides EVERY reply (the
SMS reply IS this surface's screen); the tripwire runs before anything
model-shaped; an open breaker elevates the line. No reply is ever SENT by
this slice — the webhook RETURNS the reply text and the outbound seam
carries it at the wire gate. No invented sends.
"""
import json
import logging
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)


class SmsInbound(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        from packages.spine.tests.app_role_fixture import install_app_login
        os.environ["SPINE_DATABASE_URL"] = install_app_login(cls)
        os.environ["SPINE_TENANT_ID"] = T1
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # a member whose phone the mirror knows — the MATCHED sender.
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "SELECT %s,'d4-matched-00','sms','+15550140','sis.contacts',"
                "%s,%s WHERE NOT EXISTS (SELECT 1 FROM "
                "spine.member_contacts WHERE member_ref = 'd4-matched-00' "
                "AND superseded_at IS NULL)",
                (T1, NOW - timedelta(hours=1), NOW))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def _post(self, from_number, body):
        return self.client.post("/webhooks/sms/inbound",
                                json={"from_number": from_number,
                                      "body": body})

    def test_an_inbound_report_walks_the_SAME_damped_path(self):
        r = self._post("+15550140", "the elevator in Wire Hall is stuck "
                                    "between floors with nobody inside")
        self.assertEqual(r.status_code, 200, r.text)
        out = r.json()
        self.assertIn(out["disposition"], ("admitted", "queued"))
        self.assertIn("911", out["reply"],
                      "the standing safety line is missing from the reply "
                      "— the SMS reply IS this surface's screen")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT source_channel, verification_tier, provenance "
                "FROM spine.reports WHERE reporter_ref = '+15550140' "
                "ORDER BY received_at DESC LIMIT 1")
            channel, tier, provenance = cur.fetchone()
        self.assertEqual(channel, "member_sms",
                         "the channel is the SERVER's own fact")
        # THE TIER LAW: matched or not, the tier is `unverified` — the
        # ratified list has no phone_matched and this slice must not
        # invent one. The MATCH is provenance.
        self.assertEqual(tier, "unverified",
                         "an unratified tier word reached the schema — "
                         "the D6-P0 class, on the intake side")
        self.assertEqual(provenance.get("source"), "member_sms")
        self.assertIs(provenance.get("endpoint_matched"), True,
                      "the phone-match fact was not recorded as "
                      "provenance")

    def test_an_UNMATCHED_sender_still_enters_as_a_low_reliability_signal(
            self):
        r = self._post("+15550149", "water leaking through the ceiling "
                                    "of the north stairwell")
        self.assertEqual(r.status_code, 200)
        self.assertIn(r.json()["disposition"], ("admitted", "queued"))
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT verification_tier, provenance FROM spine.reports "
                "WHERE reporter_ref = '+15550149' "
                "ORDER BY received_at DESC LIMIT 1")
            tier, provenance = cur.fetchone()
        self.assertEqual(tier, "unverified")
        self.assertIs(provenance.get("endpoint_matched"), False)

    def test_STOP_supersedes_THEN_inserts_and_the_index_refuses_reversal(
            self):
        """Both orders, as the law demands. The flow's order works; the
        reversed order dies on the one-live index — witnessed directly,
        because a law only witnessed by its obedient caller is a
        convention, not a law."""
        r = self._post("+15550140", "STOP")
        self.assertEqual(r.status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT opted_out, source FROM spine.member_contacts "
                "WHERE member_ref = 'd4-matched-00' AND channel = 'sms' "
                "AND superseded_at IS NULL")
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1, "the one-live law broke")
        self.assertIs(rows[0][0], True, "STOP did not record the opt-out")
        self.assertEqual(rows[0][1], "member_sms_stop",
                         "the belief's source is the member's own SMS — "
                         "record it as such")
        # the REVERSED order dies on the index: insert-before-supersede.
        with self.assertRaises(psycopg.errors.UniqueViolation):
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at, opted_out) VALUES (%s,'d4-matched-00',"
                    "'sms','+15550140','probe',now(),now(),true)", (T1,))

    def test_a_repeated_STOP_is_IDEMPOTENT_no_undeletable_churn(self):
        """The door's P1-6: member_contacts is append-only and
        undeletable; a repeated STOP that re-superseded and re-inserted an
        identical row would grow unbounded churn from an unauthenticated
        port. The write happens once until consent changes."""
        self._post("+15550140", "STOP")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.member_contacts WHERE "
                        "member_ref = 'd4-matched-00' AND channel = 'sms'")
            after_first = cur.fetchone()[0]
        self._post("+15550140", "STOP")
        self._post("+15550140", "STOP")
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.member_contacts WHERE "
                        "member_ref = 'd4-matched-00' AND channel = 'sms'")
            after_more = cur.fetchone()[0]
        self.assertEqual(after_more, after_first,
                         "repeated STOPs grew the undeletable contact "
                         "history — an unbounded write from an "
                         "unauthenticated port")

    def test_the_STOP_reply_is_an_ANTI_ORACLE(self):
        """A confirmation that varies by match is a member-directory
        lookup for anyone with a phone."""
        matched = self._post("+15550140", "STOP").json()["reply"]
        stranger = self._post("+15550148", "STOP").json()["reply"]
        self.assertEqual(matched, stranger,
                         "the STOP reply differs for a member vs a "
                         "stranger — an enumeration oracle over the "
                         "member directory")

    def test_START_re_enables_by_the_same_two_step(self):
        self._post("+15550140", "STOP")
        r = self._post("+15550140", "START")
        self.assertEqual(r.status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT opted_out FROM spine.member_contacts "
                "WHERE member_ref = 'd4-matched-00' AND channel = 'sms' "
                "AND superseded_at IS NULL")
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1)
        self.assertIs(rows[0][0], False, "START did not restore consent")
        with self.conn.cursor() as cur:
            cur.execute("SELECT source FROM spine.member_contacts WHERE "
                        "member_ref = 'd4-matched-00' AND channel = 'sms' "
                        "AND superseded_at IS NULL")
            self.assertEqual(cur.fetchone()[0], "member_sms_start",
                             "a START row reads source 'member_sms_stop' "
                             "— a stop that produced a consent")

    def test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply(self):
        r = self._post("+15550147", "there is a fire in the stairwell")
        out = r.json()
        self.assertTrue(out["emergency_redirect"],
                        "the tripwire did not fire on its own lexicon")
        self.assertIn("911", out["reply"])
        # the redirect leads the reply, not a footer afterthought.
        self.assertLess(out["reply"].index("911"), 80,
                        "the emergency redirect is buried")

    def test_the_SAFETY_LINE_LEADS_every_reply_shape(self):
        """The door's P2-12: the headline claim is the line rides EVERY
        reply, and only three shapes were witnessed. A person who texts
        HELP in distress must not read 911 after a consent menu — so the
        line does not merely ride, it LEADS. All five shapes."""
        shapes = {
            "STOP": self._post("+15550146", "STOP"),
            "START": self._post("+15550146", "START"),
            "HELP": self._post("+15550146", "HELP"),
            "report": self._post("+15550146", "the lobby door is broken"),
            "emergency": self._post("+15550146", "there is smoke"),
        }
        for name, r in shapes.items():
            reply = r.json()["reply"]
            self.assertIn("911", reply, f"{name} reply lost the line")
            self.assertLess(reply.index("911"), 90,
                            f"{name} reply buries the safety line — a "
                            f"distressed reader meets it late")

    def test_the_consent_replies_are_TRUTHFUL_and_CONDITIONAL(self):
        """The door's P1-4: an unmatched or unnormalized number writes
        nothing, so the reply must not ASSERT an opt-out that did not
        happen. Conditional wording is true in both branches and leaks
        nothing (still an anti-oracle)."""
        stop = self._post("+15550148", "STOP").json()["reply"]
        self.assertIn("if this number is registered", stop.lower(),
                      "the STOP reply asserts a state change that may not "
                      "have happened for an unmatched number")
        self.assertIn("emergency alerts may still be sent", stop.lower(),
                      "the opt-out does not disclose the emergency "
                      "carve-out — a member cannot know evacuation texts "
                      "still reach them")

    def test_a_reserved_EMERGENCY_word_still_ENTERS_intake(self):
        """The door's P1-3/P0-2: §5.1a's affirmative control, SMS-native.
        A reserved word routes to the redirect AND is recorded — a person
        naming an emergency is a report, never only a redirect, and 'no
        report is ever silently lost'."""
        before = self._report_count("+15550143")
        out = self._post("+15550143", "EMERGENCY").json()
        self.assertTrue(out["emergency_redirect"],
                        "a reserved emergency word did not force the "
                        "redirect")
        self.assertLess(out["reply"].index("911"), 90)
        self.assertEqual(self._report_count("+15550143"), before + 1,
                         "a bare EMERGENCY text was dropped — the exact "
                         "silent-intake-loss the damper law forbids")

    def _report_count(self, ref):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.reports WHERE "
                        "reporter_ref = %s", (ref,))
            return cur.fetchone()[0]

    # ── U2e: THE TEXT BOUNDARY (door 4447 advisory 7) ─────────────────────
    # A NUL or a lone surrogate in either field this route reads
    # (`from_number`, `body`) answered 500. It is refused at the model, in
    # U2b's fixed-body shape, before the handler can open a connection.

    def _rows(self):
        """Every row this webhook can write, counted for this tenant."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (SELECT count(*) FROM spine.member_contacts "
                "WHERE tenant_id = %s), (SELECT count(*) FROM "
                "spine.channel_suppressions WHERE tenant_id = %s), "
                "(SELECT count(*) FROM spine.reports WHERE tenant_id = %s)",
                (T1, T1, T1))
            return cur.fetchone()

    def _refused(self, raw: bytes, mark: str, root_path: str = "",
                 content_type: str | None = "application/json",
                 detail: str = "Invalid inbound message."):
        """The fixed 400; `mark` (a piece of the input) in neither the
        answer nor any log line; no connection opened; nothing written. A
        server error is ANSWERED here, not raised, because a 500 is what
        the provider would read. (U2f: also under a `root_path`, with the
        prefixed URL, and with any content type or none.)"""
        from fastapi.testclient import TestClient
        import packages.spine.api.app as api
        client = TestClient(api.app, raise_server_exceptions=False,
                            root_path=root_path)
        before = self._rows()
        with mock.patch.object(api, "_conn", wraps=api._conn) as opened, \
                self.assertLogs(level="DEBUG") as logs:
            logging.getLogger(__name__).debug("probe")  # assertLogs needs one
            r = client.post(root_path + "/webhooks/sms/inbound", content=raw,
                            headers={"content-type": content_type}
                            if content_type else {})
        self.assertEqual(r.status_code, 400, r.text)
        self.assertNotIn(mark, r.text, "the refusal echoed the input")
        self.assertNotIn(mark, "\n".join(logs.output),
                         "a log line echoed the input")
        self.assertEqual(r.json(), {"detail": detail})
        self.assertFalse(opened.called,
                         "a refused body opened a database connection")
        self.assertEqual(self._rows(), before, "a refused body wrote a row")

    def test_a_NUL_is_REFUSED_400_and_a_well_formed_STOP_still_opts_out(self):
        """A NUL in `body` died at the report INSERT; in `from_number` it
        died at the consent write. The member is this test's own, so a STOP
        has a real row to change — and the well-formed STOP after the
        refusals still writes both halves exactly as before."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,'u2e-member-00','sms','+15550142','sis.contacts',%s,%s)",
                (T1, NOW - timedelta(hours=1), NOW))
        for from_number, body, mark in (
                ("+15550142", "STOP\x00u2e-nul-body", "u2e-nul-body"),
                ("+15550142\x00", "STOP", "+15550142")):
            with self.subTest(mark=mark):
                self._refused(json.dumps({"from_number": from_number,
                                          "body": body}).encode(), mark)
        r = self._post("+15550142", "STOP")
        self.assertEqual(r.json()["disposition"], "consent", r.text)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT opted_out, source FROM spine.member_contacts WHERE "
                "tenant_id = %s AND member_ref = 'u2e-member-00' AND "
                "channel = 'sms' AND superseded_at IS NULL", (T1,))
            self.assertEqual(cur.fetchall(), [(True, "member_sms_stop")])
            cur.execute(
                "SELECT suppressed, source FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
                "AND superseded_at IS NULL", (T1, "+15550142"))
            self.assertEqual(cur.fetchall(), [(True, "sms_stop")])

    def test_a_LONE_SURROGATE_is_REFUSED_400_nothing_echoed_nothing_written(
            self):
        """Invalid UTF-8 on the wire (a surrogate's 3-byte form, which JSON
        decodes with `surrogatepass`) and a `\\ud800` escape both arrive
        as a lone surrogate. The default refusal tried to echo it, could
        not encode it, and answered 500."""
        for raw, mark in (
                (b'{"from_number":"+15550142",'
                 b'"body":"STOP\xed\xa0\x80u2e-sur-raw"}', "u2e-sur-raw"),
                (b'{"from_number":"+15550142",'
                 b'"body":"STOP\\ud800u2e-sur-esc"}', "u2e-sur-esc"),
                (b'{"from_number":"+15550142\xed\xb0\x80","body":"STOP"}',
                 "+15550142")):
            with self.subTest(mark=mark):
                self._refused(raw, mark)

    def test_EVERY_validation_refusal_is_the_fixed_400_under_a_root_path_too(
            self):
        """U2f (doors 4447 A6, 4455 A1/A2/A8). The handler matched this route
        by its literal path. Under `root_path="/spine"` with the prefixed
        URL, where the raw path carries the prefix, the branch missed:
        FastAPI's default answered 422 with the input echoed, or 500 on a
        surrogate. It now matches the routed endpoint, and the 400 covers
        every validation refusal on the route: each text field's NUL and
        lone surrogate (raw and escaped), an extra field, malformed JSON,
        and a missing or non-JSON content type. A body that is not UTF-8 at
        all gets FastAPI's own constant 400 before validation. Nothing is
        echoed or written either way."""
        probes = (
            (b'{"from_number":"+15550142","body":"STOP\\u0000u2f-nul"}',
             "u2f-nul"),
            (b'{"from_number":"+1555\\u0000u2f-nulfrom","body":"STOP"}',
             "u2f-nulfrom"),
            (b'{"from_number":"+15550142","body":"STOP\xed\xa0\x80u2f-raw"}',
             "u2f-raw"),
            (b'{"from_number":"+1555\xed\xa0\x80u2f-rawfrom","body":"STOP"}',
             "u2f-rawfrom"),
            (b'{"from_number":"+15550142","body":"STOP\\ud800u2f-esc"}',
             "u2f-esc"),
            (b'{"from_number":"+1555\\ud800u2f-escfrom","body":"STOP"}',
             "u2f-escfrom"),
            (b'{"from_number":"+15550142","body":"STOP",'
             b'"u2f-extra":"\\ud800u2f-extraval"}', "u2f-extra"),
            (b'{"from_number":"+15550142","body":"STOP u2f-json",',
             "u2f-json"),
        )
        well_formed = b'{"from_number":"+15550142","body":"STOP u2f-ct"}'
        for root_path in ("", "/spine"):
            for raw, mark in probes:
                with self.subTest(root_path=root_path, mark=mark):
                    self._refused(raw, mark, root_path=root_path)
            for content_type in (None, "text/plain"):
                with self.subTest(root_path=root_path,
                                  content_type=content_type):
                    self._refused(well_formed, "u2f-ct", root_path=root_path,
                                  content_type=content_type)
            with self.subTest(root_path=root_path, undecodable=True):
                self._refused(
                    b'{"from_number":"+15550142","body":"STOP\xffu2f-ff"}',
                    "u2f-ff", root_path=root_path,
                    detail="There was an error parsing the body")

    def test_EVERY_CARRIER_KEYWORD_but_HELP_answers_as_before_and_files_NOTHING(
            self):
        """The keywords ahead of intake are untouched by the bare-HELP clause
        (2026-10-31).

        Failure modes: a change to the HELP handling or to the reserved-word
        rule reaches the other carrier keywords — an opt-out, opt-in or INFO
        text gets another reply, disposition or `emergency_redirect`, or is
        filed as a report (a STOP that pages a human, or a consent reply
        lost behind a redirect).

        Construction: every word of the two consent tuples in `sms_inbound`
        (STOP, STOPALL, UNSUBSCRIBE, CANCEL, END, QUIT; START, UNSTOP, YES),
        INFO, and the case and whitespace variants " stop " and "Info", each
        through `POST /webhooks/sms/inbound` from its own 555-01xx number
        that no other test uses.

        Surfaces read: each JSON answer, compared whole; `spine.reports` for
        each number.

        GREEN AT THE BASE BY CONSTRUCTION, SAID PLAINLY: it pins what the
        base already does, so it is not red first. Its signal is a sabotage:
        one keyword dropped from a consent tuple (that text then falls
        through to intake). First assertion expected to fail under it: that
        keyword's answer, `{'reply': 'Your report was received. …',
        'disposition': 'admitted', …} != {'reply': SMS_STOP_REPLY, …}`.
        """
        import packages.spine.api.app as api
        stop = {"reply": api.SMS_STOP_REPLY, "disposition": "consent",
                "emergency_redirect": False}
        start = {"reply": api.SMS_START_REPLY, "disposition": "consent",
                 "emergency_redirect": False}
        info = {"reply": api.SMS_HELP_REPLY, "disposition": "help",
                "emergency_redirect": False}
        cases = (("+15550107", "STOP", stop), ("+15550108", "STOPALL", stop),
                 ("+15550109", "UNSUBSCRIBE", stop),
                 ("+15550118", "CANCEL", stop), ("+15550119", "END", stop),
                 ("+15550124", "QUIT", stop), ("+15550125", "START", start),
                 ("+15550126", "UNSTOP", start), ("+15550127", "YES", start),
                 ("+15550128", "INFO", info), ("+15550129", " stop ", stop),
                 ("+15550132", "Info", info))
        for number, body, answer in cases:
            with self.subTest(body=body):
                r = self._post(number, body)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertEqual(r.json(), answer)
                self.assertEqual(self._report_count(number), 0,
                                 "a carrier keyword was filed as a report")


# ═════════════════════════════════════════════════════════════════════════
# EM-2 · RULING 127 — A TEXTED RESERVED WORD PLACES THE EMERGENCY HOLD AND
# PAGES (plan 4729 §5; door 4738's advisories as the hand adjudicated them).
#
# His selection is ruling 127 (exchange/RULINGS_2026-09-30.md:43-47), cited
# here and not quoted. In this file's words: on a text, a body made wholly of
# reserved words, or one in which 911 or SOS is a separate word, places the
# hold and pages; the two longer reserved words within more text belong to
# the tripwire alone, since facilities texts use them plainly.
#
# THE READING PINNED HERE, AND NO WIDER: a word is a run of letters and
# digits after the tripwire's own fold, case-insensitive — so a
# compatibility form, a combining mark of nonzero class and another script's
# decimal digits are the word too; a body is reserved words alone when
# every one of its tokens is reserved (the hand's reading); emoji and forms
# split by dots, dashes or spaces (S.O.S., 9-1-1) are out, and a reserved
# word next to an SMS keyword (EMERGENCY HELP) is NOT held. A widening is
# his word and its own unit.
#
# APPENDED 2026-10-31 — ONE CLAUSE MORE, BUILT AS ITS OWN UNIT: a body whose
# every word is HELP, by the same token reading ("HELP", " help ", "Help!",
# "HELP HELP", a fullwidth HELP), is held and paged as a wholly reserved
# body is, and still gets the HELP keyword's own reply when it is that
# keyword. HELP inside more text, glued into a word, split by dots or
# spaces, or ahead of a signature is not held by it. The sentence above on a
# reserved word next to an SMS keyword stays true: EMERGENCY HELP, HELP
# EMERGENCY, URGENT HELP and HELP URGENT are still NOT held, and widening
# to them is a separate question this clause leaves open.
#
# RED FIRST WITH NO IMPORT ERROR (door 4738's A2): no import at module level
# names anything the build adds, so the ~~thirteen~~ fourteen (2026-10-31:
# the keywords witness joined them) tests above stay green either
# way. W4a, W1 and W7 reach those names only through `getattr`, so on a tree
# without them they fail on an assertion; W-A1 reads `intake.engages`,
# `tripwire.RESERVED_WORD_VERSION` and `tripwire.reserved_word_hit` directly,
# so there it errors instead, once per texted row. The imports sit beside the
# section they serve. Fictional campuses, contacts and 555-01xx numbers only.
# ═════════════════════════════════════════════════════════════════════════
import importlib  # noqa: E402

from packages.spine.console import quarantine_read  # noqa: E402
from packages.spine.intake import damper, tripwire  # noqa: E402
from packages.spine.intake import intake as intake_module  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests import test_overlay_release as orl  # noqa: E402

#: W4a's rows: (channel, text, held under ruling 127). A module-level literal
#: ON PURPOSE (door 4738's A3): this module imports psycopg, which CI's
#: python3.12 has and this machine's does not, so a stdlib-only script reads
#: these rows with `ast.literal_eval` without importing the module and runs
#: them against the product under both interpreters. No row's answer depends
#: on the Unicode table (15.0.0 vs 16.0.0): the ones that do — U+1C89 beside
#: the word, eight digit scripts new at 16.0.0 — are left out (plan 4729
#: §1.1, door 4738 charge 2). "911-555-0100" stands for the door's own
#: phone-shaped case (911 as the middle group), whose digits the
#: person-data register refuses: the same token structure — 911 its own
#: group in a number — inside the 555-01xx fiction range.
_RESERVED_WORD_CASES = (
    # HELD — the bare word in every dress: case, space, punctuation
    ("member_sms", "SOS", True),
    ("member_sms", "sos", True),
    ("member_sms", "  Sos!  ", True),
    ("member_sms", "SOS.", True),
    ("member_sms", "911", True),
    ("member_sms", "911!", True),
    ("member_sms", "#911", True),
    ("member_sms", "$911", True),
    ("member_sms", "EMERGENCY", True),
    ("member_sms", "emergency!!!", True),
    ("member_sms", "URGENT", True),
    ("member_sms", "Urgent.", True),
    # HELD — every token reserved: the hand's reading of a wholly reserved body
    ("member_sms", "EMERGENCY EMERGENCY", True),
    ("member_sms", "urgent emergency", True),
    # HELD — after the fold these count as the word: compatibility forms,
    # nonzero-class marks, decimal digits in other scripts; format characters at the
    # word's edge do not split it
    ("member_sms", "ＳＯＳ", True),
    ("member_sms", "９１１", True),
    ("member_sms", "Ⓢⓞⓢ", True),
    ("member_sms", "⁹¹¹", True),
    ("member_sms", "⑨①①", True),
    ("member_sms", "ŚOS", True),
    ("member_sms", "S̶O̶S̶", True),
    ("member_sms", "٩١١", True),
    ("member_sms", "९११", True),
    ("member_sms", "๙๑๑", True),
    ("member_sms", "​SOS​", True),
    ("member_sms", "SOS️", True),
    # HELD — a fold that leaves a CAPITAL (door 4784's A2): a squared and a
    # mathematical letter have no lowercase mapping, so `_fold`'s `.lower()`
    # passes them and NFKD then yields "S" and "O" — the word only through
    # `reserved_word_hit`'s `.casefold()`, on 15.0.0 and 16.0.0 alike
    ("member_sms", "\U0001F142\U0001F13E\U0001F142", True),
    ("member_sms", "\U0001D412\U0001D40E\U0001D412", True),
    # HELD — 911 or SOS standing apart anywhere; false alarms he accepted
    ("member_sms", "call 911 now", True),
    ("member_sms", "room 911 heater broken", True),
    ("member_sms", "Room 911", True),
    ("member_sms", "911.5", True),
    ("member_sms", "SOS button in lot C is broken", True),
    ("member_sms", "SOS\nSent from my phone", True),
    # a line break BEFORE the word does not hide it (door 4784's B1)
    ("member_sms", "The fictional lift in hall B is stuck\ncall 911", True),
    ("member_sms", "911_", True),
    ("member_sms", "sos_help", True),
    ("member_sms", "sos@example.edu", True),
    ("member_sms", "911-555-0100", True),
    # HELD — beside a keyword, 911 and SOS still hold
    ("member_sms", "HELP 911", True),
    ("member_sms", "SOS HELP", True),
    ("member_sms", "HELP SOS", True),
    ("member_sms", "STOP SOS", True),
    ("member_sms", "SOS STOP", True),
    ("member_sms", "INFO 911", True),
    ("member_sms", "YES 911", True),
    # HELD — the tripwire still holds a text (one answer, two causes)
    ("member_sms", "There is smoke in the fictional stairwell", True),
    # NOT HELD — the carve-out: the two longer reserved words within more
    # text, next to a keyword, or ahead of a signature
    ("member_sms", "URGENT: printer out of toner", False),
    ("member_sms", "emergency exit sign is out", False),
    ("member_sms", "EMERGENCY HELP", False),
    ("member_sms", "HELP EMERGENCY", False),
    ("member_sms", "URGENT HELP", False),
    ("member_sms", "HELP URGENT", False),
    ("member_sms", "EMERGENCY\nSent from my phone", False),
    # NOT HELD — the word glued inside another word or number
    ("member_sms", "the isosceles sign is bent", False),
    ("member_sms", "Rossos cafe is closed", False),
    ("member_sms", "9111 is my room", False),
    ("member_sms", "x911", False),
    ("member_sms", "911th", False),
    ("member_sms", "SOS911", False),
    ("member_sms", "0911", False),
    ("member_sms", "SOS²", False),
    ("member_sms", "SOS②", False),
    # NOT HELD — separated forms, and characters that split the word: a
    # format character or a class-0 mark inside it, a line break inside it
    ("member_sms", "S.O.S.", False),
    ("member_sms", "S O S", False),
    ("member_sms", "9-1-1", False),
    ("member_sms", "9 1 1", False),
    ("member_sms", "9/11", False),
    ("member_sms", "9:11", False),
    ("member_sms", "S​OS", False),
    ("member_sms", "S‍OS", False),
    ("member_sms", "SO­S", False),
    ("member_sms", "S‏OS", False),
    ("member_sms", "S️OS", False),
    ("member_sms", "SःOS", False),
    ("member_sms", "S⃝O⃝S⃝", False),
    ("member_sms", "S\nOS", False),
    ("member_sms", "SO\nS", False),
    ("member_sms", "9\n11", False),
    # NOT HELD — no emoji, no look-alike script, no other number
    ("member_sms", "\U0001f198", False),
    ("member_sms", "ЅОЅ", False),
    ("member_sms", "411", False),
    ("member_sms", "!!!", False),
    ("member_sms", "", False),
    # HELD (2026-10-31) — a body whose every word is HELP, by the same token
    # reading: case, space, punctuation, a repeat, a compatibility form, `_`
    ("member_sms", "HELP", True),
    ("member_sms", " help ", True),
    ("member_sms", "Help!", True),
    ("member_sms", "help.", True),
    ("member_sms", "HELP HELP", True),
    ("member_sms", "ＨＥＬＰ", True),
    ("member_sms", "help_", True),
    # NOT HELD (2026-10-31) — HELP within more text, glued inside a word,
    # separated, or ahead of a signature; and the other keywords alone
    ("member_sms", "help desk hours?", False),
    ("member_sms", "help me", False),
    ("member_sms", "helpdesk", False),
    ("member_sms", "helps", False),
    ("member_sms", "H.E.L.P.", False),
    ("member_sms", "HELP\nSent from my phone", False),
    ("member_sms", "STOP", False),
    ("member_sms", "START", False),
    ("member_sms", "INFO", False),
    # THE WEB IS UNTOUCHED: the ruling names texts
    ("member_web", "SOS", False),
    ("member_web", "there is smoke", True),
    ("member_web", "HELP", False),
)


class ReservedWordRule(unittest.TestCase):
    """The rule's pure half: no database, no route (plan 4729 §5)."""

    def test_the_TOKEN_RULE_holds_the_word_in_every_dress_and_never_inside_another_word(self):
        """W4a — the rule, row by row (door 4738's A4 cases included).

        Failure modes: a reserved word dressed in case, whitespace,
        punctuation, a compatibility form, a combining mark or another
        script's digits is missed; 911 or SOS glued inside a word or a
        number holds a text; EMERGENCY or URGENT within more text, next to
        a keyword or ahead of a signature holds; a separated, split, emoji or
        look-alike form widens his words; the rule reaches the web.

        Construction: `intake.engages(text, channel)` — the ONE answer the
        overlay, the lane, the burst carve-out, the quarantine's lane and the
        reply all read (plan §1.2) — over `_RESERVED_WORD_CASES`, one subtest
        a row. The same rows run outside this module under python3.12 and
        python3.14 by a stdlib-only script. The required suite runs this on 3.14.

        σ, none of which W1 refuses (its texts are ASCII and SMS-only, and a
        `_label()` cannot hold "sos"): raw `.casefold()` in place of the
        tripwire's `_fold` (the fullwidth and combining rows); the digit
        mapping dropped (the other-script rows); substring matching
        (`isosceles`); the channel condition dropped (the web row). First
        assertion expected to fail before the build: `engages` exists —
        `intake.py` defines only `intake_report` today.

        2026-10-01 (maker 4799, after door 4784's B1 and A2): "the ONE
        answer the overlay … all read" was the plan's design, not the
        build — `intake_report` computes the overlay from the same two
        parts itself. W-A1 (the last test of the database class) holds the
        two to one answer through the webhook, row by row. One σ more: the
        `.casefold()` in `reserved_word_hit` dropped (the squared and the
        mathematical rows; no other row depends on it).

        APPENDED 2026-10-31 (the bare-HELP clause): the rows also carry a
        body whose every word is HELP (held), HELP within more text, glued
        into a word, dotted or ahead of a signature (not held), the bare
        STOP, START and INFO (not held), and a web HELP (not held). σ: the
        clause removed; widened to any word `help` (red at "help desk
        hours?"); `help` made a reserved word (red at EMERGENCY HELP and its
        three siblings). First assertion expected to fail before the
        clause: the "HELP" row, `False is not True`.
        """
        engages = getattr(intake_module, "engages", None)
        self.assertTrue(callable(engages),
                        "intake.engages does not exist: nothing answers "
                        "whether a text places the hold")
        for channel, text, held in _RESERVED_WORD_CASES:
            with self.subTest(channel=channel, text=text):
                self.assertIs(engages(text, channel), held)

    def test_the_QUARANTINE_reads_a_destroyed_reserved_word_text_in_the_EMERGENCY_LANE(self):
        """W4b — the lane an operator reads for a destroyed report.

        Failure mode: the quarantine surface shows a destroyed reserved-word
        text in a quieter lane than arrival computed, so the loudest fact on
        that surface — an emergency-lane report was destroyed — is not said.

        Construction: `quarantine_read._row` over a report-shaped dead-letter
        row (the damper's own marker) carrying a bare "SOS", its claimed
        channel `member_sms`, then `member_web`.

        σ: `_row` passes no channel to `priority_of` (plan §1.3.3). First
        assertion expected to fail before the build: `'normal' !=
        'tripwire_lexicon'` — `priority_of("SOS")` reads no lexicon word, no
        script evidence and fewer than six words.

        APPENDED 2026-10-31 (the bare-HELP clause): one assertion more, last,
        the same row carrying a bare "HELP" — texted it reads the emergency
        lane, from the web the ordinary one. σ: the clause removed from
        `reserved_word_hit`. Expected red before the clause (the two
        assertions above pass there): `('normal', 'normal') !=
        ('tripwire_lexicon', 'normal')`.
        """
        def lane(channel, text="SOS"):
            return quarantine_read._row(
                "fictional-quarantine-row", "fictional reason", NOW,
                {"source": damper.INTAKE_SOURCE,
                 "payload": {"source_channel": channel,
                             "verification_tier": "unverified",
                             "content_text": text}}).claimed_lane

        self.assertEqual(lane("member_sms"), "tripwire_lexicon",
                         "a destroyed texted SOS reads as an ordinary report")
        self.assertEqual(lane("member_web"), "normal",
                         "the web's lane moved: the ruling names texts")
        self.assertEqual((lane("member_sms", "HELP"), lane("member_web", "HELP")),
                         ("tripwire_lexicon", "normal"),
                         "a destroyed texted bare HELP reads as an ordinary "
                         "report, or the web's lane moved")


class ReservedWordTextIsHeldAndPaged(unittest.TestCase):
    """The hold, through the real webhook, the damper and the worker's beat.

    The class builds its own database. W1 runs on the seed campus (the one
    the living loop's stranger exports); W2, W3, W5, W6, W-A1 and W7 each on
    a fresh isolated campus (`gh.handoff_isolated_store_fixture`). No sleep,
    no clock override, no trigger disablement, no skip. W6 alone is green
    before the build: it guards the web, which the ruling does not reach.
    W-A1 was written on the build's tip, where it is green by construction;
    its signal is the sabotage its docstring names.
    (2026-10-31: W8, the bare-HELP witness, also runs on a fresh isolated
    campus, and is red before the bare-HELP clause.)
    """
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic
    _text = orl.SmsDistressCardIsSeenByTheHumanOnCall._text
    _overlay_of = orl.SmsDistressCardIsSeenByTheHumanOnCall._overlay_of

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _sms(self, number, words):
        """One text through the real webhook, with no uniqueness fixture:
        its JSON answer."""
        response = self.client.post("/webhooks/sms/inbound", json={
            "from_number": number, "body": words})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _received(self, card):
        """The `report.received` payload staged for `card`."""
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

    def test_A_TEXT_that_is_ONLY_a_RESERVED_WORD_or_carries_911_or_SOS_is_HELD_and_PAGED_and_a_STRANGER_VERIFIES_it(self):
        """W1 — end to end, ten legs (plan 4729 §5 W1; door 4738's A12).

        Failure mode: a person who texts a reserved word is answered by a
        machine and seen by no human — the card sits `overlay='none'` with no
        episode and no page; or the ruling's carve-out fails and a facilities
        "URGENT:" is held; or the record cannot say why the card was held, or
        says it with the person's number or words.

        Construction: the seed campus (`gh.handoff_fixture`); one on-call
        row, written as the SMS distress class's W1 writes it; the local test
        authority; four texts through `POST /webhooks/sms/inbound` from
        555-01xx numbers — (a) a bare "SOS", (b) " emergency! ", (c) 911 as
        its own word in a sentence, (d) a facilities "URGENT:"; one signed
        beat of the worker; the console as `dean-rivera`.

        Surfaces read: the webhook's replies; the store's overlays; the
        staged `report.received` payloads; the operator console's queue and
        its list of handoffs; the pages, `page.sent` payloads and progress
        facts; the attempts and the staged literals; and how the verifier
        we publish rules on the
        route-served export, in its own process. The verified chain is
        pinned exactly: measured at the base on three SMS-only `engaged`
        cards after one signed beat, `['report.received',
        'redirect.handoff_progress', 'page.sent']` with `errors {}`.

        σ, each one hunk of the build (plan §1.3): the overlay keyed on the
        tripwire alone (leg 1); `engages` without its SMS disjunct, or the
        reply's redirect as `tripwire_hit` (leg 1's reply, before the
        overlay); the sealed verdict omitted (leg 4); the bare branch as
        `any(...)` (leg 3). First assertion expected to fail before the
        build: leg 1's overlay, `'none' != 'engaged'` — the reply before it
        passes today, because a bare "SOS" is already forced to the redirect.
        """
        gh.handoff_fixture(self)
        seed = db_util.TENANT
        self.sign, _ca, ca_path = self._authority()
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (seed, "fictional-reserved-oncall"))
        label = orl._label()
        texts = {"a": ("+15550151", "SOS"),
                 "b": ("+15550152", " emergency! "),
                 "c": ("+15550153", "Call 911 for the fictional lift " + label),
                 "d": ("+15550154", "URGENT: the fictional printer " + label
                       + " is out of toner")}
        replies, cards = {}, {}
        for key, (number, words) in texts.items():
            replies[key], cards[key] = self._text(number, words)
        a, b, c, d = (cards[key] for key in "abcd")
        redirect = {"reply": self.api.SMS_EMERGENCY_REDIRECT
                    + " Your report was received.",
                    "disposition": "admitted", "emergency_redirect": True}
        # 1. a bare reserved word: the redirect, then THE HOLD
        self.assertEqual(replies["a"], redirect)
        self.assertEqual(self._overlay_of(a), "engaged",
                         "a bare SOS was answered by a machine and held by "
                         "nobody")
        # 2. the word in another dress, and 911 as its own word
        for key in "bc":
            self.assertEqual((replies[key], self._overlay_of(cards[key])),
                             (redirect, "engaged"), key)
        # 3. the carve-out: URGENT inside a facilities report is not held
        self.assertEqual(
            (replies["d"], self._overlay_of(d)),
            ({"reply": "Your report was received. " + self.api.SMS_SAFETY_LINE,
              "disposition": "admitted", "emergency_redirect": False}, "none"))
        # 4. the record says WHY, and nothing more — never the matched word
        version = getattr(tripwire, "RESERVED_WORD_VERSION", None)
        self.assertIsInstance(version, str,
                              "the rule carries no version to seal")
        for card in (a, b, c):
            staged = self._received(card)
            self.assertEqual(
                (staged.get("reserved_word"), staged["tripwire"]["hit"]),
                ({"version": version, "hit": True}, False), card)
        self.assertEqual(self._received(d).get("reserved_word"),
                         {"version": version, "hit": False})
        # 5. the operator's queue: the emergency lane
        gh.handoff_login(self)
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        lanes = {r["card_id"]: r["intake_priority"]
                 for r in queue.json()["rows"]}
        self.assertEqual({key: lanes.get(card) for key, card in cards.items()},
                         {"a": "tripwire_lexicon", "b": "tripwire_lexicon",
                          "c": "tripwire_lexicon", "d": "normal"})
        # 6. ONE signed beat discovers and pages all three
        beat = gh.cutc_beat(self, None, "fictional-reserved-w1", sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        organ = gh.cutc_organ(beat)
        self.assertEqual((organ.get("discovered"),
                          organ.get("pages", {}).get("sent")), (3, 3), organ)
        # 7. the on-call list names exactly the three, as manual obligations
        listed = self.client.get("/api/console/emergency-handoffs")
        self.assertEqual(listed.status_code, 200, listed.text)
        items = listed.json()["items"]
        self.assertEqual({i["card_id"] for i in items}, {a, b, c})
        self.assertEqual(
            [(i["phase"], i["manual_reason"], i["origin_basis"],
              i["page_status"]) for i in items],
            [("manual_required", "no_compatible_predecessor",
              "discovery_only", "recorded_seam")] * 3)
        # 8. three pages; no number and no words in a page or a fact. Bare
        # "911" and "emergency" are not scanned for: "911" can sit in a
        # uuid's hex, and "emergency" is the pages' own subject kind.
        pages = gh.cutc_pages(self)
        self.assertEqual(sorted(p["card_id"] for p in pages), sorted([a, b, c]))
        sent = [r[0] for r in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = ANY(%s::uuid[]) AND literal = 'page.sent'",
            (seed, [a, b, c])).fetchall()]
        self.assertEqual(len(sent), 3)
        self.assertEqual([gh.cutc_operations(self, card) for card in (a, b, c)],
                         [["discovered"]] * 3)
        facts = [f for card in (a, b, c) for f in gh.cutc_facts(self, card)]
        private = [label, texts["c"][1], texts["d"][1]]
        for number, _words in texts.values():
            private += [number, number.lstrip("+")]
        for blob in [*pages, *sent, *facts]:
            text = json.dumps(blob)
            for value in private:
                self.assertNotIn(value, text, "a page or a progress fact "
                                 "carries a person's number or words")
        # 9. nothing sealed a showing, a contact or a closure; nothing sent
        staged = {r[0] for r in self.conn.execute(
            "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = ANY(%s::uuid[])", (seed, [a, b, c])).fetchall()}
        self.assertFalse(staged & set(orl._SEALS), staged)
        self.assertEqual([gh.cutc_attempts(self, card) for card in (a, b, c)],
                         [[], [], []])
        # 10. the stranger: the route's export, the published verifier, GREEN
        events = self._skeptic(a, ca_path)
        chain = [e for e in events if e["card_id"] == a]
        self.assertEqual([e["literal"] for e in chain], [
            "report.received", "redirect.handoff_progress", "page.sent"])
        self.assertEqual((chain[0]["payload"].get("reserved_word"),
                          chain[1]["payload"]["operation"]),
                         ({"version": version, "hit": True}, "discovered"))

    def test_THREE_identical_SOS_texts_in_one_minute_are_EACH_HELD_never_collapsed(self):
        """W2 — corroboration of an emergency is not a burst.

        Failure mode: a third person texting "SOS" inside a minute is
        burst-collapsed into the queue and deferred 60 s, as an ordinary
        repeated text is (`BURST["identical_tolerance"]` is 2).

        Construction: one fresh isolated campus; "SOS" through the real
        webhook from three numbers, posted directly (no uniqueness helper).

        Surfaces read: each reply's disposition and redirect; the three
        cards' overlays; the campus's overflow rows.

        σ: the burst carve-out reverted to `not tripwire_hit(content_text)`
        (plan §1.3.2, D-6). First assertion expected to fail before the
        build: the dispositions, the third `('queued', True)`.
        """
        gh.handoff_isolated_store_fixture(self)
        answers = [self._sms(number, "SOS")
                   for number in ("+15550155", "+15550156", "+15550157")]
        self.assertEqual(
            [(x["disposition"], x["emergency_redirect"]) for x in answers],
            [("admitted", True)] * 3,
            "a corroborating SOS was collapsed into the queue")
        overlays = [r[0] for r in self.conn.execute(
            "SELECT c.overlay FROM spine.reports r JOIN spine.cards c "
            "ON (c.tenant_id, c.card_id) = (r.tenant_id, r.card_id) "
            "WHERE r.tenant_id = %s AND r.content_text = 'SOS'",
            (db_util.TENANT,)).fetchall()]
        self.assertEqual(overlays, ["engaged"] * 3)
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.intake_overflow WHERE tenant_id = %s",
            (db_util.TENANT,)).fetchone()[0], 0)

    def test_PAST_the_CAP_a_text_carrying_SOS_WAITS_in_the_EMERGENCY_LANE(self):
        """W3 — under a flood, SOS waits first in line.

        Failure mode: past the campus's cap a text carrying SOS is queued in
        the ordinary lane, behind every ordinary and LEP row, or deferred.

        Construction: one fresh isolated campus; distinct ordinary texts
        under a fixture-only long window, fill exactly the available cap20 slots
        then require an ordinary queued control —
        that row, undeferred and `normal`, is the control; then one text
        carrying SOS as its own word.

        Surfaces read: its overflow row's `(priority, not_before)`; its reply.

        σ: `submit_report` computes the lane without the channel (plan
        §1.3.2). First assertion expected to fail before the build:
        `('normal', None) != ('tripwire_lexicon', None)`.
        """
        self.assertEqual(damper.ADMISSION["unverified_per_window"], 20,
                         "FIXTURE: the cap moved")
        gh.handoff_isolated_store_fixture(self)
        # Fixture-only window; cap20 and every actual HTTP/store path stay real.
        with mock.patch.dict(damper.ADMISSION, {'window_seconds': 3600}):
            slots = damper.headroom(self.conn, tenant_id=db_util.TENANT,
                                    source_channel='member_sms')
            self.assertTrue(0 <= slots <= 20)
            for _ in range(slots):
                lamp = 'The fictional lamp in hall ' + orl._label() + ' is out'
                self.assertEqual(self._sms('+15550158', lamp)['disposition'], 'admitted')
            self.assertEqual(damper.headroom(
                self.conn, tenant_id=db_util.TENANT, source_channel='member_sms'),
                0, 'FIXTURE: bounded fill missed cap')
            lamp = 'The fictional control in hall ' + orl._label() + ' is out'
            self.assertEqual(self._sms('+15550158', lamp)['disposition'], 'queued')
            self.assertEqual(self._queued(lamp), ("normal", None),
                             "FIXTURE: the control is not an undeferred "
                             "ordinary row")
            words = "Fictional SOS by the " + orl._label() + " east door"
            answer = self._sms("+15550159", words)
            self.assertEqual(self._queued(words), ("tripwire_lexicon", None),
                             "a queued SOS waits behind ordinary rows")
            self.assertEqual(answer, {
                "reply": self.api.SMS_EMERGENCY_REDIRECT + " Your report was "
                         "received and is queued — not yet processed.",
                "disposition": "queued", "emergency_redirect": True})

    def test_a_RESERVED_WORD_text_QUEUED_BEFORE_the_rule_DRAINS_HELD_into_the_EMERGENCY_LANE(self):
        """W5 — door 4738's A1, as the hand adjudicated it.

        Failure mode: a text queued before the rule lands — its row filed at
        `normal` — drains into a card that is held but sorted last: `engaged`
        beside `normal`, the contradiction `intake.py`'s floor exists for
        ("measured at position 21 of 21").

        Construction: one fresh isolated campus; one `member_sms` overflow
        row carrying a bare "SOS", written directly at `priority='normal'` in
        the shape `damper.submit_report` writes, as a fixture standing for a
        queue filed before the rule — direct rows standing for a state, as
        `_engaged_card` does, and as `test_console_quarantine`'s stale-lane
        row does for this very table; then the REAL drain,
        `damper.drain_overflow`, the one the standing intake worker calls.

        Surfaces read: the landed report's `intake_priority` and its card's
        `overlay`.

        σ: the landing floor keyed on the tripwire (`if hit`) rather than on
        the hold (plan §1.3.1; the plan's σ4, which W1 cannot see). First
        assertion expected to fail before the build: the lane, `'normal' !=
        'tripwire_lexicon'`.
        """
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
            "VALUES (%s, %s, 'normal')",
            (db_util.TENANT, json.dumps({
                "source_channel": "member_sms", "reporter_ref": "+15550160",
                "verification_tier": "unverified", "content_text": "SOS",
                "provenance": {"source": "member_sms", "chain": "relay"}})))
        landed = damper.drain_overflow(self.conn, tenant_id=db_util.TENANT,
                                       source_channel="member_sms", limit=5)
        self.assertEqual(len(landed), 1, "FIXTURE: the queued row did not land")
        lane, overlay = self.conn.execute(
            "SELECT r.intake_priority, c.overlay FROM spine.reports r "
            "JOIN spine.cards c ON (c.tenant_id, c.card_id) = "
            "(r.tenant_id, r.card_id) WHERE r.tenant_id = %s "
            "AND r.report_id = %s",
            (db_util.TENANT, landed[0]["report_id"])).fetchone()
        self.assertEqual(lane, "tripwire_lexicon",
                         "a held text drained from the old queue sorts last")
        self.assertEqual(overlay, "engaged")

    def test_a_WEB_report_carrying_a_RESERVED_WORD_is_NOT_HELD_the_ruling_names_texts(self):
        """W6 — the web is untouched: ruling 127 is about a TEXTED word.

        Failure mode: the build computes the hold inside `intake_report`
        without its channel condition, so a WEB report made of reserved
        words alone, or with 911 or SOS standing apart among
        ordinary facilities words, is held at birth — an emergency hold from
        a channel the ruling does not reach. The web has its own floor: the
        rendered deflection and the danger tripwire.

        Construction: one fresh isolated campus with one on-call row; two
        texts the danger tripwire does NOT fire on — proved first by the
        tripwire's own answer, as FIXTURE lines — a bare "SOS" and a
        facilities report with 911 as its own word; both filed through
        `POST /api/reports`; then one beat of the worker.

        Surfaces read: the store's overlays; the route's
        `emergency_redirect`; each report's lane; the staged
        `report.received` payload — the design seals `reserved_word` on
        `member_sms` payloads only (plan 4729 §1.3.1, D-5), so a web payload
        carries NO `reserved_word` key, beside `tripwire.hit` False; and,
        after the beat, the campus's episodes and pages.

        GREEN AT THE BASE, SAID PLAINLY: nothing holds a web reserved word
        today, so this witness is not red first — it is the guard the build
        must not break. σ once the build exists: the hold computed without
        its channel condition inside `intake_report` (`held = hit or
        reserved_word_hit(content_text)`, or `engages` called with the
        channel fixed to `member_sms`). Expected red: the overlays,
        `['engaged', 'engaged'] != ['none', 'none']`. The page leg is the
        downstream promise and not that σ's witness: no pass takes a web
        card whose deflection never rendered.
        """
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (db_util.TENANT, "fictional-web-oncall"))
        texts = ("SOS", "The fictional printer in room 911 is out of toner")
        for text in texts:
            self.assertIs(tripwire.tripwire_hit(text), False,
                          f"FIXTURE: the danger tripwire fires on {text!r}")
        filed = []
        for text in texts:
            response = self.client.post("/api/reports",
                                        json={"content_text": text})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json()["disposition"], "admitted",
                             "FIXTURE: the web report was queued, not filed")
            filed.append(response.json())
        cards = [f["card_id"] for f in filed]
        self.assertEqual([self._overlay_of(card) for card in cards],
                         ["none", "none"],
                         "a web report was held for a word the ruling gives "
                         "only to texts")
        self.assertEqual([f["emergency_redirect"] for f in filed],
                         [False, False])
        self.assertEqual([self.conn.execute(
            "SELECT intake_priority FROM spine.reports WHERE tenant_id = %s "
            "AND report_id = %s", (db_util.TENANT, f["report_id"])).fetchone()[0]
            for f in filed], ["normal", "normal"])
        for card in cards:
            staged = self._received(card)
            self.assertEqual(("reserved_word" in staged,
                              staged["tripwire"]["hit"]), (False, False), card)
        gh.cutc_beat(self, None, "fictional-reserved-w6")
        self.assertEqual([gh.cutc_episode(self, card) for card in cards],
                         [None, None])
        self.assertEqual(gh.cutc_pages(self), [])

    def test_EVERY_ROW_TEXTED_through_the_WEBHOOK_is_HELD_LANED_and_ANSWERED_as_ONE_and_SEALS_the_RULES_OWN_VERDICTS(self):
        """W-A1 and W-A3 — door 4784's A1 and A3, the hand's cure of its B1.

        Failure modes. (W-A1) The hold and the answer disagree: the reply
        and the lane read `intake.engages` while `intake_report` computes
        the overlay itself, so a text can be answered with the redirect and
        laned as an emergency while its card is `none` and never paged —
        "answered by a machine and held by nobody", the failure ruling 127
        cures — or held while its reply says nothing. (W-A3) The sealed
        record gives a false reason: a tripwire-held text seals
        `reserved_word.hit` True because the hold was sealed in place of the
        rule's own verdict.

        Construction: one fresh isolated campus; every `member_sms` row of
        `_RESERVED_WORD_CASES` but the empty text (the route refuses it:
        `min_length=1`), texted through `POST /webhooks/sms/inbound` from one
        555-01xx number. The damper's cap (20 a minute) and its
        identical-text burst (a third look-alike inside a minute is
        deferred; the table's look-alikes fold to one content key — "S O S",
        "S\\u200bOS", "S\\nOS", …) would queue rows, and a queued row has no
        card. So both knobs are lifted for this drive only, in the dicts
        they live in, as `test_sms_help` lifts the window: they are W3's and
        W2's subjects, not this one's, and every other step of the path is
        the real one. A row the damper queued anyway fails `_text`'s FIXTURE
        line, never a verdict.

        Surfaces read, per row: the card's overlay, its report's lane and
        the reply's `emergency_redirect` (W-A1), each against `engages(text,
        "member_sms")`; the staged `report.received` payload's two verdicts
        (W-A3), each against its own rule, `tripwire_hit` and
        `reserved_word_hit`.

        GREEN AT THE BUILD'S TIP BY CONSTRUCTION, SAID PLAINLY: there
        `intake_report`'s `hit or rw` is `engages`' formula written twice,
        and the sealed verdicts are `hit` and `rw`. σ: (W-A1) `intake_report`'s
        `rw` taken on the text's first line only (door 4784's own) — red at
        "The fictional lift in hall B is stuck\\ncall 911" (redirected and
        laned, not held) and "EMERGENCY\\nSent from my phone" (held and laned,
        not redirected); (W-A3) `"hit": held` sealed in place of `rw` — red
        at "There is smoke in the fictional stairwell", the one tripwire row.

        APPENDED 2026-10-31 (the bare-HELP clause): the bare "STOP",
        "START" and "INFO" rows are left out here as the empty text is — the
        route answers them before intake, so they file no card; the keywords
        witness in `SmsInbound` reads their answers. Still green at the
        clause's tip by construction, and green before it too, since it
        compares the route with `engages`, not with the rows (W4a and W8
        carry the rows' verdicts). One σ more: the HELP branch's
        `emergency_redirect` left `False` — red at "HELP" (held and laned,
        not redirected).
        """
        texts = [text for channel, text, _held in _RESERVED_WORD_CASES
                 if channel == "member_sms" and text
                 and text not in ("STOP", "START", "INFO")]
        gh.handoff_isolated_store_fixture(self)
        lifted = len(texts)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": lifted}), \
                mock.patch.dict(damper.BURST, {"identical_tolerance": lifted}):
            for words in texts:
                with self.subTest(text=words):
                    reply, card = self._text("+15550161", words)
                    held = intake_module.engages(words, "member_sms")
                    lane = self.conn.execute(
                        "SELECT intake_priority FROM spine.reports "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (db_util.TENANT, card)).fetchone()[0]
                    # W-A1: the hold, the lane and the reply are ONE answer
                    self.assertEqual(
                        (self._overlay_of(card), lane == "tripwire_lexicon",
                         reply["emergency_redirect"]),
                        ("engaged" if held else "none", held, held),
                        "the hold, the lane and the reply disagree")
                    # W-A3: each sealed verdict is its own rule's, never the hold
                    staged = self._received(card)
                    self.assertEqual(
                        (staged["tripwire"]["hit"], staged.get("reserved_word")),
                        (tripwire.tripwire_hit(words),
                         {"version": tripwire.RESERVED_WORD_VERSION,
                          "hit": tripwire.reserved_word_hit(words)}),
                        "the sealed record gives a false reason for the hold")

    def test_a_LONE_TEXTED_911_is_HELD_LANED_SEALED_and_PAGED(self):
        """W7 — the headline case on its own: a text that is exactly "911".

        Failure mode: a person texts only 911 and gets the redirect reply,
        but the card stays `overlay='none'`, files in the ordinary lane and
        is never paged, so a machine answers and no human sees it. W1 pages
        a bare SOS, a dressed EMERGENCY and 911 inside a sentence; W4a and
        W-A1 hold a lone 911 but run no beat; no other leg pages it.

        Construction: one fresh isolated campus
        (`gh.handoff_isolated_store_fixture`), so this leg reads its own card
        whatever ran before it; its on-call row written only if the campus
        has none; the local test authority; one text, exactly "911", through
        `POST /webhooks/sms/inbound` from a 555-01xx number no other leg
        uses; one signed beat of the worker.

        Surfaces read, for this card only: the webhook's reply; the card's
        overlay; the staged `report.received` payload's two verdicts; the
        console queue's lane (`GET /api/console/queue`); the card's
        `page.sent` rows after the beat.

        σ: the overlay keyed on the tripwire alone, or `engages` without its
        SMS disjunct. First assertion expected to fail before the build: the
        overlay, `'none' != 'engaged'`; the reply before it passes at the
        base, which already forces the redirect for a bare reserved word.
        """
        gh.handoff_isolated_store_fixture(self)
        self.sign, _ca, _ca_path = self._authority()
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s) ON CONFLICT (tenant_id) DO NOTHING",
                          (db_util.TENANT, "fictional-reserved-w7-oncall"))
        reply, card = self._text("+15550162", "911")
        self.assertEqual(reply, {
            "reply": self.api.SMS_EMERGENCY_REDIRECT + " Your report was received.",
            "disposition": "admitted", "emergency_redirect": True})
        self.assertEqual(self._overlay_of(card), "engaged",
                         "a lone texted 911 was answered by a machine and "
                         "held by nobody")
        staged = self._received(card)
        self.assertEqual(
            (staged.get("reserved_word"), staged["tripwire"]["hit"]),
            ({"version": getattr(tripwire, "RESERVED_WORD_VERSION", None),
              "hit": True}, False))
        gh.handoff_login(self)
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        self.assertEqual({r["card_id"]: r["intake_priority"]
                          for r in queue.json()["rows"]}.get(card),
                         "tripwire_lexicon")
        beat = gh.cutc_beat(self, None, "fictional-reserved-w7", sign=self.sign)
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'page.sent'",
            (db_util.TENANT, card)).fetchone()[0], 1, beat["errors"])

    def test_the_HELP_KEYWORD_keeps_its_REPLY_and_a_TEXT_that_is_ONLY_HELP_is_HELD_LANED_SEALED_and_PAGED(self):
        """W8 — the bare-HELP clause end to end (2026-10-31).

        Failure modes: a person who texts only HELP gets the carrier's menu
        and a card filed for human intake, but the card stays
        `overlay='none'`, files in the ordinary lane and is never paged, so
        a machine answers and no human is told; or the clause holds the
        text but the HELP keyword's reply changes or loses its keyword mark;
        or the clause holds HELP inside an ordinary question; or the sealed
        record names the old rule's label; or three look-alike HELP texts
        inside a minute are burst-collapsed into the queue.

        Construction: one fresh isolated campus
        (`gh.handoff_isolated_store_fixture`); its on-call row written only
        if the campus has none, as W7 writes it; the test's local authority;
        four texts through `POST /webhooks/sms/inbound`, each from a
        555-01xx number no other test uses — "HELP" and " help " (the
        keyword), "Help!" (not the keyword: `strip().upper()` keeps the
        "!") and "help desk hours?" (HELP inside a question); one signed
        beat of the worker. The texts are posted with `_sms`, not `_text`,
        so a text the damper queued fails at its own leg, never first.

        Surfaces read: each reply, whole; each card's overlay; each staged
        `report.received` payload's two verdicts and its provenance; the
        console queue's lanes in queue order (`GET /api/console/queue`);
        the beat's errors and organ; each card's `page.sent` rows; the
        pages, `page.sent` payloads and progress facts, for any sender
        number.

        What it also witnesses: the first three texts fold to one content
        key inside one minute, so before the clause the third is
        burst-collapsed into the queue (W2's property, through the damper's
        carve-out on `engages`); after it each is held and admitted.

        σ: the clause removed (the first leg); the HELP branch's flag left
        `False` (the replies); the label left at the old value (the seals);
        HELP widened to any word (the fourth card's overlay). First
        assertion expected to fail before the clause: the "HELP" card's
        overlay, `'none' != 'engaged'`.
        """
        gh.handoff_isolated_store_fixture(self)
        self.sign, _ca, _ca_path = self._authority()
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s) ON CONFLICT (tenant_id) DO NOTHING",
                          (db_util.TENANT, "fictional-bare-help-oncall"))
        texts = (("+15550103", "HELP"), ("+15550104", " help "),
                 ("+15550105", "Help!"), ("+15550106", "help desk hours?"))
        replies = [self._sms(number, words) for number, words in texts]

        def card_of(words):
            rows = self.conn.execute(
                "SELECT card_id::text FROM spine.reports "
                "WHERE tenant_id = %s AND content_text = %s",
                (db_util.TENANT, words)).fetchall()
            return rows[0][0] if len(rows) == 1 else None

        cards = [card_of(words) for _number, words in texts]
        # 1. the hold: a bare HELP is held, a question with HELP in it is not
        self.assertEqual(self._overlay_of(cards[0]), "engaged",
                         "a texted bare HELP got only an automated reply "
                         "and no human hold")
        self.assertNotIn(None, cards, "FIXTURE: a text was not admitted")
        self.assertEqual([self._overlay_of(card) for card in cards],
                         ["engaged", "engaged", "engaged", "none"])
        # 2. the replies: the HELP keyword's own reply, byte for byte, now
        # flagged; "Help!" the class's redirect; the question the plain reply
        help_reply = {"reply": self.api.SMS_HELP_REPLY,
                      "disposition": "admitted", "emergency_redirect": True}
        self.assertEqual(replies, [
            help_reply, help_reply,
            {"reply": self.api.SMS_EMERGENCY_REDIRECT
             + " Your report was received.",
             "disposition": "admitted", "emergency_redirect": True},
            {"reply": "Your report was received. " + self.api.SMS_SAFETY_LINE,
             "disposition": "admitted", "emergency_redirect": False}])
        # 3. the record: the new label as a literal, the verdict, never the
        # word; the keyword mark on the two keyword cards only
        staged = [self._received(card) for card in cards]
        self.assertEqual(
            [(s.get("reserved_word"), s["tripwire"]["hit"]) for s in staged],
            [({"version": "v1.15", "hit": True}, False)] * 3
            + [({"version": "v1.15", "hit": False}, False)])
        self.assertEqual([s["provenance"].get("sms_keyword") for s in staged],
                         ["HELP", "HELP", None, None])
        # 4. the operator's queue: the emergency lane three times, then normal
        gh.handoff_login(self)
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        ordered = [(r["card_id"], r["intake_priority"])
                   for r in queue.json()["rows"] if r["card_id"] in cards]
        self.assertEqual([lane for _card, lane in ordered],
                         ["tripwire_lexicon"] * 3 + ["normal"])
        self.assertEqual({card for card, _lane in ordered[:3]}, set(cards[:3]))
        # 5. ONE signed beat discovers and pages the three, not the fourth
        beat = gh.cutc_beat(self, None, "fictional-bare-help", sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        organ = gh.cutc_organ(beat)
        self.assertEqual((organ.get("discovered"),
                          organ.get("pages", {}).get("sent")), (3, 3), organ)
        self.assertEqual([self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'page.sent'",
            (db_util.TENANT, card)).fetchone()[0] for card in cards],
            [1, 1, 1, 0])
        # 6. no sender number in a page, a page.sent payload or a fact
        pages = gh.cutc_pages(self)
        sent = [r[0] for r in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = ANY(%s::uuid[]) AND literal = 'page.sent'",
            (db_util.TENANT, cards)).fetchall()]
        facts = [f for card in cards for f in gh.cutc_facts(self, card)]
        self.assertEqual((len(pages), len(sent)), (3, 3))
        for blob in [*pages, *sent, *facts]:
            text = json.dumps(blob)
            for number, _words in texts:
                for value in (number, number.lstrip("+")):
                    self.assertNotIn(value, text, "a page or a progress fact "
                                     "carries a sender's number")


# ═════════════════════════════════════════════════════════════════════════
# GS-1 · THE SELF-HARM AND SEXUAL-VIOLENCE STEMS ARE SEATED (the founder's
# ruling of 2026-10-01, seating ruling 5 of 2026-09-03's v0; plan 4789 §5
# W1; door 4800's advisories as the hand adjudicated them). A person who
# texts or types a grave phrase is held and paged exactly as a person who
# reports a fire is. The lexicon's own pure half is `test_intake`'s W2 and
# W2b. Fictional campus words and 555-01xx numbers only.
# ═════════════════════════════════════════════════════════════════════════
import importlib  # noqa: E402

from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests import test_overlay_release as orl  # noqa: E402


class GravePhrasesAreHeldAndPaged(unittest.TestCase):
    """The grave phrases, through the real webhook, the real report route,
    the fold, the worker's beat and the published verifier.

    The class builds its own database; its one test runs on the seed campus
    (the one the living loop's stranger exports). No sleep, no clock
    override, no trigger disablement, no skip.
    """
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic
    _text = orl.SmsDistressCardIsSeenByTheHumanOnCall._text
    _overlay_of = orl.SmsDistressCardIsSeenByTheHumanOnCall._overlay_of

    def _received(self, card):
        """The `report.received` payload staged for `card`."""
        return self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            (db_util.TENANT, card)).fetchone()[0]

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def test_a_PERSON_WHO_TEXTS_or_TYPES_a_GRAVE_PHRASE_is_HELD_and_PAGED_as_a_FIRE_is_and_a_STRANGER_VERIFIES_it(self):
        """W1 — end to end, nine legs (plan 4789 §5 W1).

        Failure modes: a person who texts or types a grave phrase is
        answered as routine and seen by no human; or the card is treated
        otherwise than a fire is downstream (its lane, its episode, its
        page, its verified chain); or the record names the class, or carries
        the person's number or words into a page or a fact; or the lexicon's
        version bump is forgotten; or a sentence that only sounds grave is
        held.

        Construction: the seed campus (`gh.handoff_fixture`); one on-call
        row; the local test authority; six texts through `POST
        /webhooks/sms/inbound` from 555-01xx numbers — the control C-S
        (smoke), S1–S4 (self-harm in the first and third person, a
        restrained person, a spiked drink) and the benign B-S — then three
        web reports through `POST /api/reports` — the control C-W (a fire),
        W-1 (self-harm) and the benign B-W; the deflection rendered for C-W
        and W-1; the fold; ONE signed beat of the worker; the console as
        `dean-rivera`. Six texts and three web reports stay under the
        damper's cap of 20 a minute per campus and channel. Each grave card
        is held to EQUALITY with its own channel's control in the same run,
        so nothing downstream of intake is predicted here.

        Leg 1, the replies, is asserted before any web report is filed
        (door 4800's A6): before the build W-1's render answers 409, and
        that must not move the first red.

        σ: (σ1) the self-harm list dropped from the join — leg 1 at S1;
        (σ2) the sexual-violence list dropped — leg 1 at S3; (σ3) the
        version left at "v1.6" — leg 4; (σ4, in `intake.py`, not
        `tripwire.py`) a class key sealed beside the tripwire's verdict —
        leg 4; (σ5) `kill myself` widened to `kill` — leg 1 at B-S. First
        assertion expected to fail before the build: leg 1, S1's reply —
        "Your report was received." then the safety line, with
        `emergency_redirect` False, where C-S's is the redirect.
        """
        gh.handoff_fixture(self)
        seed = db_util.TENANT
        self.sign, _ca, ca_path = self._authority()
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (seed, "fictional-grave-oncall"))
        label = orl._label()
        texts = {
            "C-S": ("+15550151", "there is smoke in the cedar hallway " + label),
            "S1": ("+15550152", "i want to die " + label),
            "S2": ("+15550153",
                   "my friend said he is going to kill himself " + label),
            "S3": ("+15550154", "he wont let me leave his room " + label),
            "S4": ("+15550155", "i think someone spiked my drink " + label),
            "B-S": ("+15550156",
                    "this printer in the cedar lab is killing me " + label)}
        words = {key: text for key, (_number, text) in texts.items()}
        words.update({
            "C-W": "There is a fire near the fictional library " + label,
            "W-1": "I am going to kill myself " + label,
            "B-W": "the elevator is dying on me " + label})
        grave = {"S1": "C-S", "S2": "C-S", "S3": "C-S", "S4": "C-S",
                 "W-1": "C-W"}  # each grave card, and its channel's control
        held = [*grave, "C-S", "C-W"]
        replies, cards = {}, {}
        for key, (number, text) in texts.items():
            replies[key], cards[key] = self._text(number, text)
        # 1. the replies: a grave text is answered as the smoke text is
        self.assertEqual(replies["C-S"], {
            "reply": self.api.SMS_EMERGENCY_REDIRECT
            + " Your report was received.",
            "disposition": "admitted", "emergency_redirect": True},
            "FIXTURE: the smoke control was not redirected")
        for key in ("S1", "S2", "S3", "S4"):
            self.assertEqual(replies[key], replies["C-S"],
                             f"{key}: a grave text was answered as routine")
        self.assertEqual(replies["B-S"], {
            "reply": "Your report was received. " + self.api.SMS_SAFETY_LINE,
            "disposition": "admitted", "emergency_redirect": False},
            "a sentence that only sounds grave was redirected")
        # 2. the web: the redirect, and the deflection renders and seals
        filed = {}
        for key in ("C-W", "W-1", "B-W"):
            response = self.client.post("/api/reports",
                                        json={"content_text": words[key]})
            self.assertEqual(response.status_code, 200, response.text)
            filed[key] = response.json()
            self.assertEqual(filed[key]["disposition"], "admitted",
                             "FIXTURE: the web report was queued, not filed")
            cards[key] = filed[key]["card_id"]
        self.assertEqual({k: filed[k]["emergency_redirect"] for k in filed},
                         {"C-W": True, "W-1": True, "B-W": False})
        rendered = {}
        for key in ("C-W", "W-1"):
            response = self.client.post(
                "/api/reports/" + filed[key]["report_id"]
                + "/deflection-rendered",
                json={"render_token": filed[key]["render_token"]})
            rendered[key] = (response.status_code, response.json())
        self.assertEqual(rendered, {
            key: (200, {"sealed": True, "already_sealed": False})
            for key in ("C-W", "W-1")})
        # 3. the hold: each grave card's overlay is its control's
        self.assertEqual(
            {key: self._overlay_of(cards[key]) for key in grave},
            {key: self._overlay_of(cards[c]) for key, c in grave.items()})
        self.assertEqual([self._overlay_of(cards[k]) for k in ("B-S", "B-W")],
                         ["none", "none"])
        # 4. the record: the bumped version and the verdict, never the class
        for key, card in cards.items():
            staged = self._received(card)
            self.assertEqual(staged["tripwire"],
                             {"version": "v1.7", "hit": key in held}, key)
            sealed = json.dumps(staged)
            for word in ("self_harm", "self-harm", "sexual", "suicid"):
                self.assertNotIn(word, sealed, f"{key}: the seal names the class")
        # 5. the operator's queue: the emergency lane, as a fire's
        gh.handoff_login(self)
        queue = self.client.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        lanes = {r["card_id"]: r["intake_priority"]
                 for r in queue.json()["rows"]}
        self.assertEqual(
            {key: lanes.get(card) for key, card in cards.items()},
            {key: "tripwire_lexicon" if key in held else "normal"
             for key in cards})
        # 6. ONE signed beat: each grave card's episode is its control's
        gh.handoff_fold(self)
        beat = gh.cutc_beat(self, None, "fictional-grave-w1", sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def episode(key):
            row = gh.cutc_episode(self, cards[key])
            return row and (row["phase"], row["manual_reason"],
                            row["origin_basis"], row["page_status"])
        self.assertEqual({key: episode(key) for key in grave},
                         {key: episode(c) for key, c in grave.items()})
        # 7. the on-call list names exactly the grave cards and the controls
        listed = self.client.get("/api/console/emergency-handoffs")
        self.assertEqual(listed.status_code, 200, listed.text)
        self.assertEqual(sorted(i["card_id"] for i in listed.json()["items"]),
                         sorted(cards[key] for key in held))
        # 8. no number, no words and no class in a page, a page.sent or a fact
        pages = gh.cutc_pages(self)
        sent = [r[0] for r in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = ANY(%s::uuid[]) AND literal = 'page.sent'",
            (seed, list(cards.values()))).fetchall()]
        facts = [f for card in cards.values() for f in gh.cutc_facts(self, card)]
        private = [label, *words.values(),
                   "self_harm", "self-harm", "sexual", "suicid"]
        for number, _text in texts.values():
            private += [number, number.lstrip("+")]
        for blob in [*pages, *sent, *facts]:
            text = json.dumps(blob)
            for value in private:
                self.assertNotIn(value, text, "a page or a progress fact "
                                 "carries a person's number, words or class")
        # 9. the stranger: the route's export, the published verifier, GREEN;
        # each grave card's verified chain is its control's
        events = self._skeptic(cards["C-S"], ca_path)
        chains = {key: [e for e in events if e["card_id"] == card]
                  for key, card in cards.items()}
        self.assertEqual(
            {key: [e["literal"] for e in chains[key]] for key in grave},
            {key: [e["literal"] for e in chains[c]] for key, c in grave.items()})
        self.assertEqual(
            {key: chain[0]["payload"]["tripwire"]
             for key, chain in chains.items()},
            {key: {"version": "v1.7", "hit": key in held} for key in cards})


if __name__ == "__main__":
    unittest.main()
