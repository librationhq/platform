"""SWEEP OF MAIN 4fd1705d — ONE MEMBER RETURNS AFTER AN INTERRUPTION, FINDS
HER DECISION, APPEALS IT AND READS THE AUTHORIZED HUMAN'S ANSWER.

The founder's own question, traced once from the receiving side by a sweeper
who built none of it: "Can a member return after an interruption, find their
decision, appeal it and receive the authorized human's response?" One
fictional member, one case, per door: the web door (`WebDoor`), then the SMS
door (`SmsDoor`). Each actor uses only what that actor really holds:

  * the member: the report page's own request body (`POST /api/reports`,
    `{"content_text": ...}`, as `web/src/ReportPage.tsx` sends it), then only
    the receipt link she was handed, from a NEW client each time (no cookie,
    no storage); her contest through her receipt page's own form
    (`POST /r/{receipt}`, `why=`); by text, the inbound webhook alone, and
    only the reply she was sent;
  * the worker: `worker.beat` with the clock passed in (`living.NOW`), the
    stub model, the fake carrier and the local test authority;
  * each operator: a fictional seat signed in through the real sign-in door
    (`POST /api/console/session/login`), acting and reading through the
    console's own routes, in its own client.

What each actor SAW is read from the receiving side: her page's paragraphs
(`_page_texts`, journey 1's reader), the seat's own reads (the queue, the
appeals list, the stale list, the dispatch list, the ledger, the export), and
the fake carrier's own list of what it was handed.

THREE STATES NO PRODUCT DOOR CAN MAKE are written directly, each said where it
is written: the campus's appeal clock running out (the sweep measures on the
DATABASE's clock and takes no passed-in one, so her clock's start is moved
earlier, the one direction its guard allows, as `test_appeal_clock` does); a
seat leaving the directory (no route retires a seat); and a second campus
with its own seat (no route creates either). The web door's per-minute cap is
raised for this module's own volume, as `test_appeal_clock` raises it.

A promise the product keeps is a plain test. A promise it breaks is a test
that asserts what the promise requires, marked as an expected failure with
the condition it waits for and the paths a cure would touch.

WHAT THIS CANNOT DO. No browser, no screen reader and no real carrier: the
receipt page's accessibility is read from its markup (names, labels, order,
language), never heard; the web page's keyboard path is in
`web/src/ReportPage.sweep.test.tsx`, under jsdom. The model is a stub, so the
machine's reading is scripted. Every identity, campus, seat and number here
is fictional.
"""
import html
import json
import os
import shutil
import tempfile
import unittest
from html.parser import HTMLParser
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

from packages.spine import appeal, ride_back, worker
from packages.spine.tests import db_util
from packages.spine.tests import test_living_loop as living
from packages.spine.tests.test_journey_1_member_reports import _page_texts
from packages.spine.understand.health_store import (DbProviderHealth,
                                                    health_provider)

T1 = db_util.TENANT
PW = living.PW
#: The campus's on-call primary, and the seat that DECIDES her report.
DECIDER = "dean-rivera"
#: The on-call roster's backup: the first seat she does not contest.
HOLDER = "ops-lead"
#: The registry's campus-wide on-call role (0137).
CAMPUS_WIDE = "r-okafor"
#: The roster's two pager endpoints (dialable fictional form).
EP_DECIDER, EP_HOLDER = "+12015550171", "+12015550172"
#: The texting member: a resident of the living loop's campus.
TAM = living.EP[living.TAM]
#: A second fictional campus and its one seat (written directly: no route
#: creates a campus or a seat).
T2 = "00000000-0000-4000-8000-00000000a5e1"
T2_SEAT = "sweep-two-desk"
NOW = living.NOW
WINDOW = lambda now: "business_hours"  # noqa: E731 — the window seam
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731

LOUNGE = "The Loop Hall lounge lights are out and the hallway is dark."
WHY = "The lounge is inside Loop Hall. It is the campus's own building."


