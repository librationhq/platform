"""THE APPEAL'S FAILURE MODES, each named before its code (ruling 252;
maker 4976, 2026-10-11).

**THE END-TO-END VERDICT IS JOURNEY 1's ⑦ AND ⑧:** an anchored appeal on
her own receipt and an un-anchored one, each routed to a named human,
answered by a witnessed seat and shown on the receipt; a stranger's id
refused as the receipt refuses; and the three seals of each in the chain the
published verifier calls GREEN with the head pinned. This module holds only
what that journey does not refuse (TESTING_DOCTRINE: a part tested alone is
the named witness of a failure mode written down before the code):

  F4  a burst from one identity floods the named human: it collapses into
      the open appeal (no row, no seal, no card) and the first is never
      refused; the collapse expires with its window, and an answered
      appeal collapses nothing;
  F6  an answer is sealed hollow or shown wrong: each of the four, with its
      human, outcome and reason, is sealed and on the receipt;
      record-expired cites a policy this campus runs and no date of the
      record, and is refused without one; a second answer seals nothing;
  F7  another campus's appeal is answered: the flat 404, nothing written;
  F2  an appeal held by nobody is told it is held: with no on-call and no
      assignee it stays opened, seals no route and the receipt names
      nobody; with an assignee, that seat holds it before the on-call;
  F14 the un-anchored appeal's card rots as a waiting report: the
      waiting-card clock never takes a card that carries no report;
  F15 the named human cannot see what they hold, or sees who asked: the
      seat's read lists the open appeal and its words, never the
      appellant's contact.

Every identity, campus and policy here is fictional.
"""
import json
import os
import pathlib
import re
import sys
import time
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_journey_1_member_reports import (  # noqa: E402
    _page_headers, _page_html, _page_texts)

T1 = db_util.TENANT
#: A second fictional campus with no on-call contact and no seats.
T2 = "00000000-0000-4000-8000-0000000000a2"
#: A third, empty, for the flood at the web door's real cap (door 5050's B1).
T3 = "00000000-0000-4000-8000-0000000000a3"
#: Three more, empty, for round 4's cap witnesses (doors 5063 and 5064): the
#: anchored flood at a full window, appeals alone, and appeals at once.
T4 = "00000000-0000-4000-8000-0000000000a4"
T5 = "00000000-0000-4000-8000-0000000000a5"
T6 = "00000000-0000-4000-8000-0000000000a6"
#: …and one for the queued alarm's place in the drain (door 5064's M11).
T7 = "00000000-0000-4000-8000-0000000000a7"
#: …and one for a queued ANCHORED alarm's drain onto her card (round 5b).
T8 = "00000000-0000-4000-8000-0000000000a8"
#: …and one whose flag a witness turns off under a full window (round 6).
T9 = "00000000-0000-4000-8000-0000000000a9"
#: …and one whose window a receipt page's alarm finds full (round 8).
T10 = "00000000-0000-4000-8000-0000000000b0"
SEAT, ONCALL, PW = "dean-rivera", "ops-lead", "meridian-sandbox"
POLICY = "retention/v0:notice-delivery (fictional)"
MARK = "DRAFT, not locked"
#: ~~"You said this was wrong. A named human holds that: {}."~~ — the
#: interim of door 5013's A1 (ruling 215: a member surface never shows the
#: internal handle; the founder's batch item 26 is pending): no handle,
#: until his word. The console shows the seat.
HELD = "You said this was wrong. A named human holds that."


