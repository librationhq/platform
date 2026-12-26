"""ANYONE CAN ASK A NAMED HUMAN (issue #528, slice 0 of #504).

A person with no account asks at `/ask` what the campus holds or did about
her; the campus's shield officer (or its named backup) reads her words in a
signed-in seat and answers with one of four classes; her page, held only by
her link, says waiting, escalated or the class's sentence, and never her
words or record content. Each answer is sealed card-less in the seat's name.
A request nobody answers is re-routed to the backup at its clock and paged
after hours through the existing page lane.

Every witness drives a public entry: her pages as a client holding no cookie
(`POST /ask`, `GET /ask/{token}`, `POST /ask/report`); the console routes as
signed-in fictional seats; the worker's beat with the window passed in (its
seam); the on-call's fictional pager (`FakeWire.sent`); the export of a
stranger's card. A clock runs out on the DATABASE's clock by construction:
the request's start is moved earlier through the owner connection, the one
direction the guard allows (the appeal clock's tests do the same), never by
waiting. Each failure named is in the unit's failure-mode list (AF-n).

Every identity, campus, seat, word and number here is fictional.
"""
import html
import json
import logging
import os
import pathlib
import re
import shutil
import sys
import tempfile
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT                              # Meridian Ridge (0001 seed)
T2 = "00000000-0000-4000-8000-0000000052a8"     # a second fictional campus
OFFICER, BACKUP, PW = "shield-officer", "shield-backup", "meridian-sandbox"
APPROVER, ONCALL_SEAT = "dean-rivera", "ops-lead"
EP_ONCALL = "+12015550161"
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731
BUSINESS = lambda now: "business_hours"  # noqa: E731
LINK = re.compile(r'href="/ask/([A-Za-z0-9_-]{43})"')
WORDS = "What does the campus hold about me? I lived in fictional Loop Hall."
#: B1's two questions (REFUTATION-2): main's tripwire fires on both.
DISCLOSURE = ("Last year I told the campus I was raped. What did you do with "
              "my report?")
GAS = "Why was I not told about the gas leak in Hall C last week?"
SAFETY = "If this is an emergency, call 911 or campus safety now."


class FakeWire:
    """The fictional pager's receiving side (`sms.py`'s Protocol)."""

    wire = "fake"

    def __init__(self):
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


def _open(cls, *, roster=True, started=False):
    """The fictional campus on the class's own database (each class builds
    its own: `start_db()`), and, unless told not to, its on-call roster.
    `started`: the class built its database itself, in its own setup."""
    if not started:
        db_util.start_db()
    os.environ["SPINE_DATABASE_URL"] = db_util.DSN
    os.environ["SPINE_TENANT_ID"] = T1
    os.environ["SPINE_SESSION_SECRET"] = "test-session-secret-ask"
    from fastapi.testclient import TestClient

    from packages.spine.api.app import app
    cls.client = TestClient(app)
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    cls.conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
    if roster:
        r = cls.client.post("/api/console/session/login",
                            json={"handle": APPROVER, "password": PW})
        assert r.status_code == 200, r.text
        r = cls.client.put("/api/console/oncall/roster",
                           json={"primary_ref": ONCALL_SEAT,
                                 "primary_endpoint": EP_ONCALL})
        assert r.status_code == 200, r.text
    cls.client.cookies.clear()


class _Door(unittest.TestCase):
    """Shared helpers; no tests of its own."""

    @classmethod
    def setUpClass(cls):
        _open(cls)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        os.environ["SPINE_TENANT_ID"] = T1
        self.client.cookies.clear()

    # ── the record, by the owner connection ─────────────────────────────
    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _row(self, request_id, cols):
        return self._q(f"SELECT {cols} FROM spine.record_requests "
                       "WHERE tenant_id = %s AND request_id = %s",
                       T1, request_id)[0]

    def _count(self, table):
        return self._q(f"SELECT count(*) FROM {table} WHERE tenant_id = %s",
                       T1)[0][0]

    # ── her side, holding no cookie ─────────────────────────────────────
    def _ask(self, words, status=200):
        self.client.cookies.clear()
        r = self.client.post("/ask", data={"words": words})
        # her words are on a refused page: the failure names the status only
        self.assertEqual(r.status_code, status, "the ask door's status")
        return r

    def _asked(self, words=WORDS):
        """Her question filed: (token, request id, the page she was shown)."""
        r = self._ask(words)
        [token] = LINK.findall(r.text)
        [(request_id,)] = self._q(
            "SELECT request_id::text FROM spine.record_requests WHERE "
            "tenant_id = %s ORDER BY created_at DESC, request_id LIMIT 1", T1)
        return token, request_id, r.text

    def _her(self, token, status=200):
        self.client.cookies.clear()
        r = self.client.get(f"/ask/{token}")
        self.assertEqual(r.status_code, status, r.text)
        return r.text

    # ── the seat's side ─────────────────────────────────────────────────
    def _sign_in(self, handle=OFFICER):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _list(self, handle=OFFICER):
        self._sign_in(handle)
        r = self.client.get("/api/console/record-requests")
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _item(self, request_id, handle=OFFICER):
        [item] = [i for i in self._list(handle)["requests"]
                  if i["request_id"] == request_id]
        return item

    def _answer(self, request_id, answer_class, handle=OFFICER):
        self._sign_in(handle)
        r = self.client.post(f"/api/console/record-requests/{request_id}"
                             "/answer", json={"answer_class": answer_class})
        self.client.cookies.clear()
        return r

    def _pass(self, request_id, reason="may_concern_me", handle=OFFICER):
        self._sign_in(handle)
        r = self.client.post(f"/api/console/record-requests/{request_id}"
                             "/pass", json={"reason": reason})
        self.client.cookies.clear()
        return r

    def _beat(self, window=AFTER_HOURS, wire=None, sign=None, now=None):
        out = worker.beat(self.conn, tenant_id=T1,
                          adapter=wire if wire is not None else FakeWire(),
                          window_at=window, sign=sign, now=now)
        self.assertEqual(out["errors"], {}, out)
        return out

    def _age(self, request_id, minutes):
        """Her clock run out: her request's start moved earlier by the owner
        connection (the guard admits only earlier)."""
        self._q("UPDATE spine.record_requests SET created_at = created_at - "
                "make_interval(mins => %s) WHERE tenant_id = %s AND "
                "request_id = %s", minutes, T1, request_id)

    def _salts(self):
        """Every request's id and the salt its row holds (None when it holds
        none), by the owner connection. Read through `to_jsonb` so a row
        with no such column reads as holding none."""
        return [(rid, bytes.fromhex(s[2:]) if s else None) for rid, s in
                self._q("SELECT r.request_id::text, "
                        "to_jsonb(r)->>'seal_salt' FROM spine.record_requests "
                        "r WHERE r.tenant_id = %s", T1)]

    def _leave(self, handle):
        """The seat leaves (`active` false, 0092: "a seat that has left
        holds nothing"), as the appeal holder's tests make one leave; it
        returns when the test ends."""
        self._q("UPDATE spine.operators SET active = false WHERE "
                "tenant_id = %s AND handle = %s", T1, handle)
        self.addCleanup(self._return, handle)

    def _return(self, handle):
        self._q("UPDATE spine.operators SET active = true WHERE "
                "tenant_id = %s AND handle = %s", T1, handle)

    def _subject(self, request_id, kind="record_request_unanswered"):
        """The page lane's subject for this request: a commitment under its
        salt, never its id (`record_requests.page_subject`)."""
        from packages.spine.record_requests import page_subject
        return page_subject(dict(self._salts())[request_id], T1, kind,
                            request_id)

    def _tie(self, request_id):
        """The tie the officer's list serves for this request's seals."""
        return self._item(request_id)["seal_ref"]

    def _staged_answers(self):
        return self._q(
            "SELECT card_id, payload FROM spine.event_staging WHERE "
            "tenant_id = %s AND literal = 'access.door_answered' "
            "ORDER BY created_at, staging_seq", T1)


def _sentence(key):
    from packages.spine.api.ask_door import ASK_DRAFTS
    return ASK_DRAFTS[key]


# ── AF-13, AF-18, AF-19, AF-21: the stranger asks, the officer answers ──────
class Seat(_Door):

    def test_a_stranger_asks_and_the_shield_officer_answers(self):
        """T0-1 (items 3, 12, 13). A stranger with no cookie asks; the
        officer reads her words (no contact: none was collected) and answers;
        her link shows each state's sentence and never her words.
        Rests on: `/ask` takes only `words` (no other field is read)."""
        token, rid, shown = self._asked()
        self.assertIn(_sentence("N-9"), shown)
        page = self._her(token)
        self.assertIn(_sentence("N-10"), page)
        self.assertNotIn(WORDS, page, "her words are served at her link")
        item = self._item(rid)
        self.assertEqual(item["words"], WORDS)
        self.assertEqual(item["state"], "waiting")
        self.assertFalse(any("contact" in k for k in item),
                         "the seat is shown a contact nobody collected")
        r = self._answer(rid, "proofing_needed")
        self.assertEqual(r.status_code, 200, r.text)
        page = html.unescape(self._her(token))
        self.assertIn(_sentence("A-1"), page)
        self.assertIn("{the office's hours}", page, "A-1's slot is hidden")
        self.assertIn(
            "{a way to reach the office for a person who cannot phone or "
            "visit}", page)
        self.assertIn(item["reference"], page, "the number at the top")
        self.assertLess(page.index(item["reference"]),
                        page.index(_sentence("A-1")))
        self.assertNotIn(WORDS, page)
        self.assertNotIn(OFFICER, page, "her page names a seat")
        r = self._answer(rid, "answered_after_proof")
        self.assertEqual(r.status_code, 200, r.text)
        page = self._her(token)
        self.assertIn(_sentence("A-2"), page)
        self.assertNotIn(_sentence("A-1"), page)
        self.assertNotIn(WORDS, page)

    def test_each_final_class_shows_its_own_sentence_only(self):
        """AF-18: the closed set, each class its one sentence."""
        for cls, key in (("not_proved", "A-3"), ("not_a_record_request",
                                                  "A-4")):
            with self.subTest(cls=cls):
                token, rid, _ = self._asked(f"{WORDS} ({cls})")
                self.assertEqual(self._answer(rid, cls).status_code, 200)
                page = self._her(token)
                self.assertIn(_sentence(key), page)
                others = {"A-1", "A-2", "A-3", "A-4", "N-10", "N-11"} - {key}
                self.assertEqual(
                    [k for k in sorted(others) if _sentence(k) in page], [])
                if key == "A-3":
                    self.assertIn("{what would prove who you are}", page)

    def test_a_final_answer_is_given_once(self):
        """AF-22."""
        _token, rid, _ = self._asked(f"{WORDS} (once)")
        self.assertEqual(self._answer(rid, "not_proved").status_code, 200)
        again = self._answer(rid, "answered_after_proof", BACKUP)
        self.assertEqual(again.status_code, 409, again.text)
        late = self._answer(rid, "proofing_needed")
        self.assertEqual(late.status_code, 409, late.text)
        self.assertEqual(self._row(rid, "final_class, final_by"),
                         ("not_proved", OFFICER))

    def test_after_a_pass_the_officer_cannot_answer(self):
        """Item 4 (AF-14, AF-31): the officer passes a request to the backup
        by a recorded act with a reason, sealed in her own name; it never
        returns to her; the backup answers it."""
        token, rid, _ = self._asked(f"{WORDS} (about the officer)")
        r = self._pass(rid)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertIn(_sentence("N-11"), self._her(token))
        refused = self._answer(rid, "not_proved")
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertIn("does not return", refused.json()["detail"])
        self.assertEqual(self._pass(rid).status_code, 409)
        self.assertEqual(self._pass(rid, handle=BACKUP).status_code, 409)
        self.assertEqual(self._row(rid, "routed_to, passed_by, pass_reason"),
                         ("shield_backup", OFFICER, "may_concern_me"))
        seal = self._staged_answers()[-1]
        # the reason stays in her row (above); the seal says only that the
        # officer passed this request, by its commitment, to the backup
        self.assertEqual(seal, (None, {
            "scope": "record_request", "request_ref": self._tie(rid),
            "passed_to": "shield_backup",
            "_actor": {"type": "human", "ref": OFFICER}}))
        ok = self._answer(rid, "not_proved", BACKUP)
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertIn(_sentence("A-3"), self._her(token))


