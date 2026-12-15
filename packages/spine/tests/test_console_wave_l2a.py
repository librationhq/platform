"""Zero-DB red-first regression suite for Wave L-2a:
- [P0] #2694: Ruling-140 shield exclusion on GET /send-posture/serious-event
  and scope-zone concealment across read_serious_event_posture() and all four
  serious-event HTTP routes (GET + POST activate/renew/stand-down).
- [P0] #2697: Ruling-140 shield exclusion across all 3 governed emergency-handoff
  GET routes and all 10 remaining operational console GET routes (keeping
  shield-aware /appeals intact).
- [P1] #2696: Serious-event HTTP boundary U2f non-reflection (uuid.UUID mode_id
  and static value-free 403/404/409/422), elimination of pre-auth 422-vs-403
  role oracle, and DB clock_timestamp() monotonic sourcing / static 409 fallback
  under worker clock skew or same-tick races.
- [P0] #2683 (HTTP CheckViolation part): static value-free 403/409 translation
  of psycopg.errors.CheckViolation across all 3 serious-event POST endpoints.
- [P1] #2719 (console_api 2-route ordering part): _forbid_shield_seat before
  has_visible_character() on console_attest_verification and
  console_approve_ride_back.

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
Fictional data only.
"""
from __future__ import annotations

import os
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

from packages.spine import ride_back, roles
from packages.spine.api import app as app_mod
from packages.spine.api import console_api
from packages.spine.api.session import WitnessedOperator, require_operator
from packages.spine.console.posture import read_serious_event_posture
from packages.spine.notify import serious_event as se
from packages.spine.triage import handoff as governed_handoff

TENANT_ID = "00000000-0000-4000-8000-000000000001"
CARD_ID = "11111111-1111-4111-8111-111111111111"
ARTIFACT_ID = "22222222-2222-4222-8222-222222222222"
MODE_CAMPUS_ID = "33333333-3333-4333-8333-333333333331"
MODE_NORTH_ID = "33333333-3333-4333-8333-333333333332"
MODE_SOUTH_ID = "33333333-3333-4333-8333-333333333333"
MODE_NORTH_RENEWED_ID = "33333333-3333-4333-8333-333333333334"

OP_DEAN_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa1"
OP_OPS_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa2"
OP_ONCALL_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa3"
OP_SHIELD_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa4"
OP_BACKUP_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa5"
OP_INACTIVE_ID = "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaa6"

BASE_CLOCK = datetime(2026, 9, 1, 12, 0, 0, tzinfo=timezone.utc)
VALID_ATTEST_CODE = "effect_requires_instrumented_or_regulated_test"


def _witnessed(handle: str, operator_id: str) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=f"Fictional {handle}",
        tenant_id=TENANT_ID,
        campus="meridian-ridge",
    )


def _default_directory() -> dict[str, dict]:
    return {
        "dean-rivera": {
            "operator_id": OP_DEAN_ID,
            "active": True,
            "shield": False,
            "approver_zones": [None],  # campus-wide approver
        },
        "ops-lead": {
            "operator_id": OP_OPS_ID,
            "active": True,
            "shield": False,
            "approver_zones": ["zone-north", "bldg-aspen"],
        },
        "r-okafor": {
            "operator_id": OP_ONCALL_ID,
            "active": True,
            "shield": False,
            "approver_zones": [],  # on_call only, non-approver
        },
        "shield-officer": {
            "operator_id": OP_SHIELD_ID,
            "active": True,
            "shield": True,
            "approver_zones": [],
        },
        "shield-backup": {
            "operator_id": OP_BACKUP_ID,
            "active": True,
            "shield": True,
            "approver_zones": [],
        },
        "retired-approver": {
            "operator_id": OP_INACTIVE_ID,
            "active": False,
            "shield": False,
            "approver_zones": [None],
        },
    }


def _episode(
    *,
    mode_id: str,
    scope_zone: str | None,
    activated_by: str = "dean-rivera",
    reason: str = "Fictional serious-event sentinel reason",
    activated_at: datetime = BASE_CLOCK,
    ttl_minutes: int = 60,
    supersedes_mode_id: str | None = None,
) -> se.SeriousEventEpisode:
    return se.SeriousEventEpisode(
        tenant_id=TENANT_ID,
        mode_id=mode_id,
        activated_by=activated_by,
        reason=reason,
        scope_zone=scope_zone,
        activated_at=activated_at,
        ttl_minutes=ttl_minutes,
        expires_at=activated_at + timedelta(minutes=ttl_minutes),
        supersedes_mode_id=supersedes_mode_id,
    )


