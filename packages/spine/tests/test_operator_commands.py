"""Transactional command IDs and finite known outcomes for the six triage acts.

Witnesses issue #619 and delegated decisions DD-051, DD-052, DD-053:
  - DD-051: route-table census proving ONLY the six declared triage POST routes
    read `X-Command-Id`; `/api/console/send-posture/freeze` and every other
    route ignore the header byte-for-byte; without the header all six answer
    byte-for-byte as on M32.
  - DD-052: atomic single-transaction commit of domain effect + command outcome,
    byte-for-byte replay of committed 200 and writer 409 (even after the act
    becomes lawful), and zero storage for 401, 422, flat 404, 5xx, commit
    abort, and house-fault tenancy-context 409.
  - DD-053: all four command-id refusals write nothing and answer with routine
    sentences naming nobody and echoing nothing (malformed 422, binding
    conflict 409, past window 409/404 never applied again, concurrent 409).
  - Ruling 312: known-ID lookup enforces current operator, tenant, entitlement,
    bounded retention, worker scrubbing under `spine_app`, and minimal payload.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import json
import os
import subprocess
import sys
import threading
import time
import unittest
from unittest.mock import patch
from uuid import UUID, uuid4

import psycopg
from fastapi.testclient import TestClient
from psycopg.conninfo import make_conninfo
from psycopg.types.json import Jsonb

from packages.spine import worker
from packages.spine.api import (
    console_api,
    operator_commands as api_operator_commands,
    session as api_session,
)
from packages.spine.api.app import app
from packages.spine.api.operator_commands import (
    COMMAND_ID_HEADER,
    REFUSAL_BINDING_CONFLICT,
    REFUSAL_CONCURRENT,
    REFUSAL_MALFORMED_ID,
    REFUSAL_UNAVAILABLE,
    REFUSAL_WINDOW_UNAVAILABLE,
    read_command_id,
)
from packages.spine.api.session import SESSION_COOKIE, WitnessedOperator, require_operator
from packages.spine.route.apply import route_card
from packages.spine.route.resolve import RoutingException
from packages.spine.store.fold import fold_staging
from packages.spine.tests import db_util
from packages.spine.tests.test_console_route_guard import (
    _resolved, unclassifiable_console_shapes,
)
from packages.spine.triage import operator_commands as store


DECLARED_SIX_ROUTES = {
    "POST /api/console/cards/{card_id}/handoff-confirmed",
    "POST /api/console/cards/{card_id}/ratify",
    "POST /api/console/cards/{card_id}/not-campus",
    "POST /api/console/stale/{task_id}/resolve",
    "POST /api/console/cards/{card_id}/audiences/{audience_idx}/discharge",
    "POST /api/console/notices/{notice_id}/resolve",
}


def command_identifier(at=None, *, conn=None) -> str:
    if at is None and conn is not None:
        at = conn.execute("SELECT clock_timestamp()").fetchone()[0]
    milliseconds = (
        time.time_ns() // 1_000_000 if at is None else int(at.timestamp() * 1000)
    )
    entropy = uuid4().int & ((1 << 74) - 1)
    return str(UUID(
        int=(milliseconds << 80)
        | (7 << 76)
        | (2 << 62)
        | ((entropy >> 62) << 64)
        | (entropy & ((1 << 62) - 1))
    ))


def _reads_command_id(dependant) -> bool:
    """True iff `read_command_id` or `X-Command-Id` header sits anywhere in
    this route's resolved FastAPI dependant tree."""
    if dependant is None:
        return False
    target = COMMAND_ID_HEADER.lower()
    stack, seen = [dependant], set()
    while stack:
        dep = stack.pop()
        if id(dep) in seen:
            continue
        seen.add(id(dep))
        if dep.call is read_command_id:
            return True
        for param in getattr(dep, "header_params", ()) or ():
            alias = getattr(param, "alias", None) or getattr(param, "name", "")
            if str(alias).lower() == target:
                return True
        stack.extend(getattr(dep, "dependencies", ()) or ())
    return False


def _routes_reading_command_id() -> set[str]:
    rows, _unknown = _resolved()
    unclassifiable = unclassifiable_console_shapes()
    if unclassifiable:
        raise AssertionError(f"unclassifiable console routes in app: {unclassifiable}")
    return {key for key, dep, _shape in rows if _reads_command_id(dep)}


class OperatorCommandRouteCensus(unittest.TestCase):
    """DD-051: semantic census over the resolved FastAPI route table (no DB)."""

    def test_exact_six_triage_routes_read_command_id_header(self):
        rows, _unknown = _resolved()
        self.assertEqual(unclassifiable_console_shapes(), [])
        all_keys = {key for key, _dep, _shape in rows}
        self.assertGreater(len(all_keys), 30, "route walk reached too few routes")
        self.assertIn("POST /api/console/send-posture/freeze", all_keys)
        self.assertIn("GET /api/console/commands/{command_id}", all_keys)
        reading = _routes_reading_command_id()
        self.assertEqual(
            reading,
            DECLARED_SIX_ROUTES,
            "DD-051 violated: ONLY the six declared triage POST routes may "
            f"read {COMMAND_ID_HEADER}. Found: {sorted(reading)}",
        )
        self.assertNotIn("POST /api/console/send-posture/freeze", reading)
        self.assertNotIn("GET /api/console/commands/{command_id}", reading)

    def test_census_catches_planted_seventh_route_reading_header(self):
        from fastapi import Depends

        planted = "/api/console/planted-command-id-probe"

        def _probe(cmd=Depends(read_command_id)) -> dict:
            return {"ok": bool(cmd)}

        app.add_api_route(planted, _probe, methods=["POST"])
        try:
            reading = _routes_reading_command_id()
            self.assertEqual(reading - DECLARED_SIX_ROUTES, {f"POST {planted}"})
        finally:
            app.router.routes[:] = [
                r for r in app.router.routes if getattr(r, "path", None) != planted
            ]
        self.assertEqual(_routes_reading_command_id(), DECLARED_SIX_ROUTES)

    def test_database_unavailability_leaves_outcome_unknown(self):
        operator = WitnessedOperator(
            operator_id=str(uuid4()),
            handle="example-duty-seat",
            display_name="Example duty seat",
            tenant_id=str(uuid4()),
            campus="Example College",
        )
        cmd_id = command_identifier()
        with patch.dict(app.dependency_overrides, {require_operator: lambda: operator}), \
                patch.dict(os.environ, {
                    "SPINE_DATABASE_URL": "dbname=example-test",
                    "SPINE_TENANT_ID": operator.tenant_id,
                }), \
                patch("psycopg.connect", side_effect=psycopg.OperationalError):
            with TestClient(app) as client:
                post = client.post(
                    f"/api/console/cards/{uuid4()}/not-campus",
                    json={"reason": "The building is on the other campus."},
                    headers={COMMAND_ID_HEADER: cmd_id},
                )
                read = client.get(f"/api/console/commands/{cmd_id}")
        for response in (post, read):
            with self.subTest(method=response.request.method):
                self.assertEqual(response.status_code, 503)
                self.assertEqual(response.headers.get("Cache-Control"), "no-store")
                self.assertIn("detail", response.json())
                self.assertNotIn(operator.handle, response.text)
                self.assertNotIn(cmd_id, response.text)

    def test_expire_reraises_fatal_world_from_expire_operator_commands(self):
        class _OpenConn:
            closed = False
            broken = False

        for exc in (OSError("io"), psycopg.InterfaceError("if")):
            with (
                self.subTest(exc=type(exc).__name__),
                patch.object(worker.ride_back, "housekeep", return_value={}),
                patch.object(worker, "expire_operator_commands", side_effect=exc),
                patch.object(worker, "expire_due_notices", return_value=[]),
            ):
                with self.assertRaises(type(exc)):
                    worker._expire(_OpenConn(), tenant_id=str(uuid4()))

    def test_shield_seats_refused_403_with_command_id_and_command_lookup(self):
        """Ruling 140 + DD-051/052: shield_officer and shield_backup are
        refused HTTP 403 `shield_seat` pre-validation on both triage POST with
        `X-Command-Id` (valid or malformed) and `GET /api/console/commands/{id}`
        (valid or malformed), with zero DB writes or stored commands."""
        from packages.spine import roles as spine_roles

        tenant_id = str(uuid4())
        valid_cmd = command_identifier()
        writes: list[str] = []

        class _ShieldCur:
            def __init__(self, is_shield: bool):
                self._is_shield = is_shield
                self._row = None

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql, params=None):
                compact = " ".join(str(sql).split())
                if compact.upper().startswith(("INSERT ", "UPDATE ", "DELETE ")):
                    writes.append(compact)
                    raise AssertionError(f"shield seat caused write: {compact}")
                if "SELECT spine.current_tenant()" in compact:
                    self._row = (tenant_id,)
                elif "FROM spine.operator_roles" in compact:
                    self._row = (self._is_shield,)
                else:
                    raise AssertionError(f"unexpected operational query: {compact}")

            def fetchone(self):
                return self._row

        class _ShieldConn:
            def __init__(self, is_shield: bool):
                self._is_shield = is_shield

            def cursor(self):
                return _ShieldCur(self._is_shield)

        @contextmanager
        def shield_conn():
            yield _ShieldConn(True)

        @contextmanager
        def forbidden_op_conn():
            raise AssertionError("handler _conn must not open for refused shield seat")
            yield  # pragma: no cover

        for handle in ("shield-officer", "shield-backup"):
            op = WitnessedOperator(
                operator_id=str(uuid4()),
                handle=handle,
                display_name=f"Fictional {handle}",
                tenant_id=tenant_id,
                campus="Example College",
            )
            with (
                patch.dict(app.dependency_overrides, {require_operator: lambda _op=op: _op}),
                patch.dict(os.environ, {"SPINE_TENANT_ID": tenant_id}),
                patch.object(console_api, "_shield_conn", shield_conn),
                patch.object(console_api, "_conn", forbidden_op_conn),
                patch.object(api_operator_commands, "_conn", forbidden_op_conn),
            ):
                with TestClient(app) as client:
                    for cmd_val in (valid_cmd, "not-a-valid-uuidv7"):
                        with self.subTest(seat=handle, cmd=cmd_val):
                            r_post = client.post(
                                f"/api/console/cards/{uuid4()}/not-campus",
                                json={"reason": "Fictional disposition."},
                                headers={COMMAND_ID_HEADER: cmd_val},
                            )
                            r_get = client.get(f"/api/console/commands/{cmd_val}")
                            for r in (r_post, r_get):
                                self.assertEqual(r.status_code, 403, r.text)
                                self.assertEqual(
                                    r.json(),
                                    {
                                        "detail": {
                                            "code": "shield_seat",
                                            "message": spine_roles.SHIELD_SEAT_MESSAGE,
                                        }
                                    },
                                )
        self.assertEqual(writes, [])

    def test_command_shield_and_handler_hops_preserve_503_409_and_dd051_parity(self):
        """DD-051/052/053 + Ruling 140: transient DB outages and tenancy
        mismatches on BOTH the pre-validation `_shield_conn` hop AND the
        post-validation `_conn` hop return 503 REFUSAL_UNKNOWN / 409
        REFUSAL_TENANCY_CONTEXT with `Cache-Control: no-store`, while POST
        without `X-Command-Id` keeps its pre-existing exception behavior."""
        from packages.spine.tenancy import TenancyContextError

        tenant_id = str(uuid4())
        foreign_tenant = str(uuid4())
        op = WitnessedOperator(
            operator_id=str(uuid4()),
            handle="dean-rivera",
            display_name="Fictional Dean Rivera",
            tenant_id=tenant_id,
            campus="Example College",
        )
        cmd_id = command_identifier()

        class _HopCur:
            def __init__(self, *, session_tenant=tenant_id, exc=None):
                self._session_tenant = session_tenant
                self._exc = exc
                self._row = None

            def __enter__(self):
                return self

            def __exit__(self, *_exc):
                return False

            def execute(self, sql, params=None):
                s = " ".join(str(sql).split())
                if "SELECT spine.current_tenant()" in s:
                    if self._exc is not None:
                        raise self._exc
                    self._row = (self._session_tenant,)
                elif "FROM spine.operator_roles" in s:
                    self._row = (False,)
                else:
                    self._row = None

            def fetchone(self):
                return self._row

        class _HopConn:
            def __init__(self, *, session_tenant=tenant_id, exc=None):
                self._session_tenant = session_tenant
                self._exc = exc

            def cursor(self):
                return _HopCur(session_tenant=self._session_tenant, exc=self._exc)

        @contextmanager
        def ok_conn():
            yield _HopConn()

        for hop in ("shield_hop", "handler_hop"):
            for mode, expected_status, expected_detail, fail_conn_kwargs in (
                (
                    "transient",
                    503,
                    api_operator_commands.REFUSAL_UNKNOWN,
                    {"exc": psycopg.OperationalError("dropped")},
                ),
                (
                    "mismatch",
                    409,
                    api_operator_commands.REFUSAL_TENANCY_CONTEXT,
                    {"session_tenant": foreign_tenant},
                ),
            ):
                with self.subTest(hop=hop, mode=mode):
                    @contextmanager
                    def bad_conn(_kw=fail_conn_kwargs):
                        yield _HopConn(**_kw)

                    shield_fn = bad_conn if hop == "shield_hop" else ok_conn
                    op_fn = ok_conn if hop == "shield_hop" else bad_conn
                    with (
                        patch.dict(app.dependency_overrides, {require_operator: lambda: op}),
                        patch.dict(os.environ, {"SPINE_TENANT_ID": tenant_id}),
                        patch.object(console_api, "_shield_conn", shield_fn),
                        patch.object(console_api, "_conn", op_fn),
                        patch.object(api_operator_commands, "_conn", op_fn),
                    ):
                        with TestClient(app, raise_server_exceptions=False) as client:
                            r_post = client.post(
                                f"/api/console/cards/{uuid4()}/not-campus",
                                json={"reason": "Fictional building."},
                                headers={COMMAND_ID_HEADER: cmd_id},
                            )
                            r_get = client.get(f"/api/console/commands/{cmd_id}")
                    for r in (r_post, r_get):
                        self.assertEqual(r.status_code, expected_status, r.text)
                        self.assertEqual(r.json(), {"detail": expected_detail})
                        self.assertEqual(r.headers.get("Cache-Control"), "no-store")
                        self.assertNotIn(foreign_tenant, r.text)

        # DD-051 parity: without X-Command-Id, pre-validation shield failure
        # re-raises TenancyContextError / psycopg.Error rather than translating.
        @contextmanager
        def _connect_down():
            raise psycopg.OperationalError("down")
            yield  # pragma: no cover

        @contextmanager
        def _tenant_mismatch():
            yield _HopConn(session_tenant=foreign_tenant)

        @contextmanager
        def _query_down():
            yield _HopConn(exc=psycopg.OperationalError("down"))

        for label, exc_cls, shield_factory in (
            ("mismatch", TenancyContextError, _tenant_mismatch),
            ("query_down", TenancyContextError, _query_down),
            ("connect_down", psycopg.OperationalError, _connect_down),
        ):
            with (
                self.subTest(without_header=label),
                patch.dict(app.dependency_overrides, {require_operator: lambda: op}),
                patch.dict(os.environ, {"SPINE_TENANT_ID": tenant_id}),
                patch.object(console_api, "_shield_conn", shield_factory),
            ):
                with TestClient(app, raise_server_exceptions=True) as client:
                    with self.assertRaises(exc_cls):
                        client.post(
                            f"/api/console/cards/{uuid4()}/not-campus",
                            json={"reason": "Fictional building."},
                        )


