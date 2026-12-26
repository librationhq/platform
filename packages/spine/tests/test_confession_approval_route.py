"""In-process approval checks with fictional operators and a recording cursor."""

import json
import os
import unittest
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone, tzinfo
from types import SimpleNamespace
from unittest.mock import MagicMock, call, patch

from fastapi.testclient import TestClient
from psycopg import pq

from packages.spine.api import console_api, session
from packages.spine.api.app import app
from packages.spine.notify import compose, confession

TENANT = "00000000-0000-4000-8000-000000000001"
CARD = "00000000-0000-4000-8000-000000000002"
CORRECTION = "00000000-0000-4000-8000-000000000003"
NOTICE = "00000000-0000-4000-8000-000000000004"
APPROVAL = "00000000-0000-4000-8000-000000000005"
APPROVER = "dean-rivera"
APPROVER_ID = "00000000-0000-4000-8000-000000000007"
SELECTOR = {"operator_id": "00000000-0000-4000-8000-000000000006",
            "handle": "ops-lead"}
WINDOW = "2099-02-05T12:00:00.000123+05:30"
UTC_WINDOW = "2099-02-05T06:30:00.000123+00:00"


class ConfessionApprovalRoute(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}))
        self.client = self.enterContext(TestClient(app, raise_server_exceptions=False))
        self.conn = MagicMock()
        self.conn.info = None
        self.cur = self.conn.cursor.return_value.__enter__.return_value
        self.open_conn = self.enterContext(
            patch.object(console_api, "_conn", return_value=nullcontext(self.conn)))
        shield_conn = MagicMock()
        shield_conn.info = None
        shield_cur = shield_conn.cursor.return_value.__enter__.return_value
        shield_cur.fetchone.side_effect = lambda: (
            (False,)
            if (shield_cur.execute.call_args
                and "FROM spine.operator_roles" in shield_cur.execute.call_args.args[0])
            else (TENANT,)
        )
        self.enterContext(
            patch.object(console_api, "_shield_conn", return_value=nullcontext(shield_conn)))
        self.authorize = self.enterContext(
            patch.object(
                console_api,
                "authorize_confession_send_record",
                return_value=confession.AuthorizedConfession(
                    notice_id=NOTICE,
                    approved_by=APPROVER,
                    authorized_by="recorded-ops",
                ),
            )
        )
        self.verify_token = self.enterContext(patch.object(
            session, "_verify_token", return_value={"op": SELECTOR["operator_id"], "tid": TENANT,
                                                    "sid": "00000000-0000-4000-8000-000000000008"},
        ))
        self.enterContext(patch.object(session, "_session_is_open", return_value=True))
        self.resolve_operator = self.enterContext(patch.object(
            session, "_resolve_operator",
            return_value=session.WitnessedOperator(
                **SELECTOR, tenant_id=TENANT,
                display_name="Fictional operations seat", campus="example.edu"),
        ))

    def post(self, window=WINDOW, *, witnessed=True, **extra):
        headers = {"cookie": f"{session.SESSION_COOKIE}=fictional-session"} if witnessed else {}
        return self.client.post(
            f"/api/console/cards/{CARD}/confessions",
            json={"correction_event_id": CORRECTION, "expiry": window, **extra},
            headers=headers)

    def test_route_passes_the_witnessed_seat_and_reads_the_record(self):
        # A deliberately distinct read-back distinguishes a database read
        # from a session echo, even when normal values would agree.
        self.cur.fetchone.side_effect = [(TENANT,), (TENANT,), (False,), (1,)]
        response = self.post()
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json(), {
            "notice_id": NOTICE, "state": "approved",
            "approved_by": APPROVER, "authorized_by": "recorded-ops",
        })
        self.authorize.assert_called_once_with(
            self.conn, tenant_id=TENANT, card_id=CARD, correction_event_id=CORRECTION,
            expiry=datetime.fromisoformat(WINDOW), authorizer=SELECTOR,
        )

    def test_the_approver_can_select_the_window(self):
        self.verify_token.return_value["op"] = APPROVER_ID
        self.resolve_operator.return_value.operator_id = APPROVER_ID
        self.resolve_operator.return_value.handle = APPROVER
        self.cur.fetchone.side_effect = [(TENANT,), (TENANT,), (False,), (1,)]
        self.authorize.return_value = confession.AuthorizedConfession(
            notice_id=NOTICE, approved_by=APPROVER, authorized_by=APPROVER,
        )
        response = self.post()
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(
            (response.json()["approved_by"], response.json()["authorized_by"]),
            (APPROVER, APPROVER),
        )
        self.assertEqual(self.authorize.call_args.kwargs["authorizer"], {
            "operator_id": APPROVER_ID, "handle": APPROVER,
        })

    def test_missing_recorded_selector_does_not_echo_the_session(self):
        self.cur.fetchone.side_effect = [(TENANT,), (TENANT,), (False,), (1,)]
        self.authorize.return_value = SimpleNamespace(
            notice_id=NOTICE, approved_by=APPROVER, authorized_by=None,
        )
        self.assertEqual(self.post().status_code, 500)

    def test_missing_session_and_unwitnessed_fields_stop_before_writes(self):
        self.assertEqual(self.post(witnessed=False).status_code, 401)
        self.assertEqual(self.post(authorizer=SELECTOR).status_code, 422)
        self.assertEqual(self.post("2099-02-05T12:00:00.000123").status_code, 422)
        self.open_conn.assert_not_called()
        self.authorize.assert_not_called()

    def test_expired_window_is_a_422_before_opening_the_connection(self):
        self.assertEqual(self.post("2000-02-05T12:00:00+05:30").status_code, 422)
        self.open_conn.assert_not_called()
        self.authorize.assert_not_called()

    def test_an_authorization_refusal_is_a_409(self):
        self.cur.fetchone.side_effect = [(TENANT,), (TENANT,), (False,), (1,)]
        self.authorize.side_effect = ValueError("fictional authorization refusal")
        response = self.post()
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.json(), {"detail": "fictional authorization refusal"})


