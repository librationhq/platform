"""R-S1.sms-help: ruling 19's reply AND human-readable card.

Written failure modes: an early HELP return drops intake; a queued HELP
loses its keyword or falsely claims admission; INFO accidentally files;
a storage failure is masked by a success reply. Drive the public webhook
through real PostgreSQL, then read its card through the human queue.
These witnesses are candidates for E*, not a self-admission to that set.

Appended 2026-10-31: ruling 19's reply and card stand unchanged, and a text
whose every word is HELP is now also held, laned as an emergency and paged,
as a bare reserved word is; so its reply carries `emergency_redirect` True
and its card reads `engaged`. INFO stays reply-only and unflagged.
"""
import os
import unittest
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api.app import SMS_HELP_REPLY, app
from packages.spine.intake import damper
from packages.spine.intake.worker import drain_tick
from packages.spine.tests import db_util
from packages.spine.tests.app_role_fixture import install_app_login


class SmsHelp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = install_app_login(cls)
        cls.environment = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": db_util.TENANT,
        })
        cls.environment.start()
        cls.addClassCleanup(cls.environment.stop)
        cls.client = TestClient(app)
        cls.addClassCleanup(cls.client.close)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                        (db_util.TENANT,))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) "
                "VALUES (%s, 'help-fictional-member', 'sms', '+15550160', "
                "'sis.contacts', now(), now())", (db_util.TENANT,))

    def _post(self, sender, body):
        return self.client.post("/webhooks/sms/inbound", json={
            "from_number": sender, "body": body})

    def _reports(self, sender):
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT card_id, report_id, content_text, verification_tier, "
                "source_channel, provenance FROM spine.reports "
                "WHERE tenant_id = %s AND reporter_ref = %s",
                (db_util.TENANT, sender))
            return cur.fetchall()

    def _assert_card(self, sender, body, matched):
        rows = self._reports(sender)
        self.assertEqual(len(rows), 1, "HELP did not file exactly one report")
        card, report, text, tier, channel, provenance = rows[0]
        self.assertEqual(text, body)
        self.assertEqual(tier, "unverified")
        self.assertEqual(channel, "member_sms")
        self.assertEqual(provenance["sms_keyword"], "HELP")
        self.assertEqual(provenance["source"], "member_sms")
        self.assertEqual(provenance["chain"], "relay")
        self.assertIs(provenance["endpoint_matched"], matched)
        self.assertTrue(provenance["time"])
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'report.received'",
                (db_util.TENANT, card))
            self.assertEqual(cur.fetchone()[0]["provenance"], provenance)
        response = self.client.get("/api/console/queue")
        self.assertEqual(response.status_code, 200, response.text)
        cards = [row for row in response.json()["rows"]
                 if row["card_id"] == str(card)]
        self.assertEqual(len(cards), 1, "the human intake queue lost HELP")
        self.assertEqual(cards[0]["report_id"], str(report))
        self.assertFalse(cards[0]["content_withheld"])
        self.assertEqual(cards[0]["content_text"], body)
        self.assertEqual(cards[0]["content_text"].strip().upper(), "HELP")
        self.assertEqual(cards[0]["verification_tier"], "unverified")
        self.assertEqual(cards[0]["source_channel"], "member_sms")
        self.assertEqual(cards[0]["overlay"], "engaged",
                         "a bare HELP was filed for human intake but held by "
                         "nobody")

    def test_HELP_files_a_marked_card_visible_to_human_intake(self):
        for sender, body, matched in (("+15550160", " \tHeLp\n", True),
                                      ("+15550161", "HELP", False)):
            with self.subTest(matched=matched):
                response = self._post(sender, body)
                self.assertEqual(response.status_code, 200, response.text)
                self._assert_card(sender, body, matched)
                self.assertEqual(response.json(), {
                    "reply": SMS_HELP_REPLY, "disposition": "admitted",
                    "emergency_redirect": True})

    def test_INFO_remains_reply_only(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.intake_overflow")
            before = cur.fetchone()[0]
        response = self._post("+15550162", " \tInFo\n")
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {
            "reply": SMS_HELP_REPLY, "disposition": "help",
            "emergency_redirect": False})
        self.assertEqual(self._reports("+15550162"), [])
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.intake_overflow")
            self.assertEqual(cur.fetchone()[0], before)

    def test_a_database_failure_is_not_a_successful_HELP_reply(self):
        with mock.patch("packages.spine.api.app._conn",
                        side_effect=psycopg.OperationalError("fixture outage")):
            with TestClient(app, raise_server_exceptions=False) as client:
                response = client.post("/webhooks/sms/inbound", json={
                    "from_number": "+15550163", "body": "HELP"})
        self.assertEqual(response.status_code, 500)
        self.assertEqual(self._reports("+15550163"), [])

    def test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it(self):
        # Only this fixture's window is extended. Keep the real cap20 and
        # real webhook admissions; a missed precondition fails, never loops.
        self.assertEqual(damper.ADMISSION['unverified_per_window'], 20)
        with mock.patch.dict(damper.ADMISSION, {'window_seconds': 3600}):
            slots = damper.headroom(self.conn, tenant_id=db_util.TENANT,
                                    source_channel='member_sms')
            self.assertTrue(0 <= slots <= 20)
            for _ in range(slots):
                response = self._post('+15550164', 'fire in Fictional Hall')
                self.assertEqual(response.status_code, 200, response.text)
                self.assertEqual(response.json()['disposition'], 'admitted')
            self.assertEqual(damper.headroom(
                self.conn, tenant_id=db_util.TENANT,
                source_channel='member_sms'), 0, 'FIXTURE: bounded fill missed cap')
            response = self._post("+15550165", " help ")
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json(), {
                "reply": SMS_HELP_REPLY, "disposition": "queued",
                "emergency_redirect": True})
            self.assertEqual(self._reports("+15550165"), [],
                             "queued HELP falsely acquired an immediate card")
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT payload, priority FROM spine.intake_overflow "
                    "WHERE tenant_id = %s AND payload->>'reporter_ref' = %s",
                    (db_util.TENANT, "+15550165"))
                rows = cur.fetchall()
            payloads = [row[0] for row in rows]
            self.assertEqual(len(payloads), 1)
            # past the cap a bare HELP waits in the emergency lane, as a queued
            # SOS does (test_sms_inbound W3)
            self.assertEqual(rows[0][1], "tripwire_lexicon")
            self.assertEqual(payloads[0]["content_text"], " help ")
            self.assertEqual(payloads[0]["provenance"]["sms_keyword"], "HELP")
            self.assertEqual(payloads[0]["provenance"]["chain"], "relay")
            self.assertIs(payloads[0]["provenance"]["endpoint_matched"], False)
            self.assertEqual(payloads[0]["verification_tier"], "unverified")
            queue = self.client.get("/api/console/queue")
            self.assertEqual(queue.status_code, 200, queue.text)
            self.assertEqual(queue.json()["backlog"]["waiting"], 1)
        # Advance the fixture's window without changing stored timestamps
        # or mocking a successful drain. All storage/reader paths stay real.
        with mock.patch.dict(damper.ADMISSION, {"window_seconds": 0}):
            result = drain_tick(self.conn, tenant_id=db_util.TENANT)
        self.assertEqual(result["drained"], 1)
        self._assert_card("+15550165", " help ", False)
        self.assertEqual(self.client.get("/api/console/queue").json()
                         ["backlog"]["waiting"], 0)
