"""Known-ID recovery through the ordinary operator API."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import replace
import json
import os
import subprocess
import sys
import threading
import time
from unittest import TestCase
from unittest.mock import create_autospec, patch
from uuid import UUID, uuid4

import psycopg
from fastapi.testclient import TestClient
from psycopg.conninfo import make_conninfo

from packages.spine.api import operator_commands as api_operator_commands, session as api_session
from packages.spine.api.app import app
from packages.spine.api.session import SESSION_COOKIE, WitnessedOperator, require_operator
from packages.spine.tests import db_util
from packages.spine.triage.operator_commands import Outcome, expire


def command_identifier(at=None):
    milliseconds = time.time_ns() // 1_000_000 if at is None else int(at.timestamp() * 1000)
    entropy = uuid4().int & ((1 << 74) - 1)
    return str(UUID(int=(milliseconds << 80) | (7 << 76) | (2 << 62)
                    | (entropy >> 62 << 64) | (entropy & ((1 << 62) - 1))))


class OperatorCommandHTTP(TestCase):
    def test_database_unavailability_leaves_the_outcome_unknown(self):
        operator = WitnessedOperator(
            operator_id=str(uuid4()), handle="example-duty-seat",
            display_name="Example duty seat", tenant_id=str(uuid4()),
            campus="Example College",
        )
        command_id = command_identifier()
        with patch.dict(app.dependency_overrides, {require_operator: lambda: operator}):
            with patch.dict(os.environ, {"SPINE_DATABASE_URL": "dbname=example-test",
                                        "SPINE_TENANT_ID": operator.tenant_id}), \
                    patch("psycopg.connect", side_effect=psycopg.OperationalError):
                with TestClient(app) as client:
                    post = client.post("/api/console/commands/not-campus", json={
                        "command_id": command_id,
                        "card_id": str(uuid4()),
                        "reason": "The building is on the other campus.",
                    })
                    read = client.get(f"/api/console/commands/{command_id}")
        for response in (post, read):
            with self.subTest(response=response.request.method):
                self.assertEqual(response.status_code, 503)
                self.assertEqual(response.json(), {"state": "unknown"})
                self.assertEqual(response.headers.get("Cache-Control"), "no-store")


    def test_public_payloads_keep_the_six_current_writer_contracts(self):
        operator = WitnessedOperator(
            operator_id=str(uuid4()), handle="example-duty-seat",
            display_name="Example duty seat", tenant_id=str(uuid4()), campus="Example College",
        )
        card, target = str(uuid4()), str(uuid4())
        expected = {
            "handoff-confirm": {"card_id": card},
            "ratify": {"card_id": card, "issue_class": "building-power", "entity_ref": "example-east-classroom",
                       "urgency": "routine", "safety_adjacent": False},
            "not-campus": {"card_id": card},
            "stale-resolve": {"task_id": target},
            "audience-discharge": {"card_id": card, "audience_idx": 0},
            "notice-resolve": {"notice_id": target},
        }

        @contextmanager
        def connection():
            yield object()

        def store(conn, *, command_id, operation, write, **_):
            write(operator.handle)
            return Outcome(command_id, operation, "committed")

        with patch.dict(app.dependency_overrides, {require_operator: lambda: operator}), \
                patch.object(api_operator_commands, "_conn", connection), \
                patch.object(api_operator_commands.operator_commands, "submit", side_effect=store), \
                TestClient(app) as client:
            for name, expected_fields in expected.items():
                with self.subTest(operation=name):
                    specification = api_operator_commands._OPERATIONS[name]
                    writer = create_autospec(specification.writer)
                    reason = "The example campus confirmed the report."
                    payload = {"command_id": command_identifier(), "card_id": card,
                               "reason": reason, **expected_fields}
                    with patch.dict(api_operator_commands._OPERATIONS,
                                    {name: replace(specification, writer=writer)}):
                        response = client.post(f"/api/console/commands/{name}", json=payload)
                    self.assertEqual(response.status_code, 200, response.text)
                    args, kwargs = writer.call_args
                    self.assertEqual(len(args), 1)
                    self.assertEqual(kwargs, {"actor_ref": operator.handle, "tenant_id": operator.tenant_id,
                                              "reason": reason, **expected_fields})


class OperatorCommandDatabase(TestCase):
    """The real writers, the real seats, and the application database role."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = cls.enterClassContext(psycopg.connect(db_util.DSN, autocommit=True))
        cls.tenant = str(uuid4())
        cls.sign_in_name = "example-roster-seat"
        cls.password = "example-test-password"
        cls.enterClassContext(patch.dict(os.environ, {
            "SPINE_DATABASE_URL": make_conninfo(db_util.DSN, options="-c role=spine_app"),
            "SPINE_TENANT_ID": cls.tenant,
            "SPINE_SESSION_SECRET": "example-operator-command-fixture",
        }))
        cls.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'example-command-campus', 'Example College', true)", (cls.tenant,),
        )
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (cls.tenant,))
        cls.seat = cls._make_seat(cls.sign_in_name)
        cls.colleague = cls._make_seat("example-second-seat")

        # Timings here are fictional test data, never a preselected policy.
        cls.past_from = cls.owner.execute(
            "SELECT date_trunc('seconds', clock_timestamp()) - interval '3 hours'"
        ).fetchone()[0]
        with cls.owner.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operator_command_windows "
                "(tenant_id, issue_from, issue_until, replay_until, policy_ref) "
                "VALUES (%s, %s, %s + interval '30 minutes', %s + interval '1 hour', "
                "'example-test-only-expired-window') RETURNING issue_until, replay_until",
                (cls.tenant, cls.past_from, cls.past_from, cls.past_from),
            )
            previous_end, cls.past_deadline = cur.fetchone()
            cur.execute(
                "INSERT INTO spine.operator_command_windows "
                "(tenant_id, issue_from, issue_until, replay_until, previous_issue_until, policy_ref) "
                "VALUES (%s, clock_timestamp() - interval '2 minutes', "
                "clock_timestamp() + interval '10 minutes', clock_timestamp() + interval '15 minutes', "
                "%s, 'example-test-only-active-window')",
                (cls.tenant, previous_end),
            )

    @classmethod
    def _make_seat(cls, handle):
        return cls.owner.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
            "VALUES (%s, %s, 'Example duty seat', crypt(%s, gen_salt('bf'))) "
            "RETURNING operator_id", (cls.tenant, handle, cls.password),
        ).fetchone()[0]

    def setUp(self):
        self.client = self.enterContext(TestClient(app))
        self.sign_in(self.client, self.sign_in_name)

    def sign_in(self, client, handle):
        response = client.post("/api/console/session/login", json={
            "handle": handle, "password": self.password,
        })
        self.assertEqual(response.status_code, 200, response.text)

    def prepare(self, operation, *, audience_idx=0):
        overlay = "contact_attempted" if operation == "handoff-confirm" else "none"
        card = str(self.owner.execute(
            "INSERT INTO spine.cards (tenant_id, base, overlay, stale_pending) "
            "VALUES (%s, 'triaged', %s, %s) RETURNING card_id",
            (self.tenant, overlay, operation == "stale-resolve"),
        ).fetchone()[0])
        extra = {}
        reason = {"reason": "The light is working again in the east classroom."}
        if operation == "handoff-confirm":
            suffix = f"cards/{card}/handoff-confirmed"
        elif operation == "ratify":
            suffix = f"cards/{card}/ratify"
            reason.update(issue_class="building-power", entity_ref="example-east-classroom",
                          urgency="routine", safety_adjacent=False)
        elif operation == "not-campus":
            suffix = f"cards/{card}/not-campus"
        elif operation == "stale-resolve":
            task = self.owner.execute(
                "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                "VALUES (%s, %s, 'waiting_card') RETURNING task_id", (self.tenant, card),
            ).fetchone()[0]
            suffix = f"stale/{task}/resolve"
            extra["task_id"] = str(task)
        else:
            self.owner.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, %s)", (self.tenant, card, audience_idx),
            )
            if operation == "audience-discharge":
                suffix = f"cards/{card}/audiences/{audience_idx}/discharge"
                extra["audience_idx"] = audience_idx
            else:
                approval = self.owner.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, reason, "
                    "rendering_hash, artifact) VALUES (%s, %s, %s, %s, %s, '{}') "
                    "RETURNING approval_id",
                    (self.tenant, card, self.sign_in_name, reason["reason"], b"\x00"),
                ).fetchone()[0]
                notice = self.owner.execute(
                    "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                    "owner_ref, approval_id, expiry) VALUES (%s, %s, %s, 'notice_active', "
                    "'example-facilities', %s, clock_timestamp() + interval '1 hour') "
                    "RETURNING notice_id", (self.tenant, card, audience_idx, approval),
                ).fetchone()[0]
                suffix = f"notices/{notice}/resolve"
                extra["notice_id"] = str(notice)
        return {**reason, "card_id": card, "command_id": command_identifier(), **extra}, suffix, reason

    def submit(self, operation, body, *, client=None):
        return (client or self.client).post(f"/api/console/commands/{operation}", json=body)

    def recover(self, body, *, client=None):
        return (client or self.client).get(f"/api/console/commands/{body['command_id']}")

    def effects(self, operation, body):
        card = body["card_id"]
        if operation == "handoff-confirm":
            return self.owner.execute(
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'redirect.handoff_confirmed'",
                (self.tenant, card),
            ).fetchone()[0]
        if operation == "ratify":
            return self.owner.execute(
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                "AND literal IN ('claim.ratified', 'claim.reratified')", (self.tenant, card),
            ).fetchone()[0]
        if operation == "not-campus":
            return self.owner.execute(
                "SELECT count(*) FROM spine.cards WHERE tenant_id = %s AND card_id = %s "
                "AND base = 'closed_not_campus'", (self.tenant, card),
            ).fetchone()[0]
        if operation == "stale-resolve":
            return self.owner.execute(
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s "
                "AND resolved_by IS NOT NULL", (self.tenant, card),
            ).fetchone()[0]
        if operation == "audience-discharge":
            return self.owner.execute(
                "SELECT count(*) FROM spine.audiences WHERE tenant_id = %s AND card_id = %s "
                "AND status = 'discharged'", (self.tenant, card),
            ).fetchone()[0]
        return self.owner.execute(
            "SELECT count(*) FROM spine.notices WHERE tenant_id = %s AND card_id = %s "
            "AND state = 'notice_resolved'", (self.tenant, card),
        ).fetchone()[0]

    def test_all_six_current_writers_and_direct_routes(self):
        with psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True) as role:
            self.assertEqual(role.execute("SELECT current_user").fetchone()[0], "spine_app")
        for operation in ("handoff-confirm", "ratify", "not-campus", "stale-resolve",
                          "audience-discharge", "notice-resolve"):
            with self.subTest(operation=operation):
                body, _, _ = self.prepare(operation)
                receipt = {"command_id": body["command_id"], "operation": operation,
                           "state": "committed"}
                response = self.submit(operation, body)
                self.assertEqual((response.status_code, response.json()), (200, receipt))
                self.assertEqual(self.effects(operation, body), 1)
                reply = self.submit(operation, body)
                self.assertEqual((reply.status_code, reply.json()), (200, receipt))
                self.assertEqual(self.recover(body).json(), receipt)
                self.assertEqual(self.effects(operation, body), 1)

                direct, path, payload = self.prepare(operation)
                result = self.client.post(f"/api/console/{path}", json=payload)
                self.assertEqual(result.status_code, 200, result.text)
                self.assertEqual(self.effects(operation, direct), 1)

    def test_new_id_can_record_a_second_act_and_a_prior_id_binds_its_request(self):
        operation = "audience-discharge"
        body, _, _ = self.prepare(operation)
        self.assertEqual(self.submit(operation, body).status_code, 200)
        second = {**body, "command_id": command_identifier(), "audience_idx": 1}
        self.owner.execute(
            "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) VALUES (%s, %s, 1)",
            (self.tenant, body["card_id"]),
        )
        different = self.submit(operation, {**body, "reason": "Another ordinary explanation."})
        self.assertEqual((different.status_code, different.json()), (409, {"state": "conflict"}))
        self.assertEqual(self.submit(operation, second).status_code, 200)
        self.assertEqual(self.effects(operation, body), 2)

    def test_already_answered_card_has_one_effect_and_a_recoverable_refusal(self):
        operation = "handoff-confirm"
        body, _, _ = self.prepare(operation)
        self.assertEqual(self.submit(operation, body).status_code, 200)
        next_press = {**body, "command_id": command_identifier()}
        refusal = self.submit(operation, next_press)
        self.assertEqual((refusal.status_code, refusal.json()["state"]), (409, "refused"))
        known = self.recover(next_press)
        self.assertEqual((known.status_code, known.json()), (200, refusal.json()))
        self.assertEqual(self.submit(operation, next_press).json(), refusal.json())
        self.assertEqual(self.effects(operation, body), 1)

    def test_current_owner_and_completed_card_remain_the_recovery_boundary(self):
        body, _, _ = self.prepare("not-campus")
        self.assertEqual(self.submit("not-campus", body).status_code, 200)
        self.assertEqual(self.recover(body).status_code, 200)
        colleague = self.enterContext(TestClient(app))
        self.sign_in(colleague, "example-second-seat")
        self.assertEqual(self.recover(body, client=colleague).status_code, 404)
        self.owner.execute("UPDATE spine.operators SET active = false WHERE operator_id = %s",
                           (self.seat,))
        try:
            self.assertEqual(self.recover(body).status_code, 401)
        finally:
            self.owner.execute("UPDATE spine.operators SET active = true WHERE operator_id = %s",
                               (self.seat,))

    def test_expired_id_stays_unavailable_after_worker_erases_association(self):
        body, _, _ = self.prepare("ratify")
        identifier = command_identifier(self.past_from)
        stale = {**body, "command_id": identifier}
        self.owner.execute(
            "INSERT INTO spine.operator_commands (tenant_id, command_id, operator_id, card_id, "
            "operation, request_digest, state, expires_at) "
            "VALUES (%s, %s, %s, %s, 'ratify', %s, 'committed', %s)",
            (self.tenant, identifier, self.seat, body["card_id"], b"\0" * 32, self.past_deadline),
        )
        self.assertEqual(self.recover(stale).status_code, 404)
        self.assertEqual(self.submit("ratify", stale).status_code, 404)
        with api_session._conn() as conn:
            self.assertEqual(expire(conn), 1)
        self.assertIsNone(self.owner.execute(
            "SELECT command_id FROM spine.operator_commands WHERE tenant_id = %s AND command_id = %s",
            (self.tenant, identifier),
        ).fetchone())
        self.assertEqual(self.submit("ratify", stale).status_code, 404)
        self.assertEqual(self.effects("ratify", body), 0)
        self.assertEqual(self.submit("ratify", body).status_code, 200)

    def test_two_overlapping_legitimate_submissions_have_one_effect(self):
        operation = "handoff-confirm"
        body, _, _ = self.prepare(operation)
        first_writing, second_arrived, release_first = (threading.Event() for _ in range(3))
        spec = api_operator_commands._OPERATIONS[operation]
        from packages.spine.triage import operator_commands as store
        original_prepare = store._prepare

        def held_writer(conn, **kwargs):
            first_writing.set()
            if not release_first.wait(10):
                raise AssertionError("the overlapping request did not reach the store")
            return spec.writer(conn, **kwargs)

        def prepare(cur, tenant_id, operator_id, identifier):
            if first_writing.is_set():
                second_arrived.set()
            return original_prepare(cur, tenant_id, operator_id, identifier)

        colleague_client = self.enterContext(TestClient(app))
        self.sign_in(colleague_client, self.sign_in_name)
        with patch.dict(api_operator_commands._OPERATIONS, {operation: replace(spec, writer=held_writer)}), \
                patch.object(store, "_prepare", side_effect=prepare), ThreadPoolExecutor(2) as pool:
            first = pool.submit(self.submit, operation, body)
            try:
                self.assertTrue(first_writing.wait(10))
                second = pool.submit(self.submit, operation, body, client=colleague_client)
                self.assertTrue(second_arrived.wait(10))
            finally:
                release_first.set()
            replies = (first.result(timeout=10), second.result(timeout=10))
        self.assertEqual([r.status_code for r in replies], [200, 200])
        self.assertEqual(replies[0].json(), replies[1].json())
        self.assertEqual(self.effects(operation, body), 1)

    def test_commit_acknowledgment_lost_after_real_commit(self):
        operation = "handoff-confirm"
        body, _, _ = self.prepare(operation)

        class LostCommit:
            def __init__(self, conn):
                self.conn = conn
                self.depth = 0

            def __getattr__(self, name):
                return getattr(self.conn, name)

            @contextmanager
            def transaction(self):
                self.depth += 1
                try:
                    with self.conn.transaction():
                        yield
                    if self.depth == 1:
                        raise psycopg.OperationalError()
                finally:
                    self.depth -= 1

        @contextmanager
        def lost_ack_connection():
            with api_session._conn() as conn:
                yield LostCommit(conn)

        with patch.object(api_operator_commands, "_conn", lost_ack_connection):
            response = self.submit(operation, body)
        self.assertEqual((response.status_code, response.json()), (503, {"state": "unknown"}))
        receipt = self.recover(body)
        self.assertEqual(receipt.json()["state"], "committed")
        self.assertEqual(self.submit(operation, body).json(), receipt.json())
        self.assertEqual(self.effects(operation, body), 1)

    def test_recover_after_the_submitting_process_exits_without_a_reply(self):
        operation = "handoff-confirm"
        body, _, _ = self.prepare(operation)
        child = subprocess.run(
            [sys.executable, "-B", "-c", """
import json
import sys
from fastapi.testclient import TestClient
from packages.spine.api.app import app
from packages.spine.api.session import SESSION_COOKIE
data = json.load(sys.stdin)
with TestClient(app) as client:
    client.cookies.set(SESSION_COOKIE, data["session"])
    response = client.post("/api/console/commands/handoff-confirm", json=data["request"])
    sys.exit(0 if response.status_code == 200 else 1)
"""],
            input=json.dumps({"request": body, "session": self.client.cookies.get(SESSION_COOKIE)}),
            text=True, capture_output=True, timeout=20,
        )
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertEqual(child.stdout, "")
        receipt = self.recover(body)
        self.assertEqual(receipt.json()["state"], "committed")
        self.assertEqual(self.submit(operation, body).json(), receipt.json())
        self.assertEqual(self.effects(operation, body), 1)
