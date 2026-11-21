"""Ordinary witnessed access through the actual app, without a database."""
from datetime import datetime, timezone
from importlib import import_module
import json
import os
import unittest
from unittest.mock import MagicMock, patch

import psycopg
from psycopg.pq import TransactionStatus
from fastapi.testclient import TestClient

from packages.spine import access
from packages.spine.api import console_api, oncall_roster, receipt_door, session
from packages.spine.tests.test_console_route_guard import _resolved

api = import_module("packages.spine.api.app")
TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-000000000002"
OPERATOR = "00000000-0000-4000-8000-000000000003"
PAGE = "00000000-0000-4000-8000-000000000005"
REPORT = "00000000-0000-4000-8000-000000000006"
CHECKPOINT = "00000000-0000-4000-8000-000000000004"
HANDLE = "fictional-seat"
EXPORT = f"/api/console/cards/{CARD}/export"
BUNDLE = {"events": [{"card_id": CARD, "payload": {"words": "fictional proof text"}}],
          "checkpoints": [{"checkpoint_id": CHECKPOINT}]}


class AccessRecords(unittest.TestCase):
    def setUp(self):
        self.conn = MagicMock()
        self.cursor = self.conn.cursor.return_value.__enter__.return_value
        self.cursor.fetchone.return_value = (TENANT,)
        self.store = self.enterContext(patch.object(console_api, "_conn"))
        self.store.return_value.__enter__.return_value = self.conn
        self.export = self.enterContext(patch.object(console_api, "export_card", return_value=BUNDLE))
        directory = MagicMock()
        cur = directory.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = lambda: (
            (OPERATOR, HANDLE, "Fictional Operator", "Fictional Campus")
            if cur.execute.call_args.args[0].startswith("SELECT o.operator_id") else (TENANT,))
        scoped = self.enterContext(patch.object(session, "_conn"))
        scoped.return_value.__enter__.return_value = directory
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT,
                                                 "SPINE_DATABASE_URL": "fictional-db",
                                                 "SPINE_SESSION_SECRET": "fictional-test-seed"}))
        self.client = self.enterContext(TestClient(api.app, raise_server_exceptions=False))
        self.client.cookies.set(session.SESSION_COOKIE, session.mint_token(OPERATOR, TENANT))

    @staticmethod
    def staged(cursor):
        return [c.args[1] for c in cursor.execute.call_args_list
                if c.args[0].startswith("INSERT INTO spine.event_staging")]

    def test_export_has_one_audit_event_for_the_witnessed_seat(self):
        result = self.client.get(EXPORT)
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json(), BUNDLE)
        rows = self.staged(self.cursor)
        self.assertEqual(len(rows), 1)
        [(tenant, card, literal, body)] = rows
        self.assertEqual((tenant, card, literal), (TENANT, CARD, "access.export_generated"))
        payload = json.loads(body)
        self.assertEqual(payload["_actor"], {"type": "human", "ref": HANDLE})
        self.assertEqual(payload["purpose"], "export the sealed proof for offline verification")
        self.assertEqual(payload["subjects"], {"card": [CARD]})
        self.assertEqual((payload["tenant"], payload["events"], payload["as_of"]),
                         (TENANT, 1, CHECKPOINT))
        self.assertNotIn("fictional proof text", body)
        self.assertEqual(payload["count"], 1)
        self.assertEqual(datetime.fromisoformat(payload["at"]).tzinfo, timezone.utc)

    def test_a_storage_failure_while_recording_export_withholds_the_bundle(self):
        def execute(sql, *args):
            if sql.startswith("INSERT INTO spine.event_staging"):
                raise psycopg.OperationalError("fictional storage unavailable")

        self.cursor.execute.side_effect = execute
        result = self.client.get(EXPORT)
        self.assertEqual(result.status_code, 500)
        self.assertNotIn("fictional proof text", result.text)

    def test_missing_export_serves_no_bundle_and_stages_no_audit_event(self):
        self.export.side_effect = ValueError("no available proof")
        result = self.client.get(EXPORT)
        self.assertEqual(result.status_code, 404)
        self.assertEqual(self.staged(self.cursor), [])


    def test_current_routes_have_exactly_one_access_class(self):
        resolved, unknown = _resolved()
        self.assertEqual(unknown, [])
        routes = [key for key, _guard, _source in resolved]
        self.assertCountEqual(routes, [
            *access._SEAL, *access._OWN, *access._NONE])

    def test_manual_queue_serves_only_page_metadata(self):
        now = datetime(2026, 11, 21, tzinfo=timezone.utc)
        self.cursor.fetchall.return_value = [(PAGE, "escalation_task", now, now, "backup")]
        with patch.object(oncall_roster, "_conn") as conn:
            conn.return_value.__enter__.return_value = self.conn
            result = self.client.get("/api/console/pages/manual-required")
        self.assertEqual(result.status_code, 200)
        [page] = result.json()["pages"]
        self.assertEqual(set(page), {"page_id", "subject_kind", "escalated_at",
                                     "manual_required_at", "cascade"})
        self.assertEqual(page["page_id"], PAGE)
        self.assertEqual(access.ROUTES["GET /api/console/pages/manual-required"],
                         access.NO_PERSON_DATA)
        self.assertEqual(self.staged(self.cursor), [])

    def test_manual_action_echoes_its_own_inputs_and_records_the_witnessed_operator(self):
        with (patch.object(oncall_roster, "_conn") as conn,
              patch.object(oncall_roster, "record") as record):
            conn.return_value.__enter__.return_value = self.conn
            result = self.client.post(f"/api/console/pages/{PAGE}/manual-fallback",
                                      json={"outcome": "reached", "reached_ref": "desk-example"})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json(), {"page_id": PAGE, "outcome": "reached",
                                         "recorded_by": HANDLE, "reached_ref": "desk-example"})
        record.assert_called_once_with(self.conn, tenant_id=TENANT, page_id=PAGE,
                                      actor_ref=HANDLE, outcome="reached", reached_ref="desk-example")
        self.assertEqual(access.ROUTES["POST /api/console/pages/{page_id}/manual-fallback"],
                         access.NO_PERSON_DATA)
        self.assertEqual(self.staged(self.cursor), [])

    def test_member_receipt_still_serves_the_same_page_when_the_audit_store_fails(self):
        receipt = receipt_door.token(TENANT, REPORT)
        status = receipt_door.Status("received", CARD, None, None)
        with (patch.object(api, "_conn") as read_store,
              patch.object(receipt_door, "status", return_value=status),
              patch.object(access.psycopg, "connect") as audit_store):
            read_store.return_value.__enter__.return_value = self.conn
            audit_store.return_value.__enter__.return_value = self.conn
            success = self.client.get(f"/r/{receipt}")
            audit_store.side_effect = psycopg.OperationalError("fictional storage unavailable")
            with self.assertLogs("packages.spine.access", level="WARNING") as logs:
                outage = self.client.get(f"/r/{receipt}")
        self.assertEqual(success.status_code, 200)
        self.assertEqual((outage.status_code, outage.content), (200, success.content))
        [(tenant, card, literal, body)] = self.staged(self.cursor)
        self.assertEqual((tenant, card, literal), (TENANT, None, "access.member_view"))
        event = json.loads(body)
        self.assertEqual(event["subjects"], {"report": [REPORT]})
        self.assertEqual(event["_actor"], {"type": "system_job", "ref": "receipt_door"})
        self.assertIsNone(event["seat"])
        [message] = logs.records
        self.assertEqual(message.getMessage(), "access seal failed (OperationalError) on GET /r/{receipt}")


    def test_staff_resolution_records_its_read_inside_the_act_transaction(self):
        now = datetime(2026, 11, 21, tzinfo=timezone.utc)
        self.conn.autocommit = True
        self.conn.info.transaction_status = TransactionStatus.IDLE
        self.cursor.fetchone.side_effect = [
            (TENANT,), (PAGE,), (PAGE, "fictional-member", "unreached_timeout", False, now),
            (CARD,), (TENANT,)]
        active = False
        transaction = self.conn.transaction.return_value

        def enter():
            nonlocal active
            active = True

        def exit_transaction(*_):
            nonlocal active
            active = False
            return False

        def execute(sql, *args):
            if sql.startswith("INSERT INTO spine.event_staging"):
                self.assertTrue(active)
                if len(args[0]) == 4 and args[0][2] == "access.member_view":
                    raise psycopg.OperationalError("fictional storage unavailable")

        transaction.__enter__.side_effect = enter
        transaction.__exit__.side_effect = exit_transaction
        self.cursor.execute.side_effect = execute
        result = self.client.post(f"/api/console/escalations/{PAGE}/resolve",
                                  json={"reason": "walked the manual path"})
        self.assertEqual(result.status_code, 500)
        self.assertEqual(transaction.__exit__.call_args.args[0], psycopg.OperationalError)
