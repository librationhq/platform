"""RP-1 — an inbound SMS is threaded to the recent notice deliveries of
its From endpoint, in the report's sealed provenance only.

Written failure modes, each with its witness below:
  W1  the reply varies with whether a number is threaded (an oracle on
      who was notified);
  W2  the window admits a delivery older than 72 hours, or one never
      accepted;
  W3  a second delivery to the same number is dropped, or the order is
      not deterministic;
  W4  threading runs before the STOP/START/INFO floors, or HELP loses it;
  W5  a failed thread costs the sender her report, poisons the caller's
      transaction, or logs her number, her words or a delivery id;
  W6  another campus's delivery, or another channel's, is threaded;
  W7  the provenance claims the sender is verified;
  W8  the documented flow: a real send, the real webhook, the real fold
      sealing `report.received` with the thread (and its queued variant).
"""
import json
import logging
import os
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

from packages.spine import reply_thread
from packages.spine.api.app import (SMS_HELP_REPLY, SMS_SAFETY_LINE,
                                    SMS_STOP_REPLY, app)
from packages.spine.intake import damper
from packages.spine.intake.worker import drain_tick
from packages.spine.notify.compose import record_approval
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.send import run_send
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util

T1 = db_util.TENANT
RELEASE = "reply-thread-graph/v1"
NOW = datetime(2026, 8, 6, 14, 0, tzinfo=timezone.utc)
SPACES = ("anti", "win", "twoa", "twob", "share", "floor", "fail", "iso",
          "flow", "queue")


class Adapter:
    wire = "fake"

    def send(self, *, endpoint, body, client_ref):
        return f"SM-{client_ref[:8]}"


def _campus(cls):
    """The campus every class builds on its own fresh database (the
    caller's `setUpClass` calls `start_db()` first)."""
    env = mock.patch.dict(os.environ, {"SPINE_DATABASE_URL": db_util.DSN,
                                       "SPINE_TENANT_ID": T1})
    env.start()
    cls.addClassCleanup(env.stop)
    cls.client = TestClient(app)
    cls.addClassCleanup(cls.client.close)
    cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
    cls.addClassCleanup(cls.conn.close)
    cls.contacted = set()
    with cls.conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
        cur.execute("SELECT release_id FROM spine.ontology_types "
                    "WHERE kind='edge' LIMIT 1")
        ontology = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s,'graph','founder (RP-1)',"
            "'2026-08-06','the reply-thread campus')", (RELEASE,))
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
            (T1, RELEASE, ontology,
             '{"source":"synthetic fixture","ingestion_run":"rp1"}'))
        for sfx in SPACES:
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, ontology,
                 f"space-rp1-{sfx}", f"Reply Hall {sfx}"))


