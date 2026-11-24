"""The report ID is not authority to record a member-page render.

Real intake replies supply a dedicated render capability; invalid callers must change no stored
state. This proves capability possession and committed facts, not human sight.
"""
import importlib
import json
import os
import unittest
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient

from packages.spine.api import receipt_door
from packages.spine.tests import db_util


class DeflectionCapability(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def setUp(self):
        self.conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(self.conn.close)
        self.tenant = str(uuid4())
        self.conn.execute(
            "INSERT INTO spine.tenants (tenant_id,slug,display_name,synthetic) "
            "VALUES (%s,%s,'Fictional Receipt Campus',true)",
            (self.tenant, "receipt-" + uuid4().hex))
        env = patch.dict(os.environ, SPINE_DATABASE_URL=db_util.DSN,
                         SPINE_TENANT_ID=self.tenant)
        env.start()
        self.addCleanup(env.stop)
        self.client = TestClient(self.api.app)
        self.addCleanup(self.client.close)

    def _report(self, emergency=True):
        response = self.client.post("/api/reports", json={
            "content_text": ("Fire in the fictional library " if emergency else
                             "The fictional library lamp is broken ") + uuid4().hex})
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body["disposition"], "admitted")
        self.assertIs(body["emergency_redirect"], emergency)
        return body

    @staticmethod
    def _path(body):
        return f"/api/reports/{body['report_id']}/deflection-rendered"

    def _stored(self, body):
        card = self.conn.execute(
            "SELECT to_jsonb(c) FROM spine.cards c WHERE tenant_id=%s "
            "AND card_id=%s", (self.tenant, body["card_id"])).fetchone()[0]
        events = self.conn.execute(
            "SELECT staging_id::text,literal,payload FROM spine.event_staging "
            "WHERE tenant_id=%s AND card_id=%s ORDER BY staging_id",
            (self.tenant, body["card_id"])).fetchall()
        return card, events

    def test_the_old_id_only_callback_and_alternate_credentials_cannot_write(self):
        body = self._report()
        before = self._stored(body)
        path = self._path(body)
        attempts = [
            (path, {}),
            (path, {"json": {}}),
            (path, {"json": {"report_id": body["report_id"]}}),
            (path + "?render_token=" + body["render_token"], {}),
            (path, {"headers": {"Authorization": "Bearer " + body["render_token"]}}),
            (path, {"json": {"receipt": body["receipt"]}}),
            (path, {"json": {"render_token": body["receipt"]}}),
        ]
        for target, kwargs in attempts:
            with self.subTest(shape=tuple(kwargs), query="?" in target):
                response = self.client.post(target, **kwargs)
                self.assertIn(response.status_code, (404, 422), response.text)
                self.assertNotIn(body["render_token"], response.text)
                self.assertEqual(self._stored(body), before)

    def test_wrong_report_tenant_domain_and_tampering_fail_before_any_connection(self):
        body = self._report()
        other = self._report()
        wrong = [
            other["render_token"],
            body["receipt"],
            receipt_door.token(str(uuid4()), body["report_id"], domain=self.api._RENDER_DOMAIN),
            receipt_door.token(self.tenant, body["report_id"], domain=b"other-purpose"),
            ("A" if body["render_token"][0] != "A" else "B") + body["render_token"][1:],
            "x" * 43,
        ]
        before = self._stored(body)
        for token in wrong:
            with self.subTest(token_kind=wrong.index(token)):
                with patch.object(self.api, "_conn", side_effect=AssertionError(
                        "unauthenticated callback reached the database")):
                    response = self.client.post(self._path(body), json={"render_token": token})
                self.assertEqual(response.status_code, 404, response.text)
                self.assertEqual(response.json(), {"detail": "unknown report"})
        self.assertEqual(self._stored(body), before)

    def test_the_page_capability_seals_and_retries_but_the_id_stays_powerless(self):
        body = self._report()
        self.assertEqual(receipt_door.read(body["render_token"], self.tenant,
                                           domain=self.api._RENDER_DOMAIN), body["report_id"])
        self.assertNotEqual(body["render_token"], body["receipt"])
        # ~~The public queue exposes the report ID, never its capability.~~
        # Ruling 213 (#534): the queue is no longer public. A caller with no
        # session is refused it; a seat of this campus reads the report ID
        # there, and never its capability. The seat signs in through the
        # real login on its own client, so `self.client` stays a stranger's.
        self.assertEqual(self.client.get("/api/console/queue").status_code,
                         401)
        self.conn.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, "
            "password_hash) VALUES (%s,'receipt-desk','Receipt Desk',"
            "crypt('fictional-desk-password',gen_salt('bf')))",
            (self.tenant,))
        seat = TestClient(self.api.app)
        self.addCleanup(seat.close)
        signed = seat.post("/api/console/session/login", json={
            "handle": "receipt-desk", "password": "fictional-desk-password"})
        self.assertEqual(signed.status_code, 200, signed.text)
        queue = seat.get("/api/console/queue")
        self.assertEqual(queue.status_code, 200, queue.text)
        self.assertIn(body["report_id"], queue.text)
        self.assertNotIn(body["render_token"], queue.text)
        for already in (False, True):
            answer = self.client.post(self._path(body), json={"render_token": body["render_token"]})
            self.assertEqual(answer.status_code, 200, answer.text)
            self.assertEqual(answer.json(), {"sealed": True, "already_sealed": already})
            before = self._stored(body)
            refused = self.client.post(self._path(body))
            self.assertEqual(refused.status_code, 404, refused.text)
            self.assertEqual(self._stored(body), before)
        card, events = self._stored(body)
        self.assertEqual(card["overlay"], "contact_attempted")
        for fact in ("redirect.deflection_sealed", "redirect.contact_attempted"):
            found = [event for event in events if event[1] == fact]
            self.assertEqual(len(found), 1, fact)
            self.assertEqual(found[0][2]["report_ref"], body["report_id"])
        self.assertNotIn(body["render_token"], json.dumps(events))

    def test_a_missing_render_capability_never_restores_the_open_path(self):
        real = receipt_door.token

        def mint(*args, **kwargs):
            if kwargs.get("domain") == self.api._RENDER_DOMAIN:
                raise ValueError("fictional mint failure")
            return real(*args, **kwargs)

        with patch.object(receipt_door, "token", side_effect=mint):
            body = self._report()
        self.assertTrue(body["receipt"])
        self.assertIsNone(body["render_token"])
        before = self._stored(body)
        answer = self.client.post(self._path(body))
        self.assertEqual(answer.status_code, 404, answer.text)
        self.assertEqual(self._stored(body), before)

    def test_the_status_link_cannot_silently_seal_and_render_token_cannot_open_status(self):
        body = self._report()
        before = self._stored(body)
        status = self.client.get(f"/r/{body['receipt']}")
        self.assertEqual(status.status_code, 200, status.text)
        self.assertNotIn(body["render_token"], status.text)
        for credential in ({"receipt": body["receipt"]},
                           {"render_token": body["receipt"]}):
            denied = self.client.post(self._path(body), json=credential)
            self.assertIn(denied.status_code, (404, 422), denied.text)
            self.assertEqual(self._stored(body), before)
        self.assertEqual(self.client.get(f"/r/{body['render_token']}").status_code, 404)
        denied_contest = self.client.post("/api/reports", json={
            "content_text": "The fictional response is wrong.",
            "appeal": {"receipt": body["render_token"]}})
        self.assertEqual(denied_contest.status_code, 404, denied_contest.text)
        self.assertEqual(self._stored(body), before)

    def test_a_calm_page_keeps_its_render_capability_for_its_later_emergency_contest(self):
        body = self._report(emergency=False)
        self.assertTrue(body["render_token"])
        contest = self.client.post("/api/reports", json={
            "content_text": "There is smoke in the fictional library now.",
            "appeal": {"receipt": body["receipt"]}})
        self.assertEqual(contest.status_code, 200, contest.text)
        self.assertTrue(contest.json()["emergency_redirect"])
        self.assertIsNone(contest.json()["render_token"])
        self.assertNotIn(body["render_token"], contest.text)
        sealed = self.client.post(self._path(body), json={"render_token": body["render_token"]})
        self.assertEqual(sealed.status_code, 200, sealed.text)
        self.assertEqual(self._stored(body)[0]["overlay"], "contact_attempted")

    def test_the_campus_draft_flag_does_not_restore_the_open_path(self):
        # A fictional fixture with the flag off; no real-campus activation.
        self.conn.execute("UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s",
                          (self.tenant,))
        body = self._report()
        self.assertIsNone(body["receipt"])
        self.assertIsNone(body["words"])
        self.assertIsNone(body["mark"])
        self.assertTrue(body["render_token"])
        self.assertEqual(self.client.post(self._path(body)).status_code, 404)
        sealed = self.client.post(self._path(body), json={"render_token": body["render_token"]})
        self.assertEqual(sealed.status_code, 200, sealed.text)
