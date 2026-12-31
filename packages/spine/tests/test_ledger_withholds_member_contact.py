"""#675 — NO SEAT READS A MEMBER'S CONTACT OFF THE CARD'S LEDGER.

Decided under the founder's standing delegation of 22 November 2026 (fictional
data; it widens a protection; undoable): both ledger routes,
`GET /api/console/cards/{id}/ledger` and `…/ledger/as-recorded`, stop serving
the actor's reference for the acts a MEMBER takes — her report, her contest,
her standing question, her answers to a question the product asked her. A
seat's own acts still name the seat. The rule is the act's KIND, classified in
one place (`console/ledger.py`), never the look of the value: a member can type
anything as her reference, a seat's handle included.

What is NOT decided here and NOT changed: what the sealed record carries as
the actor (intake, the appeal's sealing, the fold), the campus export, and any
sentence a seat reads about a reporter. The sealed chain still carries the
contact; this file proves only that the two ledger reads no longer hand it
out. The failure modes this file answers are named before it, in the change's
own FAILURE-MODES list (A doors, B linking, C the look of the value, D the
positive controls, E classification drift, G refusals).

The scene is built ONCE, through the product's own doors, as the
investigation behind #675 drove them: `POST /api/reports` (with a reference,
with none, with a seat's handle typed as one), the text door's webhook, a
contest with a receipt by each door, a standing question with no report, each
of them queued past the cap and drained, a report the drain dead-lettered and
a seat re-admitted, the fold, a fictional seat's sign-in, both ledger routes
for every card. ONE leg is a fixture by staged rows and says so: the
ride-back's answers (a reporter's Yes and No), whose public road needs a
worked card, an approved ask and a send.

Every contact here is fictional (`example.edu`, `555-01xx`). A failure names
the CLASS of what leaked, never its value: assertions are boolean over the
fixture's variables, so no failure message can print one.
"""
import json
import os
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console import ledger as ledger_mod  # noqa: E402
from packages.spine.store.fold import (  # noqa: E402
    HUMAN_ACT_LITERALS, fold_staging)
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT                    # Meridian Ridge, fictional (0001)
T2 = "00000000-0000-4000-8000-0000000006f5"   # another fictional campus
SEAT, PW = "dean-rivera", "meridian-sandbox"  # 0092's fictional seat
ONCALL = "ops-lead"                            # a fictional on-call seat
OTHER_SEAT = "ledger-other-campus-seat"

# ── the fictional people, each a CLASS in every message ──────────────────
WEB_A = "ledger-web-a@example.edu"        # two web reports + a question
WEB_QUEUED = "ledger-web-q@example.edu"   # queued report + queued question
WEB_DEAD = "ledger-web-dead@example.edu"  # dead-lettered, re-admitted
PHONE_B = "+12015550147"                     # two texts
PHONE_Q = "+12015550148"                     # a queued text
CONTACTS = {
    WEB_A: "a web reporter's self-typed address",
    WEB_QUEUED: "a queued-then-drained member's self-typed address",
    WEB_DEAD: "a re-admitted reporter's self-typed address",
    PHONE_B: "a texter's phone number",
    PHONE_Q: "a queued texter's phone number",
}

#: The words each door carries; unique, so a card is found by its report.
TEXT = {
    "a1": "The Loop Hall lounge lights are out.",
    "a2": "A cracked step on the Annex north stair.",
    "anon": "Water pooling by the Loop Hall east door.",
    "forged": "The Annex vending machine is sparking.",
    "b1": "Broken window in the Loop Hall laundry room.",
    "b2": "Annex elevator stuck between floors two and three.",
    "q_report": "Smell of burning rubber near the Loop gym.",
    "q_text": "The Annex loading dock gate is jammed open.",
    "dead": "A ceiling tile fell in the Loop Hall study room.",
}
QUESTION = "I should have been told about the Annex outage."
Q_QUESTION = "Nobody told me the gym was closed Thursday."
ALARM = "There is smoke in the lounge right now."

#: The literals whose actor is a member, read from the product's own
#: classification. A failure in the classification legs below changes these.
MEMBER = {"report.received", "appeal.opened", "verification.negative"}


