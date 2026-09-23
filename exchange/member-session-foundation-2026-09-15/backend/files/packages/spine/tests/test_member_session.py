"""Ordinary prospective regressions on the reviewed disposable database.

Written before the candidate module. No committed E3.5 history is claimed.
The runner supplies a fictional DSN; this module never allocates a worker.
"""
import hashlib
import os
import unittest
import uuid
from contextlib import contextmanager
from unittest.mock import patch

import psycopg
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from packages.spine.api import db, member_session as member, oidc, session
from packages.spine.tenancy import tenant_transaction

TENANT = "00000000-0000-4000-8000-000000000001"
OTHER = "00000000-0000-4000-8000-000000000002"
PASSWORD = "fictional-member-password"


class MemberSessionTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.app = FastAPI()
        self.app.include_router(member.router)

        @self.app.get("/operator-only")
        def operator_only(operator=Depends(session.require_operator)):
            return {"operator_id": operator.operator_id}

        self.client = TestClient(self.app, base_url="https://member.example.edu")
        self.addCleanup(self.client.close)
        self.member_id = str(uuid.uuid4())
        self.handle = "member-" + self.member_id[:8]
        with self.admin() as conn:
            conn.execute("INSERT INTO spine.members (tenant_id,member_id,identity_namespace,"
                         "subject,handle,display_name,password_hash) VALUES "
                         "(%s,%s,'synthetic-local',%s,%s,'Fictional Member',"
                         "crypt(%s,gen_salt('bf')))",
                         (TENANT, self.member_id, self.member_id, self.handle, PASSWORD))

    @contextmanager
    def admin(self):
        with psycopg.connect(os.environ["MEMBER_TEST_ADMIN_DSN"], autocommit=True) as conn:
            yield conn

    def login(self, **body):
        return self.client.post("/api/member/session/login", json={
            "handle": self.handle, "password": PASSWORD, **body})

    def whoami(self):
        return self.client.get("/api/member/session/whoami")

    def token(self):
        return self.client.cookies.get(member.SESSION_COOKIE)

    def test_context_confirms_missing_cookie_and_refuses_present_invalid(self):
        response = self.client.get("/api/member/session/context")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"tenant_id": TENANT, "member": None})
        self.client.cookies.set(member.SESSION_COOKIE, "forged")
        self.assertEqual(self.client.get("/api/member/session/context").status_code, 401)
        self.client.cookies.clear()
        identity = self.login().json()
        self.assertEqual(self.client.get("/api/member/session/context").json(),
                         {"tenant_id": TENANT, "member": identity})

    def test_missing_forged_and_public_scope_ids_are_not_credentials(self):
        self.assertEqual(self.whoami().status_code, 401)
        self.client.cookies.set(member.SESSION_COOKIE, "x" * 43)
        self.assertEqual(self.whoami().status_code, 401)
        self.client.cookies.clear()
        identity = self.login().json()
        self.client.cookies.clear()
        self.client.cookies.set(member.SESSION_COOKIE, identity["session_id"])
        self.assertEqual(self.whoami().status_code, 401)

    def test_login_opaque_digest_only_exact_scope_and_cookie_flags(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        identity = response.json()
        self.assertEqual(set(identity), {"tenant_id", "member_id", "session_id", "display_name"})
        for field in ("tenant_id", "member_id", "session_id"):
            self.assertEqual(str(uuid.UUID(identity[field])), identity[field])
        self.assertEqual(identity["member_id"], self.member_id)
        self.assertEqual(self.whoami().json(), identity)
        cookie = response.headers["set-cookie"]
        for flag in ("HttpOnly", "Secure", "SameSite=strict", "Path=/", "Max-Age="):
            self.assertIn(flag, cookie)
        self.assertNotIn("Domain=", cookie)
        token = self.token()
        self.assertGreaterEqual(len(token), 43)
        self.assertNotIn(token, response.text)
        with self.admin() as conn:
            row = conn.execute("SELECT token_digest FROM spine.member_sessions WHERE "
                               "tenant_id=%s AND session_id=%s", (TENANT, identity["session_id"])).fetchone()
            self.assertEqual(bytes(row[0]), hashlib.sha256(token.encode("ascii")).digest())
            columns = [r[0] for r in conn.execute("SELECT column_name FROM information_schema.columns "
                       "WHERE table_schema='spine' AND table_name='member_sessions'")]
            self.assertNotIn("token", columns)

    def test_logout_revokes_copied_token_and_only_the_presented_session(self):
        first = self.login().json()
        copied = self.token()
        self.login()
        other_token = self.token()
        self.assertNotEqual(copied, other_token)
        self.client.cookies.clear()
        self.client.cookies.set(member.SESSION_COOKIE, copied)
        response = self.client.post("/api/member/session/logout")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"logged_out": True})
        self.assertIn("Max-Age=0", response.headers["set-cookie"])
        self.client.cookies.clear()
        self.client.cookies.set(member.SESSION_COOKIE, copied)
        self.assertEqual(self.whoami().status_code, 401)
        self.assertEqual(self.client.get("/api/member/session/context").status_code, 401)
        self.assertEqual(self.client.post("/api/member/session/logout").status_code, 200)
        with self.admin() as conn:
            self.assertIsNotNone(conn.execute("SELECT revoked_at FROM spine.member_sessions "
                    "WHERE session_id=%s", (first["session_id"],)).fetchone()[0])
        self.client.cookies.clear()
        self.client.cookies.set(member.SESSION_COOKIE, other_token)
        self.assertEqual(self.whoami().status_code, 200)

    def test_missing_and_malformed_logout_are_safe_to_repeat(self):
        for token in (None, "forged"):
            self.client.cookies.clear()
            if token:
                self.client.cookies.set(member.SESSION_COOKIE, token)
            for _ in range(2):
                self.assertEqual(self.client.post("/api/member/session/logout").status_code, 200)

    def test_expired_revoked_inactive_and_cross_tenant_refuse(self):
        identity = self.login().json()
        with self.admin() as conn:
            conn.execute("UPDATE spine.members SET active=false WHERE member_id=%s", (self.member_id,))
        self.assertEqual(self.whoami().status_code, 401)
        with self.admin() as conn:
            conn.execute("UPDATE spine.members SET active=true WHERE member_id=%s", (self.member_id,))
        with patch.dict(os.environ, {"SPINE_TENANT_ID": OTHER}):
            self.assertEqual(self.whoami().status_code, 401)
        with self.admin() as conn:
            conn.execute("UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                         "WHERE session_id=%s", (identity["session_id"],))
            token = "e" * 43
            conn.execute("INSERT INTO spine.member_sessions (tenant_id,member_id,token_digest,"
                         "created_at,expires_at) VALUES (%s,%s,%s,clock_timestamp()-interval '2 hours',"
                         "clock_timestamp()-interval '1 hour')",
                         (TENANT, self.member_id, hashlib.sha256(token.encode()).digest()))
        self.assertEqual(self.whoami().status_code, 401)
        self.client.cookies.clear()
        self.client.cookies.set(member.SESSION_COOKIE, token)
        self.assertEqual(self.whoami().status_code, 401)

    def test_rename_preserves_scope_and_recycled_handle_is_new_identity(self):
        old = self.login().json()
        old_token = self.token()
        renamed = self.handle + "-renamed"
        with self.admin() as conn:
            conn.execute("UPDATE spine.members SET handle=%s,display_name='Renamed Fictional Member' "
                         "WHERE member_id=%s", (renamed, self.member_id))
        current = self.whoami().json()
        self.assertEqual({k: current[k] for k in old if k != "display_name"},
                         {k: old[k] for k in old if k != "display_name"})
        self.assertEqual(current["display_name"], "Renamed Fictional Member")
        replacement = str(uuid.uuid4())
        with self.admin() as conn:
            conn.execute("INSERT INTO spine.members (tenant_id,member_id,identity_namespace,subject,"
                         "handle,display_name,password_hash) VALUES (%s,%s,'synthetic-local',%s,%s,"
                         "'Different Fictional Member',crypt(%s,gen_salt('bf')))",
                         (TENANT, replacement, replacement, self.handle, PASSWORD))
        self.assertEqual(self.login().json()["member_id"], replacement)
        self.client.cookies.clear()
        self.client.cookies.set(member.SESSION_COOKIE, old_token)
        self.assertEqual(self.whoami().json()["member_id"], self.member_id)

    def test_directory_identity_cannot_change_or_be_deleted_and_reassigned(self):
        for column, value in (("member_id", str(uuid.uuid4())), ("tenant_id", OTHER),
                              ("identity_namespace", "another"), ("subject", "another")):
            with self.subTest(column=column), self.admin() as conn:
                with self.assertRaises(psycopg.Error):
                    conn.execute(f"UPDATE spine.members SET {column}=%s WHERE member_id=%s",
                                 (value, self.member_id))
        with self.admin() as conn:
            with self.assertRaises(psycopg.Error):
                conn.execute("DELETE FROM spine.members WHERE member_id=%s", (self.member_id,))
            with self.assertRaises(psycopg.Error):
                conn.execute("INSERT INTO spine.members (tenant_id,identity_namespace,subject,handle,"
                             "display_name) VALUES (%s,'synthetic-local',%s,'unused','Fictional')",
                             (TENANT, self.member_id))

    def test_sessions_cannot_be_reassigned_resurrected_or_deleted(self):
        identity = self.login().json()
        with self.admin() as conn:
            for statement in (
                "UPDATE spine.member_sessions SET member_id=gen_random_uuid() WHERE session_id=%s",
                "UPDATE spine.member_sessions SET expires_at=expires_at+interval '1 hour' WHERE session_id=%s",
                "DELETE FROM spine.member_sessions WHERE session_id=%s",
            ):
                with self.assertRaises(psycopg.Error):
                    conn.execute(statement, (identity["session_id"],))
        self.client.post("/api/member/session/logout")
        with self.admin() as conn:
            with self.assertRaises(psycopg.Error):
                conn.execute("UPDATE spine.member_sessions SET revoked_at=NULL WHERE session_id=%s",
                             (identity["session_id"],))

    def test_login_flat_refusal_synthetic_only_and_sso_latch(self):
        unknown = self.login(handle="unknown-fictional").json()
        self.assertEqual(self.login(password="incorrect").json(), unknown)
        with self.admin() as conn:
            conn.execute("UPDATE spine.members SET active=false WHERE member_id=%s", (self.member_id,))
        self.assertEqual(self.login().json(), unknown)
        with self.admin() as conn:
            conn.execute("UPDATE spine.members SET active=true WHERE member_id=%s", (self.member_id,))
            conn.execute("UPDATE spine.tenants SET synthetic=false WHERE tenant_id=%s", (TENANT,))
        try:
            self.assertEqual(self.login().status_code, 401)
            self.assertEqual(self.login().json(), unknown)
        finally:
            with self.admin() as conn:
                conn.execute("UPDATE spine.tenants SET synthetic=true WHERE tenant_id=%s", (TENANT,))
        for predicate in ("provider", "required"):
            value = oidc.Provider("https://idp.example.edu", "fictional", "fictional") if predicate == "provider" else True
            with patch.object(oidc, predicate, return_value=value), patch.object(db, "_connection", side_effect=AssertionError("must not connect")):
                self.assertEqual(self.login().status_code, 503)

    def test_strict_login_and_no_plaintext_validation_echo_or_enrollment(self):
        for body in ({"handle": self.handle, "password": PASSWORD, "member_id": self.member_id},
                     {"handle": 123, "password": PASSWORD},
                     {"handle": self.handle, "password": "a" * 73}):
            response = self.client.post("/api/member/session/login", json=body)
            self.assertEqual(response.status_code, 422)
            self.assertNotIn(str(body["password"]), response.text)
        self.assertEqual(self.client.post("/api/member/session/register", json={}).status_code, 404)

    def test_database_failure_never_authenticates_or_confirms_logout(self):
        identity = self.login().json()
        with patch.object(db, "_connection", side_effect=psycopg.OperationalError("fictional unavailable")):
            for call in (self.whoami, self.login,
                         lambda: self.client.get("/api/member/session/context"),
                         lambda: self.client.post("/api/member/session/logout")):
                response = call()
                self.assertEqual(response.status_code, 503)
                self.assertNotIn("set-cookie", response.headers)
        self.assertEqual(self.whoami().json(), identity)

    def test_deferred_logout_commit_failure_does_not_clear_cookie_or_revoke(self):
        identity = self.login().json()
        with self.admin() as conn:
            conn.execute("CREATE FUNCTION spine.member_test_reject_commit() RETURNS trigger LANGUAGE plpgsql AS $$ "
                         "BEGIN RAISE EXCEPTION 'fictional deferred failure'; END $$")
            conn.execute("CREATE CONSTRAINT TRIGGER member_test_commit AFTER UPDATE ON spine.member_sessions "
                         "DEFERRABLE INITIALLY DEFERRED FOR EACH ROW EXECUTE FUNCTION spine.member_test_reject_commit()")
        try:
            response = self.client.post("/api/member/session/logout")
            self.assertEqual(response.status_code, 503)
            self.assertNotIn("set-cookie", response.headers)
            self.assertEqual(self.whoami().json(), identity)
        finally:
            with self.admin() as conn:
                conn.execute("DROP TRIGGER member_test_commit ON spine.member_sessions")
                conn.execute("DROP FUNCTION spine.member_test_reject_commit()")

    def test_member_cookie_never_confers_operator_authority(self):
        self.login()
        token = self.token()
        self.assertEqual(self.client.get("/operator-only").status_code, 401)
        self.client.cookies.set(session.SESSION_COOKIE, token)
        self.assertEqual(self.client.get("/operator-only").status_code, 401)

    def test_actual_app_role_rls_and_tenant_transaction_cleanup(self):
        with db._connection() as conn:
            identity = conn.execute("SELECT rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user").fetchone()
            self.assertEqual(identity, (False, False))
            with tenant_transaction(conn, tenant_id=OTHER):
                self.assertEqual(conn.execute("SELECT count(*) FROM spine.members WHERE member_id=%s",
                                              (self.member_id,)).fetchone()[0], 0)
            with tenant_transaction(conn, tenant_id=TENANT):
                self.assertEqual(conn.execute("SELECT count(*) FROM spine.members WHERE member_id=%s",
                                              (self.member_id,)).fetchone()[0], 1)
            self.assertIn(conn.execute("SELECT current_setting('app.tenant_id',true)").fetchone()[0], (None, ""))

    def test_anonymous_context_does_not_hide_service_failure(self):
        with patch.object(db, "_connection", side_effect=psycopg.OperationalError("fictional unavailable")):
            self.assertEqual(self.client.get("/api/member/session/context").status_code, 503)

    def test_login_and_logout_refuse_cross_origin_browser_requests(self):
        identity = self.login().json()
        for path in ("login", "logout"):
            response = self.client.post("/api/member/session/" + path,
                                        headers={"Origin": "https://other.example.edu"},
                                        json={"handle": self.handle, "password": PASSWORD})
            self.assertEqual(response.status_code, 403)
        self.assertEqual(self.whoami().json(), identity)
        response = self.client.post("/api/member/session/login",
                                   content='{"handle":"fictional","password":"fictional"}',
                                   headers={"Content-Type": "text/plain"})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