class _FakeCursor:
    def __init__(self, state: dict):
        self._state = state
        self._rows: list[tuple] = []
        self.rowcount = 0

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def execute(self, sql: str, params=None):
        compact = " ".join(sql.split())
        self._state["queries"].append((compact, params))
        directory = self._state["directory"]

        if compact == "SELECT spine.current_tenant()":
            self._rows = [(self._state["session_tenant"],)]
            self.rowcount = 1
            return self
        if compact.startswith("SELECT set_config("):
            self._rows = [("ok",)]
            self.rowcount = 1
            return self
        if compact.startswith("SELECT clock_timestamp()"):
            clock_seq = self._state["clock_seq"]
            idx = min(self._state["clock_idx"], len(clock_seq) - 1)
            ts = clock_seq[idx]
            self._state["clock_idx"] += 1
            self._rows = [(ts,)]
            self.rowcount = 1
            return self
        if "SELECT r.zone FROM spine.operator_roles r" in compact:
            handle = params["h"]
            entry = directory.get(handle)
            if entry is None or not entry["active"] or entry["shield"]:
                self._rows = []
            else:
                self._rows = [(z,) for z in entry["approver_zones"]]
            self.rowcount = len(self._rows)
            return self
        if "FROM spine.operator_roles" in compact and "shield_officer" in compact:
            handle = params["h"] if isinstance(params, dict) else params[-1]
            entry = directory.get(handle)
            self._rows = [(bool(entry and entry["shield"]),)]
            self.rowcount = 1
            return self
        if "FROM spine.serious_event_modes" in compact:
            # Return live rows ordered campus-wide first
            now_param = params[1] if isinstance(params, (list, tuple)) and len(params) >= 2 else BASE_CLOCK
            live = [
                ep for ep in self._state["episodes"]
                if ep.is_live_at(now_param)
            ]
            live.sort(key=lambda ep: (ep.scope_zone is not None, ep.scope_zone or "", ep.mode_id))
            self._rows = [
                (
                    ep.tenant_id,
                    ep.mode_id,
                    ep.activated_by,
                    ep.reason,
                    ep.scope_zone,
                    ep.activated_at,
                    ep.ttl_minutes,
                    ep.expires_at,
                    ep.ended_at,
                    ep.ended_reason,
                    ep.ended_by,
                    ep.end_reason_text,
                    ep.supersedes_mode_id,
                )
                for ep in live
            ]
            self.rowcount = len(self._rows)
            return self
        raise AssertionError(f"Unexpected SQL in Wave L-2a fake cursor: {compact}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeConn:
    def __init__(
        self,
        *,
        directory: dict | None = None,
        episodes: list[se.SeriousEventEpisode] | None = None,
        clock_seq: list[datetime] | None = None,
        session_tenant: str = TENANT_ID,
    ):
        self.state = {
            "directory": directory if directory is not None else _default_directory(),
            "episodes": list(episodes or []),
            "clock_seq": list(clock_seq or [BASE_CLOCK + timedelta(minutes=5)]),
            "clock_idx": 0,
            "session_tenant": session_tenant,
            "queries": [],
        }

    def cursor(self):
        return _FakeCursor(self.state)

    @contextmanager
    def transaction(self):
        yield


def _fake_check_violation(message: str, *, constraint_name: str | None = None) -> psycopg.errors.CheckViolation:
    exc = psycopg.errors.CheckViolation(message)
    diag = SimpleNamespace(message_primary=message, constraint_name=constraint_name)
    try:
        exc._diag = diag  # noqa: SLF001
    except Exception:
        pass

    class _WrappedCheckViolation(psycopg.errors.CheckViolation):
        @property
        def diag(self):
            return diag

    return _WrappedCheckViolation(message)


class WaveL2aPostureAndScope2694Tests(unittest.TestCase):
    """[P0] #2694: Ruling-140 on GET /send-posture/serious-event & scope concealment."""

    def _three_episodes(self) -> list[se.SeriousEventEpisode]:
        return [
            _episode(
                mode_id=MODE_CAMPUS_ID,
                scope_zone=None,
                activated_by="dean-rivera",
                reason="Campus-wide sentinel reason alpha",
            ),
            _episode(
                mode_id=MODE_NORTH_ID,
                scope_zone="zone-north",
                activated_by="ops-lead",
                reason="North-zone sentinel reason beta",
            ),
            _episode(
                mode_id=MODE_SOUTH_ID,
                scope_zone="zone-south",
                activated_by="dean-rivera",
                reason="South-zone sentinel reason gamma",
            ),
        ]

    def test_read_serious_event_posture_scopes_by_actor_ref(self):
        conn = _FakeConn(episodes=self._three_episodes())
        at = BASE_CLOCK + timedelta(minutes=10)

        # Backwards-compatible internal call without actor_ref sees all 3 episodes.
        internal = read_serious_event_posture(conn, tenant_id=TENANT_ID, now=at)
        self.assertTrue(internal.active)
        self.assertTrue(internal.campus_wide_active)
        self.assertTrue(internal.automation_suspended)
        self.assertEqual([e.mode_id for e in internal.episodes], [MODE_CAMPUS_ID, MODE_NORTH_ID, MODE_SOUTH_ID])

        # Campus-wide approver sees all 3 episodes.
        dean = read_serious_event_posture(conn, tenant_id=TENANT_ID, now=at, actor_ref="dean-rivera")
        self.assertTrue(dean.active)
        self.assertTrue(dean.campus_wide_active)
        self.assertTrue(dean.automation_suspended)
        self.assertEqual([e.mode_id for e in dean.episodes], [MODE_CAMPUS_ID, MODE_NORTH_ID, MODE_SOUTH_ID])

        # Zone-scoped approver (ops-lead: zone-north, bldg-aspen) sees ONLY zone-north,
        # NEVER campus-wide or zone-south, and campus_wide_active/automation_suspended stay False.
        ops = read_serious_event_posture(conn, tenant_id=TENANT_ID, now=at, actor_ref="ops-lead")
        self.assertTrue(ops.active)
        self.assertFalse(ops.campus_wide_active)
        self.assertFalse(ops.automation_suspended)
        self.assertEqual([e.mode_id for e in ops.episodes], [MODE_NORTH_ID])
        self.assertEqual(ops.episodes[0].scope_zone, "zone-north")

        # When ONLY campus-wide and zone-south are live, ops-lead sees completely empty posture.
        conn_no_north = _FakeConn(episodes=[self._three_episodes()[0], self._three_episodes()[2]])
        ops_empty = read_serious_event_posture(conn_no_north, tenant_id=TENANT_ID, now=at, actor_ref="ops-lead")
        self.assertFalse(ops_empty.active)
        self.assertFalse(ops_empty.campus_wide_active)
        self.assertFalse(ops_empty.automation_suspended)
        self.assertEqual(ops_empty.episodes, [])

        # Non-approver (on_call only), shield seats, inactive approver, and blank handle
        # all receive empty inactive posture.
        for actor in ("r-okafor", "shield-officer", "shield-backup", "retired-approver", "", "   "):
            with self.subTest(actor_ref=actor):
                p = read_serious_event_posture(conn, tenant_id=TENANT_ID, now=at, actor_ref=actor)
                self.assertFalse(p.active)
                self.assertFalse(p.campus_wide_active)
                self.assertFalse(p.automation_suspended)
                self.assertEqual(p.episodes, [])

    def test_get_serious_event_posture_forbids_shield_seats_and_scopes_others(self):
        episodes = self._three_episodes()
        for seat, op_id in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            with self.subTest(shield_seat=seat):
                conn = _FakeConn(episodes=episodes)

                @contextmanager
                def fake_conn():
                    yield conn

                op = _witnessed(seat, op_id)
                app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn):
                        client = TestClient(app_mod.app)
                        resp = client.get("/api/console/send-posture/serious-event")
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 403, resp.text)
                self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                for secret in (MODE_CAMPUS_ID, MODE_NORTH_ID, MODE_SOUTH_ID, "Campus-wide sentinel", "zone-south"):
                    self.assertNotIn(secret, resp.text)

        # Zone-scoped approver (ops-lead) receives ONLY zone-north; zero leak of campus or zone-south.
        conn_ops = _FakeConn(episodes=episodes)

        @contextmanager
        def fake_conn_ops():
            yield conn_ops

        op_ops = _witnessed("ops-lead", OP_OPS_ID)
        app_mod.app.dependency_overrides[require_operator] = lambda: op_ops
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn_ops), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn_ops):
                client = TestClient(app_mod.app)
                resp = client.get("/api/console/send-posture/serious-event")
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(resp.status_code, 200, resp.text)
        data = resp.json()
        self.assertTrue(data["active"])
        self.assertFalse(data["campus_wide_active"])
        self.assertFalse(data["automation_suspended"])
        self.assertEqual([e["mode_id"] for e in data["episodes"]], [MODE_NORTH_ID])
        for secret in (MODE_CAMPUS_ID, MODE_SOUTH_ID, "zone-south", "Campus-wide sentinel", "South-zone sentinel"):
            self.assertNotIn(secret, resp.text)

        # Non-approver (r-okafor) receives empty inactive posture.
        conn_nc = _FakeConn(episodes=episodes)

        @contextmanager
        def fake_conn_nc():
            yield conn_nc

        op_nc = _witnessed("r-okafor", OP_ONCALL_ID)
        app_mod.app.dependency_overrides[require_operator] = lambda: op_nc
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn_nc), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn_nc):
                client = TestClient(app_mod.app)
                resp = client.get("/api/console/send-posture/serious-event")
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(
            resp.json(),
            {
                "active": False,
                "campus_wide_active": False,
                "automation_suspended": False,
                "episodes": [],
                "this_seat": {
                    "posture_scope": "none",
                    "may_activate_campus_wide": False,
                    "allowed_zones": [],
                },
            },
        )

    def test_post_activate_renew_stand_down_scope_200_posture_bodies(self):
        """Zone-scoped ops-lead activating/renewing/standing down zone-north must
        NEVER receive campus-wide or zone-south episodes in the 200 posture body."""
        campus_ep, north_ep, south_ep = self._three_episodes()
        renewed_north = _episode(
            mode_id=MODE_NORTH_RENEWED_ID,
            scope_zone="zone-north",
            activated_by="ops-lead",
            reason="Renewed north drill",
            activated_at=BASE_CLOCK + timedelta(minutes=5),
            supersedes_mode_id=MODE_NORTH_ID,
        )
        op_ops = _witnessed("ops-lead", OP_OPS_ID)

        # (a) activate zone-north while campus + zone-south are live
        conn_act = _FakeConn(episodes=[campus_ep, north_ep, south_ep])

        @contextmanager
        def fake_conn_act():
            yield conn_act

        app_mod.app.dependency_overrides[require_operator] = lambda: op_ops
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn_act), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn_act), \
                    mock.patch.object(console_api, "activate_serious_event_mode", return_value=north_ep):
                client = TestClient(app_mod.app)
                r_act = client.post(
                    "/api/console/send-posture/serious-event/activate",
                    json={"reason": "North drill", "ttl_minutes": 60, "scope_zone": "zone-north"},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(r_act.status_code, 200, r_act.text)
        self.assertFalse(r_act.json()["campus_wide_active"])
        self.assertFalse(r_act.json()["automation_suspended"])
        self.assertEqual([e["mode_id"] for e in r_act.json()["episodes"]], [MODE_NORTH_ID])
        for secret in (MODE_CAMPUS_ID, MODE_SOUTH_ID, "zone-south", "Campus-wide sentinel"):
            self.assertNotIn(secret, r_act.text)

        # (b) renew zone-north while campus + zone-south are live
        conn_ren = _FakeConn(episodes=[campus_ep, renewed_north, south_ep])

        @contextmanager
        def fake_conn_ren():
            yield conn_ren

        app_mod.app.dependency_overrides[require_operator] = lambda: op_ops
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn_ren), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn_ren), \
                    mock.patch.object(console_api, "renew_serious_event_mode", return_value=renewed_north):
                client = TestClient(app_mod.app)
                r_ren = client.post(
                    f"/api/console/send-posture/serious-event/{MODE_NORTH_ID}/renew",
                    json={"reason": "Renewed north drill", "ttl_minutes": 60},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(r_ren.status_code, 200, r_ren.text)
        self.assertFalse(r_ren.json()["campus_wide_active"])
        self.assertFalse(r_ren.json()["automation_suspended"])
        self.assertEqual([e["mode_id"] for e in r_ren.json()["episodes"]], [MODE_NORTH_RENEWED_ID])
        for secret in (MODE_CAMPUS_ID, MODE_SOUTH_ID, "zone-south"):
            self.assertNotIn(secret, r_ren.text)

        # (c) stand-down zone-north while campus + zone-south remain live -> empty posture
        conn_sd = _FakeConn(episodes=[campus_ep, south_ep])

        @contextmanager
        def fake_conn_sd():
            yield conn_sd

        app_mod.app.dependency_overrides[require_operator] = lambda: op_ops
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn_sd), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn_sd), \
                    mock.patch.object(console_api, "stand_down_serious_event_mode", return_value=renewed_north):
                client = TestClient(app_mod.app)
                r_sd = client.post(
                    f"/api/console/send-posture/serious-event/{MODE_NORTH_RENEWED_ID}/stand-down",
                    json={"reason": "North drill complete"},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(r_sd.status_code, 200, r_sd.text)
        self.assertEqual(
            r_sd.json(),
            {
                "active": False,
                "campus_wide_active": False,
                "automation_suspended": False,
                "episodes": [],
                "this_seat": {
                    "posture_scope": "zone_scoped",
                    "may_activate_campus_wide": False,
                    "allowed_zones": ["bldg-aspen", "zone-north"],
                },
            },
        )


class WaveL2aOperationalGetShieldExclusion2697Tests(unittest.TestCase):
    """[P0] #2697: Ruling-140 shield exclusion across 3 emergency-handoff GET
    routes and 10 remaining operational console GET routes."""

    OPERATIONAL_GET_PATHS = (
        # 3 governed emergency-handoff GET routes
        f"/api/console/emergency-handoff/artifacts/{ARTIFACT_ID}",
        "/api/console/emergency-handoffs",
        "/api/console/emergency-handoffs?limit=notanint",
        f"/api/console/cards/{CARD_ID}/emergency-handoff",
        # 10 remaining operational console GET routes
        "/api/console/send-posture",
        "/api/console/health",
        "/api/console/quarantine",
        f"/api/console/cards/{CARD_ID}/ledger",
        f"/api/console/cards/{CARD_ID}/ledger/as-recorded?recorded_before=2026-09-01T12:00:00Z",
        f"/api/console/cards/{CARD_ID}/ledger/as-recorded",
        f"/api/console/cards/{CARD_ID}/notices",
        "/api/console/stale",
        f"/api/console/cards/{CARD_ID}/late-disposition",
        f"/api/console/cards/{CARD_ID}/holds",
        "/api/console/dispatch",
    )

    def test_all_13_operational_get_routes_forbid_both_shield_seats_with_403(self):
        for seat, op_id in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            op = _witnessed(seat, op_id)
            for path in self.OPERATIONAL_GET_PATHS:
                with self.subTest(seat=seat, path=path):
                    conn = _FakeConn()

                    @contextmanager
                    def fake_conn():
                        yield conn

                    app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                    try:
                        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                                mock.patch.object(console_api, "_conn", fake_conn), \
                                mock.patch.object(console_api, "_shield_conn", fake_conn), \
                                mock.patch.object(console_api.access, "seal",
                                                  side_effect=AssertionError("must not seal refused shield read")), \
                                mock.patch.object(governed_handoff, "read_artifact",
                                                  side_effect=AssertionError("read_artifact must not run")), \
                                mock.patch.object(governed_handoff, "read_handoffs",
                                                  side_effect=AssertionError("read_handoffs must not run")), \
                                mock.patch.object(governed_handoff, "read_card_handoff",
                                                  side_effect=AssertionError("read_card_handoff must not run")), \
                                mock.patch.object(console_api, "read_send_posture",
                                                  side_effect=AssertionError("read_send_posture must not run")), \
                                mock.patch.object(console_api, "read_quarantine",
                                                  side_effect=AssertionError("read_quarantine must not run")), \
                                mock.patch.object(console_api, "read_ledger",
                                                  side_effect=AssertionError("read_ledger must not run")), \
                                mock.patch.object(console_api, "read_ledger_as_recorded",
                                                  side_effect=AssertionError("read_ledger_as_recorded must not run")), \
                                mock.patch.object(console_api, "read_notices",
                                                  side_effect=AssertionError("read_notices must not run")), \
                                mock.patch.object(console_api, "read_stale_tasks",
                                                  side_effect=AssertionError("read_stale_tasks must not run")), \
                                mock.patch.object(console_api, "read_disposition_facts",
                                                  side_effect=AssertionError("read_disposition_facts must not run")), \
                                mock.patch.object(console_api, "read_holds",
                                                  side_effect=AssertionError("read_holds must not run")), \
                                mock.patch.object(console_api, "open_dispatch",
                                                  side_effect=AssertionError("open_dispatch must not run")):
                            client = TestClient(app_mod.app)
                            resp = client.get(path)
                    finally:
                        app_mod.app.dependency_overrides.pop(require_operator, None)
                    self.assertEqual(resp.status_code, 403, f"{seat} on {path}: {resp.text}")
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")

    def test_shield_aware_appeals_get_route_remains_intact_for_shield_seats(self):
        conn = _FakeConn()

        @contextmanager
        def fake_conn():
            yield conn

        op = _witnessed("shield-officer", OP_SHIELD_ID)
        app_mod.app.dependency_overrides[require_operator] = lambda: op
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn), \
                    mock.patch.object(console_api, "open_appeals", return_value=[]), \
                    mock.patch.object(console_api.access, "seal"):
                client = TestClient(app_mod.app)
                resp = client.get("/api/console/appeals")
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(resp.json(), {"appeals": []})

    def test_health_db_outage_fails_closed_before_shield_check_and_reports_unreachable_after(self):
        """[P1-1] Pre-shield DB outage (_conn() or _forbid_shield_seat failure)
        must fail closed with HTTP 503 for BOTH shield and operational seats
        (never 200 db_reachable=False); post-shield DB outage returns 200
        db_reachable=False."""
        @contextmanager
        def broken_conn():
            raise psycopg.OperationalError("simulated pre-shield outage")
            yield  # pragma: no cover

        for seat, op_id in (
            ("shield-officer", OP_SHIELD_ID),
            ("shield-backup", OP_BACKUP_ID),
            ("dean-rivera", OP_DEAN_ID),
        ):
            with self.subTest(phase="conn_error", seat=seat):
                op = _witnessed(seat, op_id)
                app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", broken_conn), \
                            mock.patch.object(console_api, "_shield_conn", broken_conn):
                        client = TestClient(app_mod.app)
                        resp = client.get("/api/console/health")
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 503, resp.text)
                self.assertNotIn("db_reachable", resp.text)

            with self.subTest(phase="shield_check_canceled", seat=seat):
                conn = _FakeConn()

                @contextmanager
                def ok_conn():
                    yield conn

                op = _witnessed(seat, op_id)
                app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", ok_conn), \
                            mock.patch.object(console_api, "_shield_conn", ok_conn), \
                            mock.patch.object(
                                console_api, "_forbid_shield_seat",
                                side_effect=psycopg.errors.QueryCanceled("simulated timeout"),
                            ):
                        client = TestClient(app_mod.app)
                        resp = client.get("/api/console/health")
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 503, resp.text)
                self.assertNotIn("db_reachable", resp.text)

        # Post-shield outage for cleared operational seat -> 200 db_reachable=False.
        conn_post = _FakeConn()

        @contextmanager
        def post_conn():
            yield conn_post

        op_dean = _witnessed("dean-rivera", OP_DEAN_ID)
        app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", post_conn), \
                    mock.patch.object(console_api, "_shield_conn", post_conn), \
                    mock.patch.object(
                        console_api, "health_provider",
                        side_effect=psycopg.OperationalError("simulated post-shield outage"),
                    ):
                client = TestClient(app_mod.app)
                resp = client.get("/api/console/health")
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertFalse(resp.json()["db_reachable"])

    def test_malformed_uuid_on_five_guarded_get_routes_returns_403_for_shield_seats(self):
        """[P2-1] Shield seats hitting the 5 newly-guarded UUID GET routes with
        a malformed UUID must receive 403 shield_seat before path 422
        validation, while operational seats still receive 422."""
        malformed_paths = (
            "/api/console/cards/not-a-uuid/ledger",
            "/api/console/cards/not-a-uuid/notices",
            "/api/console/cards/not-a-uuid/late-disposition",
            "/api/console/emergency-handoff/artifacts/not-a-uuid",
            "/api/console/cards/not-a-uuid/emergency-handoff",
        )
        for seat, op_id in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            op = _witnessed(seat, op_id)
            for path in malformed_paths:
                with self.subTest(seat=seat, path=path):
                    conn = _FakeConn()

                    @contextmanager
                    def fake_conn():
                        yield conn

                    app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                    try:
                        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                                mock.patch.object(console_api, "_conn", fake_conn), \
                                mock.patch.object(console_api, "_shield_conn", fake_conn):
                            client = TestClient(app_mod.app)
                            resp = client.get(path)
                    finally:
                        app_mod.app.dependency_overrides.pop(require_operator, None)
                    self.assertEqual(resp.status_code, 403, f"{seat} on {path}: {resp.text}")
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")

        # Control: non-shield operational seat still gets 422 on malformed UUIDs.
        op_dean = _witnessed("dean-rivera", OP_DEAN_ID)
        for path in malformed_paths:
            with self.subTest(seat="dean-rivera", path=path):
                conn = _FakeConn()

                @contextmanager
                def fake_conn():
                    yield conn

                app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn):
                        client = TestClient(app_mod.app)
                        resp = client.get(path)
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 422, f"dean-rivera on {path}: {resp.text}")


