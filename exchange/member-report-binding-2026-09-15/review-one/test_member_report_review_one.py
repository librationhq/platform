"""Independent proposed regressions. Not executed by this review.

Use the root-reviewed member-report fixture and explicit import binding. This
file allocates no worker, applies no SQL and changes no candidate implementation.
Select only the four methods below, not the inherited ordinary methods.
"""
from contextlib import contextmanager
from unittest.mock import patch
from uuid import uuid4

from packages.spine.api import member_session
from packages.spine.tests.test_member_report_binding import MemberReportBinding


class MemberReportReviewOne(MemberReportBinding):
    def setUp(self):
        self.report_isolation = None
        super().setUp()

    @contextmanager
    def connection(self):
        with super().connection() as conn:
            # Static test choices only; applies to this report connection.
            statements = {
                "repeatable read": "SET default_transaction_isolation = 'repeatable read'",
                "serializable": "SET default_transaction_isolation = 'serializable'",
                "read uncommitted": "SET default_transaction_isolation = 'read uncommitted'",
            }
            if self.report_isolation is not None:
                conn.execute(statements[self.report_isolation])
            yield conn

    def test_unsupported_isolation_refuses_before_identity_or_receipt(self):
        identity = self.login()
        for isolation in ("repeatable read", "serializable", "read uncommitted"):
            with self.subTest(isolation=isolation):
                self.report_isolation = isolation
                with patch.object(member_session, "member_in_transaction",
                                  wraps=member_session.member_in_transaction) as resolve:
                    response = self.submit(self.scope(identity))
                self.assertEqual(response.status_code, 503, response.text)
                resolve.assert_not_called()
                self.assertEqual(self.receipt_count(), 0)
        self.report_isolation = None
        self.assertEqual(self.submit(self.scope(identity)).status_code, 200)
        self.assertEqual(self.receipt_count(), 1)

    def test_duplicate_scope_header_refuses_even_when_both_values_are_current(self):
        identity = self.login()
        scope = self.scope(identity)
        response = self.client.post("/api/reports", json=self.body,
                                    headers=[("X-Libration-Report-Scope", scope),
                                             ("X-Libration-Report-Scope", scope)])
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(self.receipt_count(), 0)
        self.assertEqual(self.submit(scope).status_code, 200)

    def test_legacy_and_scoped_anonymous_replays_remain_separate_classes(self):
        scope = self.tenant + "/unverified"
        legacy = self.submit()
        self.assertEqual(legacy.status_code, 200, legacy.text)
        self.assertEqual(self.submit(scope).status_code, 409)
        self.assertEqual(self.submit().json()["receipt_id"], legacy.json()["receipt_id"])
        scoped_body = {**self.body, "request_id": str(uuid4())}
        scoped = self.submit(scope, scoped_body)
        self.assertEqual(scoped.status_code, 200, scoped.text)
        self.assertEqual(self.submit(body=scoped_body).status_code, 409)
        self.assertEqual(self.submit(scope, scoped_body).json()["receipt_id"],
                         scoped.json()["receipt_id"])
        self.assertEqual(self.receipt_count(), 2)

    def test_no_request_key_still_requires_current_member_authority(self):
        identity = self.login()
        token = self.client.cookies.get(member_session.SESSION_COOKIE)
        body = {"content_text": self.body["content_text"]}
        accepted = self.submit(self.scope(identity), body)
        self.assertEqual(self.input_for(accepted)[:2], (self.member_id, "authenticated_member"))
        self.assertIsNone(accepted.json()["request_id"])
        self.assertEqual(self.client.post("/api/member/session/logout").status_code, 200)
        self.client.cookies.set(member_session.SESSION_COOKIE, token)
        refused = self.submit(self.scope(identity), body)
        self.assertEqual(refused.status_code, 401, refused.text)
        self.assertEqual(self.receipt_count(), 1)