class Carrier:
    """The fake carrier's receiving side: `sms.py`'s Protocol, recording
    every text it is handed, whole."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body))
        return f"SM-{client_ref[:8]}"


def _not_the_campus(step):
    """The stub model reads her report as not the campus's (calm, not an
    emergency), so the worker hands it to a person (§5.9)."""
    answer = living._confident(step)
    if step == "u1":
        answer.update(campus_relevant=False, emergency_like=False)
    return answer


def _mind(answers):
    return worker.Understanding(
        call=lambda step, prompt, on_progress: answers(step),
        prompts_for=living._scripted_prompt,
        model_for=lambda step: ("stub-model", "v0"),
        taxonomy_release="issue-taxonomy/v0", window_at=WINDOW,
        health=DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True)))


def _authority():
    """The local test authority: its folder, signer and pinned CA."""
    from packages.spine.tests.local_tsa import _generate_local_tsa
    tsa = tempfile.mkdtemp(prefix="libration-sweep-tsa-")
    _generate_local_tsa(tsa)
    sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
    with open(os.path.join(tsa, "ca.crt"), "rb") as f:
        return tsa, sign, f.read()


class _Markup(HTMLParser):
    """What an accessibility tree is built from, read off the markup."""

    def __init__(self):
        super().__init__()
        self.lang = None
        self.title = []
        self.tags = []          # (tag, attrs) in document order
        self.text_of = {}       # index in `tags` -> text inside it
        self._open = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs.get("lang")
        self.tags.append((tag, attrs))
        if tag in ("title", "button", "label", "h1"):
            self._open.append(len(self.tags) - 1)

    def handle_endtag(self, tag):
        if self._open and self.tags[self._open[-1]][0] == tag:
            self._open.pop()

    def handle_data(self, data):
        for i in self._open:
            self.text_of[i] = self.text_of.get(i, "") + data


def _markup(page):
    m = _Markup()
    m.feed(page)
    m.close()
    return m


class _Trace(unittest.TestCase):
    """The actors' helpers, shared by both doors; no tests of its own."""

    @classmethod
    def _open_campus(cls):
        living.prepare_living_campus(cls)
        from packages.spine.api import app as api
        cls.api = api
        # a tuple, never a bare function on the class: an instance would
        # bind it as a method
        cls.authority = _authority()
        # THE ON-CALL ROSTER, set through its own route by a signed-in seat:
        # the decider is the primary, ops-lead the backup.
        r = cls.client.post("/api/console/session/login",
                            json={"handle": DECIDER, "password": PW})
        assert r.status_code == 200, r.text
        r = cls.client.put("/api/console/oncall/roster", json={
            "primary_ref": DECIDER, "primary_endpoint": EP_DECIDER,
            "backup_ref": HOLDER, "backup_endpoint": EP_HOLDER})
        assert r.status_code == 200, r.text
        cls.client.cookies.clear()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.authority[0], True)
        cls.client.close()
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health WHERE provider "
                        "= %s", (health_provider(self.conn),))
        from packages.spine.intake import damper
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))

    # ── the worker ──────────────────────────────────────────────────────
    def _beat(self, *, carrier=None, window=WINDOW, answers=_not_the_campus):
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=carrier if carrier is not None else Carrier(),
                          understanding=_mind(answers) if answers else None,
                          sign=self.authority[1], window_at=window,
                          now=NOW, trusted_ca_pem=self.authority[2])
        self.assertEqual(out["errors"], {}, out)
        return out

    # ── the member ──────────────────────────────────────────────────────
    def _browser(self):
        """A new client: no cookie, no storage, nothing remembered."""
        c = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(c.close)
        return c

    def _files(self, words, browser=None):
        """She reports through the report page's own request body."""
        r = (browser or self._browser()).post(
            "/api/reports", json={"content_text": words})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        return r.json()

    def _reads(self, receipt):
        """She opens her receipt link on a new client."""
        r = self._browser().get(f"/r/{receipt}")
        self.assertNotIn(receipt, r.text, "her page carries her receipt")
        return r.status_code, _page_texts(r.text), r.text

    def _contests(self, receipt, why):
        """She presses "Say this is wrong" on her receipt page."""
        r = self._browser().post(f"/r/{receipt}", data={"why": why})
        return r.status_code, _page_texts(r.text), r.text

    def _texts(self, number, body):
        r = self._browser().post("/webhooks/sms/inbound",
                                 json={"from_number": number, "body": body})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    # ── the seats ───────────────────────────────────────────────────────
    def _seat(self, handle, tenant=T1):
        c = TestClient(self.api.app, raise_server_exceptions=False)
        self.addCleanup(c.close)
        os.environ["SPINE_TENANT_ID"] = tenant
        try:
            r = c.post("/api/console/session/login",
                       json={"handle": handle, "password": PW})
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def _queue_row(self, desk, report_id):
        r = desk.get("/api/console/queue")
        self.assertEqual(r.status_code, 200, r.text)
        return [row for row in r.json()["rows"]
                if row["report_id"] == report_id]

    def _decides_not_campus(self, filed, reason="The lounge is not ours; "
                            "the city runs that building."):
        """The worker hands her report to a person; the decider reads it on
        the queue and decides it is not the campus's."""
        self._beat()
        desk = self._seat(DECIDER)
        [row] = self._queue_row(desk, filed["report_id"])
        self.assertEqual(row["base"], "triage_review", row)
        r = desk.post(f"/api/console/cards/{filed['card_id']}/not-campus",
                      json={"reason": reason})
        self.assertEqual(r.status_code, 200, r.text)
        return desk

    def _her_appeal(self, seat_client, card_id):
        r = seat_client.get("/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        return [a for a in r.json()["appeals"] if a["card_id"] == card_id]

    def _answer(self, seat_client, appeal_id, outcome, reason):
        return seat_client.post(f"/api/console/appeals/{appeal_id}/answer",
                                json={"outcome": outcome, "reason": reason})


def _drafted(words):
    from packages.spine.api import receipt_door as door
    return f"{words} {door.NOT_SEATED}"


def _page(*said):
    from packages.spine.api import receipt_door as door
    return [ride_back.SAFETY, door.TITLE, *said, ride_back.DRAFT_MARK]


class WebDoor(_Trace):
    """The web door: one member, one case, steps 1 to 5, then step 7's
    failures, each on a case of its own."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._open_campus()

    def test_1_the_member_RETURNS_FINDS_her_decision_APPEALS_and_READS_the_HUMANS_answer(self):  # noqa: E501
        from packages.spine.api import receipt_door as door
        received = _drafted(door.DRAFTS["received"])
        still = _drafted(door.NO_NEED_TO_REPORT_AGAIN)
        private = _drafted(door.ANYONE_WITH_THE_LINK)

        # ── 1. SHE REPORTS, and is handed her receipt.
        first = self._browser()
        filed = self._files(LOUNGE, first)
        self.assertIsNotNone(filed["receipt"], "no receipt was handed to her")
        receipt, card = filed["receipt"], filed["card_id"]

        # ── 2. INTERRUPTION: that browser is gone. A new client, holding
        # only the link, opens her case and its present state.
        first.close()
        status, texts, _ = self._reads(receipt)
        self.assertEqual((status, texts), (200, _page(received, still,
                                                      private)))

        # ── 3. ROUTED, THEN DECIDED. The worker hands the report to a
        # person; the decider reads it in the queue and decides it is not
        # the campus's. She returns and finds the decision, with what she
        # can do next (the form, "Say this is wrong").
        out = self._beat()
        self.assertGreaterEqual(out["understanding"]["to_a_human"], 1, out)
        status, texts, _ = self._reads(receipt)
        self.assertEqual((status, texts), (200, _page(received, still,
                                                      private)),
                         "her page while a person has her report")
        desk = self._seat(DECIDER)
        [row] = self._queue_row(desk, filed["report_id"])
        self.assertEqual((row["base"], row["content_text"]),
                         ("triage_review", LOUNGE))
        decided = desk.post(f"/api/console/cards/{card}/not-campus",
                            json={"reason": "The lounge is the city's "
                                            "building, not ours."})
        self.assertEqual(decided.status_code, 200, decided.text)
        status, texts, page = self._reads(receipt)
        decision = [door.SEATED["not_campus"],
                    _drafted(door.DRAFTS["not_campus"]), private]
        self.assertEqual((status, texts), (200, _page(*decision)))
        self.assertIn(">Say this is wrong</button>", page)
        self.assertNotIn("city's building", page,
                         "her page shows the reason a seat typed")

        # ── 4. SHE APPEALS through her page's own form. The decider is the
        # campus's on-call, and her contest passes him by: it is held by the
        # roster's backup, who sees it under his own sign-in.
        status, texts, _ = self._contests(receipt, WHY)
        contest_line = _drafted(appeal.HELD)
        self.assertEqual((status, texts), (200, _page(contest_line,
                                                      *decision)))
        holder = self._seat(HOLDER)
        [mine] = self._her_appeal(holder, card)
        self.assertEqual(
            (mine["held_by"], mine["state"], mine["concerns"],
             mine["this_seat"]["may_answer"]),
            (HOLDER, "routed", {"report_id": filed["report_id"],
                                "description": WHY}, True))
        [seen] = self._her_appeal(desk, card)
        self.assertEqual((seen["this_seat"]["may_answer"],
                          seen["this_seat"]["code"]), (False, "contested"))
        refused = self._answer(desk, mine["appeal_id"], "correctly_not_covered",
                               "My decision stands.")
        self.assertEqual((refused.status_code,
                          refused.json()["detail"]["code"]),
                         (403, "contested"),
                         "the seat whose decision she contests answered her")
        status, texts, _ = self._reads(receipt)
        self.assertEqual(texts, _page(contest_line, *decision),
                         "a refused answer changed her page")

        # ── 5. THE HOLDER ANSWERS, in his own words, and corrects the
        # decision through the route that exists for it. She returns and
        # reads the answer and the correction.
        reason = ("You are right: the lounge is ours. I reopened your "
                  "report so the desk handles it.")
        answered = self._answer(holder, mine["appeal_id"], "should_have_been",
                                reason)
        self.assertEqual(answered.status_code, 200, answered.text)
        self.assertEqual(answered.json()["answered_by"], HOLDER)
        reopened = holder.post(f"/api/console/cards/{card}/reopen",
                               json={"reason": "her contest was right: the "
                                               "lounge is the campus's own"})
        self.assertEqual(reopened.status_code, 200, reopened.text)
        out = self._beat()
        self.assertEqual(out["terminal"]["returned"], 1, out)
        status, texts, page = self._reads(receipt)
        told = (appeal.HELD + " " + appeal.ANSWERED.format(
            outcome=appeal.OUTCOME_WORDS["should_have_been"]) + " "
            + appeal.WHY_NOT["should_have_been"])
        self.assertEqual((status, texts),
                         (200, _page(_drafted(told), door.REENTERED_TRIAGE,
                                     private)))
        # ruling 263: never free text — the human's own words stay sealed
        self.assertNotIn("I reopened your report", page)

        # THE RECORD: who answered, when, and to which contest of which
        # decision — the ledger and the export, read by a signed-in seat.
        self._beat()
        ledger = holder.get(f"/api/console/cards/{card}/ledger")
        self.assertEqual(ledger.status_code, 200, ledger.text)
        story = [(e["literal"], e["actor_kind"], e["actor_ref"])
                 for e in ledger.json()["entries"]]
        wanted = [("report.received", "member", None),
                  ("report.dispositioned", "seat", DECIDER),
                  ("appeal.opened", "member", None),
                  ("appeal.routed", "machine", "appeal.route"),
                  ("appeal.answered", "seat", HOLDER),
                  ("card.reopened", "seat", HOLDER)]
        rest = story
        for act in wanted:
            self.assertIn(act, rest, f"the ledger lacks {act} in order: "
                                     f"{story}")
            rest = rest[rest.index(act) + 1:]
        when = {e["literal"]: e["recorded_at"]
                for e in ledger.json()["entries"]}
        self.assertLessEqual(when["appeal.opened"], when["appeal.answered"])
        exported = holder.get(f"/api/console/cards/{card}/export")
        self.assertEqual(exported.status_code, 200, exported.text)
        events = [e for e in exported.json()["events"] if e["card_id"] == card]
        [opened] = [e for e in events if e["literal"] == "appeal.opened"]
        [answer] = [e for e in events if e["literal"] == "appeal.answered"]
        [disposed] = [e for e in events
                      if e["literal"] == "report.dispositioned"]
        self.assertEqual(
            (opened["payload"]["appeal_id"], opened["payload"]["concerns"],
             opened["actor_ref"]),
            (mine["appeal_id"], {"kind": "report",
                                 "report_id": filed["report_id"]},
             f"reporter-of:{filed['report_id']}"))
        self.assertEqual(
            (answer["payload"]["appeal_id"], answer["payload"]["reason"],
             answer["payload"]["outcome"], answer["actor_type"],
             answer["actor_ref"]),
            (mine["appeal_id"], reason, "should_have_been", "human", HOLDER))
        self.assertLess(disposed["seq"], opened["seq"])
        self.assertLess(opened["seq"], answer["seq"])

    # ── step 4's unavailable seat ────────────────────────────────────────
    def test_2_a_HOLDER_who_never_looks_ESCALATES_PAGES_and_one_who_LEAVES_is_TAKEN_OVER(self):  # noqa: E501
        filed = self._files("The Loop Hall laundry door will not latch.")
        receipt, card = filed["receipt"], filed["card_id"]
        self._decides_not_campus(filed)
        self._contests(receipt, "The laundry is in Loop Hall, it is ours.")
        holder = self._seat(HOLDER)
        [mine] = self._her_appeal(holder, card)
        self.assertEqual(mine["held_by"], HOLDER)
        holder.post("/api/console/session/logout")
        _, before, _ = self._reads(receipt)

        # Nobody answers. Her clock runs out on the database's clock:
        # written directly (the sweep reads no passed-in clock).
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.appeal_clocks SET started_at = "
                        "started_at - interval '300 minutes' WHERE "
                        "tenant_id = %s AND appeal_id = %s",
                        (T1, mine["appeal_id"]))
            self.assertEqual(cur.rowcount, 1)
        carrier = Carrier()
        out = self._beat(carrier=carrier, window=AFTER_HOURS)
        self.assertGreaterEqual(out["appeal_clock"]["escalated"], 1, out)
        watcher = self._seat(CAMPUS_WIDE)
        stale = watcher.get("/api/console/stale").json()["tasks"]
        [row] = [t for t in stale if t.get("appeal_id") == mine["appeal_id"]]
        self.assertEqual((row["kind"], row["held_by"]),
                         ("appeal_unanswered", HOLDER))
        [page] = [p for p in watcher.get("/api/console/dispatch").json()
                  ["pages"] if p["subject_id"] == mine["appeal_id"]]
        self.assertEqual(page["subject_kind"], "appeal_unanswered")
        self.assertEqual([a["state"] for a in page["attempts"]], ["accepted"])
        reached = [ep for ep, body in carrier.sent
                   if f"(ref {page['page_id']})" in body]
        self.assertEqual(reached, [{DECIDER: EP_DECIDER, HOLDER: EP_HOLDER}
                                   [page["contact_ref"]]],
                         "the paged seat's pager did not receive the page")
        for _, body in carrier.sent:
            self.assertNotIn("laundry", body, "her words rode a page")
        _, after, _ = self._reads(receipt)
        self.assertEqual(after, before, "the escalation changed her page")

        # The holder LEAVES (written directly: no route retires a seat).
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.operators SET active = false WHERE "
                        "tenant_id = %s AND handle = %s", (T1, HOLDER))

        def back():
            with self.conn.cursor() as cur:
                cur.execute("UPDATE spine.operators SET active = true WHERE "
                            "tenant_id = %s AND handle = %s", (T1, HOLDER))
        self.addCleanup(back)
        _, texts, _ = self._reads(receipt)
        self.assertEqual(texts[2], _drafted(appeal.UNHELD),
                         "her page still says a named human holds it")
        [listed] = self._her_appeal(watcher, card)
        self.assertEqual((listed["held_by"],
                          listed["this_seat"]["may_take_over"]), (None, True))
        taken = watcher.post(
            f"/api/console/appeals/{mine['appeal_id']}/take-over",
            json={"reason": "ops-lead has left; I hold this contest now"})
        self.assertEqual(taken.status_code, 200, taken.text)
        _, texts, _ = self._reads(receipt)
        self.assertEqual(texts[2], _drafted(appeal.HELD))
        answered = self._answer(watcher, mine["appeal_id"],
                                "correctly_not_covered",
                                "The laundry room is the city's annex.")
        self.assertEqual(answered.status_code, 200, answered.text)
        _, texts, _ = self._reads(receipt)
        self.assertTrue(texts[2].startswith(appeal.HELD + " Answered: "),
                        texts)

    # ── step 7's failures that the product keeps ─────────────────────────
    def test_3_a_STRANGER_with_her_report_id_and_ANOTHER_campus_s_seat_get_NOTHING(self):  # noqa: E501
        from packages.spine.api import receipt_door as door
        filed = self._files("The Loop Hall north stair light flickers.")
        nowhere = self._browser().get("/r/" + "A" * 43)
        forged = door.token("00000000-0000-4000-8000-0000000000ff",
                            filed["report_id"])
        for guess in (filed["report_id"], filed["card_id"], forged):
            for r in (self._browser().get(f"/r/{guess}"),
                      self._browser().post(f"/r/{guess}",
                                           data={"why": "A stranger."}),
                      self._browser().post("/api/reports", json={
                          "content_text": "A stranger.",
                          "appeal": {"receipt": guess}})):
                self.assertEqual((r.status_code, r.content),
                                 (404, nowhere.content),
                                 "a stranger opened or contested her case")
        holder = self._seat(HOLDER)
        self.assertEqual(self._her_appeal(holder, filed["card_id"]), [],
                         "a stranger's contest was written")

        # her own contest, then a seat of ANOTHER campus
        self._contests(filed["receipt"], "The stair light is ours to fix.")
        [mine] = self._her_appeal(holder, filed["card_id"])
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, "
                        "'sweep-second-campus', 'Sweep Second College', "
                        "true) ON CONFLICT DO NOTHING", (T2,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T2,))
            cur.execute("INSERT INTO spine.operators (tenant_id, handle, "
                        "display_name, password_hash) VALUES (%s, %s, "
                        "'Sweep Two Desk', crypt(%s, gen_salt('bf'))) "
                        "ON CONFLICT DO NOTHING", (T2, T2_SEAT, PW))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        other = self._seat(T2_SEAT, tenant=T2)
        os.environ["SPINE_TENANT_ID"] = T2
        try:
            theirs = other.get("/api/console/appeals")
            tried = self._answer(other, mine["appeal_id"], "covered",
                                 "Fictional: not our campus.")
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        self.assertEqual(theirs.status_code, 200, theirs.text)
        self.assertNotIn(mine["appeal_id"], theirs.text)
        self.assertEqual(tried.status_code, 404, tried.text)
        self.assertNotIn(mine["appeal_id"], tried.text)
        # …and the other campus's token, carried to this campus, is no seat
        crossed = self._answer(other, mine["appeal_id"], "covered",
                               "Fictional: carried across campuses.")
        self.assertEqual(crossed.status_code, 401, crossed.text)
        [still] = self._her_appeal(holder, filed["card_id"])
        self.assertEqual(still["state"], "routed")

    def test_4_an_APPEAL_sent_TWICE_is_ONE_contest_and_one_with_NO_decision_yet_still_reaches_a_NAMED_human(self):  # noqa: E501
        from packages.spine.api import receipt_door as door
        filed = self._files("The Loop Hall kitchen tap will not stop.")
        receipt, card = filed["receipt"], filed["card_id"]
        # no decision yet: nothing has even read her report
        status, texts, _ = self._contests(receipt, "Nobody has come about "
                                                   "the tap.")
        self.assertEqual((status, texts[2]), (200, _drafted(appeal.HELD)))
        # the reply was lost; she presses again, and again
        for _ in range(2):
            status, again, _ = self._contests(receipt, "Nobody has come "
                                                       "about the tap.")
            self.assertEqual((status, again), (200, texts))
        holder = self._seat(HOLDER)
        mine = self._her_appeal(holder, card)
        self.assertEqual(len(mine), 1, "one contest became several")
        self.assertEqual(mine[0]["held_by"], DECIDER,
                         "with no decision, the on-call holds it")
        self.assertEqual(texts.count(_drafted(appeal.HELD)), 1)
        self.assertIn(_drafted(door.DRAFTS["received"]), texts)

    def test_5_her_RETURN_after_the_case_is_CLOSED_and_ANSWERED_still_opens_and_a_NEW_contest_goes_to_ANOTHER_human(self):  # noqa: E501
        from packages.spine.api import receipt_door as door
        filed = self._files("The Loop Hall music room window is broken.")
        receipt, card = filed["receipt"], filed["card_id"]
        self._decides_not_campus(filed)
        self._contests(receipt, "The music room is in Loop Hall.")
        holder = self._seat(HOLDER)
        [first] = self._her_appeal(holder, card)
        r = self._answer(holder, first["appeal_id"], "correctly_not_covered",
                         "The music room is leased to the city.")
        self.assertEqual(r.status_code, 200, r.text)
        status, texts, page = self._reads(receipt)
        self.assertEqual(status, 200)
        self.assertEqual(texts[3], door.SEATED["not_campus"])
        self.assertTrue(texts[2].startswith(appeal.HELD + " Answered: "))
        self.assertIn(">Say this is wrong</button>", page)
        status, texts, _ = self._contests(receipt, "It is not leased; I "
                                                   "checked with the hall.")
        self.assertEqual(status, 200)
        self.assertEqual(texts[2], _drafted(door.CONTEST_LIST),
                         "her two contests are not listed apart")
        watcher = self._seat(CAMPUS_WIDE)
        [second] = self._her_appeal(watcher, card)
        self.assertEqual(second["held_by"], CAMPUS_WIDE,
                         "the seat that answered her first contest holds "
                         "her second")

    # ── step 6: the receipt page's accessibility, read from its markup ───
    def test_6_her_RECEIPT_PAGE_names_every_control_and_keeps_a_KEYBOARD_order(self):  # noqa: E501
        filed = self._files("The Loop Hall reading lamp is broken.")
        for page in (self._reads(filed["receipt"])[2],
                     self._contests(filed["receipt"], "Nobody came.")[2],
                     self._contests(filed["receipt"], "Still nobody, the "
                                                      "lamp sparks.")[2]):
            m = _markup(page)
            self.assertEqual(m.lang, "en")
            tags = [t for t, _ in m.tags]
            self.assertEqual(tags.count("h1"), 1)
            [title] = [i for i, (t, _) in enumerate(m.tags) if t == "title"]
            self.assertEqual(m.text_of[title].strip(), "Report status")
            # every control has a name: the textarea by its label, the
            # button by its text; nothing is pulled out of the tab order
            [area] = [a for t, a in m.tags if t == "textarea"]
            labels = {a.get("for"): m.text_of.get(i, "")
                      for i, (t, a) in enumerate(m.tags) if t == "label"}
            self.assertEqual(labels.get(area["id"], "").strip(),
                             "What is wrong with how this was handled?")
            [button] = [i for i, (t, a) in enumerate(m.tags)
                        if t == "button"]
            self.assertEqual((m.tags[button][1].get("type"),
                              m.text_of[button].strip()),
                             ("submit", "Say this is wrong"))
            self.assertEqual([a for _, a in m.tags if "tabindex" in a], [])
            # the safety line comes before every control in reading order
            self.assertLess(page.index(html.escape(ride_back.SAFETY)),
                            page.index("<textarea"))
            # a list of contests is named by a label that exists
            for t, a in m.tags:
                if "aria-labelledby" in a:
                    self.assertIn(a["aria-labelledby"],
                                  {b.get("id") for _, b in m.tags})

    # ── THE BREAKS ───────────────────────────────────────────────────────
    @unittest.expectedFailure
    def test_BREAK_the_answer_she_reads_speaks_of_HER_contest_of_THAT_decision(self):  # noqa: E501
        """Her contest of a not-campus decision is answered on her page in
        words about a notice she was never owed.
        EXPECTED_FAILURE: #635, the answer to a contested handling is true of it: a contest of her report's disposition is answered in words about that decision; today every outcome a seat may give (0004's four) is shown to her as whether a notice reached her.
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        EXPECTED_FAILURE_PATH: packages/spine/api/console_api.py
        EXPECTED_FAILURE_PATH: packages/spine/api/receipt_door.py
        """
        filed = self._files("The Loop Hall bike shed light is out.")
        self._decides_not_campus(filed)
        self._contests(filed["receipt"], "The bike shed is Loop Hall's.")
        holder = self._seat(HOLDER)
        [mine] = self._her_appeal(holder, filed["card_id"])
        # the holder upholds the decision: the one answer that says so
        r = self._answer(holder, mine["appeal_id"], "correctly_not_covered",
                         "I checked the plan: the shed is the city's.")
        self.assertEqual(r.status_code, 200, r.text)
        _, texts, _ = self._reads(filed["receipt"])
        answer = texts[2]
        self.assertTrue(answer.startswith(appeal.HELD + " Answered: "))
        for word in ("notice", "covered"):
            self.assertNotIn(word, answer,
                             "the answer to her contest of THAT decision "
                             "speaks of a notice she was never owed")

    @unittest.expectedFailure
    def test_BREAK_her_contest_of_the_DECISION_is_never_answered_by_the_DECIDER(self):  # noqa: E501
        """She says something is wrong before anything is decided, and the
        on-call holds it. The on-call then decides against her report; her
        contest of that decision folds into the contest he holds, and he
        answers it.
        EXPECTED_FAILURE: #809, her contest that arrives after the holder's own act on her report is held and answered by a seat other than that holder; today it folds into the contest that seat holds (the 24-hour identity collapse) and the decider answers the contest of his own decision.
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        filed = self._files("The Loop Hall shower block has no hot water.")
        receipt, card = filed["receipt"], filed["card_id"]
        status, early, _ = self._contests(receipt, "Nobody has come about "
                                                   "the showers.")
        self.assertEqual((status, early[2]), (200, _drafted(appeal.HELD)))
        desk = self._decides_not_campus(filed, reason="The shower block "
                                                      "is the city pool's.")
        status, texts, _ = self._contests(receipt, "That decision is wrong: "
                                                   "the showers are in Loop "
                                                   "Hall.")
        self.assertEqual((status, texts[2]), (200, _drafted(appeal.HELD)))
        [held] = self._her_appeal(desk, card)
        answered = self._answer(desk, held["appeal_id"],
                                "correctly_not_covered",
                                "My decision stands: it is the city's pool.")
        self.assertEqual(answered.status_code, 403,
                         "the seat whose decision she contests answered her "
                         "contest of it")

    @unittest.expectedFailure
    def test_BREAK_her_SECOND_different_contest_REACHES_the_human_who_holds_it(self):  # noqa: E501
        """She contests, then comes back the same day with something new. Her
        second words fold into her first contest and are kept nowhere, while
        her page still says a named human holds what she said. Ruling 165
        classes the appeal rate as discernment on a bound that keeps her
        right to a named human's answer and logs every throttling; no ruling
        found covers dropping her words (`appeal.py`'s own note, door 5049's
        A7; the 24-hour window is registry seed #19).
        EXPECTED_FAILURE: no issue found, her second, different contest inside the 24-hour window reaches the named human who holds her contest (its words on the seat's own read, or a contest of its own); today it folds into the first and its words are kept nowhere.
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        filed = self._files("The Loop Hall loading dock gate is stuck open.")
        self._decides_not_campus(filed)
        first = "The loading dock is Loop Hall's own."
        second = ("The hall manager checked the plan with me: the dock "
                  "belongs to the hall.")
        status, texts, _ = self._contests(filed["receipt"], first)
        self.assertEqual((status, texts[2]), (200, _drafted(appeal.HELD)))
        status, again, _ = self._contests(filed["receipt"], second)
        self.assertEqual((status, again), (200, texts),
                         "her page changed when she said more")
        holder = self._seat(HOLDER)
        said = json.dumps(self._her_appeal(holder, filed["card_id"]))
        self.assertIn(json.dumps(first)[1:-1], said)
        self.assertIn(json.dumps(second)[1:-1], said,
                      "her second, different words reached nobody")

    @unittest.expectedFailure
    def test_BREAK_the_PAGE_about_her_unanswered_contest_reaches_a_seat_that_CAN_answer_it(self):  # noqa: E501
        """Nobody answers her contest; after hours the page lane pages the
        campus's on-call. Here the on-call is the decider she contests, who
        may neither answer it nor take it over.
        EXPECTED_FAILURE: #730, the page for her unanswered contest reaches a seat that may take it over or answer it, never only a seat she contests; today the appeal arm pages the campus's one on-call contact whoever it is, and (read, not driven) the backup is paged only if that page goes unacknowledged.
        EXPECTED_FAILURE_PATH: packages/spine/paging.py
        EXPECTED_FAILURE_PATH: packages/spine/page_delivery.py
        """
        filed = self._files("The Loop Hall games room door is off its "
                            "hinge.")
        self._decides_not_campus(filed)
        self._contests(filed["receipt"], "The games room is in Loop Hall.")
        holder = self._seat(HOLDER)
        [mine] = self._her_appeal(holder, filed["card_id"])
        with self.conn.cursor() as cur:   # her clock runs out (see test_2)
            cur.execute("UPDATE spine.appeal_clocks SET started_at = "
                        "started_at - interval '300 minutes' WHERE "
                        "tenant_id = %s AND appeal_id = %s",
                        (T1, mine["appeal_id"]))
        self._beat(carrier=Carrier(), window=AFTER_HOURS)
        [page] = [p for p in holder.get("/api/console/dispatch").json()
                  ["pages"] if p["subject_id"] == mine["appeal_id"]]
        paged = self._seat(page["contact_ref"])
        [seen] = self._her_appeal(paged, filed["card_id"])
        self.assertTrue(seen["this_seat"]["may_answer"]
                        or seen["this_seat"]["may_take_over"],
                        "the one human paged about her unanswered contest "
                        "may neither answer it nor take it over")

    @unittest.expectedFailure
    def test_BREAK_a_SIGNED_OUT_seat_s_COPIED_token_cannot_answer_her(self):
        """A seat signs out; the token copied from its browser still acts.
        Pull request 1039, in review, is #602's cure: when it lands, its
        maker removes this mark whole, the decorator with its documented
        lines, in that same change.
        EXPECTED_FAILURE: #602, signing out revokes the session on the server (the T1 seam `session.logout` names, pinned open by journey 2's J-2.interrupted leg); today a copied token acts for up to twelve hours after sign-out.
        EXPECTED_FAILURE_PATH: packages/spine/api/session.py
        """
        from packages.spine.api import session
        filed = self._files("The Loop Hall porch step is cracked.")
        self._decides_not_campus(filed)
        self._contests(filed["receipt"], "The porch is Loop Hall's own.")
        holder = self._seat(HOLDER)
        [mine] = self._her_appeal(holder, filed["card_id"])
        copied = holder.cookies.get(session.SESSION_COOKIE)
        self.assertTrue(copied, "fixture: the seat holds no session")
        out = holder.post("/api/console/session/logout")
        self.assertEqual(out.json(), {"signed_out": True})
        elsewhere = self._browser()
        r = elsewhere.post(
            f"/api/console/appeals/{mine['appeal_id']}/answer",
            json={"outcome": "correctly_not_covered",
                  "reason": "Answered with a token copied after sign-out."},
            headers={"Cookie": f"{session.SESSION_COOKIE}={copied}"})
        self.assertEqual(r.status_code, 401,
                         "a signed-out seat's copied token answered her "
                         "appeal in that seat's name")

    @unittest.expectedFailure
    def test_BREAK_her_RETRY_after_a_LOST_reply_files_ONE_case(self):
        """The reply to her report is lost; she sends it again from the same
        page. The desk now holds two cases, and the receipt she holds opens
        only the second: a decision on the first never reaches her.
        EXPECTED_FAILURE: #1045, the report door recognises a retried submission (an idempotency key the report page sends, or the server's own) and answers it with the first case's receipt; today each retry is a new card (journey 1's leg 4 names MB-2's code door as the later cure for a lost link; §7: idempotence as a class is not established).
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/intake/damper.py
        EXPECTED_FAILURE_PATH: web/src/ReportPage.tsx
        """
        words = "The Loop Hall boiler room door is jammed shut."
        page = self._browser()
        lost = self._files(words, page)     # the server committed; she
        del lost                            # never saw this reply
        kept = self._files(words, page)
        desk = self._seat(DECIDER)
        rows = [row for row in desk.get("/api/console/queue").json()["rows"]
                if row["content_text"] == words]
        self.assertEqual(len(rows), 1,
                         "one report, retried after a lost reply, is two "
                         "cases on the desk")
        self.assertEqual(rows[0]["report_id"], kept["report_id"])


class SmsDoor(_Trace):
    """The SMS door: the same member's journey by text. Step 1 and the
    decision are kept; her return and her contest are not. (A carrier that
    delivers one message twice is #486's, marked in `test_completion_walk`;
    her own second text with the same words is, by #486's design, a report
    of its own, so it is not marked here.)"""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls._open_campus()

    def _filed_by_text(self, words):
        reply = self._texts(TAM, words)
        desk = self._seat(DECIDER)
        rows = [row for row in desk.get("/api/console/queue").json()["rows"]
                if row["content_text"] == words]
        return reply, rows, desk

    def test_1_she_TEXTS_is_RECEIVED_and_a_named_human_DECIDES_it(self):
        reply, [row], desk = self._filed_by_text(
            "The Loop Hall study room heater is broken.")
        self.assertEqual(reply["disposition"], "admitted")
        self.assertTrue(reply["reply"].startswith("Your report was "
                                                  "received."), reply)
        self.assertIn("911", reply["reply"])
        self.assertEqual(row["source_channel"], "member_sms")
        self._beat()
        decided = desk.post(f"/api/console/cards/{row['card_id']}/not-campus",
                            json={"reason": "The study room is the city "
                                            "library's."})
        self.assertEqual(decided.status_code, 200, decided.text)
        self._beat()
        ledger = desk.get(f"/api/console/cards/{row['card_id']}/ledger")
        self.assertEqual(ledger.status_code, 200, ledger.text)
        self.assertIn(("report.dispositioned", DECIDER),
                      [(e["literal"], e["actor_ref"])
                       for e in ledger.json()["entries"]])

    @unittest.expectedFailure
    def test_BREAK_her_RETURN_by_text_FINDS_her_case_and_its_decision(self):
        """She returns with what she was given: the reply on her phone. It
        carries nothing that opens her case, nothing is texted to her when
        it is decided, and her question by text files a second report.
        EXPECTED_FAILURE: #1046, the texted receipt carries a way back to her case (a receipt link, or a reply keyword the door answers with her case's state); today the SMS reply holds no link and a texted question is filed as a new report.
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/api/receipt_door.py
        """
        from packages.spine.api import receipt_door as door
        words = "The Loop Hall bathroom fan is broken."
        carrier = Carrier()
        reply, [row], desk = self._filed_by_text(words)
        self._beat(carrier=carrier)
        decided = desk.post(f"/api/console/cards/{row['card_id']}/not-campus",
                            json={"reason": "That bathroom is the city's."})
        self.assertEqual(decided.status_code, 200, decided.text)
        self._beat(carrier=carrier)
        later = self._texts(TAM, "What happened to my report about the "
                                 "bathroom fan?")
        mine = [t for ep, t in carrier.sent if ep == TAM]
        found = [t for t in (reply["reply"], later["reply"], *mine)
                 if door.SEATED["not_campus"] in t or "/r/" in t]
        self.assertTrue(found, "nothing she holds or was sent opens her case "
                               "or tells her its decision")

    @unittest.expectedFailure
    def test_BREAK_her_CONTEST_by_text_REACHES_a_named_human(self):
        """She says by text that the decision is wrong. The SMS door has no
        contest: her words become a new report, and no named human holds a
        contest of her case.
        EXPECTED_FAILURE: #1046, the SMS door files a contest anchored on her texted report (appeal.py: "Not built: the SMS door"), routed to a named human she does not contest; today a texted contest is filed as a new report.
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: packages/spine/appeal.py
        """
        reply, [row], desk = self._filed_by_text(
            "The Loop Hall courtyard lamp is out.")
        self._beat()
        decided = desk.post(f"/api/console/cards/{row['card_id']}/not-campus",
                            json={"reason": "The courtyard is the city's."})
        self.assertEqual(decided.status_code, 200, decided.text)
        contested = self._texts(TAM, "That decision is wrong. The courtyard "
                                     "is inside Loop Hall.")
        self.assertEqual(contested["disposition"], "admitted")
        holder = self._seat(HOLDER)
        self.assertEqual(len(self._her_appeal(holder, row["card_id"])), 1,
                         "her texted contest reached no named human")


if __name__ == "__main__":
    unittest.main()
