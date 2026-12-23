"""Issue #2370 zero-DB tests: console_authorize_confession must not open a
post-commit autocommit cursor and must enforce assert_session_tenant on its
pre-check cursor."""
from __future__ import annotations

import os
import unittest
from contextlib import nullcontext
from datetime import datetime
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from packages.spine.api import console_api, session
from packages.spine.api.app import app

TENANT = "00000000-0000-4000-8000-000000000001"
OTHER_TENANT = "00000000-0000-4000-8000-000000000002"
CARD = "00000000-0000-4000-8000-000000000010"
CORRECTION = "00000000-0000-4000-8000-000000000011"
NOTICE = "00000000-0000-4000-8000-000000000012"
APPROVER = "dean-rivera"
SELECTOR = {
    "operator_id": "00000000-0000-4000-8000-000000000013",
    "handle": "ops-lead",
}
WINDOW = "2099-02-05T12:00:00.000123+05:30"


class ConsoleAuthorizeConfessionNoPostCommitRead(unittest.TestCase):
    def setUp(self):
        self.enterContext(patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT}))
        self.client = self.enterContext(
            TestClient(app, raise_server_exceptions=False)
        )
        self.conn = MagicMock()
        self.conn.info = None
        self.cur = self.conn.cursor.return_value.__enter__.return_value
        self.enterContext(
            patch.object(console_api, "_conn", return_value=nullcontext(self.conn))
        )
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
            patch.object(console_api, "_shield_conn", return_value=nullcontext(shield_conn))
        )
        self.enterContext(
            patch.object(
                session,
                "_verify_token",
                return_value={
                    "op": SELECTOR["operator_id"],
                    "tid": TENANT,
                    "sid": "00000000-0000-4000-8000-000000000014",
                },
            )
        )
        self.enterContext(patch.object(session, "_session_is_open", return_value=True))
        self.enterContext(
            patch.object(
                session,
                "_resolve_operator",
                return_value=session.WitnessedOperator(
                    **SELECTOR,
                    tenant_id=TENANT,
                    display_name="Fictional operations seat",
                    campus="example.edu",
                ),
            )
        )

    def _post(self):
        return self.client.post(
            f"/api/console/cards/{CARD}/confessions",
            json={"correction_event_id": CORRECTION, "expiry": WINDOW},
            headers={"cookie": f"{session.SESSION_COOKIE}=fictional-session"},
        )

    def test_no_post_commit_cursor_survives_concurrent_withdraw(self):
        """After the confession authorization commits, the route must open ZERO
        post-commit cursors and return 200 with the committed record even if a
        concurrent withdraw immediately clears spine.notices.approval_id."""
        from packages.spine.notify.confession import AuthorizedConfession

        post_commit_queries: list[str] = []
        committed = False

        def fake_execute(sql, params=None):
            if committed:
                post_commit_queries.append(sql)

        self.cur.execute.side_effect = fake_execute
        # Pre-check cursor: (1) assert_session_tenant -> (TENANT,),
        # (2) roles.is_shield_seat tenant + role check -> (TENANT,), (False,),
        # (3) SELECT 1 -> (1,).
        # If a post-commit read executes, fetchone returns None (simulating a
        # concurrent withdraw clearing approval_id) and causes HTTP 500.
        self.cur.fetchone.side_effect = [(TENANT,), (TENANT,), (False,), (1,), None]

        def fake_authorize(*args, **kwargs):
            nonlocal committed
            committed = True
            return AuthorizedConfession(
                notice_id=NOTICE,
                approved_by=APPROVER,
                authorized_by="recorded-ops",
            )

        with patch.object(
            console_api,
            "authorize_confession_send_record",
            side_effect=fake_authorize,
        ) as auth_mock:
            response = self._post()

        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(
            response.json(),
            {
                "notice_id": NOTICE,
                "state": "approved",
                "approved_by": APPROVER,
                "authorized_by": "recorded-ops",
            },
        )
        self.assertEqual(
            post_commit_queries,
            [],
            "console_authorize_confession opened a post-commit cursor",
        )
        self.assertEqual(
            self.conn.cursor.call_count,
            1,
            "only the pre-check cursor should be opened at the route layer",
        )
        auth_mock.assert_called_once_with(
            self.conn,
            tenant_id=TENANT,
            card_id=CARD,
            correction_event_id=CORRECTION,
            expiry=datetime.fromisoformat(WINDOW),
            authorizer=SELECTOR,
        )

    def test_precheck_cursor_calls_assert_session_tenant_and_fails_closed(self):
        """Unset, mismatched, or malformed app.tenant_id on the pre-check cursor
        must fail closed (HTTP 500), never returning a false 404 or 409."""
        for label, side_effect in (
            ("unset", [(None,), (1,)]),
            ("mismatched", [(OTHER_TENANT,), (1,)]),
            ("malformed", [ValueError("invalid input syntax for type uuid")]),
        ):
            with self.subTest(case=label):
                self.cur.reset_mock()
                self.cur.execute.side_effect = None
                self.cur.fetchone.side_effect = side_effect
                with patch.object(
                    console_api,
                    "authorize_confession_send_record",
                    create=True,
                ) as auth_mock:
                    response = self._post()
                self.assertEqual(
                    response.status_code,
                    500,
                    f"expected fail-closed 500 for {label} app.tenant_id, got {response.status_code}: {response.text}",
                )
                auth_mock.assert_not_called()
                executed_sql = [c.args[0] for c in self.cur.execute.call_args_list]
                self.assertTrue(
                    any("spine.current_tenant()" in sql for sql in executed_sql),
                    f"assert_session_tenant did not query spine.current_tenant(): {executed_sql}",
                )
                self.assertFalse(
                    any("FROM spine.events" in sql for sql in executed_sql),
                    f"pre-check queried spine.events despite {label} app.tenant_id",
                )

    def test_missing_recorded_authorizer_fails_closed_without_session_echo(self):
        """Empty, None, whitespace-only, or zero-width approved_by or
        authorized_by must all fail closed (500) rather than echo the session."""
        from types import SimpleNamespace

        for label, approved_by, authorized_by in (
            ("empty-authorized", APPROVER, ""),
            ("none-authorized", APPROVER, None),
            ("whitespace-authorized", APPROVER, "   "),
            ("zwsp-authorized", APPROVER, "\u200b"),
            ("empty-approver", "", "recorded-ops"),
            ("none-approver", None, "recorded-ops"),
            ("whitespace-approver", "   ", "recorded-ops"),
            ("zwsp-approver", "\u200b", "recorded-ops"),
        ):
            with self.subTest(case=label):
                self.cur.fetchone.side_effect = [(TENANT,), (TENANT,), (False,), (1,)]
                with patch.object(
                    console_api,
                    "authorize_confession_send_record",
                    return_value=SimpleNamespace(
                        notice_id=NOTICE,
                        approved_by=approved_by,
                        authorized_by=authorized_by,
                    ),
                ):
                    response = self._post()
                self.assertEqual(
                    response.status_code,
                    500,
                    f"expected 500 for {label}, got {response.status_code}: {response.text}",
                )

    def test_route_returns_404_when_correction_missing_after_tenant_check(self):
        """A lawful session tenant with no matching folded correction still
        returns flat 404 without calling authorize_confession_send_record."""
        self.cur.fetchone.side_effect = [(TENANT,), (TENANT,), (False,), None]
        with patch.object(console_api, "authorize_confession_send_record") as auth_mock:
            response = self._post()
        self.assertEqual(response.status_code, 404, response.text)
        auth_mock.assert_not_called()


