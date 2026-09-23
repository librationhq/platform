"""Independent actual-PG explicit-grant contracts; prepared, not run here.

Real cookie cryptography, operator admission, tenant owners, schema guards and
separate ordinary reader/writer roles. Direct fictional appeal/responsibility
metadata seeds establish no protected storage, real issuer or producer proof.
"""
from __future__ import annotations

from dataclasses import FrozenInstanceError, dataclass, field, fields
from datetime import datetime, timedelta, timezone
import hashlib
import os
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import parse_qsl, urlparse
from uuid import UUID, uuid4

import psycopg
from psycopg.pq import TransactionStatus
from fastapi import HTTPException
import explicit_appeal_grants as grants
from packages.spine.api import session
from packages.spine.tenancy import assert_tenant_transaction, tenant_transaction


_CONFIG = None
_DEFAULT = object()
UNAVAILABLE = "Explicit appeal grant evidence is unavailable."
UNWITNESSED = ("this seat has no witnessed session — an operator must sign in. "
               "This refusal does not say whether a session was absent, expired, "
               "or forged, deliberately.")
ACTIONS = ("read", "route_answer", "answer", "route_correction")


def configure(*, admin_dsn, app_dsn, writer_dsn):
    global _CONFIG
    for dsn, user, password in (
        (admin_dsn, "postgres", "test"),
        (app_dsn, "appeal_grant_reader", "fictional-grant-reader"),
        (writer_dsn, "appeal_grant_writer", "fictional-grant-writer"),
    ):
        value = urlparse(dsn)
        if (value.scheme not in {"postgres", "postgresql"}
                or value.hostname not in {"127.0.0.1", "localhost"} or value.port != 9840
                or value.username != user or value.password != password
                or value.path != "/postgres" or value.fragment
                or any(k != "connect_timeout" or v != "3"
                       for k, v in parse_qsl(value.query, keep_blank_values=True))):
            raise ValueError("Use root's worker 4339/9840 and explicit fictional role DSNs.")
    _CONFIG = admin_dsn, app_dsn, writer_dsn


@dataclass(frozen=True)
class OperatorFixture:
    tenant: str
    operator: UUID
    token: str = field(repr=False)


class RollbackFixture(Exception):
    pass


class DatabaseJob:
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

        self.thread = threading.Thread(target=run, name="fictional-appeal-grant", daemon=False)
        self.thread.start()