class OperatorCommandDatabase(unittest.TestCase):
    """Real writers, real seats, real FORCE-RLS, and `spine_app` role."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.owner = cls.enterClassContext(psycopg.connect(db_util.DSN, autocommit=True))
        cls.tenant = str(uuid4())
        cls.other_tenant = str(uuid4())
        cls.sign_in_name = "example-roster-seat"
        cls.colleague_name = "example-second-seat"
        cls.dean_name = "dean-rivera"
        cls.password = "example-test-password"
        cls.enterClassContext(patch.dict(os.environ, {
            "SPINE_DATABASE_URL": make_conninfo(db_util.DSN, options="-c role=spine_app"),
            "SPINE_TENANT_ID": cls.tenant,
            "SPINE_SESSION_SECRET": "example-operator-command-fixture",
        }))
        cls.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'example-command-campus', 'Example College', true)",
            (cls.tenant,),
        )
        cls.owner.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'example-other-campus', 'Other College', true)",
            (cls.other_tenant,),
        )
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (cls.tenant,))
        cls.seat = cls._make_seat(cls.tenant, cls.sign_in_name)
        cls.colleague = cls._make_seat(cls.tenant, cls.colleague_name)
        cls.dean = cls._make_seat(cls.tenant, cls.dean_name)
        cls.owner.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (cls.other_tenant,),
        )
        cls.other_seat = cls._make_seat(cls.other_tenant, "example-other-seat")
        cls.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (cls.tenant,))

        # Fictional test windows (never a preselected policy).
        cls.past_from = cls.owner.execute(
            "SELECT date_trunc('seconds', clock_timestamp()) - interval '3 hours'"
        ).fetchone()[0]
        cls.replay_only_from = cls.owner.execute(
            "SELECT date_trunc('seconds', clock_timestamp()) - interval '30 minutes'"
        ).fetchone()[0]
        with cls.owner.cursor() as cur:
            # 1) Completely expired window (both issue_until and replay_until past).
            cur.execute(
                "INSERT INTO spine.operator_command_windows "
                "(tenant_id, issue_from, issue_until, replay_until, policy_ref) "
                "VALUES (%s, %s, %s + interval '30 minutes', %s + interval '1 hour', "
                "'example-test-only-expired-window') RETURNING issue_until, replay_until",
                (cls.tenant, cls.past_from, cls.past_from, cls.past_from),
            )
            expired_end, cls.past_deadline = cur.fetchone()
            # 2) Replay-only tail window (issue_until past, replay_until still open).
            cur.execute(
                "INSERT INTO spine.operator_command_windows "
                "(tenant_id, issue_from, issue_until, replay_until, previous_issue_until, policy_ref) "
                "VALUES (%s, %s, %s + interval '10 minutes', clock_timestamp() + interval '20 minutes', "
                "%s, 'example-test-only-replay-tail-window') RETURNING issue_until, replay_until",
                (cls.tenant, cls.replay_only_from, cls.replay_only_from, expired_end),
            )
            replay_tail_end, cls.replay_tail_deadline = cur.fetchone()
            # 3) Currently active window (both issue_until and replay_until open).
            cur.execute(
                "INSERT INTO spine.operator_command_windows "
                "(tenant_id, issue_from, issue_until, replay_until, previous_issue_until, policy_ref) "
                "VALUES (%s, clock_timestamp() - interval '2 minutes', "
                "clock_timestamp() + interval '10 minutes', clock_timestamp() + interval '15 minutes', "
                "%s, 'example-test-only-active-window')",
                (cls.tenant, replay_tail_end),
            )

    @classmethod
    def _make_seat(cls, tenant_id: str, handle: str):
        return cls.owner.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
            "VALUES (%s, %s, 'Example duty seat', crypt(%s, gen_salt('bf'))) "
            "RETURNING operator_id",
            (tenant_id, handle, cls.password),
        ).fetchone()[0]

    def setUp(self):
        self.owner.execute("SELECT set_config('app.tenant_id', %s, false)", (self.tenant,))
        self.client = self.enterContext(TestClient(app))
        self.sign_in(self.client, self.sign_in_name)

    def command_identifier(self, at=None) -> str:
        """Mint a UUIDv7 from PostgreSQL clock_timestamp() to avoid clock drift."""
        return command_identifier(at, conn=self.owner)

    def sign_in(self, client: TestClient, handle: str):
        response = client.post("/api/console/session/login", json={
            "handle": handle, "password": self.password,
        })
        self.assertEqual(response.status_code, 200, response.text)

    def prepare(self, operation: str, *, audience_idx: int = 0, overlay: str | None = None):
        card_overlay = (
            overlay if overlay is not None
            else ("contact_attempted" if operation == "handoff-confirm" else "none")
        )
        card = str(self.owner.execute(
            "INSERT INTO spine.cards (tenant_id, base, overlay, stale_pending) "
            "VALUES (%s, 'triaged', %s, %s) RETURNING card_id",
            (self.tenant, card_overlay, operation == "stale-resolve"),
        ).fetchone()[0])
        payload: dict = {"reason": "The light is working again in the east classroom."}
        meta: dict = {"card_id": card}
        if operation == "handoff-confirm":
            path = f"/api/console/cards/{card}/handoff-confirmed"
        elif operation == "ratify":
            path = f"/api/console/cards/{card}/ratify"
            payload.update(
                issue_class="building-power",
                entity_ref="example-east-classroom",
                urgency="routine",
                safety_adjacent=False,
            )
        elif operation == "not-campus":
            path = f"/api/console/cards/{card}/not-campus"
        elif operation == "stale-resolve":
            task = str(self.owner.execute(
                "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                "VALUES (%s, %s, 'waiting_card') RETURNING task_id",
                (self.tenant, card),
            ).fetchone()[0])
            path = f"/api/console/stale/{task}/resolve"
            meta["task_id"] = task
        else:
            self.owner.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, %s)",
                (self.tenant, card, audience_idx),
            )
            if operation == "audience-discharge":
                path = f"/api/console/cards/{card}/audiences/{audience_idx}/discharge"
                meta["audience_idx"] = audience_idx
            else:
                approval = self.owner.execute(
                    "INSERT INTO spine.approvals (tenant_id, card_id, approver_ref, reason, "
                    "rendering_hash, artifact) VALUES (%s, %s, %s, %s, %s, '{}') "
                    "RETURNING approval_id",
                    (self.tenant, card, self.sign_in_name, payload["reason"], b"\x00"),
                ).fetchone()[0]
                notice = str(self.owner.execute(
                    "INSERT INTO spine.notices (tenant_id, card_id, audience_idx, state, "
                    "owner_ref, approval_id, expiry) VALUES (%s, %s, %s, 'notice_active', "
                    "'example-facilities', %s, clock_timestamp() + interval '1 hour') "
                    "RETURNING notice_id",
                    (self.tenant, card, audience_idx, approval),
                ).fetchone()[0])
                path = f"/api/console/notices/{notice}/resolve"
                meta["notice_id"] = notice
        return path, payload, meta

    def effects(self, operation: str, card_id: str) -> int:
        if operation == "handoff-confirm":
            return self.owner.execute(
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s AND literal = 'redirect.handoff_confirmed'",
                (self.tenant, card_id),
            ).fetchone()[0]
        if operation == "ratify":
            return self.owner.execute(
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                "AND literal IN ('claim.ratified', 'claim.reratified')",
                (self.tenant, card_id),
            ).fetchone()[0]
        if operation == "not-campus":
            return self.owner.execute(
                "SELECT count(*) FROM spine.cards WHERE tenant_id = %s AND card_id = %s "
                "AND base = 'closed_not_campus'",
                (self.tenant, card_id),
            ).fetchone()[0]
        if operation == "stale-resolve":
            return self.owner.execute(
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s "
                "AND resolved_by IS NOT NULL",
                (self.tenant, card_id),
            ).fetchone()[0]
        if operation == "audience-discharge":
            return self.owner.execute(
                "SELECT count(*) FROM spine.audiences WHERE tenant_id = %s AND card_id = %s "
                "AND status = 'discharged'",
                (self.tenant, card_id),
            ).fetchone()[0]
        return self.owner.execute(
            "SELECT count(*) FROM spine.notices WHERE tenant_id = %s AND card_id = %s "
            "AND state = 'notice_resolved'",
            (self.tenant, card_id),
        ).fetchone()[0]

    def stored_command(self, cmd_id: str):
        return self.owner.execute(
            "SELECT operator_id, card_id, operation, state, response_status, "
            "response_body, scrubbed_at "
            "FROM spine.operator_commands WHERE tenant_id = %s AND command_id = %s",
            (self.tenant, cmd_id),
        ).fetchone()

    def test_all_six_triage_routes_with_and_without_command_id(self):
        with psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True) as role:
            self.assertEqual(role.execute("SELECT current_user").fetchone()[0], "spine_app")

        for operation in (
            "handoff-confirm", "ratify", "not-campus",
            "stale-resolve", "audience-discharge", "notice-resolve",
        ):
            with self.subTest(operation=operation):
                # 1) With command ID: applies once, replays byte-for-byte, recovers by ID.
                path, payload, meta = self.prepare(operation)
                cmd_id = self.command_identifier()
                first = self.client.post(
                    path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
                )
                self.assertEqual(first.status_code, 200, first.text)
                self.assertEqual(first.headers.get("Cache-Control"), "no-store")
                self.assertEqual(self.effects(operation, meta["card_id"]), 1)

                replay = self.client.post(
                    path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
                )
                self.assertEqual(replay.status_code, 200)
                self.assertEqual(replay.content, first.content)
                self.assertEqual(self.effects(operation, meta["card_id"]), 1)

                known = self.client.get(f"/api/console/commands/{cmd_id}")
                self.assertEqual(known.status_code, 200, known.text)
                self.assertEqual(known.headers.get("Cache-Control"), "no-store")
                self.assertEqual(known.json(), {
                    "command_id": cmd_id,
                    "card_id": meta["card_id"],
                    "operation": operation,
                    "state": "committed",
                })
                # Ruling 312: lookup never discloses reasons, claims, or other operators.
                self.assertNotIn(payload["reason"], known.text)

                # 2) Without command ID: answers byte-for-byte as on M32, stores nothing.
                before_count = self.owner.execute(
                    "SELECT count(*) FROM spine.operator_commands WHERE tenant_id = %s",
                    (self.tenant,),
                ).fetchone()[0]
                d_path, d_payload, d_meta = self.prepare(operation)
                direct = self.client.post(d_path, json=d_payload)
                self.assertEqual(direct.status_code, 200, direct.text)
                self.assertEqual(self.effects(operation, d_meta["card_id"]), 1)
                after_count = self.owner.execute(
                    "SELECT count(*) FROM spine.operator_commands WHERE tenant_id = %s",
                    (self.tenant,),
                ).fetchone()[0]
                self.assertEqual(after_count, before_count)

    def test_dd051_freeze_and_other_routes_ignore_command_id_header(self):
        before_count = self.owner.execute(
            "SELECT count(*) FROM spine.operator_commands WHERE tenant_id = %s",
            (self.tenant,),
        ).fetchone()[0]
        expired_id = self.command_identifier(self.past_from)
        # DD-051: /api/console/send-posture/freeze FIRST! Even a malformed or
        # expired command-id header MUST NEVER refuse the stop.
        for label, headers in (
            ("no-header", {}),
            ("valid-uuidv7", {COMMAND_ID_HEADER: self.command_identifier()}),
            ("malformed", {COMMAND_ID_HEADER: "not-a-valid-command-id"}),
            ("expired", {COMMAND_ID_HEADER: expired_id}),
        ):
            with self.subTest(case=label):
                stop = self.client.post(
                    "/api/console/send-posture/freeze",
                    json={"reason": f"Stopping sends ({label})."},
                    headers=headers,
                )
                self.assertEqual(stop.status_code, 200, stop.text)
                self.assertTrue(stop.json()["frozen_for_campus"])
                episode = stop.json()["campus_episode"]
                self.assertIsNotNone(episode)
                posture = self.client.get("/api/console/send-posture", headers=headers)
                self.assertEqual(posture.status_code, 200)
                self.assertTrue(posture.json()["frozen_for_campus"])
                lift = self.client.post(
                    "/api/console/send-posture/freeze/lift",
                    json={
                        "reason": f"Lifting test freeze ({label}).",
                        "freeze_episode": episode,
                    },
                    headers=headers,
                )
                self.assertEqual(lift.status_code, 200, lift.text)
                self.assertFalse(lift.json()["frozen_for_campus"])
        after_count = self.owner.execute(
            "SELECT count(*) FROM spine.operator_commands WHERE tenant_id = %s",
            (self.tenant,),
        ).fetchone()[0]
        self.assertEqual(after_count, before_count)

    def test_dd052_writer_409_committed_and_replayed_even_after_act_becomes_lawful(self):
        # Card is `engaged` (not `contact_attempted`), so handoff-confirm refuses 409.
        path, payload, meta = self.prepare("handoff-confirm", overlay="engaged")
        first_id = self.command_identifier()
        refusal = self.client.post(
            path, json=payload, headers={COMMAND_ID_HEADER: first_id},
        )
        self.assertEqual(refusal.status_code, 409, refusal.text)
        self.assertEqual(self.effects("handoff-confirm", meta["card_id"]), 0)

        known = self.client.get(f"/api/console/commands/{first_id}")
        self.assertEqual(known.status_code, 200, known.text)
        self.assertEqual(known.json(), {
            "command_id": first_id,
            "card_id": meta["card_id"],
            "operation": "handoff-confirm",
            "state": "refused",
        })

        # Now move the card to `contact_attempted` so handoff-confirm IS lawful!
        self.owner.execute(
            "UPDATE spine.cards SET overlay = 'contact_attempted' "
            "WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, meta["card_id"]),
        )

        # Repeat with the SAME command ID: MUST replay the original 409 byte-for-byte
        # and NEVER apply the act in the new state she did not see!
        replay = self.client.post(
            path, json=payload, headers={COMMAND_ID_HEADER: first_id},
        )
        self.assertEqual(replay.status_code, 409)
        self.assertEqual(replay.content, refusal.content)
        self.assertEqual(self.effects("handoff-confirm", meta["card_id"]), 0)
        overlay = self.owner.execute(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, meta["card_id"]),
        ).fetchone()[0]
        self.assertEqual(overlay, "contact_attempted")

        # A fresh attempt with a NEW command ID applies lawfully.
        second_id = self.command_identifier()
        ok = self.client.post(
            path, json=payload, headers={COMMAND_ID_HEADER: second_id},
        )
        self.assertEqual(ok.status_code, 200, ok.text)
        self.assertEqual(self.effects("handoff-confirm", meta["card_id"]), 1)

    def test_dd052_nothing_stored_for_401_422_flat_404_abort_and_tenancy_fault_409(self):
        # 1) 401 (no session) -> stored nowhere.
        anon = self.enterContext(TestClient(app))
        id_401 = self.command_identifier()
        r401 = anon.post(
            f"/api/console/cards/{uuid4()}/not-campus",
            json={"reason": "Not ours."},
            headers={COMMAND_ID_HEADER: id_401},
        )
        self.assertEqual(r401.status_code, 401)
        self.assertIsNone(self.stored_command(id_401))

        # 2) 422 (invalid body & whitespace-only discharge reason) -> stored nowhere.
        path_d, _p, meta_d = self.prepare("audience-discharge")
        id_422_body = self.command_identifier()
        r422_body = self.client.post(
            path_d, json={"reason": ""}, headers={COMMAND_ID_HEADER: id_422_body},
        )
        self.assertEqual(r422_body.status_code, 422)
        self.assertIsNone(self.stored_command(id_422_body))

        id_422_ws = self.command_identifier()
        r422_ws = self.client.post(
            path_d, json={"reason": "   "}, headers={COMMAND_ID_HEADER: id_422_ws},
        )
        self.assertEqual(r422_ws.status_code, 422)
        self.assertIsNone(self.stored_command(id_422_ws))

        # 3) Flat 404 (missing card / notice / audience / task) -> stored nowhere.
        for missing_path, body in (
            (f"/api/console/cards/{uuid4()}/handoff-confirmed", {"reason": "Check."}),
            (f"/api/console/cards/{uuid4()}/audiences/0/discharge", {"reason": "Check."}),
            (f"/api/console/notices/{uuid4()}/resolve", {"reason": "Check."}),
            (f"/api/console/stale/{uuid4()}/resolve", {"reason": "Check."}),
        ):
            id_404 = self.command_identifier()
            r404 = self.client.post(
                missing_path, json=body, headers={COMMAND_ID_HEADER: id_404},
            )
            self.assertEqual(r404.status_code, 404, missing_path)
            self.assertIsNone(self.stored_command(id_404))

        # 4) Abort at commit -> stored nowhere, retry with same ID succeeds!
        path_h, payload_h, meta_h = self.prepare("handoff-confirm")
        id_abort = self.command_identifier()

        class AbortBeforeCommit:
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
                            raise psycopg.errors.SerializationFailure("simulated commit abort")
                finally:
                    self.depth -= 1

        real_conn = console_api._conn

        @contextmanager
        def aborting_conn():
            with real_conn() as conn:
                yield AbortBeforeCommit(conn)

        with patch.object(console_api, "_conn", aborting_conn):
            r_abort = self.client.post(
                path_h, json=payload_h, headers={COMMAND_ID_HEADER: id_abort},
            )
        # console_api._conn() turns SerializationFailure into 409 without storing!
        self.assertEqual(r_abort.status_code, 409)
        self.assertIsNone(self.stored_command(id_abort))
        self.assertEqual(self.effects("handoff-confirm", meta_h["card_id"]), 0)
        # Same ID now succeeds because nothing was committed or stored.
        r_retry = self.client.post(
            path_h, json=payload_h, headers={COMMAND_ID_HEADER: id_abort},
        )
        self.assertEqual(r_retry.status_code, 200, r_retry.text)
        self.assertEqual(self.effects("handoff-confirm", meta_h["card_id"]), 1)

        # 5) House-fault tenancy-context 409 -> stored NOWHERE!
        path_t, payload_t, meta_t = self.prepare("handoff-confirm")
        id_house_409 = self.command_identifier()

        @contextmanager
        def unset_tenant_conn():
            conn = psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)
            try:
                # Deliberately do NOT set app.tenant_id (house fault).
                yield conn
            finally:
                conn.close()

        with patch.object(console_api, "_conn", unset_tenant_conn):
            r_house = self.client.post(
                path_t, json=payload_t, headers={COMMAND_ID_HEADER: id_house_409},
            )
        self.assertEqual(r_house.status_code, 409, r_house.text)
        self.assertIsNone(self.stored_command(id_house_409))
        self.assertEqual(self.effects("handoff-confirm", meta_t["card_id"]), 0)
        # Retry once house tenant context is healthy: succeeds with same ID!
        r_healed = self.client.post(
            path_t, json=payload_t, headers={COMMAND_ID_HEADER: id_house_409},
        )
        self.assertEqual(r_healed.status_code, 200, r_healed.text)
        self.assertEqual(self.effects("handoff-confirm", meta_t["card_id"]), 1)

    def test_dd053_all_four_command_id_refusals_write_nothing_and_echo_nothing(self):
        # (1) Malformed command ID -> 422, routine sentence, echoes nothing, writes nothing.
        path, payload, meta = self.prepare("not-campus")
        sentinel_bad = "bad-id-sentinel-xyz99"
        for bad_val in (
            sentinel_bad,
            "",
            "   ",
            str(uuid4()),  # UUIDv4, not UUIDv7
            "00000000-0000-0000-0000-000000000000",
            self.command_identifier().replace("-", ""),  # non-canonical 32-hex
        ):
            with self.subTest(bad_id=bad_val):
                r = self.client.post(
                    path, json=payload, headers={COMMAND_ID_HEADER: bad_val},
                )
                self.assertEqual(r.status_code, 422)
                self.assertEqual(r.json(), {"detail": REFUSAL_MALFORMED_ID})
                self.assertNotIn(sentinel_bad, r.text)
                self.assertNotIn(self.sign_in_name, r.text)
        # Duplicate headers -> malformed 422.
        r_dup = self.client.post(
            path,
            json=payload,
            headers=[(COMMAND_ID_HEADER, self.command_identifier()),
                     (COMMAND_ID_HEADER, self.command_identifier())],
        )
        self.assertEqual(r_dup.status_code, 422)
        self.assertEqual(r_dup.json(), {"detail": REFUSAL_MALFORMED_ID})
        self.assertEqual(self.effects("not-campus", meta["card_id"]), 0)

        # (2) Same ID reused for another route, target, or request body -> 409, writes nothing.
        cmd_id = self.command_identifier()
        ok = self.client.post(path, json=payload, headers={COMMAND_ID_HEADER: cmd_id})
        self.assertEqual(ok.status_code, 200, ok.text)

        # Different body
        body_sentinel = "body-secret-sentinel-77"
        diff_body = self.client.post(
            path,
            json={"reason": body_sentinel},
            headers={COMMAND_ID_HEADER: cmd_id},
        )
        self.assertEqual(diff_body.status_code, 409)
        self.assertEqual(diff_body.json(), {"detail": REFUSAL_BINDING_CONFLICT})
        self.assertNotIn(body_sentinel, diff_body.text)
        self.assertNotIn(self.sign_in_name, diff_body.text)

        # Different target (another card)
        other_path, other_payload, other_meta = self.prepare("not-campus")
        diff_target = self.client.post(
            other_path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
        )
        self.assertEqual(diff_target.status_code, 409)
        self.assertEqual(diff_target.json(), {"detail": REFUSAL_BINDING_CONFLICT})
        self.assertEqual(self.effects("not-campus", other_meta["card_id"]), 0)

        # Different route (ratify instead of not-campus)
        ratify_path, ratify_payload, ratify_meta = self.prepare("ratify")
        diff_route = self.client.post(
            ratify_path, json=ratify_payload, headers={COMMAND_ID_HEADER: cmd_id},
        )
        self.assertEqual(diff_route.status_code, 409)
        self.assertEqual(diff_route.json(), {"detail": REFUSAL_BINDING_CONFLICT})
        self.assertEqual(self.effects("ratify", ratify_meta["card_id"]), 0)

        # (3) Same ID past its retention window (and replay-only tail for new ID).
        past_path, past_payload, past_meta = self.prepare("ratify")
        expired_id = self.command_identifier(self.past_from)
        self.owner.execute(
            "INSERT INTO spine.operator_commands "
            "(tenant_id, command_id, operator_id, card_id, operation, "
            "request_digest, state, response_status, response_body, expires_at) "
            "VALUES (%s, %s, %s, %s, 'ratify', %s, 'committed', 200, '{}'::jsonb, %s)",
            (self.tenant, expired_id, self.seat, past_meta["card_id"],
             b"\x00" * 32, self.past_deadline),
        )
        r_exp_get = self.client.get(f"/api/console/commands/{expired_id}")
        self.assertEqual(r_exp_get.status_code, 404)
        self.assertEqual(r_exp_get.json(), {"detail": REFUSAL_UNAVAILABLE})
        r_exp_post = self.client.post(
            past_path, json=past_payload, headers={COMMAND_ID_HEADER: expired_id},
        )
        self.assertEqual(r_exp_post.status_code, 409)
        self.assertEqual(r_exp_post.json(), {"detail": REFUSAL_WINDOW_UNAVAILABLE})
        self.assertNotIn(expired_id, r_exp_post.text)
        self.assertNotIn(self.sign_in_name, r_exp_post.text)
        self.assertEqual(self.effects("ratify", past_meta["card_id"]), 0)

        # Worker scrubs expired association as `spine_app` (no DELETE, no SECURITY DEFINER).
        with api_session._conn() as app_conn:
            expire_report = worker._expire(app_conn, tenant_id=self.tenant)
        self.assertEqual(expire_report.get("operator_commands_expired"), 1)
        scrubbed = self.stored_command(expired_id)
        self.assertEqual(scrubbed[:6], (None, None, None, "expired", None, None))
        self.assertIsNotNone(scrubbed[6])

        # After scrub, the expired ID is STILL refused and NEVER applied again!
        r_after_scrub = self.client.post(
            past_path, json=past_payload, headers={COMMAND_ID_HEADER: expired_id},
        )
        self.assertEqual(r_after_scrub.status_code, 409)
        self.assertEqual(r_after_scrub.json(), {"detail": REFUSAL_WINDOW_UNAVAILABLE})
        self.assertEqual(self.effects("ratify", past_meta["card_id"]), 0)

        # Replay-only tail: a brand-new ID from a closed issue window is refused.
        tail_new_id = self.command_identifier(self.replay_only_from)
        r_tail_new = self.client.post(
            past_path, json=past_payload, headers={COMMAND_ID_HEADER: tail_new_id},
        )
        self.assertEqual(r_tail_new.status_code, 409)
        self.assertEqual(r_tail_new.json(), {"detail": REFUSAL_WINDOW_UNAVAILABLE})
        self.assertEqual(self.effects("ratify", past_meta["card_id"]), 0)

        # (4) Second concurrent request under the same command ID at the same moment -> 409!
        conc_path, conc_payload, conc_meta = self.prepare("handoff-confirm")
        conc_id = self.command_identifier()
        entered_writer = threading.Event()
        release_writer = threading.Event()
        real_confirm = console_api.confirm_handoff

        def slow_confirm(conn, **kwargs):
            entered_writer.set()
            if not release_writer.wait(10):
                raise AssertionError("concurrent request never completed")
            return real_confirm(conn, **kwargs)

        second_client = self.enterContext(TestClient(app))
        self.sign_in(second_client, self.sign_in_name)
        with patch.object(console_api, "confirm_handoff", side_effect=slow_confirm), \
                ThreadPoolExecutor(2) as pool:
            first_fut = pool.submit(
                self.client.post,
                conc_path,
                json=conc_payload,
                headers={COMMAND_ID_HEADER: conc_id},
            )
            try:
                self.assertTrue(entered_writer.wait(10))
                second_resp = pool.submit(
                    second_client.post,
                    conc_path,
                    json=conc_payload,
                    headers={COMMAND_ID_HEADER: conc_id},
                ).result(timeout=10)
            finally:
                release_writer.set()
            first_resp = first_fut.result(timeout=10)

        self.assertEqual(first_resp.status_code, 200, first_resp.text)
        self.assertEqual(second_resp.status_code, 409, second_resp.text)
        self.assertEqual(second_resp.json(), {"detail": REFUSAL_CONCURRENT})
        self.assertNotIn(self.sign_in_name, second_resp.text)
        self.assertNotIn(conc_id, second_resp.text)
        self.assertEqual(self.effects("handoff-confirm", conc_meta["card_id"]), 1)

        # Once the first finishes, a sequential retry replays 200 byte-for-byte.
        after_resp = self.client.post(
            conc_path, json=conc_payload, headers={COMMAND_ID_HEADER: conc_id},
        )
        self.assertEqual(after_resp.status_code, 200)
        self.assertEqual(after_resp.content, first_resp.content)
        self.assertEqual(self.effects("handoff-confirm", conc_meta["card_id"]), 1)

    def test_owner_entitlement_revocation_and_db_guards(self):
        path, payload, meta = self.prepare("not-campus")
        cmd_id = self.command_identifier()
        self.assertEqual(
            self.client.post(path, json=payload, headers={COMMAND_ID_HEADER: cmd_id}).status_code,
            200,
        )
        # Completed card remains readable to its submitting operator (ruling 312).
        self.assertEqual(self.client.get(f"/api/console/commands/{cmd_id}").status_code, 200)

        # Colleague cannot look up or replay someone else's command ID.
        colleague = self.enterContext(TestClient(app))
        self.sign_in(colleague, self.colleague_name)
        r_col_get = colleague.get(f"/api/console/commands/{cmd_id}")
        self.assertEqual(r_col_get.status_code, 404)
        self.assertEqual(r_col_get.json(), {"detail": REFUSAL_UNAVAILABLE})
        r_col_post = colleague.post(
            path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
        )
        self.assertEqual(r_col_post.status_code, 404)
        self.assertEqual(r_col_post.json(), {"detail": REFUSAL_UNAVAILABLE})

        # Deactivated seat is refused 401 on lookup and submit.
        self.owner.execute(
            "UPDATE spine.operators SET active = false WHERE operator_id = %s",
            (self.seat,),
        )
        try:
            self.assertEqual(
                self.client.get(f"/api/console/commands/{cmd_id}").status_code, 401,
            )
            self.assertEqual(
                self.client.post(
                    path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
                ).status_code,
                401,
            )
        finally:
            self.owner.execute(
                "UPDATE spine.operators SET active = true WHERE operator_id = %s",
                (self.seat,),
            )

        # `spine_app` cannot register windows or mutate/delete live command outcomes.
        with api_session._conn() as app_conn:
            with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                app_conn.execute(
                    "INSERT INTO spine.operator_command_windows "
                    "(tenant_id, issue_from, issue_until, replay_until, policy_ref) "
                    "VALUES (%s, clock_timestamp() + interval '1 day', "
                    "clock_timestamp() + interval '2 days', "
                    "clock_timestamp() + interval '3 days', 'forged')",
                    (self.tenant,),
                )
            with self.assertRaises(psycopg.errors.CheckViolation):
                app_conn.execute(
                    "UPDATE spine.operator_commands SET state = 'refused' "
                    "WHERE tenant_id = %s AND command_id = %s",
                    (self.tenant, cmd_id),
                )

    def test_lost_commit_acknowledgment_and_subprocess_exit_recovery(self):
        # 1) Lost commit ack AFTER real PostgreSQL commit -> 503 unknown, then recover + replay!
        path, payload, meta = self.prepare("handoff-confirm")
        cmd_id = self.command_identifier()

        class LostCommitAck:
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
                        raise psycopg.OperationalError("connection dropped after COMMIT")
                finally:
                    self.depth -= 1

        real_conn = console_api._conn

        @contextmanager
        def lost_ack_conn():
            with real_conn() as conn:
                yield LostCommitAck(conn)

        with patch.object(console_api, "_conn", lost_ack_conn):
            r_lost = self.client.post(
                path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
            )
        self.assertEqual(r_lost.status_code, 503)
        self.assertEqual(self.effects("handoff-confirm", meta["card_id"]), 1)

        known = self.client.get(f"/api/console/commands/{cmd_id}")
        self.assertEqual(known.status_code, 200)
        self.assertEqual(known.json()["state"], "committed")

        replay = self.client.post(
            path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
        )
        self.assertEqual(replay.status_code, 200)
        self.assertEqual(replay.json(), {
            "card_id": meta["card_id"],
            "overlay": "handoff_confirmed",
            "by": self.sign_in_name,
        })
        self.assertEqual(self.effects("handoff-confirm", meta["card_id"]), 1)

        # 2) Subprocess exits cleanly after commit without returning a reply to parent.
        p_path, p_payload, p_meta = self.prepare("handoff-confirm")
        p_cmd_id = self.command_identifier()
        child = subprocess.run(
            [sys.executable, "-B", "-c", """