# ── AF-29, AF-30, AF-11: who reads ──────────────────────────────────────────
class Console(_Door):

    def test_only_a_shield_seat_reads_requests(self):
        """T0-2: an approver, a zoned approver and the on-call seat get one
        fixed 403; no session gets 401; both shield seats read every request
        from filing."""
        from packages.spine.api.record_requests_api import NOT_A_SHIELD_SEAT
        _token, rid, _ = self._asked(f"{WORDS} (who reads)")
        for handle in (APPROVER, ONCALL_SEAT, "r-okafor"):
            with self.subTest(handle=handle):
                self._sign_in(handle)
                r = self.client.get("/api/console/record-requests")
                self.assertEqual((r.status_code, r.json()),
                                 (403, {"detail": NOT_A_SHIELD_SEAT}))
                r = self.client.post(
                    f"/api/console/record-requests/{rid}/answer",
                    json={"answer_class": "not_proved"})
                self.assertEqual((r.status_code, r.json()),
                                 (403, {"detail": NOT_A_SHIELD_SEAT}))
        self.client.cookies.clear()
        self.assertEqual(
            self.client.get("/api/console/record-requests").status_code, 401)
        self.assertEqual(self._item(rid, OFFICER)["words"],
                         self._item(rid, BACKUP)["words"])
        self.assertIsNone(self._row(rid, "final_class")[0])

    def test_the_list_labels_the_reference_as_not_proof(self):
        """Item 11 (AF-11)."""
        self.assertIn("never proof of identity",
                      self._list()["reference_is"])

    def test_another_campus_cannot_see_or_answer(self):
        """AF-30: a request of another campus is neither listed nor
        answerable here: the flat miss."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, 'ask-two', "
                        "'Ask Two College', true) ON CONFLICT DO NOTHING",
                        (T2,))
        os.environ["SPINE_TENANT_ID"] = T2
        try:
            r = self._ask(f"{WORDS} (campus two)")
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        self.assertEqual(len(LINK.findall(r.text)), 1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T2,))
            cur.execute("SELECT request_id::text FROM spine.record_requests "
                        "WHERE tenant_id = %s", (T2,))
            [(theirs,)] = cur.fetchall()
        self.assertNotIn(theirs, [i["request_id"]
                                  for i in self._list()["requests"]])
        r = self._answer(theirs, "not_proved")
        self.assertEqual(r.status_code, 404, r.text)


# ── AF-16, AF-20, AF-21: the seal ───────────────────────────────────────────
class Seal(_Door):

    def test_the_answer_is_sealed_in_the_seats_name(self):
        """T0-1's seal and item 7: one card-less `access.door_answered`, the
        seat its human actor, `request_ref`, no `proofed_ref`; it folds."""
        from packages.spine.store.fold import fold_staging
        _token, rid, _ = self._asked(f"{WORDS} (sealed)")
        tie = self._tie(rid)
        fold_staging(self.conn, tenant_id=T1)
        self.assertEqual(self._answer(rid, "proofing_needed").status_code,
                         200)
        sealed = [s for s in self._staged_answers()
                  if s[1].get("request_ref") == tie]
        self.assertEqual(len(sealed), 1, "the seat's answer was not sealed")
        [(card, payload)] = sealed
        self.assertIsNone(card)
        self.assertEqual(payload, {
            "scope": "record_request", "request_ref": tie,
            "answer_class": "proofing_needed",
            "_actor": {"type": "human", "ref": OFFICER}})
        self.assertEqual(fold_staging(self.conn, tenant_id=T1),
                         {"sealed": 1, "quarantined": 0})
        self.assertEqual(self._q(
            "SELECT actor_type, actor_ref, card_id FROM spine.events WHERE "
            "tenant_id = %s AND literal = 'access.door_answered' AND "
            "payload->>'request_ref' = %s", T1, tie),
            [("human", OFFICER, None)])

    def test_the_seal_has_no_proofed_ref(self):
        """Item 7: no answer class claims a proof the system never held."""
        _token, rid, _ = self._asked(f"{WORDS} (no proof claimed)")
        self._answer(rid, "answered_after_proof")
        self.assertEqual([p for _c, p in self._staged_answers()
                          if "proofed_ref" in p], [])

    def test_a_strangers_export_carries_no_words_no_contact_and_no_link(self):
        """T0-4 (P5-H6 as a test): two requests of one person, two answers,
        then the export of a stranger's card after a checkpoint. It carries
        both answers card-less in the seat's name, no words, no contact she
        typed, and no value equal across the two but the scope.
        Rests on: a card-less seal reaches every card's export (P5-H6)."""
        contact = "+12015550142"
        first = f"What do you hold about me? Text me at {contact}."
        second = f"Why was my record shared? My number is {contact}."
        t1, rid1, _ = self._asked(first)
        t2, rid2, _ = self._asked(second)
        stranger = self.client.post("/api/reports", json={
            "content_text": "The fictional bench by the Annex is broken."})
        self.assertEqual(stranger.status_code, 200, stranger.text)
        self.assertEqual(self._answer(rid1, "proofing_needed").status_code,
                         200)
        self.assertEqual(self._answer(rid2, "not_proved").status_code, 200)
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-ask-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        self._beat(sign=sign)
        self._sign_in(APPROVER)
        served = self.client.get(
            f"/api/console/cards/{stranger.json()['card_id']}/export")
        self.client.cookies.clear()
        self.assertEqual(served.status_code, 200, served.text)
        answers = [e for e in served.json()["events"]
                   if e["literal"] == "access.door_answered"
                   and e["payload"].get("request_ref") in
                   (self._tie(rid1), self._tie(rid2))]
        self.assertEqual(len(answers), 2, "the answers are not exported")
        self.assertTrue(all(e["card_id"] is None for e in answers))
        self.assertEqual({e["actor_ref"] for e in answers}, {OFFICER})
        self.assertEqual({k for e in answers for k in e["payload"]},
                         {"scope", "request_ref", "answer_class"})
        for needle in (contact, first, second, "Text me at"):
            self.assertNotIn(needle, served.text)
        # her two links, compared without printing either
        self.assertEqual([n for n, link in (("first", t1), ("second", t2))
                          if link in served.text], [],
                         "the export carries her link")
        a, b = (e["payload"] for e in answers)
        self.assertEqual([k for k in a if a[k] == b.get(k)], ["scope"])

    def test_no_cards_ledger_lists_a_cardless_seal_or_serves_its_values(self):
        """Item 14 (the ledger's census, `console/ledger.py`): the seat's
        answer and pass are sealed card-less, and the console's two ledger
        reads are card-scoped, so a stranger's card's ledger, read by
        operational seats (`APPROVER` and `ONCALL_SEAT`), lists neither seal.
        Under Ruling 140 (#2697), `OFFICER` is refused HTTP 403 (`shield_seat`)
        on both operational ledger reads and receives none of those values.
        Their one trace on an operational read is the tenant chain's count,
        which walks them. No value either seal carries (the request's id, her
        short reference, the class, the pass's reason or its seat) is served.
        Rests on: the ledger serves a payload's keys, never its values, and
        lists only the card's own rows."""
        from packages.spine.record_requests import ref
        from packages.spine.store.fold import fold_staging
        _t1, rid1, _ = self._asked(f"{WORDS} (the ledger, one)")
        _t2, rid2, _ = self._asked(f"{WORDS} (the ledger, two)")
        stranger = self.client.post("/api/reports", json={
            "content_text": "The fictional Annex door closer is loose."})
        self.assertEqual(stranger.status_code, 200, stranger.text)
        card = stranger.json()["card_id"]
        self.assertEqual(self._answer(rid1, "not_proved").status_code, 200)
        self.assertEqual(self._pass(rid2).status_code, 200)
        fold_staging(self.conn, tenant_id=T1)
        sealed = self._q(
            "SELECT count(*) FROM spine.events WHERE tenant_id = %s AND "
            "literal = 'access.door_answered' AND card_id IS NULL AND "
            "payload->>'request_ref' = ANY(%s)", T1,
            [self._tie(rid1), self._tie(rid2)])[0][0]
        self.assertEqual(sealed, 2, "the answer and the pass are not sealed")
        [(chain,)] = self._q("SELECT count(*) FROM spine.events WHERE "
                             "tenant_id = %s", T1)
        later = "2999-01-01T00:00:00+00:00"
        values = (rid1, rid2, ref(rid1), ref(rid2), self._tie(rid1),
                  self._tie(rid2), "request-of:", "not_proved",
                  "may_concern_me", "shield_backup", OFFICER)
        for handle in (APPROVER, ONCALL_SEAT):
            self._sign_in(handle)
            reads = {
                "ledger": self.client.get(
                    f"/api/console/cards/{card}/ledger"),
                "as-recorded": self.client.get(
                    f"/api/console/cards/{card}/ledger/as-recorded",
                    params={"recorded_before": later})}
            self.client.cookies.clear()
            for name, r in reads.items():
                with self.subTest(seat=handle, read=name):
                    self.assertEqual(r.status_code, 200, r.text)
                    body = r.json()
                    self.assertEqual(
                        [e["literal"] for e in body["entries"]
                         if e["literal"] == "access.door_answered"], [],
                        "a card's ledger lists a card-less seal")
                    walked = (body["chain"] if name == "ledger"
                              else body["chain_at_read"])["entries"]
                    self.assertEqual(walked, chain,
                                     "the chain's count skips a seal")
                    self.assertEqual(
                        [v for v in values if v in r.text], [],
                        "a card's ledger serves a value a card-less seal "
                        "carries")
        # Ruling 140 (#2697): shield officer is refused 403 shield_seat on both
        # operational ledger reads and leaks none of the sealed values.
        self._sign_in(OFFICER)
        officer_reads = {
            "ledger": self.client.get(
                f"/api/console/cards/{card}/ledger"),
            "as-recorded": self.client.get(
                f"/api/console/cards/{card}/ledger/as-recorded",
                params={"recorded_before": later})}
        self.client.cookies.clear()
        for name, r in officer_reads.items():
            with self.subTest(seat=OFFICER, read=name):
                self.assertEqual(r.status_code, 403, r.text)
                detail = r.json()["detail"]
                self.assertEqual(detail["code"], "shield_seat")
                self.assertTrue(detail.get("message"))
                self.assertEqual(
                    [v for v in values if v in r.text], [],
                    "a refused shield-seat ledger read leaks a sealed value")


