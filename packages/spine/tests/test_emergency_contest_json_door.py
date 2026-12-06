"""Issue 1063, second change (delegated decision DD-009): an emergency typed
into the report page's own "this is wrong" form (the JSON contest door,
`POST /api/reports` with her receipt) reaches the on-call as fast as through
her receipt page (`POST /r/{receipt}`).

Before this change the JSON door's reply named nothing of the emergency card
her contest of a CLOSED case was born on, so her page confirmed the render
on her closed report (refused 409), the born card stayed unsealed, and the
on-call was paged only after pass 1c's unrendered clock. The reply now
carries one optional field, `emergency_report` (exactly the born report's id
and a render capability minted for THAT report), which her page confirms
through the existing door, `POST /api/reports/{id}/deflection-rendered`.
The server never seals on the JSON door's own answer (ruling 160).

THE WAYS IT CAN FAIL, each held below (the test that holds it in brackets):
  F-1  the JSON door's reply names no born emergency, or names her closed
       report, so the born card is never sealed and the on-call is paged
       minutes later than through her receipt page [J1, J2]
  F-2  the server seals on its own answer, before her page confirmed the
       render: a seal for a deflection nobody was shown (ruling 160) [J1, J5]
  F-3  the reply's pair carries more than the two values (the born card's
       id, a receipt), or the top-level ids stop naming her contested
       report [J1, J3]
  F-4  a reply that has no born emergency gains a key (a calm contest, an
       open card's contest, a queued contest, an un-anchored appeal, a
       report): every other reply is byte for byte as on main [J3]
  F-5  the same words again inside the burst name a different pair, or a
       second confirmation seals or pages twice [J4]
  F-6  a page that never confirms is no longer paged by pass 1c's clock, or
       a confirmation after pass 1c paged opens a second episode, page or
       seal [J5]
  F-7  the born pair reaches someone who does not hold her receipt: another
       report's receipt, another campus's receipt or door [J6]
  F-8  something else moves: a calm contest births a card, her appeal is
       owed by nobody named, her closed card is rewritten [J1, J2]
  F-9  a seal fault on the receipt page's door names another card than the
       one whose seal failed, or carries a part of her words, her contact
       or her receipt (A-2) [J7]
  F-10 a render capability that cannot be minted costs her the 911 reply,
       or diverts the confirmation to her closed report [J8]

Entries are public: the on-call roster route; her report through `POST
/api/reports`; a seat's console routes (not-campus, the recorded attempt,
the confirmation); her contest through the JSON door or her receipt page;
the confirmation her page sends, `POST /api/reports/{id}/deflection-
rendered`; the worker's beat with the database's clock read and passed in;
then the receiving side: the page in the fake carrier's ledger, `GET
/api/console/emergency-handoffs`, `GET /api/console/cards/{id}/emergency-
handoff`, `GET /api/console/queue`, `GET /api/console/appeals`. The doors
and the beats run as the application's database role (`spine_app`). Where
no route reaches a state (`resolved`, `closed_unverified`, `merged`; a card
older than pass 1c's clock), a row write builds it and says FIXTURE, as
issue 1063's first change's T2 does. Fictional campuses, seats and numbers
only.
"""
import json
import logging
import os
import pathlib
import shutil
import sys
import tempfile
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.damper import content_key  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.statespec.model import TERMINALS  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

SEAT = "dean-rivera"    # 0092's fictional seeded seat: closes cards
ONCALL = "ops-lead"     # 0092's fictional seeded seat: the on-call
EP_ONCALL = "+12015550163"
PW = "meridian-sandbox"
#: another fictional campus, claimed nowhere else in this module
OTHER = "00000000-0000-4000-8000-000000010632"
#: the application's database role, as the doors and the worker run
APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
#: an OPEN card (base `received`, no hold) and an open card whose hold
#: already ran (`handoff_confirmed`), beside every terminal
OPEN, RELEASED = "open", "handoff_confirmed"
#: the beat after a sealed render after which the on-call has been paged,
#: as measured through her receipt page on main (the second, not the
#: first): the receipt page's speed, which the JSON door's rows must equal
BEATS = 2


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
    words = f"Actually the fictional {tag} bench is inside the courtyard."
    if tripwire_hit(words):
        raise AssertionError("fixture: the calm words hit the wire")
    return words


