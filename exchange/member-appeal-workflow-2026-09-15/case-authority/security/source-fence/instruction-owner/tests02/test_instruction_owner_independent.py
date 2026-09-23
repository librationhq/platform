"""Unexecuted real-app contracts; no embedded service lifecycle or import stubs.

The eventual reviewed loader must bind the selected real modules before this
module is imported. configure() supplies an isolated, explicitly owned DB.
No discovery skip masks a missing dependency or an incomplete import closure.
"""
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import inspect
import os
import threading
import time
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit, parse_qs
from uuid import uuid4

import psycopg
from psycopg.conninfo import make_conninfo
from fastapi.testclient import TestClient

import appeal_security_fence as fence
from packages.spine.api.app import app
from packages.spine.api import console_api, session
from packages.spine.notify.draft import assess_and_draft
from packages.spine.notify.compose import record_approval
from packages.spine.notify.templates import render_body
from packages.spine.tenancy import tenant_transaction
from packages.spine import tenancy

TENANT = "00000000-0000-4000-8000-000000000001"
RELEASE = "instruction-owner-fixture/v1"
NOW = datetime(2026, 8, 1, 4, 0, tzinfo=timezone.utc)
SEAT = "dean-rivera"
LINE = "Use the Hargrove Hall entrance until this is cleared."
BRACE_LINE = "Meet at the {place} door."
_CONFIG = None


def configure(admin_dsn, app_dsn):
    """No default port or worker; the future owner must supply both explicitly."""
    global _CONFIG
    admin, ordinary = urlsplit(admin_dsn), urlsplit(app_dsn)
    for item in (admin, ordinary):
        if (item.scheme != "postgresql" or item.hostname != "127.0.0.1"
                or item.port is None or item.path != "/postgres"
                or parse_qs(item.query) != {"connect_timeout": ["3"]}):
            raise ValueError("An explicit isolated loopback PostgreSQL DSN is required.")
    if (admin.port != ordinary.port or admin.username != "postgres"
            or admin.password != "test" or ordinary.username != "spine_app"
            or ordinary.password != "fictional-instruction"):
        raise ValueError("The fixture requires separate bootstrap and ordinary app credentials.")
    _CONFIG = (admin_dsn, app_dsn)


class RequestJob:
    """One real HTTP request; no substituted route/auth/database/renderer."""
    def __init__(self, notice, token, line):
        self.response = None
        self.error = None
        self.pid = None
        def run():
            try:
                # A separate client belongs wholly to this thread. No lifespan
                # context starts unrelated background services.
                with_client = TestClient(app)
                try:
                    with_client.cookies.set(session.SESSION_COOKIE, token)
                    self.response = with_client.post(
                        f"/api/console/notices/{notice}/instruction", json={"line": line})
                finally:
                    with_client.close()
            except BaseException as exc:
                self.error = exc
        self.thread = threading.Thread(target=run, name="instruction-fixture-request")
        self.thread.start()

    def result(self):
        self.thread.join(15)
        if self.thread.is_alive():
            raise AssertionError("The owned HTTP request did not finish within 15 seconds.")
        if self.error is not None:
            raise self.error
        if self.response is None:
            raise AssertionError("The owned HTTP request produced no response.")
        return self.response