# ── AF-1 to AF-5: the emergency in the wrong door ───────────────────────────
class Emergency(_Door):

    def test_a_question_that_trips_the_wire_files_no_report(self):
        """Item 1 (F-1, built to its recommendation): B1's two questions
        file NO report and hold no card; the §5.8 guidance leads the page;
        her link is on that same page and opens her question."""
        from packages.spine.api import receipt_door
        for words in (DISCLOSURE, GAS):
            with self.subTest(words=words[:20]):
                self.assertTrue(tripwire_hit(words),
                                "fixture: main's tripwire must fire here")
                reports = self._count("spine.reports")
                cards = self._count("spine.cards")
                held = self._count("spine.intake_overflow")
                token, _rid, shown = self._asked(words)
                self.assertEqual(self._count("spine.reports"), reports,
                                 "a report was filed from her question")
                self.assertEqual(self._count("spine.cards"), cards)
                self.assertEqual(self._count("spine.intake_overflow"), held)
                body = shown[shown.index("<body"):]
                heading = body.index(receipt_door.DEFLECTION_HEADING)
                self.assertLess(body.index(SAFETY), heading)
                self.assertLess(heading, body.index(f"/ask/{token}"))
                self.assertIn(_sentence("N-9"), shown)
                from packages.spine.api.ask_door import CONTROL
                self.assertIn(CONTROL, shown)
                self.assertIn(_sentence("N-10"), self._her(token))

    def test_the_guidance_renders_when_the_request_cannot_be_written(self):
        """Item 2 (AF-4): the request insert fails; on a hit the deflection
        still renders, with the safety line and row 14's line, and no link
        to a request that does not exist."""
        from packages.spine import record_requests
        from packages.spine.api import ask_door, receipt_door
        before = self._count("spine.record_requests")
        with mock.patch.object(
                record_requests, "file_request",
                side_effect=psycopg.errors.CheckViolation("fictional")):
            r = self._ask(GAS, status=503)
        self.assertEqual(self._count("spine.record_requests"), before)
        body = r.text[r.text.index("<body"):]
        self.assertIn(receipt_door.DEFLECTION_HEADING, body,
                      "the guidance waited on the write")
        self.assertLess(body.index(SAFETY),
                        body.index(receipt_door.DEFLECTION_HEADING))
        self.assertIn(receipt_door.UNAVAILABLE, r.text)
        self.assertIn(ask_door.ROW_14, r.text)
        self.assertEqual(LINK.findall(r.text), [])
        self.assertNotIn("/ask/", r.text.replace("/ask/report", ""))
        with mock.patch.object(
                record_requests, "file_request",
                side_effect=psycopg.errors.CheckViolation("fictional")):
            r = self._ask(WORDS, status=503)
        self.assertNotIn(receipt_door.DEFLECTION_HEADING, r.text)
        self.assertIn(ask_door.ROW_14, r.text)

    def test_her_own_press_files_one_report_and_gives_her_its_receipt(self):
        """Item 1's control (AF-5): only her press posts her words to the
        report door; it files one report as the web door does, holds its
        card, seals the render, and hands her its receipt."""
        _token, _rid, shown = self._asked(GAS)
        [words] = re.findall(r'name=words value="([^"]*)"', shown)
        self.assertEqual(html.unescape(words), GAS)
        reports = self._count("spine.reports")
        self.client.cookies.clear()
        r = self.client.post("/ask/report", data={"words": GAS})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._count("spine.reports"), reports + 1)
        [(card, overlay, channel, ref)] = self._q(
            "SELECT r.card_id::text, c.overlay, r.source_channel, "
            "r.reporter_ref FROM spine.reports r JOIN spine.cards c ON "
            "c.tenant_id = r.tenant_id AND c.card_id = r.card_id WHERE "
            "r.tenant_id = %s ORDER BY r.received_at DESC LIMIT 1", T1)
        self.assertEqual((overlay, channel, ref),
                         ("contact_attempted", "member_web", None))
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'redirect.deflection_sealed'",
            T1, card), [(1,)])
        [receipt] = re.findall(r'href="/r/([A-Za-z0-9_-]{43})"', r.text)
        self.assertEqual(self.client.get(f"/r/{receipt}").status_code, 200)


# ── AF-7, AF-10, AF-12, AF-35: her link ─────────────────────────────────────
class Pages(_Door):

    def test_every_ask_response_carries_the_page_policy(self):
        """Item 10 and the slice's shared headers: no script, forms to this
        origin only, never framed, never indexed, no referrer, no cache."""
        from packages.spine.api import app as door
        from packages.spine.api.ask_door import HEADERS
        self.assertEqual({k: HEADERS[k] for k in door._PAGE_HEADERS},
                         door._PAGE_HEADERS)
        token, _rid, _ = self._asked(f"{WORDS} (headers)")
        self.client.cookies.clear()
        # each response by a label, never by its URL: one URL holds her link
        for name, r in (("the form", self.client.get("/ask")),
                        ("filed", self.client.post(
                            "/ask", data={"words": f"{WORDS} (h2)"})),
                        ("her page", self.client.get(f"/ask/{token}")),
                        ("refused link", self.client.get("/ask/" + "A" * 43)),
                        ("refused question", self.client.post(
                            "/ask", data={"words": " "}))):
            with self.subTest(response=name, status=r.status_code):
                self.assertEqual(
                    r.headers["content-security-policy"],
                    "default-src 'none'; style-src 'unsafe-inline'; "
                    "base-uri 'none'; form-action 'self'; "
                    "frame-ancestors 'none'")
                self.assertEqual(r.headers["x-robots-tag"],
                                 "noindex, nofollow, noarchive")
                self.assertEqual(r.headers["x-frame-options"], "DENY")
                self.assertEqual(r.headers["referrer-policy"], "no-referrer")
                self.assertEqual(r.headers["cache-control"], "no-store")
                self.assertTrue(r.text.startswith("<!doctype html>"))
                self.assertLess(r.text.index(SAFETY), r.text.index("<h1>"))
                self.assertNotIn("<script", r.text)
                self.assertNotIn(" action='http", r.text)

    def test_every_token_that_opens_nothing_gets_one_page(self):
        """T0-6 (AF-10): a wrong, a truncated, an over-long and another
        campus's token: identical bytes and status."""
        token, _rid, _ = self._asked(f"{WORDS} (oracle)")
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, 'ask-two', "
                        "'Ask Two College', true) ON CONFLICT DO NOTHING",
                        (T2,))
        os.environ["SPINE_TENANT_ID"] = T2
        try:
            [theirs] = LINK.findall(self._ask(f"{WORDS} (theirs)").text)
        finally:
            os.environ["SPINE_TENANT_ID"] = T1
        wrong = ("B" if token[0] != "B" else "C") + token[1:]
        answers = {}
        for name, t in (("wrong", wrong), ("truncated", token[:-1]),
                        ("long", token + "A"), ("campus two", theirs),
                        ("not ascii", token[:-1] + "é")):
            self.client.cookies.clear()
            r = self.client.get(f"/ask/{t}")
            answers[name] = (r.status_code, r.content)
        self.assertEqual(len(set(answers.values())), 1, answers.keys())
        status, body = next(iter(answers.values()))
        self.assertEqual(status, 404)
        self.assertIn(_sentence("N-12"), body.decode())
        self.assertEqual(self.client.get(f"/ask/{token}").status_code, 200)

    def test_no_token_in_any_column_or_log(self):
        """T0-7 (AF-12): her link's token is in no row of any table and in
        no log line; only its sha256 is stored.
        Rests on: the owner connection reads every row (it bypasses RLS)."""
        import hashlib
        records = []

        class Keep(logging.Handler):
            # the test client's own request log (`httpx`) is the visitor's
            # side, not the platform's; the platform's access log keeping
            # no `/ask/` path is OWED and named (AF-9)
            def emit(self, record):
                if not record.name.startswith(("httpx", "httpcore")):
                    records.append(self.format(record))
        keep = Keep()
        logging.getLogger().addHandler(keep)
        old = logging.getLogger().level
        logging.getLogger().setLevel(logging.DEBUG)
        try:
            token, rid, _ = self._asked(f"{WORDS} (stored)")
            self._her(token)
            self._answer(rid, "proofing_needed")
            self._her(token)
        finally:
            logging.getLogger().removeHandler(keep)
            logging.getLogger().setLevel(old)
        self.assertEqual([r for r in records if token in r], [])
        tables = self._q(
            "SELECT table_schema, table_name FROM information_schema.tables "
            "WHERE table_type = 'BASE TABLE' AND table_schema NOT IN "
            "('pg_catalog', 'information_schema')")
        self.assertGreater(len(tables), 50, "the tables are not being read")
        found = []
        for schema, table in tables:
            n = self._q(f'SELECT count(*) FROM "{schema}"."{table}" t '
                        "WHERE t::text LIKE %s", f"%{token}%")[0][0]
            if n:
                found.append(f"{schema}.{table}")
        self.assertEqual(found, [], "her link is stored")
        self.assertEqual(
            bytes(self._row(rid, "token_hash")[0]),
            hashlib.sha256(token.encode("ascii")).digest())


class NotFictional(_Door):
    """AF-35: on a campus that is not fictional no draft renders."""

    def test_a_campus_that_is_not_fictional_serves_no_draft(self):
        self._q("UPDATE spine.tenants SET synthetic = false "
                "WHERE tenant_id = %s", T1)
        try:
            self.client.cookies.clear()
            for r in (self.client.get("/ask"),
                      self.client.post("/ask", data={"words": WORDS}),
                      self.client.get("/ask/" + "A" * 43)):
                with self.subTest(url=str(r.url)[-6:]):
                    self.assertEqual(r.status_code, 404)
                    self.assertIn(SAFETY, r.text)
                    self.assertNotIn(_sentence("N-5"), r.text)
                    self.assertNotIn("DRAFT — not seated", r.text)
            self.assertEqual(self._count("spine.record_requests"), 0)
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true "
                    "WHERE tenant_id = %s", T1)