class AuthorizeConfessionInTransactionRead(unittest.TestCase):
    def _mock_committing_conn(self, *, recorded_row=(APPROVER, "recorded-ops"), update_row=("00000000-0000-4000-8000-000000000015",), rowcount=1):
        from psycopg import pq

        conn = MagicMock(autocommit=True)
        conn.info.transaction_status = pq.TransactionStatus.IDLE
        cur = conn.cursor.return_value.__enter__.return_value
        cur.rowcount = rowcount
        # Sequence of fetchone/fetchall calls inside _run_under_confession_lease
        # + _authorize_under_the_lease_record:
        # 1. Pre-lock assert_session_tenant -> (TENANT,)
        # 2. pg_advisory_lock (no fetchone)
        # 3. Post-lock assert_session_tenant -> (TENANT,)
        # 4. _refuse_under_freeze (patched out)
        # 5. SELECT literal, actor_type, actor_ref, payload, card_id FROM spine.events
        # 6. double-arm guard fetchall -> []
        # 7. SELECT base, protect FROM spine.cards -> ("active", "guiding")
        # 7b. #636 pre-mint _read_approver_roles:
        #     assert_session_tenant -> (TENANT,),
        #     SELECT o.active -> (True,),
        #     is_shield_seat: assert_session_tenant -> (TENANT,), shield -> (False,),
        #     SELECT r.zone fetchall -> [(None,)]
        # 8. C1a + C1b (patched out)
        # 9. Step 6 tx: assert_session_tenant -> (TENANT,)
        # 10. Step 6 tx: UPDATE spine.notices ... RETURNING approval_id -> update_row
        # 11. Step 6 tx: SELECT a.approver_ref, ... FROM spine.approvals JOIN spine.event_staging -> recorded_row
        # 12. Step 6 tx: INSERT INTO spine.outbox
        # 13. finally: pg_advisory_unlock -> (True,)
        cur.fetchone.side_effect = [
            (TENANT,),
            (TENANT,),
            (
                "correction.issued",
                "human",
                APPROVER,
                {
                    "harmed_recipients": ["member-fictional-1"],
                    "corrects_notice_id": "00000000-0000-4000-8000-000000000016",
                    "reason": "the stair lamp was out",
                },
                CARD,
            ),
            ("active", "guiding"),
            (TENANT,),
            (True,),
            (TENANT,),
            (False,),
            (TENANT,),
            update_row,
            recorded_row,
            (True,),
        ]
        cur.fetchall.side_effect = [[], [(None,)]]
        return conn, cur

    def test_in_transaction_read_excludes_quarantine_orders_deterministically_and_arms_after(self):
        from packages.spine.notify import confession

        conn, cur = self._mock_committing_conn()
        with (
            patch.object(confession, "_refuse_under_freeze"),
            patch.object(confession, "mint_correction_audience", return_value="snap-1"),
            patch.object(confession, "compose_and_approve_confession", return_value=NOTICE),
        ):
            recorded = confession.authorize_confession_send_record(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                correction_event_id=CORRECTION,
                expiry=datetime.fromisoformat(WINDOW),
                authorizer=SELECTOR,
            )

        self.assertEqual(
            recorded,
            confession.AuthorizedConfession(
                notice_id=NOTICE,
                approved_by=APPROVER,
                authorized_by="recorded-ops",
            ),
        )
        executed = [c.args[0] for c in cur.execute.call_args_list]
        update_idx = next(i for i, q in enumerate(executed) if q.startswith("UPDATE spine.notices SET expiry"))
        read_idx = next(i for i, q in enumerate(executed) if "FROM spine.approvals a" in q)
        outbox_idx = next(i for i, q in enumerate(executed) if q.startswith("INSERT INTO spine.outbox"))
        self.assertLess(update_idx, read_idx)
        self.assertLess(read_idx, outbox_idx)
        self.assertIn("RETURNING approval_id", executed[update_idx])
        self.assertIn("spine.staging_quarantine", executed[read_idx])
        self.assertIn("NOT EXISTS", executed[read_idx])
        self.assertIn("ORDER BY s.created_at ASC, s.staging_seq ASC LIMIT 1", executed[read_idx])
        self.assertNotIn("s.staging_id DESC", executed[read_idx])
        # assert_session_tenant ran inside Step 6's transaction too (2nd current_tenant check)
        tenant_checks = [i for i, q in enumerate(executed) if "spine.current_tenant()" in q]
        self.assertGreaterEqual(len(tenant_checks), 2)
        self.assertLess(tenant_checks[-1], update_idx)

    def test_missing_or_quarantined_authorizer_raises_before_outbox_insert(self):
        """None, empty, whitespace-only, or zero-width values in either
        approved_by or authorized_by must all fail closed BEFORE outbox arming."""
        from packages.spine.notify import confession

        for bad_row in (
            None,
            (APPROVER, None),
            (APPROVER, ""),
            (APPROVER, "   "),
            (APPROVER, "\u200b"),
            (None, "recorded-ops"),
            ("", "recorded-ops"),
            ("   ", "recorded-ops"),
            ("\u200b", "recorded-ops"),
        ):
            with self.subTest(recorded_row=bad_row):
                conn, cur = self._mock_committing_conn(recorded_row=bad_row)
                # On RuntimeError inside Step 6, finally still runs pg_advisory_unlock -> (True,)
                with (
                    patch.object(confession, "_refuse_under_freeze"),
                    patch.object(confession, "mint_correction_audience", return_value="snap-1"),
                    patch.object(confession, "compose_and_approve_confession", return_value=NOTICE),
                    self.assertRaisesRegex(RuntimeError, "no recorded authorizer"),
                ):
                    confession.authorize_confession_send_record(
                        conn,
                        tenant_id=TENANT,
                        card_id=CARD,
                        correction_event_id=CORRECTION,
                        expiry=datetime.fromisoformat(WINDOW),
                        authorizer=SELECTOR,
                    )
                executed = [c.args[0] for c in cur.execute.call_args_list]
                self.assertFalse(
                    any(q.startswith("INSERT INTO spine.outbox") for q in executed),
                    f"outbox must not be armed for bad recorded_row={bad_row!r}",
                )

    def test_authorize_confession_send_preserves_str_return_type(self):
        from packages.spine.notify import confession

        conn, _ = self._mock_committing_conn()
        with (
            patch.object(confession, "_refuse_under_freeze"),
            patch.object(confession, "mint_correction_audience", return_value="snap-1"),
            patch.object(confession, "compose_and_approve_confession", return_value=NOTICE),
        ):
            result = confession.authorize_confession_send(
                conn,
                tenant_id=TENANT,
                card_id=CARD,
                correction_event_id=CORRECTION,
                expiry=datetime.fromisoformat(WINDOW),
                authorizer=SELECTOR,
            )
        self.assertIs(type(result), str)
        self.assertEqual(result, NOTICE)


if __name__ == "__main__":
    unittest.main()