def _later():
    return (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()


class LedgerWithholdsMemberContact(unittest.TestCase):
    longMessage = False   # a failure prints our class sentence, never a value

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        from packages.spine.intake import damper
        cls.damper = damper
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            # The campus's on-call roster: ONE configuration row, the
            # fixture `test_appeals.py` uses, so an appeal is ROUTED and the
            # scene carries a machine's act (`appeal.routed`) beside the
            # member's and the seat's. No product entry writes this row.
            cur.execute("INSERT INTO spine.oncall_contacts (tenant_id, "
                        "contact_ref) VALUES (%s, %s)", (T1, ONCALL))
        cls._build_scene()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    # ── the scene, through the doors ─────────────────────────────────────
    @classmethod
    def _post(cls, path, body):
        r = cls.client.post(path, json=body)
        assert r.status_code == 200, (path, r.status_code)
        return r.json()

    @classmethod
    def _build_scene(cls):
        c, d = cls.client, cls.damper
        open_cap = {"unverified_per_window": 500}
        shut_cap = {"unverified_per_window": 0}
        with mock.patch.dict(d.ADMISSION, open_cap):
            a1 = cls._post("/api/reports", {"reporter_ref": WEB_A,
                                            "content_text": TEXT["a1"]})
            a2 = cls._post("/api/reports", {"reporter_ref": WEB_A,
                                            "content_text": TEXT["a2"]})
            cls._post("/api/reports", {"content_text": TEXT["anon"]})
            # C1: a member types a SEAT's handle as her reference.
            cls._post("/api/reports", {"reporter_ref": SEAT,
                                       "content_text": TEXT["forged"]})
            for words in (TEXT["b1"], TEXT["b2"]):
                cls._post("/webhooks/sms/inbound",
                          {"from_number": PHONE_B, "body": words})
            # A4: a contest with her receipt, through the report door.
            cls._post("/api/reports", {
                "content_text": "This is wrong, the lights are still out.",
                "appeal": {"receipt": a1["receipt"]}})
            # A5: a contest from her receipt's own page.
            r = c.post(f"/r/{a2['receipt']}",
                       content="why=The+step+was+never+fixed.",
                       headers={"Content-Type":
                                "application/x-www-form-urlencoded"})
            assert r.status_code == 200, r.status_code
            # A6: a standing question with no report, by person A.
            cls.question = cls._post("/api/reports", {
                "reporter_ref": WEB_A, "content_text": QUESTION,
                "appeal": {"where": "Annex", "when": "Tuesday"}})
            assert cls.question["disposition"] == "appealed"
        # A7: each queued past the cap…
        with mock.patch.dict(d.ADMISSION, shut_cap):
            queued = [
                cls._post("/api/reports", {"reporter_ref": WEB_QUEUED,
                                           "content_text": TEXT["q_report"]}),
                cls._post("/api/reports", {
                    "reporter_ref": WEB_QUEUED, "content_text": Q_QUESTION,
                    "appeal": {"where": "Loop gym", "when": "Thursday"}}),
                cls._post("/api/reports", {
                    "content_text": ALARM,
                    "appeal": {"receipt": a2["receipt"]}}),
                cls._post("/webhooks/sms/inbound",
                          {"from_number": PHONE_Q, "body": TEXT["q_text"]}),
            ]
        cls.queued_dispositions = [q["disposition"] for q in queued]
        # …and drained.
        with mock.patch.dict(d.ADMISSION, open_cap):
            for channel in ("member_web", "member_sms"):
                d.drain_overflow(cls.conn, tenant_id=T1,
                                 source_channel=channel)
        # A8: a report the drain dead-letters (the failure is faked; the
        # drain's own quarantine writer runs) and a seat re-admits.
        with mock.patch.dict(d.ADMISSION, shut_cap):
            cls._post("/api/reports", {"reporter_ref": WEB_DEAD,
                                       "content_text": TEXT["dead"]})
        with mock.patch.dict(d.ADMISSION, open_cap), mock.patch(
                "packages.spine.intake.damper.intake_report",
                side_effect=ValueError("the store refused it")):
            d.drain_overflow(cls.conn, tenant_id=T1,
                             source_channel="member_web")
        cls.folded = [fold_staging(cls.conn, tenant_id=T1)]

        c.cookies.clear()
        cls.no_session = [
            c.get(f"/api/console/cards/{cls._card(TEXT['a1'])}/ledger"),
            c.get(f"/api/console/cards/{cls._card(TEXT['a1'])}"
                  "/ledger/as-recorded", params={"recorded_before": _later()})]
        r = c.post("/api/console/session/login",
                   json={"handle": SEAT, "password": PW})
        assert r.status_code == 200, r.status_code
        [qid] = cls._q("SELECT quarantine_id::text FROM "
                       "spine.staging_quarantine WHERE tenant_id = %s "
                       "AND reconciled_at IS NULL", T1)
        with mock.patch.dict(d.ADMISSION, open_cap):
            r = c.post(f"/api/console/quarantine/{qid[0]}/readmit",
                       json={"reason": "the recorded failure was false"})
        cls.readmit_status = r.status_code
        # the seat's appeals read (the two-request road's first request) and
        # the seat answering the standing question: a SEAT's act on a card
        # whose other line is a member's.
        cls.appeals_read = c.get("/api/console/appeals")
        # (2026-11-22, issue #651: ~~SEAT answers it~~: the seat that holds
        # the standing question, the on-call, answers it, naming the cards
        # it was checked against (none); then SEAT reads on, as before)
        r = c.post("/api/console/session/login",
                   json={"handle": ONCALL, "password": PW})
        assert r.status_code == 200, r.status_code
        r = c.post(f"/api/console/appeals/{cls.question['appeal_id']}/answer",
                   json={"outcome": "covered",
                         "reason": "the outage notice reached the Annex",
                         "checked_cards": []})
        cls.answer_status = r.status_code
        r = c.post("/api/console/session/login",
                   json={"handle": SEAT, "password": PW})
        assert r.status_code == 200, r.status_code
        cls.folded.append(fold_staging(cls.conn, tenant_id=T1))

        cls.cards = sorted({row[0] for row in cls._q(
            "SELECT DISTINCT card_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id IS NOT NULL", T1)})
        cls.bodies = {}   # (card, route) -> response
        for card in cls.cards:
            cls.bodies[(card, "ledger")] = c.get(
                f"/api/console/cards/{card}/ledger")
            cls.bodies[(card, "as-recorded")] = c.get(
                f"/api/console/cards/{card}/ledger/as-recorded",
                params={"recorded_before": _later()})

    @classmethod
    def _q(cls, sql, *args):
        with cls.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall()

    @classmethod
    def _card(cls, content):
        [(card,)] = cls._q("SELECT card_id::text FROM spine.reports WHERE "
                           "tenant_id = %s AND content_text = %s", T1, content)
        return card

    @classmethod
    def _question_card(cls, words):
        [(card,)] = cls._q(
            "SELECT card_id::text FROM spine.appeals WHERE tenant_id = %s "
            "AND concerns->'uncovered_claim'->>'description' = %s", T1, words)
        return card

    def _entries(self, card, route="ledger"):
        r = self.bodies[(card, route)]
        self.assertTrue(r.status_code == 200, f"{route}: a card's ledger did "
                        f"not answer the signed-in seat ({r.status_code})")
        return r.json()["entries"]

    # ── the scene itself is what the doors made ──────────────────────────
    def test_0_the_scene_reached_every_door(self):
        self.assertEqual(self.queued_dispositions, ["queued"] * 4,
                         "a door did not queue past the cap, so its drain "
                         "is not witnessed")
        self.assertEqual(sum(f["quarantined"] for f in self.folded), 0,
                         "the fold quarantined a row of the scene")
        self.assertEqual(self.readmit_status, 200,
                         "the seat could not re-admit the dead-lettered "
                         "report")
        self.assertEqual(self.answer_status, 200,
                         "the seat could not answer the standing question")
        literals = {e["literal"] for card in self.cards
                    for e in self._entries(card)}
        for literal in ("report.received", "appeal.opened",
                        "quarantine.readmitted", "appeal.answered",
                        "appeal.routed"):
            self.assertTrue(literal in literals,
                            "an act the doors made is not on any ledger")
        for content in TEXT.values():   # every report reached a card
            self._card(content)
        for words in (QUESTION, Q_QUESTION):
            self._question_card(words)

    # ── A · no contact leaves the server, on either route ────────────────
    def test_A_no_ledger_body_carries_a_members_contact(self):
        for (card, route), r in sorted(self.bodies.items()):
            for contact, klass in CONTACTS.items():
                self.assertFalse(
                    contact in r.text,
                    f"{route} of a card serves {klass} to a signed-in seat")

    def test_A_every_member_act_is_served_without_a_reference(self):
        seen = 0
        for (card, route), r in sorted(self.bodies.items()):
            for e in r.json()["entries"]:
                if e["literal"] not in MEMBER:
                    continue
                seen += 1
                self.assertTrue(
                    e["actor_ref"] is None,
                    f"{route}: a member's {e['literal']} still carries an "
                    f"actor reference")
                self.assertEqual(e["actor_kind"], "member",
                                 f"{route}: a member's {e['literal']} is not "
                                 "served as a member's act")
                self.assertEqual(e["actor_type"], "human",
                                 "a member's act stopped saying a person "
                                 "acted")
        # 9 reports (2 web A, anonymous, forged, 2 texts, queued web,
        # queued text, re-admitted) + 5 appeals (2 contests, question,
        # queued question, queued alarm), each on two routes.
        self.assertGreaterEqual(seen, 2 * (9 + 5),
                                "fewer member acts than the doors made: the "
                                "scene did not reach the ledger")

    # ── B · nothing equal across one person's acts ───────────────────────
    def _projection(self, content, literal="report.received"):
        [e] = [x for x in self._entries(self._card(content))
               if x["literal"] == literal]
        return {k: v for k, v in e.items()
                if k not in ("event_id", "seq", "recorded_at")}

    def test_B_no_value_links_one_persons_acts(self):
        # The same door, different people: whatever is left of an entry
        # once its own id, place and time are gone must be the SAME, or it
        # is a value that tells one person's acts from another's.
        web = [self._projection(TEXT[k])
               for k in ("a1", "a2", "anon", "forged", "q_report")]
        self.assertTrue(all(p == web[0] for p in web),
                        "a web report's ledger line carries a value that "
                        "differs by who reported (a reference, or a value "
                        "that links her reports)")
        sms = [self._projection(TEXT[k]) for k in ("b1", "b2", "q_text")]
        self.assertTrue(all(p == sms[0] for p in sms),
                        "a texted report's ledger line carries a value that "
                        "differs by who texted")
        q1, q2 = (self._projection_appeal(self._question_card(w))
                  for w in (QUESTION, Q_QUESTION))
        self.assertTrue(q1 == q2, "a standing question's ledger line "
                        "carries a value that differs by who asked")
        for body in self.bodies.values():
            self.assertFalse("reporter-of:" in body.text,
                             "a ledger serves `reporter-of:<report id>`, a "
                             "value equal across her contest and her answers")

    def _projection_appeal(self, card):
        [e] = [x for x in self._entries(card)
               if x["literal"] == "appeal.opened"]
        return {k: v for k, v in e.items()
                if k not in ("event_id", "seq", "recorded_at")}

    # ── F15's two-request road ───────────────────────────────────────────
    def test_the_appeals_read_then_its_card_never_names_who_asked(self):
        self.assertEqual(self.appeals_read.status_code, 200)
        listed = self.appeals_read.json()["appeals"]
        cards = {a["card_id"] for a in listed}
        self.assertTrue(cards, "the appeals read listed nothing to follow")
        self.assertFalse(WEB_A in self.appeals_read.text,
                         "the appeals read names the appellant")
        for card in cards:
            for route in ("ledger", "as-recorded"):
                body = self.client.get(
                    f"/api/console/cards/{card}/ledger" if route == "ledger"
                    else f"/api/console/cards/{card}/ledger/as-recorded",
                    params=None if route == "ledger"
                    else {"recorded_before": _later()})
                self.assertEqual(body.status_code, 200)
                for contact, klass in CONTACTS.items():
                    self.assertFalse(
                        contact in body.text,
                        f"the card the appeals read hands out serves {klass} "
                        f"on its {route} — two requests undo F15")

    # ── C · the rule is the act's kind, never the look of the value ──────
    def test_C_a_member_who_typed_a_seats_handle_is_not_named_as_the_seat(
            self):
        card = self._card(TEXT["forged"])
        for route in ("ledger", "as-recorded"):
            [e] = [x for x in self._entries(card, route)
                   if x["literal"] == "report.received"]
            self.assertTrue(e["actor_ref"] is None and
                            e["actor_kind"] == "member",
                            f"{route}: a member's report whose reference "
                            "looks like a seat's handle is read as that "
                            "seat's act")
            self.assertFalse(SEAT in self.bodies[(card, route)].text,
                             f"{route}: the seat's handle is on a card the "
                             "seat never acted on")

    # ── D · positive controls: a seat's act, a machine's, the chain ──────
    def test_D_a_seats_own_acts_still_name_the_seat(self):
        readmitted = self._card(TEXT["dead"])
        asked = self._question_card(QUESTION)
        # (issue #651: ~~(asked, "appeal.answered") by SEAT~~: the holder,
        # ONCALL, answers the standing question)
        for card, literal, seat in (
                (readmitted, "quarantine.readmitted", SEAT),
                (asked, "appeal.answered", ONCALL)):
            for route in ("ledger", "as-recorded"):
                [e] = [x for x in self._entries(card, route)
                       if x["literal"] == literal]
                self.assertEqual(
                    (e["actor_type"], e["actor_ref"], e["actor_kind"]),
                    ("human", seat, "seat"),
                    f"{route}: the seat's own {literal} lost its name")

    def test_D_a_machines_act_still_names_the_machine(self):
        routed = [e for card in self.cards for e in self._entries(card)
                  if e["literal"] == "appeal.routed"]
        self.assertTrue(routed, "no machine act in the scene")
        for e in routed:
            self.assertTrue((e["actor_type"], e["actor_ref"],
                             e["actor_kind"])
                            == ("system_job", "appeal.route", "machine"),
                            "a machine's act lost its name")

    def test_D_the_chain_header_still_reads_the_whole_chain_unbroken(self):
        [(total,)] = self._q("SELECT count(*) FROM spine.events "
                             "WHERE tenant_id = %s", T1)
        for card in self.cards:
            led = self.bodies[(card, "ledger")].json()["chain"]
            rec = self.bodies[(card, "as-recorded")].json()["chain_at_read"]
            for name, chain in (("ledger", led), ("as-recorded", rec)):
                self.assertEqual((chain["breaks"], chain["first_break"]),
                                 (0, None),
                                 f"{name}: withholding broke the chain walk")
                self.assertEqual(chain["entries"], total,
                                 f"{name}: the header no longer counts the "
                                 "whole chain")

    # ── G · refusals unchanged ───────────────────────────────────────────
    def test_G_no_session_reads_nothing_and_names_nobody(self):
        for r in self.no_session:
            self.assertEqual(r.status_code, 401)
            self.assertTrue("no witnessed session" in r.json()["detail"],
                            "the 401 is not the guard's own flat refusal")
            for contact, klass in CONTACTS.items():
                self.assertFalse(contact in r.text,
                                 f"the 401 carries {klass}")

    def test_G_another_campuss_seat_gets_the_flat_miss(self):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'ledger-other','Ledger Other "
                "College',true) ON CONFLICT DO NOTHING", (T2,))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T2,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,'Other Seat',"
                "crypt(%s,gen_salt('bf'))) ON CONFLICT DO NOTHING",
                (T2, OTHER_SEAT, PW))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
        os.environ["SPINE_TENANT_ID"] = T2
        self.addCleanup(os.environ.__setitem__, "SPINE_TENANT_ID", T1)
        other = type(self.client)(self.client.app)
        r = other.post("/api/console/session/login",
                       json={"handle": OTHER_SEAT, "password": PW})
        self.assertEqual(r.status_code, 200)
        card = self._card(TEXT["a1"])
        params = {"recorded_before": _later()}
        for path, kw in (("/ledger", {}), ("/ledger/as-recorded",
                                           {"params": params})):
            mine = other.get(f"/api/console/cards/{card}{path}", **kw)
            absent = other.get(f"/api/console/cards/{uuid.uuid4()}{path}",
                               **kw)
            self.assertEqual(mine.status_code, 404)
            self.assertEqual(mine.json(), absent.json(),
                             "another campus's seat can tell a card exists")
            for contact, klass in CONTACTS.items():
                self.assertFalse(contact in mine.text,
                                 f"another campus's seat reads {klass}")