# ── AF-23 to AF-25, AF-15: the clock and the scrub ──────────────────────────
class Clock(_Door):

    def test_the_clock_reroutes_to_the_backup_and_her_page_says_so(self):
        """T0-3: before its clock runs out nothing moves; at 240 minutes the
        beat re-routes the request to the backup and marks it escalated; her
        page says it was passed to a second person; after hours one page
        reaches the on-call on the fake wire, and a second beat sends none.
        Rests on: the policy row is 240 minutes (the migration's)."""
        self.assertEqual(self._q(
            "SELECT value, version FROM spine.send_policy WHERE policy_key "
            "= 'record_request_answer_escalation'"), [({"minutes": 240}, 1)])
        token, rid, _ = self._asked(f"{WORDS} (silent seat)")
        self._age(rid, 239)
        self.assertNotIn("record_request_clock",
                         {k for k, v in self._beat(BUSINESS).items() if v})
        self.assertEqual(self._row(rid, "routed_to, escalated_at IS NULL"),
                         ("shield_officer", True))
        self._age(rid, 2)
        out = self._beat(BUSINESS)
        self.assertEqual(out["record_request_clock"], {"escalated": 1})
        self.assertEqual(self._row(rid, "routed_to, clock_minutes, "
                                        "clock_version"),
                         ("shield_backup", 240, 1))
        self.assertIn(_sentence("N-11"), self._her(token))
        self.assertEqual(self._item(rid, BACKUP)["state"], "escalated")
        wire = FakeWire()
        out = self._beat(AFTER_HOURS, wire)
        [page] = self._q("SELECT page_id::text FROM spine.pages WHERE "
                         "tenant_id = %s AND subject_kind = "
                         "'record_request_unanswered' AND subject_id = %s",
                         T1, self._subject(rid))
        self.assertEqual([s[0] for s in wire.sent
                          if f"(ref {page[0]})" in s[1]], [EP_ONCALL])
        self.assertNotIn(WORDS, json.dumps(wire.sent))
        again = FakeWire()
        self._beat(AFTER_HOURS, again)
        self.assertEqual([s for s in again.sent if page[0] in s[1]], [])

    def test_in_business_hours_no_page(self):
        """F-2's recommendation, the appeals' gate: an escalated request is
        listed but pages nobody while the campus is open."""
        _token, rid, _ = self._asked(f"{WORDS} (daytime)")
        self._age(rid, 241)
        out = self._beat(BUSINESS)
        self.assertEqual(out["page"].get("reason"), "window_open")
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
            "subject_id = %s", T1, self._subject(rid)), [(0,)])

    def test_no_page_for_a_request_answered_after_the_arms_read(self):
        """AF-25: an answer that commits between the page arm's read and its
        page wins: no page is written. The interleaving is placed by a hook
        on the lane's one-page writer, never by a wait."""
        from packages.spine import paging
        _token, rid, _ = self._asked(f"{WORDS} (raced)")
        self._age(rid, 241)
        self._beat(BUSINESS)
        real = paging._page
        hooked = []

        def answered_first(conn, **kw):
            if (kw.get("request_id") == rid
                    or any(r == rid
                           for r, _s in (kw.get("record_requests") or ()))):
                hooked.append(1)
                self.assertEqual(self._answer(rid, "not_proved").status_code,
                                 200)
            return real(conn, **kw)
        with mock.patch.object(paging, "_page", side_effect=answered_first):
            self._beat(AFTER_HOURS)
        self.assertTrue(hooked, "the race was never placed")
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
            "subject_id = %s", T1, self._subject(rid)), [(0,)])
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.record_request_page_items WHERE "
            "tenant_id = %s AND subject_id = %s", T1, self._subject(rid)),
            [(0,)])

    def test_an_interim_request_past_its_maximum_age_has_no_words(self):
        """Item 5 (T0-8, AF-15): her words go at her request plus 90 days
        whatever the state; the interim answer and the row are kept; at 89
        days they are still held."""
        token, rid, _ = self._asked(f"{WORDS} (kept too long)")
        self._answer(rid, "proofing_needed")
        self._age(rid, 89 * 24 * 60)
        self._beat(BUSINESS)
        self.assertEqual(self._row(rid, "words IS NOT NULL")[0], True)
        self._age(rid, 2 * 24 * 60)
        out = self._beat(BUSINESS)
        self.assertEqual(out["record_request_clock"].get("scrubbed"), 1)
        self.assertEqual(
            self._row(rid, "words, words_key, interim_class, "
                           "words_scrubbed_at IS NOT NULL"),
            (None, None, "proofing_needed", True))
        self.assertIn(_sentence("A-1"), self._her(token))
        item = self._item(rid)
        self.assertEqual((item["words"], item["words_removed"]), (None, True))

    def test_a_final_answer_plus_retention_removes_the_words(self):
        """Item 5's other arm: a final answer plus 30 days."""
        _token, rid, _ = self._asked(f"{WORDS} (answered long ago)")
        self._answer(rid, "not_a_record_request")
        self._q("UPDATE spine.record_requests SET created_at = created_at - "
                "interval '40 days', final_at = final_at - interval '29 days' "
                "WHERE tenant_id = %s AND request_id = %s", T1, rid)
        self._beat(BUSINESS)
        self.assertEqual(self._row(rid, "words IS NOT NULL")[0], True)
        self._q("UPDATE spine.record_requests SET final_at = final_at - "
                "interval '2 days' WHERE tenant_id = %s AND request_id = %s",
                T1, rid)
        self._beat(BUSINESS)
        self.assertEqual(self._row(rid, "words, final_class"),
                         (None, "not_a_record_request"))


class NoOncall(_Door):
    """AF-24's last clause: a campus with no on-call contact pages nobody
    and says so (issue #922)."""

    @classmethod
    def setUpClass(cls):
        _open(cls, roster=False)

    def test_no_oncall_contact_pages_nobody_and_says_so(self):
        _token, rid, _ = self._asked(f"{WORDS} (nobody on call)")
        self._age(rid, 241)
        out = self._beat(AFTER_HOURS)
        self.assertEqual(out["record_request_clock"], {"escalated": 1})
        self.assertEqual(out["page"].get("unconfigured"), "oncall_contact")
        self.assertEqual(self._count("spine.pages"), 0)


# ── AF-26 to AF-28: floods ──────────────────────────────────────────────────
class _Flooding(_Door):
    """A flood episode is campus-wide state: each class below builds its
    own database, so no test's requests count toward another's hour."""

    def _flood(self, n, tag):
        return [self._asked(f"Fictional junk question {tag} number {i}.")
                for i in range(n)]


class Fold(_Flooding):

    def test_identical_words_fold_into_the_open_request(self):
        """Item 6, first bullet, as round two's decision B reads it: identical
        words inside the window are one GROUP for the seat, with a count;
        each request keeps its own words and its own page (it reads N-10, as
        a fresh request does)."""
        first, rid, _ = self._asked(f"{WORDS} (asked twice)")
        second, rid2, _ = self._asked(f"{WORDS} (asked twice)")
        self.assertNotEqual(first, second, "one link handed to two people")
        ids = [i["request_id"] for i in self._list()["requests"]]
        self.assertIn(rid, ids)
        self.assertNotIn(rid2, ids)
        item = self._item(rid)
        self.assertEqual(item["folded_count"], 1)
        self.assertEqual([f["request_id"] for f in item["folded"]], [rid2])
        words, into = self._row(rid2, "words, folded_into::text")
        self.assertEqual((words == f"{WORDS} (asked twice)", into),
                         (True, rid), "a grouped request lost its own words")
        self.assertIn(_sentence("N-10"), self._her(second))

    def test_a_folded_asker_never_reads_another_persons_proof(self):
        """AF-27, as decision B reads it: the first request's `not_proved` is
        about one person; the request that shares its words reads only its
        own state, waiting (N-10)."""
        first, rid, _ = self._asked(f"{WORDS} (same words, two people)")
        second, _rid2, _ = self._asked(f"{WORDS} (same words, two people)")
        self._answer(rid, "not_proved")
        self.assertIn(_sentence("A-3"), self._her(first))
        page = self._her(second)
        self.assertIn(_sentence("N-10"), page)
        self.assertNotIn(_sentence("A-3"), page)
        self.assertNotIn(_sentence("A-1"), page)



class FloodPage(_Flooding):

    def test_a_flood_pages_once_until_a_seat_closes_it(self):
        """Item 6, second bullet (AF-28): past the hourly mark an episode
        opens and marks every new request; after hours it pages once, never
        again for that episode and never per marked request (the second beat
        moves only the beat's own clock, its seam); closed by a seat, the
        next surge pages anew.
        Rests on: `FLOOD_PER_HOUR` is 20 (PROVISIONAL)."""
        from packages.spine import record_requests
        self.assertEqual(record_requests.FLOOD_PER_HOUR, 20)
        asked = self._flood(22, "a")
        opener = asked[20][1]
        self.assertEqual(self._row(opener, "flood_opens, flood_of::text"),
                         (True, opener))
        self.assertEqual(self._row(asked[21][1], "flood_of::text")[0], opener)
        self.assertIsNone(self._row(asked[19][1], "flood_of")[0])
        for _t, rid, _ in asked[20:]:
            self._age(rid, 241)
        self._beat(AFTER_HOURS)
        # two hours later on the beat's own clock (its seam), still open
        from datetime import datetime, timedelta, timezone
        self._beat(AFTER_HOURS,
                   now=datetime.now(timezone.utc) + timedelta(hours=2))
        pages = self._q("SELECT subject_kind, subject_id::text FROM "
                        "spine.pages WHERE tenant_id = %s ORDER BY "
                        "subject_kind", T1)
        self.assertEqual(pages, [("record_request_flood",
                                  self._subject(opener,
                                                "record_request_flood"))])
        [flood] = self._list()["floods"]
        self.assertEqual((flood["flood_id"], flood["marked"]), (opener, 2))
        self._sign_in(BACKUP)
        r = self.client.post(f"/api/console/record-requests/floods/{opener}"
                             "/end",
                             json={"answer_all_not_a_record_request": False})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        later = self._flood(21, "b")
        self.assertEqual(self._row(later[0][1], "flood_opens, flood_of"),
                         (False, None))
        self.assertEqual(self._row(later[20][1], "flood_opens, flood_of::text"),
                         (True, later[20][1]))
        self._beat(AFTER_HOURS)
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
            "subject_kind = 'record_request_flood'", T1), [(2,)])

class FloodBulk(_Flooding):

    def test_one_bulk_answer_to_the_marked_set(self):
        """Item 6, third bullet: a seat gives the set the flood marked one
        recorded bulk `not_a_record_request` (one seal); a request it passed
        on is skipped; requests before the mark are untouched."""
        asked = self._flood(23, "c")
        opener = asked[20][1]
        [flood] = self._list()["floods"]
        self.assertEqual(self._pass(asked[22][1]).status_code, 200)
        self._sign_in(OFFICER)
        r = self.client.post(f"/api/console/record-requests/floods/{opener}"
                             "/end",
                             json={"answer_all_not_a_record_request": True})
        self.client.cookies.clear()
        self.assertEqual((r.status_code, r.json()["answered"]), (200, 2),
                         r.text)
        self.assertIn(_sentence("A-4"), self._her(asked[21][0]))
        self.assertIn(_sentence("N-11"), self._her(asked[22][0]))
        self.assertIn(_sentence("N-10"), self._her(asked[19][0]))
        [bulk] = [p for _c, p in self._staged_answers() if "flood_ref" in p]
        self.assertEqual(bulk, {
            "scope": "record_request", "flood_ref": flood["flood_ref"],
            "answer_class": "not_a_record_request", "count": 2,
            "_actor": {"type": "human", "ref": OFFICER}})