class Appeals(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, 'appeal-two', "
                        "'Appeal Two College', true), (%s, 'appeal-three', "
                        "'Appeal Three College', true), (%s, 'appeal-four', "
                        "'Appeal Four College', true), (%s, 'appeal-five', "
                        "'Appeal Five College', true), (%s, 'appeal-six', "
                        "'Appeal Six College', true), (%s, 'appeal-seven', "
                        "'Appeal Seven College', true), (%s, 'appeal-eight', "
                        "'Appeal Eight College', true), (%s, 'appeal-nine', "
                        "'Appeal Nine College', true), (%s, 'appeal-ten', "
                        "'Appeal Ten College', true)",
                        (T2, T3, T4, T5, T6, T7, T8, T9, T10))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, ONCALL))
            # the one retention policy this campus runs (no producer of
            # retention clocks exists yet; the row is the fixture)
            cur.execute("INSERT INTO spine.retention_clocks (tenant_id, "
                        "subject_ref, data_class, policy_ref, expires_at) "
                        "VALUES (%s, 'fictional-subject', 'notice_delivery', "
                        "%s, now() + interval '1 day')", (T1, POLICY))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()
        # ISOLATION, NAMED: every web report and every appeal counts against
        # the web door's cap (20 a minute; door 5050's B1), and this class
        # files more than 20 in a minute on one campus. ~~Each test but the
        # flood runs under a cap it cannot reach~~ — door 5063's A7: EVERY
        # test runs under a cap it cannot reach (500, here); each cap
        # witness re-patches the real 20 inside itself, on its own empty
        # campus (T3–T7).
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── fixtures ─────────────────────────────────────────────────────────
    def _q(self, sql, *params, tenant=T1):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (tenant,))
            cur.execute(sql, params)
            return cur.fetchall()

    def _report(self, by, where="lounge"):
        # one text per identity: the damper's burst throttle queues a third
        # identical report inside a minute (BURST, intake/damper.py)
        r = self.client.post("/api/reports", json={
            "reporter_ref": by,
            "content_text": f"The Loop Hall {where} lights are out ({by})."})
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def _appeal(self, by, words, **appeal):
        return self.client.post("/api/reports", json={
            "reporter_ref": by, "content_text": words, "appeal": appeal})

    def _contest(self, mine, words):
        """An anchored appeal, proved by ~~the receipt's token (door 5011's
        B1)~~ her receipt — MB-1's, the one capability her report has
        (round 5b; the founder's batch, the addendum to item 38) — and
        naming nobody. `mine` is her admitted reply, or `{"receipt": …}`
        for a guess."""
        return self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": mine["receipt"]}})

    def _sign_in(self, handle=SEAT):
        # (2026-11-22, issue #651: ~~SEAT only~~: a test that answers signs
        # in as the seat that holds the appeal, the only one that answers)
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _staged(self, appeal_id, literal, tenant=T1):
        return self._q(
            "SELECT payload, card_id::text FROM spine.event_staging WHERE "
            "tenant_id = %s AND literal = %s AND payload->>'appeal_id' = %s",
            tenant, literal, appeal_id, tenant=tenant)

    def _row(self, appeal_id, tenant=T1):
        return self._q(
            "SELECT state, routed_to, answer_class, answered_by, "
            "card_id::text FROM spine.appeals WHERE tenant_id = %s AND "
            "appeal_id = %s", tenant, appeal_id, tenant=tenant)[0]

    def _shown(self, receipt):
        """Her receipt's page as she reads it (MB-1's door, journey 1's
        reader): the status and its paragraph and heading words. Round 5b:
        ~~`self.client.get(f"/api/reports/{id}")`~~ — MB-1 deleted the read
        keyed by an id, so a contest is read only through the receipt."""
        r = self.client.get(f"/r/{receipt}")
        # round 7 (door 5063's r5 A2): the receipt checked absent first, so
        # no equality a caller makes on this page prints it on a failure
        self.assertFalse(receipt in r.text, "a page carries its receipt")
        return r.status_code, _page_texts(r.text), r.text

    def _whole(self, receipt, expected):
        """Round 6 (door 5064's A1): the page this receipt opens against the
        bytes built from `expected`'s words (`_page_html`, journey 1's) and
        its whole header set — the receipt checked absent first, so no
        failure below prints it. Returns the status."""
        from packages.spine.api import app as api
        r = self.client.get(f"/r/{receipt}")
        self.assertFalse(receipt in r.text, "a page carries its receipt")
        self.assertEqual(r.text, _page_html(expected),
                         "her page carries bytes beyond its words")
        self.assertEqual(sorted(r.headers.multi_items()),
                         _page_headers(api, _page_html(expected)),
                         "her page carries a header beyond its own")
        return r.status_code

    def _report_page(self, contest):
        """Her report's page while its card waits in triage, led by her
        contest: the safety line, the title, the contest, the received
        draft, D11, D12 and the page's mark (journey 1's ④ shape)."""
        from packages.spine import ride_back
        from packages.spine.api import receipt_door as door
        return [ride_back.SAFETY, door.TITLE, contest,
                f"{door.DRAFTS['received']} {door.NOT_SEATED}",
                f"{door.NO_NEED_TO_REPORT_AGAIN} {door.NOT_SEATED}",
                f"{door.ANYONE_WITH_THE_LINK} {door.NOT_SEATED}",
                ride_back.DRAFT_MARK]

    def _deflection(self, last):
        """Round 8 (doors 5063 and 5064, B1): the §5.8 deflection page her
        receipt page answers an emergency contest with, as she reads it —
        the safety line, the deflection's heading, its two drafts and the
        last, then the page's mark. Written out here, not taken from the
        renderer."""
        from packages.spine import ride_back
        return [ride_back.SAFETY, "If someone may be in danger, call 911 now",
                "Your words suggest this could be an emergency. DRAFT — not "
                "seated",
                "Call 911, or Campus Safety at 555-0199 (demo) — a person "
                "answers, immediately. DRAFT — not seated",
                f"{last} DRAFT — not seated", ride_back.DRAFT_MARK]

    def _page(self, said):
        """An un-anchored appeal's page as she reads it: the safety line,
        the title, what it says of her appeal, D12, and the page's mark
        (`receipt_door.render_appeal`)."""
        from packages.spine import ride_back
        from packages.spine.api import receipt_door as door
        # ~~door.ANYONE_WITH_THE_LINK~~ — round 7 (ruling 261): D12 widens
        # to "contest in your name" on her report's page only; an appeal's
        # own page contests nothing and keeps D12's first words
        return [ride_back.SAFETY, door.TITLE, said,
                f"{door.ANYONE_WITH_THE_APPEAL_LINK} {door.NOT_SEATED}",
                ride_back.DRAFT_MARK]

    def _contested(self, words):
        """The contest's line as her page prints it: the hand's draft and
        ruling 69's mark (`receipt_door._drafted`)."""
        from packages.spine.api import receipt_door as door
        return f"{words} {door.NOT_SEATED}"

    # ── B1 (door 5011) · a guess at a receipt ────────────────────────────
    def test_a_GUESS_at_a_receipt_learns_NOTHING_and_writes_NOTHING(self):
        """Door 5011's B1, driven again. ~~The open queue serves her report's
        id (Q-13).~~ A seat's queue serves her report's id; until ruling 213
        (2026-10-01, landed with #534) the queue served it to anyone, and
        since then a caller with no session is refused it, so the guesses
        below are made with the real id a seat could read. Three callers guess who filed it — the door's drive —
        and ~~three guess her receipt's token, one with no token and one
        naming a report that does not exist~~ four guess her receipt (round
        5b): her report id where the receipt goes, a receipt-shaped string
        no key signed, a receipt another campus's key signed over her
        report, and one this campus's key signed over no report. No guess
        opens anything, each kind answers alike — ~~as `GET
        /api/reports/<unknown>`~~ byte for byte, headers and all, as the
        receipt's own door refuses a link that opens nothing (`GET
        /r/{receipt}`), the read MB-1 kept — and nothing is written. Her own
        receipt opens her appeal, sealed as the receipt's holder with the
        tier the report was witnessed at and the proof the door took."""
        dana = self._report("dana@example.edu")
        # ~~self.assertIn(dana["report_id"],
        #                self.client.get("/api/console/queue").text)~~ —
        # that held the open queue (Q-13). Ruling 213 gates it: refused
        # with no session, served to a seat, and the jar is emptied again
        # so every guess below is a stranger's.
        self.assertEqual(
            self.client.get("/api/console/queue").status_code, 401)
        self._sign_in()
        self.assertIn(dana["report_id"],
                      self.client.get("/api/console/queue").text)
        self.client.cookies.clear()

        def rows():
            return self._q(
                "SELECT (SELECT count(*) FROM spine.appeals WHERE "
                "tenant_id = %s), (SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s), (SELECT count(*) FROM spine.cards "
                "WHERE tenant_id = %s)", T1, T1, T1)
        before = rows()
        # ~~self._appeal(ref, "A guess.", report_id=dana["report_id"])~~ —
        # round 5b: the anchor is the receipt, so the id goes where it would
        named = [self._appeal(ref, "A guess.", receipt=dana["report_id"])
                 for ref in ("lee@example.edu", "kim@example.edu",
                             "dana@example.edu")]
        self.assertNotIn(200, [r.status_code for r in named],
                         "a guessed identity opened an appeal on her report")
        self.assertEqual(len({(r.status_code, r.content) for r in named}), 1,
                         "the guesses at who filed it answered apart")
        # ~~nowhere = self.client.get(f"/api/reports/{uuid.uuid4()}")~~ —
        # round 5b: MB-1 deleted that read; its door refuses a link so
        from packages.spine.api import receipt_door as door
        nowhere = self.client.get("/r/" + "A" * 43)
        self.assertEqual(nowhere.status_code, 404, nowhere.text)
        guessed = [self._contest({"receipt": r}, "A guess.") for r in (
            dana["report_id"], "A" * 43,
            door.token("00000000-0000-4000-8000-0000000000ff",
                       dana["report_id"]),
            door.token(T1, str(uuid.uuid4())))]
        self.assertEqual(
            [(r.status_code, r.content, r.headers["content-type"])
             for r in guessed],
            [(404, nowhere.content, nowhere.headers["content-type"])] * 4,
            "her report id, an unsigned receipt, another campus's and one "
            "over no report answered apart, or apart from the receipt's door")
        # door 5050's A5: every header, not only the type, and the
        # capability's strength (~~secrets.token_urlsafe(32)~~ MB-1's
        # receipt: 43 URL-safe characters)
        self.assertEqual([dict(r.headers) for r in guessed],
                         [dict(nowhere.headers)] * 4,
                         "a refusal's headers told the guesses apart")
        # (a failure must print no receipt: not assertRegex)
        self.assertTrue(re.fullmatch(r"[A-Za-z0-9_-]{43}", dana["receipt"]),
                        "her receipt is not 43 URL-safe characters")
        self.assertEqual(rows(), before, "a refused appeal wrote a row")
        own = self._contest(dana, "My own words: the lounge stayed dark.")
        self.assertEqual(own.status_code, 200, own.text)
        [(payload, card)] = self._staged(own.json()["appeal_id"],
                                         "appeal.opened")
        self.assertEqual(
            (payload["_actor"], payload["tier"], payload["via"], card),
            ({"type": "human", "ref": f"reporter-of:{dana['report_id']}"},
             "unverified", "receipt", dana["card_id"]))

    # ── 5050 A2 · a report that was given no receipt ─────────────────────
    def test_a_report_given_NO_RECEIPT_answers_the_ONE_404_to_any_token(self):
        """Door 5050's A2: a texted report, and one filed the way the drain
        and the re-admission file theirs ~~(no token), store no hash~~. ~~A
        guess with any token on either is the one 404 an id that names
        nothing gets, and writes nothing.~~ — round 5b, THE MEANING CHANGES:
        no hash was stored, so no token could ever prove them; MB-1's
        receipt is an HMAC the server can always compute, so what stands
        between them and a contest is that neither was HANDED one (the SMS
        reply and the drain return none). A guess at a receipt for either —
        its id where the receipt goes, or a receipt-shaped string no key
        signed — is the receipt door's one refusal, and writes nothing."""
        from packages.spine.intake.intake import intake_report
        texted = self.client.post("/webhooks/sms/inbound", json={
            "from_number": "+12015550146",
            "body": "The Loop Hall lift is stuck between floors."})
        self.assertEqual(texted.json()["disposition"], "admitted", texted.text)
        self.assertNotIn("receipt", texted.json(),
                         "the SMS door handed out a web receipt")
        [(sms,)] = self._q("SELECT report_id::text FROM spine.reports WHERE "
                           "tenant_id = %s AND reporter_ref = %s", T1,
                           "+12015550146")
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        filed = intake_report(
            self.conn, tenant_id=T1, source_channel="member_web",
            reporter_ref="drained@example.edu", verification_tier="unverified",
            content_text="The Loop Hall boiler room door is jammed.",
            provenance={"source": "member_web", "chain": "direct"},
            intake_priority="normal")
        self.assertNotIn("receipt", filed, "the drain's filing minted one")
        drained = filed["report_id"]
        # ~~nowhere = self.client.get(f"/api/reports/{uuid.uuid4()}")~~
        nowhere = self.client.get("/r/" + "A" * 43)

        def rows():
            return self._q(
                "SELECT (SELECT count(*) FROM spine.appeals WHERE "
                "tenant_id = %s), (SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s)", T1, T1)
        before = rows()
        for guess in (sms, drained, "B" * 43):
            # ~~{"report_id": report_id, "receipt_token": "any-token-at-all"}~~
            guess = self._contest({"receipt": guess},
                                  "A guess on a report with no receipt.")
            self.assertEqual((guess.status_code, guess.content),
                             (404, nowhere.content),
                             "a report given no receipt was contested")
        self.assertEqual(rows(), before, "a refused appeal wrote a row")

    def test_a_receipt_on_a_campus_that_is_NOT_FICTIONAL_contests_NOTHING(self):
        """Round 5b: the contest follows MB-1's receipt exactly, and the
        receipt opens nothing on a campus that is not fictional (ruling
        144's SR-5; test_member_door's M4). Her receipt contests nothing
        once the campus's flag is off (M4's precedent, restored after): the
        receipt door's one refusal, and nothing written."""
        mine = self._report("flag-off@example.edu")
        self.assertIsNotNone(mine["receipt"])
        nowhere = self.client.get("/r/" + "A" * 43)
        self._q("UPDATE spine.tenants SET synthetic = false WHERE "
                "tenant_id = %s RETURNING tenant_id", T1)
        try:
            before = self._q("SELECT count(*) FROM spine.appeals WHERE "
                             "tenant_id = %s", T1)
            refused = [self._contest(mine, words) for words in (
                "The flag is off and this was wrong.",
                "There is smoke and the flag is off.")]
            after = self._q("SELECT count(*) FROM spine.appeals WHERE "
                            "tenant_id = %s", T1)
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true WHERE "
                    "tenant_id = %s RETURNING tenant_id", T1)
        self.assertEqual([(r.status_code, r.content) for r in refused],
                         [(404, nowhere.content)] * 2,
                         "a campus that is not fictional took a contest")
        self.assertEqual(after, before, "a refused contest wrote a row")

    def test_an_APPEAL_s_receipt_opens_NOTHING_on_a_campus_that_is_NOT_FICTIONAL(self):
        """Door 5064's A2 (its C2), in the shape of MB-1's M4
        (`test_member_door.test_a_REAL_campus_gets_NO_draft_words`): an
        un-anchored appeal's own receipt opens its page on the fictional
        campus; with the campus's flag turned off (restored after), the same
        receipt gets the receipt door's one refusal and no draft word."""
        from packages.spine import appeal
        from packages.spine.api import receipt_door as door
        r = self._appeal("flag-appeal@example.edu", "Nobody told me the Flag "
                         "Hall lift was out.", where="Flag Hall",
                         when="Sunday").json()
        self.assertTrue(r["receipt"], "an opened appeal was handed no receipt")
        self.assertEqual(self.client.get(f"/r/{r['receipt']}").status_code,
                         200)
        nowhere = self.client.get("/r/" + "A" * 43)
        self._q("UPDATE spine.tenants SET synthetic = false WHERE "
                "tenant_id = %s RETURNING tenant_id", T1)
        try:
            closed = self.client.get(f"/r/{r['receipt']}")
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true WHERE "
                    "tenant_id = %s RETURNING tenant_id", T1)
        self.assertEqual((closed.status_code, closed.content),
                         (404, nowhere.content),
                         "a campus that is not fictional opened an appeal's "
                         "page")
        drafts = [door.NOT_SEATED, appeal.HELD, appeal.UNHELD,
                  door.ANYONE_WITH_THE_LINK, door.ANYONE_WITH_THE_APPEAL_LINK]
        self.assertEqual([d for d in drafts if d in closed.text], [],
                         "a draft reached a campus that is not fictional")

    def test_an_APPEAL_on_a_campus_that_is_NOT_FICTIONAL_is_told_NO_draft_words(self):
        """Door 5063's A2: an un-anchored appeal on a campus that is not
        fictional was answered with the hand's drafts (`words`, `mark`) in
        its JSON reply, outside MB-1's M4. The hand's reading of SR-5: no
        drafted member words leave the system for a real campus. Its reply
        carries the disposition, its ids and the 911 flags, and nothing
        drafted: no words, no mark, no receipt."""
        self._q("UPDATE spine.tenants SET synthetic = false WHERE "
                "tenant_id = %s RETURNING tenant_id", T1)
        try:
            r = self._appeal("real-campus@example.edu", "Nobody told me Real "
                             "Hall was shut.", where="Real Hall",
                             when="Monday")
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true WHERE "
                    "tenant_id = %s RETURNING tenant_id", T1)
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertEqual((body["disposition"], body["words"], body["mark"]),
                         ("appealed", None, None),
                         "a campus that is not fictional was told a draft")
        self.assertTrue(body["receipt"] is None,
                        "a campus that is not fictional was handed a receipt")
        self.assertTrue(body["appeal_id"] and body["card_id"])

    def test_her_RECEIPT_page_files_a_CONTEST_in_her_NAME(self):
        """The founder's ruling 261 (2026-10-13,
        exchange/RULINGS_2026-10-13.md:11, "Yes to both"): the receipt
        proves the contest, and her link may file one. Her report's receipt
        page carries the contest form, and no other page does (an appeal's
        own page, the refusal). A contest filed from it is hers: sealed as
        her receipt's holder, the proof the receipt. The page answers with
        her page again, the contest leading, byte for byte with its whole
        header set. A second calm one from the same receipt collapses into
        it (round 6's rule)."""
        from packages.spine.api import app as api
        mine = self._report("form@example.edu")
        self.assertIn("<form method=post>",
                      self.client.get(f"/r/{mine['receipt']}").text,
                      "her receipt page carries no contest form")
        bare = self._appeal("form-bare@example.edu", "Nobody told me Form "
                            "Hall was shut.", where="Form Hall",
                            when="Monday").json()
        for elsewhere in (bare["receipt"], "A" * 43):
            self.assertNotIn("<form", self.client.get(f"/r/{elsewhere}").text,
                             "a page that is not her report's has the form")
        filed = self.client.post(f"/r/{mine['receipt']}", data={
            "why": "Nobody came to fix the Form Hall lights."})
        self.assertFalse(mine["receipt"] in filed.text,
                         "her page carries her receipt")
        expected = _page_html(self._report_page(self._contested(HELD)))
        self.assertEqual((filed.status_code, filed.text), (200, expected),
                         "the receipt page's contest did not answer with "
                         "her page, the contest leading")
        self.assertEqual(sorted(filed.headers.multi_items()),
                         _page_headers(api, expected))
        rows = self._q("SELECT appeal_id::text, opened_by FROM spine.appeals "
                       "WHERE tenant_id = %s AND concerns->>'report_id' = %s",
                       T1, mine["report_id"])
        self.assertEqual([by for _, by in rows],
                         [f"reporter-of:{mine['report_id']}"],
                         "the receipt page's contest is not in her name")
        [(payload, card)] = self._staged(rows[0][0], "appeal.opened")
        self.assertEqual((payload["_actor"], payload["via"], card),
                         ({"type": "human",
                           "ref": f"reporter-of:{mine['report_id']}"},
                          "receipt", mine["card_id"]))
        again = self.client.post(f"/r/{mine['receipt']}", data={
            "why": "And it is still dark tonight."})
        self.assertEqual(again.status_code, 200)
        self.assertEqual(len(self._q(
            "SELECT 1 FROM spine.appeals WHERE tenant_id = %s AND "
            "concerns->>'report_id' = %s", T1, mine["report_id"])), 1,
            "a second calm contest from her receipt was not collapsed")

    def test_a_RECEIPT_PAGE_contest_is_REFUSED_where_the_receipt_opens_nothing(self):
        """Ruling 261, the other half: the receipt page's contest follows the
        receipt door exactly. A receipt no key signed, and her own receipt
        once her campus's flag is off (restored after), each get the
        receipt door's refusal byte for byte, and nothing is written."""
        mine = self._report("form-off@example.edu")
        nowhere = self.client.get("/r/" + "A" * 43)
        before = self._q("SELECT count(*) FROM spine.appeals WHERE "
                         "tenant_id = %s", T1)
        unsigned = self.client.post("/r/" + "A" * 43, data={
            "why": "A guess at someone's receipt."})
        self._q("UPDATE spine.tenants SET synthetic = false WHERE "
                "tenant_id = %s RETURNING tenant_id", T1)
        try:
            off = self.client.post(f"/r/{mine['receipt']}", data={
                "why": "The flag is off and this was wrong."})
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true WHERE "
                    "tenant_id = %s RETURNING tenant_id", T1)
        self.assertEqual([(r.status_code, r.content) for r in (unsigned, off)],
                         [(404, nowhere.content)] * 2,
                         "a receipt page's contest opened where the receipt "
                         "opens nothing")
        self.assertEqual(self._q("SELECT count(*) FROM spine.appeals WHERE "
                                 "tenant_id = %s", T1), before,
                         "a refused receipt page contest wrote a row")

    def test_an_EMERGENCY_from_her_receipt_PAGE_is_DEFLECTED_SEALED_and_SWEPT(self):
        """Doors 5063 and 5064, round 6, B1 (their (h)): an emergency written
        into her receipt page's form got her status page back, no §5.8
        deflection, no seal, and no sweep took the card. Now the answer is
        the deflection page, byte for byte with its headers, sealed at that
        answer as the member page's callback seals it: one
        `redirect.deflection_sealed`, the card `contact_attempted`, and the
        governed handoff's next sweep takes it."""
        from packages.spine.api import app as api
        from packages.spine.triage.handoff import sweep
        mine = self._report("page-alarm@example.edu")
        alarm = self.client.post(f"/r/{mine['receipt']}", data={
            "why": "Someone is trapped in the Loop Hall lift right now."})
        self.assertFalse(mine["receipt"] in alarm.text,
                         "the deflection page carries her receipt")
        expected = _page_html(self._deflection(
            "We received what you said, and the campus will see it too."))
        self.assertEqual((alarm.status_code, alarm.text), (200, expected),
                         "an emergency from her page got no deflection")
        self.assertEqual(sorted(alarm.headers.multi_items()),
                         _page_headers(api, expected))
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.event_staging WHERE "
                    "tenant_id = %s AND card_id = %s AND literal = "
                    "'redirect.deflection_sealed'", T1, mine["card_id"]),
            [(1,)], "the deflection rendered from her page was not sealed")
        self.assertEqual(self._q("SELECT overlay FROM spine.cards WHERE "
                                 "tenant_id = %s AND card_id = %s", T1,
                                 mine["card_id"]), [("contact_attempted",)])
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        sweep(self.conn, tenant_id=T1, fake=None,
              claimant="fictional-appeal-page-alarm")
        self.assertEqual(
            self._q("SELECT phase, manual_reason, origin_basis FROM "
                    "spine.emergency_handoffs WHERE tenant_id = %s AND "
                    "card_id = %s", T1, mine["card_id"]),
            [("waiting_proof", None, "callback_stage")],
            "the sweep did not take the card her page's emergency held")
        # round 9 (door 5064's round-7 A1, its D5): on a closed card the
        # callback answers 409 and nothing is sealed; she still gets the
        # deflection, and the card is left exactly as it was
        closed = self._report("page-alarm-closed@example.edu")
        self._q("UPDATE spine.cards SET base = 'closed_not_campus' WHERE "
                "tenant_id = %s AND card_id = %s RETURNING card_id", T1,
                closed["card_id"])
        late = self.client.post(f"/r/{closed['receipt']}", data={
            "why": "There is smoke in the lounge right now."})
        self.assertFalse(closed["receipt"] in late.text,
                         "the deflection page carries her receipt")
        self.assertEqual((late.status_code, late.text), (200, expected),
                         "an emergency on a closed card got no deflection")
        self.assertEqual(
            self._q("SELECT (SELECT count(*) FROM spine.event_staging WHERE "
                    "tenant_id = %s AND card_id = %s AND literal = "
                    "'redirect.deflection_sealed'), (SELECT base || '/' || "
                    "overlay FROM spine.cards WHERE tenant_id = %s AND "
                    "card_id = %s)", T1, closed["card_id"], T1,
                    closed["card_id"]),
            [(0, "closed_not_campus/none")],
            "a closed card was sealed, or moved, by her page's emergency")

    def test_a_FAULT_before_the_SEAL_still_answers_the_DEFLECTION(self):
        """Door 5063's round-7 A1: a database fault on the route's second
        connection, the one the seal opens, answered a bare 500 with no 911
        on it, the appeal filed and the card left engaged. A dropped seal
        must never cost her the guidance: the answer is still the
        deflection page, the appeal stays filed, nothing is sealed, and the
        card stays `engaged`."""
        from contextlib import contextmanager

        from fastapi.testclient import TestClient

        from packages.spine.api import app as api
        mine = self._report("seal-fault@example.edu")
        real, calls = api._conn, []

        @contextmanager
        def second_fails():
            calls.append(1)
            if len(calls) == 2:
                raise psycopg.OperationalError(
                    "the seal's connection dropped (fictional)")
            with real() as conn:
                yield conn
        client = TestClient(api.app, raise_server_exceptions=False)
        self.addCleanup(client.close)
        # ~~with mock.patch.object(api, "_conn", second_fails):~~ — round 10
        # (door 5064's round-8 A1): the swallowed fault is logged, once
        with mock.patch.object(api, "_conn", second_fails), self.assertLogs(
                "packages.spine.api.app", level="WARNING") as logs:
            alarm = client.post(f"/r/{mine['receipt']}", data={
                "why": "Someone is trapped in the Loop Hall lift right now."})
        self.assertEqual(
            logs.output,
            [f"WARNING:packages.spine.api.app:receipt door: the seal failed "
             f"(OperationalError) on card {mine['card_id']}"],
            "the seal's fault was not logged once, by class and card")
        self.assertFalse(any(mine["receipt"] in m or "trapped" in m
                             for m in logs.output),
                         "the warning carries her receipt or her words")
        self.assertFalse(mine["receipt"] in alarm.text,
                         "the deflection page carries her receipt")
        self.assertEqual((alarm.status_code, alarm.text), (200, _page_html(
            self._deflection("We received what you said, and the campus "
                             "will see it too."))),
                         "a fault before the seal cost her the guidance")
        self.assertEqual(len(calls), 2, "the seal's connection was not tried")
        self.assertEqual(
            self._q("SELECT (SELECT count(*) FROM spine.appeals WHERE "
                    "tenant_id = %s AND concerns->>'report_id' = %s), "
                    "(SELECT count(*) FROM spine.event_staging WHERE "
                    "tenant_id = %s AND card_id = %s AND literal = "
                    "'redirect.deflection_sealed'), (SELECT overlay FROM "
                    "spine.cards WHERE tenant_id = %s AND card_id = %s)",
                    T1, mine["report_id"], T1, mine["card_id"], T1,
                    mine["card_id"]),
            [(1, 0, "engaged")])

    def test_a_QUEUED_emergency_from_her_receipt_PAGE_is_told_it_WAITS(self):
        """Doors 5063 and 5064, round 6, B1 (their (i)): on a full window
        the page's alarm was queued and answered with her page unchanged,
        as if nothing were sent. Now it is the deflection page with the
        honest word that what she said waits in line (the damper's own law:
        a queued submission is owed it), one row queued, and nothing
        sealed, since nothing is engaged yet."""
        from packages.spine.api import app as api
        from packages.spine.intake import damper
        os.environ["SPINE_TENANT_ID"] = T10
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 20}):
            reports = [self.client.post("/api/reports", json={
                "reporter_ref": f"t{n}@example.edu",
                "content_text": f"Room {n} in Ten Hall is dark."}).json()
                for n in range(20)]
            mine = reports[0]
            before = self._q("SELECT count(*) FROM spine.intake_overflow "
                             "WHERE tenant_id = %s", T10, tenant=T10)
            alarm = self.client.post(f"/r/{mine['receipt']}", data={
                "why": "Someone is trapped in the Ten Hall lift right now."})
        self.assertFalse(mine["receipt"] in alarm.text,
                         "the queued page carries her receipt")
        expected = _page_html(self._deflection(
            "We saved what you said, but it is still waiting in line. Do "
            "not wait for it."))
        self.assertEqual((alarm.status_code, alarm.text), (200, expected),
                         "her page pretended a queued emergency was filed")
        self.assertEqual(sorted(alarm.headers.multi_items()),
                         _page_headers(api, expected))
        [(after,)] = self._q("SELECT count(*) FROM spine.intake_overflow "
                             "WHERE tenant_id = %s", T10, tenant=T10)
        self.assertEqual(after, before[0][0] + 1)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.event_staging WHERE "
                    "tenant_id = %s AND card_id = %s AND literal = "
                    "'redirect.deflection_sealed'", T10, mine["card_id"],
                    tenant=T10), [(0,)],
            "a queued emergency was sealed before anything was engaged")

    def test_the_RECEIPT_PAGE_route_s_own_REFUSALS_store_NOTHING(self):
        """Door 5064's round-6 A1 (its F1) and A2: the page route's own
        validation, and three refusals it drove, had no witness. Words the
        report door refuses (25,000 characters, blank, a NUL) answer 422
        with her page unchanged. Only the read of that page is recorded.
        No refused contest is stored. A receipt no key signed
        is refused before any connection opens; her report id under
        another report's MAC is refused; and an appeal's own receipt
        posted here is refused, byte for byte, and writes nothing."""
        import base64
        from datetime import datetime, timezone
        from packages.spine.api import app as api
        from packages.spine.api import receipt_door as door
        mine = self._report("page-refusals@example.edu")
        other = self._report("page-refusals-other@example.edu")
        bare = self._appeal("page-refusals-bare@example.edu", "Nobody told "
                            "me Refusal Hall was shut.", where="Refusal Hall",
                            when="Monday").json()
        nowhere = self.client.get("/r/" + "A" * 43)
        page = self.client.get(f"/r/{mine['receipt']}")

        def rows():
            counts = self._q(
                "SELECT (SELECT count(*) FROM spine.appeals WHERE "
                "tenant_id = %s), (SELECT count(*) FROM "
                "spine.intake_overflow WHERE tenant_id = %s)", T1, T1)
            staged = dict(self._q("SELECT staging_id, to_jsonb(s) FROM spine.event_staging s "
                                  "WHERE tenant_id = %s", T1))
            return counts, staged
        before = rows()
        for words in ("x" * 25_000, "   ", "A contest\x00with a NUL."):
            r = self.client.post(f"/r/{mine['receipt']}", data={"why": words})
            self.assertEqual((r.status_code, r.content),
                             (422, page.content),
                             "the page route took words the door refuses")
            after = rows()
            self.assertEqual(after[0], before[0], "a refused contest was stored")
            old, new = before[1], after[1]
            self.assertEqual({key: new.get(key) for key in old}, old)
            [read] = [new[key] for key in new.keys() - old.keys()]
            self.assertEqual((read["literal"], read["card_id"], read["folded"]),
                             ("access.member_view", None, False))
            payload = dict(read["payload"])
            self.assertEqual(datetime.fromisoformat(payload.pop("at")).tzinfo, timezone.utc)
            self.assertEqual(payload, {
                "scope": "receipt_door", "route": "POST /r/{receipt}",
                "purpose": "serve the reporter's status after a contest form submission",
                "seat": None, "subjects": {"report": [mine["report_id"]]}, "count": 1,
                "_actor": {"type": "system_job", "ref": "receipt_door"},
            })
            before = after

        def mixed(a, b):
            raw_a = base64.urlsafe_b64decode(a + "=")
            raw_b = base64.urlsafe_b64decode(b + "=")
            return base64.urlsafe_b64encode(raw_a[:16] + raw_b[16:]).rstrip(
                b"=").decode()
        for guess in (mixed(mine["receipt"], other["receipt"]),
                      bare["receipt"]):
            r = self.client.post(f"/r/{guess}", data={"why": "A guess."})
            self.assertEqual((r.status_code, r.content),
                             (404, nowhere.content),
                             "a mixed or an appeal's receipt filed a contest")
        self.assertEqual(rows(), before, "a refused guess wrote a row")

        def no_connection():
            raise AssertionError("a connection opened for an unsigned receipt")
        with mock.patch.object(api, "_conn", no_connection):
            r = self.client.post("/r/" + "A" * 43, data={"why": "A guess."})
        self.assertEqual((r.status_code, r.content), (404, nowhere.content))
        self.assertTrue(door.read("A" * 43, T1) is None)

    def test_an_ALARM_s_receipt_is_PROVED_before_it_QUEUES(self):
        """Door 5064's A4 (its C1b): nothing witnessed that an anchored
        alarm's receipt is proved before the alarm queues. On a full window
        whose campus's flag is turned off (restored after), her alarm gets
        the receipt door's refusal and queues nothing — never "queued", a
        row the drain would only dead-letter."""
        from packages.spine.intake import damper
        os.environ["SPINE_TENANT_ID"] = T9
        nowhere = self.client.get("/r/" + "A" * 43)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 20}):
            reports = [self.client.post("/api/reports", json={
                "reporter_ref": f"n{n}@example.edu",
                "content_text": f"Room {n} in Nine Hall is dark."}).json()
                for n in range(20)]
            mine = reports[0]
            self.assertTrue(mine["receipt"], "her report was handed none")
            before = self._q("SELECT count(*) FROM spine.intake_overflow "
                             "WHERE tenant_id = %s", T9, tenant=T9)
            self._q("UPDATE spine.tenants SET synthetic = false WHERE "
                    "tenant_id = %s RETURNING tenant_id", T9, tenant=T9)
            try:
                alarm = self._contest(mine, "Someone is trapped in Nine Hall.")
            finally:
                self._q("UPDATE spine.tenants SET synthetic = true WHERE "
                        "tenant_id = %s RETURNING tenant_id", T9, tenant=T9)
        self.assertEqual((alarm.status_code, alarm.content),
                         (404, nowhere.content),
                         "an unproved alarm was answered as queued")
        self.assertEqual(self._q("SELECT count(*) FROM spine.intake_overflow "
                                 "WHERE tenant_id = %s", T9, tenant=T9),
                         before, "an unproved alarm was queued")

    def test_a_QUEUED_anchored_alarm_drains_onto_HER_card_and_never_queues_her_receipt(self):
        """Round 5b (door 5063 r3 §7: the queue's carry re-read on the new
        proof): ~~the queued row carries the token's hash, never the token~~
        — past a full window her alarm is queued with the report id the
        door read from her receipt, and the receipt itself is in no queued
        byte; drained, it opens on HER card as her receipt's holder."""
        from packages.spine.intake import damper
        os.environ["SPINE_TENANT_ID"] = T8
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 20}):
            # ~~for n in range(20)~~ — round 6 (door 5064's A3, its C3): 23,
            # so three quiet reports queue BEFORE her alarm and the drain's
            # order is witnessed for the anchored path the page takes
            reports = [self.client.post("/api/reports", json={
                "reporter_ref": f"h{n}@example.edu",
                "content_text": f"Room {n} in Eight Hall is dark."}).json()
                for n in range(23)]
            self.assertEqual([r["disposition"] for r in reports],
                             ["admitted"] * 20 + ["queued"] * 3)
            mine = reports[0]
            alarm = self._contest(mine, "Someone is trapped in Eight Hall.")
            self.assertEqual((alarm.status_code, alarm.json()["disposition"],
                              alarm.json()["emergency_redirect"]),
                             (200, "queued", True), alarm.text)
        [(payload,)] = self._q(
            "SELECT payload FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND payload ? 'appeal'", T8, tenant=T8)
        # assertFalse, not assertNotIn: a failure must not print the receipt
        self.assertFalse(mine["receipt"] in json.dumps(payload),
                         "her receipt was queued")
        self.assertEqual(payload["appeal"], {
            "where": None, "when": None, "report_id": mine["report_id"]})
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T8,))
        [first] = damper.drain_overflow(self.conn, tenant_id=T8,
                                        source_channel="member_web", limit=1)
        self.assertIn("appeal_id", first, first)
        # round 6 (door 5064's A3): queued AFTER three quiet reports, her
        # anchored alarm drains first, at the tripwire's priority
        self.assertEqual(first["priority"], "tripwire_lexicon",
                         "her queued alarm drained behind quieter reports")
        self.assertEqual(
            self._q("SELECT card_id::text, opened_by FROM spine.appeals "
                    "WHERE tenant_id = %s AND appeal_id = %s", T8,
                    first["appeal_id"], tenant=T8),
            [(mine["card_id"], f"reporter-of:{mine['report_id']}")],
            "the drained alarm did not open on her card as hers")

    # ── round 4 · doors 5063 B1 and 5064 B1: one receipt, many alarms ────
    def test_one_RECEIPT_s_identical_ALARMS_are_ONE_appeal(self):
        """Doors 5063 and 5064, B1: since `3c0e5dcb1` thirty identical
        emergency contests from one receipt wrote thirty permanent rows
        (round 2 wrote one). A hit still steps the identity leg aside, but
        the content leg does not, on the same anchor: the same words from
        the same receipt inside the burst are that receipt's one appeal."""
        # Corrected 2026-10-12 (door 5063's A2): since `fcc922db1`, not
        # `3c0e5dcb1` — 1 row at `a4e61bb6f`, 30 at `fcc922db1`, measured in
        # exports (CHECKER_CHANGES.md, entry 33's corrections)
        mine = self._report("alarm@example.edu")
        alarms = [self._contest(mine, "There is smoke in the lounge and the "
                                      "alarm is silent.") for _ in range(30)]
        self.assertEqual({(r.status_code, r.json()["emergency_redirect"])
                          for r in alarms}, {(200, True)})
        self.assertEqual(len({r.json()["appeal_id"] for r in alarms}), 1,
                         "one receipt's identical alarms opened many appeals")

    def test_one_RECEIPT_s_varied_ALARMS_are_held_by_the_CAP(self):
        """Doors 5063 and 5064, B1, the varied half: on a window the campus
        has filled, two hundred different emergency contests from one
        receipt are queued as reports are — no permanent row past the cap —
        and every reply still leads with 911 (door 5064's M12)."""
        from packages.spine.intake import damper
        os.environ["SPINE_TENANT_ID"] = T4
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 20}):
            reports = [self.client.post("/api/reports", json={
                "reporter_ref": f"f{n}@example.edu",
                "content_text": f"Room {n} in Four Hall is dark."}).json()
                for n in range(20)]
            mine = reports[0]
            self.assertEqual(mine["disposition"], "admitted")
            before = self._q("SELECT count(*) FROM spine.appeals WHERE "
                             "tenant_id = %s", T4, tenant=T4)
            alarms = [self._contest(mine, f"There is smoke in room {n} "
                                          "right now.") for n in range(200)]
            self.assertEqual(
                {(r.status_code, r.json()["disposition"],
                  r.json()["emergency_redirect"]) for r in alarms},
                {(200, "queued", True)},
                "one receipt's alarms were let past the cap, or lost 911")
            self.assertEqual(self._q("SELECT count(*) FROM spine.appeals WHERE "
                                     "tenant_id = %s", T4, tenant=T4), before)

    def test_a_QUEUED_alarm_DRAINS_before_quieter_reports(self):
        """Door 5064's M11: a queued emergency appeal's priority was
        unwitnessed, and forced to `normal` it drained last. Past a full
        window, three quiet reports queue and then an appeal that names a
        person trapped; the first row the drain takes is the appeal."""
        from packages.spine.intake import damper
        os.environ["SPINE_TENANT_ID"] = T7
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 20}):
            for n in range(23):
                self.client.post("/api/reports", json={
                    "reporter_ref": f"s{n}@example.edu",
                    "content_text": f"Room {n} in Seven Hall is cold."})
            alarm = self._appeal("trapped7@example.edu", "Someone is trapped "
                                 "in the Seven Hall lift.",
                                 where="Seven Hall", when="now").json()
            self.assertEqual((alarm["disposition"],
                              alarm["emergency_redirect"]), ("queued", True))
        # the drain's connection carries its campus, as the standing
        # worker's does (`intake/worker.py::_connect`)
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (T7,))
        [first] = damper.drain_overflow(self.conn, tenant_id=T7,
                                        source_channel="member_web", limit=1)
        self.assertEqual((first["priority"], "appeal_id" in first),
                         ("tripwire_lexicon", True),
                         "the queued alarm drained behind quieter reports")
        # door 5064's A8: the moment it was RECEIVED survives the queue, as
        # a report's does (door F5) — sealed before the row that drained it
        [(payload, _)] = self._staged(first["appeal_id"], "appeal.opened",
                                      tenant=T7)
        [(opened_at,)] = self._q("SELECT created_at FROM spine.appeals WHERE "
                                 "tenant_id = %s AND appeal_id = %s", T7,
                                 first["appeal_id"], tenant=T7)
        from datetime import datetime
        self.assertEqual(payload["provenance"]["source"], "member_web")
        self.assertLess(datetime.fromisoformat(payload["provenance"]["time"]),
                        opened_at, "the queue erased when she was received")

    def test_a_DIRECT_appeal_SEALS_where_it_was_RECEIVED(self):
        """Door 5063's A4 and door 5064's A3: only the queued path's sealed
        `provenance` was witnessed, so dropping it on a direct path turned
        nothing red. A calm contest of her own report and an un-anchored
        appeal, each opened at once, seal the server's own `{source, chain,
        time}` on `appeal.opened`, as `report.received` does."""
        from datetime import datetime, timezone
        mine = self._report("direct@example.edu")
        calm = self._contest(mine, "The lounge was never fixed.").json()
        bare = self._appeal("bare-direct@example.edu",
                            "Nobody told me the lounge was shut.",
                            where="Loop Hall lounge", when="Friday").json()
        now = datetime.now(timezone.utc)
        for out in (calm, bare):
            self.assertEqual(out["disposition"], "appealed")
            [(payload, _)] = self._staged(out["appeal_id"], "appeal.opened")
            said = payload.get("provenance", {})
            self.assertEqual((said.get("source"), said.get("chain")),
                             ("member_web", "direct"),
                             "a direct appeal sealed no provenance")
            self.assertLessEqual(datetime.fromisoformat(said["time"]), now)

    def test_APPEALS_ALONE_fill_the_cap_on_an_EMPTY_campus(self):
        """Door 5064's M1 (door 5063's A1): nothing witnessed that appeals
        count against the cap — the witness above filled it with reports
        first. Forty appeals alone on an empty campus: twenty open, twenty
        queue."""
        from packages.spine.intake import damper
        os.environ["SPINE_TENANT_ID"] = T5
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 20}):
            out = [self._appeal(f"e{n}@example.edu",
                                f"Nobody told me Five Hall room {n} was shut.",
                                where=f"Five Hall {n}", when="Monday").json()
                   for n in range(40)]
        self.assertEqual(sorted(r["disposition"] for r in out),
                         ["appealed"] * 20 + ["queued"] * 20)

    def test_FORTY_appeals_AT_ONCE_open_exactly_the_cap(self):
        """Door 5064's M2: nothing witnessed the appeal's per-channel lock.
        Forty appeals at once, each on its own connection: exactly twenty
        open, twenty queue."""
        import threading

        from packages.spine import appeal
        from packages.spine.intake import damper
        out, gate = [], threading.Barrier(40)

        def one(n):
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                             (T6,))
                gate.wait()
                out.append(appeal.submit_appeal(
                    conn, tenant_id=T6, by=f"g{n}@example.edu",
                    words=f"Nobody told me Six Hall room {n} was shut.",
                    provenance={"source": "member_web", "chain": "direct"},
                    where=f"Six Hall {n}", when="Tuesday")["disposition"])
            finally:
                conn.close()
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 20}):
            threads = [threading.Thread(target=one, args=(n,))
                       for n in range(40)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
        self.assertEqual(sorted(out), ["appealed"] * 20 + ["queued"] * 20)

    def test_an_ANCHORED_blank_is_refused_and_writes_NOTHING(self):
        """Door 5064's M3: nothing witnessed that an anchored appeal passes
        the damper's validation too. A blank contest is the route's fixed
        422, and nothing is written."""
        mine = self._report("blank-anchor@example.edu")
        before = self._q("SELECT count(*) FROM spine.appeals WHERE "
                         "tenant_id = %s", T1)
        r = self._contest(mine, "   ")
        self.assertEqual((r.status_code, r.json()),
                         (422, {"detail": "Invalid report input."}))
        self.assertEqual(self._q("SELECT count(*) FROM spine.appeals WHERE "
                                 "tenant_id = %s", T1), before)

    def test_an_ANCHORED_contest_never_lands_on_ANOTHER_s_card(self):
        """Door 5064's S3′: a content leg that crossed anchors would move
        her contest onto another person's un-anchored card. Hers lands on
        her own report's card and shows on her own receipt."""
        self._appeal("other@example.edu", "Nobody told me.",
                     where=None, when=None)
        mine = self._report("own-card@example.edu")
        r = self._contest(mine, "Nobody told me.").json()
        self.assertEqual((r["card_id"], r["report_id"]),
                         (mine["card_id"], mine["report_id"]))
        # ~~self.client.get(f"/api/reports/{mine['report_id']}")
        # .json()["state"] == "contested"~~ — round 5b: her receipt's page
        status, said, _ = self._shown(mine["receipt"])
        self.assertEqual((status, said[2]), (200, self._contested(HELD)),
                         "her receipt does not lead with her contest")

    def test_a_receipt_s_REPEATED_alarm_never_lands_on_ANOTHER_s_appeal(self):
        """Door 5064's A1 (its S3b): nothing witnessed the anchor predicate
        in `_same_words`'s scan — the per-report namespace reaches the scan
        only on a receipt's repeat, and without the predicate the repeat
        found the earliest open appeal with those words anywhere. Ana
        contests her report with an alarm; Dana contests hers with the same
        words, twice. Dana's second alarm is Dana's own first appeal, on
        Dana's card — never Ana's."""
        alarm = "Someone collapsed by the Loop Hall east stairs."
        ana = self._report("ana-s3b@example.edu")
        dana = self._report("dana-s3b@example.edu")
        a = self._contest(ana, alarm).json()
        d1 = self._contest(dana, alarm).json()
        d2 = self._contest(dana, alarm).json()
        self.assertEqual({(x["disposition"], x["emergency_redirect"])
                          for x in (a, d1, d2)}, {("appealed", True)})
        self.assertEqual((d1["card_id"], a["card_id"]),
                         (dana["card_id"], ana["card_id"]))
        self.assertEqual((d2["appeal_id"], d2["card_id"]),
                         (d1["appeal_id"], dana["card_id"]),
                         "Dana's repeated alarm was answered with another "
                         "receipt's appeal")

    # ── B1 (door 5050) · the web door's cap and validation ───────────────
    def test_an_APPEAL_is_held_by_the_web_door_s_CAP_and_its_VALIDATION(self):
        """Door 5050's B1, driven again on an empty campus at the real cap:
        forty varied reports fill the window (twenty admitted, twenty
        queued); then forty varied un-anchored appeals under forty refs are
        QUEUED as a report would be — no card, no appeal, no seal past the
        cap — and drain into appeals once the queue is worked, so none is
        dropped. A body of invisible characters is refused by the damper's
        own validation, before anything is written."""
        from packages.spine.intake import damper
        os.environ["SPINE_TENANT_ID"] = T3

        def counts():
            return self._q(
                "SELECT (SELECT count(*) FROM spine.cards WHERE tenant_id = "
                "%s), (SELECT count(*) FROM spine.appeals WHERE tenant_id = "
                "%s), (SELECT count(*) FROM spine.event_staging WHERE "
                "tenant_id = %s AND NOT (literal = 'degrade.entered' "
                "AND card_id IS NULL "
                "AND payload->>'scope' = 'intake.damper' "
                "AND payload->>'cause' = 'channel_cap')), "
                "(SELECT count(*) FROM spine.intake_overflow "
                "WHERE tenant_id = %s), "
                "(SELECT count(*) FROM spine.event_staging WHERE "
                "tenant_id = %s AND literal = 'degrade.entered' "
                "AND card_id IS NULL "
                "AND payload->>'scope' = 'intake.damper' "
                "AND payload->>'cause' = 'channel_cap')",
                T3, T3, T3, T3, T3, tenant=T3)[0]
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 20}):
            reports = [self.client.post("/api/reports", json={
                "reporter_ref": f"r{n}@example.edu",
                "content_text": f"Room {n} in Three Hall has no heat."})
                for n in range(40)]
            self.assertEqual(
                sorted(r.json()["disposition"] for r in reports),
                ["admitted"] * 20 + ["queued"] * 20)
            before = counts()
            appeals = [self._appeal(f"a{n}@example.edu",
                                    f"Nobody told me Room {n} would be cold.",
                                    where=f"Three Hall {n}", when="Friday")
                       for n in range(40)]
            self.assertEqual({(r.status_code, r.json()["disposition"])
                              for r in appeals}, {(200, "queued")},
                             "an appeal was let past the web door's cap")
            self.assertEqual(tuple(a - b for a, b in zip(counts(), before)),
                             (0, 0, 0, 40, 40),
                             "an appeal past the cap wrote a card, an appeal "
                             "or a non-throttle seal, or missed its Ruling "
                             "165 channel_cap throttle log")
            blank = self._appeal("blank@example.edu", "   ",
                                 where="Three Hall", when="now")
            self.assertEqual((blank.status_code, blank.json()),
                             (422, {"detail": "Invalid report input."}))
            self.assertEqual(counts()[3] - before[3], 40,
                             "an invisible appeal was queued")
            self.assertEqual(counts()[4] - before[4], 40,
                             "an invisible appeal logged a throttle")
        drained = damper.drain_overflow(self.conn, tenant_id=T3,
                                        source_channel="member_web",
                                        limit=100)
        self.assertEqual(len(drained), 60)
        self.assertEqual(self._q("SELECT count(*) FROM spine.appeals WHERE "
                                 "tenant_id = %s", T3, tenant=T3), [(40,)],
                         "a queued appeal was dropped by the drain")

    # ── B3 (door 5011) · one sentence under thirty names ─────────────────
    # ~~test_THIRTY_identical_appeals_under_thirty_refs_are_ONE~~ — door
    # 5063's A7: it asserts thirty appeals on ONE card, and its name says so
    def test_THIRTY_identical_claims_are_THIRTY_appeals_on_ONE_card(self):
        """Door 5011's B3, driven again: the same words under thirty
        self-asserted refs are ONE reviewable item — one card. ~~one appeal,
        one card, its two seals, and nothing permanent beyond them~~ — the
        hand's interim on door 5050's A6 and door 5049's A2 (his batch item
        39 pending): a second person's identical words are her own appeal,
        joined to the same card, never dropped; the web door's cap is what
        bounds the flood (door 5050's B1). The first is never refused."""
        def counts():
            return self._q(
                "SELECT (SELECT count(*) FROM spine.appeals WHERE "
                "tenant_id = %s), (SELECT count(*) FROM spine.cards WHERE "
                "tenant_id = %s), (SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s)", T1, T1, T1)[0]
        before = counts()
        flood = [self._appeal(f"flood{n}@example.edu",
                              "Nobody warned the annex about the outage.",
                              where="Loop Annex", when="Friday night")
                 for n in range(30)]
        self.assertEqual({(r.status_code, r.json()["disposition"])
                          for r in flood}, {(200, "appealed")})
        # ~~len({…appeal_id…}) == 1 and deltas (1, 1, 2)~~ — the interim:
        self.assertEqual(len({r.json()["appeal_id"] for r in flood}), 30,
                         "a second person's identical words were dropped")
        self.assertEqual(len({r.json()["card_id"] for r in flood}), 1,
                         "identical words under varied refs birthed many "
                         "cards")
        self.assertEqual(tuple(a - b for a, b in zip(counts(), before)),
                         (30, 1, 60), "the flood is not thirty appeals on "
                                      "one card")

    # ── 5050 A6 / 5049 A2 · two people, the same words ───────────────────
    def test_TWO_PEOPLE_s_identical_claims_are_TWO_appeals_on_ONE_card(self):
        """The ana/ben drive (doors 5049 A2, 5050 A6): ana and ben each say
        the same thing. Ben is not folded into ana: he gets his own appeal
        and his own receipt on ana's card, and an answer to ana is not his
        answer. The same person's later, different claim inside the window
        still collapses into her open appeal — canon's identity collapse,
        disclosed in `appeal.py` (door 5049's A7). Interim, pending his
        batch item 39."""
        said = dict(where="Two Hall", when="Monday evening")
        ana = self._appeal("ana@example.edu", "Nobody told me Two Hall was "
                           "flooded.", **said).json()
        ben = self._appeal("ben@example.edu", "Nobody told me Two Hall was "
                           "flooded.", **said).json()
        self.assertNotEqual(ben["appeal_id"], ana["appeal_id"],
                            "a second person's claim was folded into the "
                            "first's")
        self.assertEqual(ben["card_id"], ana["card_id"])
        self.assertEqual(self._row(ben["appeal_id"])[:2], ("routed", ONCALL))
        # ~~self._sign_in()~~ and an answer naming no card — 2026-11-22,
        # issue #651: the seat that holds ana's question answers it, and an
        # answer to a question with no object names the cards it was
        # checked against (none here: the campus has none for that place
        # and time)
        self._sign_in(ONCALL)
        self.assertEqual(self.client.post(
            f"/api/console/appeals/{ana['appeal_id']}/answer",
            json={"outcome": "correctly_not_covered",
                  "reason": "Two Hall was not flooded on Monday.",
                  "checked_cards": []})
            .status_code, 200)
        # ~~self.client.get(f"/api/reports/{ben['appeal_id']}").json() ==
        # {"state": "contested", "words": HELD, "mark": MARK}~~ — round 5b:
        # MB-1 deleted the read by id; each un-anchored appeal that opens is
        # handed its own receipt, and ben's opens ben's page only
        # (each check is written so that a failure prints no receipt)
        self.assertTrue(ana["receipt"] and ben["receipt"],
                        "an opened appeal was handed no receipt")
        self.assertTrue(ana["receipt"] != ben["receipt"],
                        "two appeals were handed one receipt")
        self.assertEqual(self._shown(ben["receipt"])[:2],
                         (200, self._page(self._contested(HELD))),
                         "an answer to ana was shown on ben's receipt")
        self.assertEqual(
            self._shown(ana["receipt"])[1][2],
            # round 7 (ruling 263): with the outcome's why-not sentence
            self._contested(f"{HELD} Answered: you were correctly not "
                            "covered. The person who checked found the "
                            "problem was not where you were, so no notice "
                            "went to you."), "ana's receipt lost her answer")
        # an appeal id alone opens nothing, and an appeal's receipt is no
        # report's: it opens no contest (the receipt door's one refusal)
        nowhere = self.client.get("/r/" + "A" * 43)
        self.assertEqual(self._shown(ben["appeal_id"])[2], nowhere.text,
                         "an appeal id alone opened its page")
        self.assertEqual(
            self._contest(ben, "Contesting with an appeal's receipt.")
            .content, nowhere.content, "an appeal's receipt contested")
        later = self._appeal("ben@example.edu", "And the North Gym flooded "
                             "too.", where="North Gym", when="Tuesday").json()
        self.assertEqual(later["appeal_id"], ben["appeal_id"],
                         "the same person's later claim was not collapsed")
        # round 5b: a collapse hands out no receipt, so whoever names ben's
        # self-asserted ref never holds his (`api/app.py::_appeal`)
        # assertTrue, not assertIsNone: a failure must not print a receipt
        self.assertTrue(later["receipt"] is None,
                        "a collapse handed out the open appeal's receipt")

    # ── B4 (door 5011) · an emergency in an appeal ───────────────────────
    def test_an_EMERGENCY_in_an_appeal_ENGAGES_its_card_and_SEALS_the_hit(self):
        """Door 5011's B4, driven again: smoke and a person trapped, written
        into an un-anchored appeal. The appeal's card is a card: born
        `engaged` with the hit sealed, as intake does for a report, and the
        reply still leads with 911 — redirect is a state, not an exit. A
        quieter appeal from the same person does not hold the emergency
        behind it, and an anchored one engages its report's live card."""
        from packages.spine.intake.tripwire import TRIPWIRE_VERSION

        def overlay(card):
            return self._q("SELECT overlay FROM spine.cards WHERE "
                           "tenant_id = %s AND card_id = %s", T1, card)[0][0]

        smoke = self._appeal("smoke@example.edu", "There is smoke and someone "
                             "is trapped in the Loop Annex elevator.",
                             where="Loop Annex", when="right now")
        self.assertEqual(smoke.status_code, 200, smoke.text)
        self.assertTrue(smoke.json()["emergency_redirect"])
        self.assertEqual(overlay(smoke.json()["card_id"]), "engaged",
                         "an emergency in an appeal left its card unheld")
        [(payload, _)] = self._staged(smoke.json()["appeal_id"],
                                      "appeal.opened")
        self.assertEqual(payload["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": True})
        calm = self._appeal("calm@example.edu", "I was not told about the "
                            "annex.", where="Loop Annex", when="Monday")
        alarm = self._appeal("calm@example.edu", "Now there is smoke on the "
                             "annex stairs.", where="Loop Annex", when="now")
        self.assertNotEqual(alarm.json()["appeal_id"],
                            calm.json()["appeal_id"],
                            "the emergency was held behind a quieter appeal")
        self.assertEqual(overlay(alarm.json()["card_id"]), "engaged")
        self.assertEqual(self._staged(calm.json()["appeal_id"],
                                      "appeal.opened")[0][0]["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": False})
        live = self._report("live@example.edu")
        contest = self._contest(live, "There is smoke in the lounge now and "
                                      "the alarm is silent.")
        self.assertEqual(contest.status_code, 200, contest.text)
        self.assertEqual(overlay(live["card_id"]), "engaged",
                         "an emergency in an anchored appeal left her live "
                         "card unheld")

    def test_an_EMERGENCY_contest_of_a_CLOSED_report_answers_911_never_500(self):
        """Door 5050's A3 (its S6): a closed card cannot carry a live hold
        (0003's I2), so the engagement's terminal guard is what keeps an
        emergency-worded contest of a closed report from becoming a 500
        with no 911 line. It answers 200 with the redirect, seals the hit,
        and leaves the card as it was."""
        from packages.spine.intake.tripwire import TRIPWIRE_VERSION
        closed = self._report("closed@example.edu")
        self._q("UPDATE spine.cards SET base = 'closed_not_campus' WHERE "
                "tenant_id = %s AND card_id = %s RETURNING card_id", T1,
                closed["card_id"])
        r = self._contest(closed, "There is smoke in the lounge right now.")
        self.assertEqual((r.status_code, r.json()["emergency_redirect"]),
                         (200, True), r.text)
        self.assertEqual(
            self._q("SELECT base, overlay FROM spine.cards WHERE tenant_id = "
                    "%s AND card_id = %s", T1, closed["card_id"]),
            [("closed_not_campus", "none")])
        [(payload, _)] = self._staged(r.json()["appeal_id"], "appeal.opened")
        self.assertEqual(payload["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": True})

    def test_an_EMERGENCY_appeal_card_is_DISCOVERED_and_PAGED_by_machine(self):
        """Door 5049's A3: a bare engaged appeal card was nominated by no
        handoff pass and paged by nothing. It has no report, so no render
        can ever give it a compatible predecessor — pass 1b's situation
        exactly — and the governed handoff's pass 1d discovers it as a
        manual obligation, after which pass 5 pages the campus's on-call.
        Nothing is sent to the person."""
        from packages.spine.triage.handoff import sweep
        bare = self._appeal("trapped@example.edu", "There is smoke and a "
                            "child is trapped in the Loop Annex lift.",
                            where="Loop Annex", when="right now").json()
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        sweep(self.conn, tenant_id=T1, fake=None,
              claimant="fictional-appeal-w1")
        self.assertEqual(
            self._q("SELECT phase, manual_reason, origin_basis FROM "
                    "spine.emergency_handoffs WHERE tenant_id = %s AND "
                    "card_id = %s", T1, bare["card_id"]),
            [("manual_required", "no_compatible_predecessor",
              "discovery_only")],
            "the emergency in an appeal reached no human by machine")
        self.assertEqual(
            self._q("SELECT contact_ref FROM spine.pages WHERE tenant_id = "
                    "%s AND card_id = %s AND subject_kind = "
                    "'emergency_handoff'", T1, bare["card_id"]),
            [(ONCALL,)], "the on-call was not paged")

    # ── F4 · the burst ───────────────────────────────────────────────────
    def test_a_BURST_from_one_identity_COLLAPSES_to_ONE_and_the_FIRST_is_never_refused(self):
        by = "burst@example.edu"
        mine = self._report(by)
        first = self._contest(mine, "The lights were never fixed.")
        self.assertEqual(first.status_code, 200, first.text)
        self.assertEqual(first.json()["disposition"], "appealed")
        cards = self._q("SELECT count(*) FROM spine.cards WHERE "
                        "tenant_id = %s", T1)
        # ~~again = self._appeal(by, "I was never told about the annex
        # either.", where="Loop Annex", when="last Tuesday")~~ — door 5011's
        # B2 (2026-10-11): an un-anchored appeal is not the same contest, and
        # collapsing it swallowed its subject. The burst is the SAME report.
        again = self._contest(mine, "I was never told the fix had failed.")
        self.assertEqual(again.status_code, 200, again.text)
        self.assertEqual(
            (again.json()["appeal_id"], again.json()["words"],
             again.json()["report_id"]),
            (first.json()["appeal_id"], first.json()["words"],
             mine["report_id"]),
            "a second appeal inside the window was not collapsed into the "
            "open one")
        # the anchored appeal's identity is its receipt's holder (B1)
        self.assertEqual(self._q("SELECT count(*) FROM spine.appeals WHERE "
                                 "tenant_id = %s AND opened_by = %s", T1,
                                 f"reporter-of:{mine['report_id']}"),
                         [(1,)], "the burst grew the appeal table")
        self.assertEqual(self._q("SELECT count(*) FROM spine.cards WHERE "
                                 "tenant_id = %s", T1), cards,
                         "the collapsed appeal birthed a card")
        for literal in ("appeal.opened", "appeal.routed"):
            self.assertEqual(
                len(self._staged(first.json()["appeal_id"], literal)), 1,
                f"the burst sealed a second {literal}")
        # …and the collapse expires with its window (Registry seed #19:
        # 24 h). ~~window 0~~ — door 5050's A5: zero is zero in any unit, so
        # one second, waited out, is what pins the unit to seconds.
        from packages.spine import appeal
        self.assertEqual(appeal.APPEAL_BURST, {"window_seconds": 24 * 60 * 60})
        with mock.patch.dict(appeal.APPEAL_BURST, {"window_seconds": 1}):
            time.sleep(1.2)
            later = self._contest(mine, "Still dark, a day on.")
        self.assertEqual(later.status_code, 200, later.text)
        self.assertNotEqual(later.json()["appeal_id"],
                            first.json()["appeal_id"],
                            "the collapse outlived its window")

    def test_a_contest_of_a_DIFFERENT_report_is_its_OWN_appeal(self):
        """Door 5011's B2, driven again: one identity files reports A and B
        and contests each, then asks the standing question. Each is its own
        appeal, naming its own report, shown on its own receipt — the
        collapse keys on (identity, report), never on the identity alone."""
        by = "two@example.edu"
        a, b = self._report(by), self._report(by, where="annex")
        # ~~x = self._contest(a, "A was wrong.").json(); y = self._contest(b,
        # "B was wrong too.")~~ — doors 5049 A1 and 5050 A1: distinct words
        # pass on the identities alone; the SAME words on two reports are what
        # only the anchor predicate keeps apart.
        x = self._contest(a, "This was wrong.").json()
        y = self._contest(b, "This was wrong.")
        self.assertEqual(y.status_code, 200, y.text)
        self.assertNotEqual(y.json()["appeal_id"], x["appeal_id"],
                            "a contest of B was swallowed by the contest of A")
        self.assertEqual(y.json()["report_id"], b["report_id"])
        # ~~self.client.get(f"/api/reports/{b['report_id']}").json()
        # ["state"] == "contested"~~ — round 5b: B's receipt's page
        self.assertEqual(self._shown(b["receipt"])[1][2],
                         self._contested(HELD),
                         "B's receipt does not show B's contest")
        [(_, card)] = self._staged(y.json()["appeal_id"], "appeal.opened")
        self.assertEqual(card, b["card_id"])
        z = self._appeal(by, "And nobody told me about the annex.",
                         where="Loop Annex", when="last Tuesday")
        self.assertEqual(z.status_code, 200, z.text)
        self.assertNotIn(z.json()["appeal_id"],
                         (x["appeal_id"], y.json()["appeal_id"]))
        self.assertIsNone(z.json()["report_id"])

    def test_an_ANSWERED_appeal_collapses_NOTHING(self):
        by = "answered@example.edu"
        mine = self._report(by)
        first = self._contest(mine, "The lights were never fixed.").json()
        # ~~self._sign_in()~~ — 2026-11-22, issue #651: the holder answers
        self._sign_in(ONCALL)
        answered = self.client.post(
            f"/api/console/appeals/{first['appeal_id']}/answer",
            json={"outcome": "covered",
                  "reason": "The outage notice reached this address."})
        self.assertEqual(answered.status_code, 200, answered.text)
        again = self._contest(mine, "I still say I was not told.")
        self.assertEqual(again.status_code, 200, again.text)
        self.assertNotEqual(again.json()["appeal_id"], first["appeal_id"],
                            "a genuine appellant was held behind an answer")

    # ── F6 · the four answers ────────────────────────────────────────────
    def test_EACH_of_the_FOUR_answers_is_SEALED_and_SHOWN(self):
        #: Ruling 263 (2026-10-13), "Seated sentences per outcome, never free
        #: text": her page answers "why not" with one sentence per outcome
        #: the code names (`appeal.OUTCOMES`), written out here so a change
        #: in the organ cannot move the expectation with it. DRAFT under the
        #: weekly lock (class 3 of ruling 259).
        why_not = {
            "covered": "The person who checked found that our notice did "
                       "reach you.",
            "should_have_been": "The person who checked found that you "
                                "should have been told, and that we did not "
                                "tell you.",
            "correctly_not_covered": "The person who checked found the "
                                     "problem was not where you were, so no "
                                     "notice went to you.",
            "record_expired": "We no longer keep the record that would show "
                              "what happened, so we cannot say more than "
                              "this.",
        }
        reasons = {
            "covered": ("The outage notice reached this address at 21:04.",
                        "you were covered"),
            "should_have_been": ("The notice missed the second floor.",
                                 "you should have been covered, and a "
                                 "correction follows"),
            "correctly_not_covered": ("The outage was in the annex only.",
                                      "you were correctly not covered"),
            "record_expired": ("The desk can still tell you the outage "
                               "lasted one evening.",
                               f"the record has expired under {POLICY}"),
        }
        # ~~self._sign_in()~~ — 2026-11-22, issue #651: ~~one seat answering
        # what another holds~~; the seat that holds each contest answers it,
        # and the answer is sealed in its name
        self._sign_in(ONCALL)
        for outcome, (reason, said) in reasons.items():
            with self.subTest(outcome=outcome):
                by = f"four-{outcome}@example.edu"
                mine = self._report(by)
                opened = self._contest(mine, "I was not told.").json()
                body = {"outcome": outcome, "reason": reason}
                if outcome == "record_expired":
                    body["policy"] = POLICY
                r = self.client.post(
                    f"/api/console/appeals/{opened['appeal_id']}/answer",
                    json=body)
                self.assertEqual(r.status_code, 200, r.text)
                [(payload, card)] = self._staged(opened["appeal_id"],
                                                 "appeal.answered")
                self.assertEqual(card, mine["card_id"])
                self.assertEqual(payload, {
                    "appeal_id": opened["appeal_id"], "outcome": outcome,
                    "reason": reason,
                    **({"policy": POLICY} if outcome == "record_expired"
                       else {}),
                    # ~~"_actor": {"type": "human", "ref": SEAT}~~ (#651)
                    "_actor": {"type": "human", "ref": ONCALL}},
                    "the answer is sealed without its human, outcome or "
                    "reason, or carries a date of the record")
                # ~~("answered", ONCALL, outcome, SEAT)~~ — issue #651: the
                # seat that held it is the seat that answered
                self.assertEqual(self._row(opened["appeal_id"])[:4],
                                 ("answered", ONCALL, outcome, ONCALL))
                # ~~shown = self.client.get(f"/api/reports/{mine['report_id']}");
                # shown.json() == {"state": "answered", "words": f"{HELD}
                # Answered: {said}. {reason}", "mark": MARK}~~ — round 5b: her
                # receipt's page, where every word is the hand's (ruling 144,
                # SR-5): the outcome is shown, the seat's typed reason and
                # handle are not, and a record-expired answer cites its
                # policy and no date
                status, shown, page = self._shown(mine["receipt"])
                # ~~(200, self._contested(f"{HELD} Answered: {said}."))~~ —
                # round 7 (ruling 263): then the outcome's own why-not sentence
                self.assertEqual(
                    (status, shown[2]),
                    (200, self._contested(
                        f"{HELD} Answered: {said}. {why_not[outcome]}")))
                self.assertEqual([w for o, w in why_not.items()
                                  if o != outcome and w in page], [],
                                 "her page shows another outcome's sentence")
                for kept in (reason, SEAT, ONCALL):
                    self.assertNotIn(kept, page,
                                     "her page shows what a seat typed")
                # round 6 (door 5064's A1, its K1 and K2): the whole page and
                # its headers, not its third line alone — "no date" holds for
                # the page, not only for the answer's sentence
                self.assertEqual(self._whole(mine["receipt"], self._report_page(
                    self._contested(
                        f"{HELD} Answered: {said}. {why_not[outcome]}"))), 200)

    def test_an_answer_is_REFUSED_without_its_policy_or_TWICE_and_SEALS_NOTHING(self):
        by = "refused@example.edu"
        mine = self._report(by)
        opened = self._contest(mine, "I was not told.").json()
        url = f"/api/console/appeals/{opened['appeal_id']}/answer"
        self.assertEqual(self.client.post(url, json={
            "outcome": "covered", "reason": "Told."}).status_code, 401)
        # 2026-11-22, issue #651: a seat that does not hold it is refused,
        # 403, with its own answer, and seals nothing
        self._sign_in(SEAT)
        other = self.client.post(url, json={"outcome": "covered",
                                            "reason": "Told."})
        # (#651 round two, D4: the status first, so the old fault, a seat
        # that holds nothing given 200, reads as the status and not as a
        # KeyError on a body with no refusal in it)
        self.assertEqual(other.status_code, 403, other.text)
        self.assertEqual(other.json()["detail"]["code"], "not_yours",
                         other.text)
        self.assertEqual(self._staged(opened["appeal_id"],
                                      "appeal.answered"), [])
        # ~~self._sign_in()~~ — the holder's refusals and answer, below
        self._sign_in(ONCALL)
        for body in (
                {"outcome": "record_expired", "reason": "Gone."},
                {"outcome": "record_expired", "reason": "Gone.",
                 "policy": "a policy this campus never ran"},
                {"outcome": "covered", "reason": "Told.", "policy": POLICY},
                {"outcome": "covered", "reason": "Told.",
                 "by": "somebody-else"},
                {"outcome": "maybe", "reason": "Told."},
                {"outcome": "covered", "reason": "   "}):
            with self.subTest(body=body):
                r = self.client.post(url, json=body)
                self.assertIn(r.status_code, (409, 422), r.text)
                self.assertEqual(self._staged(opened["appeal_id"],
                                              "appeal.answered"), [])
                self.assertEqual(self._row(opened["appeal_id"])[0], "routed")
        self.assertEqual(self.client.post(url, json={
            "outcome": "covered", "reason": "Told."}).status_code, 200)
        twice = self.client.post(url, json={
            "outcome": "correctly_not_covered", "reason": "Not told."})
        self.assertEqual(twice.status_code, 409, twice.text)
        self.assertEqual(len(self._staged(opened["appeal_id"],
                                          "appeal.answered")), 1)
        self.assertEqual(self._row(opened["appeal_id"])[2], "covered")

    # ── F7 · another campus ──────────────────────────────────────────────
    def test_a_FOREIGN_campus_appeal_is_the_FLAT_404_and_WRITES_NOTHING(self):
        os.environ["SPINE_TENANT_ID"] = T2
        try:
            theirs = self._appeal("foreign@example.edu",
                                  "Nobody told me about Two Hall.",
                                  where="Two Hall", when="Monday")
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        self.assertEqual(theirs.status_code, 200, theirs.text)
        self._sign_in()
        for appeal_id in (theirs.json()["appeal_id"], str(uuid.uuid4())):
            r = self.client.post(f"/api/console/appeals/{appeal_id}/answer",
                                 json={"outcome": "covered", "reason": "Told."})
            self.assertEqual(r.status_code, 404, r.text)
            self.assertNotIn(appeal_id, r.text)
        self.assertEqual(
            self._row(theirs.json()["appeal_id"], tenant=T2)[:4],
            ("opened", None, None, None))
        self.assertEqual(self._staged(theirs.json()["appeal_id"],
                                      "appeal.answered", tenant=T2), [])

    # ── F2 · who holds it ────────────────────────────────────────────────
    def test_NOBODY_to_hold_it_leaves_it_OPENED_and_the_receipt_names_NOBODY(self):
        os.environ["SPINE_TENANT_ID"] = T2
        try:
            r = self._appeal("nobody@example.edu", "Not told.",
                             where="Two Hall", when="Monday")
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["words"], "You said this was wrong.")
            # ~~self.client.get(f"/api/reports/{r.json()['appeal_id']}")~~ —
            # round 5b: the appeal's own receipt opens its page
            shown = self._shown(r.json()["receipt"])
            # round 6 (door 5064's A1, its K3): the whole page and headers
            self.assertEqual(self._whole(r.json()["receipt"], self._page(
                self._contested("You said this was wrong."))), 200)
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        # ~~shown.json() == {"state": "contested", "words": "You said this
        # was wrong.", "mark": MARK}~~
        self.assertEqual(shown[:2], (200, self._page(
            self._contested("You said this was wrong."))))
        appeal_id = r.json()["appeal_id"]
        self.assertEqual(self._row(appeal_id, tenant=T2)[:2],
                         ("opened", None))
        self.assertEqual(len(self._staged(appeal_id, "appeal.opened",
                                          tenant=T2)), 1)
        self.assertEqual(self._staged(appeal_id, "appeal.routed",
                                      tenant=T2), [])

    def test_an_UNHELD_contest_s_REPORT_page_is_pinned_WHOLE(self):
        """Door 5064's round-5 A1 (its W1): no byte compare pinned the
        report page of an unheld anchored contest, on a campus with no
        holder. On T2 (no on-call, no seats), her contest of her own report
        leads her page with the UNHELD sentence, and the page is compared
        whole with its headers like the four answers'."""
        os.environ["SPINE_TENANT_ID"] = T2
        try:
            mine = self._report("unheld-anchor@example.edu")
            r = self._contest(mine, "Nobody looked at this.").json()
            self.assertEqual((r["disposition"], r["words"]),
                             ("appealed", "You said this was wrong."))
            self.assertEqual(self._whole(mine["receipt"], self._report_page(
                self._contested("You said this was wrong."))), 200)
        finally:
            os.environ["SPINE_TENANT_ID"] = T1

    # ~~def test_the_ASSIGNEE_holds_it_before_the_ON_CALL(self):~~ — 2026-11-22,
    # issue #651 (decision #626): her contest of her report never goes to a
    # seat whose act stands on its card, and the assignee is always one, so
    # "The fix did not hold." goes past the seat the fix was given to.
    def test_the_ON_CALL_holds_it_never_the_ASSIGNEE_whose_fix_she_contests(self):
        by = "assigned@example.edu"
        mine = self._report(by)
        self._sign_in()
        assigned = self.client.post(
            f"/api/console/cards/{mine['card_id']}/assign",
            json={"assignee_ref": SEAT, "ack_minutes": 30})
        self.assertEqual(assigned.status_code, 200, assigned.text)
        r = self._contest(mine, "The fix did not hold.")
        self.assertEqual((r.json()["words"], r.json()["mark"]),
                         (HELD, MARK), "the reply names the seat, or "
                                       "carries its words unmarked")
        [(payload, card)] = self._staged(r.json()["appeal_id"],
                                         "appeal.routed")
        # ~~(SEAT, mine["card_id"])~~ — the assignee is contested (#651)
        self.assertEqual((payload["to"], card), (ONCALL, mine["card_id"]))

    # ── F14 · the bare card ──────────────────────────────────────────────
    def test_an_UNANCHORED_appeal_s_card_is_NOT_taken_for_a_WAITING_report(self):
        from packages.spine.escalation import sweep_stale
        r = self._appeal("bare@example.edu", "I should have been told.",
                         where="Loop Annex", when="last Tuesday")
        card = r.json()["card_id"]
        self._q("UPDATE spine.cards SET created_at = now() - interval "
                "'2 days' WHERE tenant_id = %s AND card_id = %s "
                "RETURNING card_id", T1, card)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        sweep_stale(self.conn, tenant_id=T1)
        self.assertEqual(
            self._q("SELECT kind FROM spine.escalation_tasks WHERE "
                    "tenant_id = %s AND card_id = %s", T1, card), [],
            "the clock took the appeal's card for a report nobody moved: "
            "it can never leave `received`, so it would escalate forever")

    def test_a_CONTESTED_report_s_card_KEEPS_its_waiting_clock(self):
        """Door 5050's A4 (its S7): the exclusion spares only the card an
        un-anchored appeal births. A report's card that a member contested
        is still a report nobody moved, and its clock still runs."""
        from packages.spine.escalation import sweep_stale
        mine = self._report("waiting@example.edu")
        self.assertEqual(self._contest(mine, "Nobody has looked at this.")
                         .status_code, 200)
        self._q("UPDATE spine.cards SET created_at = now() - interval "
                "'2 days' WHERE tenant_id = %s AND card_id = %s "
                "RETURNING card_id", T1, mine["card_id"])
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        sweep_stale(self.conn, tenant_id=T1)
        self.assertEqual(
            self._q("SELECT kind FROM spine.escalation_tasks WHERE "
                    "tenant_id = %s AND card_id = %s", T1, mine["card_id"]),
            [("card_waiting_received",)],
            "a contested report's card lost its waiting clock")

    def test_the_SEAT_s_list_puts_a_LIVE_hold_before_a_RELEASED_one(self):
        """Door 5049's A4: the seat's list grouped a released hold
        (`handoff_confirmed`) with live ones, so an older released card led
        a newer engaged one. A live hold (`engaged`, `contact_attempted`)
        leads, always."""
        released = self._report("released@example.edu")
        self._q("UPDATE spine.cards SET overlay = 'handoff_confirmed' WHERE "
                "tenant_id = %s AND card_id = %s RETURNING card_id", T1,
                released["card_id"])
        old = self._contest(released, "The handoff was not enough.").json()
        live = self._appeal("liveholder@example.edu", "There is smoke in "
                            "the Loop Annex basement now.",
                            where="Loop Annex", when="now").json()
        self._sign_in()
        listed = self.client.get("/api/console/appeals").json()["appeals"]
        overlays = [a["overlay"] for a in listed]
        held = [o in ("engaged", "contact_attempted") for o in overlays]
        self.assertEqual(held, sorted(held, reverse=True),
                         f"a live hold is not first: {overlays}")
        ids = [a["appeal_id"] for a in listed]
        self.assertLess(ids.index(live["appeal_id"]),
                        ids.index(old["appeal_id"]))

    def test_the_THROTTLE_s_digest_lives_on_its_SHORT_clock_never_in_concerns(self):
        """Door 5049's A5: the content key is an unsalted digest that 0011
        keeps in `intake_meta` and lets expire with its burst; round 2 wrote
        it into the immutable `concerns` for good. It lives on 0011's clock
        now, and `concerns` holds the appellant's words and nothing derived
        from them."""
        from packages.spine.intake.damper import BURST, content_key
        said = ("Nobody told me the Loop Annex lift was out.", "Loop Annex",
                "Wednesday")
        r = self._appeal("clock@example.edu", said[0], where=said[1],
                         when=said[2]).json()
        [(concerns,)] = self._q("SELECT concerns FROM spine.appeals WHERE "
                                "tenant_id = %s AND appeal_id = %s", T1,
                                r["appeal_id"])
        self.assertEqual(sorted(concerns), ["uncovered_claim"],
                         "a digest of her words was written into concerns")
        self.assertEqual(
            self._q("SELECT expires_at <= now() + make_interval(secs => %s) "
                    "FROM intake_meta.content_keys WHERE tenant_id = %s AND "
                    "source_channel = 'appeal' AND content_key = %s",
                    BURST["window_seconds"] + 1, T1,
                    content_key(" ".join(said))),
            [(True,)], "the throttle's digest is not on 0011's short clock")

    # ── F15 · what the seat sees ─────────────────────────────────────────
    def test_the_SEAT_sees_what_it_HOLDS_and_not_WHO_asked(self):
        by = "seen@example.edu"
        r = self._appeal(by, "I should have been told about the annex.",
                         where="Loop Annex", when="last Tuesday")
        self.assertEqual(self.client.get("/api/console/appeals").status_code,
                         401)
        self._sign_in()
        listed = self.client.get("/api/console/appeals")
        self.assertEqual(listed.status_code, 200, listed.text)
        [mine] = [a for a in listed.json()["appeals"]
                  if a["appeal_id"] == r.json()["appeal_id"]]
        self.assertEqual(
            (mine["held_by"], mine["state"], mine["card_id"],
             mine["concerns"]),
            (ONCALL, "routed", r.json()["card_id"],
             {"uncovered_claim": {
                 "description": "I should have been told about the annex.",
                 "where": "Loop Annex", "when": "last Tuesday"}}))
        self.assertNotIn(by, json.dumps(listed.json()),
                         "the seat's read names who appealed")


if __name__ == "__main__":
    unittest.main()
