"""Issue 1063: an emergency typed into the appeal form of a closed case
reaches a human, exactly as an emergency report does (delegated decision
DD-009, recorded on the issue).

A member returns to her receipt for a case that is already closed and uses
"Say this is wrong" to write that there is now an emergency. Before this
change she was shown the 911 direction and nothing else happened: no
emergency card, no sealed deflection, no handoff, no page, nothing on the
operator's queue, and her appeal sat unflagged below earlier calm ones.

THE WAYS IT CAN FAIL, each held below (the test that holds it in brackets):
  F-1  an emergency contest on a card in a terminal state (closed not the
       campus's, closed unverified, resolved, merged) births no emergency
       card: nothing on `GET /api/console/queue` carries her words [T1, T2]
  F-2  the deflection she was shown is not sealed on that card [T1, T2]
  F-3  no emergency handoff episode opens and nobody on call is paged, or
       the on-call is paged more than once for it [T1, T2, T4]
  F-4  her appeal is unflagged on `GET /api/console/appeals`, or sorts below
       an earlier calm appeal [T1, T3]
  F-5  the 24-hour fold swallows an emergency that follows a calm contest
       on the same closed card [T3]
  F-6  a double post of the same emergency words is two emergency cards and
       two pages (a storm), or a different emergency is folded away [T4]
  F-7  the closed card is rewritten (its overlay or base moves) [T1, T2]
  F-8  her page changes: the 911 direction is not byte for byte the seated
       one [T1, T2]
  F-9  the emergency card and her appeal are not linked both ways, so the
       human who answers cannot see where it came from [T1]
  F-10 a refusal of the seal at the receipt door passes silently [T6]
  F-11 another campus's seat sees her emergency, her appeal or its handoff
       [T5]
  F-12 an emergency contest on an OPEN card that can be held behaves other
       than on main (a second card is born beside the held one), or a
       card already under a live hold gets a second card [T7, T8]
  F-13 an emergency on an open card whose hold already ran (released) is
       dropped silently, as a closed card's was [T2]
  F-14 flagging her appeal first unseats a live hold from the head of the
       appeals read (main's rule: a live hold leads, always) [T9]

Entries are public, as the issue's reproduction drives them: the on-call
roster through its route; her report through `POST /api/reports`; the
worker's beat with a clock passed in (the database's own clock, read and
handed to it); a signed-in seat closes the card through the console route;
her emergency contest through `POST /r/{receipt}`; then the receiving side:
the page in the fake carrier's ledger, `GET /api/console/cards/{id}/
emergency-handoff`, `GET /api/console/emergency-handoffs` (the open list),
`GET /api/console/queue`, `GET /api/console/appeals`,
`GET /api/console/cards/{id}/ledger`. Where no route reaches a terminal
(`resolved`, `closed_unverified`, `merged`), a row write builds it and says
FIXTURE (the tuple 0003's CHECKs ask of it, `test_repeat_alarm_holds`'s
`_close`). Fictional campuses, seats and numbers only.
"""
import json
import os
import pathlib
import shutil
import sys
import tempfile
import threading
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import content_key  # noqa: E402
from packages.spine.intake.tripwire import (  # noqa: E402
    TRIPWIRE_VERSION, tripwire_hit)
from packages.spine.tests import db_util  # noqa: E402

SEAT = "dean-rivera"   # 0092's fictional seeded seat: closes cards
ONCALL = "ops-lead"    # 0092's fictional seeded seat: the campus's on-call
EP_ONCALL = "+12015550163"
PW = "meridian-sandbox"
#: another fictional campus, claimed nowhere else in this module
OTHER = "00000000-0000-4000-8000-000000010630"
OTHER_SEAT = "other-desk-1063"
LIVE = ("engaged", "contact_attempted")
BOUND = 60


class _Pause:
    """An injected wait on a function's first call: passes all positional
    and keyword arguments through once released."""

    def __init__(self, real):
        self.real = real
        self.entered = threading.Event()
        self.go = threading.Event()
        self.calls = 0

    def __call__(self, *args, **kwargs):
        self.calls += 1
        if self.calls == 1:
            self.entered.set()
            if not self.go.wait(BOUND):
                raise AssertionError("fixture: the pause was never released")
        return self.real(*args, **kwargs)


