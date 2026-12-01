"""The attack on issue 1063, round one: an emergency typed into the appeal
form of a closed case reaches a human, exactly as an emergency report does
(delegated decision DD-009). The reviewer's own module; the maker's is
`test_emergency_contest_on_a_closed_card`.

TWO FINDINGS, each OPEN, each a documented expected failure:
  A-1  the web report page's own contest form (`POST /api/reports` with her
       receipt, `web/src/ReportPage.tsx`'s `contestIt`) on a closed card:
       her emergency card is born held, but the page confirms its render on
       her CLOSED report (refused 409) and the reply hands it nothing to
       confirm the emergency card with, so the card is never sealed and the
       on-call is paged only once pass 1c's unrendered clock has run
       (`UNRENDERED_MINUTES`), never at the next beats as an emergency
       report's page is. OPEN: on main nobody was paged at all.
  A-2  the seal's own database fails on the emergency card: the door's
       warning names her CLOSED card, not the card whose seal failed. OPEN:
       the line is the one main wrote, and pass 1c still pages.

WITNESSES of this review's breaks that the maker's module let survive (each
passes on the head and fails under the break it names):
  W-1  a sealed live hold (`contact_attempted`) births no second card for a
       different emergency [break M1: `_HELD_NOW` without it]
  W-2  a refused seal on HER OWN released card is said at ERROR [M2: said
       only where a card was born]
  W-3  an open card's hit appeal is served `emergency` true [M3: the
       indicator read from `concerns.emergency`, not the sealed hit]
  W-4  her retry after the seal's fault seals the emergency card [M4: a
       folded repeat sealed on her closed report]
  W-5  a close of her card in flight is waited for, and her emergency is
       born [M8: the card's row read without its lock]
  W-6  a contest queued past the web cap is born at the drain with her
       received moment [M9: the birth's own moment]
  W-7  the emergency card carries her report's tier [M10: a claimed tier]
  W-8  among her flagged appeals the older is listed first [M11: newest]

Entries are public: the roster route; her report through `POST /api/reports`;
the worker's beat with the database's clock passed in; a seat's console
routes (not-campus, the recorded attempt, the confirmation); her contest
through the report page's JSON door or her receipt page; the intake worker's
drain; then the receiving side: the queue, the appeals read, the card's
emergency-handoff read, the page in the fake carrier's ledger. A state is
held by a row, a lock held open, or a fault injected on the seal's own
connection, never by the machine's speed; each row write says FIXTURE.
Fictional campuses, seats, numbers and addresses only.
"""
import os
import pathlib
import shutil
import sys
import tempfile
import threading
import time
import unittest
import uuid
from contextlib import contextmanager
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import content_key  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

SEAT = "dean-rivera"    # 0092's fictional seeded seat: closes cards
ONCALL = "ops-lead"     # 0092's fictional seeded seat: the on-call
EP_ONCALL = "+12015550163"
PW = "meridian-sandbox"
#: how long a thread or a lock wait is waited for: a failure, never a pass
BOUND = 60


def _alarm(tag, kind="wall"):
    words = {
        "wall": f"The wall in the fictional {tag} hall just collapsed and "
                "someone is trapped and bleeding, call 911.",
        "fire": f"There is now a fire and a gas leak beside the fictional "
                f"{tag} bench, someone collapsed.",
    }[kind]
    if not tripwire_hit(words):
        raise AssertionError("fixture: the alarm missed the wire")
    return words


def _run(fn):
    """`fn` in its own thread; returns (thread, box)."""
    box = {}

    def body():
        try:
            box["result"] = fn()
        except BaseException as exc:  # noqa: BLE001 — reported by the test
            box["error"] = exc
    thread = threading.Thread(target=body, daemon=True)
    thread.start()
    return thread, box