class ExplicitGrantContract(unittest.TestCase):
    def setUp(self):
        if _CONFIG is None:
            raise RuntimeError("Use the separately reviewed finite PostgreSQL harness.")
        self.admin_dsn, self.app_dsn, self.writer_dsn = _CONFIG
        self.jobs = []
        for name, dsn in (("admin", self.admin_dsn), ("observer", self.admin_dsn),
                          ("app", self.app_dsn), ("writer", self.writer_dsn)):
            conn = self.connect(dsn)
            setattr(self, name, conn)
            self.addCleanup(conn.close)
        for conn, user in ((self.app, "appeal_grant_reader"), (self.writer, "appeal_grant_writer")):
            self.assertEqual(conn.execute(
                "SELECT current_user,rolsuper,rolbypassrls,rolinherit FROM pg_roles WHERE rolname=current_user"
            ).fetchone(), (user, False, False, False))
        self.tenant = self.new_tenant()
        tenant_setting = patch.dict(os.environ, {"SPINE_TENANT_ID": self.tenant})
        tenant_setting.start()
        self.addCleanup(tenant_setting.stop)
        # LIFO cleanup: finish/cancel owned threads before restoring the
        # deployment tenant they are still validating, then close connections.
        self.addCleanup(self.cleanup_jobs)
        self.identity = self.new_operator()
        self.appeal = self.new_appeal()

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
        self.assertEqual(unfinished, [], "Owned grant threads did not finish after cancellation.")

    def start(self, operation, *, writer=False, admin=False):
        dsn = self.admin_dsn if admin else (self.writer_dsn if writer else self.app_dsn)
        job = DatabaseJob(self.connect, dsn, operation)
        self.jobs.append(job)
        self.assertTrue(job.ready.wait(timeout=3))
        self.assertIsNotNone(job.pid)
        return job

    def finish(self, job, *, exception=None):
        self.assertTrue(job.done.wait(timeout=4), "Operation did not finish after blocker release.")
        job.thread.join(timeout=1)
        if exception is not None:
            self.assertIsInstance(job.error, exception)
            if exception is grants.GrantUnavailable:
                self.assertEqual(str(job.error), UNAVAILABLE)
            if exception is HTTPException:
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
            self.assertFalse(job.done.is_set(), "Required PostgreSQL lock wait was not observed.")
            throttle.wait(.02)
        self.fail("PostgreSQL did not identify the required blocker.")

    def new_tenant(self):
        tenant = str(uuid4())
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute("INSERT INTO spine.tenants(tenant_id,slug,display_name,synthetic) "
                               "VALUES(%s,%s,'Fictional grant campus',true)",
                               (tenant, "grant-fixture-" + UUID(tenant).hex))
        return tenant

    def new_operator(self, *, tenant=None, active=True):
        tenant = tenant or self.tenant
        operator = uuid4()
        with tenant_transaction(self.admin, tenant_id=tenant):
            self.admin.execute(
                "INSERT INTO spine.operators(tenant_id,operator_id,handle,display_name,password_hash,active) "
                "VALUES(%s,%s,%s,'Fictional grant operator',crypt('fictional-only',gen_salt('bf')),%s)",
                (tenant, operator, "grant-" + operator.hex, active))
        return OperatorFixture(tenant, operator, session.mint_token(str(operator), tenant))

    def new_appeal(self, *, tenant=None, card=None, linked=False):
        tenant = tenant or self.tenant
        with tenant_transaction(self.admin, tenant_id=tenant):
            if linked and card is None:
                card = self.admin.execute("INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id",
                                          (tenant,)).fetchone()[0]
            return self.admin.execute(
                "INSERT INTO spine.appeals(tenant_id,card_id,opened_by,concerns) "
                "VALUES(%s,%s,'fictional-member','{\"content_ref\":\"fictional:unavailable\"}') RETURNING appeal_id",
                (tenant, card)).fetchone()[0]

    def now(self):
        return self.observer.execute("SELECT clock_timestamp()").fetchone()[0]

    def head(self, *, tenant=None):
        return self.observer.execute("SELECT revision FROM spine.appeal_permission_heads WHERE tenant_id=%s",
                                     (tenant or self.tenant,)).fetchone()

    def append(self, conn, *, identity=None, appeal=None, action="read", decision="allow",
               expected=0, valid_from=_DEFAULT, valid_until=None):
        identity = identity or self.identity
        start = (conn.execute("SELECT clock_timestamp()").fetchone()[0] - timedelta(seconds=60)
                 if valid_from is _DEFAULT and decision == "allow" else valid_from)
        if start is _DEFAULT:
            start = None
        return grants.append_explicit_appeal_grant(
            conn, tenant_id=identity.tenant, operator_id=identity.operator,
            appeal_id=appeal or self.appeal, action=action, decision=decision,
            valid_from=start, valid_until=valid_until, issuer_ref="fictional:issuer-unverified",
            basis_ref="fictional:policy-unverified", expected_permission_revision=expected)

    def store(self, conn=None, **kwargs):
        conn = conn or self.writer
        identity = kwargs.get("identity") or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return self.append(conn, **kwargs)

    def admit(self, conn, *, identity=None, appeal=None, action="read", expected=None, token=_DEFAULT):
        identity = identity or self.identity
        return grants.admit_explicit_appeal_grant(
            conn, tenant_id=identity.tenant, session=identity.token if token is _DEFAULT else token,
            appeal_id=appeal or self.appeal, action=action, expected_permission_revision=expected)

    def read(self, conn=None, **kwargs):
        conn = conn or self.app
        identity = kwargs.get("identity") or self.identity
        with tenant_transaction(conn, tenant_id=identity.tenant):
            return self.admit(conn, **kwargs)

    def unavailable(self, call):
        with self.assertRaises(grants.GrantUnavailable) as caught:
            call()
        self.assertEqual(str(caught.exception), UNAVAILABLE)

    def sql_refusal(self, conn, sql, params=(), *, code="23514"):
        with self.assertRaises(psycopg.Error) as caught:
            with conn.transaction():
                conn.execute(sql, params)
        self.assertEqual(caught.exception.sqlstate, code)

    def lock_head(self, conn):
        conn.execute("SELECT revision FROM spine.appeal_permission_heads WHERE tenant_id=%s FOR UPDATE",
                     (self.tenant,)).fetchone()

    def test_linked_and_unanchored_exact_action_scope_no_card_or_subject_wildcard(self):
        other = self.new_operator()
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            card = self.admin.execute("INSERT INTO spine.cards(tenant_id) VALUES(%s) RETURNING card_id",
                                      (self.tenant,)).fetchone()[0]
        linked, sibling = self.new_appeal(card=card), self.new_appeal(card=card)
        foreign_tenant = self.new_tenant()
        foreign = self.new_appeal(tenant=foreign_tenant)
        foreign_operator = self.new_operator(tenant=foreign_tenant)
        self.store(identity=foreign_operator, appeal=foreign)
        for revision, action in enumerate(ACTIONS, 1):
            appeal = self.appeal if action == "read" else self.new_appeal(card=card)
            self.store(appeal=appeal, action=action, expected=revision-1)
            evidence = self.read(appeal=appeal, action=action)
            self.assertEqual((evidence.tenant_id, evidence.operator_id, evidence.appeal_id,
                              evidence.action, evidence.permission_revision, evidence.grant_revision),
                             (UUID(self.tenant), self.identity.operator, appeal, action, revision, revision))
            for wrong_action in set(ACTIONS) - {action}:
                self.unavailable(lambda: self.read(appeal=appeal, action=wrong_action))
            self.unavailable(lambda: self.read(appeal=appeal, action=action, identity=other))
        for wrong in (uuid4(), linked, sibling, foreign):
            self.unavailable(lambda: self.read(appeal=wrong, action="read"))
        with tenant_transaction(self.app, tenant_id=self.tenant):
            self.assertEqual(self.app.execute("SELECT DISTINCT tenant_id FROM spine.appeal_grant_revisions").fetchall(),
                             [(UUID(self.tenant),)])

    def test_assignment_and_active_identity_are_not_grants_and_evidence_is_partial(self):
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute("UPDATE spine.appeals SET state='routed',routed_to=%s "
                               "WHERE tenant_id=%s AND appeal_id=%s",
                               (str(self.identity.operator), self.tenant, self.appeal))
            self.admin.execute(
                "INSERT INTO spine.appeal_responsibility_revisions(tenant_id,appeal_id,duty_kind,revision,"
                "waiting_since,origin_staging_id,revision_staging_id,revision_source_digest,"
                "owner_operator_id,phase) SELECT tenant_id,appeal_id,'answer',1,created_at,%s,%s,%s,%s,"
                "'awaiting_action' FROM spine.appeals WHERE tenant_id=%s AND appeal_id=%s",
                (uuid4(), uuid4(), hashlib.sha256(b"fictional structural responsibility fixture").digest(),
                 self.identity.operator, self.tenant, self.appeal))
        # This is direct fictional duty metadata, not a qualified producer act.
        self.unavailable(lambda: self.read(action="answer"))
        revision = self.store(action="answer", valid_until=None)
        evidence = self.read(action="answer")
        self.assertEqual((evidence.security_status, evidence.producer_authorized), ("not_evaluated", False))
        self.assertIsNone(evidence.valid_until)
        self.assertEqual(evidence.recorded_at, revision.recorded_at)
        self.assertEqual((evidence.issuer_ref, evidence.basis_ref),
                         ("fictional:issuer-unverified", "fictional:policy-unverified"))
        self.assertEqual({f.name for f in fields(evidence)}, {
            "tenant_id", "operator_id", "appeal_id", "action", "permission_revision", "grant_revision",
            "valid_from", "valid_until", "issuer_ref", "basis_ref", "recorded_at", "security_status",
            "producer_authorized"})
        with self.assertRaises(FrozenInstanceError):
            evidence.producer_authorized = True
        self.assertFalse(self.app.execute("SELECT has_column_privilege(current_user,'spine.appeals',"
                                          "'concerns','SELECT')").fetchone()[0])

    def test_latest_deny_future_and_expired_replacements_never_revive_old_allow(self):
        self.store()
        self.read()
        self.store(decision="deny", expected=1)
        self.unavailable(lambda: self.read())
        now = self.now()
        self.store(expected=2, valid_from=now+timedelta(days=1), valid_until=now+timedelta(days=2))
        self.unavailable(lambda: self.read())
        self.store(expected=3, valid_from=now-timedelta(days=2), valid_until=now-timedelta(days=1))
        self.unavailable(lambda: self.read())
        self.store(expected=4, valid_until=None)
        self.assertEqual(self.read().grant_revision, 5)
        with tenant_transaction(self.app, tenant_id=self.tenant):
            self.assertEqual(self.app.execute("SELECT revision,decision FROM spine.appeal_grant_revisions "
                                              "WHERE tenant_id=%s ORDER BY revision", (self.tenant,)).fetchall(),
                             [(1,"allow"),(2,"deny"),(3,"allow"),(4,"allow"),(5,"allow")])
            self.assertEqual(self.app.execute("SELECT revision FROM spine.appeal_grant_latest "
                                              "WHERE tenant_id=%s", (self.tenant,)).fetchall(), [(5,)])

    def test_history_and_head_cannot_mutate_jump_rewind_or_disappear(self):
        self.store()
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            for sql in (
                "UPDATE spine.appeal_grant_revisions SET decision='deny' WHERE tenant_id=%s",
                "DELETE FROM spine.appeal_grant_revisions WHERE tenant_id=%s",
                "UPDATE spine.appeal_permission_heads SET revision=revision+2 WHERE tenant_id=%s",
                "UPDATE spine.appeal_permission_heads SET revision=0 WHERE tenant_id=%s",
                "DELETE FROM spine.appeal_permission_heads WHERE tenant_id=%s",
            ):
                with self.subTest(sql=sql):
                    self.sql_refusal(self.admin, sql, (self.tenant,))
            for table in ("appeal_grant_revisions", "appeal_permission_heads"):
                # RESTRICT may refuse the head's FK before its guard; use
                # CASCADE so the actual BEFORE TRUNCATE retention guard runs.
                self.sql_refusal(self.admin, "TRUNCATE spine."+table+" CASCADE")
        self.assertEqual(self.head(), (1,))
        self.assertEqual(self.read().grant_revision, 1)

    def test_spine_app_has_no_inherited_grant_table_head_or_view_rights(self):
        self.store()
        for table in ("appeal_permission_heads", "appeal_grant_revisions", "appeal_grant_latest"):
            for privilege in ("SELECT", "INSERT", "UPDATE", "DELETE", "TRUNCATE", "REFERENCES", "TRIGGER"):
                with self.subTest(table=table, privilege=privilege):
                    self.assertFalse(self.admin.execute("SELECT has_table_privilege('spine_app',%s,%s)",
                                                       ("spine."+table, privilege)).fetchone()[0])
        with tenant_transaction(self.admin, tenant_id=self.tenant):
            self.admin.execute("SET LOCAL ROLE spine_app")
            self.assertEqual(self.admin.execute("SELECT current_user").fetchone()[0], "spine_app")
            for table in ("appeal_permission_heads", "appeal_grant_revisions", "appeal_grant_latest"):
                self.sql_refusal(self.admin, "SELECT * FROM spine."+table, code="42501")
            self.sql_refusal(self.admin, "UPDATE spine.appeal_permission_heads SET revision=revision+1 "
                             "WHERE tenant_id=%s", (self.tenant,), code="42501")
            self.sql_refusal(self.admin, "INSERT INTO spine.appeal_permission_heads(tenant_id) VALUES(%s)",
                             (self.tenant,), code="42501")
            self.sql_refusal(self.admin, "INSERT INTO spine.appeal_grant_revisions "
                             "SELECT * FROM spine.appeal_grant_revisions", code="42501")

    def test_reader_cannot_self_grant_or_advance_head(self):
        self.store()
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(psycopg.Error) as caught:
                self.append(self.app, expected=1)
            self.assertEqual(caught.exception.sqlstate, "42501")
            self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
            self.sql_refusal(self.app, "UPDATE spine.appeal_permission_heads SET revision=2 WHERE tenant_id=%s",
                             (self.tenant,))
            self.assertEqual(self.admit(self.app).grant_revision, 1)
        self.assertEqual(self.head(), (1,))

    def test_writer_cas_conflict_rolls_back_new_head_and_cross_tenant_edges(self):
        with tenant_transaction(self.writer, tenant_id=self.tenant):
            with self.assertRaises(grants.GrantConflict):
                self.append(self.writer, expected=9)
            self.assertEqual(self.writer.execute("SELECT count(*) FROM spine.appeal_permission_heads "
                                                 "WHERE tenant_id=%s", (self.tenant,)).fetchone()[0], 0)
        foreign = self.new_appeal(tenant=self.new_tenant())
        with tenant_transaction(self.writer, tenant_id=self.tenant):
            with self.assertRaises(psycopg.Error) as caught:
                self.append(self.writer, appeal=foreign)
            self.assertEqual(caught.exception.sqlstate, "23503")
            self.assertEqual(self.writer.execute("SELECT count(*) FROM spine.appeal_permission_heads "
                                                 "WHERE tenant_id=%s", (self.tenant,)).fetchone()[0], 0)
        self.assertIsNone(self.head())
        self.assertEqual(self.store().revision, 1)

    def test_competing_writers_same_expected_revision_publish_only_one(self):
        self.store()
        with tenant_transaction(self.writer, tenant_id=self.tenant):
            first = self.append(self.writer, action="answer", expected=1)
            second = self.start(lambda conn: self.store(conn, action="route_answer", expected=1), writer=True)
            self.wait_blocked(second, self.writer)
        self.finish(second, exception=grants.GrantConflict)
        self.assertEqual((first.revision, self.head()), (2, (2,)))
        self.assertEqual(self.read(action="answer").grant_revision, 2)
        self.unavailable(lambda: self.read(action="route_answer"))

    def test_revocation_before_admission_wins_after_observed_wait(self):
        self.store()
        with tenant_transaction(self.writer, tenant_id=self.tenant):
            self.append(self.writer, decision="deny", expected=1)
            reader = self.start(lambda conn: self.read(conn))
            self.wait_blocked(reader, self.writer)
        self.finish(reader, exception=grants.GrantUnavailable)
        self.assertEqual(self.head(), (2,))

    def test_admission_savepoint_release_keeps_fence_until_later_revocation(self):
        self.store()
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.app.transaction():
                original = self.admit(self.app)
            writer = self.start(lambda conn: self.store(conn, decision="deny", expected=1), writer=True)
            self.wait_blocked(writer, self.app)
            self.assertEqual(self.admit(self.app), original)
            self.assertEqual(self.head(), (1,))
        self.assertEqual(self.finish(writer).revision, 2)
        self.unavailable(lambda: self.read())

    def test_cookie_expiry_after_missing_head_and_history_relation_waits_is_401(self):
        self.unavailable(lambda: self.read())  # Valid credential, absent head.
        for table in ("appeal_permission_heads", "appeal_grant_revisions"):
            with self.subTest(waiting_relation=table):
                if table == "appeal_grant_revisions":
                    self.store()
                expiry = int(time.time()) + 5
                token = session.mint_token(str(self.identity.operator), self.tenant,
                                           now=expiry-session.SESSION_TTL_SECONDS)
                with tenant_transaction(self.admin, tenant_id=self.tenant):
                    self.admin.execute("LOCK TABLE spine."+table+" IN ACCESS EXCLUSIVE MODE")
                    reader = self.start(lambda conn: self.read(conn, token=token))
                    self.wait_blocked(reader, self.admin)
                    wait_mode = "RowShareLock" if table == "appeal_permission_heads" else "AccessShareLock"
                    self.assertTrue(self.observer.execute(
                        "SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=%s AND NOT granted "
                        "AND relation=%s::regclass AND mode=%s)",
                        (reader.pid, "spine."+table, wait_mode)).fetchone()[0])
                    self.assertIsNotNone(session._verify_token(token), "Credential expired before its required wait.")
                    deadline, throttle = time.monotonic()+7, threading.Event()
                    while session._verify_token(token) is not None:
                        self.assertLess(time.monotonic(), deadline)
                        throttle.wait(.02)
                    self.wait_blocked(reader, self.admin)
                self.finish(reader, exception=HTTPException)

    def test_grant_expiry_across_permission_wait_uses_current_database_clock(self):
        end = self.now()+timedelta(seconds=5)
        self.store(valid_until=end)
        with tenant_transaction(self.writer, tenant_id=self.tenant):
            self.lock_head(self.writer)
            reader = self.start(lambda conn: self.read(conn))
            self.wait_blocked(reader, self.writer)
            self.assertLess(self.now(), end, "Grant expired before its required wait.")
            deadline, throttle = time.monotonic()+7, threading.Event()
            while self.now() < end:
                self.assertLess(time.monotonic(), deadline)
                throttle.wait(.02)
            self.wait_blocked(reader, self.writer)
        self.finish(reader, exception=grants.GrantUnavailable)
        self.assertEqual(self.head(), (1,))

    def test_containing_savepoint_rollback_discards_admission_fence(self):
        self.store()
        with tenant_transaction(self.app, tenant_id=self.tenant):
            with self.assertRaises(RollbackFixture):
                with self.app.transaction():
                    retained = self.admit(self.app)
                    raise RollbackFixture()
            with self.app.cursor() as cur:
                assert_tenant_transaction(cur, self.tenant)
            writer = self.start(lambda conn: self.store(conn, decision="deny", expected=1), writer=True)
            self.assertEqual(self.finish(writer).revision, 2)
            self.unavailable(lambda: self.admit(self.app))
            self.assertFalse(retained.producer_authorized)

    def test_writer_and_reader_never_commit_callers_transaction_or_advance_on_read(self):
        with self.assertRaises(RollbackFixture):
            with tenant_transaction(self.writer, tenant_id=self.tenant):
                self.append(self.writer)
                self.assertEqual(self.writer.info.transaction_status, TransactionStatus.INTRANS)
                self.assertIsNone(self.head())
                raise RollbackFixture()
        self.assertIsNone(self.head())
        self.store()
        key = uuid4().int % (2**62)
        with self.assertRaises(RollbackFixture):
            with tenant_transaction(self.app, tenant_id=self.tenant):
                self.app.execute("SELECT pg_advisory_xact_lock(%s)", (key,))
                for _ in range(3):
                    self.assertEqual(self.admit(self.app).permission_revision, 1)
                self.assertFalse(self.observer.execute("SELECT pg_try_advisory_xact_lock(%s)", (key,)).fetchone()[0])
                self.assertEqual(self.head(), (1,))
                raise RollbackFixture()
        self.assertTrue(self.observer.execute("SELECT pg_try_advisory_xact_lock(%s)", (key,)).fetchone()[0])
        self.assertEqual(self.app.info.transaction_status, TransactionStatus.IDLE)

    def test_stale_revision_only_disclosed_after_current_grant_and_identity(self):
        self.unavailable(lambda: self.read(expected=999))
        self.store()
        with self.assertRaises(grants.GrantConflict):
            self.read(expected=0)
        self.store(decision="deny", expected=1)
        self.unavailable(lambda: self.read(expected=0))
        for token in (None, "", "forged"):
            with self.subTest(token_type=type(token).__name__):
                with self.assertRaises(HTTPException) as caught:
                    self.read(expected=0, token=token)
                self.assertEqual((caught.exception.status_code, caught.exception.detail), (401, UNWITNESSED))
        disabled = self.new_operator(active=False)
        self.store(identity=disabled, expected=2)
        with self.assertRaises(HTTPException) as caught:
            self.read(identity=disabled)
        self.assertEqual(caught.exception.status_code, 401)

    def test_owned_transaction_and_backend_failure_are_not_permission_refusals(self):
        with self.assertRaises(ValueError):
            self.admit(self.app)
        with self.app.transaction():
            self.app.execute("SELECT set_config('app.tenant_id',%s,true)", (self.tenant,))
            with self.assertRaises(ValueError):
                self.admit(self.app)
        self.store()
        with tenant_transaction(self.writer, tenant_id=self.tenant):
            self.lock_head(self.writer)
            with tenant_transaction(self.app, tenant_id=self.tenant):
                with self.assertRaises(psycopg.Error) as caught:
                    with self.app.transaction():
                        self.app.execute("SET LOCAL lock_timeout='100ms'")
                        self.admit(self.app)
                self.assertEqual(caught.exception.sqlstate, "55P03")
                self.assertEqual(self.app.info.transaction_status, TransactionStatus.INTRANS)
        self.read()

    def test_explicit_validity_and_structural_inputs_are_not_silently_defaulted(self):
        start = self.now()
        base = dict(tenant_id=self.tenant, operator_id=self.identity.operator, appeal_id=self.appeal,
                    action="read", decision="allow", valid_from=start, valid_until=None,
                    issuer_ref="fictional:issuer", basis_ref="fictional:basis", expected_permission_revision=0)
        with tenant_transaction(self.writer, tenant_id=self.tenant):
            for missing in ("valid_from", "valid_until"):
                with self.subTest(missing=missing):
                    with self.assertRaises(TypeError):
                        grants.append_explicit_appeal_grant(self.writer, **{k:v for k,v in base.items() if k != missing})
            for change in ({"action":"*"}, {"expected_permission_revision":True},
                           {"expected_permission_revision":-1}, {"expected_permission_revision":2**63},
                           {"valid_from":datetime(2026,1,1)}, {"valid_until":start},
                           {"decision":"deny"}, {"issuer_ref":" "}, {"basis_ref":"x"*201}):
                with self.subTest(fields=tuple(change)):
                    with self.assertRaises(ValueError):
                        grants.append_explicit_appeal_grant(self.writer, **(base|change))
        self.assertIsNone(self.head())
        self.store(valid_from=start.astimezone(timezone(timedelta(hours=5,minutes=30))), valid_until=None)
        evidence = self.read()
        self.assertEqual(evidence.valid_from, start)
        self.assertIsNone(evidence.valid_until)
