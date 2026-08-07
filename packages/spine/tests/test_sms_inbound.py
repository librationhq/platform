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
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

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


if __name__ == "__main__":
    unittest.main()