class WaveL2aSeriousEventBoundaryAndCheckViolationTests(unittest.TestCase):
    """[P1] #2696 & [P0] #2683: U2f non-reflection, pre-auth 422-vs-403 oracle,
    DB clock_timestamp() skew resilience, and CheckViolation HTTP translation."""

    def test_pre_auth_422_vs_403_role_oracle_eliminated_for_shield_and_non_approver(self):
        bad_bodies = (
            {},
            {"reason": ""},
            {"reason": "   "},
            {"reason": "\u2800"},
            {"reason": "ok", "ttl_minutes": 999},
            {"reason": "ok", "scope_zone": "bad zone"},
            {"reason": "ok", "actor_ref": "spoof"},
        )
        endpoints = (
            "/api/console/send-posture/serious-event/activate",
            f"/api/console/send-posture/serious-event/{MODE_CAMPUS_ID}/renew",
            "/api/console/send-posture/serious-event/not-a-uuid-oracle/renew",
            f"/api/console/send-posture/serious-event/{MODE_CAMPUS_ID}/stand-down",
            "/api/console/send-posture/serious-event/not-a-uuid-oracle/stand-down",
        )
        for seat, op_id, expect_shield in (
            ("shield-officer", OP_SHIELD_ID, True),
            ("shield-backup", OP_BACKUP_ID, True),
            ("r-okafor", OP_ONCALL_ID, False),
        ):
            op = _witnessed(seat, op_id)
            for path in endpoints:
                for body in bad_bodies:
                    with self.subTest(seat=seat, path=path, body=body):
                        conn = _FakeConn()

                        @contextmanager
                        def fake_conn():
                            yield conn

                        app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                        try:
                            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                                    mock.patch.object(console_api, "_conn", fake_conn), \
                                    mock.patch.object(console_api, "_shield_conn", fake_conn):
                                client = TestClient(app_mod.app)
                                resp = client.post(path, json=body)
                        finally:
                            app_mod.app.dependency_overrides.pop(require_operator, None)
                        self.assertEqual(resp.status_code, 403, f"{seat} {path} {body}: {resp.text}")
                        if expect_shield:
                            self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                        self.assertNotIn("not-a-uuid-oracle", resp.text)
                        self.assertNotIn("bad zone", resp.text)

    def test_zone_scoped_approver_unauthorized_scope_returns_403_even_with_invisible_reason(self):
        op_ops = _witnessed("ops-lead", OP_OPS_ID)
        for bad_scope in (None, "zone-south"):
            with self.subTest(scope_zone=bad_scope):
                conn = _FakeConn()

                @contextmanager
                def fake_conn():
                    yield conn

                app_mod.app.dependency_overrides[require_operator] = lambda: op_ops
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn):
                        client = TestClient(app_mod.app)
                        resp = client.post(
                            "/api/console/send-posture/serious-event/activate",
                            json={"reason": "   ", "ttl_minutes": 30, "scope_zone": bad_scope},
                        )
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 403, resp.text)
                self.assertNotIn("zone-south", resp.text)

        # Control: authorized scope_zone with invisible reason returns static value-free 422.
        conn_ok = _FakeConn()

        @contextmanager
        def fake_conn_ok():
            yield conn_ok

        app_mod.app.dependency_overrides[require_operator] = lambda: op_ops
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn_ok), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn_ok):
                client = TestClient(app_mod.app)
                resp = client.post(
                    "/api/console/send-posture/serious-event/activate",
                    json={"reason": "\u2800", "ttl_minutes": 30, "scope_zone": "zone-north"},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(resp.status_code, 422, resp.text)
        self.assertNotIn("zone-north", resp.text)

    def test_u2f_non_reflection_on_malformed_uuid_and_domain_errors(self):
        op_dean = _witnessed("dean-rivera", OP_DEAN_ID)
        probe_uuid = "xss-probe-not-a-uuid-9876"
        probe_zone = "bad zone sentinel-probe"
        probe_ts = "2026-09-01T12:34:56+00:00"

        for suffix in ("renew", "stand-down"):
            with self.subTest(malformed_uuid=suffix):
                conn = _FakeConn()

                @contextmanager
                def fake_conn():
                    yield conn

                app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn):
                        client = TestClient(app_mod.app)
                        resp = client.post(
                            f"/api/console/send-posture/serious-event/{probe_uuid}/{suffix}",
                            json={"reason": "Fictional renewal reason"},
                        )
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 422, resp.text)
                self.assertNotIn(probe_uuid, resp.text)

        # Invalid scope_zone 422 never echoes scope_zone.
        conn_z = _FakeConn()

        @contextmanager
        def fake_conn_z():
            yield conn_z

        app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn_z), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn_z):
                client = TestClient(app_mod.app)
                r_zone = client.post(
                    "/api/console/send-posture/serious-event/activate",
                    json={"reason": "Fictional activation", "ttl_minutes": 30, "scope_zone": probe_zone},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(r_zone.status_code, 422, r_zone.text)
        self.assertNotIn(probe_zone, r_zone.text)

        # Refused 409 never echoes mode_id, scope_zone, or server timestamps.
        conn_ref = _FakeConn()

        @contextmanager
        def fake_conn_ref():
            yield conn_ref

        app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn_ref), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn_ref), \
                    mock.patch.object(
                        console_api, "activate_serious_event_mode",
                        side_effect=se.SeriousEventRefused(
                            f"serious-event mode {MODE_CAMPUS_ID!r} is already live "
                            f"for scope 'zone-south' until {probe_ts}"
                        ),
                    ):
                client = TestClient(app_mod.app)
                r_ref = client.post(
                    "/api/console/send-posture/serious-event/activate",
                    json={"reason": "Fictional activation", "ttl_minutes": 30},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(r_ref.status_code, 409, r_ref.text)
        for secret in (MODE_CAMPUS_ID, "zone-south", probe_ts):
            self.assertNotIn(secret, r_ref.text)

    def test_clock_skew_uses_db_clock_timestamp_and_maps_residual_ordering_to_static_409(self):
        op_dean = _witnessed("dean-rivera", OP_DEAN_ID)
        t_db_1 = BASE_CLOCK + timedelta(minutes=10)
        t_db_2 = BASE_CLOCK + timedelta(minutes=10, seconds=1)
        ep_new = _episode(
            mode_id=MODE_NORTH_RENEWED_ID,
            scope_zone=None,
            activated_at=t_db_2,
            supersedes_mode_id=MODE_CAMPUS_ID,
        )

        # (a) Same-tick race on renew: first call sees clock-ordering SeriousEventError,
        # re-reads DB clock_timestamp() which advanced, retries once and succeeds 200.
        seen_nows: list[datetime] = []

        def renew_once_then_succeed(conn, **kwargs):
            seen_nows.append(kwargs["now"])
            if len(seen_nows) == 1:
                raise se.SeriousEventError(
                    f"renewal clock {kwargs['now'].isoformat()} must be strictly later "
                    f"than episode activated_at {t_db_1.isoformat()}"
                )
            return ep_new

        conn_retry = _FakeConn(episodes=[ep_new], clock_seq=[t_db_1, t_db_2])

        @contextmanager
        def fake_conn_retry():
            yield conn_retry

        # Even if Python's datetime.now() is skewed 2 hours backwards, DB clock_timestamp() wins!
        skewed_past = BASE_CLOCK - timedelta(hours=2)

        class _SkewedClock(datetime):
            @classmethod
            def now(cls, tz=None):
                return skewed_past if tz is None else skewed_past.astimezone(tz)

        app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn_retry), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn_retry), \
                    mock.patch.object(console_api, "datetime", _SkewedClock), \
                    mock.patch.object(console_api, "renew_serious_event_mode", side_effect=renew_once_then_succeed):
                client = TestClient(app_mod.app)
                r_ok = client.post(
                    f"/api/console/send-posture/serious-event/{MODE_CAMPUS_ID}/renew",
                    json={"reason": "Retry after same-tick DB clock", "ttl_minutes": 60},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(r_ok.status_code, 200, r_ok.text)
        self.assertEqual(seen_nows, [t_db_1, t_db_2])

        # (b) Residual clock-ordering conflict on renew & stand-down -> static value-free 409, NEVER 422!
        future_ts = "2099-01-01T00:00:00+00:00"
        for action, fn_name, url, payload in (
            (
                "renew",
                "renew_serious_event_mode",
                f"/api/console/send-posture/serious-event/{MODE_CAMPUS_ID}/renew",
                {"reason": "Clock conflict renew", "ttl_minutes": 60},
            ),
            (
                "stand-down",
                "stand_down_serious_event_mode",
                f"/api/console/send-posture/serious-event/{MODE_CAMPUS_ID}/stand-down",
                {"reason": "Clock conflict stand-down"},
            ),
        ):
            with self.subTest(clock_conflict=action):
                conn_cc = _FakeConn(clock_seq=[t_db_1, t_db_1])

                @contextmanager
                def fake_conn_cc():
                    yield conn_cc

                app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn_cc), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn_cc), \
                            mock.patch.object(
                                console_api,
                                fn_name,
                                side_effect=se.SeriousEventError(
                                    f"clock {t_db_1.isoformat()} precedes activated_at {future_ts}"
                                ),
                            ):
                        client = TestClient(app_mod.app)
                        resp = client.post(url, json=payload)
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 409, resp.text)
                self.assertNotIn(future_ts, resp.text)
                self.assertNotIn(t_db_1.isoformat(), resp.text)

    def test_check_violation_translated_to_static_403_or_409_never_500(self):
        """[P0] #2683: psycopg.errors.CheckViolation on all 3 serious-event POST
        endpoints translates to static value-free 403 or 409, never 500."""
        op_dean = _witnessed("dean-rivera", OP_DEAN_ID)
        routes = (
            (
                "activate",
                "activate_serious_event_mode",
                "/api/console/send-posture/serious-event/activate",
                {"reason": "CheckViolation probe", "ttl_minutes": 30},
            ),
            (
                "renew",
                "renew_serious_event_mode",
                f"/api/console/send-posture/serious-event/{MODE_CAMPUS_ID}/renew",
                {"reason": "CheckViolation probe", "ttl_minutes": 30},
            ),
            (
                "stand-down",
                "stand_down_serious_event_mode",
                f"/api/console/send-posture/serious-event/{MODE_CAMPUS_ID}/stand-down",
                {"reason": "CheckViolation probe"},
            ),
        )
        violations = (
            (
                "shield_race",
                _fake_check_violation(
                    "shield seats (shield_officer, shield_backup) are excluded from serious-event mode authority (Ruling 140)"
                ),
                403,
                True,
            ),
            (
                "role_revoked_race",
                _fake_check_violation(
                    "activated_by must be an active campus seat holding approver authority for the requested scope_zone"
                ),
                403,
                False,
            ),
            (
                "ended_by_race",
                _fake_check_violation(
                    "ended_by must be an active campus seat holding approver authority for the episode scope_zone"
                ),
                403,
                False,
            ),
            (
                "causal_constraint_race",
                _fake_check_violation(
                    'new row for relation "serious_event_modes" violates check constraint "serious_event_modes_end_is_causal"',
                    constraint_name="serious_event_modes_end_is_causal",
                ),
                409,
                False,
            ),
            (
                "already_ended_trigger_race",
                _fake_check_violation(
                    "an ended serious-event mode episode is frozen forever"
                ),
                409,
                False,
            ),
        )
        for route_label, fn_name, url, payload in routes:
            for v_label, exc, expected_status, expect_shield in violations:
                with self.subTest(route=route_label, violation=v_label):
                    conn = _FakeConn()

                    @contextmanager
                    def fake_conn():
                        yield conn

                    app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
                    try:
                        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                                mock.patch.object(console_api, "_conn", fake_conn), \
                                mock.patch.object(console_api, "_shield_conn", fake_conn), \
                                mock.patch.object(console_api, fn_name, side_effect=exc):
                            client = TestClient(app_mod.app, raise_server_exceptions=False)
                            resp = client.post(url, json=payload)
                    finally:
                        app_mod.app.dependency_overrides.pop(require_operator, None)
                    self.assertEqual(resp.status_code, expected_status, resp.text)
                    if expect_shield:
                        self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                    for raw_pg in ("serious_event_modes_end_is_causal", "new row for relation", "frozen forever"):
                        self.assertNotIn(raw_pg, resp.text)

    def test_non_shield_unauthorized_error_never_misclassified_as_shield_seat(self):
        """[P1-2] SeriousEventUnauthorized raised by _require_any_serious_event_role()
        ('... shield seats excluded by Ruling 140') or require_serious_event_authority()
        for a revoked/deactivated/non-approver operational seat must translate to
        403 _SERIOUS_EVENT_FORBIDDEN, NEVER 403 shield_seat."""
        op_ops = _witnessed("ops-lead", OP_OPS_ID)
        non_shield_msg = (
            "seat 'ops-lead' does not hold active serious-event authority "
            "(approver; shield seats excluded by Ruling 140)"
        )
        scope_msg = (
            "seat 'ops-lead' does not hold active authority (approver) for zone 'zone-north'"
        )
        shield_msg = (
            "seat 'shield-officer' holds a shield role (shield_officer, shield_backup) "
            "and is excluded from serious-event mode authority by Ruling 140"
        )
        cases = (
            (
                "activate-non-shield",
                "activate_serious_event_mode",
                "/api/console/send-posture/serious-event/activate",
                {"reason": "Mid-flight revocation probe", "ttl_minutes": 30, "scope_zone": "zone-north"},
                scope_msg,
                False,
            ),
            (
                "renew-non-shield-any-role",
                "renew_serious_event_mode",
                f"/api/console/send-posture/serious-event/{MODE_NORTH_ID}/renew",
                {"reason": "Mid-flight deactivation probe", "ttl_minutes": 30},
                non_shield_msg,
                False,
            ),
            (
                "stand-down-non-shield-any-role",
                "stand_down_serious_event_mode",
                f"/api/console/send-posture/serious-event/{MODE_NORTH_ID}/stand-down",
                {"reason": "Mid-flight deactivation probe"},
                non_shield_msg,
                False,
            ),
            (
                "activate-shield-race",
                "activate_serious_event_mode",
                "/api/console/send-posture/serious-event/activate",
                {"reason": "Concurrent shield promotion probe", "ttl_minutes": 30, "scope_zone": "zone-north"},
                shield_msg,
                True,
            ),
        )
        for label, fn_name, url, payload, msg, expect_shield in cases:
            with self.subTest(case=label):
                conn = _FakeConn()

                @contextmanager
                def fake_conn():
                    yield conn

                app_mod.app.dependency_overrides[require_operator] = lambda: op_ops
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", fake_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_conn), \
                            mock.patch.object(
                                console_api,
                                fn_name,
                                side_effect=se.SeriousEventUnauthorized(msg),
                            ):
                        client = TestClient(app_mod.app)
                        resp = client.post(url, json=payload)
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 403, resp.text)
                if expect_shield:
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                else:
                    self.assertEqual(resp.json()["detail"], console_api._SERIOUS_EVENT_FORBIDDEN)
                    self.assertNotIn("shield_seat", resp.text)