class EmergencyContestAttackR1(unittest.TestCase):
    """One class database, one fictional campus with its on-call roster
    named through the roster route."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.client = cls._new_client()
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-1063-attack-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        cls.signer = (
            worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})[0],)
        cls.client.post("/api/console/session/login",
                        json={"handle": SEAT, "password": PW})
        roster = cls.client.put("/api/console/oncall/roster", json={
            "primary_ref": ONCALL, "primary_endpoint": EP_ONCALL})
        cls.client.cookies.clear()
        if roster.status_code != 200:
            raise AssertionError(f"fixture: the roster route: {roster.text}")

    @staticmethod
    def _new_client():
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        return TestClient(app)

    def setUp(self):
        self.client.cookies.clear()
        # this module measures the emergency pipeline, not the web cap
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        self.wires = []

    # ── reads ────────────────────────────────────────────────────────────
    def _rows(self, sql, *params):
        return self.conn.execute(sql, params).fetchall()

    def _card(self, card_id):
        return tuple(self._rows("SELECT overlay, base FROM spine.cards WHERE "
                                "tenant_id = %s AND card_id = %s",
                                db_util.TENANT, card_id)[0])

    def _seat(self, method, path, body=None, handle=SEAT):
        signed = self.client.post("/api/console/session/login",
                                  json={"handle": handle, "password": PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        try:
            if method == "GET":
                got = self.client.get(path)
                self.assertEqual(got.status_code, 200, got.text)
                return got.json()
            return self.client.post(path, json=body)
        finally:
            self.client.cookies.clear()

    def _queue_cards(self, words):
        page = self._seat("GET", "/api/console/queue")
        self.assertFalse(page.get("truncated"), "fixture: the queue was cut")
        return [r["card_id"] for r in page["rows"]
                if r.get("content_text") == words]

    def _her_appeals(self, report_id):
        return [a for a in self._seat("GET", "/api/console/appeals",
                                      handle=ONCALL)["appeals"]
                if a["concerns"].get("report_id") == report_id]

    def _pages(self, card_id):
        return [r[0] for r in self._rows(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, card_id)]

    def _sent(self, page_id):
        """What the fake carrier recorded for this page, over every beat."""
        from packages.spine import page_delivery
        body = page_delivery.PAGE_BODY.format(page_id=page_id)
        return [endpoint for wire in self.wires
                for endpoint, sent, _ in wire.sent if sent == body]

    def _received(self, card_id):
        """The emergency card's sealed `report.received` payload."""
        [(payload,)] = self._rows(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            db_util.TENANT, card_id)
        return payload

    # ── acts ─────────────────────────────────────────────────────────────
    def _beat(self):
        """One beat, its clock the database's own, read and passed in."""
        from packages.spine import worker
        from packages.spine.tests import test_page_delivery as pd
        [(now,)] = self._rows("SELECT clock_timestamp()")
        wire = pd.FakeWire()
        self.wires.append(wire)
        out = worker.beat(self.conn, tenant_id=db_util.TENANT, adapter=wire,
                          sign=self.signer[0], now=now,
                          claimant="fictional-1063-attack")
        self.assertEqual(out["errors"], {}, out)

    def _report(self):
        """Her calm report through the report door: an open card."""
        tag = uuid.uuid4().hex[:12]
        filed = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": f"Cracked plaster near the fictional {tag} hall "
                            "stairs."})
        self.assertEqual(filed.status_code, 200, filed.text)
        report = filed.json()
        self.assertEqual(report["disposition"], "admitted")
        return report, tag

    def _closed_report(self):
        """Her report, then a seat closes its card as not the campus's,
        through the console's route."""
        report, tag = self._report()
        closed = self._seat("POST",
                            f"/api/console/cards/{report['card_id']}/"
                            "not-campus",
                            {"reason": "Fictional: not this campus."})
        self.assertEqual(closed.status_code, 200, closed.text)
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "closed_not_campus"))
        return report, tag

    def _contest(self, receipt, words, client=None):
        """Her receipt page's form: `POST /r/{receipt}`, url-encoded."""
        return (client or self.client).post(f"/r/{receipt}",
                                            data={"why": words})

    def _told_911(self, response):
        from packages.spine.api import receipt_door
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.text,
                         receipt_door.deflection_page(queued=False),
                         "her page is not the seated 911 direction")

    def _burst_live(self, report_id, words):
        """Her receipt's content key for these words is inside its burst:
        held by its own row (FIXTURE), never by the machine's speed."""
        held = self._rows(
            "UPDATE intake_meta.content_keys SET expires_at = now() + "
            "interval '1 hour' WHERE tenant_id = %s AND source_channel = %s "
            "AND content_key = %s RETURNING seen_count",
            db_util.TENANT, f"appeal:{report_id}", content_key(words))
        self.assertEqual(len(held), 1, "fixture: no content key to hold")

    def _release(self, card_id):
        """A named human's recorded attempt where the card is still
        `engaged`, then the confirmation: the hold is released. The card's
        age is the clock ruling 246's act reads (FIXTURE, a row write)."""
        self._rows("UPDATE spine.cards SET created_at = now() - interval "
                   "'3 minutes' WHERE tenant_id = %s AND card_id = %s "
                   "RETURNING card_id", db_util.TENANT, card_id)
        if self._card(card_id)[0] == "engaged":
            tried = self._seat(
                "POST", f"/api/console/cards/{card_id}/contact-attempted",
                {"reason": "Fictional: the seat called the member."})
            self.assertEqual(tried.status_code, 200, tried.text)
        confirmed = self._seat(
            "POST", f"/api/console/cards/{card_id}/handoff-confirmed",
            {"reason": "Fictional: the member reached the emergency line."})
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual(self._card(card_id)[0], "handoff_confirmed")

    @contextmanager
    def _seal_connection_fails(self):
        """The receipt door's second connection, the seal's own, fails:
        where main's own witness injects it (`test_appeals.test_a_FAULT_
        before_the_SEAL_still_answers_the_DEFLECTION`)."""
        from packages.spine.api import app as api
        real, calls = api._conn, []

        @contextmanager
        def second_fails():
            calls.append(1)
            if len(calls) == 2:
                raise psycopg.OperationalError(
                    "the seal's connection dropped (fictional)")
            with real() as conn:
                yield conn
        with mock.patch.object(api, "_conn", second_fails):
            yield calls

    def _paged_once(self, born):
        """One handoff episode on her emergency card, naming one page, which
        the fake carrier carried once, to the on-call's endpoint."""
        episode = self._seat(
            "GET", f"/api/console/cards/{born}/emergency-handoff"
        ).get("episode") or {}
        pages = self._pages(born)
        self.assertIsNotNone(episode.get("episode_id"),
                             "no emergency handoff opened on her card")
        self.assertEqual(len(pages), 1, "the on-call was not paged once")
        self.assertEqual(self._sent(pages[0]), [EP_ONCALL],
                         "the fake carrier did not carry her page once")

    # ── A-1 ──────────────────────────────────────────────────────────────
    @unittest.expectedFailure
    def test_A1_the_report_pages_own_contest_form_pages_at_the_next_beats(self):
        """EXPECTED_FAILURE: An emergency typed into the web report page's own contest form (POST /api/reports with her receipt) on a closed card is born held but never sealed: the reply names nothing that confirms the emergency card (no emergency_report), so her page confirms the render on her closed report (refused 409) and the on-call is paged only after pass 1c's unrendered clock (triage/release.py UNRENDERED_MINUTES), never at the next beats. Waits for the JSON contest door's reply to name the born emergency (emergency_report: exactly its report id and a render token for that report), which her page confirms through POST /api/reports/{id}/deflection-rendered (ruling 160: never sealed on the server's own answer).
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py
        EXPECTED_FAILURE_PATH: web/src/ReportPage.tsx

        OPEN (A-1): nobody is worse off than before pull request 1088, when
        nobody was paged at all; the receipt page's form (`POST /r/{receipt}`)
        pages at the next beats. Her report is closed while her report page
        is still open; she uses its "this is wrong" form (`contestIt`), which
        posts JSON with her receipt. After the contest her page holds her
        closed report's id and render token, and what the reply names. On
        main the reply names no born emergency, so her page confirms the
        render on her closed report, the door refuses it (409: no live
        deflection on her closed card), the born card stays unsealed, and
        it is paged only once pass 1c's unrendered clock has run. Here the
        page confirms as `Deflection` will under the decided cure: with the
        reply's `emergency_report` (the born emergency's report id and a
        render token for that report), through the existing door, never on
        her closed report. An emergency REPORT on that page is confirmed
        the same way and is paged at the next beats; so must hers be.
        """
        report, tag = self._closed_report()
        words = _alarm(tag)
        reply = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": report["receipt"]}})
        self.assertEqual(reply.status_code, 200, reply.text)
        self.assertIs(reply.json()["emergency_redirect"], True)
        # what the reply hands her page for the emergency her contest was
        # born on: exactly its report id and a render token for THAT report
        pair = reply.json().get("emergency_report")
        self.assertIsInstance(pair, dict, "the reply names no born emergency "
                                          "for her page to confirm")
        self.assertEqual(sorted(pair), ["render_token", "report_id"])
        [born] = self._queue_cards(words)
        [(born_report,)] = self._rows(
            "SELECT report_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, born)
        self.assertEqual(pair["report_id"], born_report,
                         "the reply's pair names another report than the "
                         "emergency card's")
        # the report page's render confirmation (`confirmRender`), as
        # `Deflection` will send it: the born pair, never her closed report;
        # the page counts it confirmed only on a 200 that says `sealed`
        confirmed = self.client.post(
            f"/api/reports/{pair['report_id']}/deflection-rendered",
            json={"render_token": pair["render_token"]})
        self.assertEqual((confirmed.status_code,
                          confirmed.json().get("sealed")), (200, True),
                         confirmed.text)
        self._beat()
        self._beat()
        self._paged_once(born)

    # ── A-2 ──────────────────────────────────────────────────────────────
    @unittest.expectedFailure
    def test_A2_a_seal_fault_names_the_card_whose_seal_failed(self):
        """EXPECTED_FAILURE: When the seal's own database fails on the emergency card her contest of a closed card was born on, the receipt door's warning names her closed card (st.card_id), not the emergency card whose seal failed. Waits for that warning to name the card the seal was asked of.
        EXPECTED_FAILURE_PATH: packages/spine/api/app.py

        OPEN (A-2): the line is the one main wrote for this state, and the
        unsealed emergency card is still paged by pass 1c.
        """
        report, tag = self._closed_report()
        words = _alarm(tag)
        with self._seal_connection_fails() as calls, self.assertLogs(
                "packages.spine.api.app", level="WARNING") as said:
            self._told_911(self._contest(report["receipt"], words))
        self.assertEqual(len(calls), 2, "fixture: the seal was not tried")
        [born] = self._queue_cards(words)
        self.assertEqual(self._card(born), ("engaged", "received"))
        [line] = said.output
        self.assertIn(born, line, "the warning names another card than the "
                                  "one whose seal failed")

    # ── witnesses of the surviving breaks ────────────────────────────────
    def test_W1_a_sealed_live_hold_births_no_second_card(self):
        """M1 survived: `_HELD_NOW` without `contact_attempted`. Her first
        alarm held her open card and its render sealed it
        (`contact_attempted`, a live hold on its way to a human); her second
        contest names a different emergency. No card is born beside the
        live hold, nothing new is paged, and her card is still held."""
        report, tag = self._report()
        self._told_911(self._contest(report["receipt"], _alarm(tag)))
        self.assertEqual(self._card(report["card_id"]),
                         ("contact_attempted", "received"))
        other = _alarm(tag, "fire")
        self._told_911(self._contest(report["receipt"], other))
        self.assertEqual(self._queue_cards(other), [],
                         "a second card was born beside a live hold")
        self.assertEqual(self._card(report["card_id"]),
                         ("contact_attempted", "received"))

    def test_W2_a_refused_seal_on_her_own_card_is_said_at_error(self):
        """M2 survived: a refused seal said only where a card was born. Her
        first alarm held her open card; a seat recorded the attempt and
        confirmed the handoff; she sends the same words inside the burst.
        The repeat folds into her appeal (no card is born), the seal on her
        released card is refused, and the door says so at ERROR, naming
        her card and 409, never her words or her receipt."""
        report, tag = self._report()
        words = _alarm(tag)
        self._told_911(self._contest(report["receipt"], words))
        self._release(report["card_id"])
        self._burst_live(report["report_id"], words)
        with self.assertLogs("packages.spine.api.app", "ERROR") as said:
            self._told_911(self._contest(report["receipt"], words))
        [line] = said.output
        self.assertIn(report["card_id"], line)
        self.assertIn("409", line)
        self.assertNotIn(words, line)
        self.assertNotIn(report["receipt"], line)
        self.assertEqual(self._queue_cards(words), [])

    def test_W3_an_open_cards_hit_appeal_is_served_flagged(self):
        """M3 survived: the indicator read from her appeal naming a born
        card. Her alarm on an open card holds her own card and births none;
        her appeal's own `appeal.opened` sealed a true hit, so the appeals
        read serves it `emergency` true."""
        report, tag = self._report()
        self._told_911(self._contest(report["receipt"], _alarm(tag)))
        [appeal] = self._her_appeals(report["report_id"])
        self.assertNotIn("emergency", appeal["concerns"])
        self.assertIs(appeal["emergency"], True,
                      "a sealed hit is served unflagged")

    def test_W4_her_retry_after_a_seal_fault_seals_the_emergency_card(self):
        """M4 survived: a folded repeat sealed on her closed report. The
        seal's own connection fails on her first post, so her emergency card
        is born but stays `engaged`, unsealed; she posts the same words
        again (a retry after a reply she did not trust). The repeat folds
        into her appeal and the seal lands on the emergency card."""
        report, tag = self._closed_report()
        words = _alarm(tag)
        with self._seal_connection_fails() as calls, self.assertLogs(
                "packages.spine.api.app", level="WARNING"):
            self._told_911(self._contest(report["receipt"], words))
        self.assertEqual(len(calls), 2, "fixture: the seal was not tried")
        [born] = self._queue_cards(words)
        self.assertEqual(self._card(born), ("engaged", "received"))
        self._burst_live(report["report_id"], words)
        self._told_911(self._contest(report["receipt"], words))
        self.assertEqual(self._queue_cards(words), [born])
        self.assertEqual(len(self._her_appeals(report["report_id"])), 1)
        self.assertEqual(self._card(born), ("contact_attempted", "received"),
                         "her retry did not seal the emergency card")

    def test_W5_a_close_in_flight_is_waited_for_and_her_emergency_is_born(self):
        """M8 survived: her card's row read without its lock. A close of her
        open card is in flight: another session holds its row and has
        written `closed_not_campus` (FIXTURE: the close's own row write,
        held open by construction). Her emergency contest arrives and waits
        for it; the close commits; her emergency is then born on its own
        card and her closed card is unchanged. Unlocked, her contest reads
        the open card, its hold waits behind the close and then engages
        nothing: no card, no page."""
        report, tag = self._report()
        words = _alarm(tag)
        closer = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(closer.close)
        closer.execute("SELECT set_config('app.tenant_id', %s, false)",
                       (db_util.TENANT,))
        hers = self._new_client()
        self.addCleanup(hers.close)
        with closer.transaction():
            closer.execute(
                "SELECT 1 FROM spine.cards WHERE tenant_id = %s AND "
                "card_id = %s FOR NO KEY UPDATE",
                (db_util.TENANT, report["card_id"]))
            closer.execute(
                "UPDATE spine.cards SET base = 'closed_not_campus' WHERE "
                "tenant_id = %s AND card_id = %s",
                (db_util.TENANT, report["card_id"]))
            thread, box = _run(
                lambda: self._contest(report["receipt"], words, hers))
            deadline = time.monotonic() + BOUND
            while not self._rows(
                    "SELECT 1 FROM pg_stat_activity WHERE wait_event_type = "
                    "'Lock' AND pid <> pg_backend_pid() AND datname = "
                    "current_database()"):
                if not thread.is_alive() or time.monotonic() > deadline:
                    break
                time.sleep(0.05)
            waited = thread.is_alive()
        thread.join(BOUND)
        self.assertFalse(thread.is_alive(), "fixture: her contest hung")
        if "error" in box:
            raise box["error"]
        self.assertTrue(waited, "fixture: her contest did not wait")
        self._told_911(box["result"])
        self.assertEqual(len(self._queue_cards(words)), 1,
                         "her emergency, sent while her card was closing, "
                         "is on no operator's queue")
        self.assertEqual(self._card(report["card_id"]),
                         ("none", "closed_not_campus"))

    def test_W6_a_queued_contest_is_born_with_her_received_moment(self):
        """M9 survived: the emergency card's provenance drops hers. Past the
        web door's cap her contest is queued (she reads that it waits in
        line); the intake worker's drain opens it and births her emergency
        card, whose sealed provenance keeps the moment the door received
        her (door F5's law, as her appeal's own `appeal.opened` keeps it),
        never the drain's."""
        from packages.spine.api import receipt_door
        from packages.spine.intake import worker as intake_worker
        report, tag = self._closed_report()
        words = _alarm(tag)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            told = self._contest(report["receipt"], words)
        self.assertEqual((told.status_code, told.text),
                         (200, receipt_door.deflection_page(queued=True)))
        intake_worker.drain_tick(self.conn, tenant_id=db_util.TENANT)
        [born] = self._queue_cards(words)
        [(opened,)] = self._rows(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'appeal.opened'",
            db_util.TENANT, report["card_id"])
        self.assertEqual(self._received(born)["provenance"]["time"],
                         opened["provenance"]["time"],
                         "her emergency card is dated by the drain")

    def test_W7_the_emergency_card_carries_her_reports_tier(self):
        """M10 survived: the emergency card claims a tier. It is filed with
        the tier her own report was witnessed at, in its row and on its
        sealed `report.received`."""
        report, tag = self._closed_report()
        words = _alarm(tag)
        self._told_911(self._contest(report["receipt"], words))
        [born] = self._queue_cards(words)
        [(hers,)] = self._rows(
            "SELECT verification_tier FROM spine.reports WHERE tenant_id = %s "
            "AND report_id = %s", db_util.TENANT, report["report_id"])
        [(its,)] = self._rows(
            "SELECT verification_tier FROM spine.reports WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, born)
        self.assertEqual((its, self._received(born)["tier"]), (hers, hers))

    def test_W8_her_older_flagged_appeal_is_listed_first(self):
        """M11 survived: inside the recorded-hit group the newest led. Two
        different emergencies of hers on her closed card: each its own
        appeal and card, both flagged; the appeals read lists them by time,
        the older first, as it lists every group."""
        report, tag = self._closed_report()
        first, second = _alarm(tag), _alarm(tag, "fire")
        self._told_911(self._contest(report["receipt"], first))
        self._told_911(self._contest(report["receipt"], second))
        listed = self._her_appeals(report["report_id"])
        self.assertEqual([(a["concerns"]["description"], a["emergency"])
                          for a in listed],
                         [(first, True), (second, True)])


if __name__ == "__main__":
    unittest.main()