class _Helpers:
    def _post(self, sender, text):
        return self.client.post("/webhooks/sms/inbound", json={
            "from_number": sender, "body": text})

    def _send(self, sfx, people):
        """The real path: draft, approval, an outbox `notice.dispatch` row
        and `run_send` over a fake SMS adapter. `people` is a list of
        (member_ref, phone); returns the notice id and its SMS delivery
        rows (delivery_id, endpoint, accepted_at, state)."""
        space = f"space-rp1-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            for ref, phone in people:
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, space, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                if ref not in self.contacted:
                    self.contacted.add(ref)
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at) VALUES (%s,%s,'sms',%s,"
                        "'sis.contacts',%s,%s)",
                        (T1, ref, phone, NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[space],
            owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Reply Hall")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": drafted["notice_id"]})))
            outbox = str(cur.fetchone()[0])
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant=f"w-{sfx}", adapter=Adapter())
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, endpoint, accepted_at, state "
                "FROM spine.delivery_projections WHERE tenant_id = %s "
                "AND notice_id = %s AND channel = 'sms' "
                "ORDER BY recipient_ref", (T1, drafted["notice_id"]))
            rows = cur.fetchall()
        return drafted["notice_id"], rows

    def _insert_delivery(self, notice, ref, phone, *, channel="sms",
                         state="gateway_accepted", accepted_ago=None,
                         tenant=T1):
        """A backdated or other-channel delivery, INSERTed as the owner
        (0070: INSERTs are free on that table) against a real notice."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "accepted_at) VALUES (%s,%s,%s,%s,%s,%s,"
                "CASE WHEN %s::interval IS NULL THEN NULL "
                "ELSE now() - %s::interval END) RETURNING delivery_id::text",
                (tenant, notice, ref, channel, phone, state, accepted_ago,
                 accepted_ago))
            return cur.fetchone()[0]

    def _reports(self, sender):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT card_id::text, provenance FROM spine.reports "
                "WHERE tenant_id = %s AND reporter_ref = %s "
                "ORDER BY received_at, report_id", (T1, sender))
            return cur.fetchall()

    def _staged(self, card):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'report.received'",
                (T1, card))
            return [row[0] for row in cur.fetchall()]

    def _thread(self, *deliveries):
        return {"channel": "sms", "deliveries": list(deliveries),
                "matches": ["exact"] * len(deliveries),
                "sender_verified": False}

    def _assert_threaded(self, sender, *deliveries):
        """The last report from `sender` carries exactly this thread, in
        the report row and in its staged `report.received` (W7 inside)."""
        card, prov = self._reports(sender)[-1]
        self.assertEqual(prov.get("notice_thread"), self._thread(*deliveries))
        self.assertIs(prov["notice_thread"]["sender_verified"], False)
        staged = self._staged(card)
        self.assertEqual(len(staged), 1)
        self.assertEqual(staged[0]["provenance"], prov)
        return card, prov


class ReplyThread(_Helpers, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _campus(cls)
        # Fixture policy, not a weakening: this class posts more than the
        # structural cap's 20 texts a minute, and every leg here must be
        # admitted. The queued leg has its own class at the real cap.
        cap = mock.patch.dict(damper.ADMISSION,
                              {"unverified_per_window": 10000})
        cap.start()
        cls.addClassCleanup(cap.stop)

    # ── W1 ───────────────────────────────────────────────────────────
    def test_W1_the_reply_never_says_whether_a_number_was_notified(self):
        _, rows = self._send("anti", [("rp1-anti-00", "+12015550170")])
        delivery = rows[0][0]
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,'rp1-onfile-00','sms','+12015550171','sis.contacts',"
                "now(),now())", (T1,))
        replies = []
        for sender, text in (
                ("+12015550170", "the hallway light keeps flickering"),
                ("+12015550171", "the vending machine took my coins"),
                ("+12015550172", "the elevator button is sticky today")):
            r = self._post(sender, text)
            self.assertEqual(r.status_code, 200, r.text)
            replies.append((r.status_code, dict(r.headers), r.content))
            self.assertEqual(r.json()["reply"],
                             "Your report was received. " + SMS_SAFETY_LINE)
        self.assertEqual(replies[0], replies[1])
        self.assertEqual(replies[0], replies[2])
        self._assert_threaded("+12015550170", delivery)
        for sender in ("+12015550171", "+12015550172"):
            self.assertNotIn("notice_thread", self._reports(sender)[-1][1])
        redirects = []
        for sender in ("+12015550170", "+12015550172"):
            r = self._post(sender, "911")
            self.assertEqual(r.status_code, 200, r.text)
            self.assertIs(r.json()["emergency_redirect"], True)
            redirects.append((r.status_code, dict(r.headers), r.content))
        self.assertEqual(redirects[0], redirects[1])
        self._assert_threaded("+12015550170", delivery)

    # ── W2 ───────────────────────────────────────────────────────────
    def test_W2_only_a_delivery_accepted_inside_72_hours_threads(self):
        self.assertEqual(reply_thread.WINDOW, timedelta(hours=72))
        notice, _ = self._send("win", [("rp1-win-00", "+12015550173")])
        inside = self._insert_delivery(notice, "rp1-win-71", "+12015550174",
                                       accepted_ago="71 hours")
        self._insert_delivery(notice, "rp1-win-73", "+12015550175",
                              accepted_ago="73 hours")
        self._insert_delivery(notice, "rp1-win-nul", "+12015550176",
                              state="queued", accepted_ago=None)
        r = self._post("+12015550174", "the radiator in my room is cold")
        self.assertEqual(r.status_code, 200, r.text)
        self._assert_threaded("+12015550174", inside)
        for sender, text in (("+12015550175", "the shower drain is slow"),
                             ("+12015550176", "a window latch is broken")):
            with self.subTest(sender=sender):
                r = self._post(sender, text)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertNotIn("notice_thread",
                                 self._reports(sender)[-1][1])
        # At the bound itself (#2954: `_THREAD_SQL` evaluates against live
        # `clock_timestamp()` rather than frozen transaction-start `now()`):
        # a delivery accepted at `now() - WINDOW` (strictly `<= clock_timestamp()
        # - WINDOW`) is outside, one accepted just inside `WINDOW` relative to
        # `clock_timestamp()` is inside; the rollback leaves no row.
        margin = timedelta(seconds=30)
        with psycopg.connect(db_util.DSN) as conn:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,"
                                "false)", (T1,))
                    cur.execute("SELECT now(), now() - %s",
                                (reply_thread.WINDOW,))
                    start, bound = cur.fetchone()
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, "
                        "endpoint, state, accepted_at) VALUES "
                        "(%s,%s,%s,'sms',%s,'gateway_accepted',"
                        "now() - %s) "
                        "RETURNING delivery_id::text, accepted_at",
                        (T1, notice, "rp1-win-edge", "+12015550190",
                         reply_thread.WINDOW))
                    edge, edge_at = cur.fetchone()
                    cur.execute(
                        "INSERT INTO spine.delivery_projections "
                        "(tenant_id, notice_id, recipient_ref, channel, "
                        "endpoint, state, accepted_at) VALUES "
                        "(%s,%s,%s,'sms',%s,'gateway_accepted',"
                        "clock_timestamp() - %s + %s) "
                        "RETURNING delivery_id::text, accepted_at",
                        (T1, notice, "rp1-win-tick", "+12015550190",
                         reply_thread.WINDOW, margin))
                    inside, inside_at = cur.fetchone()
                    cur.execute(
                        "SELECT accepted_at = now() - %s FROM "
                        "spine.delivery_projections WHERE tenant_id = %s "
                        "AND delivery_id = %s",
                        (reply_thread.WINDOW, T1, edge))
                    self.assertIs(cur.fetchone()[0], True)
                    self.assertEqual(edge_at, bound)
                    self.assertGreater(inside_at, bound)
                    got = reply_thread.thread(cur, tenant_id=T1,
                                              endpoint="+12015550190",
                                              channel="sms")
                    self.assertEqual([d["delivery_id"] for d in got],
                                     [inside])
                    cur.execute("SELECT now()")
                    self.assertEqual(cur.fetchone()[0], start)
                    raise psycopg.Rollback()
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.delivery_projections "
                        "WHERE tenant_id = %s AND endpoint = %s",
                        (T1, "+12015550190"))
            self.assertEqual(cur.fetchone()[0], 0)

    # ── W3 ───────────────────────────────────────────────────────────
    def test_W3_every_delivery_is_listed_most_recent_accept_first(self):
        _, first = self._send("twoa", [("rp1-two-00", "+12015550177")])
        _, second = self._send("twob", [("rp1-two-00", "+12015550177")])
        self.assertLess(first[0][2], second[0][2])
        r = self._post("+12015550177", "is the outage still going on")
        self.assertEqual(r.status_code, 200, r.text)
        self._assert_threaded("+12015550177", second[0][0], first[0][0])
        _, shared = self._send("share", [("rp1-share-00", "+12015550178"),
                                         ("rp1-share-01", "+12015550178")])
        self.assertEqual(len(shared), 2, shared)
        r = self._post("+12015550178", "we both got the notice here")
        self.assertEqual(r.status_code, 200, r.text)
        listed = self._reports("+12015550178")[-1][1]["notice_thread"]
        self.assertEqual(sorted(listed["deliveries"]),
                         sorted(row[0] for row in shared))
        self._assert_threaded("+12015550178", *listed["deliveries"])

    # ── W4 ───────────────────────────────────────────────────────────
    def test_W4_the_STOP_INFO_and_HELP_floors_run_first(self):
        _, rows = self._send("floor", [("rp1-floor-00", "+12015550179")])
        r = self._post("+12015550179", "STOP")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"reply": SMS_STOP_REPLY,
                                    "disposition": "consent",
                                    "emergency_redirect": False})
        self.assertEqual(self._reports("+12015550179"), [])
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.member_contacts WHERE "
                "tenant_id = %s AND endpoint = %s AND opted_out "
                "AND superseded_at IS NULL", (T1, "+12015550179"))
            self.assertEqual(cur.fetchone()[0], 1)
        r = self._post("+12015550179", "INFO")
        self.assertEqual(r.json(), {"reply": SMS_HELP_REPLY,
                                    "disposition": "help",
                                    "emergency_redirect": False})
        self.assertEqual(self._reports("+12015550179"), [])
        r = self._post("+12015550179", " help ")
        self.assertEqual(r.json(), {"reply": SMS_HELP_REPLY,
                                    "disposition": "admitted",
                                    "emergency_redirect": True})
        self.assertEqual(len(self._reports("+12015550179")), 1)
        _, prov = self._assert_threaded("+12015550179", rows[0][0])
        self.assertEqual(prov["sms_keyword"], "HELP")

    # ── W5 ───────────────────────────────────────────────────────────
    def test_W5_a_failed_thread_still_files_the_report_and_logs_no_one(self):
        _, rows = self._send("fail", [("rp1-fail-00", "+12015550181")])
        delivery = rows[0][0]
        text = "my door code stopped working tonight"
        records = []
        handler = logging.Handler(logging.DEBUG)
        handler.emit = records.append
        root = logging.getLogger()
        old_level = root.level
        root.addHandler(handler)
        root.setLevel(logging.DEBUG)
        try:
            with mock.patch.object(
                    reply_thread, "_THREAD_SQL",
                    reply_thread._THREAD_SQL.replace(
                        "d.accepted_at", "d.no_such_column", 1)):
                with TestClient(app, raise_server_exceptions=False) as c:
                    r = c.post("/webhooks/sms/inbound", json={
                        "from_number": "+12015550181", "body": text})
        finally:
            root.removeHandler(handler)
            root.setLevel(old_level)
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["reply"],
                         "Your report was received. " + SMS_SAFETY_LINE)
        reports = self._reports("+12015550181")
        self.assertEqual(len(reports), 1, "the report was not filed")
        self.assertNotIn("notice_thread", reports[0][1])
        mine = [x for x in records if x.name == "packages.spine.reply_thread"]
        self.assertEqual(len(mine), 1, [x.getMessage() for x in mine])
        self.assertIn("UndefinedColumn", mine[0].getMessage())
        for rec in records:
            said = rec.getMessage() + repr(rec.args)
            for secret in ("+12015550181", "+12015550181"[-7:], text,  # #502: tail
                           delivery):
                self.assertNotIn(secret, said)

    def test_W5_a_failed_thread_never_poisons_the_callers_transaction(self):
        with psycopg.connect(db_util.DSN) as conn:
            with conn.transaction():
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id',%s,"
                                "false)", (T1,))
                    with mock.patch.object(
                            reply_thread, "_THREAD_SQL",
                            reply_thread._THREAD_SQL.replace(
                                "d.accepted_at", "d.no_such_column", 1)):
                        got = reply_thread.thread(
                            cur, tenant_id=T1, endpoint="+12015550182",
                            channel="sms")
                    self.assertEqual(got, [])
                    cur.execute("SELECT 1")
                    self.assertEqual(cur.fetchone()[0], 1)

    def test_W5_a_hostile_but_valid_From_files_and_logs_nothing(self):
        # Failure sites in thread(): the tenant assert (server config),
        # the SELECT (server schema), the fetch (server). A sender owns
        # only from_number and the text; both reach SQL as parameters.
        hostile = ("+1555'\"\\--0183" + "x" * 32)[:32]
        self.assertEqual(len(hostile), 32)
        records = []
        handler = logging.Handler(logging.DEBUG)
        handler.emit = records.append
        log = logging.getLogger("packages.spine.reply_thread")
        log.addHandler(handler)
        old_level = log.level
        log.setLevel(logging.DEBUG)
        try:
            r = self._post(hostile, "someone is shouting in the stairwell")
        finally:
            log.removeHandler(handler)
            log.setLevel(old_level)
        if r.status_code == 400:
            self.fail(f"the hostile From was refused at validation, so this leg proves nothing: {r.text}")
        self.assertEqual(r.status_code, 200, r.text)
        reports = self._reports(hostile)
        self.assertEqual(len(reports), 1)
        self.assertNotIn("notice_thread", reports[0][1])
        self.assertEqual(records, [])

    # ── W6 ───────────────────────────────────────────────────────────
    def test_W6_another_campus_or_another_channel_never_threads(self):
        notice, rows = self._send("iso", [("rp1-iso-00", "+12015550184")])
        t2 = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (t2,))
            try:
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, "
                    "display_name, synthetic) VALUES (%s, %s, "
                    "'Fictional Second Campus', true)",
                    (t2, f"rp1-second-{t2[:8]}"))
                cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                            "RETURNING card_id", (t2,))
                t2_card = cur.fetchone()[0]
                cur.execute("INSERT INTO spine.audiences (tenant_id, "
                            "card_id, audience_idx) VALUES (%s,%s,0)",
                            (t2, t2_card))
                cur.execute(
                    "INSERT INTO spine.notices (tenant_id, card_id, "
                    "audience_idx, owner_ref) VALUES (%s,%s,0,"
                    "'second-ops') RETURNING notice_id", (t2, t2_card))
                t2_notice = cur.fetchone()[0]
            finally:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (T1,))
        self._insert_delivery(t2_notice, "rp1-second-00", "+12015550185",
                              accepted_ago="1 hour", tenant=t2)
        self._insert_delivery(notice, "rp1-voice-00", "+12015550186",
                              channel="voice", accepted_ago="1 hour")
        for sender, text in (("+12015550185", "who sent me that message"),
                             ("+12015550186", "I missed a call from campus")):
            with self.subTest(sender=sender):
                r = self._post(sender, text)
                self.assertEqual(r.status_code, 200, r.text)
                self.assertNotIn("notice_thread",
                                 self._reports(sender)[-1][1])
        r = self._post("+12015550184", "the notice reached me fine")
        self._assert_threaded("+12015550184", rows[0][0])

    # ── W8 ───────────────────────────────────────────────────────────
    def test_W8_a_real_send_a_real_reply_and_the_fold_seals_the_thread(self):
        _, rows = self._send("flow", [("rp1-flow-00", "+12015550187")])
        delivery, endpoint, accepted_at, state = rows[0]
        print(f"\nW8 measured delivery row: endpoint={endpoint} accepted_at={accepted_at.isoformat()} state={state}",
              file=sys.stderr)
        self.assertEqual(endpoint, "+12015550187")
        self.assertIsNotNone(accepted_at)
        r = self._post("+12015550187",
                       "I'm scared, what do I do, the hall smells strange")
        self.assertEqual(r.status_code, 200, r.text)
        card, prov = self._assert_threaded("+12015550187", delivery)
        folded = fold_staging(self.conn, tenant_id=T1)
        print(f"W8 fold_staging returned: {folded}", file=sys.stderr)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.events WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'report.received'",
                (T1, card))
            sealed = [row[0] for row in cur.fetchall()]
            cur.execute(
                "SELECT count(*) FROM spine.staging_quarantine WHERE "
                "tenant_id = %s AND staging_row->>'card_id' = %s",
                (T1, card))
            quarantined = cur.fetchone()[0]
        self.assertEqual(len(sealed), 1)
        self.assertEqual(sealed[0]["provenance"]["notice_thread"],
                         self._thread(delivery))
        self.assertEqual(quarantined, 0)


class QueuedReplyThread(_Helpers, unittest.TestCase):
    """W8's queued variant, at the real structural cap, on its own
    database so the filled window touches no other leg."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        _campus(cls)

    def test_W8_a_queued_reply_keeps_the_thread_computed_at_receipt(self):
        _, rows = self._send("queue", [("rp1-queue-00", "+12015550188")])
        delivery = rows[0][0]
        i = 0
        while damper.headroom(self.conn, tenant_id=T1,
                              source_channel="member_sms") > 0:
            r = self._post("+12015550189", f"fire in Fictional Hall room {i}")
            self.assertEqual(r.status_code, 200, r.text)
            self.assertEqual(r.json()["disposition"], "admitted")
            i += 1
        r = self._post("+12015550188", "is it safe to go back inside yet")
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "queued")
        self.assertEqual(self._reports("+12015550188"), [])
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND payload->>'reporter_ref' = %s",
                (T1, "+12015550188"))
            payloads = [row[0] for row in cur.fetchall()]
        self.assertEqual(len(payloads), 1)
        self.assertEqual(payloads[0]["provenance"]["notice_thread"],
                         self._thread(delivery))
        with mock.patch.dict(damper.ADMISSION, {"window_seconds": 0}):
            result = drain_tick(self.conn, tenant_id=T1)
        self.assertGreaterEqual(result["drained"], 1)
        self._assert_threaded("+12015550188", delivery)


if __name__ == "__main__":
    unittest.main()