def _compact(body):
    """The bytes the API writes for this JSON object (FastAPI's compact,
    non-ASCII-escaping form), so a whole reply is compared byte for byte."""
    return json.dumps(body, ensure_ascii=False, allow_nan=False,
                      separators=(",", ":")).encode("utf-8")


class EmergencyContestJsonDoor(unittest.TestCase):
    """One class database, one fictional campus with its on-call roster
    named through the roster route; the doors run as `spine_app`."""

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": APP_DSN,
            "SPINE_TENANT_ID": db_util.TENANT,
            "SPINE_SESSION_SECRET": "test-session-secret",
        })
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        # the test's own reads and FIXTURE writes: the owner's connection
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        # the worker's own connection: the application's role
        cls.app = psycopg.connect(APP_DSN, autocommit=True)
        cls.addClassCleanup(cls.app.close)
        cls.app.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
        who = cls.app.execute("SELECT current_user").fetchone()[0]
        if who != "spine_app":
            raise AssertionError("fixture: the worker is not the application")
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-1063b-tsa-")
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

    def _literals(self, card_id):
        """Every literal staged on this card, sorted (one transaction's
        rows share their moment, so the staging order is not readable)."""
        return sorted(r[0] for r in self._rows(
            "SELECT literal FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, card_id))

    def _sealed(self, card_id):
        """The `redirect.deflection_sealed` payloads staged on this card."""
        return [r[0] for r in self._rows(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'redirect.deflection_sealed'",
            db_util.TENANT, card_id)]

    def _report_of(self, card_id):
        [(report_id,)] = self._rows(
            "SELECT report_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, card_id)
        return report_id

    def _get(self, path, handle=SEAT):
        signed = self.client.post("/api/console/session/login",
                                  json={"handle": handle, "password": PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        try:
            got = self.client.get(path)
        finally:
            self.client.cookies.clear()
        self.assertEqual(got.status_code, 200, got.text)
        return got.json()

    def _seat(self, path, body, handle=SEAT):
        signed = self.client.post("/api/console/session/login",
                                  json={"handle": handle, "password": PW})
        self.assertEqual(signed.status_code, 200, signed.text)
        try:
            return self.client.post(path, json=body)
        finally:
            self.client.cookies.clear()

    def _queue_cards(self, words):
        page = self._get("/api/console/queue")
        self.assertFalse(page.get("truncated"), "fixture: the queue was cut")
        return [r["card_id"] for r in page["rows"]
                if r.get("content_text") == words]

    def _her_appeals(self, report_id):
        return [a for a in self._get("/api/console/appeals", ONCALL)["appeals"]
                if a["concerns"].get("report_id") == report_id]

    def _open_handoff_cards(self):
        """The cards on the operator's open emergency list, every page."""
        cards, cursor = [], None
        while True:
            page = self._get("/api/console/emergency-handoffs?limit=100" + (
                f"&cursor={cursor}" if cursor else ""))
            cards += [h["card_id"] for h in page["items"]]
            cursor = page["next_cursor"]
            if cursor is None:
                return cards

    def _episode(self, card_id):
        return self._get(f"/api/console/cards/{card_id}/emergency-handoff"
                         ).get("episode") or {}

    def _pages(self, card_id):
        return [r[0] for r in self._rows(
            "SELECT page_id::text FROM spine.pages WHERE tenant_id = %s "
            "AND card_id = %s", db_util.TENANT, card_id)]

    def _received_by_oncall(self, card_id):
        """What the fake carrier carried for this card's pages, over every
        beat of this test: (endpoint, body) pairs."""
        from packages.spine import page_delivery
        bodies = {page_delivery.PAGE_BODY.format(page_id=p)
                  for p in self._pages(card_id)}
        return [(endpoint, sent) for wire in self.wires
                for endpoint, sent, _ in wire.sent if sent in bodies]

    # ── acts ─────────────────────────────────────────────────────────────
    def _beat(self):
        """One beat as the application's role, its clock the database's
        own, read and passed in (never the test's wall clock)."""
        from packages.spine import worker
        from packages.spine.tests import test_page_delivery as pd
        [(now,)] = self._rows("SELECT clock_timestamp()")
        wire = pd.FakeWire()
        self.wires.append(wire)
        out = worker.beat(self.app, tenant_id=db_util.TENANT, adapter=wire,
                          sign=self.signer[0], now=now,
                          claimant="fictional-1063b")
        self.assertEqual(out["errors"], {}, out)

    def _report(self, words=None):
        tag = uuid.uuid4().hex[:12]
        filed = self.client.post("/api/reports", json={
            "content_text": words or f"Cracked plaster near the fictional "
                                     f"{tag} hall stairs."})
        self.assertEqual(filed.status_code, 200, filed.text)
        self.assertEqual(filed.json()["disposition"], "admitted")
        return filed.json(), tag

    def _release(self, card_id):
        """A named human's own attempt, then the confirmation: the hold is
        released. The card's age is the clock ruling 246's act reads
        (FIXTURE, a row write)."""
        self._rows("UPDATE spine.cards SET created_at = now() - interval "
                   "'3 minutes' WHERE tenant_id = %s AND card_id = %s "
                   "RETURNING card_id", db_util.TENANT, card_id)
        if self._card(card_id)[0] == "engaged":
            tried = self._seat(
                f"/api/console/cards/{card_id}/contact-attempted",
                {"reason": "Fictional: the seat called the member."})
            self.assertEqual(tried.status_code, 200, tried.text)
        confirmed = self._seat(
            f"/api/console/cards/{card_id}/handoff-confirmed",
            {"reason": "Fictional: the member reached the emergency line."})
        self.assertEqual(confirmed.status_code, 200, confirmed.text)

    def _in_state(self, how, tag):
        """Her report, its card brought to `how`: `closed_not_campus` by the
        seat's route; a released hold by the seat's attempt and
        confirmation (her report was itself an alarm); `open` as filed; the
        other terminals by a row write (FIXTURE: no route reaches them
        cheaply, issue 1063's first change, T2)."""
        report, _ = self._report(_alarm(tag, "fire") if how == RELEASED
                                 else None)
        card = report["card_id"]
        if how == "closed_not_campus":
            closed = self._seat(f"/api/console/cards/{card}/not-campus",
                                {"reason": "Fictional: not this campus."})
            self.assertEqual(closed.status_code, 200, closed.text)
        elif how == RELEASED:
            self._release(card)
        elif how != OPEN:
            resolve, protect = {
                "closed_unverified": ("closed_unverified", "none"),
                "resolved": ("verified_resolved", "protect_complete"),
                "merged": ("none", "none")}[how]
            self._rows("UPDATE spine.cards SET base = %s, resolve = %s, "
                       "protect = %s WHERE tenant_id = %s AND card_id = %s "
                       "RETURNING card_id",
                       how, resolve, protect, db_util.TENANT, card)
        expected = {OPEN: ("none", "received"),
                    RELEASED: ("handoff_confirmed", "received")}.get(
                        how, ("none", how))
        self.assertEqual(self._card(card), expected, f"fixture: {how}")
        return report

    def _json_contest(self, receipt, words, client=None):
        """The report page's own form (`contestIt`): JSON with her receipt."""
        return (client or self.client).post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": receipt}})

    def _page_contest(self, receipt, words):
        """Her receipt page's form: `POST /r/{receipt}`, url-encoded."""
        return self.client.post(f"/r/{receipt}", data={"why": words})

    def _confirm(self, report_id, render_token):
        """The render confirmation her page sends (`confirmRender`)."""
        return self.client.post(
            f"/api/reports/{report_id}/deflection-rendered",
            json={"render_token": render_token})

    def _page_confirms(self, report, reply):
        """What `ReportPage.tsx`'s `sendAppeal` and `Deflection` confirm
        after an emergency reply: the born pair when the reply names one;
        else her own report's pair when the reply is her own admitted
        contest; else nothing. Returns the door's answer, or None."""
        if reply.get("emergency_redirect") is not True:
            return None
        pair = reply.get("emergency_report")
        if pair is not None:
            return self._confirm(pair["report_id"], pair["render_token"])
        if (reply["disposition"] == "appealed"
                and reply["report_id"] == report["report_id"]):
            return self._confirm(report["report_id"], report["render_token"])
        return None

    def _burst_live(self, report_id, words):
        """Her receipt's content key for these words is inside its burst:
        held by its own row (FIXTURE), never by the machine's speed."""
        held = self._rows(
            "UPDATE intake_meta.content_keys SET expires_at = now() + "
            "interval '1 hour' WHERE tenant_id = %s AND source_channel = %s "
            "AND content_key = %s RETURNING seen_count",
            db_util.TENANT, f"appeal:{report_id}", content_key(words))
        self.assertEqual(len(held), 1, "fixture: no content key to hold")

    def _render_token(self, report_id):
        from packages.spine.api import app as api
        from packages.spine.api import receipt_door
        return receipt_door.token(db_util.TENANT, report_id,
                                  domain=api._RENDER_DOMAIN)

    def _appeal_reply(self, report, appeal_id, *, emergency, pair=None,
                      receipt=None):
        """The JSON door's whole reply to her anchored contest, in the
        model's field order: her contested report's ids at the top, the
        words a named human holds, and the born pair only when given."""
        from packages.spine import appeal, ride_back
        body = {"disposition": "appealed", "card_id": report["card_id"],
                "report_id": report["report_id"], "appeal_id": appeal_id,
                "words": appeal.HELD, "mark": ride_back.DRAFT_MARK,
                "emergency_redirect": emergency,
                "safety_line_elevated": False, "receipt": receipt,
                "render_token": None}
        if pair is not None:
            body["emergency_report"] = pair
        return body

    def _appeal_id(self, report, words):
        [appeal] = [a for a in self._her_appeals(report["report_id"])
                    if a["concerns"].get("description") == words]
        return appeal["appeal_id"]

    def _paged_at(self, card_id):
        """The beat (1-based, of `BEATS`) after which this card's first page
        was carried to the on-call, or None."""
        for beat in range(1, BEATS + 1):
            self._beat()
            if self._received_by_oncall(card_id):
                return beat
        return None

    # ── J1: from the receiving side ──────────────────────────────────────
    def test_J1_her_json_contest_reaches_the_on_call_after_her_page_confirms(self):
        """F-1, F-2, F-3, F-8. Her report, a seat closes it as not the
        campus's, and her emergency contest through the report page's own
        form. The reply names the born emergency (exactly its report and a
        render capability for it); before her page confirms, nothing is
        sealed on it (ruling 160); her page's confirmation seals it; at the
        next beats the on-call's pager carries one page for it and the
        operator's emergency list shows it once. Her appeal is held by a
        named human; her closed card is untouched."""
        report = self._in_state("closed_not_campus", uuid.uuid4().hex[:12])
        words = _alarm(uuid.uuid4().hex[:12])
        before = (self._card(report["card_id"]),
                  self._literals(report["card_id"]))
        reply = self._json_contest(report["receipt"], words)
        self.assertEqual(reply.status_code, 200, reply.text)
        [born] = self._queue_cards(words)
        born_report = self._report_of(born)
        pair = {"report_id": born_report,
                "render_token": self._render_token(born_report)}
        appeal_id = self._appeal_id(report, words)
        self.assertEqual(reply.content, _compact(self._appeal_reply(
            report, appeal_id, emergency=True, pair=pair)),
            "the reply is not her contest's, with exactly the born pair")
        # ruling 160: nothing sealed on the door's own answer
        self.assertEqual(self._card(born), ("engaged", "received"),
                         "the born card moved before her page confirmed")
        self.assertEqual(self._sealed(born), [],
                         "a seal was staged before her page confirmed")
        self.assertEqual(self._literals(born).count(
            "redirect.contact_attempted"), 0)
        # her page's confirmation, with the reply's pair
        confirmed = self._confirm(pair["report_id"], pair["render_token"])
        self.assertEqual((confirmed.status_code, confirmed.json()),
                         (200, {"sealed": True, "already_sealed": False}))
        self.assertEqual(self._card(born), ("contact_attempted", "received"))
        self.assertEqual(self._sealed(born), [{
            "surface": "member_web", "report_ref": born_report,
            "_actor": {"type": "system_job", "ref": "member_web_surface"}}])
        # the receiving side
        self.assertEqual(self._paged_at(born), BEATS,
                         "the on-call was not paged at the next beats")
        self._beat()
        from packages.spine import page_delivery
        [page] = self._pages(born)
        self.assertEqual(self._received_by_oncall(born), [
            (EP_ONCALL, page_delivery.PAGE_BODY.format(page_id=page))],
            "the on-call's pager did not carry her page once")
        self.assertEqual(self._episode(born).get("page_id"), page)
        self.assertEqual(self._open_handoff_cards().count(born), 1,
                         "her emergency is not on the operator's list once")
        # nothing else moved
        [appeal] = [a for a in self._her_appeals(report["report_id"])
                    if a["appeal_id"] == appeal_id]
        self.assertEqual((appeal["state"], appeal["held_by"] is not None),
                         ("routed", True),
                         "her appeal is owed its answer by nobody named")
        self.assertEqual(appeal["concerns"]["emergency"],
                         {"card_id": born, "report_id": born_report})
        self.assertEqual(self._card(report["card_id"]), before[0],
                         "her closed card was rewritten")
        self.assertEqual(self._literals(report["card_id"]),
                         sorted(before[1] + ["appeal.opened",
                                             "appeal.routed"]),
                         "her closed card gained more than her appeal")
        self.assertEqual(self._pages(report["card_id"]), [])

    # ── J2: one speed for one emergency, every state, both doors ─────────
    def test_J2_every_state_by_door_by_wording(self):
        """F-1, F-8. One row per card state at the contest (every member of
        `TERMINALS`, imported; a released hold; an open card) by door (her
        receipt page; the report page's JSON door, followed by the
        confirmation her page sends) by wording (emergency; calm). Each row:
        how many cards were born, whether the card holding her emergency is
        sealed after the page's confirmation, the beat after which the
        on-call was paged, and whether her own card is as it was (or, open,
        held by her own act). The JSON door's row equals the receipt page's
        row for the same state and wording: one speed."""
        states = sorted(t.value for t in TERMINALS) + [RELEASED, OPEN]
        rows = {}
        for how in states:
            for door in ("receipt_page", "json"):
                for wording in ("emergency", "calm"):
                    with self.subTest(state=how, door=door, wording=wording):
                        tag = uuid.uuid4().hex[:12]
                        report = self._in_state(how, tag)
                        card = report["card_id"]
                        before = self._card(card)
                        words = (_alarm(tag) if wording == "emergency"
                                 else _calm(tag))
                        if door == "receipt_page":
                            told = self._page_contest(report["receipt"],
                                                      words)
                            self.assertEqual(told.status_code, 200,
                                             told.text)
                            answered = None
                        else:
                            reply = self._json_contest(report["receipt"],
                                                       words)
                            self.assertEqual(reply.status_code, 200,
                                             reply.text)
                            confirmed = self._page_confirms(report,
                                                            reply.json())
                            answered = (None if confirmed is None else
                                        (confirmed.status_code,
                                         confirmed.json()))
                        born = self._queue_cards(words)
                        holder = born[0] if born else card
                        sealed = (self._card(holder)[0] == "contact_attempted"
                                  and len(self._sealed(holder)) == 1)
                        paged = self._paged_at(holder)
                        mine = self._card(card)
                        rows[how, door, wording] = (
                            len(born), sealed, paged,
                            "held by her act" if how == OPEN and born == []
                            and wording == "emergency"
                            else "unchanged" if mine == before else mine,
                            answered)
        sealed_answer = (200, {"sealed": True, "already_sealed": False})
        for how in states:
            for wording in ("emergency", "calm"):
                with self.subTest(state=how, wording=wording):
                    emergency = wording == "emergency"
                    born = int(emergency and how != OPEN)
                    expected = (born, emergency, BEATS if emergency else None,
                                "held by her act" if emergency and how == OPEN
                                else "unchanged")
                    self.assertEqual(rows[how, "receipt_page", wording],
                                     expected + (None,))
                    self.assertEqual(
                        rows[how, "json", wording],
                        expected + (sealed_answer if emergency else None,),
                        "the JSON door is not the receipt page's speed")

    # ── J3: every other reply, byte for byte ─────────────────────────────
    def test_J3_a_reply_with_no_born_emergency_is_byte_for_byte_as_on_main(self):
        """F-3, F-4. Whole bodies, compared byte for byte with the model's
        fields in order, every declared field present (null where unset) and
        no `emergency_report`: a calm report; an emergency report; a calm
        contest of a closed card; an emergency contest of an open card (its
        `render_token` stays null); her calm contest again (the identity
        collapse); an emergency contest queued past the cap; an un-anchored
        emergency appeal. Green on main's bytes: what stays."""
        from packages.spine import appeal, ride_back
        from packages.spine.api import receipt_door
        tag = uuid.uuid4().hex[:12]
        for emergency in (False, True):
            reply = self.client.post("/api/reports", json={
                "content_text": _alarm(tag, "fire") if emergency
                else f"Cracked plaster near the fictional {uuid.uuid4().hex}"
                     " hall stairs."})
            body = reply.json()
            self.assertEqual(reply.content, _compact({
                "disposition": "admitted", "card_id": body["card_id"],
                "report_id": body["report_id"], "appeal_id": None,
                "words": None, "mark": None, "emergency_redirect": emergency,
                "safety_line_elevated": False,
                "receipt": receipt_door.token(db_util.TENANT,
                                              body["report_id"]),
                "render_token": self._render_token(body["report_id"])}))
        closed = self._in_state("closed_not_campus", tag)
        calm = _calm(tag)
        reply = self._json_contest(closed["receipt"], calm)
        self.assertEqual(reply.content, _compact(self._appeal_reply(
            closed, self._appeal_id(closed, calm), emergency=False)))
        again = self._json_contest(closed["receipt"], calm + " Still.")
        self.assertEqual(again.content, reply.content,
                         "her calm contest again is not her first's reply")
        opened = self._in_state(OPEN, tag)
        words = _alarm(tag)
        reply = self._json_contest(opened["receipt"], words)
        self.assertEqual(reply.content, _compact(self._appeal_reply(
            opened, self._appeal_id(opened, words), emergency=True)))
        self.assertIsNone(reply.json()["render_token"])
        queued_on = self._in_state("closed_not_campus", tag)
        with mock.patch.dict(damper.ADMISSION, {"unverified_per_window": 0}):
            reply = self._json_contest(queued_on["receipt"], _alarm(tag))
        self.assertEqual(reply.content, _compact({
            "disposition": "queued", "card_id": None, "report_id": None,
            "appeal_id": None, "words": None, "mark": None,
            "emergency_redirect": True, "safety_line_elevated": False,
            "receipt": None, "render_token": None}))
        bare = self.client.post("/api/reports", json={
            "reporter_ref": f"bare-{tag}@example.edu",
            "content_text": _alarm(tag, "fire"),
            "appeal": {"where": f"The fictional {tag} quad",
                       "when": "This afternoon"}})
        body = bare.json()
        self.assertEqual(bare.content, _compact({
            "disposition": "appealed", "card_id": body["card_id"],
            "report_id": None, "appeal_id": body["appeal_id"],
            "words": appeal.HELD if body["words"] == appeal.HELD
            else appeal.UNHELD,
            "mark": ride_back.DRAFT_MARK, "emergency_redirect": True,
            "safety_line_elevated": False,
            "receipt": receipt_door.token(db_util.TENANT, body["appeal_id"],
                                          receipt_door.APPEAL_DOMAIN),
            "render_token": None}))

    # ── J4: a fold tells the same thing ──────────────────────────────────
    def test_J4_the_same_words_again_name_the_same_pair_and_page_once(self):
        """F-5. Her emergency contest through the JSON door; her page
        confirms; the same words again inside the burst, through the JSON
        door and then her receipt page: one appeal, one card, and the JSON
        reply names the SAME pair; the second confirmation answers
        already sealed and stages nothing; one page. Then her emergency
        first through her receipt page and again through the JSON door: the
        reply names the pair her receipt page's contest was born on."""
        report = self._in_state("closed_not_campus", uuid.uuid4().hex[:12])
        words = _alarm(uuid.uuid4().hex[:12])
        first = self._json_contest(report["receipt"], words).json()
        pair = first["emergency_report"]
        self.assertEqual(self._confirm(pair["report_id"], pair["render_token"]
                                       ).json(),
                         {"sealed": True, "already_sealed": False})
        [born] = self._queue_cards(words)
        self._burst_live(report["report_id"], words)
        again = self._json_contest(report["receipt"], words)
        self.assertEqual(again.json(), first,
                         "her repeat's reply is not her first's")
        literals = self._literals(born)
        self.assertEqual(self._confirm(pair["report_id"], pair["render_token"]
                                       ).json(),
                         {"sealed": True, "already_sealed": True})
        self.assertEqual(self._literals(born), literals,
                         "a second confirmation staged on the card")
        self.assertEqual(self._queue_cards(words), [born])
        self.assertEqual(len(self._her_appeals(report["report_id"])), 1)
        self.assertEqual(self._paged_at(born), BEATS)
        self._beat()
        self.assertEqual((len(self._pages(born)),
                          len(self._received_by_oncall(born))), (1, 1),
                         "the on-call was paged twice for one emergency")
        # born through her receipt page, repeated through the JSON door
        other = self._in_state("closed_not_campus", uuid.uuid4().hex[:12])
        words = _alarm(uuid.uuid4().hex[:12], "fire")
        self.assertEqual(self._page_contest(other["receipt"], words
                                            ).status_code, 200)
        [born] = self._queue_cards(words)
        self._burst_live(other["report_id"], words)
        reply = self._json_contest(other["receipt"], words).json()
        born_report = self._report_of(born)
        self.assertEqual(reply["emergency_report"], {
            "report_id": born_report,
            "render_token": self._render_token(born_report)})
        self.assertEqual(self._queue_cards(words), [born])

    # ── J5: a page that never confirms; a confirmation after pass 1c ─────
    def test_J5_unconfirmed_is_paged_by_the_clock_and_a_late_render_reuses_it(self):
        """F-2, F-6 (ruling 246). Her emergency contest through the JSON
        door and no confirmation: the born card stays `engaged`, unsealed,
        through a beat. Once it is older than pass 1c's clock (FIXTURE: its
        `created_at`, as ruling 246's act reads it) the beats open its
        episode manual and page the on-call, as on main. Her page's late
        confirmation then seals it once and moves it to contact attempted;
        the beats after reuse the episode: one episode, one page, one
        seal."""
        from packages.spine.triage.release import UNRENDERED_MINUTES
        report = self._in_state("closed_not_campus", uuid.uuid4().hex[:12])
        words = _alarm(uuid.uuid4().hex[:12])
        pair = self._json_contest(report["receipt"], words).json()[
            "emergency_report"]
        [born] = self._queue_cards(words)
        self._beat()
        self.assertEqual((self._card(born), self._sealed(born),
                          self._pages(born)),
                         (("engaged", "received"), [], []))
        self._rows("UPDATE spine.cards SET created_at = now() - "
                   "make_interval(mins => %s + 1) WHERE tenant_id = %s AND "
                   "card_id = %s RETURNING card_id",
                   UNRENDERED_MINUTES, db_util.TENANT, born)
        self.assertEqual(self._paged_at(born), 1,
                         "pass 1c did not page a born card never confirmed")
        episode = self._episode(born)
        self.assertEqual((episode.get("phase"), episode.get("manual_reason")),
                         ("manual_required", "no_compatible_predecessor"))
        self.assertEqual(self._sealed(born), [])
        late = self._confirm(pair["report_id"], pair["render_token"])
        self.assertEqual((late.status_code, late.json()),
                         (200, {"sealed": True, "already_sealed": False}))
        self.assertEqual(self._card(born), ("contact_attempted", "received"))
        self._beat()
        self._beat()
        self.assertEqual(self._episode(born).get("episode_id"),
                         episode["episode_id"])
        [(episodes,)] = self._rows(
            "SELECT count(*) FROM spine.emergency_handoffs WHERE "
            "tenant_id = %s AND card_id = %s", db_util.TENANT, born)
        self.assertEqual((episodes, len(self._pages(born)),
                          len(self._received_by_oncall(born)),
                          len(self._sealed(born))), (1, 1, 1, 1))

    # ── J6: the pair reaches only her receipt ────────────────────────────
    def test_J6_another_receipt_or_campus_gets_no_born_pair(self):
        """F-7. Her emergency is born. The same words under another
        report's receipt: on an open card, the reply names no pair (its own
        card is held); on another closed card, the pair names THAT card's
        own born emergency, not hers. Under her report signed with another
        campus's key, and under her receipt at another campus's door: the
        receipt's refusal, byte for byte, and nothing born."""
        from packages.spine.api import receipt_door
        report = self._in_state("closed_not_campus", uuid.uuid4().hex[:12])
        words = _alarm(uuid.uuid4().hex[:12])
        mine = self._json_contest(report["receipt"], words).json()[
            "emergency_report"]
        [born] = self._queue_cards(words)
        opened = self._in_state(OPEN, uuid.uuid4().hex[:12])
        reply = self._json_contest(opened["receipt"], words)
        self.assertNotIn("emergency_report", reply.json())
        self.assertNotIn(mine["report_id"], reply.text)
        self.assertNotIn(mine["render_token"], reply.text)
        closed = self._in_state("closed_not_campus", uuid.uuid4().hex[:12])
        reply = self._json_contest(closed["receipt"], words).json()
        theirs = [c for c in self._queue_cards(words) if c != born]
        self.assertEqual(len(theirs), 1)
        self.assertEqual(reply["emergency_report"]["report_id"],
                         self._report_of(theirs[0]))
        self.assertNotEqual(reply["emergency_report"], mine)
        foreign = receipt_door.token(OTHER, report["report_id"])
        refused = self._json_contest(foreign, words)
        self.assertEqual((refused.status_code, refused.text),
                         (404, receipt_door.refused_page()))
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": OTHER}):
            refused = self._json_contest(report["receipt"], words)
        self.assertEqual((refused.status_code, refused.text),
                         (404, receipt_door.refused_page()))
        self.assertEqual(len(self._queue_cards(words)), 2,
                         "a refused receipt was born an emergency")
        # the pair opens nothing else: not her status, not her contest
        self.assertEqual(self.client.get(f"/r/{mine['render_token']}"
                                         ).status_code, 404)
        self.assertEqual(self._json_contest(mine["render_token"], words
                                            ).status_code, 404)

    # ── J7: A-2, the whole warning line ──────────────────────────────────
    def test_J7_a_seal_fault_warning_is_the_born_card_and_the_class_only(self):
        """F-9 (A-2). The receipt page's seal fails on its own connection:
        the one warning line is, whole, the class of the error and the born
        card's id; nothing of her words, her receipt or her report."""
        from packages.spine.api import app as api
        from packages.spine.api import receipt_door
        report = self._in_state("closed_not_campus", uuid.uuid4().hex[:12])
        words = _alarm(uuid.uuid4().hex[:12])
        real, calls = api._conn, []

        from contextlib import contextmanager

        @contextmanager
        def second_fails():
            calls.append(1)
            if len(calls) == 2:
                raise psycopg.OperationalError(
                    "the seal's connection dropped (fictional)")
            with real() as conn:
                yield conn
        with mock.patch.object(api, "_conn", second_fails), self.assertLogs(
                "packages.spine.api.app", level=logging.WARNING) as said:
            told = self._page_contest(report["receipt"], words)
        self.assertEqual((told.status_code, told.text),
                         (200, receipt_door.deflection_page(queued=False)))
        [born] = self._queue_cards(words)
        self.assertEqual(said.output, [
            "WARNING:packages.spine.api.app:receipt door: the seal failed "
            f"(OperationalError) on card {born}"])

    # ── J8: a capability that cannot be minted ───────────────────────────
    def test_J8_an_unminted_capability_keeps_her_911_reply(self):
        """F-10. The render capability for the born report cannot be minted
        (a fault injected in the minting): her reply is still 200 with the
        911 flag, it names the born report with no capability (her page
        confirms nothing, and never her closed report), and the warning
        names neither report."""
        from packages.spine.api import app as api
        from packages.spine.api import receipt_door
        report = self._in_state("closed_not_campus", uuid.uuid4().hex[:12])
        words = _alarm(uuid.uuid4().hex[:12])
        real = receipt_door.token

        def render_fails(tenant_id, report_id, domain=receipt_door._DOMAIN):
            if domain == api._RENDER_DOMAIN:
                raise RuntimeError("fictional: the key store is away")
            return real(tenant_id, report_id, domain)
        with mock.patch.object(receipt_door, "token", render_fails), \
                self.assertLogs("packages.spine.api.app",
                                level=logging.WARNING) as said:
            reply = self._json_contest(report["receipt"], words)
        self.assertEqual(reply.status_code, 200, reply.text)
        [born] = self._queue_cards(words)
        self.assertEqual(reply.content, _compact(self._appeal_reply(
            report, self._appeal_id(report, words), emergency=True,
            pair={"report_id": self._report_of(born),
                  "render_token": None})))
        self.assertEqual(said.output, [
            "WARNING:packages.spine.api.app:deflection: a render capability "
            "could not be minted"])
        self.assertEqual(self._sealed(born), [])


if __name__ == "__main__":
    unittest.main()