# ── AF-36 to AF-45: the seal carries a commitment, never her request's id ───
class Commitment(_Flooding):
    """Her short reference is the first 8 hex of the request id, and a
    card-less seal reaches every card's export, which any signed-in seat may
    take. So no seal carries the id, its reference, the pass's reason or the
    salt; only the two shield seats can tie a seal to its request, and after
    the scrub nobody can. (Booleans and labels only in every failure: no
    salt is printed.)"""

    def _export(self, card):
        self._sign_in(APPROVER)
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.client.cookies.clear()
        self.assertEqual(served.status_code, 200, served.text)
        return served

    def _scan(self, text, payloads, salts, *, refs=True):
        """What of any request a text carries: labels, never values."""
        import base64
        found = set()
        for rid, salt in salts:
            from packages.spine.record_requests import ref
            if rid in text or uuid.UUID(rid).hex in text:
                found.add("a request id")
            if refs and ref(rid) in payloads:
                found.add("a request's 8-hex reference")
            if salt and (salt.hex() in text
                         or base64.b64encode(salt).decode() in text
                         or base64.urlsafe_b64encode(salt).decode().rstrip(
                             "=") in text):
                found.add("a salt")
        for word, label in (("request-of:", "an old-form request ref"),
                            ("flood-of:", "an old-form flood ref"),
                            ("may_concern_me", "a pass's reason"),
                            ("pass_reason", "a pass's reason")):
            if word in text:
                found.add(label)
        return sorted(found)

    def test_no_export_carries_an_id_a_reference_a_reason_or_a_salt(self):
        """AF-36, AF-37, AF-38: an answer, a pass and its answer, an
        unanswered request paged after hours, a flood paged and bulk-
        answered; then `dean-rivera`, who holds no shield role, takes a
        stranger's card's export. No request id, no 8-hex reference in any
        seal's values, no pass reason, no salt; the pager's wire and her page
        carry none either. The flood's tie the officer reads is the bulk
        seal's."""
        # what this class's other tests staged or paged before this one
        seals0 = len(self._staged_answers())
        pages0 = self._q("SELECT count(*) FROM spine.pages WHERE tenant_id = "
                         "%s AND subject_kind LIKE 'record_request%%'", T1)[0][0]
        _tc, silent, _ = self._asked(f"{WORDS} (nobody answers)")
        self._age(silent, 241)
        stranger = self.client.post("/api/reports", json={
            "content_text": "The fictional Loop Hall mailroom door sticks."})
        self.assertEqual(stranger.status_code, 200, stranger.text)
        _ta, a, _ = self._asked(f"{WORDS} (answered)")
        tb, b, _ = self._asked(f"{WORDS} (passed on)")
        self.assertEqual(self._answer(a, "not_proved").status_code, 200)
        self.assertEqual(self._pass(b).status_code, 200)
        self.assertEqual(self._answer(b, "not_proved", BACKUP).status_code,
                         200)
        self._flood(21, "export")
        [(opener,)] = self._q("SELECT request_id::text FROM "
                              "spine.record_requests WHERE tenant_id = %s "
                              "AND flood_opens", T1)
        wire = FakeWire()
        self._beat(AFTER_HOURS, wire)
        [flood] = self._list()["floods"]
        tie = flood.get("flood_ref")
        self._sign_in(OFFICER)
        r = self.client.post(f"/api/console/record-requests/floods/{opener}"
                             "/end",
                             json={"answer_all_not_a_record_request": True})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-ask-tsa-")
        self.addCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})
        self._beat(BUSINESS, sign=sign)
        served = self._export(stranger.json()["card_id"])
        events = served.json()["events"]
        mine = [e for e in events if e["literal"] == "access.door_answered"
                and e["payload"].get("scope") == "record_request"]
        self.assertEqual(len(mine), seals0 + 4, "the answer, the pass, its "
                         "answer and "
                         "the bulk answer are not all exported")
        paged = [e for e in events if e["literal"] == "page.sent"
                 and e["payload"].get("subject_kind") in (
                     "record_request_unanswered", "record_request_flood")]
        self.assertEqual(len(paged), pages0 + 2,
                         "the two pages are not exported")
        salts = self._salts()
        payloads = json.dumps([(e["payload"], e["actor_ref"])
                               for e in events])
        self.assertEqual(self._scan(served.text, payloads, salts), [],
                         "the export carries what ties a seal to her")
        self.assertEqual([k for e in mine for k in e["payload"]
                          if k == "pass_reason"], [])
        [bulk] = [e["payload"] for e in mine if "flood_ref" in e["payload"]]
        self.assertTrue(tie is not None and bulk["flood_ref"] == tie,
                        "the officer's read does not tie the flood to its "
                        "bulk seal")
        sent = json.dumps(wire.sent)
        self.assertEqual(self._scan(sent, sent, salts), [],
                         "a page's body carries what ties it to her")
        self.assertEqual(self._scan(self._her(tb), "", salts, refs=False),
                         [], "her page carries a salt or an id")
        # the published verifier, in its own process, the CA and the head
        # pinned, verifies this export, which carries the new seals and pages
        import subprocess
        from packages.spine.tests.test_third_party_verifier import VERIFIER
        [(head_seq, head_hash)] = self._q(
            "SELECT head_seq, head_hash FROM spine.chain_state WHERE "
            "tenant_id = %s", T1)
        path = os.path.join(tsa, "proof.json")
        with open(path, "wb") as f:
            f.write(served.content)
        skeptic = subprocess.run(
            [sys.executable, VERIFIER, path, "--ca",
             os.path.join(tsa, "ca.crt"),
             "--head", f"{head_seq}:{bytes(head_hash).hex()}"],
            capture_output=True, text=True, timeout=600)
        self.assertEqual(skeptic.returncode, 0,
                         skeptic.stdout + skeptic.stderr)
        self.assertTrue(skeptic.stdout.startswith("GREEN:"), skeptic.stdout)

    def test_the_shield_officer_ties_each_request_to_its_seal(self):
        """AF-38 to AF-41: both shield seats read each request's `seal_ref`,
        equal to its one seal's; every `seal_ref` differs; the list carries
        no salt; no seal is the commitment made with an empty salt."""
        from packages.spine import record_requests as rr
        _t, a, _ = self._asked(f"{WORDS} (tied, one)")
        _t, b, _ = self._asked(f"{WORDS} (tied, two)")
        self.assertEqual(self._answer(a, "proofing_needed").status_code, 200)
        self.assertEqual(self._pass(b).status_code, 200)
        staged = [p for _c, p in self._staged_answers()]
        self._sign_in(OFFICER)
        listed = self.client.get("/api/console/record-requests")
        self.client.cookies.clear()
        self.assertEqual(listed.status_code, 200)
        items = {i["request_id"]: i for i in listed.json()["requests"]}
        for rid in (a, b):
            with self.subTest(request=("one", "two")[(a, b).index(rid)]):
                tie = items[rid].get("seal_ref")
                self.assertIsNotNone(tie, "the seat is served no tie")
                self.assertEqual(
                    len([p for p in staged if p.get("request_ref") == tie]),
                    1, "the tie opens no seal, or more than one")
                self.assertEqual(self._item(rid, BACKUP)["seal_ref"], tie)
                self.assertNotEqual(rr.seal_ref(b"", T1, rid), tie,
                                    "the commitment opens without the salt")
        ties = [i["seal_ref"] for i in items.values()
                if i["seal_ref"] is not None]   # a scrubbed request: none
        self.assertEqual(len(set(ties)), len(ties),
                         "two requests share one commitment")
        self.assertEqual(
            [label for label in self._scan(listed.text, "", self._salts(),
                                           refs=False)
             if label == "a salt"], [], "the seats' list serves a salt")

    def test_after_the_scrub_the_seal_ties_to_nothing(self):
        """AF-42, AF-45: at the scrub the salt goes with her words, from her
        request and from the one folded into it; the list serves no tie; the
        sealed commitment matches nothing computed from what the database
        then holds. A request answered after its scrub seals a commitment
        that ties to nothing."""
        from packages.spine import record_requests as rr
        _t, rid, _ = self._asked(f"{WORDS} (kept, then let go)")
        _t, folded, _ = self._asked(f"{WORDS} (kept, then let go)")
        _t, late, _ = self._asked(f"{WORDS} (answered after its scrub)")
        self.assertEqual(self._answer(rid, "not_a_record_request").status_code,
                         200)
        tie = self._item(rid).get("seal_ref")
        self.assertIsNotNone(tie, "the seat is served no tie")
        for r in (rid, folded, late):
            self._age(r, 91 * 24 * 60)
        out = self._beat(BUSINESS)
        self.assertEqual(out["record_request_clock"].get("scrubbed"), 3,
                         "the scrub left a request's salt")
        held = dict(self._salts())
        self.assertEqual([r for r in (rid, folded, late) if held[r]], [],
                         "a salt survived the scrub")
        self.assertIsNone(self._item(rid)["seal_ref"],
                          "the list still ties a scrubbed request")
        self.assertEqual(self._answer(late, "not_proved").status_code, 200)
        sealed = [p["request_ref"] for _c, p in self._staged_answers()
                  if "request_ref" in p]
        opened = {rr.seal_ref(s or b"", T1, r) for r, s in self._salts()}
        self.assertEqual(len(sealed), 2)
        self.assertEqual([s for s in sealed if s in opened], [],
                         "a seal still opens against what the database holds")


# ── round two (#948): Buildout's decisions A to E ───────────────────────────
def _said(key):
    """A DRAFT sentence by its key, or a marker no page carries when the key
    is not written yet (so a witness is red by its assertion, not by a
    KeyError)."""
    from packages.spine.api.ask_door import ASK_DRAFTS
    return ASK_DRAFTS.get(key, f"<{key} is not written>")


def _states(page):
    """Which of her page's state sentences a page carries, by key."""
    return [k for k in ("N-10", "N-11", "N-13", "A-1", "A-2", "A-3", "A-4")
            if _said(k) in page]


class Clocks(_Flooding):
    """Decision A for floods and the page organ (AF-46, AF-47, AF-63)."""

    @classmethod
    def setUpClass(cls):
        # This class opens connections of its own (the lock test holds the
        # campus's lock on one and closes a flood on another), so it builds
        # its own database here, in its own setup, as the suite's guard reads
        # every class that connects (test_suite_integrity).
        db_util.start_db()
        _open(cls, started=True)

    def _open_flood(self):
        """The campus's open flood episode (the request that opened it)."""
        [(opener,)] = self._q("SELECT request_id::text FROM "
                              "spine.record_requests WHERE tenant_id = %s "
                              "AND flood_opens AND flood_closed_at IS NULL",
                              T1)
        return opener

    def _flood_and_hers(self, tag):
        self._flood(21, tag)
        opener = self._open_flood()
        token, rid, _ = self._asked(f"{WORDS} (inside the flood {tag})")
        self.assertEqual(self._row(rid, "flood_of::text")[0], opener,
                         "fixture: the episode did not mark her request")
        return opener, token, rid

    def _pages_of(self, subject):
        return self._q("SELECT count(*) FROM spine.pages WHERE tenant_id = "
                       "%s AND subject_id = %s", T1, subject)[0][0]

    def _close(self, opener, answer_all=False, handle=BACKUP):
        self._sign_in(handle)
        r = self.client.post(f"/api/console/record-requests/floods/{opener}"
                             "/end",
                             json={"answer_all_not_a_record_request":
                                   answer_all})
        self.client.cookies.clear()
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def test_a_request_inside_an_open_flood_escalates_and_pages_once_its_flood_closes(self):  # noqa: E501
        """AF-46 (R1-1; the break m05): a marked request keeps its clock.
        While its episode is open the episode pages once and the request is
        not paged one by one; once a seat closes the episode without the
        bulk answer, the request is paged on its own clock."""
        opener, token, rid = self._flood_and_hers("open")
        self._age(rid, 241)
        out = self._beat(AFTER_HOURS)
        self.assertEqual(out["record_request_clock"], {"escalated": 1},
                         "a request a flood marked has no clock")
        self.assertEqual(
            (self._pages_of(self._subject(rid)),
             self._pages_of(self._subject(opener, "record_request_flood"))),
            (0, 1), "the open episode did not page once, or paged her "
                    "request one by one")
        self._close(opener)
        self._beat(AFTER_HOURS)
        self.assertEqual(self._pages_of(self._subject(rid)), 1,
                         "closed without the bulk answer, the episode left "
                         "her request with no page")
        self.assertEqual(_states(self._her(token)), ["N-11"])

    def test_closing_a_flood_waits_for_the_campus_lock(self):
        """AF-47: a filing holds the campus's advisory lock while it decides
        whether a flood is open; the close takes the same lock, so neither
        acts on the other's half-done state. A second connection holds the
        lock (as a filing does); the close, which will not wait, is refused
        and closes nothing."""
        from packages.spine import record_requests as rr
        self._flood(21, "lock")
        opener = self._open_flood()
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        with holder.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (T1,))
            cur.execute("SELECT pg_advisory_xact_lock(hashtextextended("
                        "'record_requests:' || %s, 0))", (T1,))
        closer = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(closer.close)
        closer.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        closer.execute("SET lock_timeout = '100ms'")
        with self.assertRaises(psycopg.errors.LockNotAvailable,
                               msg="the close ran under a filing's lock"):
            rr.close_flood(closer, tenant_id=T1, flood_id=opener,
                           seat=BACKUP, answer_all=False)
        holder.rollback()
        self.assertIsNone(self._row(opener, "flood_closed_at")[0])
        self._close(opener)

    def test_an_error_in_the_record_arm_stops_no_other_page(self):
        """AF-63: the record arm raises on this beat (its subject function is
        made to fail); the quarantine arm, which runs after it, still pages,
        and the organ reports both what moved and the record arm's error."""
        from packages.spine.store.fold import fold_staging
        _token, rid, _ = self._asked(f"{WORDS} (the arm that fails)")
        self._age(rid, 241)
        # a human act staged with nobody's name: the fold quarantines it
        self._q("INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, NULL, 'access.door_answered', "
                "%s)", T1, json.dumps({"scope": "record_request",
                                       "answer_class": "not_proved"}))
        fold_staging(self.conn, tenant_id=T1)
        with mock.patch("packages.spine.paging.page_subject",
                        side_effect=RuntimeError("the record arm fails")):
            out = worker.beat(self.conn, tenant_id=T1, adapter=FakeWire(),
                              window_at=AFTER_HOURS)
        self.assertIn("page", out["errors"], "the arm's error was not told")
        self.assertEqual((out.get("page") or {}).get("quarantine_pages"), 1,
                         "an error in the record arm stopped the quarantine "
                         "arm's page")


