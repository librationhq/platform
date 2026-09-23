"""Prepared real-PG member admission tests; no execution on import.

Only fictional directory/session fixtures are authored. The real bearer digest,
member-session module and tenant_transaction are used. No appeal, protected
storage, login/provider, or reusable permission capability is simulated.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import secrets
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.pq import TransactionStatus
from fastapi import HTTPException
from packages.spine.api import member_session
from packages.spine.tenancy import assert_tenant_transaction, tenant_transaction


_CONFIG = None
_DEFAULT = object()
UNVERIFIED = "A current member session is required."


def configure(*, admin_dsn, app_dsn):
    global _CONFIG
    for dsn, user in [(admin_dsn, "postgres"), (app_dsn, "member_candidate")]:
        parsed = urlparse(dsn)
        if (parsed.scheme not in {"postgres", "postgresql"}
                or parsed.hostname != "127.0.0.1" or parsed.port != 9836
                or parsed.username != user or parsed.path != "/postgres"
                or parsed.fragment
                or any(k != "connect_timeout" or v != "3"
                       for k, v in parse_qsl(parsed.query, keep_blank_values=True))):
            raise ValueError("Use only root's worker 4335, port 9836, named-role fixture")
    _CONFIG = admin_dsn, app_dsn


@dataclass(frozen=True)
class IdentityFixture:
    tenant: str
    member: str
    session: str
    token: str = field(repr=False)


class RollbackFixture(Exception):
    pass


class DatabaseJob:
    """One connection and owner created/used/closed by the same thread."""
    def __init__(self, connect, dsn, operation):
        self.ready, self.done = threading.Event(), threading.Event()
        self.connection = None
        self.pid = None
        self.result = self.error = None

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

        self.thread = threading.Thread(target=run, name="fictional-member-admission", daemon=False)
        self.thread.start()


class MemberActionContract(unittest.TestCase):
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
        ).fetchone(), ("member_candidate", False, False))
        self.tenant = self.new_tenant()
        self.identity = self.new_identity()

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
        # The main test's transaction contexts have already exited on failure.
        # Cancel only this suite's exact live connections, then join every job.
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
        self.assertEqual(unfinished, [], "Owned database threads did not finish after cancellation")

    def new_tenant(self):
        tenant = str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                               "VALUES(%s,%s,'Fictional admission campus',true)",
                               (tenant, "fictional-admission-" + tenant))
        return tenant

    def new_identity(self, *, tenant=None, active=True, expired=False, revoked=False,
                     expires_seconds=None):
        tenant, member = tenant or self.tenant, str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute(
                "INSERT INTO spine.members(tenant_id,member_id,identity_namespace,subject,handle,display_name,active) "
                "VALUES(%s,%s,'synthetic-local',%s,%s,'Fictional Member',%s)",
                (tenant, member, "fictional:" + member, "m_" + UUID(member).hex, active))
            return self.insert_session(self.admin, tenant, member, expired=expired, revoked=revoked,
                                       expires_seconds=expires_seconds)

    def insert_session(self, conn, tenant, member, *, expired=False, revoked=False, expires_seconds=None):
        token = secrets.token_urlsafe(32)
        digest = hashlib.sha256(token.encode("ascii")).digest()
        lifetime = -10 if expired else 1800 if expires_seconds is None else expires_seconds
        session = conn.execute(
            "INSERT INTO spine.member_sessions(tenant_id,member_id,token_digest,created_at,expires_at,revoked_at) "
            "VALUES(%s,%s,%s,clock_timestamp()-interval '1 minute', "
            "clock_timestamp()+(%s * interval '1 second'), "
            "CASE WHEN %s THEN clock_timestamp() ELSE NULL END) RETURNING session_id",
            (tenant, member, digest, lifetime, revoked)).fetchone()[0]
        return IdentityFixture(tenant, member, str(session), token)

    def another_session(self, identity):
        with tenant_transaction(self.admin, tenant_id=identity.tenant):
            return self.insert_session(self.admin, identity.tenant, identity.member)

    def action(self, conn, identity=None, *, tenant=None, token=_DEFAULT):
        identity = identity or self.identity
        return member_session.member_for_action(
            conn, tenant_id=tenant or identity.tenant,
            token=identity.token if token is _DEFAULT else token)

    def assert_identity(self, result, identity=None):
        identity = identity or self.identity
        self.assertIsInstance(result, member_session.WhoAmI)
        self.assertEqual(result.model_dump(), {"tenant_id": UUID(identity.tenant),
                         "member_id": UUID(identity.member), "session_id": UUID(identity.session),
                         "display_name": "Fictional Member"})

    def assert_401(self, call):
        with self.assertRaises(HTTPException) as caught:
            call()
        self.assertEqual((caught.exception.status_code, caught.exception.detail), (401, UNVERIFIED))

    def start(self, operation, *, app=False):
        job = DatabaseJob(self.connect, self.app_dsn if app else self.admin_dsn, operation)
        self.jobs.append(job)
        self.assertTrue(job.ready.wait(timeout=3), "Owned database connection did not become ready")
        self.assertIsNotNone(job.pid, "Owned database connection failed before obtaining a backend")
        return job

    def finish(self, job, *, refused=False):
        self.assertTrue(job.done.wait(timeout=4), "Owned operation did not finish after its blocker was released")
        job.thread.join(timeout=1)
        if refused:
            self.assertIsInstance(job.error, HTTPException)
            self.assertEqual((job.error.status_code, job.error.detail), (401, UNVERIFIED))
        elif job.error is not None:
            raise job.error
        return job.result

    def wait_blocked(self, job, blocker):
        deadline = time.monotonic() + 3
        throttle = threading.Event()
        while time.monotonic() < deadline:
            blocked = self.observer.execute("SELECT %s=ANY(pg_blocking_pids(%s))",
                                            (blocker.info.backend_pid, job.pid)).fetchone()[0]
            if blocked:
                return
            self.assertFalse(job.done.is_set(), "Operation finished without the required observed lock wait")
            throttle.wait(.02)  # Throttle only; the SQL observation is the proof.
        self.fail("Required blocker was not reported by pg_blocking_pids")

    def read_session(self, identity, column="revoked_at"):
        # Column names are fixed test-owned choices, never runtime input.
        if column not in {"revoked_at", "expires_at"}:
            raise ValueError("Unlisted fixture column")
        with tenant_transaction(self.observer, tenant_id=identity.tenant):
            return self.observer.execute(
                "SELECT " + column + " FROM spine.member_sessions WHERE tenant_id=%s AND session_id=%s",
                (identity.tenant, identity.session)).fetchone()[0]

    def revoke(self, conn, identity=None):
        identity = identity or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return conn.execute("UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                                "WHERE tenant_id=%s AND session_id=%s",
                                (identity.tenant, identity.session)).rowcount

    def disable(self, conn):
        with tenant_transaction(conn, tenant_id=self.tenant):
            return conn.execute("UPDATE spine.members SET active=false WHERE tenant_id=%s AND member_id=%s",
                                (self.tenant, self.identity.member)).rowcount

    def action_in_owner(self, conn, identity=None):
        identity = identity or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return self.action(conn, identity)

    def lock_member(self, conn, identity=None):
        identity = identity or self.identity
        conn.execute("SELECT member_id FROM spine.members WHERE tenant_id=%s AND member_id=%s FOR UPDATE",
                     (identity.tenant, identity.member)).fetchone()

    def test_identity_has_no_extra_authority_and_guard_does_not_commit_caller_work(self):
        other_session = self.another_session(self.identity)
        with tenant_transaction(self.app, tenant_id=self.tenant):
            self.app.execute("UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                             "WHERE tenant_id=%s AND session_id=%s", (self.tenant, other_session.session))
            self.assert_identity(self.action(self.app))
            self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
            with self.app.cursor() as cur:
                assert_tenant_transaction(cur, self.tenant)
            self.assertIsNone(self.read_session(other_session))
        self.assertIsNotNone(self.read_session(other_session))

    def test_absent_invalid_revoked_expired_inactive_and_foreign_bearers_share_401(self):
        revoked = self.new_identity(revoked=True)
        expired = self.new_identity(expired=True)
        inactive = self.new_identity(active=False)
        foreign = self.new_identity(tenant=self.new_tenant())
        for label, token in [("absent", None), ("malformed", "fictional-invalid"),
                             ("unknown digest", "A" * 43), ("revoked", revoked.token),
                             ("expired", expired.token), ("inactive", inactive.token),
                             ("foreign tenant", foreign.token)]:
            with self.subTest(state=label):
                with tenant_transaction(self.app, tenant_id=self.tenant):
                    self.assert_401(lambda: self.action(self.app, token=token))

    def test_missing_or_mismatched_owner_refuses_even_with_matching_ambient_guc(self):
        with self.assertRaises(ValueError):
            self.action(self.app)
        with self.app.transaction():
            self.app.execute("SELECT set_config('app.tenant_id',%s,true)", (self.tenant,))
            with self.assertRaises(ValueError):
                self.action(self.app)
            self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(ValueError):
                self.action(self.app, tenant=str(uuid4()))

    def test_later_revocation_waits_for_guarded_transaction_commit(self):
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.app.transaction():
                self.assert_identity(self.action(self.app))
            job = self.start(self.revoke)
            self.wait_blocked(job, self.app)
            self.assertIsNone(self.read_session(self.identity))
        self.assertEqual(self.finish(job), 1)
        with tenant_transaction(self.app, tenant_id=self.tenant):
            self.assert_401(lambda: self.action(self.app))

    def test_later_disable_waits_and_outer_rollback_releases_guard_locks(self):
        with self.assertRaises(RollbackFixture):
            with tenant_transaction(self.app, tenant_id=self.tenant):
                self.assert_identity(self.action(self.app))
                job = self.start(self.disable)
                self.wait_blocked(job, self.app)
                raise RollbackFixture()
        self.assertEqual(self.finish(job), 1)
        self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)
        with tenant_transaction(self.app, tenant_id=self.tenant):
            self.assert_401(lambda: self.action(self.app))

    def test_earlier_revocation_commit_refuses_the_waiting_action(self):
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute("UPDATE spine.member_sessions SET revoked_at=clock_timestamp() "
                               "WHERE tenant_id=%s AND session_id=%s", (self.tenant, self.identity.session))
            job = self.start(self.action_in_owner, app=True)
            self.wait_blocked(job, self.admin)
        self.finish(job, refused=True)

    def test_earlier_disable_commit_refuses_the_waiting_action(self):
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute("UPDATE spine.members SET active=false WHERE tenant_id=%s AND member_id=%s",
                               (self.tenant, self.identity.member))
            job = self.start(self.action_in_owner, app=True)
            self.wait_blocked(job, self.admin)
        self.finish(job, refused=True)

    def test_expiry_observed_during_member_lock_wait_refuses_after_release(self):
        identity = self.new_identity(expires_seconds=5)
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.lock_member(self.admin, identity)
            job = self.start(lambda conn: self.action_in_owner(conn, identity), app=True)
            self.wait_blocked(job, self.admin)

            def expired_in_database():
                with tenant_transaction(self.observer, tenant_id=self.tenant):
                    return self.observer.execute(
                        "SELECT clock_timestamp()>=expires_at FROM spine.member_sessions "
                        "WHERE tenant_id=%s AND session_id=%s",
                        (self.tenant, identity.session)).fetchone()[0]

            self.assertFalse(expired_in_database(), "Expiry preceded the observed lock wait; schedule invalid")
            deadline, throttle = time.monotonic() + 7, threading.Event()
            while not expired_in_database():
                self.assertLess(time.monotonic(), deadline, "Fixture expiry was not observed by PostgreSQL")
                throttle.wait(.02)  # No elapsed duration substitutes for the DB clock check.
            self.wait_blocked(job, self.admin)
        self.finish(job, refused=True)

    def test_independent_member_and_other_session_progress_while_guard_is_held(self):
        independent = self.new_identity()
        other_session = self.another_session(self.identity)
        with tenant_transaction(self.app, tenant_id=self.tenant):
            self.assert_identity(self.action(self.app))
            action_job = self.start(lambda conn: self.action_in_owner(conn, independent), app=True)
            self.assert_identity(self.finish(action_job), independent)
            revoke_job = self.start(lambda conn: self.revoke(conn, other_session))
            self.assertEqual(self.finish(revoke_job), 1)
            self.assertIsNone(self.read_session(self.identity))

    def test_member_lock_precedes_session_lock_in_waiting_action(self):
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.lock_member(self.admin)
            action_job = self.start(self.action_in_owner, app=True)
            self.wait_blocked(action_job, self.admin)
            # If the waiting action locked its session first, this independent
            # revocation could not commit while the member blocker stays held.
            revoke_job = self.start(self.revoke)
            self.assertEqual(self.finish(revoke_job), 1)
            self.wait_blocked(action_job, self.admin)
        self.finish(action_job, refused=True)

    def test_narrow_lock_privilege_does_not_allow_identity_or_directory_mutation(self):
        with tenant_transaction(self.app, tenant_id=self.tenant):
            self.assertEqual(self.app.execute(
                "SELECT has_column_privilege(current_user,'spine.members','member_id','UPDATE'), "
                "has_column_privilege(current_user,'spine.members','active','UPDATE'), "
                "has_column_privilege(current_user,'spine.members','handle','UPDATE'), "
                "has_column_privilege(current_user,'spine.members','password_hash','UPDATE')"
            ).fetchone(), (True, False, False, False))
            with self.assertRaises(psycopg.Error) as caught:
                with self.app.transaction():
                    self.app.execute("UPDATE spine.members SET member_id=%s WHERE tenant_id=%s AND member_id=%s",
                                     (str(uuid4()), self.tenant, self.identity.member))
            self.assertEqual(caught.exception.sqlstate, "P0001")
            self.assert_identity(self.action(self.app))

    def test_snapshot_reader_remains_nonlocking_and_anonymous_case_unchanged(self):
        with tenant_transaction(self.app, tenant_id=self.tenant):
            self.assertIsNone(member_session.member_in_transaction(self.app, tenant_id=self.tenant, token=None))
            self.assert_identity(member_session.member_in_transaction(
                self.app, tenant_id=self.tenant, token=self.identity.token))
            job = self.start(self.revoke)
            self.assertEqual(self.finish(job), 1)
            self.assert_401(lambda: member_session.member_in_transaction(
                self.app, tenant_id=self.tenant, token=self.identity.token))

    def test_savepoint_rollback_releases_admission_locks_and_fresh_guard_refuses(self):
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(RollbackFixture):
                with self.app.transaction():
                    self.assert_identity(self.action(self.app))
                    raise RollbackFixture()
            with self.app.cursor() as cur:
                assert_tenant_transaction(cur, self.tenant)
            job = self.start(self.revoke)
            self.assertEqual(self.finish(job), 1)
            self.assert_401(lambda: self.action(self.app))


if __name__ == "__main__":
    raise SystemExit("Prepared only: use the root-reviewed owned PostgreSQL harness")