class InstructionOwnerContracts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if _CONFIG is None:
            raise RuntimeError("configure(admin_dsn, app_dsn) must precede discovery execution.")
        cls.admin_dsn, cls.app_dsn = _CONFIG
        # Adapt only the concrete graph part of InstructionRoute.setUpClass.
        # The SQL fixture already bootstrapped the dedicated tenant fence.
        with psycopg.connect(cls.admin_dsn, autocommit=True) as conn:
            with tenant_transaction(conn, tenant_id=TENANT):
                fence.enter_security_admission(conn, tenant_id=TENANT)
                ontology = conn.execute(
                    "SELECT release_id FROM spine.ontology_types "
                    "WHERE kind='edge' ORDER BY release_id LIMIT 1").fetchone()[0]
                conn.execute(
                    "INSERT INTO spine.releases(release_id,kind,ratified_by,ratified_at,note) "
                    "VALUES(%s,'graph','fictional fixture','2026-08-12',"
                    "'instruction transaction rehearsal')", (RELEASE,))
                conn.execute(
                    "INSERT INTO spine.graph_releases(tenant_id,release_id,ontology_release,compiled_from) "
                    "VALUES(%s,%s,%s,%s)",
                    (TENANT, RELEASE, ontology,
                     '{"source":"synthetic fixture","ingestion_run":"instruction-owner"}'))
                conn.execute(
                    "INSERT INTO spine.graph_nodes(tenant_id,release_id,ontology_release,node_id,"
                    "node_type,label,epistemic_class,provenance) VALUES(%s,%s,%s,"
                    "'space-instr-1','space','Cadwell Commons','asserted_fact',"
                    "'{\"source_document\":\"fictional-plan.pdf\"}')",
                    (TENANT, RELEASE, ontology))

    def setUp(self):
        self.admin = psycopg.connect(self.admin_dsn, autocommit=True)
        self.observer = psycopg.connect(self.admin_dsn, autocommit=True)
        self.addCleanup(self.admin.close)
        self.addCleanup(self.observer.close)
        self.app_name = "instruction-owner-" + uuid4().hex
        self.environment = patch.dict(os.environ, {
            "SPINE_DATABASE_URL": make_conninfo(
                self.app_dsn, application_name=self.app_name,
                options="-c statement_timeout=12000 -c lock_timeout=10000"),
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "fictional-instruction-session-secret",
        })
        self.environment.start()
        self.addCleanup(self.environment.stop)
        self.jobs = []
        # LIFO: finish/cancel jobs while their environment is still installed.
        self.addCleanup(self._cleanup_jobs)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)
        with tenant_transaction(self.admin, tenant_id=TENANT):
            row = self.admin.execute(
                "SELECT operator_id FROM spine.operators WHERE tenant_id=%s AND handle=%s",
                (TENANT, SEAT)).fetchone()
            self.assertIsNotNone(row)
            self.operator_id = str(row[0])

    def _cleanup_jobs(self):
        # Only this test's random application_name is eligible for cancellation.
        for job in self.jobs:
            if job.thread.is_alive():
                self.observer.execute(
                    "SELECT pg_cancel_backend(pid) FROM pg_stat_activity "
                    "WHERE application_name=%s AND pid<>pg_backend_pid()", (self.app_name,))
                job.thread.join(15)
            self.assertFalse(job.thread.is_alive(), "Owned request thread was not reaped.")

    def _drafted(self):
        # Actual factory, real memberships and templates. Acquire exclusive
        # source mode BEFORE _assess/seal/audience or any card/lineage/FK lock.
        with tenant_transaction(self.admin, tenant_id=TENANT):
            fence.enter_security_admission(self.admin, tenant_id=TENANT)
            card = self.admin.execute(
                "INSERT INTO spine.cards(tenant_id,base) VALUES(%s,'triaged') RETURNING card_id",
                (TENANT,)).fetchone()[0]
            for i in range(3):
                self.admin.execute(
                    "INSERT INTO spine.memberships(tenant_id,member_ref,entity_ref,relation,"
                    "valid_from,source,as_of,mirrored_at) VALUES(%s,%s,'space-instr-1',"
                    "'residence',%s,'sis.housing',%s,%s)",
                    (TENANT, f"instruction-{card}-{i}", NOW-timedelta(days=30),
                     NOW-timedelta(hours=1), NOW))
            drafted = assess_and_draft(
                self.admin, tenant_id=TENANT, card_id=str(card),
                entities=["space-instr-1"], owner_ref="ops-lead", now=NOW)
            self.assertIsNotNone(drafted["notice_id"])
            return str(drafted["notice_id"])

    def _login(self):
        self.client.cookies.clear()
        response = self.client.post("/api/console/session/login", json={
            "handle": SEAT, "password": "meridian-sandbox"})
        self.assertEqual(response.status_code, 200, response.text)

    def _token(self, expires=None):
        # Production signing helper, real wall-clock expiry; never patch time,
        # token verification, the dependency, or the acting identity helper.
        issued = None if expires is None else expires-session.SESSION_TTL_SECONDS
        return session.mint_token(self.operator_id, TENANT, now=issued)

    def _post(self, notice, **body):
        return self.client.post(f"/api/console/notices/{notice}/instruction", json=body)

    def _stored(self, notice):
        # An independent connection observes COMMITTED state after HTTP returns.
        with tenant_transaction(self.observer, tenant_id=TENANT):
            return self.observer.execute(
                "SELECT instruction FROM spine.notices WHERE tenant_id=%s AND notice_id=%s",
                (TENANT, notice)).fetchone()[0]

    def _rendered(self, notice):
        with tenant_transaction(self.observer, tenant_id=TENANT):
            return render_body(self.observer, tenant_id=TENANT, notice_id=notice)

    def _start(self, notice, token, line=LINE):
        job = RequestJob(notice, token, line)
        self.jobs.append(job)
        return job

    def _blocked(self, job, blocker_pid, relation):
        deadline = time.monotonic()+5
        while time.monotonic() < deadline:
            rows = self.observer.execute(
                "SELECT a.pid FROM pg_stat_activity a WHERE a.application_name=%s "
                "AND %s=ANY(pg_blocking_pids(a.pid)) AND a.wait_event_type='Lock' "
                "AND EXISTS(SELECT 1 FROM pg_locks l WHERE l.pid=a.pid "
                "AND l.relation=%s::regclass)",
                (self.app_name, blocker_pid, relation)).fetchall()
            if rows:
                self.assertEqual(len(rows), 1)
                job.pid = rows[0][0]
                self.assertTrue(job.thread.is_alive())
                return job.pid
            if not job.thread.is_alive():
                result = job.result()
                self.fail(f"Request returned before observed blocking: {result.status_code} {result.text}")
            threading.Event().wait(0.02)
        self.fail(f"No actual blocking on {relation} was observed.")

    def _expire(self, expiry):
        self.assertGreater(expiry-time.time(), 0.25,
                           "Fixture failed to observe the wait while the cookie was still valid.")
        while time.time() <= expiry+0.05:
            threading.Event().wait(min(0.05, max(0.001, expiry+0.06-time.time())))

    @contextmanager
    def _relation_block(self, relation):
        # Privileged, read-only relation-lock instrumentation, not an alternate
        # product writer or a claimed source-lock acquisition protocol.
        if relation not in ("spine.notices", "spine.notice_templates"):
            raise ValueError("The finite relation lock is not allowlisted.")
        with self.admin.transaction():
            self.admin.execute("LOCK TABLE " + relation + " IN ACCESS EXCLUSIVE MODE")
            yield self.admin.info.backend_pid

    def test_real_http_cookie_identity_render_clear_and_commit(self):
        with psycopg.connect(self.app_dsn, autocommit=True) as ordinary:
            row = ordinary.execute(
                "SELECT current_user,rolsuper,rolbypassrls FROM pg_roles WHERE rolname=current_user"
            ).fetchone()
            self.assertEqual(row, ("spine_app", False, False))
            self.assertFalse(ordinary.execute(
                "SELECT has_table_privilege(current_user,'spine.case_security_source_versions','INSERT')"
            ).fetchone()[0])
        notice = self._drafted()
        before = self._rendered(notice)
        self.assertEqual(self._post(notice, line=LINE).status_code, 401)
        self._login()
        forged = self._post(notice, line=LINE, typed_by="fictional-forged-seat")
        self.assertEqual(forged.status_code, 422, forged.text)
        self.assertIsNone(self._stored(notice))
        signature = inspect.signature(console_api.console_set_notice_instruction)
        self.assertEqual(set(signature.parameters), {"notice_id", "body", "operator", "session_cookie"})
        self.assertIs(signature.parameters["operator"].default.dependency, session.require_operator)
        self.assertEqual(signature.parameters["session_cookie"].default.alias, session.SESSION_COOKIE)
        self.assertIsNone(signature.parameters["session_cookie"].default.default)
        response = self._post(notice, line=LINE)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["typed_by"], SEAT)
        self.assertEqual(self._stored(notice), LINE)
        self.assertIn(LINE, self._rendered(notice))
        cleared = self._post(notice, line=None)
        self.assertEqual(cleared.status_code, 200, cleared.text)
        self.assertIsNone(self._stored(notice))
        self.assertEqual(self._rendered(notice), before)

    def test_source_fence_precedes_actor_lock_and_typist_is_fresh(self):
        notice = self._drafted()
        replacement = "fictional-current-typist"
        job = None
        try:
            with tenant_transaction(self.admin, tenant_id=TENANT):
                fence.enter_source_write(self.admin, tenant_id=TENANT)
                job = self._start(notice, self._token())
                pid = self._blocked(job, self.admin.info.backend_pid, "spine.case_security_fences")
                # Lock-taking actor lookup must not have happened yet. A NOWAIT
                # exclusive row lock on a third connection falsifies early SHARE.
                with tenant_transaction(self.observer, tenant_id=TENANT):
                    self.observer.execute(
                        "SELECT operator_id FROM spine.operators WHERE tenant_id=%s "
                        "AND operator_id=%s FOR UPDATE NOWAIT", (TENANT, self.operator_id))
                    self.observer.execute(
                        "UPDATE spine.operators SET handle=%s WHERE tenant_id=%s AND operator_id=%s",
                        (replacement, TENANT, self.operator_id))
                self.assertFalse(self.observer.execute(
                    "SELECT EXISTS(SELECT 1 FROM pg_locks WHERE pid=%s "
                    "AND relation='spine.notices'::regclass)", (pid,)).fetchone()[0])
            response = job.result()
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json()["typed_by"], replacement)
            self.assertEqual(self._stored(notice), LINE)
        finally:
            if job is not None:
                job.thread.join(15)
            with tenant_transaction(self.observer, tenant_id=TENANT):
                self.observer.execute("SET LOCAL lock_timeout='2s'")
                self.observer.execute(
                    "UPDATE spine.operators SET handle=%s WHERE tenant_id=%s AND operator_id=%s",
                    (SEAT, TENANT, self.operator_id))

    def test_disablement_committed_during_source_wait_refuses_the_action(self):
        notice = self._drafted()
        job = None
        try:
            with tenant_transaction(self.admin, tenant_id=TENANT):
                fence.enter_source_write(self.admin, tenant_id=TENANT)
                job = self._start(notice, self._token())
                self._blocked(job, self.admin.info.backend_pid, "spine.case_security_fences")
                with tenant_transaction(self.observer, tenant_id=TENANT):
                    self.observer.execute("SET LOCAL lock_timeout='2s'")
                    self.observer.execute(
                        "UPDATE spine.operators SET active=false WHERE tenant_id=%s AND operator_id=%s",
                        (TENANT, self.operator_id))
            response = job.result()
            self.assertEqual(response.status_code, 401, response.text)
            self.assertIsNone(self._stored(notice))
        finally:
            if job is not None:
                job.thread.join(15)
            with tenant_transaction(self.observer, tenant_id=TENANT):
                self.observer.execute("SET LOCAL lock_timeout='2s'")
                self.observer.execute(
                    "UPDATE spine.operators SET active=true WHERE tenant_id=%s AND operator_id=%s",
                    (TENANT, self.operator_id))

    def test_missing_notice_after_wait_prefers_current_auth_over_404(self):
        missing = str(uuid4())
        self._login()
        response = self._post(missing, line=LINE)
        self.assertEqual(response.status_code, 404, response.text)
        self.assertNotIn(missing, response.json()["detail"])
        with self._relation_block("spine.notices") as blocker:
            expiry = int(time.time())+5
            job = self._start(missing, self._token(expiry))
            self._blocked(job, blocker, "spine.notices")
            self._expire(expiry)
        response = job.result()
        self.assertEqual(response.status_code, 401, response.text)

    def test_actual_renderer_refusal_restores_the_previous_line(self):
        notice = self._drafted()
        self._login()
        response = self._post(notice, line=LINE)
        self.assertEqual(response.status_code, 200, response.text)
        rendered = self._rendered(notice)
        response = self._post(notice, line=BRACE_LINE)
        self.assertEqual(response.status_code, 422, response.text)
        self.assertEqual(self._stored(notice), LINE)
        self.assertEqual(self._rendered(notice), rendered)

    def test_expiry_after_real_render_wait_rolls_back_success_or_refusal(self):
        for pending_line in ("Use the Cadwell Commons entrance.", BRACE_LINE):
            with self.subTest(line=pending_line):
                notice = self._drafted()
                self._login()
                response = self._post(notice, line=LINE)
                self.assertEqual(response.status_code, 200, response.text)
                rendered = self._rendered(notice)
                with self._relation_block("spine.notice_templates") as blocker:
                    expiry = int(time.time())+5
                    job = self._start(notice, self._token(expiry), pending_line)
                    pid = self._blocked(job, blocker, "spine.notice_templates")
                    query = self.observer.execute(
                        "SELECT query FROM pg_stat_activity WHERE pid=%s", (pid,)).fetchone()[0]
                    self.assertIn("LEFT JOIN spine.notice_templates", query)
                    # The earlier UPDATE is still private while render waits.
                    self.assertEqual(self._stored(notice), LINE)
                    self._expire(expiry)
                response = job.result()
                self.assertEqual(response.status_code, 401, response.text)
                self.assertEqual(self._stored(notice), LINE)
                self.assertEqual(self._rendered(notice), rendered)

    def test_actual_signed_store_refusal_and_expired_cookie_precedence(self):
        notice = self._drafted()
        self._login()
        self.assertEqual(self._post(notice, line=LINE).status_code, 200)
        with tenant_transaction(self.admin, tenant_id=TENANT):
            fence.enter_security_admission(self.admin, tenant_id=TENANT)
            record_approval(self.admin, tenant_id=TENANT, notice_id=notice,
                            approver_ref=SEAT, reason="The fictional outage affects Cadwell Commons.")
        response = self._post(notice, line="Use another entrance.")
        self.assertEqual(response.status_code, 409, response.text)
        self.assertIn("what a named human signed", response.json()["detail"])
        self.assertEqual(self._stored(notice), LINE)
        with self._relation_block("spine.notices") as blocker:
            expiry = int(time.time())+5
            job = self._start(notice, self._token(expiry), "Use another entrance.")
            self._blocked(job, blocker, "spine.notices")
            self._expire(expiry)
        response = job.result()
        self.assertEqual(response.status_code, 401, response.text)
        self.assertEqual(self._stored(notice), LINE)

    def test_deferred_fixture_refusal_prevents_success_response_and_commit(self):
        notice = self._drafted()
        self._login()
        response = self._post(notice, line=LINE)
        self.assertEqual(response.status_code, 200, response.text)
        rendered = self._rendered(notice)
        response = self._post(notice, line="Fixture commit refusal.")
        self.assertEqual(response.status_code, 409, response.text)
        self.assertEqual(response.json()["detail"], "Fictional instruction commit refusal")
        self.assertEqual(self._stored(notice), LINE)
        self.assertEqual(self._rendered(notice), rendered)

    def test_real_tenant_guard_failure_is_not_an_instruction_refusal(self):
        # Classification injection only: corrupt LOCAL context at the renderer
        # boundary, then let the unchanged actual renderer/guard diagnose it.
        notice = self._drafted()
        self._login()
        response = self._post(notice, line=LINE)
        self.assertEqual(response.status_code, 200, response.text)
        before = self._rendered(notice)
        replacement = "Use the Cadwell Commons entrance."
        actual_render = console_api.render_body
        self.assertIs(actual_render, render_body)
        self.assertIs(console_api.TenantContextError, tenancy.TenantContextError)
        self.assertIs(actual_render.__globals__["assert_session_tenant"],
                      tenancy.assert_session_tenant)
        observed = {}

        def corrupt_context_then_render(conn, *, tenant_id, notice_id):
            with conn.cursor() as cur:
                tenancy.assert_tenant_transaction(cur, tenant_id)
            observed["line_inside_writer"] = conn.execute(
                "SELECT instruction FROM spine.notices WHERE tenant_id=%s AND notice_id=%s",
                (tenant_id, notice_id)).fetchone()[0]
            # A valid UUID for another fictional campus avoids a DB exception:
            # this must exercise the typed guard, independently of cause rules.
            conn.execute("SELECT set_config('app.tenant_id',%s,true)",
                         ("00000000-0000-4000-8000-000000000002",))
            try:
                return actual_render(conn, tenant_id=tenant_id, notice_id=notice_id)
            except tenancy.TenantContextError as error:
                observed["guard_error"] = error
                raise

        with patch.object(console_api, "render_body", corrupt_context_then_render):
            with self.assertRaises(tenancy.TenantContextError) as captured:
                self._post(notice, line=replacement)
        self.assertEqual(observed["line_inside_writer"], replacement)
        self.assertIs(type(captured.exception), tenancy.TenantContextError)
        self.assertIs(captured.exception, observed["guard_error"])
        self.assertIsNone(captured.exception.__cause__)
        self.assertEqual(self._stored(notice), LINE)
        self.assertEqual(self._rendered(notice), before)
        # Same real cookie remains valid after the failed request; neither
        # disabling identity nor leaving broken outer context explains failure.
        recovered = self._post(notice, line=replacement)
        self.assertEqual(recovered.status_code, 200, recovered.text)
        self.assertEqual(recovered.json()["typed_by"], SEAT)
        self.assertEqual(self._stored(notice), replacement)

    def test_real_sql_error_direct_cause_is_not_an_instruction_refusal(self):
        # Actual PostgreSQL fault, EXPLICITLY fixture-authored ValueError
        # wrapper. This is not a claim that canonical render_body wraps it.
        notice = self._drafted()
        self._login()
        response = self._post(notice, line=LINE)
        self.assertEqual(response.status_code, 200, response.text)
        before = self._rendered(notice)
        replacement = "Use the Cadwell Commons entrance."
        observed = {}

        def real_sql_fault_with_fixture_wrapper(conn, *, tenant_id, notice_id):
            with conn.cursor() as cur:
                tenancy.assert_tenant_transaction(cur, tenant_id)
            observed["line_inside_writer"] = conn.execute(
                "SELECT instruction FROM spine.notices WHERE tenant_id=%s AND notice_id=%s",
                (tenant_id, notice_id)).fetchone()[0]
            try:
                conn.execute("SELECT 1 / 0")
            except psycopg.Error as error:
                observed["database_error"] = error
                wrapper = ValueError("Fictional renderer dependency wrapper.")
                observed["wrapper"] = wrapper
                raise wrapper from error
            raise AssertionError("The real PostgreSQL division fault did not occur.")

        with patch.object(console_api, "render_body", real_sql_fault_with_fixture_wrapper):
            with self.assertRaises(ValueError) as captured:
                self._post(notice, line=replacement)
        self.assertEqual(observed["line_inside_writer"], replacement)
        self.assertIs(type(captured.exception), ValueError)
        self.assertIs(captured.exception, observed["wrapper"])
        self.assertIs(captured.exception.__cause__, observed["database_error"])
        self.assertIsInstance(captured.exception.__cause__, psycopg.errors.DivisionByZero)
        self.assertEqual(captured.exception.__cause__.sqlstate, "22012")
        self.assertEqual(self._stored(notice), LINE)
        self.assertEqual(self._rendered(notice), before)
        recovered = self._post(notice, line=replacement)
        self.assertEqual(recovered.status_code, 200, recovered.text)
        self.assertEqual(recovered.json()["typed_by"], SEAT)
        self.assertEqual(self._stored(notice), replacement)
