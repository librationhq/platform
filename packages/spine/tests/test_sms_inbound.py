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
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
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
                + "/deflection-rendered")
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