class WaveL2aAttestAndRideBackOrdering2719Tests(unittest.TestCase):
    """[P1] #2719: _forbid_shield_seat must run BEFORE has_visible_character()
    in console_attest_verification and console_approve_ride_back."""

    def test_shield_seats_submitting_invisible_text_get_403_not_422(self):
        rejected_values = ("   ", "\u200b", "\u2800", "", "a\nb", "\x07", "a\u202eb")
        for seat, op_id in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            op = _witnessed(seat, op_id)
            for inv in rejected_values:
                # 1. attest-verification with invisible evidence
                with self.subTest(route="attest-evidence", seat=seat, inv=repr(inv)):
                    conn = _FakeConn()

                    @contextmanager
                    def fake_conn():
                        yield conn

                    app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                    try:
                        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                                mock.patch.object(console_api, "_conn", fake_conn), \
                                mock.patch.object(console_api, "_shield_conn", fake_conn), \
                                mock.patch.object(
                                    console_api, "attest_verification",
                                    side_effect=AssertionError("attest_verification must not run"),
                                ):
                            client = TestClient(app_mod.app)
                            resp = client.post(
                                f"/api/console/cards/{CARD_ID}/attest-verification",
                                json={"reason_code": VALID_ATTEST_CODE, "evidence": inv},
                            )
                    finally:
                        app_mod.app.dependency_overrides.pop(require_operator, None)
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")

                # 2. attest-verification with valid evidence + invisible override_reason
                with self.subTest(route="attest-override", seat=seat, inv=repr(inv)):
                    conn = _FakeConn()

                    @contextmanager
                    def fake_conn():
                        yield conn

                    app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                    try:
                        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                                mock.patch.object(console_api, "_conn", fake_conn), \
                                mock.patch.object(console_api, "_shield_conn", fake_conn), \
                                mock.patch.object(
                                    console_api, "attest_verification",
                                    side_effect=AssertionError("attest_verification must not run"),
                                ):
                            client = TestClient(app_mod.app)
                            resp = client.post(
                                f"/api/console/cards/{CARD_ID}/attest-verification",
                                json={
                                    "reason_code": VALID_ATTEST_CODE,
                                    "evidence": "Fictional functional check passed",
                                    "override_reason": inv,
                                },
                            )
                    finally:
                        app_mod.app.dependency_overrides.pop(require_operator, None)
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")

                # 3. ride-back with invisible reason
                with self.subTest(route="ride-back", seat=seat, inv=repr(inv)):
                    conn = _FakeConn()

                    @contextmanager
                    def fake_conn():
                        yield conn

                    app_mod.app.dependency_overrides[require_operator] = lambda _op=op: _op
                    try:
                        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                                mock.patch.object(console_api, "_conn", fake_conn), \
                                mock.patch.object(console_api, "_shield_conn", fake_conn), \
                                mock.patch.object(
                                    ride_back, "approve",
                                    side_effect=AssertionError("ride_back.approve must not run"),
                                ):
                            client = TestClient(app_mod.app)
                            resp = client.post(
                                f"/api/console/cards/{CARD_ID}/ride-back",
                                json={"reason": inv},
                            )
                    finally:
                        app_mod.app.dependency_overrides.pop(require_operator, None)
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")

    def test_non_shield_operator_submitting_invisible_text_still_gets_422(self):
        op_dean = _witnessed("dean-rivera", OP_DEAN_ID)
        conn = _FakeConn()

        @contextmanager
        def fake_conn():
            yield conn

        app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn):
                client = TestClient(app_mod.app)
                r1 = client.post(
                    f"/api/console/cards/{CARD_ID}/attest-verification",
                    json={"reason_code": VALID_ATTEST_CODE, "evidence": "   "},
                )
                r2 = client.post(
                    f"/api/console/cards/{CARD_ID}/attest-verification",
                    json={
                        "reason_code": VALID_ATTEST_CODE,
                        "evidence": "Fictional check passed",
                        "override_reason": "   ",
                    },
                )
                r3 = client.post(
                    f"/api/console/cards/{CARD_ID}/ride-back",
                    json={"reason": "   "},
                )
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)
        self.assertEqual(r1.status_code, 422, r1.text)
        self.assertEqual(r2.status_code, 422, r2.text)
        self.assertEqual(r3.status_code, 422, r3.text)

    def test_attest_poisoned_reason_code_leaves_handler_conn_uncalled_and_refuses_shield_seat(self):
        """Regression guard for `_shield_conn` split: poisoned `AttestIn.reason_code`
        (NUL / lone surrogate) must return 422 for operational seats without
        opening `console_api._conn()`, and must still return 403 `shield_seat`
        for shield seats before body validation."""
        for label, raw_body in (
            ("nul", b'{"reason_code": "verified\\u0000bad", "evidence": "Fictional check"}'),
            ("surrogate", b'{"reason_code": "verified\\ud800bad", "evidence": "Fictional check"}'),
        ):
            with self.subTest(role="operational", poisoned=label):
                op_dean = _witnessed("dean-rivera", OP_DEAN_ID)
                shield_conn = _FakeConn()
                handler_conn = mock.MagicMock()

                @contextmanager
                def fake_shield_conn():
                    yield shield_conn

                app_mod.app.dependency_overrides[require_operator] = lambda: op_dean
                try:
                    with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                            mock.patch.object(console_api, "_conn", handler_conn), \
                            mock.patch.object(console_api, "_shield_conn", fake_shield_conn):
                        client = TestClient(app_mod.app)
                        resp = client.post(
                            f"/api/console/cards/{CARD_ID}/attest-verification",
                            content=raw_body,
                            headers={"content-type": "application/json"},
                        )
                finally:
                    app_mod.app.dependency_overrides.pop(require_operator, None)
                self.assertEqual(resp.status_code, 422, resp.text)
                self.assertFalse(handler_conn.called)

            for seat, op_id in (
                ("shield-officer", OP_SHIELD_ID),
                ("shield-backup", OP_BACKUP_ID),
            ):
                with self.subTest(role=seat, poisoned=label):
                    op_shield = _witnessed(seat, op_id)
                    shield_conn = _FakeConn()
                    handler_conn = mock.MagicMock()

                    @contextmanager
                    def fake_shield_conn():
                        yield shield_conn

                    app_mod.app.dependency_overrides[require_operator] = lambda _op=op_shield: _op
                    try:
                        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                                mock.patch.object(console_api, "_conn", handler_conn), \
                                mock.patch.object(console_api, "_shield_conn", fake_shield_conn):
                            client = TestClient(app_mod.app)
                            resp = client.post(
                                f"/api/console/cards/{CARD_ID}/attest-verification",
                                content=raw_body,
                                headers={"content-type": "application/json"},
                            )
                    finally:
                        app_mod.app.dependency_overrides.pop(require_operator, None)
                    self.assertEqual(resp.status_code, 403, resp.text)
                    self.assertEqual(resp.json()["detail"]["code"], "shield_seat")
                    self.assertFalse(handler_conn.called)


if __name__ == "__main__":
    unittest.main()