class Seats(_Door):
    """Decision A for the seats (AF-48 to AF-52, AF-64)."""

    def test_a_pass_with_no_active_backup_is_refused_in_words(self):
        """AF-48 (R1-2): with no active backup the officer's pass is refused
        in a sentence she can read; her request stays hers, her page says a
        person has it, and she answers it."""
        from packages.spine.api.record_requests_api import REFUSED
        token, rid, _ = self._asked(f"{WORDS} (no backup to pass to)")
        self._leave(BACKUP)
        self.assertIs(self._list().get("second_seat"), False,
                      "the list does not say no backup can receive a pass")
        r = self._pass(rid)
        self.assertEqual((r.status_code, r.json().get("detail")),
                         (409, REFUSED.get("no_backup", "<not written>")))
        self.assertEqual(_states(self._her(token)), ["N-10"])
        self.assertEqual(self._answer(rid, "not_proved").status_code, 200)
        self.assertEqual(_states(self._her(token)), ["A-3"])

    def test_when_the_backup_leaves_the_officer_answers_again(self):
        """AF-49, AF-51: passed to an active backup, her page says a second
        person has it; the backup leaves; her page says a person has it, and
        the officer who passed it may answer it again."""
        token, rid, _ = self._asked(f"{WORDS} (the holder leaves)")
        self.assertEqual(self._pass(rid).status_code, 200)
        self.assertEqual(_states(self._her(token)), ["N-11"])
        self.assertEqual(self._answer(rid, "not_proved").status_code, 409)
        self._leave(BACKUP)
        self.assertEqual(_states(self._her(token)), ["N-10"],
                         "her page says a second person has it after that "
                         "person left")
        self.assertEqual(self._answer(rid, "not_proved").status_code, 200,
                         "no seat can answer a request whose holder left")

    def test_the_clock_routes_to_no_absent_backup(self):
        """AF-50: with no active backup the clock still marks the request
        escalated (its page goes out) and leaves it with the officer; her page
        never says a second person has it."""
        self._leave(BACKUP)
        token, rid, _ = self._asked(f"{WORDS} (the clock, no backup)")
        self._age(rid, 241)
        self.assertEqual(self._beat(BUSINESS)["record_request_clock"],
                         {"escalated": 1})
        self.assertEqual(
            self._row(rid, "routed_to, escalated_at IS NOT NULL"),
            ("shield_officer", True))
        self.assertEqual(_states(self._her(token)), ["N-10"])

    def test_with_no_shield_seat_her_page_says_what_is_true(self):
        """AF-51 (R1-3): with no active shield seat her page says her
        question is saved and nobody can read it yet (N-13, DRAFT), with
        row 14's seated line for help now; once a shield seat is active
        again, N-10."""
        from packages.spine.api.ask_door import ROW_14
        self._leave(OFFICER)
        self._leave(BACKUP)
        token, _rid, _ = self._asked(f"{WORDS} (nobody holds the role)")
        page = html.unescape(self._her(token))
        self.assertEqual(_states(page), ["N-13"])
        self.assertIn(ROW_14, page)
        self._return(OFFICER)
        self.assertEqual(_states(self._her(token)), ["N-10"])

    def test_with_no_shield_seat_the_on_call_is_paged_at_once_and_every_seat_sees_it(self):  # noqa: E501
        """AF-52: with no active shield seat, in business hours, the beat
        pages the on-call at once (one page, never a second), and an
        ordinary seat reads that page on the dispatch list."""
        self._leave(OFFICER)
        self._leave(BACKUP)
        _token, rid, _ = self._asked(f"{WORDS} (nobody can read it)")
        wire = FakeWire()
        self._beat(BUSINESS, wire)
        [(page_id, subject)] = self._q(
            "SELECT p.page_id::text, p.subject_id::text "
            "FROM spine.pages p "
            "JOIN spine.record_request_page_items i "
            "  ON i.tenant_id = p.tenant_id AND i.page_id = p.page_id "
            "WHERE p.tenant_id = %s "
            "  AND p.subject_kind = 'record_request_unanswered' "
            "  AND i.subject_id = %s",
            T1, self._subject(rid)) or [(None, None)]
        self.assertIsNotNone(page_id, "nobody was paged")
        self.assertEqual([s[0] for s in wire.sent
                          if f"(ref {page_id})" in s[1]], [EP_ONCALL])
        again = FakeWire()
        self._beat(BUSINESS, again)
        self.assertEqual([s for s in again.sent if page_id in s[1]], [])
        self._sign_in(APPROVER)
        lane = self.client.get("/api/console/dispatch")
        self.client.cookies.clear()
        self.assertEqual(lane.status_code, 200)
        self.assertIn(("record_request_unanswered", subject),
                      [(p["subject_kind"], p["subject_id"])
                       for p in lane.json()["pages"]])

    def test_a_pass_with_an_invisible_reason_is_refused(self):
        """The console's law for a reason, on the server's side: a pass whose
        reason is only invisible characters (U+200B), blank, or a word
        outside the closed set is refused before any write, and the request
        stays with the officer. (The route's body takes a closed set, so
        this held before the panel's gate was mended; it is the witness that
        keeps it held.)"""
        _token, rid, _ = self._asked(f"{WORDS} (an invisible reason)")
        for reason in ("\u200b", "", " ", "it concerns me"):
            with self.subTest(reason=repr(reason)):
                self._sign_in(OFFICER)
                r = self.client.post(
                    f"/api/console/record-requests/{rid}/pass",
                    json={"reason": reason})
                self.client.cookies.clear()
                self.assertEqual(r.status_code, 422)
        self.assertEqual(self._row(rid, "passed_at, routed_to"),
                         (None, "shield_officer"))

    def test_only_the_officer_passes(self):
        """AF-64 (the break m06): the backup's pass and an ordinary seat's
        are refused, each by its own sentence."""
        from packages.spine.api.record_requests_api import (
            NOT_A_SHIELD_SEAT, REFUSED)
        _token, rid, _ = self._asked(f"{WORDS} (who passes)")
        r = self._pass(rid, handle=BACKUP)
        self.assertEqual((r.status_code, r.json()["detail"]),
                         (409, REFUSED["officer_only"]))
        r = self._pass(rid, handle=APPROVER)
        self.assertEqual((r.status_code, r.json()["detail"]),
                         (403, NOT_A_SHIELD_SEAT))
        self.assertIsNone(self._row(rid, "passed_at")[0])


class Groups(_Door):
    """Decision B (AF-53 to AF-56): the fold is a grouping for the seats."""

    def test_a_request_with_her_words_reads_as_a_fresh_request(self):
        """AF-53 (R1-5): another person types her words; his page reads as a
        fresh request while hers is passed on, and still when hers is
        answered."""
        words = f"{WORDS} (the same words, typed by another)"
        mine, rid, _ = self._asked(words)
        self.assertEqual(self._pass(rid).status_code, 200)
        theirs, rid2, _ = self._asked(words)
        self.assertEqual(self._row(rid2, "folded_into::text")[0], rid,
                         "fixture: the two are not one group")
        self.assertEqual(_states(self._her(theirs)), ["N-10"])
        self.assertEqual(self._answer(rid, "not_proved", BACKUP).status_code,
                         200)
        self.assertEqual(_states(self._her(theirs)), ["N-10"])
        self.assertEqual(_states(self._her(mine)), ["A-3"])

    def test_each_request_of_a_group_is_answered_on_its_own_page(self):
        """AF-54 (R1-7): the group lists each request whole, with its own
        reference and tie; the seat answers the one whose number she gave,
        and only that page changes."""
        words = f"{WORDS} (asked again after a lost link)"
        first, rid, _ = self._asked(words)
        again, rid2, _ = self._asked(words)
        [member] = self._item(rid)["folded"]
        self.assertEqual(
            (member["request_id"], member.get("state"),
             member.get("seal_ref") is not None),
            (rid2, "waiting", True), "a grouped request is not listed whole")
        self.assertIn(member["reference"], self._her(again))
        self.assertEqual(
            self._answer(rid2, "answered_after_proof").status_code, 200)
        self.assertEqual(_states(self._her(again)), ["A-2"])
        self.assertEqual(_states(self._her(first)), ["N-10"])

    def test_a_grouped_request_has_its_own_clock_and_page(self):
        """AF-55: a grouped request's clock runs out on its own: it is
        escalated and paged after hours under its own subject."""
        words = f"{WORDS} (grouped, then silent)"
        _first, rid, _ = self._asked(words)
        again, rid2, _ = self._asked(words)
        self._age(rid2, 241)
        out = self._beat(AFTER_HOURS)
        self.assertEqual(out["record_request_clock"], {"escalated": 1})
        self.assertEqual(self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
            "subject_id = %s", T1, self._subject(rid2))[0][0], 1)
        self.assertEqual(_states(self._her(again)), ["N-11"])

    def test_the_same_words_after_the_window_stand_alone(self):
        """AF-56 (the break m04): inside 60 minutes the same words group;
        past them they stand alone, listed as their own item."""
        words = f"{WORDS} (the window)"
        _t, rid, _ = self._asked(words)
        self._age(rid, 59)
        _t, inside, _ = self._asked(words)
        self.assertEqual(self._row(inside, "folded_into::text")[0], rid)
        self._age(rid, 2)
        _t, after, _ = self._asked(words)
        self.assertIsNone(self._row(after, "folded_into")[0],
                          "the same words past the window joined a group")
        self.assertIn(after, [i["request_id"]
                              for i in self._list()["requests"]])


class WaitingFirst(_Door):
    """What waits for its answer is on the seats' list before what has one.
    The list's sizes are cut down, so that a few questions fill it."""

    def _sizes(self, **sizes):
        from packages.spine import record_requests
        for name, size in sizes.items():
            patch = mock.patch.object(record_requests, name, size)
            patch.start()
            self.addCleanup(patch.stop)

    def _same(self, n, tag):
        return [self._asked(f"{WORDS} ({tag})")[1] for _ in range(n)]

    def _answered(self, *request_ids, with_class="not_proved"):
        for rid in request_ids:
            self.assertEqual(self._answer(rid, with_class).status_code, 200)

    def _listed(self):
        """The list, each group as its requests' ids, once what waits is seen
        to come first and its number to be the campus's own."""
        body = self._list()
        groups = [[item, *item["folded"]] for item in body["requests"]]
        waits = [any(one["final_class"] is None for one in g) for g in groups]
        self.assertEqual(waits, sorted(waits, reverse=True),
                         "an answered group stands before a waiting one")
        self.assertEqual([(body["waiting"],)], self._q(
            "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s "
            "AND final_class IS NULL", T1))
        return [[one["request_id"] for one in g] for g in groups]

    def test_a_group_waits_while_any_request_in_it_waits(self):
        first, second = self._same(2, "the first of two is answered")
        self._answered(first)
        for i in range(2):
            self._answered(*self._same(1, f"newer and answered, {i}"))
        self._sizes(LIST_LIMIT=2)
        self.assertIn([first, second], self._listed())

    def test_inside_a_group_what_waits_comes_first(self):
        head, a, b, c, d = self._same(5, "five of one group")
        self._answered(head, a, b)
        self._answered(d, with_class="proofing_needed")
        self.assertIn([head, c, d, a, b], self._listed())
        self._sizes(FOLDED_LISTED=1)
        self.assertIn([head, c, d], self._listed())
        self.assertEqual(self._item(head)["folded_count"], 4)

    def test_the_sizes_for_what_is_answered_cut_nothing_that_waits(self):
        lone = [self._same(1, f"alone, {i}") for i in range(3)]
        group = self._same(4, "four of one group")
        self._sizes(LIST_LIMIT=1, FOLDED_LISTED=1)
        listed = self._listed()
        for ids in (*lone, group):
            self.assertIn(ids, listed)


