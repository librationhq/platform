"""Prepared independent operator identity contracts; no execution on import.

Real HMAC cookies, PostgreSQL directory rows/locks and the complete session.router
are used. ASGI requests stay inside TestClient; no provider is contacted. This
qualifies immediate identity admission only: no case/role/shield permission,
commit-time expiry, durable logout revocation or whole appeal flow is implied.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import json
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.pq import TransactionStatus
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from packages.spine.api import session
from packages.spine.tenancy import assert_tenant_transaction, tenant_transaction


_CONFIG = None
_DEFAULT = object()
TENANT = "00000000-0000-4000-8000-000000000001"
PASSWORD = "fictional-operator-password"
UNWITNESSED = ("this seat has no witnessed session — an operator must sign in. "
               "This refusal does not say whether a session was absent, expired, "
               "or forged, deliberately.")


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user in [(admin_dsn, "postgres"), (app_dsn, "operator_action_candidate")]:
        parsed = urlparse(dsn)
        if (parsed.scheme not in {"postgres", "postgresql"}
                or parsed.hostname != "127.0.0.1" or parsed.port != 9838
                or parsed.username != user or parsed.path != "/postgres" or parsed.fragment
                or any(k != "connect_timeout" or v != "3"
                       for k, v in parse_qsl(parsed.query, keep_blank_values=True))):
            raise ValueError("Use only root's worker 4337, port 9838, named-role fixture")
    _CONFIG = admin_dsn, app_dsn


@dataclass(frozen=True)
class OperatorFixture:
    tenant: str
    operator: str
    handle: str
    display_name: str
    campus: str
    token: str = field(repr=False)


class RollbackFixture(Exception):
    pass


class DatabaseJob:
    """Each connection and owner are created/used/closed within one thread."""
    def __init__(self, connect, dsn, operation):
        self.ready, self.done = threading.Event(), threading.Event()
        self.connection = self.pid = self.result = self.error = None

        def run():
            try:
                self.connection = connect(dsn)
                self.pid = self.connection.info.backend_pid
                self.ready.set()
                self.result = operation(self.connection)
            except BaseException as exc:
                self.error = exc
            finally:
                self.ready.set()
                if self.connection is not None:
                    self.connection.close()
                self.done.set()

        self.thread = threading.Thread(target=run, name="fictional-operator-admission", daemon=False)
        self.thread.start()


class OperatorActionContract(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError("Use the separately reviewed owned PostgreSQL harness")
        self.admin_dsn, self.app_dsn = _CONFIG
        self.jobs = []
        for name, dsn in [("admin", self.admin_dsn), ("observer", self.admin_dsn), ("app", self.app_dsn)]:
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        self.addCleanup(self.cleanup_jobs)
        self.assertEqual(self.app.execute(
            "SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user"
        ).fetchone(), ("operator_action_candidate", False, False))
        self.identity = self.new_operator()

    @staticmethod
    def connect(dsn):
        conn = psycopg.connect(dsn, autocommit=True, connect_timeout=3)
        try:
            conn.execute("SET statement_timeout='16s'")
            conn.execute("SET lock_timeout='13s'")
            return conn
        except BaseException:
            conn.close()
            raise

    def cleanup_jobs(self):
        unfinished = []
        for job in self.jobs:
            job.thread.join(timeout=2)
            if job.thread.is_alive() and job.connection is not None:
                try:
                    job.connection.cancel()
                except psycopg.Error:
                    pass
                job.thread.join(timeout=3)
            if job.thread.is_alive():
                unfinished.append(job.pid)
        self.assertEqual(unfinished, [], "Owned threads did not finish after cancellation")

    def start(self, operation, *, app=False):
        job = DatabaseJob(self.connect, self.app_dsn if app else self.admin_dsn, operation)
        self.jobs.append(job)
        self.assertTrue(job.ready.wait(timeout=3), "Owned connection did not become ready")
        self.assertIsNotNone(job.pid, "Owned connection failed before obtaining a backend")
        return job

    def finish(self, job, *, refused=False):
        self.assertTrue(job.done.wait(timeout=4), "Operation did not finish after releasing its blocker")
        job.thread.join(timeout=1)
        if refused:
            self.assertIsInstance(job.error, HTTPException)
            self.assertEqual((job.error.status_code, job.error.detail), (401, UNWITNESSED))
        elif job.error is not None:
            raise job.error
        return job.result

    def wait_blocked(self, job, blocker):
        deadline, throttle = time.monotonic() + 3, threading.Event()
        while time.monotonic() < deadline:
            if self.observer.execute("SELECT %s=ANY(pg_blocking_pids(%s))",
                                     (blocker.info.backend_pid, job.pid)).fetchone()[0]:
                return
            self.assertFalse(job.done.is_set(), "Required lock wait was not observed")
            throttle.wait(.02)  # Throttle only; the PostgreSQL observation is proof.
        self.fail("Required blocker was not reported by PostgreSQL")

    def new_tenant(self):
        tenant = str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                               "VALUES(%s,%s,'Fictional other operator campus',true)",
                               (tenant, "fictional-operator-" + tenant))
        return tenant

    def new_operator(self, *, tenant=TENANT, active=True):
        operator = str(uuid4())
        handle, display = "fixture-" + UUID(operator).hex, "Fictional Action Operator"
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute("INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash,active) "
                               "VALUES(%s,%s,%s,%s,crypt(%s,gen_salt('bf')),%s)",
                               (tenant, operator, handle, display, PASSWORD, active))
            campus = self.admin.execute("SELECT display_name FROM spine.tenants WHERE tenant_id=%s",
                                        (tenant,)).fetchone()[0]
        return OperatorFixture(tenant, operator, handle, display, campus, session.mint_token(operator, tenant))

    def action(self, conn, identity=None, *, token=_DEFAULT, tenant=None):
        identity = identity or self.identity
        return session.operator_for_action(conn, tenant_id=tenant or identity.tenant,
                                           session=identity.token if token is _DEFAULT else token)

    def in_owner(self, conn, identity=None, *, token=_DEFAULT):
        identity = identity or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return self.action(conn, identity, token=token)

    def assert_identity(self, value, identity=None, *, display=None):
        identity = identity or self.identity
        self.assertIsInstance(value, session.WitnessedOperator)
        self.assertEqual(value.model_dump(), {"operator_id": identity.operator, "handle": identity.handle,
                         "display_name": display or identity.display_name, "tenant_id": identity.tenant,
                         "campus": identity.campus})

    def assert_401(self, call):
        with self.assertRaises(HTTPException) as caught:
            call()
        self.assertEqual((caught.exception.status_code, caught.exception.detail), (401, UNWITNESSED))

    def disable(self, conn, identity=None):
        identity = identity or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return conn.execute("UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s",
                                (identity.tenant, identity.operator)).rowcount

    def lock_operator(self, conn):
        conn.execute("SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND operator_id=%s FOR UPDATE",
                     (self.identity.tenant, self.identity.operator)).fetchone()

    def directory_row(self):
        with tenant_transaction(self.observer, tenant_id=TENANT):
            return self.observer.execute("SELECT display_name,active FROM spine.operators "
                                         "WHERE tenant_id=%s AND operator_id=%s",
                                         (TENANT, self.identity.operator)).fetchone()

    @staticmethod
    def signed(payload):
        # Real selected HMAC helper, including explicitly malformed signed claims.
        msg = session._b64e(json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
        return msg + "." + session._sign(msg)

    @staticmethod
    def tampered(token):
        msg, signature = token.split(".")
        return msg + "." + ("A" if signature[0] != "A" else "B") + signature[1:]

    @staticmethod
    def client():
        app = FastAPI()
        app.include_router(session.router)
        # ASGI transport only: example.edu is an in-process fictional origin.
        return TestClient(app, base_url="https://example.edu")

    def test_exact_current_directory_identity_and_uncommitted_caller_work_are_preserved(self):
        changed = "Fictional Changed Operator"
        with tenant_transaction(self.app, tenant_id=TENANT):
            self.app.execute("UPDATE spine.operators SET display_name=%s WHERE tenant_id=%s AND operator_id=%s",
                             (changed, TENANT, self.identity.operator))
            self.assert_identity(self.action(self.app), display=changed)
            self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
            with self.app.cursor() as cur:
                assert_tenant_transaction(cur, TENANT)
            self.assertEqual(self.directory_row(), (self.identity.display_name, True))
        self.assertEqual(self.directory_row(), (changed, True))

    def test_absent_tampered_foreign_unknown_disabled_and_malformed_credentials_share_401(self):
        disabled = self.new_operator(active=False)
        foreign = self.new_operator(tenant=self.new_tenant())
        valid = {"op": self.identity.operator, "tid": TENANT, "exp": time.time() + 300}
        vectors = [("absent", None), ("empty", ""), ("non-string", 7), ("unicode segment", "é.signature"),
                   ("tampered", self.tampered(self.identity.token)), ("foreign tenant", foreign.token),
                   ("unknown seat", session.mint_token(str(uuid4()), TENANT)), ("disabled", disabled.token),
                   ("expired", session.mint_token(self.identity.operator, TENANT,
                                                   now=int(time.time())-session.SESSION_TTL_SECONDS-5)),
                   ("malformed operator", self.signed({**valid, "op": "fictional-invalid"})),
                   ("missing tenant", self.signed({"op": self.identity.operator, "exp": time.time()+300})),
                   ("flow is not identity", session._mint_flow("fictional-state", "fictional-nonce"))]
        vectors.extend((label, self.signed({**valid, "exp": expiry})) for label, expiry in
                       [("NaN", float("nan")), ("positive infinity", float("inf")),
                        ("negative infinity", float("-inf")), ("boolean", True)])
        for label, token in vectors:
            with self.subTest(credential=label):
                with tenant_transaction(self.app, tenant_id=TENANT):
                    self.assert_401(lambda: self.action(self.app, token=token))

    def test_owned_context_rls_and_supported_uuid_spellings(self):
        with self.assertRaises(ValueError):
            self.action(self.app)
        with self.app.transaction():
            self.app.execute("SELECT set_config('app.tenant_id',%s,true)", (TENANT,))
            with self.assertRaises(ValueError):
                self.action(self.app)
        foreign = self.new_operator(tenant=self.new_tenant())
        with tenant_transaction(self.app, tenant_id=TENANT):
            with self.assertRaises(ValueError):
                self.action(self.app, tenant=foreign.tenant)
            self.assertEqual(self.app.execute("SELECT count(*) FROM spine.operators WHERE tenant_id=%s",
                                             (foreign.tenant,)).fetchone()[0], 0)
        # No jobs are running here. Only the explicitly controlled fictional
        # deployment tenant spelling changes, and the context restores it.
        self.assertEqual(self.jobs, [])
        for raw_tenant in (TENANT.upper(), "{" + TENANT + "}"):
            with self.subTest(spelling=raw_tenant):
                with patch.dict(session.os.environ, {"SPINE_TENANT_ID": raw_tenant}):
                    token = session.mint_token(self.identity.operator.upper(), raw_tenant)
                    with tenant_transaction(self.app, tenant_id=TENANT):
                        self.assert_identity(self.action(self.app, token=token))
                    # Existing consumer preserves its own representation; the
                    # underlying identity must still name this exact UUID.
                    existing = session.require_operator(session=token)
                    self.assertEqual(UUID(existing.tenant_id), UUID(TENANT))
                    self.assertEqual(UUID(existing.operator_id), UUID(self.identity.operator))

    def test_later_disable_waits_through_successful_savepoint_release_until_outer_commit(self):
        with tenant_transaction(self.app, tenant_id=TENANT):
            with self.app.transaction():
                self.assert_identity(self.action(self.app))
            job = self.start(self.disable)
            self.wait_blocked(job, self.app)
            self.assertTrue(self.directory_row()[1])
        self.assertEqual(self.finish(job), 1)
        with tenant_transaction(self.app, tenant_id=TENANT):
            self.assert_401(lambda: self.action(self.app))

    def test_earlier_disable_commit_refuses_waiting_admission(self):
        with tenant_transaction(self.admin, tenant_id=TENANT):
            self.admin.execute("UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s",
                               (TENANT, self.identity.operator))
            job = self.start(self.in_owner, app=True)
            self.wait_blocked(job, self.admin)
        self.finish(job, refused=True)

    def test_token_expiry_observed_while_blocked_refuses_after_operator_lock_release(self):
        issued = int(time.time()) - session.SESSION_TTL_SECONDS + 5
        token = session.mint_token(self.identity.operator, TENANT, now=issued)
        expiry = issued + session.SESSION_TTL_SECONDS
        with tenant_transaction(self.admin, tenant_id=TENANT):
            self.lock_operator(self.admin)
            job = self.start(lambda conn: self.in_owner(conn, token=token), app=True)
            self.wait_blocked(job, self.admin)
            self.assertLessEqual(time.time(), expiry, "Token expired before the required observed wait")
            self.assertIsNotNone(session._verify_token(token))
            deadline, throttle = time.monotonic() + 7, threading.Event()
            while time.time() <= expiry:
                self.assertLess(time.monotonic(), deadline, "The verifier's real wall clock did not reach expiry")
                throttle.wait(.02)  # No elapsed sleep is an authentication witness.
            self.assertIsNone(session._verify_token(token))
            self.wait_blocked(job, self.admin)
        self.finish(job, refused=True)

    def test_savepoint_rollback_releases_guard_and_fresh_admission_refuses_disabled_seat(self):
        with tenant_transaction(self.app, tenant_id=TENANT):
            with self.assertRaises(RollbackFixture):
                with self.app.transaction():
                    self.assert_identity(self.action(self.app))
                    raise RollbackFixture()
            with self.app.cursor() as cur:
                assert_tenant_transaction(cur, TENANT)
            job = self.start(self.disable)
            self.assertEqual(self.finish(job), 1)
            self.assert_401(lambda: self.action(self.app))

    def test_other_operator_progresses_and_outer_rollback_releases_only_owned_guard(self):
        independent = self.new_operator()
        with self.assertRaises(RollbackFixture):
            with tenant_transaction(self.app, tenant_id=TENANT):
                self.assert_identity(self.action(self.app))
                other = self.start(lambda conn: self.in_owner(conn, independent), app=True)
                self.assert_identity(self.finish(other), independent)
                job = self.start(self.disable)
                self.wait_blocked(job, self.app)
                raise RollbackFixture()
        self.assertEqual(self.finish(job), 1)
        self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)
        with tenant_transaction(self.app, tenant_id=TENANT):
            self.assert_401(lambda: self.action(self.app))
            self.assert_identity(self.action(self.app, independent), independent)

    def test_backend_lock_timeout_is_not_flattened_and_fixture_privilege_is_narrow(self):
        with tenant_transaction(self.admin, tenant_id=TENANT):
            self.lock_operator(self.admin)
            with tenant_transaction(self.app, tenant_id=TENANT):
                self.assertEqual(self.app.execute(
                    "SELECT has_column_privilege(current_user,'spine.operators','display_name','UPDATE'), "
                    "has_column_privilege(current_user,'spine.operators','operator_id','UPDATE'), "
                    "has_column_privilege(current_user,'spine.operators','active','UPDATE'), "
                    "has_column_privilege(current_user,'spine.operators','password_hash','UPDATE')"
                ).fetchone(), (True, False, False, False))
                with self.assertRaises(psycopg.Error) as caught:
                    with self.app.transaction():
                        self.app.execute("SET LOCAL lock_timeout='100ms'")
                        self.action(self.app)
                self.assertEqual(caught.exception.sqlstate, "55P03")
                self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
        with tenant_transaction(self.app, tenant_id=TENANT):
            self.assert_identity(self.action(self.app))

    def test_shared_verifier_preserves_real_signatures_ttl_and_refuses_malformed_expiries(self):
        issued = int(time.time())
        token = session.mint_token(self.identity.operator, TENANT, now=issued)
        self.assertEqual(session._verify_token(token), {"op": self.identity.operator, "tid": TENANT,
                         "iat": issued, "exp": issued + 12 * 3600})
        base = {"op": self.identity.operator, "tid": TENANT, "exp": time.time()+300}
        self.assertEqual(session._verify_token(self.signed({**base, "fixture_label": "fictional-é"})),
                         {**base, "fixture_label": "fictional-é"})
        invalid = [None, 8, {}, "", "no-separator", "a.b.c", "é.signature", "ascii.é",
                   self.tampered(token), self.signed([]), self.signed({"op": self.identity.operator}),
                   self.signed({**base, "exp": time.time()-5})]
        invalid.extend(self.signed({**base, "exp": value}) for value in
                       (None, True, False, "99999999999", float("nan"), float("inf"), float("-inf")))
        msg = session._b64e(b"not-json")
        invalid.append(msg + "." + session._sign(msg))
        for index, malformed in enumerate(invalid):
            with self.subTest(vector=index):
                self.assertIsNone(session._verify_token(malformed))

    def test_flow_parser_uses_actual_signatures_and_keeps_session_and_flow_shapes_distinct(self):
        issued = int(time.time())
        token = session._mint_flow("fictional-state", "fictional-nonce", now=issued)
        expected = {"t": "flow", "st": "fictional-state", "no": "fictional-nonce", "exp": issued+600}
        self.assertEqual(session._read_flow(token), expected)
        invalid = [None, "", 3, "é.signature", self.identity.token, self.tampered(token),
                   session._mint_flow("fictional-state", "fictional-nonce", now=issued-605)]
        invalid.extend(self.signed({**expected, **change}) for change in
                       ({"t": "session"}, {"st": None}, {"no": 3}, {"exp": float("nan")},
                        {"exp": float("inf")}, {"exp": True}))
        invalid.append(self.signed({"t": "flow", "st": "fictional-state", "exp": issued+600}))
        for index, malformed in enumerate(invalid):
            with self.subTest(vector=index):
                self.assertIsNone(session._read_flow(malformed))

    def test_actual_router_login_whoami_logout_clears_cookie_but_copied_token_remains_valid(self):
        with self.client() as client:
            login = client.post("/api/console/session/login", json={"handle": self.identity.handle, "password": PASSWORD})
            self.assertEqual(login.status_code, 200)
            self.assertEqual(login.json(), {"operator_id": self.identity.operator, "handle": self.identity.handle,
                             "display_name": self.identity.display_name, "tenant_id": TENANT,
                             "seat": self.identity.campus + " · " + self.identity.display_name})
            cookie = client.cookies.get(session.SESSION_COOKIE)
            self.assertIsNotNone(cookie)
            self.assertEqual(session._verify_token(cookie)["op"], self.identity.operator)
            set_cookie = login.headers["set-cookie"].lower()
            for flag in ("httponly", "samesite=strict", "secure", "path=/"):
                self.assertIn(flag, set_cookie)
            who = client.get("/api/console/session/whoami", params={"operator_id": str(uuid4())})
            self.assertEqual((who.status_code, who.json()), (200, login.json()))
            logout = client.post("/api/console/session/logout")
            self.assertEqual((logout.status_code, logout.json()), (200, {"signed_out": True}))
            self.assertIn("max-age=0", logout.headers["set-cookie"].lower())
            absent = client.get("/api/console/session/whoami")
            self.assertEqual((absent.status_code, absent.json()), (401, {"detail": UNWITNESSED}))
            copied = client.get("/api/console/session/whoami", headers={"cookie": session.SESSION_COOKIE + "=" + cookie})
            self.assertEqual((copied.status_code, copied.json()), (200, login.json()))
        with tenant_transaction(self.app, tenant_id=TENANT):
            self.assert_identity(self.action(self.app, token=cookie))

    def test_actual_router_invalid_cookie_consumers_return_the_same_401(self):
        disabled = self.new_operator(active=False)
        foreign = self.new_operator(tenant=self.new_tenant())
        base = {"op": self.identity.operator, "tid": TENANT, "exp": time.time()+300}
        vectors = [("absent", None), ("malformed", "fictional-invalid"),
                   ("tampered", self.tampered(self.identity.token)), ("disabled", disabled.token),
                   ("foreign", foreign.token), ("unknown", session.mint_token(str(uuid4()), TENANT)),
                   ("expired", self.signed({**base, "exp": time.time()-5})),
                   ("NaN", self.signed({**base, "exp": float("nan")})),
                   ("infinity", self.signed({**base, "exp": float("inf")})),
                   ("wrong shape", self.signed([]))]
        with self.client() as client:
            for label, token in vectors:
                with self.subTest(credential=label):
                    headers = {} if token is None else {"cookie": session.SESSION_COOKIE + "=" + token}
                    response = client.get("/api/console/session/whoami", headers=headers)
                    self.assertEqual((response.status_code, response.json()), (401, {"detail": UNWITNESSED}))


if __name__ == "__main__":
    raise SystemExit("Prepared only: use the root-reviewed owned PostgreSQL harness")
