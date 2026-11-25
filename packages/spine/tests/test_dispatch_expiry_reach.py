"""EX1 (#483): WHAT AN EXPIRED DISPATCH PROVES ABOUT REACH, read from the
receiving side — the notice, the human follow-up as a signed-in fictional
operator reads it, and the record.

A notice whose own expiry reaches the database's clock before its dispatch
finished ends `dispatch_expired` (0145): its audience is served at that end
(the founder's design A, 2026-11-24, as `expired` serves it), and every
signed person the record did not show reached AT THAT END is owed a human's
last inch under the reason `dispatch_expired`. The acceptance's own sentence:
*"A late callback preserves expiry and cannot establish confirmed reach."*

Failure modes, named before the tests were written:
  (a1) a provider answer arriving after the end moves the notice (activates
       it, or lets a later sweep end it `expired`): expiry not preserved;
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
  (d1) the boundary is not inclusive where it must be: at `expiry ==` the
       database's clock the sweep leaves the dispatch running, or the
       activation, the wire handoff or the resend is still admitted;
  (d2) "before expiry" is read early: a dispatch whose expiry is one
       microsecond after the clock is ended, or one of the three refuses it;
  (d3) the sweep's read and its compare-and-swap mask each other: a CAS
       that does not re-check the clock ends whatever the read hands it, and
       a read that runs early hands the CAS a notice it then refuses, which
       the sweep reports as an error while the dispatch runs on;
  (e1) the wire handoff and the expiry's end interleave: a handoff held open
       is decided around by an end that writes before it commits, or a
       handoff starts writing a row while the end that withdraws it is open;
  (f1) an activation admitted before the expiry and committed after the
       sweep's read is reported as an expiry error, though nothing is wrong;
  (g1) the reconciler's accept (a row moved from the provider's message
       list) lands between the end's read of the reach it proves and its
       commit, so the record's order and the end's seal disagree. ~~(a row
       moved to the bar)~~ Since #512 (ruling 161) that accept lands at
       `dispatched`, below the bar: it is recorded in the lock's order and
       proves no reach, so the person is owed either way.

State is held by construction — rows, a held lock, a transaction held open,
an injected clock inside a provider call, and for (d)-(f) the DATABASE'S CLOCK
HELD STILL — never by speed. Fixtures are fictional (555-01xx, example.edu).

**THE HELD CLOCK, AND WHY IT IS HONEST.** The product's statements spell the
database's clock as an unqualified `clock_timestamp()` and set no
`search_path` of their own; no role carries one (0116's `spine_app` included).
PostgreSQL resolves an unqualified function along the session's `search_path`,
searching `pg_catalog` first only when the path does not name it. So a session
whose path is `ex1_clock, pg_catalog, "$user", public` reads
`ex1_clock.clock_timestamp()`: one row of `ex1_clock.held`, which only the
test moves, each read counted by a sequence (sequences do not roll back, so a
refused move's read is counted too). The product's SQL is unchanged and
production reads `pg_catalog`'s clock exactly as before; only these witnesses'
own connections are given the path. (d) runs as postgres (the tests' role)
and as `spine_app` (0116's, the role Gate A connects as), and asserts that
each statement it drives read the held clock.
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
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.lifecycle import (  # noqa: E402
    _end_notice, expire_due_notices, resolve_notice)
from packages.spine.notify.restore_reach import derive_unreached  # noqa: E402
from packages.spine.notify.send import (  # noqa: E402
    _activate, _move, _resend_on_ambiguity, reconcile_ambiguous, record_dlr,
    run_send)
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
#: the session path that puts the held clock ahead of pg_catalog's
CLOCK_PATH = 'ex1_clock, pg_catalog, "$user", public'
#: the instant the database's clock is held at, chosen far from the host's
#: own clock so a statement that read the real clock cannot pass
HELD = datetime(2031, 3, 1, 9, 0, tzinfo=timezone.utc)
US = timedelta(microseconds=1)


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
            # THE HELD CLOCK (the module docstring): this class's database
            # only, read only by connections given CLOCK_PATH.
            cur.execute("CREATE SCHEMA ex1_clock")
            cur.execute("CREATE TABLE ex1_clock.held (at timestamptz "
                        "NOT NULL)")
            cur.execute("INSERT INTO ex1_clock.held VALUES (%s)", (HELD,))
            cur.execute("CREATE SEQUENCE ex1_clock.reads")
            cur.execute(
                "CREATE FUNCTION ex1_clock.clock_timestamp() RETURNS "
                "timestamptz LANGUAGE plpgsql VOLATILE AS $$ BEGIN "
                "PERFORM nextval('ex1_clock.reads'); "
                "RETURN (SELECT at FROM ex1_clock.held); END $$")
            cur.execute("GRANT USAGE ON SCHEMA ex1_clock TO spine_app")
            cur.execute("GRANT SELECT ON ex1_clock.held TO spine_app")
            cur.execute("GRANT USAGE ON SEQUENCE ex1_clock.reads "
                        "TO spine_app")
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
        self._member(node, sms_ref, sms="+12015550193")
        card, notice = self._signed_notice(node)
        # the mail goes first (recipient order); the SMS carries the clock
        with self.assertRaisesRegex(ValueError, "unexpired"):
            self._fly(notice, Wire(during=self._clock_reaches(notice)),
                      Mail())
        self.assertEqual(self._state(notice), "dispatch_expired")
        mail_leg, sms_leg = (mail_ref, "email"), (sms_ref, "sms")
        legs = self._legs(notice)
        # #512 (ruling 161): the provider's accept of the text in flight
        # lands at `dispatched`, as the mail's does
        self.assertEqual((legs[mail_leg][1], legs[sms_leg][1]),
                         ("dispatched", "dispatched"),
                         "the in-flight answer was not recorded (a2)")
        end = self._end_seq(card, notice)

        # the late callbacks, each through the product's own entry
        r = self.client.post("/webhooks/email/events", json={
            "provider_ref": legs[mail_leg][2], "event": "Delivery"})
        self.assertEqual(r.status_code, 200, r.text)
        record_dlr(self.conn, tenant_id=T, provider_ref=legs[sms_leg][2],
                   status="delivered", channel="sms")

        # (a1) expiry preserved; the audience was served at the end (design
        # A) and a late answer moves nothing
        self.assertEqual(self._state(notice), "dispatch_expired")
        self.assertEqual(self._audience_status(notice), "served")
        page = self.client.get(f"/n/{self._token(notice, mail_ref)}")
        self.assertEqual(page.status_code, 200, page.text)
        self.assertIn("This notice has expired.", page.text)
        # (a2) both facts recorded, after the end, in the record's order
        legs = self._legs(notice)
        # both late reports put their row AT the bar (the carrier's
        # "delivered" earns `gateway_accepted` since #512), after the end
        self.assertEqual((legs[mail_leg][1], legs[sms_leg][1]),
                         ("gateway_accepted", "gateway_accepted"))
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
                  c, tenant_id=T, provider_ref=receipt, status="delivered",
                  channel="email")}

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
            expiry=datetime.now(timezone.utc) + timedelta(days=2),
            authorizer=self._witnessed_selector()))
        return card, event, cnotice

    def _witnessed_selector(self):
        """#736: the seat that selected the confession's window, sealed in
        its approval (`test_confession_told_first`'s own helper)."""
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT operator_id::text FROM spine.operators "
                "WHERE tenant_id = %s AND handle = %s", (T, NAMED))
            return {"operator_id": cur.fetchone()[0], "handle": NAMED}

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
                expiry=datetime.now(timezone.utc) + timedelta(days=2),
                authorizer=self._witnessed_selector())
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

    # ── (d)-(f) on the database's clock, held still ──────────────────────
    def _on_the_held_clock(self, name, role=None):
        """A connection like the product's (the tenant set, autocommit),
        whose session path reads the held clock; as `role` when named."""
        conn = self._connect(name)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET search_path = " + CLOCK_PATH)
            if role is not None:
                cur.execute("SET ROLE " + role)
        return conn

    def _hold(self, at):
        with self.conn.cursor() as cur:
            cur.execute("UPDATE ex1_clock.held SET at = %s", (at,))

    def _reads(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT CASE WHEN is_called THEN last_value ELSE 0 "
                        "END FROM ex1_clock.reads")
            return cur.fetchone()[0]

    def _decide(self, call):
        """Run `call` on the held clock: `(its result or the exception it
        raised, whether it read the held clock)`. The decision is asserted
        first, the read after it."""
        before = self._reads()
        try:
            outcome = call()
        except Exception as exc:  # noqa: BLE001 — a refusal is the outcome
            outcome = exc
        return outcome, self._reads() > before

    def _dispatching_at(self, expiry, row=None):
        """A dispatching notice for one person whose own expiry is
        `expiry`, with one SMS row in state `row` when named:
        `(card, notice, ref, (delivery_id, updated_at, attempt_count))`."""
        node, tag = self._hall()
        ref = f"{tag}-edge"
        self._member(node, ref, sms="+12015550194")
        card, notice = self._signed_notice(node)
        leg = None
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.notices SET state = 'dispatching', "
                        "expiry = %s WHERE tenant_id = %s AND notice_id = %s",
                        (expiry, T, notice))
            if row is not None:
                cur.execute(
                    "INSERT INTO spine.delivery_projections (tenant_id, "
                    "notice_id, recipient_ref, channel, endpoint, state) "
                    "VALUES (%s,%s,%s,'sms','+12015550194',%s) RETURNING "
                    "delivery_id::text, updated_at, attempt_count",
                    (T, notice, ref, row))
                leg = cur.fetchone()
        return card, notice, ref, leg

    def _clear_due(self, conn, at):
        """End whatever an earlier witness left due at `at`, so each
        witness sweeps only its own notices; nothing may refuse."""
        self._hold(at)
        errors = []
        expire_due_notices(conn, tenant_id=T, errors=errors)
        self.assertEqual(errors, [])

    def _row(self, delivery):
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, detail FROM spine.delivery_projections "
                        "WHERE tenant_id=%s AND delivery_id=%s",
                        (T, delivery))
            return cur.fetchone()

    def test_d_one_held_instant_decides_the_end_and_each_move_it_races(self):
        """(d1)-(d3). The database's clock is held at one instant `at`, and
        a dispatching notice's expiry is put at `at - 1µs`, `at` and
        `at + 1µs`. At or after its expiry (the first two) the sweep ENDS
        the dispatch with no error, the end's own compare-and-swap ends it,
        and the activation, the wire handoff and the resend each REFUSE.
        One microsecond before it, the sweep leaves it running and reports
        no error, the compare-and-swap refuses it, and each of the three is
        admitted. Each statement is shown to have read the held clock."""
        for role in (None, "spine_app"):
            at = HELD + (timedelta(days=1) if role else timedelta(0))
            who = role or "postgres"
            with self.subTest(role=who):
                conn = self._on_the_held_clock(f"ex1-edge-{who}", role)
                self._clear_due(conn, at - timedelta(seconds=1))
                self._hold(at)
                with conn.cursor() as cur:
                    cur.execute("SELECT current_user, clock_timestamp(), "
                                "pg_catalog.clock_timestamp()")
                    user, held, host = cur.fetchone()
                self.assertEqual((user, held), (who, at))
                self.assertNotEqual(host, at)
                # one microsecond before the expiry first: a CAS or a read
                # that runs early is caught on its decision, not only on
                # the clock it read
                for offset, due in ((US, False), (timedelta(0), True),
                                    (-US, True)):
                    expiry = at + offset
                    when = f"{who}: expiry = clock {offset}"
                    # the sweep, both legs together, through its own entry
                    _, notice, _, _ = self._dispatching_at(expiry)
                    errors = []
                    ended, read = self._decide(
                        lambda: expire_due_notices(conn, tenant_id=T,
                                                   errors=errors))
                    self.assertNotIsInstance(ended, Exception, when)
                    self.assertEqual(
                        (notice, "dispatch_expired") in
                        [(e["notice_id"], e["state"]) for e in ended], due,
                        f"{when}: the sweep's decision")
                    self.assertEqual(errors, [],
                                     f"{when}: the sweep reported a refusal "
                                     "(its read and its CAS disagree)")
                    self.assertEqual(self._state(notice),
                                     "dispatch_expired" if due
                                     else "dispatching", when)
                    self.assertTrue(read, f"{when}: the sweep's clock")
                    # the end's own compare-and-swap, handed the notice
                    _, notice, _, _ = self._dispatching_at(expiry)
                    out, read = self._decide(lambda: _end_notice(
                        conn, tenant_id=T, notice_id=notice,
                        actor_ref="notify.expiry_sweeper",
                        reason="the witness hands the CAS this notice",
                        act="dispatch_expire", actor_type="system_job",
                        require_due=True))
                    if due:
                        self.assertEqual(out["state"], "dispatch_expired",
                                         f"{when}: the CAS's decision")
                    else:
                        self.assertIsInstance(out, ValueError,
                                              f"{when}: the CAS's decision")
                        self.assertIn("no due expiry on the sweeper's clock",
                                      str(out))
                        self.assertEqual(self._state(notice), "dispatching")
                    self.assertTrue(read, f"{when}: the CAS's clock")
                    # the activation
                    _, notice, _, _ = self._dispatching_at(expiry)
                    out, read = self._decide(lambda: _activate(
                        conn, tenant_id=T, notice_id=notice))
                    if due:
                        self.assertIsInstance(out, ValueError,
                                              f"{when}: the activation")
                        self.assertIn("unexpired", str(out))
                    else:
                        self.assertIsNone(out, f"{when}: the activation")
                    self.assertEqual(self._state(notice),
                                     "dispatching" if due
                                     else "notice_active", when)
                    self.assertTrue(read, f"{when}: the activation's clock")
                    # the wire handoff
                    card, notice, _, leg = self._dispatching_at(expiry,
                                                                "queued")
                    out, read = self._decide(lambda: _move(
                        conn, tenant_id=T, card_id=card, delivery_id=leg[0],
                        expect="queued", to="sending", notice_id=notice,
                        wire="fake", channel="sms"))
                    if due:
                        self.assertIsInstance(out, EpochStale,
                                              f"{when}: the handoff")
                    else:
                        self.assertIsNone(out, f"{when}: the handoff")
                    self.assertEqual(self._row(leg[0])[0],
                                     "queued" if due else "sending", when)
                    self.assertTrue(read, f"{when}: the handoff's clock")
                    # the resend
                    card, notice, _, leg = self._dispatching_at(
                        expiry, "outcome_ambiguous")
                    out, read = self._decide(lambda: _resend_on_ambiguity(
                        conn, tenant_id=T, card_id=card, notice_id=notice,
                        delivery_id=leg[0], channel="sms",
                        read_attempts=leg[2], read_since=leg[1],
                        send_clock=datetime.now(timezone.utc)))
                    self.assertEqual(out, "ended" if due else "resent",
                                     f"{when}: the resend")
                    self.assertEqual(self._row(leg[0])[0],
                                     "outcome_ambiguous" if due
                                     else "queued", when)
                    self.assertTrue(read, f"{when}: the resend's clock")

    # ── (e) the wire handoff and the end, each held open ─────────────────
    def _locks(self, name, observer, table, mode):
        """How many `mode` locks the backend named `name` holds on
        `table`: RowExclusiveLock is taken by the first UPDATE, so none
        means it has not begun to write that table."""
        with observer.cursor() as cur:
            cur.execute("SELECT pg_stat_clear_snapshot()")
            cur.execute("SELECT count(*) FROM pg_locks l JOIN "
                        "pg_stat_activity a ON a.pid = l.pid WHERE "
                        "a.application_name = %s AND l.locktype = 'relation'"
                        " AND l.relation = %s::regclass AND l.mode = %s "
                        "AND l.granted", (name, table, mode))
            return cur.fetchone()[0]

    def _held_open(self, first, second, name, writes):
        """Run `first` inside a transaction held open on its own
        connection, then start `second` on the connection named `name`,
        observe whether it waits on a lock and whether it has begun to write
        `writes` while it waits, then commit `first`. Returns (first's
        result, second's result or the exception it raised, the
        observation); `_waited_first` judges the observation, after the
        caller has judged the outcome."""
        observer = self._connect("ex1-held-observer")
        self.addCleanup(observer.close)
        with ThreadPoolExecutor(max_workers=1) as pool:
            conn, run = first
            with conn.transaction():
                done = run(conn)
                later = pool.submit(second)
                waited = self._waiting_on_a_lock(name, observer)
                wrote = self._locks(name, observer, writes,
                                    "RowExclusiveLock")
            try:
                after = later.result(timeout=30)
            except Exception as exc:  # noqa: BLE001 — the refusal is data
                after = exc
        return done, after, (name, writes, waited, wrote)

    def _waited_first(self, seen):
        name, writes, waited, wrote = seen
        self.assertEqual((waited, wrote), (True, 0),
                         f"{name} did not wait for the notice's parent lock "
                         f"before writing {writes} (waited, wrote)")

    def _seq_of(self, card, literal, **match):
        (seq,) = [s for s, lit, p in self._staged(card) if lit == literal
                  and all(p.get(k) == v for k, v in match.items())]
        return seq

    def test_e1_a_handoff_held_open_then_the_end_waits_for_it(self):
        """(e1), handoff first. One microsecond before the expiry a row is
        handed to the wire, and that transaction is held open; the clock
        reaches the expiry and the sweep starts. The end must wait on the
        notice's parent before it writes anything, then end the dispatch
        without touching the row in flight: the record shows the handoff,
        then the end, and the person is still owed (a row `sending` proves
        no reach)."""
        at = HELD + timedelta(days=7)
        hand = self._on_the_held_clock("ex1-e1-hand")
        sweep = self._on_the_held_clock("ex1-e1-sweep")
        self._clear_due(sweep, at - timedelta(seconds=1))
        card, notice, ref, leg = self._dispatching_at(at, "queued")
        self._hold(at - US)

        def handoff(conn):
            _move(conn, tenant_id=T, card_id=card, delivery_id=leg[0],
                  expect="queued", to="sending", notice_id=notice,
                  wire="fake", channel="sms")
            self._hold(at)
        errors = []
        _, ended, seen = self._held_open(
            (hand, handoff),
            lambda: expire_due_notices(sweep, tenant_id=T, errors=errors),
            "ex1-e1-sweep", "spine.notices")
        self.assertEqual(([(e["notice_id"], e["state"]) for e in ended],
                          errors), ([(notice, "dispatch_expired")], []))
        self.assertEqual(self._row(leg[0])[0], "sending",
                         "the end touched the row handed over before it")
        end = self._seq_of(card, "notice.expired", notice_id=notice)
        self.assertLess(self._seq_of(card, "delivery.state_changed",
                                     delivery_id=leg[0], to="sending"), end,
                        "the record's order is not the lock's order")
        (seal,) = [p for s, lit, p in self._staged(card) if s == end]
        self.assertEqual((seal["held_rows_withdrawn"], seal["reached_at_end"]),
                         (0, []))
        worker._sweep(self.conn, tenant_id=T, now=NOW)
        self.assertEqual({m: v[:2] for m, v in
                          self._follow_up(notice).items()},
                         {ref: (REASON, "dispatch_expired")})
        self._waited_first(seen)

    def test_e2_an_end_held_open_then_the_handoff_waits_and_refuses(self):
        """(e1), end first. At the expiry the sweep's end is held open, and
        a handoff of the notice's queued row starts. It must wait on the
        parent before it writes the row, then refuse: the row was
        withdrawn, never sent, and nothing was handed to a wire."""
        at = HELD + timedelta(days=8)
        hand = self._on_the_held_clock("ex1-e2-hand")
        sweep = self._on_the_held_clock("ex1-e2-sweep")
        self._clear_due(sweep, at - timedelta(seconds=1))
        card, notice, ref, leg = self._dispatching_at(at, "queued")
        self._hold(at)
        errors = []
        ended, refused, seen = self._held_open(
            (sweep, lambda c: expire_due_notices(c, tenant_id=T,
                                                 errors=errors)),
            lambda: _move(hand, tenant_id=T, card_id=card,
                          delivery_id=leg[0], expect="queued", to="sending",
                          notice_id=notice, wire="fake", channel="sms"),
            "ex1-e2-hand", "spine.delivery_projections")
        self.assertEqual(([(e["notice_id"], e["state"]) for e in ended],
                          errors), ([(notice, "dispatch_expired")], []))
        self.assertIsInstance(refused, EpochStale)
        state, detail = self._row(leg[0])
        self.assertEqual(state, "endpoint_suppressed")
        self.assertIn("never sent", detail)
        self.assertEqual([p for s, lit, p in self._staged(card)
                          if lit == "delivery.state_changed"
                          and p.get("to") == "sending"], [],
                         "a row was handed to the wire after the end")
        self._waited_first(seen)

    # ── (f) an activation that held the lock first ───────────────────────
    def test_f_an_activation_that_held_the_lock_first_is_no_expiry_error(self):
        """(f1). One microsecond before the expiry the activation is
        admitted, and its transaction is held open; the clock reaches the
        expiry and the beat's expiry organ runs. Its end waits on the
        parent, finds the notice active, and says so: no refusal is
        counted, nothing is ended, and the notice stays active."""
        at = HELD + timedelta(days=14)
        act = self._on_the_held_clock("ex1-f-act")
        sweep = self._on_the_held_clock("ex1-f-sweep")
        self._clear_due(sweep, at - timedelta(seconds=1))
        card, notice, _, _ = self._dispatching_at(at)
        self._hold(at - US)

        def activate(conn):
            _activate(conn, tenant_id=T, notice_id=notice)
            self._hold(at)
        _, report, seen = self._held_open(
            (act, activate), lambda: worker._expire(sweep, tenant_id=T),
            "ex1-f-sweep", "spine.notices")
        self.assertEqual(report, {"expired": 0, "activated_before_end": 1},
                         "an activation admitted before the expiry was "
                         "reported as an expiry failure (f1)")
        self.assertEqual(self._state(notice), "notice_active")
        self.assertEqual([p for s, lit, p in self._staged(card)
                          if lit == "notice.expired"], [])
        self._waited_first(seen)

    # ── (g) the reconciler's accept and the end, each held open ──────────
    class _Listed:
        """An SMS seam whose message list holds one send."""
        wire = "fake"

        def __init__(self, delivery, ref):
            self.delivery, self.ref = delivery, ref

        def send(self, *, endpoint, body, client_ref):
            raise AssertionError("nothing is sent here")

        def lookup(self, *, client_ref):
            return self.ref if client_ref == self.delivery else None

    def _ambiguous_and_due(self):
        """A dispatching notice due on the database's (real) clock whose
        one SMS row is `outcome_ambiguous`."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp() - interval '1 second'")
            due = cur.fetchone()[0]
        card, notice, ref, leg = self._dispatching_at(due,
                                                      "outcome_ambiguous")
        return card, notice, ref, leg[0]

    def _reconcile(self, conn, delivery):
        return reconcile_ambiguous(
            conn, tenant_id=T,
            adapter=self._Listed(delivery, f"SM-{delivery[:12]}"),
            now=datetime.now(timezone.utc))

    def _recon_and_sweep(self, tag):
        recon = self._connect(f"ex1-{tag}-recon")
        self.addCleanup(recon.close)
        sweep = self._connect(f"ex1-{tag}-sweep")
        self.addCleanup(sweep.close)
        expire_due_notices(sweep, tenant_id=T)
        return recon, sweep

    def test_g1_an_accept_held_open_then_the_end_proves_it(self):
        """(g1), accept first. The reconciler finds the send in the
        provider's list and moves the row, held open; the sweep starts. The
        end must wait on the parent, then seal exactly what it saw: the
        record shows the accept before the end. ~~moves the row to the bar …
        seal that row as the reach it proves: the person is not owed~~
        Since #512 (ruling 161) the reconciled SMS lands at `dispatched`, the
        provider's word, below the bar: the end proves no reach from it and
        the person is owed a human's last inch. The promise is the same one:
        the end's seal is true of the record in the lock's order."""
        recon, sweep = self._recon_and_sweep("g1")
        card, notice, ref, delivery = self._ambiguous_and_due()
        counts, ended, seen = self._held_open(
            (recon, lambda c: self._reconcile(c, delivery)),
            lambda: expire_due_notices(sweep, tenant_id=T),
            "ex1-g1-sweep", "spine.notices")
        self.assertEqual(counts["reconciled"], 1)
        self.assertIn((notice, "dispatch_expired"),
                      [(e["notice_id"], e["state"]) for e in ended])
        end = self._seq_of(card, "notice.expired", notice_id=notice)
        accept = self._seq_of(card, "delivery.state_changed",
                              delivery_id=delivery, to="dispatched")
        self.assertLess(accept, end)
        (seal,) = [p for s, lit, p in self._staged(card) if s == end]
        self.assertEqual(seal["reached_at_end"], [],
                         "the end sealed a provider's accept as reach (g1, "
                         "ruling 161)")
        worker._sweep(self.conn, tenant_id=T, now=NOW)
        self.assertEqual({m: v[:2] for m, v in
                          self._follow_up(notice).items()},
                         {ref: (REASON, "dispatch_expired")})
        self._waited_first(seen)

    def test_g2_an_end_held_open_then_the_accept_lands_after_it(self):
        """(g1), end first. The end is held open, and the reconciler's
        accept must wait on the parent, then land after it: the person stays
        owed (the orchestrator's ruling (ii) on #483)."""
        recon, sweep = self._recon_and_sweep("g2")
        card, notice, ref, delivery = self._ambiguous_and_due()
        ended, counts, seen = self._held_open(
            (sweep, lambda c: expire_due_notices(c, tenant_id=T)),
            lambda: self._reconcile(recon, delivery),
            "ex1-g2-recon", "spine.delivery_projections")
        self.assertIn((notice, "dispatch_expired"),
                      [(e["notice_id"], e["state"]) for e in ended])
        self.assertEqual(counts["reconciled"], 1)
        end = self._seq_of(card, "notice.expired", notice_id=notice)
        self.assertGreater(self._seq_of(card, "delivery.state_changed",
                                        delivery_id=delivery,
                                        to="dispatched"), end)
        worker._sweep(self.conn, tenant_id=T, now=NOW)
        self.assertEqual({m: v[:2] for m, v in
                          self._follow_up(notice).items()},
                         {ref: (REASON, "dispatch_expired")})
        self._waited_first(seen)


if __name__ == "__main__":
    unittest.main()
