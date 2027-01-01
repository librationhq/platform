"""Ordinary witnessed access through the actual app, without a database."""
from datetime import datetime, timezone
from importlib import import_module
import json
import os
import unittest
from unittest.mock import MagicMock, patch

import psycopg
from psycopg.pq import TransactionStatus
from fastapi.routing import APIRoute
from fastapi.staticfiles import StaticFiles
from fastapi.testclient import TestClient
from starlette.routing import Mount, Route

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
        self.conn = MagicMock(autocommit=True, closed=False, broken=False, isolation_level=None)
        self.conn.info.transaction_status = TransactionStatus.IDLE
        self.cursor = self.conn.cursor.return_value.__enter__.return_value
        self.cursor.fetchone.side_effect = lambda: (
            ("read committed",)
            if (self.cursor.execute.call_args
                and self.cursor.execute.call_args.args[0] == "SHOW transaction_isolation")
            else (True,)
            if (self.cursor.execute.call_args
                and self.cursor.execute.call_args.args[0].startswith("SELECT o.active FROM spine.operators"))
            else (False,)
            if (self.cursor.execute.call_args
                and ("FROM spine.operator_roles" in self.cursor.execute.call_args.args[0]
                     or self.cursor.execute.call_args.args[0].startswith("SELECT EXISTS (SELECT 1 FROM spine.pages p")))
            else ("escalation_task", PAGE, None, None, None)
            if (self.cursor.execute.call_args
                and self.cursor.execute.call_args.args[0].startswith("SELECT p.subject_kind, p.subject_id, p.card_id"))
            else (datetime(2026, 11, 21, tzinfo=timezone.utc), "fictional-link-key")
            if (self.cursor.execute.call_args
                and self.cursor.execute.call_args.args[0].startswith("SELECT clock_timestamp()"))
            else (TENANT,)
        )
        self.store = self.enterContext(patch.object(console_api, "_conn"))
        self.store.return_value.__enter__.return_value = self.conn
        self.export = self.enterContext(patch.object(console_api, "export_card", return_value=BUNDLE))
        directory = MagicMock()
        directory.info = None
        cur = directory.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = lambda: (
            (OPERATOR, HANDLE, "Fictional Operator", "Fictional Campus")
            if cur.execute.call_args.args[0].startswith("SELECT o.operator_id")
            else None if "operator_session_ends" in cur.execute.call_args.args[0]
            else (False,) if "FROM spine.operator_roles" in cur.execute.call_args.args[0]
            else (TENANT,))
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

    def test_dual_control_refusal_on_export_returns_403_and_stages_no_audit_event(self):
        self.export.side_effect = PermissionError(
            "bulk person-data export (160 subjects exceeds threshold 150) "
            "requires two-person dual-control authorization"
        )
        result = self.client.get(EXPORT)
        self.assertEqual(result.status_code, 403)
        self.assertIn("dual-control", result.json()["detail"])
        self.assertEqual(self.staged(self.cursor), [])


    def assert_access_census(self):
        resolved, unknown = _resolved()
        routes = [key for key, _guard, _source in resolved]
        expected = [*access._SEAL, *access._OWN, *access._NONE]
        built = api.CONSOLE_DIST.is_dir()
        # The shared census reports opaque mounts separately. Count only
        # the exact console mount, with the same source and ordering as
        # mount_console. Any other unresolved shape remains a failure.
        self.assertEqual([path for path, _reason in unknown],
                         ["/assets"] if built else [], unknown)
        if built:
            assets, shell = api.app.routes[-2:]
            self.assertIs(type(assets), Mount)
            self.assertEqual((assets.path, assets.name), ("/assets", "console-assets"))
            self.assertIs(type(assets.app), StaticFiles)
            self.assertEqual(assets.app.all_directories, [api.CONSOLE_DIST / "assets"])
            self.assertFalse(assets.app.html)
            self.assertFalse(assets.app.follow_symlink)

            self.assertIs(type(shell), APIRoute)
            self.assertEqual(
                (shell.path, shell.methods), ("/{spa_path:path}", {"GET", "HEAD"})
            )
            self.assertFalse(shell.include_in_schema)
            self.assertEqual(shell.endpoint.__module__, api.__name__)
            self.assertEqual(shell.endpoint.__qualname__, "mount_console.<locals>.console_spa")
            routes.append("MOUNT /assets")
            expected.extend(access._CONSOLE_STATIC)
        self.assertCountEqual(routes, expected)

    def test_current_routes_have_exactly_one_access_class(self):
        self.assert_access_census()
        self.assertEqual(access.ROUTES["MOUNT /assets"], access.NO_PERSON_DATA)
        self.assertEqual(access.ROUTES["GET /{spa_path:path}"], access.NO_PERSON_DATA)

    def test_the_public_console_shell_matches_the_build_state(self):
        shell = self.client.get("/console")
        if not api.CONSOLE_DIST.is_dir():
            self.assertEqual(shell.status_code, 404)
            self.assertEqual(self.client.get("/assets/console.js").status_code, 404)
            return
        self.assertEqual(shell.status_code, 200)
        self.assertEqual(shell.content, (api.CONSOLE_DIST / "index.html").read_bytes())
        asset = next((api.CONSOLE_DIST / "assets").glob("*.js"))
        response = self.client.get(f"/assets/{asset.name}")
        self.assertEqual((response.status_code, response.content), (200, asset.read_bytes()))
        self.assertEqual(self.staged(self.cursor), [])

    def test_an_unclassified_route_is_rejected_by_the_access_census(self):
        async def fixture(request):
            raise AssertionError("the census should only enumerate this route")

        extra = Route("/classification-fixture", fixture)
        with patch.object(api.app.router, "routes", [extra, *api.app.routes]):
            with self.assertRaisesRegex(AssertionError, r"GET /classification-fixture"):
                self.assert_access_census()

    def test_an_unrecognized_mount_is_rejected_by_the_access_census(self):
        async def fixture(scope, receive, send):
            raise AssertionError("the census should only enumerate this mount")

        for path in ("/classification-fixture", "/assets"):
            with self.subTest(path=path):
                routes = list(api.app.routes)
                extra = Mount(path, app=fixture, name="console-assets")
                if path == "/assets" and api.CONSOLE_DIST.is_dir():
                    routes[-2] = extra
                    refusal = r"StaticFiles"
                else:
                    routes.insert(0, extra)
                    refusal = path
                with patch.object(api.app.router, "routes", routes):
                    with self.assertRaisesRegex(AssertionError, refusal):
                        self.assert_access_census()

    def test_manual_queue_serves_only_page_metadata(self):
        now = datetime(2026, 11, 21, tzinfo=timezone.utc)
        self.cursor.fetchall.return_value = [(PAGE, "escalation_task", now, now, "backup", None)]
        with patch.object(oncall_roster, "_conn") as conn:
            conn.return_value.__enter__.return_value = self.conn
            result = self.client.get("/api/console/pages/manual-required")
        self.assertEqual(result.status_code, 200)
        [page] = result.json()["pages"]
        self.assertEqual(set(page), {"page_id", "subject_kind", "escalated_at",
                                     "manual_required_at", "cascade", "item_count"})
        self.assertIsNone(page["item_count"])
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
        [(tenant, card, literal, body, seal_key)] = self.staged(self.cursor)
        self.assertEqual((tenant, card, literal), (TENANT, None, "access.member_view"))
        self.assertIsInstance(seal_key, str)
        self.assertTrue(seal_key)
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
            (TENANT,), (TENANT,), (False,),
            (TENANT,), (PAGE,), (CARD, None),
            (PAGE, "fictional-member", "unreached_timeout", False, now),
            (now,), (TENANT,)]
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

    def test_queue_and_evidence_seal_the_witnessed_operator(self):
        from packages.spine.console.queue import Backlog, QueuePage
        queue_page = QueuePage(
            rows=[], total=0,
            backlog=Backlog(waiting=0, waiting_tripwire=0,
                            oldest_enqueued_at=None, waiting_deferred=0))
        with (patch.object(api, "_conn") as store,
              patch.object(api, "read_queue", return_value=queue_page),
              patch.object(api, "read_evidence", return_value=[])):
            store.return_value.__enter__.return_value = self.conn
            q_res = self.client.get("/api/console/queue")
            e_res = self.client.get(f"/api/console/cards/{CARD}/evidence")
        self.assertEqual((q_res.status_code, e_res.status_code), (200, 200))
        rows = self.staged(self.cursor)
        self.assertEqual(len(rows), 2)
        for (tenant, card, literal, body), expected_route in zip(
                rows, ("GET /api/console/queue",
                       "GET /api/console/cards/{card_id}/evidence")):
            self.assertEqual((tenant, card, literal),
                             (TENANT, None, "access.member_view"))
            payload = json.loads(body)
            self.assertEqual(payload["route"], expected_route)
            self.assertEqual(payload["seat"], HANDLE)
            self.assertEqual(payload["_actor"], {"type": "human", "ref": HANDLE})

    def test_member_ref_is_never_sealed_and_task_notice_ids_record_every_escalation(self):
        ten_digit = "23456" + "78901"
        fictional_phone = "555-" + "0142"
        dialable_phone = "+12015550142"
        for member_ref in (ten_digit, "sis/42", "_mem42", fictional_phone, dialable_phone):
            with self.subTest(member_ref=member_ref):
                served = {"escalations": [{
                    "task_id": PAGE,
                    "notice_id": REPORT,
                    "member_ref": member_ref,
                }]}
                found = access.subjects_of(served)
                self.assertEqual(found, {"notice": [REPORT], "task": [PAGE]})
                self.assertNotIn("member_ref", found)
                self.cursor.execute.reset_mock()
                seat = MagicMock(handle=HANDLE)
                access.seal(self.cursor, "GET /api/console/escalations",
                            tenant_id=TENANT, seat=seat, served=served)
                [(_t, _c, lit, body)] = self.staged(self.cursor)
                self.assertEqual(lit, access.MEMBER_VIEW)
                self.assertNotIn(member_ref, body)
                payload = json.loads(body)
                self.assertEqual(payload["subjects"],
                                 {"notice": [REPORT], "task": [PAGE]})
                self.assertEqual(payload["count"], 2)

        with self.assertRaises(access.Refused):
            access.stage(
                self.cursor, tenant_id=TENANT, literal=access.MEMBER_VIEW,
                card_id=None, actor={"type": "human", "ref": HANDLE},
                payload={
                    "scope": "console.escalations",
                    "route": "GET /api/console/escalations",
                    "purpose": "work the unreached people's restore-reach tasks",
                    "seat": HANDLE,
                    "subjects": {"member_ref": [fictional_phone]},
                    "count": 1,
                    "at": datetime.now(timezone.utc).isoformat(),
                })

    def test_numeric_operator_handle_seals_without_phone_false_positive_while_non_seat_pii_refuses(self):
        ten_digit = "23456" + "78901"
        for seat_handle in (ten_digit, f"seat-{ten_digit}"):
            with self.subTest(seat_handle=seat_handle):
                self.cursor.execute.reset_mock()
                access.seal(self.cursor, "GET /api/console/cards/{card_id}/ledger",
                            tenant_id=TENANT, seat=MagicMock(handle=seat_handle),
                            subjects={"card": [CARD]})
                [(_t, _c, lit, body)] = self.staged(self.cursor)
                self.assertEqual(lit, access.MEMBER_VIEW)
                payload = json.loads(body)
                self.assertEqual(payload["seat"], seat_handle)
                self.assertEqual(payload["_actor"],
                                 {"type": "human", "ref": seat_handle})

        # Non-seat PII, mismatched actor ref, whitespace seat, and real email seat stay refused.
        for label, seat_val, actor, extra_subjects in (
            ("phone_in_subjects", HANDLE, {"type": "human", "ref": HANDLE},
             {"card": [ten_digit]}),
            ("mismatched_actor_phone", HANDLE, {"type": "human", "ref": ten_digit},
             {"card": [CARD]}),
            ("whitespace_seat", f"seat {ten_digit}",
             {"type": "human", "ref": f"seat {ten_digit}"}, {"card": [CARD]}),
            ("real_email_seat", "ops@" + "realcampus.org",
             {"type": "human", "ref": "ops@" + "realcampus.org"},
             {"card": [CARD]}),
        ):
            with self.subTest(refused=label):
                with self.assertRaises(access.Refused):
                    access.stage(
                        self.cursor, tenant_id=TENANT,
                        literal=access.MEMBER_VIEW, card_id=None,
                        actor=actor,
                        payload={
                            "scope": "console.card_ledger",
                            "route": "GET /api/console/cards/{card_id}/ledger",
                            "purpose": "read one card's sealed record",
                            "seat": seat_val,
                            "subjects": extra_subjects,
                            "count": 1,
                            "at": datetime.now(timezone.utc).isoformat(),
                        })
