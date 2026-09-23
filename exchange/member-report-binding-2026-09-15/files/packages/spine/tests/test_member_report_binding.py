"""Prospective HTTP/receipt regressions for a root-reviewed disposable fixture.

This module allocates no worker, applies no migration and starts no service.
The root's runner must bind the candidate modules and supply explicit fictional
MEMBER_REPORT_ADMIN_DSN and MEMBER_REPORT_APP_DSN connections. Not executed.
"""
import hashlib
import os
import unittest
from contextlib import contextmanager
from unittest.mock import patch
from uuid import uuid4

import psycopg
from fastapi.testclient import TestClient
from psycopg.pq import TransactionStatus

from packages.spine.api import app as api, member_session
from packages.spine.intake import receipt_intake


PASSWORD = "fictional-member-password"
SCOPE_HEADER = "X-Libration-Report-Scope"


class MemberReportBinding(unittest.TestCase):
    def setUp(self):
        self.tenant = str(uuid4())
        self.member_id = str(uuid4())
        self.handle = "member-" + self.member_id[:8]
        self.env = patch.dict(os.environ, {
            "SPINE_TENANT_ID": self.tenant,
            "SPINE_DATABASE_URL": os.environ["MEMBER_REPORT_APP_DSN"],
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        with self.admin() as conn:
            conn.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                         "VALUES(%s,%s,'Fictional report campus',true)",
                         (self.tenant, "report-" + self.tenant))
            self.add_member(conn, self.member_id, self.handle)
        self.connections = patch.object(api, "_conn", self.connection)
        self.connections.start()
        self.addCleanup(self.connections.stop)
        self.safety = patch.object(api, "_safety_line_elevated", return_value=False)
        self.safety.start()
        self.addCleanup(self.safety.stop)
        self.client = TestClient(api.app, base_url="https://member.example.edu")
        self.addCleanup(self.client.close)
        self.body = {"request_id": str(uuid4()), "content_text": "The fictional access ramp needs repair."}

    @contextmanager
    def admin(self):
        with psycopg.connect(os.environ["MEMBER_REPORT_ADMIN_DSN"], autocommit=True) as conn:
            yield conn

    @contextmanager
    def connection(self):
        with psycopg.connect(os.environ["MEMBER_REPORT_APP_DSN"], autocommit=True) as conn:
            self.assertEqual(conn.execute("SELECT rolsuper,rolbypassrls FROM pg_roles "
                                          "WHERE rolname=current_user").fetchone(), (False, False))
            yield conn

    def add_member(self, conn, member_id, handle):
        conn.execute("INSERT INTO spine.members(tenant_id,member_id,identity_namespace,subject,"
                     "handle,display_name,password_hash) VALUES(%s,%s,'synthetic-local',%s,%s,"
                     "'Fictional Member',crypt(%s,gen_salt('bf')))",
                     (self.tenant, member_id, member_id, handle, PASSWORD))

    def login(self, handle=None):
        response = self.client.post("/api/member/session/login", json={
            "handle": handle or self.handle, "password": PASSWORD})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def scope(self, identity):
        return identity["tenant_id"] + "/" + identity["session_id"]

    def submit(self, scope=None, body=None):
        headers = {SCOPE_HEADER: scope} if scope is not None else {}
        return self.client.post("/api/reports", json=body or self.body, headers=headers)

    def receipt_count(self):
        with self.admin() as conn:
            return conn.execute("SELECT count(*) FROM spine.intake_receipts WHERE tenant_id=%s",
                                (self.tenant,)).fetchone()[0]

    def input_for(self, response):
        self.assertEqual(response.status_code, 200, response.text)
        with self.admin() as conn:
            return conn.execute("SELECT reporter_ref,verification_tier,provenance FROM "
                                "spine.intake_receipt_input WHERE tenant_id=%s AND receipt_id=%s",
                                (self.tenant, response.json()["receipt_id"])).fetchone()

    def test_member_identity_is_server_witnessed_and_same_session_retries(self):
        identity = self.login()
        scope = self.scope(identity)
        body = {**self.body, "reporter_ref": "someone-else@example.edu"}
        first = self.submit(scope, body)
        ref, tier, provenance = self.input_for(first)
        self.assertEqual((ref, tier), (self.member_id, "authenticated_member"))
        self.assertEqual(provenance["report_session_scope"], scope)
        retry = self.submit(scope, {**body, "reporter_ref": "changed-client-claim@example.edu"})
        self.assertEqual(retry.status_code, 200, retry.text)
        self.assertEqual(first.json()["receipt_id"], retry.json()["receipt_id"])
        self.assertEqual(self.receipt_count(), 1)

    def test_missing_cookie_remains_unverified_with_legacy_or_explicit_scope(self):
        legacy = self.submit(body={**self.body, "reporter_ref": "reporter@example.edu"})
        self.assertEqual(self.input_for(legacy)[:2], ("reporter@example.edu", "unverified"))
        retry = self.submit(body={**self.body, "reporter_ref": "reporter@example.edu"})
        self.assertEqual(retry.status_code, 200, retry.text)
        self.assertEqual(retry.json()["receipt_id"], legacy.json()["receipt_id"])
        scoped = self.submit(self.tenant + "/unverified", {**self.body, "request_id": str(uuid4())})
        ref, tier, provenance = self.input_for(scoped)
        self.assertIsNone(ref)
        self.assertEqual(tier, "unverified")
        self.assertEqual(provenance["report_session_scope"], self.tenant + "/unverified")
        self.assertEqual(self.receipt_count(), 2)

    def test_member_scope_precondition_refuses_missing_stale_and_foreign(self):
        first = self.login()
        current = self.login()
        for scope in (None, "", self.scope(first), self.tenant + "/unverified",
                      str(uuid4()) + "/" + current["session_id"], "malformed"):
            with self.subTest(scope=scope):
                response = self.submit(scope)
                self.assertEqual(response.status_code, 409, response.text)
                self.assertEqual(self.receipt_count(), 0)
        self.assertEqual(self.submit(self.scope(current)).status_code, 200)

    def test_cookie_changed_after_context_cannot_relabel_earlier_intent(self):
        first = self.login()
        context = self.client.get("/api/member/session/context")
        self.assertEqual(context.status_code, 200)
        expected_scope = self.scope(context.json()["member"])
        self.assertEqual(expected_scope, self.scope(first))
        other_id = str(uuid4())
        other_handle = "member-" + other_id[:8]
        with self.admin() as conn:
            self.add_member(conn, other_id, other_handle)
        self.login(other_handle)
        response = self.submit(expected_scope)
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(self.receipt_count(), 0)

    def test_public_scope_is_no_credential_and_invalid_cookie_never_downgrades(self):
        identity = self.login()
        self.client.cookies.clear()
        self.assertEqual(self.submit(self.scope(identity)).status_code, 409)
        for token in (identity["session_id"], "forged", "x" * 43, ""):
            with self.subTest(token=token):
                self.client.cookies.clear()
                self.client.cookies.set(member_session.SESSION_COOKIE, token)
                self.assertEqual(self.submit(self.tenant + "/unverified").status_code, 401)
                self.assertEqual(self.receipt_count(), 0)

    def test_old_intent_cannot_cross_anonymous_member_or_new_session_scope(self):
        # The anonymous contact deliberately resembles the later durable UUID.
        anonymous = self.submit(self.tenant + "/unverified", {**self.body, "reporter_ref": self.member_id})
        self.assertEqual(anonymous.status_code, 200, anonymous.text)
        first = self.login()
        self.assertEqual(self.submit(self.scope(first)).status_code, 409)
        self.assertEqual(self.receipt_count(), 1)
        member_body = {**self.body, "request_id": str(uuid4())}
        receipt = self.submit(self.scope(first), member_body)
        self.assertEqual(receipt.status_code, 200, receipt.text)
        second = self.login()
        self.assertEqual(self.submit(self.scope(second), member_body).status_code, 409)
        self.assertEqual(self.receipt_count(), 2)
        self.client.cookies.clear()
        self.assertEqual(self.submit(self.tenant + "/unverified", {**member_body, "reporter_ref": self.member_id}).status_code, 409)
        self.assertEqual(self.receipt_count(), 2)

    def test_another_member_cannot_replay_or_discover_prior_receipt(self):
        first = self.login()
        receipt = self.submit(self.scope(first))
        self.assertEqual(receipt.status_code, 200, receipt.text)
        other_id = str(uuid4())
        other_handle = "member-" + other_id[:8]
        with self.admin() as conn:
            self.add_member(conn, other_id, other_handle)
        second = self.login(other_handle)
        response = self.submit(self.scope(second), {**self.body, "reporter_ref": self.member_id})
        self.assertEqual(response.status_code, 409, response.text)
        self.assertNotIn(receipt.json()["receipt_id"], response.text)
        self.assertEqual(self.receipt_count(), 1)

    def test_rename_keeps_durable_report_identity(self):
        identity = self.login()
        with self.admin() as conn:
            conn.execute("UPDATE spine.members SET handle=%s,display_name='Renamed Fictional Member' "
                         "WHERE tenant_id=%s AND member_id=%s",
                         (self.handle + "-renamed", self.tenant, self.member_id))
        response = self.submit(self.scope(identity))
        self.assertEqual(self.input_for(response)[:2], (self.member_id, "authenticated_member"))

    def test_revocation_and_inactive_members_refuse_before_any_receipt(self):
        identity = self.login()
        copied = self.client.cookies.get(member_session.SESSION_COOKIE)
        self.assertEqual(self.client.post("/api/member/session/logout").status_code, 200)
        self.client.cookies.set(member_session.SESSION_COOKIE, copied)
        self.assertEqual(self.submit(self.scope(identity)).status_code, 401)
        identity = self.login()
        with self.admin() as conn:
            conn.execute("UPDATE spine.members SET active=false WHERE tenant_id=%s AND member_id=%s",
                         (self.tenant, self.member_id))
        self.assertEqual(self.submit(self.scope(identity)).status_code, 401)
        self.assertEqual(self.receipt_count(), 0)

    def test_expired_session_is_refused_at_report_acceptance(self):
        expired_token = "e" * 43
        with self.admin() as conn:
            session_id = conn.execute("INSERT INTO spine.member_sessions(tenant_id,member_id,token_digest,"
                "created_at,expires_at) VALUES(%s,%s,%s,clock_timestamp()-interval '2 hours',"
                "clock_timestamp()-interval '1 hour') RETURNING session_id",
                (self.tenant, self.member_id, hashlib.sha256(expired_token.encode()).digest())).fetchone()[0]
        self.client.cookies.set(member_session.SESSION_COOKIE, expired_token)
        self.assertEqual(self.submit(self.tenant + "/" + str(session_id)).status_code, 401)
        self.assertEqual(self.receipt_count(), 0)

    def test_cookie_resolution_is_inside_acceptance_transaction(self):
        identity = self.login()
        original = member_session.member_in_transaction
        seen = []

        def witnessed(conn, **kwargs):
            self.assertEqual(conn.info.transaction_status, TransactionStatus.INTRANS)
            self.assertEqual(conn.execute("SELECT current_setting('app.tenant_id')").fetchone()[0], self.tenant)
            # The resolver and receipt INSERT must use this same real transaction.
            seen.append(conn.execute("SELECT pg_current_xact_id()::text").fetchone()[0])
            return original(conn, **kwargs)

        with patch.object(member_session, "member_in_transaction", side_effect=witnessed):
            response = self.submit(self.scope(identity))
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(len(seen), 1)
        with self.admin() as conn:
            inserted = conn.execute("SELECT acceptance_xid::text FROM member_report_test.receipt_insert_witness "
                                    "WHERE tenant_id=%s AND receipt_id=%s",
                                    (self.tenant, response.json()["receipt_id"])).fetchall()
        # A fixture trigger records the real INSERT's full transaction ID.
        # Later admission updates the receipt row, so its current xmin is not
        # evidence of the original INSERT. Neither transaction is mocked.
        self.assertEqual(inserted, [(seen[0],)])

    def test_session_lookup_outage_is_503_without_receipt_or_identity_echo(self):
        identity = self.login()
        with patch.object(member_session, "member_in_transaction", side_effect=psycopg.OperationalError("private diagnostic")):
            response = self.submit(self.scope(identity))
        self.assertEqual(response.status_code, 503, response.text)
        self.assertNotIn("private diagnostic", response.text)
        self.assertNotIn(self.member_id, response.text)
        self.assertEqual(self.receipt_count(), 0)

    def test_body_cannot_supply_tier_member_scope_or_provenance(self):
        identity = self.login()
        for extra in ({"verification_tier": "authenticated_member"}, {"member_id": self.member_id},
                      {"provenance": {"report_session_scope": self.scope(identity)}}, {"tenant_id": self.tenant}):
            with self.subTest(extra=extra):
                response = self.submit(self.scope(identity), {**self.body, **extra})
                self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual(self.receipt_count(), 0)


if __name__ == "__main__":
    unittest.main()