import json
import sys
from fastapi.testclient import TestClient
from packages.spine.api.app import app
from packages.spine.api.operator_commands import COMMAND_ID_HEADER
from packages.spine.api.session import SESSION_COOKIE
data = json.load(sys.stdin)
with TestClient(app) as client:
    client.cookies.set(SESSION_COOKIE, data["session"])
    r = client.post(data["path"], json=data["payload"],
                    headers={COMMAND_ID_HEADER: data["command_id"]})
    sys.exit(0 if r.status_code == 200 else 1)
"""],
            input=json.dumps({
                "path": p_path,
                "payload": p_payload,
                "command_id": p_cmd_id,
                "session": self.client.cookies.get(SESSION_COOKIE),
            }),
            text=True,
            capture_output=True,
            timeout=30,
        )
        self.assertEqual(child.returncode, 0, child.stderr)
        self.assertEqual(child.stdout, "")
        recovered = self.client.get(f"/api/console/commands/{p_cmd_id}")
        self.assertEqual(recovered.status_code, 200, recovered.text)
        self.assertEqual(recovered.json()["state"], "committed")
        replayed = self.client.post(
            p_path, json=p_payload, headers={COMMAND_ID_HEADER: p_cmd_id},
        )
        self.assertEqual(replayed.status_code, 200, replayed.text)
        self.assertEqual(self.effects("handoff-confirm", p_meta["card_id"]), 1)

    def _attach_report(self, card_id: str, *, shield_level: str):
        self.owner.execute(
            "INSERT INTO spine.reports "
            "(tenant_id, card_id, source_channel, verification_tier, "
            "shield_level, intake_priority, content_text, provenance) "
            "VALUES (%s, %s, 'member_web', 'unverified', %s, 'normal', "
            "'Fictional report text for entitlement witness.', '{}'::jsonb)",
            (self.tenant, card_id, shield_level),
        )

    def test_p1_ruling_312_live_entitlement_implicated_elevated_card(self):
        # 1) Elevated card implicating the operator: BOTH GET lookup and POST
        #    replay must answer flat 404 REFUSAL_UNAVAILABLE without re-applying.
        path_a, payload_a, meta_a = self.prepare("ratify")
        cmd_a = self.command_identifier()
        first_a = self.client.post(
            path_a, json=payload_a, headers={COMMAND_ID_HEADER: cmd_a},
        )
        self.assertEqual(first_a.status_code, 200, first_a.text)
        self.assertEqual(self.client.get(f"/api/console/commands/{cmd_a}").status_code, 200)

        self._attach_report(meta_a["card_id"], shield_level="elevated")
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([self.sign_in_name], self.tenant, meta_a["card_id"]),
        )

        r_get = self.client.get(f"/api/console/commands/{cmd_a}")
        self.assertEqual(r_get.status_code, 404, r_get.text)
        self.assertEqual(r_get.json(), {"detail": REFUSAL_UNAVAILABLE})

        r_replay = self.client.post(
            path_a, json=payload_a, headers={COMMAND_ID_HEADER: cmd_a},
        )
        self.assertEqual(r_replay.status_code, 404, r_replay.text)
        self.assertEqual(r_replay.json(), {"detail": REFUSAL_UNAVAILABLE})
        # Never re-applied (ratify would otherwise stage a second event).
        self.assertEqual(self.effects("ratify", meta_a["card_id"]), 1)

        # 2) Non-elevated belt (0038): implicated_refs set, shield_level='default'
        #    remains 200 on BOTH GET and POST replay.
        path_b, payload_b, meta_b = self.prepare("ratify")
        cmd_b = self.command_identifier()
        self.assertEqual(
            self.client.post(
                path_b, json=payload_b, headers={COMMAND_ID_HEADER: cmd_b},
            ).status_code,
            200,
        )
        self._attach_report(meta_b["card_id"], shield_level="default")
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([self.sign_in_name], self.tenant, meta_b["card_id"]),
        )
        self.assertEqual(self.client.get(f"/api/console/commands/{cmd_b}").status_code, 200)
        self.assertEqual(
            self.client.post(
                path_b, json=payload_b, headers={COMMAND_ID_HEADER: cmd_b},
            ).status_code,
            200,
        )
        self.assertEqual(self.effects("ratify", meta_b["card_id"]), 1)

        # 3) Unimplicated completed card (elevated, naming a different ref)
        #    remains 200 on BOTH GET and POST replay.
        path_c, payload_c, meta_c = self.prepare("not-campus")
        cmd_c = self.command_identifier()
        self.assertEqual(
            self.client.post(
                path_c, json=payload_c, headers={COMMAND_ID_HEADER: cmd_c},
            ).status_code,
            200,
        )
        self._attach_report(meta_c["card_id"], shield_level="elevated")
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([self.colleague_name], self.tenant, meta_c["card_id"]),
        )
        self.assertEqual(self.client.get(f"/api/console/commands/{cmd_c}").status_code, 200)
        self.assertEqual(
            self.client.post(
                path_c, json=payload_c, headers={COMMAND_ID_HEADER: cmd_c},
            ).status_code,
            200,
        )

    def test_p1_concurrent_distinct_command_ids_ratify_same_card_without_deadlock(self):
        path, payload, meta = self.prepare("ratify")
        cmd_1 = self.command_identifier()
        cmd_2 = self.command_identifier()
        # Synchronize inside _require_visible_card right BEFORE _visible_card
        # takes canonical parent-first FOR UPDATE on spine.cards. Both requests
        # enter _visible_card(..., lock_card=True) together, serialize cleanly
        # without lock-upgrade deadlock, and both return 200.
        barrier = threading.Barrier(2, timeout=10)
        real_require = console_api._require_visible_card

        def synchronized_require(cur, tenant_id, card_id):
            resolved = real_require(cur, tenant_id, card_id)
            barrier.wait()
            return resolved

        second_client = self.enterContext(TestClient(app))
        self.sign_in(second_client, self.colleague_name)
        with patch.object(
            console_api, "_require_visible_card", side_effect=synchronized_require,
        ), ThreadPoolExecutor(2) as pool:
            f1 = pool.submit(
                self.client.post, path, json=payload,
                headers={COMMAND_ID_HEADER: cmd_1},
            )
            f2 = pool.submit(
                second_client.post, path, json={**payload, "reason": "Second confirmation."},
                headers={COMMAND_ID_HEADER: cmd_2},
            )
            r1, r2 = f1.result(timeout=15), f2.result(timeout=15)
        self.assertEqual((r1.status_code, r2.status_code), (200, 200), (r1.text, r2.text))
        self.assertEqual(self.effects("ratify", meta["card_id"]), 2)

    def test_p2_null_card_id_escalation_task_and_deactivated_operator_lock_order(self):
        # P2-1: escalation_tasks row with NULL card_id returns flat 404, not 503.
        null_task = str(self.owner.execute(
            "INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
            "VALUES (%s, NULL, 'waiting_card') RETURNING task_id",
            (self.tenant,),
        ).fetchone()[0])
        cmd_null = self.command_identifier()
        r_null = self.client.post(
            f"/api/console/stale/{null_task}/resolve",
            json={"reason": "Checked null-card task."},
            headers={COMMAND_ID_HEADER: cmd_null},
        )
        self.assertEqual(r_null.status_code, 404, r_null.text)
        self.assertIsNone(self.stored_command(cmd_null))

        # P2-2: deactivated operator fails Unavailable BEFORE pg_try_advisory_xact_lock
        # so it neither acquires nor probes the advisory lock while an active command
        # holds it.
        cmd_lock = UUID(self.command_identifier())
        lock_held = threading.Event()
        release_lock = threading.Event()
        deactivated_exc = []

        def hold_lock():
            with api_session._conn() as c1, c1.transaction(), c1.cursor() as cur:
                cur.execute(
                    "SELECT pg_try_advisory_xact_lock(hashtextextended(%s, 0))",
                    (f"operator_command:{self.tenant}:{self.colleague}:{cmd_lock}",),
                )
                assert cur.fetchone()[0] is True
                lock_held.set()
                release_lock.wait(10)

        self.owner.execute(
            "UPDATE spine.operators SET active = false WHERE operator_id = %s",
            (self.colleague,),
        )
        try:
            with ThreadPoolExecutor(1) as pool:
                holder = pool.submit(hold_lock)
                try:
                    self.assertTrue(lock_held.wait(10))
                    with api_session._conn() as c2:
                        try:
                            store.submit(
                                c2,
                                tenant_id=self.tenant,
                                operator_id=str(self.colleague),
                                command_id=cmd_lock,
                                operation="not-campus",
                                target={"card_id": str(uuid4())},
                                body={"reason": "Should fail before lock."},
                                resolve_card=lambda _cur: str(uuid4()),
                                write=lambda _h: {},
                                refusal_exceptions=(ValueError,),
                                format_refusal=str,
                            )
                        except Exception as exc:  # noqa: BLE001
                            deactivated_exc.append(exc)
                finally:
                    release_lock.set()
                holder.result(timeout=10)
        finally:
            self.owner.execute(
                "UPDATE spine.operators SET active = true WHERE operator_id = %s",
                (self.colleague,),
            )
        self.assertEqual(len(deactivated_exc), 1)
        self.assertIsInstance(deactivated_exc[0], store.Unavailable)
        self.assertNotIsInstance(deactivated_exc[0], store.ConcurrentCommand)

    def test_p0_w63_first_submit_implicated_elevated_card_refused_flat_404(self):
        dean_client = self.enterContext(TestClient(app))
        self.sign_in(dean_client, self.dean_name)

        # Baseline missing-card 404 to prove zero existence oracle between a
        # missing card and an elevated implicated card on first submission.
        missing_cmd = self.command_identifier()
        missing_resp = dean_client.post(
            f"/api/console/cards/{uuid4()}/not-campus",
            json={"reason": "Baseline missing-card probe."},
            headers={COMMAND_ID_HEADER: missing_cmd},
        )
        self.assertEqual(missing_resp.status_code, 404, missing_resp.text)
        self.assertEqual(missing_resp.json(), {"detail": REFUSAL_UNAVAILABLE})
        self.assertEqual(missing_resp.headers.get("Cache-Control"), "no-store")
        self.assertIsNone(self.stored_command(missing_cmd))

        # 1) Valid-state elevated implicated card (POST .../not-campus) -> flat 404,
        #    0 card state mutations, 0 spine.operator_commands rows stored.
        valid_path, valid_payload, valid_meta = self.prepare("not-campus")
        self._attach_report(valid_meta["card_id"], shield_level="elevated")
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([self.dean_name], self.tenant, valid_meta["card_id"]),
        )
        cmd_valid = self.command_identifier()
        r_valid = dean_client.post(
            valid_path, json=valid_payload, headers={COMMAND_ID_HEADER: cmd_valid},
        )
        self.assertEqual(r_valid.status_code, 404, r_valid.text)
        self.assertEqual(r_valid.content, missing_resp.content)
        self.assertEqual(r_valid.headers.get("Cache-Control"), "no-store")
        self.assertEqual(self.effects("not-campus", valid_meta["card_id"]), 0)
        base_after = self.owner.execute(
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, valid_meta["card_id"]),
        ).fetchone()[0]
        self.assertEqual(base_after, "triaged")
        self.assertIsNone(self.stored_command(cmd_valid))
        self.assertEqual(
            dean_client.get(f"/api/console/commands/{cmd_valid}").status_code, 404,
        )

        # 2) Invalid-state elevated implicated card (POST .../handoff-confirmed
        #    while overlay='engaged', which would otherwise return 409) -> flat 404
        #    (zero 409 state oracle), 0 mutations, 0 spine.operator_commands rows.
        invalid_path, invalid_payload, invalid_meta = self.prepare(
            "handoff-confirm", overlay="engaged",
        )
        self._attach_report(invalid_meta["card_id"], shield_level="elevated")
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([self.dean_name], self.tenant, invalid_meta["card_id"]),
        )
        cmd_invalid = self.command_identifier()
        r_invalid = dean_client.post(
            invalid_path, json=invalid_payload, headers={COMMAND_ID_HEADER: cmd_invalid},
        )
        self.assertEqual(r_invalid.status_code, 404, r_invalid.text)
        self.assertEqual(r_invalid.content, missing_resp.content)
        self.assertEqual(r_invalid.headers.get("Cache-Control"), "no-store")
        self.assertEqual(self.effects("handoff-confirm", invalid_meta["card_id"]), 0)
        overlay_after = self.owner.execute(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, invalid_meta["card_id"]),
        ).fetchone()[0]
        self.assertEqual(overlay_after, "engaged")
        self.assertIsNone(self.stored_command(cmd_invalid))

        # 3) Child-resolved route (notice-resolve) on elevated implicated card
        #    also enforces W6-3 before write or command storage.
        notice_path, notice_payload, notice_meta = self.prepare("notice-resolve")
        self._attach_report(notice_meta["card_id"], shield_level="elevated")
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            ([self.dean_name], self.tenant, notice_meta["card_id"]),
        )
        cmd_notice = self.command_identifier()
        r_notice = dean_client.post(
            notice_path, json=notice_payload, headers={COMMAND_ID_HEADER: cmd_notice},
        )
        self.assertEqual(r_notice.status_code, 404, r_notice.text)
        self.assertEqual(r_notice.content, missing_resp.content)
        self.assertEqual(self.effects("notice-resolve", notice_meta["card_id"]), 0)
        self.assertIsNone(self.stored_command(cmd_notice))

    def test_p1_visible_card_normalizes_handles_and_operator_uuids(self):
        dean_client = self.enterContext(TestClient(app))
        self.sign_in(dean_client, self.dean_name)
        dean_uuid = UUID(str(self.dean))
        fullwidth = lambda s: "".join(chr(ord(ch) + 0xFEE0) for ch in s)

        variants = (
            ("padded-upper-nbsp", ["  DEAN-RIVERA\u00a0"]),
            ("zwsp-suffix", ["dean-rivera\u200b"]),
            ("bom-control-mixed-zwsp", ["\ufeff\tDeAn\u200b-RiVeRa\r\n"]),
            ("fullwidth-nfkc-handle-lower", [fullwidth(self.dean_name)]),
            ("fullwidth-nfkc-handle-upper", [fullwidth(self.dean_name.upper())]),
            ("uuid-upper", [str(dean_uuid).upper()]),
            ("uuid-braced-upper", [f"{{{str(dean_uuid).upper()}}}"]),
            ("uuid-braced-padded", [f"  {{{str(dean_uuid)}}}\u00a0"]),
            ("uuid-compact-lower", [dean_uuid.hex]),
            ("uuid-compact-upper", [dean_uuid.hex.upper()]),
            ("null-plus-braced-compact", [None, f"{{{dean_uuid.hex.upper()}}}"]),
            ("urn-uuid-upper-prefix-lower-id", [f"URN:UUID:{dean_uuid}"]),
            ("urn-uuid-all-upper", [f"URN:UUID:{str(dean_uuid).upper()}"]),
            ("urn-uuid-title-case", [f"Urn:Uuid:{dean_uuid}"]),
            ("urn-uuid-mixed-uuid-upper", [f"urn:UUID:{dean_uuid}"]),
            ("urn-uuid-mixed-urn-upper", [f"URN:uuid:{dean_uuid}"]),
            ("urn-uuid-space-after-colon", [f"urn:uuid: {dean_uuid}"]),
            ("urn-uuid-braced-spaced", [f"urn:uuid:{{ {dean_uuid} }}"]),
            ("braced-urn-uuid-upper", [f"{{URN:UUID:{str(dean_uuid).upper()}}}"]),
            ("fullwidth-nfkc-urn-uuid", [fullwidth(f"URN:UUID:{str(dean_uuid).upper()}")]),
            ("fullwidth-nfkc-braced-uuid", [fullwidth(f"{{{dean_uuid}}}")]),
        )

        for label, refs in variants:
            with self.subTest(variant=label):
                # (a) First POST on an already-elevated implicated card -> flat 404.
                path_first, payload_first, meta_first = self.prepare("not-campus")
                self._attach_report(meta_first["card_id"], shield_level="elevated")
                self.owner.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (refs, self.tenant, meta_first["card_id"]),
                )
                cmd_first = self.command_identifier()
                r_first = dean_client.post(
                    path_first, json=payload_first,
                    headers={COMMAND_ID_HEADER: cmd_first},
                )
                self.assertEqual(r_first.status_code, 404, r_first.text)
                self.assertEqual(r_first.json(), {"detail": REFUSAL_UNAVAILABLE})
                self.assertEqual(self.effects("not-campus", meta_first["card_id"]), 0)
                self.assertIsNone(self.stored_command(cmd_first))

                # (b) Replay POST and GET after card later becomes elevated+implicated -> flat 404.
                path_rep, payload_rep, meta_rep = self.prepare("ratify")
                cmd_rep = self.command_identifier()
                r_ok = dean_client.post(
                    path_rep, json=payload_rep,
                    headers={COMMAND_ID_HEADER: cmd_rep},
                )
                self.assertEqual(r_ok.status_code, 200, r_ok.text)
                self.assertEqual(
                    dean_client.get(f"/api/console/commands/{cmd_rep}").status_code, 200,
                )

                self._attach_report(meta_rep["card_id"], shield_level="elevated")
                self.owner.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (refs, self.tenant, meta_rep["card_id"]),
                )
                r_get = dean_client.get(f"/api/console/commands/{cmd_rep}")
                self.assertEqual(r_get.status_code, 404, r_get.text)
                self.assertEqual(r_get.json(), {"detail": REFUSAL_UNAVAILABLE})

                r_replay = dean_client.post(
                    path_rep, json=payload_rep,
                    headers={COMMAND_ID_HEADER: cmd_rep},
                )
                self.assertEqual(r_replay.status_code, 404, r_replay.text)
                self.assertEqual(r_replay.json(), {"detail": REFUSAL_UNAVAILABLE})
                self.assertEqual(self.effects("ratify", meta_rep["card_id"]), 1)

        # Positive control 1: default-shield implicated card remains 200 on first POST,
        # replay POST, and GET.
        path_def, payload_def, meta_def = self.prepare("ratify")
        self._attach_report(meta_def["card_id"], shield_level="default")
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            (["  DEAN-RIVERA\u00a0", f"{{{dean_uuid.hex.upper()}}}"],
             self.tenant, meta_def["card_id"]),
        )
        cmd_def = self.command_identifier()
        r_def_1 = dean_client.post(
            path_def, json=payload_def, headers={COMMAND_ID_HEADER: cmd_def},
        )
        self.assertEqual(r_def_1.status_code, 200, r_def_1.text)
        r_def_2 = dean_client.post(
            path_def, json=payload_def, headers={COMMAND_ID_HEADER: cmd_def},
        )
        self.assertEqual(r_def_2.status_code, 200, r_def_2.text)
        self.assertEqual(r_def_2.content, r_def_1.content)
        self.assertEqual(
            dean_client.get(f"/api/console/commands/{cmd_def}").status_code, 200,
        )
        self.assertEqual(self.effects("ratify", meta_def["card_id"]), 1)

        # Positive control 2: unimplicated elevated card remains 200 on first POST,
        # replay POST, and GET.
        path_unimp, payload_unimp, meta_unimp = self.prepare("not-campus")
        self._attach_report(meta_unimp["card_id"], shield_level="elevated")
        self.owner.execute(
            "UPDATE spine.cards SET implicated_refs = %s "
            "WHERE tenant_id = %s AND card_id = %s",
            (["  EXAMPLE-SECOND-SEAT\u00a0", str(self.colleague).upper()],
             self.tenant, meta_unimp["card_id"]),
        )
        cmd_unimp = self.command_identifier()
        r_unimp_1 = dean_client.post(
            path_unimp, json=payload_unimp, headers={COMMAND_ID_HEADER: cmd_unimp},
        )
        self.assertEqual(r_unimp_1.status_code, 200, r_unimp_1.text)
        r_unimp_2 = dean_client.post(
            path_unimp, json=payload_unimp, headers={COMMAND_ID_HEADER: cmd_unimp},
        )
        self.assertEqual(r_unimp_2.status_code, 200, r_unimp_2.text)
        self.assertEqual(r_unimp_2.content, r_unimp_1.content)
        self.assertEqual(
            dean_client.get(f"/api/console/commands/{cmd_unimp}").status_code, 200,
        )
        self.assertEqual(self.effects("not-campus", meta_unimp["card_id"]), 1)

    def test_p2_notice_resolve_lost_reply_fresh_client_fold_and_ledger(self):
        path, payload, meta = self.prepare("notice-resolve")
        card_id = meta["card_id"]
        notice_id = meta["notice_id"]
        cmd_id = self.command_identifier()

        class LostCommitAck:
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
                        raise psycopg.OperationalError("connection dropped after COMMIT")
                finally:
                    self.depth -= 1

        real_conn = console_api._conn

        @contextmanager
        def lost_ack_conn():
            with real_conn() as conn:
                yield LostCommitAck(conn)

        with patch.object(console_api, "_conn", lost_ack_conn):
            r_lost = self.client.post(
                path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
            )
        self.assertEqual(r_lost.status_code, 503, r_lost.text)

        # Fresh client signs in independently, recovers via GET, and replays POST.
        fresh_client = self.enterContext(TestClient(app))
        self.sign_in(fresh_client, self.sign_in_name)

        known = fresh_client.get(f"/api/console/commands/{cmd_id}")
        self.assertEqual(known.status_code, 200, known.text)
        self.assertEqual(known.json(), {
            "command_id": cmd_id,
            "card_id": card_id,
            "operation": "notice-resolve",
            "state": "committed",
        })

        replay = fresh_client.post(
            path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
        )
        self.assertEqual(replay.status_code, 200, replay.text)
        self.assertEqual(replay.json()["notice_id"], notice_id)
        self.assertEqual(replay.json()["state"], "notice_resolved")

        # event_staging has notice.resolved count == 1 and zero command-id leakage.
        staged = self.owner.execute(
            "SELECT literal, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, card_id),
        ).fetchall()
        self.assertEqual([row[0] for row in staged], ["notice.resolved"])
        for _literal, staged_payload in staged:
            self.assertNotIn("command_id", staged_payload)
            self.assertNotIn("operator_command_id", staged_payload)
            staged_json = json.dumps(staged_payload)
            self.assertNotIn("command_id", staged_json)
            self.assertNotIn("operator_command_id", staged_json)
            self.assertNotIn(cmd_id, staged_json)

        # Real fold under spine_app seals the staged event with 0 quarantine.
        with api_session._conn() as app_conn:
            fold_result = fold_staging(app_conn, tenant_id=self.tenant)
        self.assertEqual(fold_result["quarantined"], 0, fold_result)
        self.assertGreaterEqual(fold_result["sealed"], 1)

        # spine.events has notice.resolved count == 1 and zero command-id leakage.
        sealed = self.owner.execute(
            "SELECT literal, actor_type, actor_ref, payload FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
            (self.tenant, card_id),
        ).fetchall()
        self.assertEqual([row[0] for row in sealed], ["notice.resolved"])
        self.assertEqual(sealed[0][1], "human")
        self.assertEqual(sealed[0][2], self.sign_in_name)
        for _literal, _atype, _aref, event_payload in sealed:
            self.assertNotIn("command_id", event_payload)
            self.assertNotIn("operator_command_id", event_payload)
            event_json = json.dumps(event_payload)
            self.assertNotIn("command_id", event_json)
            self.assertNotIn("operator_command_id", event_json)
            self.assertNotIn(cmd_id, event_json)

        # Public card ledger reflects the folded notice.resolved and never leaks command_id.
        ledger_resp = fresh_client.get(f"/api/console/cards/{card_id}/ledger")
        self.assertEqual(ledger_resp.status_code, 200, ledger_resp.text)
        ledger = ledger_resp.json()
        self.assertEqual(ledger["card_id"], card_id)
        self.assertEqual(ledger["chain"]["breaks"], 0)
        self.assertIsNone(ledger["chain"]["first_break"])
        entries = ledger["entries"]
        self.assertEqual([e["literal"] for e in entries], ["notice.resolved"])
        self.assertEqual(entries[0]["actor_type"], "human")
        self.assertEqual(entries[0]["actor_ref"], self.sign_in_name)
        self.assertEqual(entries[0]["actor_kind"], "seat")
        self.assertNotIn("command_id", entries[0]["payload_keys"])
        self.assertNotIn("operator_command_id", entries[0]["payload_keys"])
        self.assertNotIn("command_id", ledger_resp.text)
        self.assertNotIn("operator_command_id", ledger_resp.text)
        self.assertNotIn(cmd_id, ledger_resp.text)

    def test_p2_cross_operator_in_flight_command_id_has_no_409_oracle(self):
        # Advisory lock is scoped per (tenant_id, operator_id, command_id), so a
        # colleague using an in-flight command_id never gets a 409 ConcurrentCommand
        # oracle; after the owner commits, the colleague's write rolls back and
        # answers flat 404 REFUSAL_UNAVAILABLE.
        _path_a, _payload_a, meta_a = self.prepare("not-campus")
        path_b, payload_b, meta_b = self.prepare("not-campus")
        cmd_id = self.command_identifier()
        active_deadline = self.owner.execute(
            "SELECT replay_until FROM spine.operator_command_windows "
            "WHERE tenant_id = %s AND policy_ref = 'example-test-only-active-window'",
            (self.tenant,),
        ).fetchone()[0]

        owner_in_flight = threading.Event()
        colleague_passed_lock = threading.Event()

        def hold_owner_in_flight():
            with api_session._conn() as c1, c1.transaction(), c1.cursor() as cur:
                cur.execute(
                    "SELECT pg_try_advisory_xact_lock(hashtextextended(%s, 0))",
                    (f"operator_command:{self.tenant}:{self.seat}:{cmd_id}",),
                )
                assert cur.fetchone()[0] is True
                cur.execute(
                    "INSERT INTO spine.operator_commands "
                    "(tenant_id, command_id, operator_id, card_id, operation, "
                    "request_digest, state, response_status, response_body, expires_at) "
                    "VALUES (%s, %s, %s, %s, 'not-campus', %s, 'committed', 200, "
                    "'{}'::jsonb, %s)",
                    (self.tenant, cmd_id, self.seat, meta_a["card_id"],
                     b"\x11" * 32, active_deadline),
                )
                owner_in_flight.set()
                if not colleague_passed_lock.wait(10):
                    raise AssertionError("colleague never bypassed owner advisory lock")

        real_dispose = console_api.dispose_not_campus

        def observe_colleague_write(conn, **kwargs):
            colleague_passed_lock.set()
            return real_dispose(conn, **kwargs)

        colleague = self.enterContext(TestClient(app))
        self.sign_in(colleague, self.colleague_name)
        with patch.object(console_api, "dispose_not_campus", side_effect=observe_colleague_write), \
                ThreadPoolExecutor(1) as pool:
            owner_fut = pool.submit(hold_owner_in_flight)
            try:
                self.assertTrue(owner_in_flight.wait(10))
                r_col = colleague.post(
                    path_b, json=payload_b, headers={COMMAND_ID_HEADER: cmd_id},
                )
            finally:
                colleague_passed_lock.set()
            owner_fut.result(timeout=10)

        self.assertEqual(r_col.status_code, 404, r_col.text)
        self.assertEqual(r_col.json(), {"detail": REFUSAL_UNAVAILABLE})
        self.assertEqual(self.effects("not-campus", meta_b["card_id"]), 0)

    def _wait_until_blocked_by(
        self, blocker_pid: int, *, timeout: float = 10.0,
    ) -> list[int]:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            rows = self.owner.execute(
                "SELECT pid FROM pg_stat_activity "
                "WHERE datname = current_database() "
                "  AND %s = ANY(pg_blocking_pids(pid))",
                (blocker_pid,),
            ).fetchall()
            if rows:
                return [r[0] for r in rows]
            time.sleep(0.01)
        raise AssertionError(
            f"no backend became blocked on pg_blocking_pids for blocker pid {blocker_pid}"
        )

    def _ensure_dean_routing_graph(self) -> tuple[str, str]:
        release = "example-command-l4b-graph-v1"
        asset = "asset-example-l4b-door"
        issue_class = "access.entrance"
        prov = Jsonb({
            "source_document": "example-l4b-witness",
            "page": 0,
            "ingestion_run": "l4b",
        })
        with self.owner.cursor() as cur:
            cur.execute(
                "SELECT release_id FROM spine.ontology_types "
                "WHERE kind = 'edge' LIMIT 1",
            )
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases "
                "(release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'example-l4b-witness', '2026-08-03', "
                "'fictional routing witness') ON CONFLICT DO NOTHING",
                (release,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases "
                "(tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{}'::jsonb) ON CONFLICT DO NOTHING",
                (self.tenant, release, ontology),
            )
            for node_id, node_type in (
                (asset, "asset"),
                (self.dean_name, "duty_seat"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes "
                    "(tenant_id, release_id, ontology_release, node_id, "
                    "node_type, label, epistemic_class, provenance, attrs) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s, '{}'::jsonb) "
                    "ON CONFLICT DO NOTHING",
                    (self.tenant, release, ontology, node_id, node_type, node_id, prov),
                )
            cur.execute(
                "INSERT INTO spine.graph_edges "
                "(tenant_id, release_id, ontology_release, edge_type, "
                "src_node, dst_node, epistemic_class, provenance, attrs) "
                "SELECT %s, %s, %s, 'route_to', %s, %s, 'asserted_fact', %s, %s "
                "WHERE NOT EXISTS ("
                "  SELECT 1 FROM spine.graph_edges "
                "  WHERE tenant_id = %s AND release_id = %s "
                "    AND edge_type = 'route_to' AND src_node = %s AND dst_node = %s"
                ")",
                (self.tenant, release, ontology, asset, self.dean_name, prov,
                 Jsonb({"issue_class": issue_class}),
                 self.tenant, release, asset, self.dean_name),
            )
        return asset, issue_class

    def test_p1_w63_concurrent_toctou_serialized_l4a_and_l4b(self):
        dean_client = self.enterContext(TestClient(app))
        self.sign_in(dean_client, self.dean_name)

        # L4a: concurrent spine_app tx commits implicated_refs on an elevated
        # card while POST .../not-campus blocks -> POST=404, card unchanged,
        # no stored command row.
        path_a, payload_a, meta_a = self.prepare("not-campus")
        card_a = meta_a["card_id"]
        self._attach_report(card_a, shield_level="elevated")
        cmd_a = self.command_identifier()

        l4a_locked = threading.Event()
        l4a_release = threading.Event()
        l4a_pid: list[int] = []

        def l4a_implicate_concurrently():
            with api_session._conn() as c1, c1.transaction(), c1.cursor() as cur:
                cur.execute("SELECT current_user, pg_backend_pid()")
                role, pid = cur.fetchone()
                assert role == "spine_app", role
                l4a_pid.append(pid)
                cur.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    ([self.dean_name], self.tenant, card_a),
                )
                l4a_locked.set()
                if not l4a_release.wait(10):
                    raise AssertionError("L4a concurrent blocker was never released")

        with ThreadPoolExecutor(2) as pool:
            blocker_a = pool.submit(l4a_implicate_concurrently)
            try:
                self.assertTrue(l4a_locked.wait(10))
                post_a = pool.submit(
                    dean_client.post,
                    path_a,
                    json=payload_a,
                    headers={COMMAND_ID_HEADER: cmd_a},
                )
                blocked_pids_a = self._wait_until_blocked_by(l4a_pid[0])
                self.assertTrue(blocked_pids_a)
            finally:
                l4a_release.set()
            blocker_a.result(timeout=10)
            r_a = post_a.result(timeout=10)

        self.assertEqual(r_a.status_code, 404, r_a.text)
        self.assertEqual(r_a.json(), {"detail": REFUSAL_UNAVAILABLE})
        self.assertEqual(r_a.headers.get("Cache-Control"), "no-store")
        base_a = self.owner.execute(
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, card_a),
        ).fetchone()[0]
        self.assertNotEqual(base_a, "closed_not_campus")
        self.assertEqual(base_a, "triaged")
        self.assertEqual(self.effects("not-campus", card_a), 0)
        self.assertIsNone(self.stored_command(cmd_a))

        # L4b: concurrent real route_card under spine_app commits
        # base='routing_exception' + implicated_refs=[handle] while
        # POST .../ratify blocks -> POST=404 (zero 409 state-leak oracle!),
        # no stored command row.
        asset, issue_class = self._ensure_dean_routing_graph()
        path_b, payload_b, meta_b = self.prepare("ratify")
        card_b = meta_b["card_id"]
        self._attach_report(card_b, shield_level="elevated")
        cmd_b = self.command_identifier()

        l4b_locked = threading.Event()
        l4b_release = threading.Event()
        l4b_pid: list[int] = []

        def l4b_route_concurrently():
            with api_session._conn() as c1, c1.transaction():
                role, pid = c1.execute(
                    "SELECT current_user, pg_backend_pid()",
                ).fetchone()
                assert role == "spine_app", role
                l4b_pid.append(pid)
                routed = route_card(
                    c1,
                    tenant_id=self.tenant,
                    card_id=card_b,
                    issue_class=issue_class,
                    entities=[asset],
                    urgency="routine",
                    calendar_window="business_hours",
                    now=datetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc),
                )
                assert isinstance(routed, RoutingException), routed
                l4b_locked.set()
                if not l4b_release.wait(10):
                    raise AssertionError("L4b concurrent route_card was never released")

        with ThreadPoolExecutor(2) as pool:
            blocker_b = pool.submit(l4b_route_concurrently)
            try:
                self.assertTrue(l4b_locked.wait(10))
                post_b = pool.submit(
                    dean_client.post,
                    path_b,
                    json=payload_b,
                    headers={COMMAND_ID_HEADER: cmd_b},
                )
                blocked_pids_b = self._wait_until_blocked_by(l4b_pid[0])
                self.assertTrue(blocked_pids_b)
            finally:
                l4b_release.set()
            blocker_b.result(timeout=10)
            r_b = post_b.result(timeout=10)

        self.assertEqual(r_b.status_code, 404, r_b.text)
        self.assertEqual(r_b.json(), {"detail": REFUSAL_UNAVAILABLE})
        self.assertEqual(r_b.headers.get("Cache-Control"), "no-store")
        base_b, refs_b = self.owner.execute(
            "SELECT base, implicated_refs FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, card_b),
        ).fetchone()
        self.assertEqual(base_b, "routing_exception")
        self.assertEqual(refs_b, [self.dean_name])
        self.assertEqual(self.effects("ratify", card_b), 0)
        self.assertIsNone(self.stored_command(cmd_b))

        # L4c: concurrent tx inserts an elevated report AND sets implicated_refs
        # in the same transaction while POST .../not-campus blocks; post-write
        # _visible_card(lock_card=False) catches PG EPQ snapshot staleness and
        # rolls back the entire outer transaction -> POST=404, zero mutations,
        # no stored command row.
        path_c, payload_c, meta_c = self.prepare("not-campus")
        card_c = meta_c["card_id"]
        cmd_c = self.command_identifier()

        l4c_locked = threading.Event()
        l4c_release = threading.Event()
        l4c_pid: list[int] = []

        def l4c_elevate_and_implicate_concurrently():
            with api_session._conn() as c1, c1.transaction(), c1.cursor() as cur:
                cur.execute("SELECT current_user, pg_backend_pid()")
                role, pid = cur.fetchone()
                assert role == "spine_app", role
                l4c_pid.append(pid)
                cur.execute(
                    "INSERT INTO spine.reports "
                    "(tenant_id, card_id, source_channel, verification_tier, "
                    "shield_level, intake_priority, content_text, provenance) "
                    "VALUES (%s, %s, 'member_web', 'unverified', 'elevated', 'normal', "
                    "'Fictional concurrent elevated report.', '{}'::jsonb)",
                    (self.tenant, card_c),
                )
                cur.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    ([self.dean_name], self.tenant, card_c),
                )
                l4c_locked.set()
                if not l4c_release.wait(10):
                    raise AssertionError("L4c concurrent blocker was never released")

        with ThreadPoolExecutor(2) as pool:
            blocker_c = pool.submit(l4c_elevate_and_implicate_concurrently)
            try:
                self.assertTrue(l4c_locked.wait(10))
                post_c = pool.submit(
                    dean_client.post,
                    path_c,
                    json=payload_c,
                    headers={COMMAND_ID_HEADER: cmd_c},
                )
                blocked_pids_c = self._wait_until_blocked_by(l4c_pid[0])
                self.assertTrue(blocked_pids_c)
            finally:
                l4c_release.set()
            blocker_c.result(timeout=10)
            r_c = post_c.result(timeout=10)

        self.assertEqual(r_c.status_code, 404, r_c.text)
        self.assertEqual(r_c.json(), {"detail": REFUSAL_UNAVAILABLE})
        base_c = self.owner.execute(
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, card_c),
        ).fetchone()[0]
        self.assertEqual(base_c, "triaged")
        self.assertEqual(self.effects("not-campus", card_c), 0)
        self.assertIsNone(self.stored_command(cmd_c))

    def test_p2_uppercase_operator_id_canonicalization(self):
        _path, _payload, meta = self.prepare("not-campus")
        card_id = meta["card_id"]
        cmd_id = UUID(self.command_identifier())
        upper_seat = str(self.seat).upper()
        lower_seat = str(self.seat).lower()
        calls = []

        def _write(handle: str) -> dict:
            calls.append(handle)
            return {"disposed": "not_campus", "card_id": card_id}

        with api_session._conn() as conn:
            first = store.submit(
                conn,
                tenant_id=self.tenant,
                operator_id=upper_seat,
                command_id=cmd_id,
                operation="not-campus",
                target={"card_id": card_id},
                body={"reason": "Uppercase operator_id witness."},
                resolve_card=lambda _cur: card_id,
                write=_write,
                refusal_exceptions=(ValueError,),
                format_refusal=str,
            )
            self.assertEqual(first.status_code, 200)
            self.assertEqual(calls, [self.sign_in_name])

            # Replay with BOTH uppercase and lowercase operator_id matches owner
            # and replays without re-running write.
            for op_id in (upper_seat, lower_seat):
                replay = store.submit(
                    conn,
                    tenant_id=self.tenant,
                    operator_id=op_id,
                    command_id=cmd_id,
                    operation="not-campus",
                    target={"card_id": card_id},
                    body={"reason": "Uppercase operator_id witness."},
                    resolve_card=lambda _cur: card_id,
                    write=_write,
                    refusal_exceptions=(ValueError,),
                    format_refusal=str,
                )
                self.assertEqual(replay, first)
                found = store.outcome(
                    conn,
                    tenant_id=self.tenant,
                    operator_id=op_id,
                    command_id=cmd_id,
                )
                self.assertEqual(found, first.outcome)
            self.assertEqual(len(calls), 1)

            # Malformed operator_id fails cleanly with Unavailable.
            with self.assertRaises(store.Unavailable):
                store.outcome(
                    conn,
                    tenant_id=self.tenant,
                    operator_id="not-a-valid-uuid",
                    command_id=cmd_id,
                )
            with self.assertRaises(store.Unavailable):
                store.submit(
                    conn,
                    tenant_id=self.tenant,
                    operator_id="not-a-valid-uuid",
                    command_id=UUID(self.command_identifier()),
                    operation="not-campus",
                    target={"card_id": card_id},
                    body={"reason": "Malformed operator_id witness."},
                    resolve_card=lambda _cur: card_id,
                    write=_write,
                    refusal_exceptions=(ValueError,),
                    format_refusal=str,
                )

        # Advisory lock key canonicalization: holding canonical lowercase lock
        # blocks a concurrent uppercase operator_id submission with ConcurrentCommand.
        lock_cmd = UUID(self.command_identifier())
        lock_held = threading.Event()
        release_lock = threading.Event()

        def hold_lowercase_lock():
            with api_session._conn() as c1, c1.transaction(), c1.cursor() as cur:
                cur.execute(
                    "SELECT pg_try_advisory_xact_lock(hashtextextended(%s, 0))",
                    (f"operator_command:{self.tenant}:{lower_seat}:{lock_cmd}",),
                )
                assert cur.fetchone()[0] is True
                lock_held.set()
                release_lock.wait(10)

        with ThreadPoolExecutor(1) as pool:
            holder = pool.submit(hold_lowercase_lock)
            try:
                self.assertTrue(lock_held.wait(10))
                with api_session._conn() as c2:
                    with self.assertRaises(store.ConcurrentCommand):
                        store.submit(
                            c2,
                            tenant_id=self.tenant,
                            operator_id=upper_seat,
                            command_id=lock_cmd,
                            operation="not-campus",
                            target={"card_id": card_id},
                            body={"reason": "Lock key canonicalization witness."},
                            resolve_card=lambda _cur: card_id,
                            write=_write,
                            refusal_exceptions=(ValueError,),
                            format_refusal=str,
                        )
            finally:
                release_lock.set()
            holder.result(timeout=10)

    def test_p2_inherit_member_of_spine_app_refused_windows_and_expired_inserts(self):
        role_name = "example_spine_app_inherit_member"
        _path, _payload, meta = self.prepare("not-campus")
        expired_cmd = self.command_identifier(self.past_from)
        self.owner.execute(f"DROP ROLE IF EXISTS {role_name}")
        self.owner.execute(
            f"CREATE ROLE {role_name} NOSUPERUSER NOBYPASSRLS INHERIT IN ROLE spine_app",
        )
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as member_conn:
                member_conn.execute(f"SET ROLE {role_name}")
                member_conn.execute(
                    "SELECT set_config('app.tenant_id', %s, false)", (self.tenant,),
                )
                who, is_super, is_bypass, is_inherit, is_member = member_conn.execute(
                    "SELECT current_user, r.rolsuper, r.rolbypassrls, r.rolinherit, "
                    "       pg_has_role(current_user, 'spine_app', 'MEMBER') "
                    "FROM pg_catalog.pg_roles r WHERE r.rolname = current_user",
                ).fetchone()
                self.assertEqual(who, role_name)
                self.assertEqual((is_super, is_bypass, is_inherit, is_member),
                                 (False, False, True, True))

                with self.assertRaises(psycopg.errors.InsufficientPrivilege):
                    member_conn.execute(
                        "INSERT INTO spine.operator_command_windows "
                        "(tenant_id, issue_from, issue_until, replay_until, policy_ref) "
                        "VALUES (%s, clock_timestamp() + interval '1 day', "
                        "clock_timestamp() + interval '2 days', "
                        "clock_timestamp() + interval '3 days', 'forged-by-member')",
                        (self.tenant,),
                    )

                with self.assertRaises(psycopg.errors.CheckViolation) as ctx:
                    member_conn.execute(
                        "INSERT INTO spine.operator_commands "
                        "(tenant_id, command_id, operator_id, card_id, operation, "
                        "request_digest, state, response_status, response_body, expires_at) "
                        "VALUES (%s, %s, %s, %s, 'not-campus', %s, 'committed', 200, "
                        "'{}'::jsonb, %s)",
                        (self.tenant, expired_cmd, self.seat, meta["card_id"],
                         b"\x00" * 32, self.past_deadline),
                    )
                self.assertIn("operator command expiry refused", str(ctx.exception))
        finally:
            self.owner.execute(f"DROP ROLE IF EXISTS {role_name}")

    def test_p2_expiry_trigger_check_violation_returns_409_not_503(self):
        path, payload, meta = self.prepare("not-campus")
        card_id = meta["card_id"]
        cmd_id = self.command_identifier()
        active_deadline = self.owner.execute(
            "SELECT replay_until FROM spine.operator_command_windows "
            "WHERE tenant_id = %s AND policy_ref = 'example-test-only-active-window'",
            (self.tenant,),
        ).fetchone()[0]
        # Force the INSERT to reach PG's guard_operator_commands trigger with an
        # unmatched replay_until so PostgreSQL raises the real CheckViolation
        # ("operator command expiry refused") after write(handle) ran.
        mismatched_future_deadline = active_deadline + timedelta(seconds=1)
        with patch.object(
            store, "_window", return_value=(True, mismatched_future_deadline),
        ):
            resp = self.client.post(
                path, json=payload, headers={COMMAND_ID_HEADER: cmd_id},
            )
        self.assertEqual(resp.status_code, 409, resp.text)
        self.assertEqual(resp.json(), {"detail": REFUSAL_WINDOW_UNAVAILABLE})
        self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
        # Outer transaction rolled back cleanly: card untouched, nothing stored.
        base_after = self.owner.execute(
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, card_id),
        ).fetchone()[0]
        self.assertEqual(base_after, "triaged")
        self.assertEqual(self.effects("not-campus", card_id), 0)
        self.assertIsNone(self.stored_command(cmd_id))

    def _db_deadlocks(self) -> int:
        self.owner.execute("SELECT pg_stat_clear_snapshot()")
        return int(self.owner.execute(
            "SELECT deadlocks FROM pg_stat_database "
            "WHERE datname = current_database()",
        ).fetchone()[0])

    def test_p1_stale_resolve_concurrent_direct_and_command_id_no_deadlock(self):
        # Part 1: Real concurrent FastAPI TestClient requests — one direct
        # (no X-Command-Id) and one with X-Command-Id — synchronized at entry
        # to console_api.resolve_stale_task on the same open stale task.
        path, payload, meta = self.prepare("stale-resolve")
        card_id = meta["card_id"]
        task_id = meta["task_id"]
        cmd_id = self.command_identifier()
        colleague_client = self.enterContext(TestClient(app))
        self.sign_in(colleague_client, self.colleague_name)

        barrier = threading.Barrier(2, timeout=10)
        real_resolve = console_api.resolve_stale_task
        deadlocks_before = self._db_deadlocks()

        def synchronized_resolve(*args, **kwargs):
            barrier.wait()
            return real_resolve(*args, **kwargs)

        with patch.object(
            console_api, "resolve_stale_task", side_effect=synchronized_resolve,
        ), ThreadPoolExecutor(2) as pool:
            f_direct = pool.submit(
                colleague_client.post,
                path,
                json={"reason": "Direct resolution without command id."},
            )
            f_cmd = pool.submit(
                self.client.post,
                path,
                json=payload,
                headers={COMMAND_ID_HEADER: cmd_id},
            )
            r_direct = f_direct.result(timeout=15)
            r_cmd = f_cmd.result(timeout=15)

        deadlocks_after_part1 = self._db_deadlocks()
        self.assertEqual(deadlocks_after_part1 - deadlocks_before, 0)
        self.assertEqual(
            {r_direct.status_code, r_cmd.status_code},
            {200, 409},
            (r_direct.status_code, r_direct.text, r_cmd.status_code, r_cmd.text),
        )
        self.assertEqual(self.effects("stale-resolve", card_id), 1)
        stale_pending = self.owner.execute(
            "SELECT stale_pending FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, card_id),
        ).fetchone()[0]
        self.assertFalse(stale_pending)
        resolved_at = self.owner.execute(
            "SELECT resolved_at FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (self.tenant, task_id),
        ).fetchone()[0]
        self.assertIsNotNone(resolved_at)
        stored = self.stored_command(cmd_id)
        self.assertIsNotNone(stored)
        if r_cmd.status_code == 200:
            self.assertEqual(stored[3], "committed")
            self.assertEqual(stored[4], 200)
        else:
            self.assertEqual(stored[3], "refused")
            self.assertEqual(stored[4], 409)

        # Part 2: Deterministic AB-BA cycle witness under restricted spine_app.
        # Holder acquires escalation_tasks first (direct resolve_stale_task lock
        # order); command-id stale-resolve blocks on escalation_tasks via
        # pg_blocking_pids WITHOUT holding spine.cards FOR UPDATE, so holder
        # then takes spine.cards FOR NO KEY UPDATE NOWAIT and commits with zero
        # LockNotAvailable / DeadlockDetected (40P01).
        path_2, payload_2, meta_2 = self.prepare("stale-resolve")
        card_2 = meta_2["card_id"]
        task_2 = meta_2["task_id"]
        cmd_2 = self.command_identifier()
        task_locked = threading.Event()
        proceed_to_card = threading.Event()
        holder_pid: list[int] = []
        deadlocks_before_part2 = self._db_deadlocks()

        def direct_order_holder():
            with api_session._conn() as c1, c1.transaction(), c1.cursor() as cur:
                cur.execute("SELECT current_user, pg_backend_pid()")
                role, pid = cur.fetchone()
                assert role == "spine_app", role
                holder_pid.append(pid)
                cur.execute(
                    "UPDATE spine.escalation_tasks SET resolved_at = now(), "
                    "resolved_by = %s, resolution_note = %s "
                    "WHERE tenant_id = %s AND task_id = %s AND resolved_at IS NULL "
                    "RETURNING card_id",
                    (self.colleague_name, "Direct order resolution.", self.tenant, task_2),
                )
                assert cur.fetchone() is not None
                task_locked.set()
                if not proceed_to_card.wait(10):
                    raise AssertionError("holder was never signaled to lock spine.cards")
                cur.execute(
                    "SELECT 1 FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s FOR NO KEY UPDATE NOWAIT",
                    (self.tenant, card_2),
                )
                assert cur.fetchone() is not None
                cur.execute(
                    "UPDATE spine.cards SET stale_pending = false "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (self.tenant, card_2),
                )

        with ThreadPoolExecutor(2) as pool:
            f_holder = pool.submit(direct_order_holder)
            try:
                self.assertTrue(task_locked.wait(10))
                f_cmd_2 = pool.submit(
                    self.client.post,
                    path_2,
                    json=payload_2,
                    headers={COMMAND_ID_HEADER: cmd_2},
                )
                blocked_pids = self._wait_until_blocked_by(holder_pid[0])
                self.assertTrue(blocked_pids)
            finally:
                proceed_to_card.set()
            f_holder.result(timeout=10)
            r_cmd_2 = f_cmd_2.result(timeout=10)

        deadlocks_after_part2 = self._db_deadlocks()
        self.assertEqual(deadlocks_after_part2 - deadlocks_before_part2, 0)
        self.assertEqual(r_cmd_2.status_code, 409, r_cmd_2.text)
        stored_2 = self.stored_command(cmd_2)
        self.assertIsNotNone(stored_2)
        self.assertEqual(stored_2[3], "refused")
        self.assertEqual(stored_2[4], 409)
        self.assertEqual(self.effects("stale-resolve", card_2), 1)
        self.assertFalse(self.owner.execute(
            "SELECT stale_pending FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, card_2),
        ).fetchone()[0])

    def test_p1_stale_resolve_concurrent_w63_implication_rolls_back_to_404(self):
        dean_client = self.enterContext(TestClient(app))
        self.sign_in(dean_client, self.dean_name)

        path, payload, meta = self.prepare("stale-resolve")
        card_id = meta["card_id"]
        task_id = meta["task_id"]
        cmd_id = self.command_identifier()

        implicated_locked = threading.Event()
        release_implicator = threading.Event()
        implicator_pid: list[int] = []

        def elevate_and_implicate_concurrently():
            with api_session._conn() as c1, c1.transaction(), c1.cursor() as cur:
                cur.execute("SELECT current_user, pg_backend_pid()")
                role, pid = cur.fetchone()
                assert role == "spine_app", role
                implicator_pid.append(pid)
                cur.execute(
                    "INSERT INTO spine.reports "
                    "(tenant_id, card_id, source_channel, verification_tier, "
                    "shield_level, intake_priority, content_text, provenance) "
                    "VALUES (%s, %s, 'member_web', 'unverified', 'elevated', 'normal', "
                    "'Fictional concurrent elevated report during stale-resolve.', '{}'::jsonb)",
                    (self.tenant, card_id),
                )
                cur.execute(
                    "UPDATE spine.cards SET implicated_refs = %s "
                    "WHERE tenant_id = %s AND card_id = %s",
                    ([self.dean_name], self.tenant, card_id),
                )
                implicated_locked.set()
                if not release_implicator.wait(10):
                    raise AssertionError("stale-resolve W6-3 blocker was never released")

        with ThreadPoolExecutor(2) as pool:
            blocker = pool.submit(elevate_and_implicate_concurrently)
            try:
                self.assertTrue(implicated_locked.wait(10))
                # Pre-write _visible_card(..., lock_card=False) passes while
                # blocker is uncommitted; resolve_stale_task updates
                # escalation_tasks and then blocks on spine.cards FOR NO KEY
                # UPDATE waiting for blocker. Once blocker commits, post-write
                # _visible_card(..., lock_card=False) catches W6-3 and rolls
                # back the entire outer transaction to flat 404.
                post_fut = pool.submit(
                    dean_client.post,
                    path,
                    json=payload,
                    headers={COMMAND_ID_HEADER: cmd_id},
                )
                blocked_pids = self._wait_until_blocked_by(implicator_pid[0])
                self.assertTrue(blocked_pids)
            finally:
                release_implicator.set()
            blocker.result(timeout=10)
            resp = post_fut.result(timeout=10)

        self.assertEqual(resp.status_code, 404, resp.text)
        self.assertEqual(resp.json(), {"detail": REFUSAL_UNAVAILABLE})
        self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
        self.assertIsNone(self.stored_command(cmd_id))
        resolved_at, resolved_by, resolution_note = self.owner.execute(
            "SELECT resolved_at, resolved_by, resolution_note "
            "FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (self.tenant, task_id),
        ).fetchone()
        self.assertIsNone(resolved_at)
        self.assertIsNone(resolved_by)
        self.assertIsNone(resolution_note)
        stale_pending, refs = self.owner.execute(
            "SELECT stale_pending, implicated_refs FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            (self.tenant, card_id),
        ).fetchone()
        self.assertTrue(stale_pending)
        self.assertEqual(refs, [self.dean_name])

    def test_p2_uppercase_tenant_id_canonicalization_advisory_lock(self):
        lower_tenant = str(self.tenant).lower()
        upper_tenant = str(self.tenant).upper()
        padded_upper_tenant = f"  {upper_tenant}  "

        # Case 1: lower tenant holds submit() advisory lock -> concurrent
        # uppercase and whitespace-padded uppercase submit() raise
        # ConcurrentCommand (mapped to HTTP 409) rather than bypassing the
        # advisory lock into UniqueViolation -> Unavailable (404).
        _path, _payload, meta = self.prepare("not-campus")
        card_id = meta["card_id"]
        cmd_id = UUID(self.command_identifier())
        in_write = threading.Event()
        release_write = threading.Event()
        calls: list[str] = []

        def blocking_write(handle: str) -> dict:
            calls.append(handle)
            in_write.set()
            if not release_write.wait(10):
                raise AssertionError("blocking_write was never released")
            return {"disposed": "not_campus", "card_id": card_id}

        def run_lower_submit():
            with api_session._conn() as c1:
                return store.submit(
                    c1,
                    tenant_id=lower_tenant,
                    operator_id=self.seat,
                    command_id=cmd_id,
                    operation="not-campus",
                    target={"card_id": card_id},
                    body={"reason": "Canonical tenant_id advisory lock witness."},
                    resolve_card=lambda _cur: card_id,
                    write=blocking_write,
                    refusal_exceptions=(ValueError,),
                    format_refusal=str,
                )

        with ThreadPoolExecutor(1) as pool:
            holder = pool.submit(run_lower_submit)
            try:
                self.assertTrue(in_write.wait(10))
                for variant in (upper_tenant, padded_upper_tenant):
                    with api_session._conn() as c2:
                        with self.assertRaises(store.ConcurrentCommand):
                            store.submit(
                                c2,
                                tenant_id=variant,
                                operator_id=self.seat,
                                command_id=cmd_id,
                                operation="not-campus",
                                target={"card_id": card_id},
                                body={"reason": "Canonical tenant_id advisory lock witness."},
                                resolve_card=lambda _cur: card_id,
                                write=lambda _h: {"should": "not-run"},
                                refusal_exceptions=(ValueError,),
                                format_refusal=str,
                            )
                # Confirm HTTP layer maps the concurrent uppercase tenant call
                # to 409 REFUSAL_CONCURRENT (not 404 REFUSAL_UNAVAILABLE).
                http_resp = api_operator_commands.execute_with_command_id(
                    conn_factory=api_session._conn,
                    tenant_id=upper_tenant,
                    operator=WitnessedOperator(
                        operator_id=str(self.seat),
                        tenant_id=upper_tenant,
                        handle=self.sign_in_name,
                        display_name=self.sign_in_name,
                        campus="example-campus",
                    ),
                    command_id_values=[str(cmd_id)],
                    operation="not-campus",
                    target={"card_id": card_id},
                    body={"reason": "Canonical tenant_id advisory lock witness."},
                    resolve_card=lambda _cur: card_id,
                    write=lambda _c, _h: {"should": "not-run"},
                    refusal_exceptions=(ValueError,),
                    format_refusal=str,
                )
                self.assertEqual(http_resp.status_code, 409)
                self.assertEqual(json.loads(http_resp.body), {"detail": REFUSAL_CONCURRENT})
            finally:
                release_write.set()
            first = holder.result(timeout=10)

        self.assertEqual(first.status_code, 200)
        self.assertEqual(calls, [self.sign_in_name])

        # Replay and outcome with uppercase / padded uppercase tenant_id match
        # the committed outcome without re-running write.
        with api_session._conn() as conn:
            for variant in (upper_tenant, padded_upper_tenant, lower_tenant):
                replay = store.submit(
                    conn,
                    tenant_id=variant,
                    operator_id=self.seat,
                    command_id=cmd_id,
                    operation="not-campus",
                    target={"card_id": card_id},
                    body={"reason": "Canonical tenant_id advisory lock witness."},
                    resolve_card=lambda _cur: card_id,
                    write=lambda _h: {"should": "not-run"},
                    refusal_exceptions=(ValueError,),
                    format_refusal=str,
                )
                self.assertEqual(replay, first)
                found = store.outcome(
                    conn,
                    tenant_id=variant,
                    operator_id=self.seat,
                    command_id=cmd_id,
                )
                self.assertEqual(found, first.outcome)
        self.assertEqual(len(calls), 1)

        # Case 2: reverse direction — uppercase tenant holds submit() advisory
        # lock -> concurrent lowercase submit() raises ConcurrentCommand.
        _path2, _payload2, meta2 = self.prepare("not-campus")
        card_2 = meta2["card_id"]
        cmd_2 = UUID(self.command_identifier())
        in_write_2 = threading.Event()
        release_write_2 = threading.Event()

        def blocking_write_2(_handle: str) -> dict:
            in_write_2.set()
            if not release_write_2.wait(10):
                raise AssertionError("blocking_write_2 was never released")
            return {"disposed": "not_campus", "card_id": card_2}

        def run_upper_submit():
            with api_session._conn() as c1:
                return store.submit(
                    c1,
                    tenant_id=upper_tenant,
                    operator_id=self.seat,
                    command_id=cmd_2,
                    operation="not-campus",
                    target={"card_id": card_2},
                    body={"reason": "Reverse uppercase tenant_id witness."},
                    resolve_card=lambda _cur: card_2,
                    write=blocking_write_2,
                    refusal_exceptions=(ValueError,),
                    format_refusal=str,
                )

        with ThreadPoolExecutor(1) as pool:
            holder_2 = pool.submit(run_upper_submit)
            try:
                self.assertTrue(in_write_2.wait(10))
                with api_session._conn() as c2:
                    with self.assertRaises(store.ConcurrentCommand):
                        store.submit(
                            c2,
                            tenant_id=lower_tenant,
                            operator_id=self.seat,
                            command_id=cmd_2,
                            operation="not-campus",
                            target={"card_id": card_2},
                            body={"reason": "Reverse uppercase tenant_id witness."},
                            resolve_card=lambda _cur: card_2,
                            write=lambda _h: {"should": "not-run"},
                            refusal_exceptions=(ValueError,),
                            format_refusal=str,
                        )
            finally:
                release_write_2.set()
            second = holder_2.result(timeout=10)
        self.assertEqual(second.status_code, 200)


if __name__ == "__main__":
    unittest.main()
