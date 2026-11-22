"""EX1 (#483): WHAT AN EXPIRED DISPATCH PROVES ABOUT REACH, read from the
receiving side — the notice, the human follow-up as a signed-in fictional
operator reads it, and the record.

A notice whose own expiry reaches the database's clock before its dispatch
finished ends `dispatch_expired` (0141): its audience is unserved, and every
signed person the record did not show reached AT THAT END is owed a human's
last inch under the reason `dispatch_expired`. The acceptance's own sentence:
*"A late callback preserves expiry and cannot establish confirmed reach."*

Failure modes, named before the tests were written:
  (a1) a provider answer arriving after the end moves the notice (activates
       it, or lets a later sweep read it served): expiry not preserved;
  (a2) the late answer is dropped instead of recorded: a true fact lost;
  (a3) the late answer removes the person from the human follow-up:
       `derive_unreached` read reach off the live rows, so a carrier
       delivery report, or an ESP delivery event through
       `POST /webhooks/email/events`, landing between the end and the next
       sweep left the sweep nothing to open for that person;
  (a4) the operator's console shows that person under another reason, or not
       at all;
  (b1) a callback racing the expiry does not take the notice's parent lock,
       so the two interleave and the follow-up is decided against a record
       whose order says something else;
  (b2) in one order the person is tasked although reach was recorded before
       the end, or not tasked although it was recorded only after;
  (c1) a harm-correction confession that dispatch-expires is not counted as
       ended, so its correction holds `awaiting_confession` while
       `confession.py` refuses to confess the same correction again: a hold
       no person and no clock can move;
  (c2) a late callback on that confession releases the told-first record
       although no human walked the person.

State is held by construction — rows, a held lock, an injected clock inside a
provider call — never by speed. Fixtures are fictional (555-01xx, example.edu).
"""
import json
import os
import pathlib
import sys
import time
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    authorize_confession_send, confession_told_first)
from packages.spine.notify.correction import (  # noqa: E402
    correction_holds, issue_correction)
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    expire_due_notices, resolve_notice)
from packages.spine.notify.restore_reach import derive_unreached  # noqa: E402
from packages.spine.notify.send import record_dlr, run_send  # noqa: E402
from packages.spine.notify.token import issue_token  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
RELEASE = "dispatch-expiry-graph/v1"
NAMED = "dean-rivera"
SEAT = {"handle": NAMED, "password": "meridian-sandbox"}
#: the operator sentence #483 approves, verbatim (the console renders it;
#: this module reads the reason word the API serves)
REASON = "dispatch_expired"


class Wire:
    """The SMS seam. `during` runs inside the provider call, after the bytes
    were handed over and before the answer returns: the injected clock."""
    wire = "fake"

    def __init__(self, during=None):
        self.sent, self.during = [], during

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        if self.during is not None:
            self.during()
        return f"SM-{client_ref[:8]}"


class Mail:
    """The email seam: its id is our own ESP's accept, `dispatched`."""
    wire = "fake"

    def __init__(self, during=None):
        self.sent, self.during = [], during

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        if self.during is not None:
            self.during()
        return f"SES-{client_ref[:8]}"