def _run(fn):
    box = {}

    def body():
        try:
            box["result"] = fn()
        except BaseException as exc:  # noqa: BLE001 — reported by the test
            box["error"] = exc
    thread = threading.Thread(target=body, daemon=True)
    thread.start()
    return thread, box


def _result(case, thread, box):
    thread.join(BOUND)
    case.assertFalse(thread.is_alive(), "fixture: a thread did not finish")
    if "error" in box:
        raise box["error"]
    return box["result"]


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


def _calm(tag):
    words = f"Actually that bench is inside the fictional {tag} courtyard."
    if tripwire_hit(words):
        raise AssertionError("fixture: the calm words hit the wire")
    return words


def _client():
    from fastapi.testclient import TestClient
    from packages.spine.api.app import app
    return TestClient(app)


class EmergencyContestOnAClosedCard(unittest.TestCase):
    """One class database (`start_db`), one campus with its on-call roster
    named through the roster route, and a second fictional campus with its
    own seat (T5)."""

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
        cls.client = _client()
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-1063-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        # kept in a tuple: a function on the class would bind as a method
        cls.signer = (
            worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})[0],)
        # the campus names its on-call seat and its fictional pager endpoint
        cls.client.post("/api/console/session/login",
                        json={"handle": SEAT, "password": PW})
        roster = cls.client.put("/api/console/oncall/roster", json={
            "primary_ref": ONCALL, "primary_endpoint": EP_ONCALL})
        cls.client.cookies.clear()
        if roster.status_code != 200:
            raise AssertionError(f"fixture: the roster route: {roster.text}")

    def setUp(self):
        self.client.cookies.clear()
        # this module measures the emergency pipeline, not the web cap
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        #: every fake wire a beat of this test used: the carrier's ledger
        self.wires = []

    # ── reads ────────────────────────────────────────────────────────────
    def _rows(self, sql, *params):
        return self.conn.execute(sql, params).fetchall()

    def _card(self, card_id):
        return tuple(self._rows("SELECT overlay, base FROM spine.cards WHERE "
                                "tenant_id = %s AND card_id = %s",
                                db_util.TENANT, card_id)[0])

    def _signed_in(self, handle=SEAT, client=None):
        client = client or self.client
        signed = client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        return client

    def _get(self, path, handle=SEAT, client=None):
        client = self._signed_in(handle, client)
        try:
            got = client.get(path)
        finally:
            client.cookies.clear()
        self.assertEqual(got.status_code, 200, got.text)
        return got.json()

    def _queue_rows(self, words):
        """The rows on the operator's queue that carry these words."""
        page = self._get("/api/console/queue")
        self.assertFalse(page.get("truncated"), "fixture: the queue was cut")
        return [r for r in page["rows"] if r.get("content_text") == words]

    def _queue_cards(self, words):
        """The cards on the operator's queue that carry these words."""
        return [r["card_id"] for r in self._queue_rows(words)]

    def _appeals(self):
        return self._get("/api/console/appeals", ONCALL)["appeals"]

    def _her_appeals(self, report_id):
        return [a for a in self._appeals()
                if a["concerns"].get("report_id") == report_id]

    def _open_handoff_cards(self):
        """The cards on the operator's OPEN emergency-handoffs list
        (`GET /api/console/emergency-handoffs`), every page of it."""
        cards, cursor = [], None
        while True:
            path = "/api/console/emergency-handoffs?limit=100" + (
                f"&cursor={cursor}" if cursor else "")
            page = self._get(path)
            cards += [h["card_id"] for h in page["items"]]
            cursor = page["next_cursor"]
            if cursor is None:
                return cards

    def _pages(self, card_id):
        return [r[0] for r in self._rows(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, card_id)]

    def _sent(self, page_id):
        """What the fake carrier recorded for this page, over every beat."""
        from packages.spine import page_delivery
        body = page_delivery.PAGE_BODY.format(page_id=page_id)
        return [(endpoint, sent) for wire in self.wires
                for endpoint, sent, _ in wire.sent if sent == body]

    # ── acts ─────────────────────────────────────────────────────────────
    def _beat(self):
        """One beat of the worker, its clock passed in: the database's own
        clock, read now and handed to it (never the test's wall clock)."""
        from packages.spine import worker
        from packages.spine.tests import test_page_delivery as pd
        [(now,)] = self._rows("SELECT clock_timestamp()")
        wire = pd.FakeWire()
        self.wires.append(wire)
        out = worker.beat(self.conn, tenant_id=db_util.TENANT, adapter=wire,
                          sign=self.signer[0], now=now,
                          claimant="fictional-1063")
        self.assertEqual(out["errors"], {}, out)
        return out

    def _report(self, words=None):
        tag = uuid.uuid4().hex[:12]
        filed = self.client.post("/api/reports", json={
            "reporter_ref": f"report-{tag}@example.edu",
            "content_text": words or f"Cracked plaster near the fictional "
                                     f"{tag} hall stairs."})
        self.assertEqual(filed.status_code, 200, filed.text)
        self.assertEqual(filed.json()["disposition"], "admitted")
        return filed.json(), tag

    def _seat(self, path, body, handle=SEAT):
        client = self._signed_in(handle)
        try:
            return client.post(path, json=body)
        finally:
            client.cookies.clear()

    def _close(self, card_id, how):
        """`closed_not_campus` by the seat's route; `handoff_confirmed` (an
        OPEN card whose hold already ran) by the seat's attempt and
        confirmation routes; the other terminals by a row write (FIXTURE:
        `resolved` is reached through the doors only at the end of the
        completion walk's proof and protection steps, `closed_unverified`
        only by the worker's terminal close after a ride-back ask lapses on
        a card whose work is done, and no route or worker act performs the
        statespec's `merge`)."""
        if how == "closed_not_campus":
            closed = self._seat(f"/api/console/cards/{card_id}/not-campus",
                                {"reason": "Fictional: not this campus."})
            self.assertEqual(closed.status_code, 200, closed.text)
        elif how == "handoff_confirmed":
            self._release(card_id)
            return
        else:
            resolve, protect = {
                "closed_unverified": ("closed_unverified", "none"),
                "resolved": ("verified_resolved", "protect_complete"),
                "merged": ("none", "none")}[how]
            self._rows("UPDATE spine.cards SET base = %s, resolve = %s, "
                       "protect = %s WHERE tenant_id = %s AND card_id = %s "
                       "RETURNING card_id",
                       how, resolve, protect, db_util.TENANT, card_id)
        self.assertEqual(self._card(card_id), ("none", how))

    def _release(self, card_id):
        """A named human's own attempt, then the confirmation: the hold is
        released (`test_repeat_alarm_holds._release`). The card's age is
        the clock ruling 246's act reads (FIXTURE, a row write)."""
        self._rows("UPDATE spine.cards SET created_at = now() - interval "
                   "'3 minutes' WHERE tenant_id = %s AND card_id = %s "
                   "RETURNING card_id", db_util.TENANT, card_id)
        if self._card(card_id)[0] == "engaged":
            attempted = self._seat(
                f"/api/console/cards/{card_id}/contact-attempted",
                {"reason": "Fictional: the seat called the fictional member."})
            self.assertEqual(attempted.status_code, 200, attempted.text)
        confirmed = self._seat(
            f"/api/console/cards/{card_id}/handoff-confirmed",
            {"reason": "Fictional: the member reached the emergency line."})
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual(self._card(card_id)[0], "handoff_confirmed")

    def _contest(self, receipt, words, client=None):
        """Her receipt page's form: `POST /r/{receipt}`, url-encoded."""
        return (client or self.client).post(
            f"/r/{receipt}", data={"why": words})

    def _burst_live(self, report_id, words):
        """Her receipt's content key for these words is inside its burst:
        held by its own row, never by the machine's speed."""
        held = self._rows(
            "UPDATE intake_meta.content_keys SET expires_at = now() + "
            "interval '1 hour' WHERE tenant_id = %s AND source_channel = %s "
            "AND content_key = %s RETURNING seen_count",
            db_util.TENANT, f"appeal:{report_id}", content_key(words))
        self.assertEqual(len(held), 1, "fixture: no content key to hold")

    # ── the one rule, from the receiving side ────────────────────────────
    def _told_911(self, response):
        from packages.spine.api import receipt_door
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.text,
                         receipt_door.deflection_page(queued=False),
                         "her page is not the seated 911 direction")

    def _born(self, report, words, closed_as):
        """F-1, F-7, F-9: exactly one card on the operator's queue carries
        her emergency words; it is not her closed card, which is unchanged;
        her appeal of the closed decision exists, is held by a named human,
        recorded her hit, and names the emergency card, whose own sealed
        report names her appeal and the report she contested."""
        rows = self._queue_rows(words)
        self.assertEqual(len(rows), 1,
                         "her emergency is on no operator's queue (or on two)")
        [row] = rows
        born = row["card_id"]
        self.assertEqual(row["intake_priority"], "tripwire_lexicon",
                         "her emergency is not in the queue's emergency lane")
        self.assertNotEqual(born, report["card_id"])
        self.assertEqual(self._card(report["card_id"]), closed_as,
                         "her closed card was rewritten")
        mine = [a for a in self._her_appeals(report["report_id"])
                if a["concerns"].get("description") == words]
        self.assertEqual(len(mine), 1, "her appeal is not listed once")
        [appeal] = mine
        self.assertEqual(appeal["card_id"], report["card_id"])
        self.assertEqual(appeal["state"], "routed")
        self.assertIsNotNone(appeal["held_by"],
                             "her appeal is owed its answer by nobody named")
        self.assertEqual(appeal["concerns"]["emergency"]["card_id"], born,
                         "her appeal does not name the emergency card")
        [(staged,)] = self._rows(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'appeal.opened' "
            "AND payload->>'appeal_id' = %s",
            db_util.TENANT, report["card_id"], appeal["appeal_id"])
        self.assertEqual(staged["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(staged["emergency"]["card_id"], born)
        [(received,)] = self._rows(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            db_util.TENANT, born)
        self.assertEqual(received["tripwire"],
                         {"version": TRIPWIRE_VERSION, "hit": True})
        self.assertEqual(received["provenance"]["contest"],
                         {"appeal_id": appeal["appeal_id"],
                          "report_id": report["report_id"]},
                         "the emergency card does not name where it came from")
        return born, appeal

    def _reaches_a_human(self, born):
        """F-2, F-3: the deflection is sealed on the emergency card; the
        beats open its handoff and page the on-call once, at the on-call's
        endpoint; its ledger carries the sealed deflection."""
        self.assertEqual(self._card(born), ("contact_attempted", "received"),
                         "the deflection she was shown was not sealed")
        self._beat()
        self._beat()
        handoff = self._get(f"/api/console/cards/{born}/emergency-handoff")
        episode = handoff.get("episode") or {}
        self.assertIsNotNone(episode.get("episode_id"),
                             "no emergency handoff opened: " + json.dumps(
                                 handoff, default=str))
        pages = self._pages(born)
        self.assertEqual(len(pages), 1, "the on-call was not paged once")
        self.assertEqual(episode.get("page_id"), pages[0],
                         "the handoff does not name the on-call's page")
        self.assertEqual(self._open_handoff_cards().count(born), 1,
                         "her emergency is not on the open handoffs list once")
        from packages.spine import page_delivery
        self.assertEqual(self._sent(pages[0]), [
            (EP_ONCALL, page_delivery.PAGE_BODY.format(page_id=pages[0]))],
            "the fake carrier did not carry her page once, to the on-call")
        ledger = self._get(f"/api/console/cards/{born}/ledger")
        self.assertEqual([e["literal"] for e in ledger["entries"]
                          ].count("redirect.deflection_sealed"), 1,
                         "the sealed deflection is not in the ledger read")
        return pages[0]

    def _flagged_first(self, appeal_id):
        """F-4: her appeal carries the emergency indicator and no calm
        appeal (no hit, no live hold) is listed before it."""
        listed = self._appeals()
        ids = [a["appeal_id"] for a in listed]
        self.assertIn(appeal_id, ids)
        at = ids.index(appeal_id)
        self.assertIs(listed[at].get("emergency"), True,
                      "her emergency appeal carries no emergency indicator")
        calm_before = [a["appeal_id"] for a in listed[:at]
                       if not a.get("emergency") and a["overlay"] not in LIVE]
        self.assertEqual(calm_before, [],
                         "her emergency appeal sorts below calm appeals")

    # ── T1: the issue's first case, through every door it names ─────────
    def test_T1_a_closed_case_emergency_reaches_the_on_call(self):
        """F-1 to F-4, F-7 to F-9. A calm contest on another closed card
        comes first (so a calm appeal is listed earlier); then her report,
        one beat, a seat closes it as not the campus's, and her emergency
        contest through her receipt's page.

        Red on the base at `_born`'s first assertion: no card on the queue
        carries her words."""
        other, other_tag = self._report()
        self._close(other["card_id"], "closed_not_campus")
        calm = self._contest(other["receipt"], _calm(other_tag))
        self.assertEqual(calm.status_code, 200, calm.text)

        report, tag = self._report()
        self._beat()
        self._close(report["card_id"], "closed_not_campus")
        words = _alarm(tag)
        self._told_911(self._contest(report["receipt"], words))
        born, appeal = self._born(report, words,
                                  ("none", "closed_not_campus"))
        self._reaches_a_human(born)
        self._flagged_first(appeal["appeal_id"])
        [calm_appeal] = self._her_appeals(other["report_id"])
        self.assertIs(calm_appeal.get("emergency"), False)
        self.assertNotIn("emergency", calm_appeal["concerns"])

    # ── T2: every terminal state, and a released open card ───────────────
    def test_T2_every_terminal_state_and_a_released_hold(self):
        """F-1 to F-3, F-7, F-8, F-13: one subtest per state. Reached by a
        route: `closed_not_campus` (the seat's not-campus route) and an OPEN
        card whose hold already ran (`handoff_confirmed`: her first report
        was an emergency, a seat recorded the attempt and confirmed the
        handoff, then she writes of a NEW emergency). Planted by a row write
        (FIXTURE): `closed_unverified`, `resolved`, `merged`.

        Red on the base at `_born` in each subtest."""
        for how in ("closed_not_campus", "closed_unverified", "resolved",
                    "merged", "handoff_confirmed"):
            with self.subTest(state=how):
                tag = uuid.uuid4().hex[:12]
                first = _alarm(tag, "fire") if how == "handoff_confirmed" \
                    else None
                report, _ = self._report(first)
                self._close(report["card_id"], how)
                closed_as = self._card(report["card_id"])
                words = _alarm(tag)
                self._told_911(self._contest(report["receipt"], words))
                born, _ = self._born(report, words, closed_as)
                self._reaches_a_human(born)

    # ── T3: the issue's second case ──────────────────────────────────────
    def test_T3_calm_then_emergency_on_one_closed_card(self):
        """F-4, F-5: a calm contest on a closed card, then an emergency one
        on the same card inside the 24-hour fold. The emergency opens its
        own appeal, starts the pipeline and sorts before the calm one.

        Red on the base at `_born`."""
        report, tag = self._report()
        self._close(report["card_id"], "closed_not_campus")
        calm = self._contest(report["receipt"], _calm(tag))
        self.assertEqual(calm.status_code, 200, calm.text)
        words = _alarm(tag, "fire")
        self._told_911(self._contest(report["receipt"], words))
        born, appeal = self._born(report, words, ("none", "closed_not_campus"))
        self._reaches_a_human(born)
        self._flagged_first(appeal["appeal_id"])
        listed = self._her_appeals(report["report_id"])
        self.assertEqual([a["appeal_id"] for a in listed][0],
                         appeal["appeal_id"],
                         "the calm contest sorts before her emergency")
        self.assertEqual(len(listed), 2, "the fold swallowed her emergency")

    # ── T4: no double page, no storm; a different emergency is new ───────
    def test_T4_a_double_post_is_one_card_and_one_page(self):
        """F-6. Her emergency words twice inside the burst (a double post,
        or a retry after a lost reply: the test reads nothing from the
        first reply's body but its status): one appeal, one emergency card,
        one page. Then a different emergency: a second card, a second page.

        Red on the base at `_born`."""
        report, tag = self._report()
        self._close(report["card_id"], "closed_not_campus")
        words = _alarm(tag)
        self._told_911(self._contest(report["receipt"], words))
        self._burst_live(report["report_id"], words)
        self._told_911(self._contest(report["receipt"], words))
        born, appeal = self._born(report, words, ("none", "closed_not_campus"))
        self.assertEqual(len(self._her_appeals(report["report_id"])), 1,
                         "a double post opened two appeals")
        page = self._reaches_a_human(born)
        self._beat()
        self.assertEqual((self._pages(born), len(self._sent(page))),
                         ([page], 1), "the on-call was paged twice")

        other = _alarm(tag, "fire")
        self._told_911(self._contest(report["receipt"], other))
        second, _ = self._born(report, other, ("none", "closed_not_campus"))
        self.assertNotEqual(second, born, "a different emergency was folded")
        self.assertEqual(self._queue_cards(words), [born])
        self._reaches_a_human(second)

    # ── T5: another campus's seat sees nothing ───────────────────────────
    def test_T5_another_campuss_seat_sees_nothing(self):
        """F-11: a seat of another fictional campus, signed in at its own
        campus, finds neither her emergency card on its queue or its
        handoffs nor her appeal on its appeals read, and cannot open the
        card's handoff.

        Red on the base at `_born`."""
        report, tag = self._report()
        self._close(report["card_id"], "closed_not_campus")
        words = _alarm(tag)
        self._told_911(self._contest(report["receipt"], words))
        born, appeal = self._born(report, words, ("none", "closed_not_campus"))
        self._reaches_a_human(born)
        self._rows("INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                   "synthetic) VALUES (%s, 'emergency-1063-other', "
                   "'Fictional Other Campus 1063', true) "
                   "ON CONFLICT DO NOTHING RETURNING tenant_id", OTHER)
        self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                          (OTHER,))
        try:
            self.conn.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name,"
                " password_hash) VALUES (%s, %s, 'Fictional Desk 1063', "
                "crypt(%s, gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (OTHER, OTHER_SEAT, PW))
        finally:
            self.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                              (db_util.TENANT,))
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": OTHER}):
            queue = self._get("/api/console/queue", OTHER_SEAT)
            appeals = self._get("/api/console/appeals", OTHER_SEAT)
            handoffs = self._get("/api/console/emergency-handoffs?scope=all",
                                 OTHER_SEAT)
            client = self._signed_in(OTHER_SEAT)
            try:
                one = client.get(
                    f"/api/console/cards/{born}/emergency-handoff")
            finally:
                client.cookies.clear()
        self.assertNotIn(born, [r["card_id"] for r in queue["rows"]])
        self.assertNotIn(appeal["appeal_id"],
                         [a["appeal_id"] for a in appeals["appeals"]])
        self.assertNotIn(born, [h["card_id"] for h in handoffs["items"]])
        self.assertNotEqual(one.status_code, 200, one.text)
        self.assertNotIn(born, one.text)

    # ── T6: the receipt door never passes a refused seal silently ────────
    def test_T6_a_refused_seal_is_said_loudly_and_her_appeal_leads(self):
        """F-10. Her emergency on a closed card births its card and commits;
        before the receipt door seals its deflection (`_seal_deflection`), a
        named human records the attempt and confirms the handoff (the hold
        has run). The seal of a hold that already ran is refused. The door
        says so at ERROR, naming the card and the refusal's status, never her
        words or her receipt; she is still told 911; her appeal still leads
        the list.

        Red on the base at `_born`; with the refusal passed silently (main's
        `pass`), red at `assertLogs`."""
        from packages.spine.api import app as api_app
        report, tag = self._report()
        self._close(report["card_id"], "closed_not_campus")
        words = _alarm(tag)
        pause = _Pause(api_app._seal_deflection)
        thread_client = _client()
        try:
            with mock.patch("packages.spine.api.app._seal_deflection", pause):
                thread, box = _run(lambda: self._contest(
                    report["receipt"], words, thread_client))
                try:
                    self.assertTrue(
                        pause.entered.wait(BOUND),
                        "fixture: contest never reached _seal_deflection")
                    born, appeal = self._born(
                        report, words, ("none", "closed_not_campus"))
                    self._release(born)
                    with self.assertLogs("packages.spine.api.app",
                                         "ERROR") as said:
                        pause.go.set()
                        res = _result(self, thread, box)
                finally:
                    pause.go.set()
        finally:
            thread_client.close()
        self._told_911(res)
        [line] = said.output
        self.assertIn(born, line)
        self.assertIn("409", line)
        self.assertNotIn(words, line)
        self.assertNotIn(report["receipt"], line)
        self.assertEqual(len(self._her_appeals(report["report_id"])), 1)
        self.assertEqual(self._queue_cards(words), [born])
        self._flagged_first(appeal["appeal_id"])

    # ── T7: an open card that can be held, exactly as on main ────────────
    def test_T7_an_open_cards_emergency_contest_holds_her_own_card(self):
        """F-12: on an open card that can take the hold, her emergency
        contest holds HER card (engaged, then sealed to `contact_attempted`
        at the render) and births no second card; her appeal names none.
        Green on the base (what stays); main's own witnesses are
        `test_receipt_every_contest` and `test_repeat_alarm_holds`."""
        report, tag = self._report()
        words = _alarm(tag)
        self._told_911(self._contest(report["receipt"], words))
        self.assertEqual(self._card(report["card_id"]),
                         ("contact_attempted", "received"))
        self.assertEqual(self._queue_cards(words), [],
                         "a second card was born beside her held card")
        [appeal] = self._her_appeals(report["report_id"])
        self.assertNotIn("emergency", appeal["concerns"])
        self.assertEqual(appeal["overlay"], "contact_attempted")

    def test_T8_a_card_under_a_live_hold_births_nothing(self):
        """F-12: her report was itself an emergency, so its card is held
        (`engaged`); her contest names a different emergency. The live hold
        is already on its way to a human: no second card is born, the seal
        lands on her own held card, and her appeal names no emergency card.
        Green on the base (what stays)."""
        tag = uuid.uuid4().hex[:12]
        report, _ = self._report(_alarm(tag, "fire"))
        self.assertEqual(self._card(report["card_id"]),
                         ("engaged", "received"))
        words = _alarm(tag)
        self._told_911(self._contest(report["receipt"], words))
        self.assertEqual(self._queue_cards(words), [],
                         "a second card was born beside a live hold")
        self.assertEqual(self._card(report["card_id"]),
                         ("contact_attempted", "received"))
        [appeal] = self._her_appeals(report["report_id"])
        self.assertNotIn("emergency", appeal["concerns"])

    def test_T9_a_live_hold_still_leads_her_flagged_appeal(self):
        """F-14: her flagged appeal on a closed card comes before every calm
        appeal, and a live hold still leads, always (main's own rule, door
        5049's A4 in `test_appeals`): a calm contest on a card under a live
        hold, opened AFTER her emergency contest, is listed before it.

        Green on the base for the live hold's lead; red on the base at
        `_born`."""
        report, tag = self._report()
        self._close(report["card_id"], "closed_not_campus")
        words = _alarm(tag)
        self._told_911(self._contest(report["receipt"], words))
        _, flagged = self._born(report, words, ("none", "closed_not_campus"))
        held, held_tag = self._report(_alarm(uuid.uuid4().hex[:12], "fire"))
        self.assertEqual(self._card(held["card_id"]), ("engaged", "received"))
        calm = self._contest(held["receipt"], _calm(held_tag))
        self.assertEqual(calm.status_code, 200, calm.text)
        [live] = self._her_appeals(held["report_id"])
        self.assertIn(live["overlay"], LIVE)
        self.assertIs(live["emergency"], False)
        ids = [a["appeal_id"] for a in self._appeals()]
        self.assertLess(ids.index(live["appeal_id"]),
                        ids.index(flagged["appeal_id"]),
                        "a live hold no longer leads the appeals read")
        self._flagged_first(flagged["appeal_id"])


if __name__ == "__main__":
    unittest.main()