class ASeatsHandoffActsStillNameTheSeat(unittest.TestCase):
    """D, round two (the check's F1) — a seat's own act SEALED BY A
    MIGRATION'S SQL keeps its name on both routes.

    `redirect.handoff_progress` is staged by 0127's episode guard
    (`spine.eh_episode_guard` through `eh_progress_payload` and
    `eh_stage_capture`), not by Python. Its actor is the worker
    (`system_job`) for every operation but two, which are a seat's:
    `owner_claimed` (`{human, actor.handle}`, where `actor` is
    `spine.eh_actor`: the ACTIVE operator of the campus whose id
    `triage/handoff.py::_actor` declares from the witnessed session) and
    `human_confirmed` (the `_actor` of the seat's own
    `redirect.handoff_confirmed`, copied, which the guard requires to be a
    human whose ref equals the confirmation's `by`, and which the console's
    confirm route seals with the session's handle). No member-supplied
    value reaches either.

    THROUGH THE PRODUCT'S OWN DOORS, as `test_overlay_release.py`'s W1 drives
    them: a danger text through the webhook, the worker's own beat (it
    discovers the episode), the seat's sign-in, the console's handoff list,
    the seat's claim, the seat's own recorded attempt, the seat's
    confirmation, a second beat (it ends the episode `human_confirmed`), the
    fold, and both ledger routes for the card."""

    longMessage = False
    PHONE = "+12015550149"                 # a fictional texter in danger
    DANGER = "There is smoke in the Loop Hall stairwell, ledger witness."

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        from packages.spine.worker import beat
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (T1,))
        c = cls.client
        cls.status = {}
        r = c.post("/webhooks/sms/inbound",
                   json={"from_number": cls.PHONE, "body": cls.DANGER})
        cls.status["text"] = r.status_code
        cls.redirected = r.status_code == 200 and r.json().get(
            "emergency_redirect") is True
        [(cls.card,)] = cls.conn.execute(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s", (T1, cls.DANGER)).fetchall()
        beat(cls.conn, tenant_id=T1, adapter=None,
             claimant="ledger-handoff-w1")
        r = c.post("/api/console/session/login",
                   json={"handle": SEAT, "password": PW})
        cls.status["login"] = r.status_code
        listed = c.get("/api/console/emergency-handoffs")
        cls.status["list"] = listed.status_code
        episodes = [i["episode_id"] for i in listed.json()["items"]
                    if i["card_id"] == cls.card]
        cls.listed = len(episodes)
        if episodes:
            r = c.post(f"/api/console/emergency-handoffs/{episodes[0]}/claim",
                       json={"request_id": str(uuid.uuid4()),
                             "reason": "The on-call seat takes the text."})
            cls.status["claim"] = r.status_code
        r = c.post(f"/api/console/cards/{cls.card}/contact-attempted",
                   json={"reason": "Called back; she is on the line."})
        cls.status["attempt"] = r.status_code
        r = c.post(f"/api/console/cards/{cls.card}/handoff-confirmed",
                   json={"reason": "She reached the emergency line."})
        cls.status["confirm"] = r.status_code
        beat(cls.conn, tenant_id=T1, adapter=None,
             claimant="ledger-handoff-w1")
        fold_staging(cls.conn, tenant_id=T1)
        cls.operations = [row[0] for row in cls.conn.execute(
            "SELECT payload->>'operation' FROM spine.events WHERE "
            "tenant_id = %s AND card_id = %s AND literal = "
            "'redirect.handoff_progress' ORDER BY seq",
            (T1, cls.card)).fetchall()]
        cls.bodies = {
            "ledger": c.get(f"/api/console/cards/{cls.card}/ledger"),
            "as-recorded": c.get(
                f"/api/console/cards/{cls.card}/ledger/as-recorded",
                params={"recorded_before": _later()})}

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def test_0_the_doors_reached_a_claim_and_a_confirmation(self):
        self.assertTrue(self.redirected, "the danger text was not redirected")
        self.assertEqual(self.listed, 1, "the seat's handoff list does not "
                         "name the texted card's episode")
        self.assertEqual(self.status, {
            "text": 200, "login": 200, "list": 200, "claim": 200,
            "attempt": 200, "confirm": 200},
            "a door of the handoff did not answer the seat")
        self.assertTrue(
            "owner_claimed" in self.operations
            and "human_confirmed" in self.operations,
            "the sealed chain carries no seat's claim and confirmation of "
            "the episode")

    def test_D_a_seats_claim_and_confirmation_name_the_seat_on_both_routes(
            self):
        for route, r in self.bodies.items():
            self.assertTrue(r.status_code == 200,
                            f"{route}: the card's ledger did not answer")
            progress = [e for e in r.json()["entries"]
                        if e["literal"] == "redirect.handoff_progress"]
            human = [e for e in progress if e["actor_type"] == "human"]
            self.assertEqual(len(human), 2, f"{route}: the seat's claim and "
                             "confirmation are not both on the ledger")
            for e in human:
                self.assertTrue(
                    (e["actor_kind"], e["actor_ref"]) == ("seat", SEAT),
                    f"{route}: a seat's own act on an emergency handoff "
                    "(sealed by a migration's SQL) lost its name")
            for e in progress:
                if e["actor_type"] != "human":
                    self.assertTrue(
                        e["actor_kind"] == "machine" and e["actor_ref"],
                        f"{route}: the worker's handoff progress lost its "
                        "name")

    def test_A_the_texter_in_danger_is_still_withheld(self):
        for route, r in self.bodies.items():
            self.assertFalse(self.PHONE in r.text
                             or self.PHONE.lstrip("+") in r.text,
                             f"{route}: serves a texter's phone number")
            [e] = [x for x in r.json()["entries"]
                   if x["literal"] == "report.received"]
            self.assertTrue(e["actor_ref"] is None
                            and e["actor_kind"] == "member",
                            f"{route}: the texter's report is not withheld")


class TheRideBacksAnswersAreAMembersActs(unittest.TestCase):
    """A9 — her answers to a question the product asked her, beside the
    seat's attestation that seals the SAME literal.

    **A FIXTURE BY STAGED ROWS, SAID SO.** The public road to a ride-back
    answer is a worked card, a named operator's approved ask, the worker's
    send and the member's `POST /n/{token}/{word}` (`test_verification.py`'s
    ride-back class drives it whole). Here the three rows are staged exactly
    as their producers stage them — `ride_back.py::answer`'s payload
    (`class`, `leaf`, `ask_id`, `answer`, `_actor reporter-of:<report id>`)
    and `verification.py::attest_verification`'s (`class`, `leaf`,
    `reason_code`, `_actor` the seat) — then folded and read through the
    signed-in route. What it proves is the READ's rule, not the doors."""

    longMessage = False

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

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def test_A9_her_yes_and_no_are_withheld_and_the_seats_attestation_named(
            self):
        report = str(uuid.uuid4())
        ask = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            member = {"type": "human", "ref": f"reporter-of:{report}"}
            rows = [
                ("verification.confirmed",
                 {"class": "reporter_ride_back", "leaf": "access.entrance",
                  "ask_id": ask, "answer": "yes", "_actor": member}),
                ("verification.negative",
                 {"class": "reporter_ride_back", "leaf": "access.entrance",
                  "ask_id": ask, "answer": "no", "negatives": 1,
                  "_actor": member}),
                ("verification.confirmed",
                 {"class": "operator_attestation", "leaf": "access.entrance",
                  "reason_code": "observed_in_person",
                  "_actor": {"type": "human", "ref": SEAT}}),
            ]
            for literal, payload in rows:
                cur.execute("INSERT INTO spine.event_staging (tenant_id, "
                            "card_id, literal, payload) VALUES (%s,%s,%s,%s)",
                            (T1, card, literal, json.dumps(payload)))
        self.assertEqual(fold_staging(self.conn, tenant_id=T1)["quarantined"],
                         0)
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertEqual(r.status_code, 200)
        for path, kw in (("/ledger", {}), ("/ledger/as-recorded",
                                           {"params": {"recorded_before":
                                                       _later()}})):
            body = self.client.get(f"/api/console/cards/{card}{path}", **kw)
            self.assertEqual(body.status_code, 200)
            self.assertFalse("reporter-of:" in body.text,
                             f"{path}: her answer's reference is served")
            got = sorted((e["literal"], e["actor_kind"], e["actor_ref"]
                          or "") for e in body.json()["entries"])
            self.assertEqual(got, sorted([
                ("verification.confirmed", "member", ""),
                ("verification.negative", "member", ""),
                ("verification.confirmed", "seat", SEAT)]),
                f"{path}: the ride-back's answers and the seat's attestation "
                "are not told apart by the act's kind")


class TheReadFailsClosedThroughTheRoute(unittest.TestCase):
    """E, through the route (round two, the check's F6) — the two rules that
    fail CLOSED, witnessed on the signed-in seat's GET bodies rather than on
    the function alone.

    **A FIXTURE BY STAGED ROWS, SAID SO.** No product entry seals either
    shape today; that is the point of a fail-closed rule. Each row is staged
    as the product stages a sealed act (`spine.event_staging`, an `_actor`
    inside the payload), folded by the real fold, and read through both
    ledger routes:
      - a HUMAN act under a literal no class names (`notice.drafted`, which
        the product seals as the composer's machine act), its actor ref a
        fictional member's address: served `unclassified`, with no
        reference;
      - two `verification.confirmed` rows of a shape NEITHER producer
        writes (both the ask's and the attestation's key; neither), each
        actor ref a fictional member's address: served `member`, with no
        reference."""

    longMessage = False
    UNSEATED = "ledger-unseated-member@example.edu"
    BOTH_KEYS = "ledger-both-keys-member@example.edu"
    NO_KEYS = "ledger-no-keys-member@example.edu"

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

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def _read(self, rows):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for literal, payload in rows:
                cur.execute("INSERT INTO spine.event_staging (tenant_id, "
                            "card_id, literal, payload) VALUES (%s,%s,%s,%s)",
                            (T1, card, literal, json.dumps(payload)))
        self.assertTrue(
            fold_staging(self.conn, tenant_id=T1)["quarantined"] == 0,
            "the fold quarantined the fixture's rows")
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": SEAT, "password": PW})
        self.assertTrue(r.status_code == 200, "the seat could not sign in")
        return {
            "ledger": self.client.get(f"/api/console/cards/{card}/ledger"),
            "as-recorded": self.client.get(
                f"/api/console/cards/{card}/ledger/as-recorded",
                params={"recorded_before": _later()})}

    def test_E1_an_unclassified_human_act_is_served_with_no_reference(self):
        bodies = self._read([("notice.drafted", {
            "notice_id": str(uuid.uuid4()),
            "_actor": {"type": "human", "ref": self.UNSEATED}})])
        for route, r in bodies.items():
            self.assertTrue(r.status_code == 200,
                            f"{route}: the card's ledger did not answer")
            self.assertFalse(self.UNSEATED in r.text,
                             f"{route}: a human act under a literal no class "
                             "names serves its actor's self-typed address")
            got = [(e["actor_type"], e["actor_kind"], e["actor_ref"] is None)
                   for e in r.json()["entries"]
                   if e["literal"] == "notice.drafted"]
            self.assertTrue(got == [("human", "unclassified", True)],
                            f"{route}: a human act under a literal no class "
                            "names is not served `unclassified` with no "
                            "reference")

    def test_E3_a_split_literal_of_neither_shape_is_served_with_no_reference(
            self):
        lit, ask = "verification.confirmed", str(uuid.uuid4())
        bodies = self._read([
            (lit, {"class": "operator_attestation", "leaf": "access.entrance",
                   "reason_code": "observed_in_person", "ask_id": ask,
                   "_actor": {"type": "human", "ref": self.BOTH_KEYS}}),
            (lit, {"class": "reporter_ride_back", "leaf": "access.entrance",
                   "_actor": {"type": "human", "ref": self.NO_KEYS}})])
        for route, r in bodies.items():
            self.assertTrue(r.status_code == 200,
                            f"{route}: the card's ledger did not answer")
            for contact in (self.BOTH_KEYS, self.NO_KEYS):
                self.assertFalse(contact in r.text,
                                 f"{route}: a `{lit}` of a shape neither "
                                 "producer writes serves its actor's "
                                 "self-typed address")
            got = [(e["actor_kind"], e["actor_ref"] is None)
                   for e in r.json()["entries"] if e["literal"] == lit]
            self.assertTrue(got == [("member", True)] * 2,
                            f"{route}: a `{lit}` of a shape neither producer "
                            "writes is not served as a member's act with no "
                            "reference")


#: ── THE MIGRATIONS' OWN HUMAN-ACTOR SITES, PINNED (round two, the check's F1)
#:
#: `test_human_act_actor.py`'s tooth two holds the PYTHON sites complete; it
#: scans `*.py` only, so a literal a migration's SQL seals with a human actor
#: was invisible to E1, and `redirect.handoff_progress` (0127) reached the
#: ledger `unclassified`. A sound DERIVATION of "which literal does this SQL
#: seal with a human actor" from the text is not possible: 0127 builds a
#: payload in one trigger and stages it from another (`ratification_proof`),
#: and copies one event's `_actor` into another's (`human_confirmed` takes the
#: seat's `redirect.handoff_confirmed` actor). So the sites are PINNED, by
#: hand, per migration file, and E4 holds the pin to the text: every
#: migration that NAMES THE HUMAN ACTOR TYPE (the SQL constant `'human'`, not
#: the start of `'human''s …'`, or the JSON text `"human"`) or STAGES OR SEALS
#: AN EVENT itself (`INSERT INTO spine.event_staging` / `spine.events`) must
#: be here, with both counts exact; and every literal named here must appear
#: in its file and be classified by the ledger. A new migration of either
#: kind, or a changed count, is red until a human reads it and says which
#: literals it seals with a human actor.
#:
#: file -> (human-type constants, staging/sealing INSERTs, literals the file
#: seals with a HUMAN actor)
SQL_HUMAN_ACTOR_SITES = {
    # 0002's CHECK vocabulary (`actor_type IN ('human', …)`): seals nothing.
    "0002_sealed_store.sql": (1, 0, frozenset()),
    # The governed emergency handoff. Eight mentions: five checks of an
    # actor already sealed and three builders — `eh_artifact_prepare`'s
    # `ratification_proof` (the ratifying operator, `eh_actor`), staged by
    # `eh_artifact_record`; `eh_revocation_record` (`revoked_by`); and
    # `eh_episode_guard`'s `owner_claimed` (`eh_actor`), beside its
    # `human_confirmed`, which copies the seat's confirmation's `_actor` —
    # both staged by `eh_stage_capture` as `redirect.handoff_progress`. Its
    # fourth staging site, `redirect.contact_attempted`
    # (`eh_attempt_mirrors`), carries the worker's actor.
    "0127_governed_emergency_handoff.sql": (8, 4, frozenset({
        "emergency_handoff.artifact_ratified",
        "emergency_handoff.artifact_revoked",
        "redirect.handoff_progress",
    })),
    # `delivery.resent_on_ambiguity`, staged by a trigger with a
    # `system_job` actor: no human.
    "0130_an_ambiguous_send_reconciles_or_resends.sql": (0, 1, frozenset()),
    # (issue #651, 2026-11-25) the keeper of an appeal act's moment reads
    # the actor's type (`'human'`) to tell a seat's take-over from the
    # machine's route; it stages and seals nothing, so no literal here.
    "0143_an_appeal_act_follows_its_appeal.sql": (1, 0, frozenset()),
    # (issue #482, 2026-11-25) 0146 restates 0127's `eh_episode_guard` whole,
    # one condition changed, so it carries that function's two mentions:
    # the `owner_claimed` builder (`eh_actor`, the claiming seat) and the
    # `human_confirmed` check of an actor already sealed. It stages and
    # seals nothing itself and names no literal it seals: what the builder
    # makes is staged by 0127's `eh_stage_capture` as
    # `redirect.handoff_progress`, which is pinned under 0127 above.
    "0146_a_callback_ahead_of_the_clock_is_handed_to_a_human.sql": (
        2, 0, frozenset()),
    # (issue #696) the trigger guarding `spine.appeals.state = 'answered'`
    # reads `'human'` only (header comment + event_staging/events actor-type
    # checks); it stages and seals nothing, so no literal here.
    "0153_appeal_answered_requires_sealed_event.sql": (3, 0, frozenset()),
    # (issue #814) per-card appeal fence trigger on `spine.event_staging`
    # reads `'human'` only (header comment + `_actor->>'type' = 'human'`
    # guard); it stages and seals nothing, so no literal here.
    "0169_appeal_per_card_fence.sql": (2, 0, frozenset()),
    # 0178 restates 0127's `eh_page_fact`, which reads the actor of an answer
    # already staged; it stages and seals nothing, so no literal here.
    "0178_an_unanswered_emergency_page_reaches_the_backup.sql": (
        1, 0, frozenset()),
}
SQL_HUMAN_LITERALS = frozenset().union(
    *(lits for _h, _s, lits in SQL_HUMAN_ACTOR_SITES.values()))
MIGRATIONS = pathlib.Path(__file__).resolve().parents[3] / "db" / "migrations"
_HUMAN_TYPE = re.compile(r"""(?<!')'human'(?!')|"human\"""")
_STAGES = re.compile(
    r"INSERT\s+INTO\s+spine\s*\.\s*(?:event_staging|events)\b", re.I)


def _sql_sites(directory=MIGRATIONS):
    """Every migration (`*.sql`) in the migrations folder that names the human
    actor type or stages an event: name -> (human-type constants, staging
    INSERTs). A ledger file beside a migration is not a migration (issue 990)."""
    found = {}
    for path in sorted(directory.glob("*.sql")):
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        counts = (len(_HUMAN_TYPE.findall(text)), len(_STAGES.findall(text)))
        if any(counts):
            found[path.name] = counts
    return found


class EveryHumanLiteralIsClassified(unittest.TestCase):
    """E — the classification is complete, exclusive and fails CLOSED.

    No database. `HUMAN_ACT_LITERALS` (the fold's refusing set) and
    `MIXED_ACTOR_LITERALS` (`test_human_act_actor.py`, held complete against
    every PYTHON site that seals a human actor by that module's tooth two),
    with `SQL_HUMAN_LITERALS` (the migrations' own sites, pinned above and
    held to the migrations' text by E4), are together every literal a human
    can seal. Each must be a seat's act, a member's act, or the one literal
    both seal."""

    longMessage = False   # a failure prints our sentence (literals, files)

    def test_E4_every_migration_that_names_a_human_actor_is_pinned(self):
        found = _sql_sites()
        pinned = {name: (h, s) for name, (h, s, _l)
                  in SQL_HUMAN_ACTOR_SITES.items()}
        unpinned = sorted(set(found) - set(pinned))
        self.assertEqual(
            unpinned, [],
            "a migration names the human actor type or stages an event and "
            "is not in SQL_HUMAN_ACTOR_SITES: read it, and pin the literals "
            f"it seals with a human actor ({', '.join(unpinned)})")
        changed = sorted(n for n in pinned if found.get(n) != pinned[n])
        self.assertEqual(
            changed, [],
            "a pinned migration's count of human-type constants or staging "
            "INSERTs is not what was read by hand: read it again "
            f"({', '.join(changed)})")
        from packages.spine.statespec.model import CLOSED_LITERALS
        for name, (_h, _s, literals) in SQL_HUMAN_ACTOR_SITES.items():
            text = (MIGRATIONS / name).read_text(encoding="utf-8")
            for literal in sorted(literals):
                self.assertTrue(f"'{literal}'" in text,
                                f"{name} no longer names {literal}: the pin "
                                "is stale")
                self.assertTrue(literal in CLOSED_LITERALS,
                                f"{literal} is not in the closed table")

    def test_E1_every_literal_a_human_can_seal_is_classified(self):
        from packages.spine.tests.test_human_act_actor import (
            MIXED_ACTOR_LITERALS)
        humans = HUMAN_ACT_LITERALS | MIXED_ACTOR_LITERALS | SQL_HUMAN_LITERALS
        kinds = (ledger_mod.SEAT_ACT_LITERALS,
                 ledger_mod.MEMBER_ACT_LITERALS,
                 frozenset(ledger_mod.SPLIT_ACT_LITERALS))
        classified = frozenset().union(*kinds)
        unclassified = sorted(humans - classified)
        self.assertEqual(
            unclassified, [],
            "a literal a human can seal is classified as neither a seat's act "
            "nor a member's act in console/ledger.py — the ledger withholds "
            "its actor as `unclassified` until it is "
            f"({', '.join(unclassified)})")
        stray = sorted(classified - humans)
        self.assertEqual(
            stray, [],
            "console/ledger.py classifies a literal no human can seal "
            f"({', '.join(stray)})")
        for i, a in enumerate(kinds):
            for b in kinds[i + 1:]:
                self.assertEqual(a & b, frozenset(),
                                 "a literal is classified twice")
        self.assertEqual(MEMBER, set(ledger_mod.MEMBER_ACT_LITERALS))

    def test_E1_an_unclassified_human_act_is_withheld_not_named(self):
        kind = ledger_mod.actor_kind("x.not_yet_classified", "human",
                                     {"anything": 1})
        self.assertEqual(kind, "unclassified")
        self.assertFalse(ledger_mod.serves_actor_ref(kind))

    def test_C2_the_kind_never_reads_the_actor_value(self):
        # The rule's inputs are the literal, the actor TYPE and the payload's
        # keys. There is no actor value to pass: a seat named like a contact
        # and a member named like a seat cannot change the answer.
        import inspect
        self.assertEqual(
            list(inspect.signature(ledger_mod.actor_kind).parameters),
            ["literal", "actor_type", "payload"])
        for literal in sorted(ledger_mod.MEMBER_ACT_LITERALS):
            self.assertEqual(ledger_mod.actor_kind(literal, "human", {}),
                             "member")
        for literal in sorted(ledger_mod.SEAT_ACT_LITERALS):
            self.assertEqual(ledger_mod.actor_kind(literal, "human", {}),
                             "seat")

    def test_E3_the_split_literal_fails_closed(self):
        # her Yes, the seat's attestation, and a shape neither producer
        # writes (a renamed key): only the seat's shape is named.
        lit = "verification.confirmed"
        self.assertEqual(ledger_mod.actor_kind(
            lit, "human", {"class": 1, "leaf": 1, "ask_id": 1, "answer": 1}),
            "member")
        self.assertEqual(ledger_mod.actor_kind(
            lit, "human", {"class": 1, "leaf": 1, "reason_code": 1}), "seat")
        self.assertEqual(ledger_mod.actor_kind(
            lit, "human", {"class": 1, "leaf": 1}), "member")
        self.assertEqual(ledger_mod.actor_kind(
            lit, "human", {"reason_code": 1, "ask_id": 1}), "member")


if __name__ == "__main__":
    unittest.main()