class IdenticalFlood(_Flooding):

    def test_identical_questions_open_a_flood(self):
        """AF-57: twenty-one identical questions in an hour are one group for
        the seat, and the flood mark still counts each: the episode opens and
        marks the grouped ones."""
        asked = [self._asked("Fictional junk, the same every time.")
                 for _ in range(22)]
        opener = asked[20][1]
        self.assertEqual(self._row(opener, "flood_opens")[0], True,
                         "identical questions never open a flood")
        self.assertEqual(self._row(asked[21][1], "flood_of::text")[0],
                         opener)


class Bulk(_Flooding):

    def test_the_count_is_what_the_bulk_answer_answers(self):
        """AF-58 (R1-6): the episode marks the opener and three of hers; the
        officer answers one `proofing_needed` and passes one. The list read
        by the officer counts two unanswered; her bulk answer answers those
        two and no other; the interim answer and the pass stand."""
        junk = self._flood(21, "count")
        opener = junk[20][1]
        t1, r1, _ = self._asked(f"{WORDS} (marked, answered)")
        _t2, r2, _ = self._asked(f"{WORDS} (marked, passed)")
        _t3, r3, _ = self._asked(f"{WORDS} (marked, untouched)")
        self.assertEqual(self._answer(r1, "proofing_needed").status_code, 200)
        self.assertEqual(self._pass(r2).status_code, 200)
        [flood] = self._list(OFFICER)["floods"]
        self._sign_in(OFFICER)
        r = self.client.post(f"/api/console/record-requests/floods/{opener}"
                             "/end",
                             json={"answer_all_not_a_record_request": True})
        self.client.cookies.clear()
        self.assertEqual((r.status_code, r.json()["answered"],
                          flood["unanswered"]), (200, 2, 2))
        self.assertEqual(
            [self._row(x, "final_class")[0] for x in (r1, r2, r3, opener)],
            [None, None, "not_a_record_request", "not_a_record_request"])
        self.assertEqual(_states(self._her(t1)), ["A-1"])


class Refusals(_Door):
    """Decision D and item E4 (AF-60, AF-61, AF-67)."""

    def test_a_browser_question_at_the_limit_is_filed(self):
        """AF-60 (R1-4): 2,000 characters as her textarea counts them, sent
        with CR LF line breaks, is filed, and stored with one character per
        line break."""
        line = "Fictional words about Loop Hall and what I was told there. "
        text = ("\n".join([line * 3] * 10) + "y" * 2000)[:2000]
        r = self._ask(text.replace("\n", "\r\n"))
        self.assertEqual(len(LINK.findall(r.text)), 1)
        [(stored,)] = self._q(
            "SELECT words FROM spine.record_requests WHERE tenant_id = %s "
            "ORDER BY created_at DESC, request_id LIMIT 1", T1)
        self.assertTrue(stored == text, "her words were not stored as her "
                        "form counted them")

    def test_each_refusal_says_why_and_keeps_her_words(self):
        """AF-61: each refusal says why in a plain sentence and keeps her
        words in the field, so pressing again can succeed."""
        cases = (("empty", "   ", "it is empty", "   "),
                 ("too long", "z" * 2001, "longer than 2,000 characters",
                  "z" * 2001),
                 ("a null", "Fictional words\x00 about me.",
                  "a character this page cannot keep",
                  "Fictional words about me."))
        for name, words, why, kept in cases:
            with self.subTest(case=name):
                r = self._ask(words, status=422)
                page = html.unescape(r.text)
                self.assertTrue(why in page, f"the {name} refusal says not "
                                             "why")
                self.assertTrue(f">{kept}</textarea>" in page,
                                f"the {name} refusal lost her words")

    def test_the_report_presss_refusal_offers_no_false_form(self):
        """AF-67 (item E4): a press of the report control that carries no
        words files nothing and offers no form that would file a report
        under the label "Send my question"; it links to the ask page."""
        self.client.cookies.clear()
        r = self.client.post("/ask/report", data={"words": ""})
        self.assertEqual(r.status_code, 422)
        self.assertNotIn("<form", r.text)
        self.assertNotIn(_sentence("N-8"), r.text)
        self.assertIn('href="/ask"', r.text)
        self.assertEqual(self._count("spine.reports"), 0)


class DoorPolicy(_Door):
    """Item E1 (AF-62; the break m03) and round three's D1 (AF-76)."""

    def test_a_500_under_the_door_carries_the_policy_and_no_detail(self):
        """AF-76: a handler under `/ask` raises; the answer is a 500 that
        carries the six headers and no detail of the error."""
        from fastapi.testclient import TestClient

        from packages.spine.api import ask_door
        from packages.spine.api.app import app
        quiet = TestClient(app, raise_server_exceptions=False)
        self.addCleanup(quiet.close)
        with mock.patch.object(ask_door, "_file",
                               side_effect=RuntimeError("fictional fault")):
            r = quiet.post("/ask", data={"words": f"{WORDS} (a fault)"})
        self.assertEqual(r.status_code, 500)
        self.assertEqual({k: r.headers.get(k) for k in ask_door.HEADERS},
                         dict(ask_door.HEADERS), "the 500 lacks the policy")
        self.assertEqual(
            [w for w in ("fictional fault", "RuntimeError", "Traceback")
             if w in r.text], [], "the 500 carries the error's detail")

    def test_the_doors_error_still_reaches_the_servers_log(self):
        """Round three, the reviewer's s04: the door answers the 500 itself,
        and the error goes on past it to the server, which logs it. Held at
        the server's own boundary: a client that surfaces what the server
        raises receives the handler's error, not a quiet 500."""
        from fastapi.testclient import TestClient

        from packages.spine.api import ask_door
        from packages.spine.api.app import app
        loud = TestClient(app, raise_server_exceptions=True)
        self.addCleanup(loud.close)
        with mock.patch.object(ask_door, "_file",
                               side_effect=RuntimeError("fictional fault")):
            with self.assertRaises(RuntimeError,
                                   msg="the door swallowed the error: the "
                                       "server's log never sees it"):
                loud.post("/ask", data={"words": f"{WORDS} (logged)"})

    def test_every_response_under_the_door_carries_the_policy(self):
        """Every response under `/ask` carries the six headers, those the
        door renders and those it does not: a trailing slash (never a
        redirect carrying her link), a deeper path, a method the door does
        not take, and the unavailable page."""
        from packages.spine.api import ask_door
        token, _rid, _ = self._asked(f"{WORDS} (every response)")
        self.client.cookies.clear()
        answers = {
            "trailing slash": self.client.get(f"/ask/{token}/",
                                              follow_redirects=False),
            "deeper": self.client.get("/ask/a/b"),
            "put": self.client.put("/ask"),
            "head": self.client.head(f"/ask/{token}"),
        }
        with mock.patch.object(ask_door, "_conn",
                               side_effect=psycopg.OperationalError("down")):
            answers["unavailable"] = self.client.get("/ask")
        for name, r in answers.items():
            with self.subTest(response=name):
                self.assertEqual(
                    {k: r.headers.get(k) for k in ask_door.HEADERS},
                    dict(ask_door.HEADERS), f"{name} lacks the policy")
                self.assertTrue(token not in r.headers.get("location", ""),
                                f"{name} sends her link onward")
        self.assertEqual(answers["unavailable"].status_code, 503)
        # the trailing slash is answered as the path without it: her page,
        # with no redirect and no `Location` at all
        self.assertEqual(answers["trailing slash"].status_code, 200)
        self.assertNotIn("location", answers["trailing slash"].headers)
        self.assertEqual(answers["trailing slash"].content,
                         self.client.get(f"/ask/{token}").content)


class States(_Flooding):
    """Every state her page can be in, and the one sentence it shows there
    (the state table of round two). Each row is driven through the public
    entries and the beat; the sentence is read from her page."""

    def test_every_state_her_page_can_be_in_says_what_is_true(self):
        seen = {}

        def mark(name, token):
            seen[name] = _states(html.unescape(self._her(token)))

        t, rid, _ = self._asked(f"{WORDS} (fresh)")
        mark("fresh", t)
        tg, _g, _ = self._asked(f"{WORDS} (fresh)")
        mark("grouped with another's words", tg)
        tp, rp, _ = self._asked(f"{WORDS} (passed)")
        self._pass(rp)
        mark("passed to an active seat", tp)
        ti, ri, _ = self._asked(f"{WORDS} (interim)")
        self._answer(ri, "proofing_needed")
        mark("interim", ti)
        for cls in ("answered_after_proof", "not_proved",
                    "not_a_record_request"):
            tf, rf, _ = self._asked(f"{WORDS} ({cls})")
            self._answer(rf, cls)
            mark(cls, tf)
        self._leave(BACKUP)
        mark("holder left", tp)
        self._leave(OFFICER)
        mark("no shield seat", t)
        self._return(OFFICER)
        self._return(BACKUP)
        self._flood(21, "states")
        [(opener,)] = self._q("SELECT request_id::text FROM "
                              "spine.record_requests WHERE tenant_id = %s "
                              "AND flood_opens AND flood_closed_at IS NULL",
                              T1)
        tm, rm, _ = self._asked(f"{WORDS} (marked)")
        mark("flood marked", tm)
        self._sign_in(BACKUP)
        self.client.post(f"/api/console/record-requests/floods/{opener}/end",
                         json={"answer_all_not_a_record_request": False})
        self.client.cookies.clear()
        mark("flood closed without the bulk answer", tm)
        self._age(rm, 241)
        self._beat(BUSINESS)
        mark("its clock ran out (escalated)", tm)
        self._age(ri, 91 * 24 * 60)
        self._beat(BUSINESS)
        mark("after the scrub (interim)", ti)
        self.assertEqual(seen, {
            "fresh": ["N-10"],
            "grouped with another's words": ["N-10"],
            "passed to an active seat": ["N-11"],
            "interim": ["A-1"],
            "answered_after_proof": ["A-2"],
            "not_proved": ["A-3"],
            "not_a_record_request": ["A-4"],
            "holder left": ["N-10"],
            "no shield seat": ["N-13"],
            "flood marked": ["N-10"],
            "flood closed without the bulk answer": ["N-10"],
            "its clock ran out (escalated)": ["N-11"],
            "after the scrub (interim)": ["A-1"],
        })