class DispatchExpiryReach(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        cls.addClassCleanup(lambda: getattr(cls, "conn", None)
                            and cls.conn.close())
        cls.addClassCleanup(lambda: getattr(cls, "side", None)
                            and cls.side.close())
        cls.addClassCleanup(lambda: getattr(cls, "client", None)
                            and cls.client.close())
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "dispatch-expiry-session-secret"
        cls.conn = cls._connect("ex1-main")
        # a second connection, so a sweep can run while a provider call on
        # the first still holds the answer (no lock is held across the wire)
        cls.side = cls._connect("ex1-side")
        with cls.conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (fixture)',"
                "'2026-08-10','the dispatch-expiry campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"ex1"}'))
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)

    @staticmethod
    def _connect(name):
        conn = psycopg.connect(db_util.DSN, autocommit=True,
                               application_name=name)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
        return conn

    _n = 0

    # ── fixtures ─────────────────────────────────────────────────────────
    def _hall(self):
        """A fresh fictional hall, so each witness's audience is its own."""
        type(self)._n += 1
        node = f"space-ex1-{self._n:03d}"
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class,"
                " provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T, RELEASE, self.ontology, node, f"Expiry Hall {self._n}"))
        return node, f"ex1-{self._n:03d}"

    def _member(self, node, ref, sms=None, email=None):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at)"
                " VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (T, ref, node, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW))
            for channel, endpoint in (("sms", sms), ("email", email)):
                if endpoint:
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s,%s,%s,%s,"
                        "'sis.contacts',%s,%s,false)",
                        (T, ref, channel, endpoint,
                         NOW - timedelta(hours=1), NOW))

    def _signed_notice(self, node, card=None):
        """A card walked to an APPROVED urgent notice over `node`; every
        member seeded there before this call is in its signed audience."""
        if card is None:
            with self.conn.cursor() as cur:
                cur.execute("INSERT INTO spine.cards (tenant_id, base) "
                            "VALUES (%s,'triaged') RETURNING card_id::text",
                            (T,))
                card = cur.fetchone()[0]
        # `urgent`: every channel fires at once (cascade.PARALLEL) and no
        # quiet hour holds it, so no leg of these witnesses waits on the
        # host's wall clock
        d = assess_and_draft(self.conn, tenant_id=T, card_id=card,
                             entities=[node], owner_ref="ops-lead", now=NOW,
                             urgency="urgent")
        record_approval(self.conn, tenant_id=T, notice_id=d["notice_id"],
                        approver_ref=NAMED,
                        reason="the outage affects Expiry Hall")
        return card, str(d["notice_id"])

    def _armed(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT outbox_id::text FROM spine.outbox WHERE "
                        "tenant_id=%s AND payload_ref->>'notice_id'=%s",
                        (T, notice))
            (row,) = cur.fetchall()
        return row[0]

    def _fly(self, notice, wire, mail, *, arm=True):
        """§5.7's authorization, then the real send path."""
        if arm:
            with self.conn.cursor() as cur:
                cur.execute("SELECT approval_id::text FROM spine.notices "
                            "WHERE tenant_id=%s AND notice_id=%s",
                            (T, notice))
                approval = cur.fetchone()[0]
            issue_token(self.conn, tenant_id=T, approval_id=approval,
                        kind="case")
            with self.conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                    "payload_ref) VALUES (%s,'notice.dispatch',%s)",
                    (T, json.dumps({"notice_id": notice})))
        return run_send(self.conn, tenant_id=T, outbox_id=self._armed(notice),
                        claimant="ex1-wire", adapter=wire, email_adapter=mail)

    def _clock_reaches(self, notice):
        """The injected clock: the notice's own expiry is brought to the
        database's clock, and the beat's expiry organ runs, on the side
        connection, while the first connection's provider call is open."""
        def during():
            with self.side.cursor() as cur:
                cur.execute("UPDATE spine.notices SET expiry = "
                            "clock_timestamp() WHERE tenant_id = %s "
                            "AND notice_id = %s", (T, notice))
            ended = expire_due_notices(self.side, tenant_id=T)
            self.assertIn((notice, "dispatch_expired"),
                          [(e["notice_id"], e["state"]) for e in ended])
        return during

    def _state(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state FROM spine.notices WHERE tenant_id=%s "
                        "AND notice_id=%s", (T, notice))
            return cur.fetchone()[0]

    def _legs(self, notice):
        """`{(recipient_ref, channel): (delivery_id, state, receipt_ref)}`:
        a person carries one row per channel, one with no endpoint
        included."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, channel, delivery_id::text, "
                        "state, receipt_ref FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s", (T, notice))
            return {(r[0], r[1]): r[2:] for r in cur.fetchall()}

    def _staged(self, card):
        """`[(staging_seq, literal, payload)]` for `card`, in record order."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT staging_seq, literal, payload FROM "
                        "spine.event_staging WHERE tenant_id=%s AND "
                        "card_id=%s ORDER BY staging_seq", (T, card))
            return cur.fetchall()

    def _end_seq(self, card, notice):
        (seq,) = [s for s, lit, p in self._staged(card)
                  if lit == "notice.expired"
                  and p.get("notice_id") == notice]
        return seq

    def _answer_seq(self, card, delivery_id, detail):
        (seq,) = [s for s, lit, p in self._staged(card)
                  if lit == "delivery.state_changed"
                  and p.get("delivery_id") == delivery_id
                  and p.get("detail") == detail]
        return seq

    def _sign_in(self):
        self.client.cookies.clear()
        self.addCleanup(self.client.cookies.clear)
        r = self.client.post("/api/console/session/login", json=SEAT)
        self.assertEqual(r.status_code, 200, "the witnessed seat was refused")

    def _follow_up(self, notice):
        """The human follow-up as a signed-in operator reads it:
        `{member_ref: (reason, notice_state, task_id)}` on `notice`."""
        self._sign_in()
        r = self.client.get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        return {e["member_ref"]: (e["reason"], e["notice_state"],
                                  e["task_id"])
                for e in r.json()["escalations"]
                if e["notice_id"] == notice}

    def _audience_status(self, notice):
        with self.conn.cursor() as cur:
            cur.execute("SELECT a.status FROM spine.audiences a JOIN "
                        "spine.notices n ON n.tenant_id = a.tenant_id AND "
                        "n.card_id = a.card_id AND "
                        "n.audience_idx = a.audience_idx WHERE "
                        "n.tenant_id=%s AND n.notice_id=%s", (T, notice))
            return cur.fetchone()[0]

    # ── (a) the late callbacks ───────────────────────────────────────────
    def test_a_late_carrier_report_and_mail_event_keep_the_person_owed(self):
        """Two people on one notice. The first's mail is at our own ESP
        (`dispatched`, not reached) when the clock ends the dispatch; the
        second's SMS is in the provider's hands at that end, and its answer
        comes back after. Then the recipient's mail server answers through
        the public webhook, and the carrier's delivery report lands through
        `record_dlr`. Both are recorded, after the end, and neither confirms
        reach: the notice stays `dispatch_expired`, and the operator's
        follow-up holds both people under `dispatch_expired`."""
        node, tag = self._hall()
        mail_ref, sms_ref = f"{tag}-a-mail", f"{tag}-b-sms"
        self._member(node, mail_ref, email=f"{tag}-a@example.edu")
        self._member(node, sms_ref, sms="+15550193")
        card, notice = self._signed_notice(node)
        # the mail goes first (recipient order); the SMS carries the clock
        with self.assertRaisesRegex(ValueError, "unexpired"):
            self._fly(notice, Wire(during=self._clock_reaches(notice)),
                      Mail())
        self.assertEqual(self._state(notice), "dispatch_expired")
        mail_leg, sms_leg = (mail_ref, "email"), (sms_ref, "sms")
        legs = self._legs(notice)
        self.assertEqual((legs[mail_leg][1], legs[sms_leg][1]),
                         ("dispatched", "gateway_accepted"),
                         "the in-flight answer was not recorded (a2)")
        end = self._end_seq(card, notice)

        # the late callbacks, each through the product's own entry
        r = self.client.post("/webhooks/email/events", json={
            "provider_ref": legs[mail_leg][2], "event": "Delivery"})
        self.assertEqual(r.status_code, 200, r.text)
        record_dlr(self.conn, tenant_id=T, provider_ref=legs[sms_leg][2],
                   status="delivered")

        # (a1) expiry preserved, the audience unserved
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._audience_status(notice), "unserved")
        page = self.client.get(f"/n/{self._token(notice, mail_ref)}")
        self.assertEqual(page.status_code, 200, page.text)
        self.assertIn("This notice has expired.", page.text)
        # (a2) both facts recorded, after the end, in the record's order
        legs = self._legs(notice)
        self.assertEqual((legs[mail_leg][1], legs[sms_leg][1]),
                         ("gateway_accepted", "carrier_delivered"))
        for leg in (mail_leg, sms_leg):
            self.assertGreater(
                self._answer_seq(card, legs[leg][0], "dlr:delivered"), end,
                "the late answer is not on the record after the end")
        # (a3) the next beat's sweep still owes both people
        worker._sweep(self.conn, tenant_id=T, now=NOW)
        owed = {u["member_ref"]: u["reason"] for u in derive_unreached(
            self.conn, tenant_id=T, notice_id=notice)}
        self.assertEqual(owed, {mail_ref: REASON, sms_ref: REASON},
                         "a late callback established reach (a3)")
        # (a4) …and the signed-in operator reads both, under the fifth reason
        seen = self._follow_up(notice)
        self.assertEqual({m: v[:2] for m, v in seen.items()},
                         {mail_ref: (REASON, "dispatch_expired"),
                          sms_ref: (REASON, "dispatch_expired")})

    def _token(self, notice, ref):
        with self.conn.cursor() as cur:
            cur.execute("SELECT page_token FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND notice_id=%s AND "
                        "recipient_ref=%s AND channel='email'",
                        (T, notice, ref))
            return cur.fetchone()[0]

    # ── (b) a callback racing the expiry under the parent lock ──────────
    def _due_with_mail_at_our_esp(self):
        """A dispatching notice whose one person's mail is at our own ESP
        (`dispatched`, a receipt ref, not reached), and whose expiry is due
        on the database's clock: rows by construction."""
        node, tag = self._hall()
        ref = f"{tag}-race"
        self._member(node, ref, email=f"{tag}-race@example.edu")
        card, notice = self._signed_notice(node)
        receipt = f"SES-{uuid.uuid4().hex[:12]}"
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = clock_timestamp() WHERE tenant_id=%s AND "
                        "notice_id=%s", (T, notice))
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "receipt_ref, accepted_at) VALUES (%s,%s,%s,'email',%s,"
                "'dispatched',%s,now()) RETURNING delivery_id::text",
                (T, notice, ref, f"{tag}-race@example.edu", receipt))
            delivery = cur.fetchone()[0]
        return card, notice, ref, receipt, delivery

    def _waiting_on_a_lock(self, name, observer):
        """True once the backend named `name` waits on a lock: observed,
        never slept past. Bounded so a contender that never waits fails."""
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            with observer.cursor() as cur:
                cur.execute("SELECT pg_stat_clear_snapshot()")
                cur.execute("SELECT count(*) FROM pg_stat_activity WHERE "
                            "application_name = %s AND "
                            "wait_event_type = 'Lock'", (name,))
                if cur.fetchone()[0] == 1:
                    return True
            time.sleep(0.02)
        return False

    def _race(self, first, second):
        """Hold the notice's parent (its card row), start `first` and see it
        wait on that lock, start `second` and see it wait behind, then
        release: PostgreSQL grants the row lock in that order."""
        card, notice, ref, receipt, delivery = self._due_with_mail_at_our_esp()
        go = {"expiry": lambda c: expire_due_notices(c, tenant_id=T),
              "callback": lambda c: record_dlr(
                  c, tenant_id=T, provider_ref=receipt, status="delivered")}

        def contender(kind):
            conn = self._connect(f"ex1-race-{kind}")
            try:
                return go[kind](conn)
            finally:
                conn.close()

        observer = self._connect("ex1-race-observer")
        self.addCleanup(observer.close)
        waited = {}
        with ThreadPoolExecutor(max_workers=2) as pool:
            with self.conn.transaction(), self.conn.cursor() as cur:
                cur.execute("SELECT 1 FROM spine.cards WHERE tenant_id=%s "
                            "AND card_id=%s FOR NO KEY UPDATE", (T, card))
                futures = [pool.submit(contender, first)]
                waited[first] = self._waiting_on_a_lock(
                    f"ex1-race-{first}", observer)
                futures.append(pool.submit(contender, second))
                waited[second] = self._waiting_on_a_lock(
                    f"ex1-race-{second}", observer)
            # leaving the transaction releases the held parent
            for f in futures:
                f.result(timeout=30)
        self.assertEqual(waited, {first: True, second: True},
                         "a contender did not wait for the notice's parent "
                         "lock, so the two were never serialized (b1)")
        return card, notice, ref, delivery

    def test_b_expiry_first_then_the_callback_the_person_stays_owed(self):
        card, notice, ref, delivery = self._race("expiry", "callback")
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._legs(notice)[(ref, "email")][1],
                         "gateway_accepted",
                         "the late answer was not recorded")
        self.assertGreater(self._answer_seq(card, delivery, "dlr:delivered"),
                           self._end_seq(card, notice),
                           "the record's order is not the lock's order")
        worker._sweep(self.conn, tenant_id=T, now=NOW)
        self.assertEqual({m: v[:2] for m, v in
                          self._follow_up(notice).items()},
                         {ref: (REASON, "dispatch_expired")},
                         "reach recorded only after the end removed the "
                         "person from the follow-up (b2)")

    def test_b_callback_first_then_the_expiry_reach_stands(self):
        card, notice, ref, delivery = self._race("callback", "expiry")
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._legs(notice)[(ref, "email")][1],
                         "gateway_accepted")
        self.assertLess(self._answer_seq(card, delivery, "dlr:delivered"),
                        self._end_seq(card, notice),
                        "the record's order is not the lock's order")
        worker._sweep(self.conn, tenant_id=T, now=NOW)
        self.assertEqual(derive_unreached(self.conn, tenant_id=T,
                                          notice_id=notice), [])
        self.assertEqual(self._follow_up(notice), {},
                         "a person reached before the end was tasked (b2)")

    # ── (c) a harm-correction confession that dispatch-expires ───────────
    def _reopened_confession(self, node, harmed):
        """`test_confession_told_first.py`'s W7 road up to an armed
        confession: the guidance flies and a named human ends it, the card
        rests at a terminal, a signed-in operator reopens it through the
        served route, a named human seals the correction, and the confession
        is authorized. Returns (card, correction event, confession)."""
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base, resolve, "
                        "protect) VALUES (%s,'active','owner_assigned',"
                        "'impact_assessing') RETURNING card_id::text", (T,))
            card = cur.fetchone()[0]
        card, notice = self._signed_notice(node, card=card)
        self._fly(notice, Wire(), Mail())
        resolve_notice(self.conn, tenant_id=T, notice_id=notice,
                       actor_ref=NAMED, reason="the outage is over")
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.cards SET base='resolved', "
                        "resolve='verified_resolved' WHERE tenant_id=%s AND "
                        "card_id=%s", (T, card))
        self._sign_in()
        r = self.client.post(f"/api/console/cards/{card}/reopen", json={
            "reason": "the guidance sent residents to the wrong floor"})
        self.assertEqual(r.status_code, 200, r.text)
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='notice.approved' ORDER BY seq LIMIT 1",
                        (T, card))
            corrected = cur.fetchone()[0]
        issue_correction(self.conn, tenant_id=T, card_id=card,
                         corrects_event_id=corrected,
                         reason="the floor range was wrong",
                         actor_ref=NAMED, harmed_recipients=sorted(harmed),
                         corrects_notice_id=notice)
        fold_staging(self.conn, tenant_id=T)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id::text FROM spine.events WHERE "
                        "tenant_id=%s AND card_id=%s AND "
                        "literal='correction.issued' ORDER BY seq DESC "
                        "LIMIT 1", (T, card))
            event = cur.fetchone()[0]
        cnotice = str(authorize_confession_send(
            self.conn, tenant_id=T, card_id=card, correction_event_id=event,
            expiry=datetime.now(timezone.utc) + timedelta(days=2)))
        return card, event, cnotice

    def _holds(self, card, event):
        fold_staging(self.conn, tenant_id=T)
        return [(h["reason"], h["people"]) for h in correction_holds(
            self.conn, tenant_id=T, card_id=card)[1]
            if h["correction_event_id"] == event]

    def test_c_an_expired_confession_owes_its_person_and_a_name_moves_it(self):
        """The confession's mail is at our own ESP when its clock ends the
        dispatch. The correction must hold on the PERSON (their last inch,
        open) — never on a confession that can be neither ended nor made
        again — and a named human walking that person must release it. A
        late ESP event in between releases nothing."""
        node, tag = self._hall()
        harmed = f"{tag}-harmed"
        self._member(node, harmed, email=f"{tag}-harmed@example.edu")
        card, event, cnotice = self._reopened_confession(node, [harmed])
        with self.assertRaisesRegex(ValueError, "unexpired"):
            self._fly(cnotice, Wire(), Mail(during=self._clock_reaches(cnotice)),
                      arm=False)
        self.assertEqual(self._state(cnotice), "dispatch_expired")
        worker._sweep(self.conn, tenant_id=T, now=NOW)
        seen = self._follow_up(cnotice)
        self.assertEqual({m: v[:2] for m, v in seen.items()},
                         {harmed: (REASON, "dispatch_expired")})
        # (c1) the correction holds on the person, never on a confession
        # nobody can end or make again
        self.assertEqual(self._holds(card, event), [("last_inch_open", 1)],
                         "an expired confession left its correction "
                         "awaiting a confession (c1)")
        with self.assertRaisesRegex(ValueError, "ALREADY been confessed"):
            authorize_confession_send(
                self.conn, tenant_id=T, card_id=card,
                correction_event_id=event,
                expiry=datetime.now(timezone.utc) + timedelta(days=2))
        # (c2) the recipient's mail server answers after the end: recorded,
        # and it releases nobody
        receipt = self._legs(cnotice)[(harmed, "email")][2]
        r = self.client.post("/webhooks/email/events", json={
            "provider_ref": receipt, "event": "Delivery"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._legs(cnotice)[(harmed, "email")][1],
                         "gateway_accepted")
        self.assertEqual(confession_told_first(
            self.conn, tenant_id=T, notice_id=cnotice)["holding"],
            {"last_inch_open": 1}, "a late callback told the person (c2)")
        self.assertEqual(self._holds(card, event), [("last_inch_open", 1)])
        # a named human walks the person: the hold moves
        (task,) = [v[2] for v in self._follow_up(cnotice).values()]
        r = self.client.post(f"/api/console/escalations/{task}/resolve",
                             json={"reason": "walked to the resident and "
                                             "read them the correction"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self._holds(card, event), [],
                         "the walk of a named human did not move the hold")
        self.assertTrue(confession_told_first(
            self.conn, tenant_id=T, notice_id=cnotice)["told_first"])


if __name__ == "__main__":
    unittest.main()