class ConfessionExpiryBoundary(unittest.TestCase):
    def authorize(self, conn, expiry):
        return confession.authorize_confession_send(
            conn, tenant_id=TENANT, card_id=CARD, correction_event_id=CORRECTION,
            expiry=expiry, authorizer=SELECTOR,
        )

    def _tenant_only_conn(self):
        conn = MagicMock(autocommit=True)
        conn.info.transaction_status = pq.TransactionStatus.IDLE
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [(TENANT,)]
        return conn, cur

    def test_window_must_be_representable_in_utc_before_connection_use(self):
        conn, cur = self._tenant_only_conn()
        expiry = datetime.max.replace(tzinfo=timezone(-timedelta(hours=1)))
        with self.assertRaisesRegex(ValueError, "expiry"):
            self.authorize(conn, expiry)
        self.assertEqual(
            [c.args[0] for c in cur.execute.call_args_list],
            ["SELECT spine.current_tenant()"],
        )

    def test_timezone_without_an_offset_is_naive_before_connection_use(self):
        class UnspecifiedOffset(tzinfo):
            def utcoffset(self, dt):
                return None

        conn, cur = self._tenant_only_conn()
        expiry = datetime.fromisoformat(WINDOW).replace(tzinfo=UnspecifiedOffset())
        with self.assertRaisesRegex(ValueError, "expiry"):
            self.authorize(conn, expiry)
        self.assertEqual(
            [c.args[0] for c in cur.execute.call_args_list],
            ["SELECT spine.current_tenant()"],
        )

    def test_authorization_carries_the_same_instant_in_utc(self):
        conn = MagicMock(autocommit=True)
        conn.info.transaction_status = pq.TransactionStatus.IDLE
        conn.cursor.return_value.__enter__.return_value.fetchone.side_effect = [
            (TENANT,), (True,),
        ]
        with patch.object(confession, "_authorize_under_the_lease", return_value=NOTICE) as authorize:
            self.assertEqual(self.authorize(conn, datetime.fromisoformat(WINDOW)), NOTICE)
        expiry = authorize.call_args.kwargs["expiry"]
        self.assertEqual(expiry.isoformat(timespec="microseconds"), UTC_WINDOW)


class ConfessionApprovalPayload(unittest.TestCase):
    def approval(self, harm, **extra):
        conn = MagicMock()
        cur = conn.cursor.return_value.__enter__.return_value
        cur.fetchone.side_effect = [
            (CARD, 0, "draft", harm, None), ("snapshot",),
            ("open",), (APPROVAL,), (NOTICE,),
        ]
        cur.rowcount = 1
        locked = SimpleNamespace(card_id=CARD, audience_idx=0,
                                 harm_correction=harm, state="draft",
                                 approval_id=None, base="triaged", protect="unknown")
        with (patch.object(compose, "assert_session_tenant"),
              patch.object(compose, "_read_approver_roles", return_value=(True, set())),
              patch.object(compose, "_refuse_under_freeze"),
              patch.object(compose, "rendering_artifact", return_value={}),
              patch.object(compose, "artifact_hash", return_value="artifact-hash"),
              patch.object(compose, "snapshot_commitment", return_value="snapshot-digest"),
              patch.object(compose, "lock_notice_parent", return_value=locked)):
            result = compose.record_approval(
                conn, tenant_id=TENANT, notice_id=NOTICE, approver_ref=APPROVER,
                reason="the fictional harm was recorded", **extra,
            )
        self.assertEqual(result, APPROVAL)
        [insert] = [call.args for call in cur.execute.call_args_list
                    if call.args[0].startswith("INSERT INTO spine.event_staging ")]
        stage_call = call.cursor().__enter__().execute(*insert)
        history = conn.mock_calls
        self.assertLess(history.index(call.transaction().__enter__()), history.index(stage_call))
        self.assertLess(history.index(stage_call), history.index(call.transaction().__exit__(None, None, None)))
        return json.loads(insert[1][2])

    def test_approval_seals_a_selected_window_in_utc_and_preserves_the_actor(self):
        payload = self.approval(
            True, authorized_by=SELECTOR, expiry=datetime.fromisoformat(WINDOW),
        )
        self.assertEqual(payload, {
            "notice_id": NOTICE, "approval_id": APPROVAL,
            "_actor": {"type": "human", "ref": APPROVER},
            "authorized_by": SELECTOR, "expiry": UTC_WINDOW,
        })

    def test_ordinary_approval_keeps_its_three_keys(self):
        self.assertEqual(self.approval(False), {
            "notice_id": NOTICE, "approval_id": APPROVAL,
            "_actor": {"type": "human", "ref": APPROVER},
        })