# ── round three (#948): decisions B and D ──────────────────────────────────
class Rounds3(_Door):
    """Decision B (AF-74, AF-75): a request is never without a human who
    knows of it."""

    def _pages_of(self, subject):
        return self._q("SELECT count(*) FROM spine.pages WHERE tenant_id = "
                       "%s AND subject_id = %s", T1, subject)[0][0]

    def test_an_interim_request_with_no_seat_is_paged_once_not_every_beat(self):  # noqa: E501
        """With no active shield seat, a request a seat answered
        `proofing_needed` is paged to the on-call at once, in business
        hours, once: a second beat pages it no more. Her page shows the
        interim answer (A-1) while no seat holds the role, and still when a
        seat returns."""
        token, rid, _ = self._asked(f"{WORDS} (interim, then nobody)")
        self.assertEqual(self._answer(rid, "proofing_needed").status_code,
                         200)
        self._leave(OFFICER)
        self._leave(BACKUP)
        self._beat(BUSINESS, FakeWire())
        self.assertEqual(self._pages_of(self._subject(rid)), 1,
                         "nobody was paged for her interim request")
        self._beat(BUSINESS, FakeWire())
        self.assertEqual(self._pages_of(self._subject(rid)), 1,
                         "her request was paged again on the next beat")
        self.assertEqual(_states(html.unescape(self._her(token))), ["A-1"])
        self._return(OFFICER)
        self.assertEqual(_states(html.unescape(self._her(token))), ["A-1"])

    def test_a_backup_alone_is_a_shield_seat(self):
        """Round three, the reviewer's s07: the officer has left and the
        backup is active. That is not "no shield seat": the page lane does
        not page her fresh request at once in business hours, and her page
        says a person has her question."""
        self._leave(OFFICER)
        token, rid, _ = self._asked(f"{WORDS} (the backup alone)")
        self._beat(BUSINESS, FakeWire())
        self.assertEqual(self._pages_of(self._subject(rid)), 0,
                         "a campus with an active backup was paged as one "
                         "with no shield seat")
        self.assertEqual(_states(html.unescape(self._her(token))), ["N-10"])

    def test_a_final_answer_with_no_seat_pages_nobody(self):
        """The no-seat arm's bound: a request with a FINAL answer is told
        already; it is never paged."""
        _token, rid, _ = self._asked(f"{WORDS} (final, then nobody)")
        self.assertEqual(self._answer(rid, "not_proved").status_code, 200)
        self._leave(OFFICER)
        self._leave(BACKUP)
        self._beat(BUSINESS, FakeWire())
        self.assertEqual(self._pages_of(self._subject(rid)), 0)


def _waiting_on_a_lock(conn, like, lane, bound=30):
    """A bounded poll of a named condition (the appeal clock's own helper):
    a backend waiting on a lock while running a statement matching `like`,
    while `lane` (the thread running the act under test) is still running.
    If the act finished without ever waiting, that is the PRODUCT's fault
    (it did not take the lock a filing holds), and the failure says so; only
    a wait that never came while the act still ran is left unexplained."""
    import time
    deadline = time.monotonic() + bound
    while True:
        got = conn.execute(
            "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = "
            "'Lock' AND query ILIKE %s", (like,)).fetchone()[0]
        if got >= 1:
            return
        if not lane.is_alive():
            raise AssertionError(
                "the close finished without waiting for the campus lock a "
                "filing holds: it does not take that lock, so it decides on a "
                "filing's half-done state")
        if time.monotonic() > deadline:
            raise AssertionError(
                "the close neither finished nor waited on the campus lock in "
                f"{bound} s: it is blocked on something else")
        time.sleep(0.02)


class CloseWaits(_Flooding):
    """Decision D2 (AF-77): the close reads the time it stamps after it
    holds the campus lock."""

    @classmethod
    def setUpClass(cls):
        # this class opens connections of its own: its own database, here
        db_util.start_db()
        _open(cls, started=True)

    def test_a_filing_that_commits_while_the_close_waits_is_answered_by_it(self):  # noqa: E501
        """A filing holds the campus lock; the close of a flood, with the bulk
        answer, begins and waits for it; the filing marks one more request,
        stamped by the database's clock after the close began, and commits.
        The close then answers that request too: its bulk answer is not
        dated before the request it answers (the guard refuses that), so the
        close succeeds rather than raising."""
        import threading

        from packages.spine import record_requests as rr
        self._flood(21, "waits")
        [(opener,)] = self._q("SELECT request_id::text FROM "
                              "spine.record_requests WHERE tenant_id = %s "
                              "AND flood_opens AND flood_closed_at IS NULL",
                              T1)
        holder = psycopg.connect(db_util.DSN)
        self.addCleanup(holder.close)
        holder.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        holder.execute(rr._LOCK, (T1,))
        results = {}

        def close():
            conn = psycopg.connect(db_util.DSN, autocommit=True)
            try:
                conn.execute("SELECT set_config('app.tenant_id', %s, false)",
                             (T1,))
                results["answered"] = rr.close_flood(
                    conn, tenant_id=T1, flood_id=opener, seat=OFFICER,
                    answer_all=True)
            except BaseException as exc:  # noqa: BLE001 — told to the test
                results["answered"] = exc
            finally:
                conn.close()
        lane = threading.Thread(target=close)
        lane.start()
        _waiting_on_a_lock(self.conn, "%pg_advisory_xact_lock%", lane)
        late = str(uuid.uuid4())
        _t, digest = rr.new_token()
        holder.execute(
            "INSERT INTO spine.record_requests (tenant_id, request_id, "
            "token_hash, words, words_key, tripwire, flood_of, seal_salt, "
            "created_at) VALUES (%s, %s, %s, 'Fictional late words.', "
            "'\\x02', false, %s, %s, clock_timestamp())",
            (T1, late, digest, opener, bytes([1]) * 32))
        holder.commit()
        lane.join(60)
        self.assertFalse(lane.is_alive(), "the close never finished")
        self.assertIsInstance(results["answered"], int,
                              "the close was refused: its stamp predates "
                              "the request it answers")
        self.assertEqual(self._row(late, "final_class")[0],
                         "not_a_record_request")


# ── AF-32, AF-33: the record itself ─────────────────────────────────────────
class Store(_Door):

    def _refused(self, sql, *params, constraint=None):
        with self.assertRaises(psycopg.Error) as caught:
            with self.conn.transaction():
                self._q(sql, *params)
        if constraint:
            self.assertEqual(caught.exception.diag.constraint_name,
                             constraint)
        return caught.exception

    def test_the_guard_refuses_each_rewrite(self):
        """The guard trigger (ENABLE ALWAYS): no delete or truncate; no
        re-key; the token hash and the fold written once; no return to the
        officer; her words never rewritten and never removed early; a final
        answer once; a start never later."""
        _token, rid, _ = self._asked(f"{WORDS} (guarded)")
        self._pass(rid)
        self._answer(rid, "not_proved", BACKUP)
        where = "WHERE tenant_id = %s AND request_id = %s"
        for name, sql in (
                ("delete", f"DELETE FROM spine.record_requests {where}"),
                ("token", "UPDATE spine.record_requests SET token_hash = "
                          f"sha256('x'::bytea) {where}"),
                ("back", "UPDATE spine.record_requests SET routed_to = "
                         f"'shield_officer', passed_at = NULL, passed_by = "
                         f"NULL, pass_reason = NULL {where}"),
                ("rewrite", "UPDATE spine.record_requests SET words = "
                            f"'other words', words_key = '\\x00' {where}"),
                ("early", "UPDATE spine.record_requests SET words = NULL, "
                          "words_key = NULL, words_scrubbed_at = now() "
                          f"{where}"),
                ("final", "UPDATE spine.record_requests SET final_class = "
                          f"'answered_after_proof' {where}"),
                ("later", "UPDATE spine.record_requests SET created_at = "
                          f"created_at + interval '1 minute' {where}")):
            with self.subTest(name=name):
                exc = self._refused(sql, T1, rid)
                self.assertEqual(exc.sqlstate, "23514", exc)
        exc = self._refused("TRUNCATE spine.record_requests")
        self.assertEqual(exc.sqlstate, "23514")
        self.assertEqual(self._count("spine.record_requests"), 1)
        self.assertEqual(self._q(
            "SELECT tgenabled FROM pg_trigger WHERE tgname LIKE %s "
            "ORDER BY tgname", "a_record_request_is_kept%"),
            [("A",), ("A",)])
        self.assertEqual(self._q(
            "SELECT relrowsecurity, relforcerowsecurity FROM pg_class WHERE "
            "oid = 'spine.record_requests'::regclass"), [(True, True)])

    def test_the_salt_is_written_once_and_goes_with_the_scrub(self):
        """AF-43: a request is filed with its salt; the salt is never
        rewritten; it is never removed before her words' time, never while
        her words are kept, and her words never go without it."""
        _token, rid, _ = self._asked(f"{WORDS} (salted)")
        where = "WHERE tenant_id = %s AND request_id = %s"
        cases = [
            ("rewritten", "UPDATE spine.record_requests SET seal_salt = "
                          f"sha256('x'::bytea) {where}", (T1, rid)),
            ("removed early", "UPDATE spine.record_requests SET seal_salt = "
                              f"NULL {where}", (T1, rid)),
            ("filed without", "INSERT INTO spine.record_requests (tenant_id, "
                              "request_id, token_hash, words, words_key, "
                              "tripwire) VALUES (%s, %s, sha256('salt-less'"
                              "::bytea), 'Fictional words.', '\\x01', false)",
             (T1, str(uuid.uuid4())))]
        self._age(rid, 91 * 24 * 60)
        cases += [
            ("removed, words kept", "UPDATE spine.record_requests SET "
                                    "seal_salt = NULL, words_scrubbed_at = "
                                    f"now() {where}", (T1, rid)),
            ("words gone, salt kept", "UPDATE spine.record_requests SET "
                                      "words = NULL, words_key = NULL, "
                                      f"words_scrubbed_at = now() {where}",
             (T1, rid))]
        for name, sql, params in cases:
            with self.subTest(name=name):
                exc = self._refused(sql, *params)
                self.assertEqual(exc.sqlstate, "23514", name)

    def test_the_new_kind_and_key_are_admitted_and_others_refused(self):
        """Item 8's first bullet: the two page subjects and the clock's key
        are admitted by the restated CHECKs, and an unlisted word is still
        refused by each (the restatement kept the allowlists closed)."""
        for kind in ("record_request_unanswered", "record_request_flood",
                     "appeal_unanswered"):
            with self.subTest(kind=kind):
                with self.assertRaises(RuntimeError):
                    with self.conn.transaction():
                        self._q(
                            "INSERT INTO spine.pages (tenant_id, "
                            "subject_kind, subject_id, card_id, contact_ref, "
                            "channel, ack_deadline) VALUES (%s, %s, %s, "
                            "NULL, 'seam', 'seam', now())",
                            T1, kind, str(uuid.uuid4()))
                        raise RuntimeError("admitted; rolled back")
        self._refused(
            "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
            "card_id, contact_ref, channel, ack_deadline) VALUES (%s, "
            "'record_request_bogus', %s, NULL, 'seam', 'seam', now())",
            T1, str(uuid.uuid4()), constraint="pages_subject_kind_check")
        for value in ('{"minutes": 0}', '{"minutes": 1441}',
                      '{"minutes": 1.5}', '{"minutes": 60, "x": 1}'):
            with self.subTest(value=value):
                self._refused(
                    "INSERT INTO spine.send_policy (policy_key, value, "
                    "version, ratified_by, ratified_at) VALUES "
                    "('record_request_answer_escalation', %s, 9, 'test', "
                    "'2026-11-25')", value,
                    constraint="send_policy_value_is_typed")
        self._refused(
            "INSERT INTO spine.send_policy (policy_key, value, version, "
            "ratified_by, ratified_at) VALUES ('record_request_bogus', "
            "'{\"minutes\": 5}', 1, 'test', '2026-11-25')",
            constraint="send_policy_value_is_typed")


if __name__ == "__main__":
    unittest.main()
