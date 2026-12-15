"""Zero-DB red-first regression suite for Batch 49C-2 (#3093):
Serious-event posture seat-scope truthfulness & concealment.

Verifies:
  1. `SeriousEventSeatScope` (`extra="forbid"`) and `SeriousEventPosture.this_seat`
     are populated strictly from `authorized_serious_event_scopes(...)` whenever
     `actor_ref` is provided (`campus_wide`, `zone_scoped` with deterministically
     sorted `allowed_zones`, and `none`).
  2. `actor_ref=None` retains `this_seat=None` for backwards-compatible direct
     calls.
  3. Critical security invariant: `this_seat` depends ONLY on the caller's own
     `operator_roles`, NEVER on live episodes — preserving `_FLAT_MISS_SERIOUS_EVENT`
     concealment 100% (byte-for-byte identical responses for non-approvers and
     zone-scoped approvers regardless of live campus-wide or foreign-zone episodes).
  4. All four serious-event HTTP routes (`GET /send-posture/serious-event`,
     `POST /activate`, `POST /{mode_id}/renew`, `POST /{mode_id}/stand-down`)
     return `this_seat` accurately with zero foreign/campus episode leak.
  5. Shield seats unconditionally receive HTTP 403 `shield_seat` with zero leak.

Classified ``--no-database`` by ``road/suite.py`` (no ``db_util`` import).
Fictional data only.
"""
from __future__ import annotations

import os
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from unittest import mock

from fastapi.testclient import TestClient
from pydantic import ValidationError

from packages.spine.api import app as app_mod
from packages.spine.api import console_api
from packages.spine.api.session import WitnessedOperator, require_operator
from packages.spine.console.posture import (
    SeriousEventPosture,
    SeriousEventSeatScope,
    read_serious_event_posture,
)
from packages.spine.notify import serious_event as se

TENANT_ID = "00000000-0000-4000-8000-000000000001"
MODE_CAMPUS_ID = "44444444-4444-4444-8444-444444444401"
MODE_NORTH_ID = "44444444-4444-4444-8444-444444444402"
MODE_SOUTH_ID = "44444444-4444-4444-8444-444444444403"
MODE_NORTH_RENEWED_ID = "44444444-4444-4444-8444-444444444404"

OP_DEAN_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb1"
OP_OPS_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb2"
OP_SOLO_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb3"
OP_BOTH_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb4"
OP_ONCALL_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb5"
OP_SHIELD_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb6"
OP_BACKUP_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb7"
OP_RETIRED_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbb8"

BASE_CLOCK = datetime(2026, 12, 15, 10, 0, 0, tzinfo=timezone.utc)


def _witnessed(handle: str, operator_id: str) -> WitnessedOperator:
    return WitnessedOperator(
        operator_id=operator_id,
        handle=handle,
        display_name=f"Fictional {handle}",
        tenant_id=TENANT_ID,
        campus="meridian-ridge",
    )


def _directory() -> dict[str, dict]:
    return {
        "dean-rivera": {
            "operator_id": OP_DEAN_ID,
            "active": True,
            "shield": False,
            "approver_zones": [None],
        },
        "ops-lead": {
            "operator_id": OP_OPS_ID,
            "active": True,
            "shield": False,
            # Deliberately unsorted order to prove deterministic sorting.
            "approver_zones": ["zone-north", "bldg-cedar", "bldg-aspen"],
        },
        "north-solo": {
            "operator_id": OP_SOLO_ID,
            "active": True,
            "shield": False,
            "approver_zones": ["zone-north"],
        },
        "dual-grant": {
            "operator_id": OP_BOTH_ID,
            "active": True,
            "shield": False,
            # Both campus-wide (None) and zoned grant -> campus_wide wins cleanly.
            "approver_zones": ["zone-north", None],
        },
        "r-okafor": {
            "operator_id": OP_ONCALL_ID,
            "active": True,
            "shield": False,
            "approver_zones": [],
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
            "operator_id": OP_RETIRED_ID,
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
    reason: str = "Fictional serious-event drill",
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
            self._rows = [(self._state["clock"],)]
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
        raise AssertionError(f"Unexpected SQL in Batch 49C-2 fake cursor: {compact}")

    def fetchone(self):
        return self._rows[0] if self._rows else None

    def fetchall(self):
        return list(self._rows)


class _FakeConn:
    def __init__(
        self,
        *,
        episodes: list[se.SeriousEventEpisode] | None = None,
        clock: datetime = BASE_CLOCK + timedelta(minutes=5),
    ):
        self.state = {
            "directory": _directory(),
            "episodes": list(episodes or []),
            "clock": clock,
            "session_tenant": TENANT_ID,
        }

    def cursor(self):
        return _FakeCursor(self.state)

    @contextmanager
    def transaction(self):
        yield


class Batch49c2SeriousEventSeatScope3093Tests(unittest.TestCase):
    """[P1] #3093: Honest seat-scoped serious-event posture without leaking foreign episodes."""

    def _three_episodes(self) -> list[se.SeriousEventEpisode]:
        return [
            _episode(mode_id=MODE_CAMPUS_ID, scope_zone=None, reason="Campus-wide sentinel alpha"),
            _episode(mode_id=MODE_NORTH_ID, scope_zone="zone-north", activated_by="ops-lead", reason="North-zone drill"),
            _episode(mode_id=MODE_SOUTH_ID, scope_zone="zone-south", reason="South-zone sentinel beta"),
        ]

    def _call_as(
        self,
        op: WitnessedOperator,
        episodes: list[se.SeriousEventEpisode],
        method: str,
        path: str,
        *,
        json_body: dict | None = None,
        extra_patches: list | None = None,
    ):
        conn = _FakeConn(episodes=episodes)

        @contextmanager
        def fake_conn():
            yield conn

        app_mod.app.dependency_overrides[require_operator] = lambda: op
        try:
            with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": TENANT_ID}), \
                    mock.patch.object(console_api, "_conn", fake_conn), \
                    mock.patch.object(console_api, "_shield_conn", fake_conn):
                patches = extra_patches or []
                for p in patches:
                    p.start()
                try:
                    client = TestClient(app_mod.app)
                    if method == "GET":
                        return client.get(path)
                    return client.post(path, json=json_body)
                finally:
                    for p in reversed(patches):
                        p.stop()
        finally:
            app_mod.app.dependency_overrides.pop(require_operator, None)

    def test_seat_scope_model_forbids_extra_fields(self):
        scope = SeriousEventSeatScope(
            posture_scope="zone_scoped",
            may_activate_campus_wide=False,
            allowed_zones=["bldg-aspen", "zone-north"],
        )
        self.assertEqual(scope.posture_scope, "zone_scoped")
        self.assertFalse(scope.may_activate_campus_wide)
        self.assertEqual(scope.allowed_zones, ["bldg-aspen", "zone-north"])
        with self.assertRaises(ValidationError):
            SeriousEventSeatScope(
                posture_scope="none",
                may_activate_campus_wide=False,
                allowed_zones=[],
                unexpected="forbidden",
            )

    def test_read_serious_event_posture_populates_this_seat_for_all_scopes(self):
        episodes = self._three_episodes()
        at = BASE_CLOCK + timedelta(minutes=5)

        # Backwards compatible direct call without actor_ref -> this_seat is None
        p_sys = read_serious_event_posture(_FakeConn(episodes=episodes), tenant_id=TENANT_ID, now=at)
        self.assertIsNone(p_sys.this_seat)
        self.assertTrue(p_sys.campus_wide_active)
        self.assertEqual(len(p_sys.episodes), 3)

        # Campus-wide approver -> campus_wide, may_activate_campus_wide=True, allowed_zones=[]
        p_dean = read_serious_event_posture(
            _FakeConn(episodes=episodes), tenant_id=TENANT_ID, now=at, actor_ref="dean-rivera",
        )
        self.assertEqual(
            p_dean.this_seat,
            SeriousEventSeatScope(
                posture_scope="campus_wide",
                may_activate_campus_wide=True,
                allowed_zones=[],
            ),
        )
        self.assertTrue(p_dean.active)
        self.assertTrue(p_dean.campus_wide_active)
        self.assertTrue(p_dean.automation_suspended)
        self.assertEqual(len(p_dean.episodes), 3)

        # Dual grant (campus-wide + zoned) -> campus_wide wins cleanly with empty allowed_zones
        p_dual = read_serious_event_posture(
            _FakeConn(episodes=episodes), tenant_id=TENANT_ID, now=at, actor_ref="dual-grant",
        )
        self.assertEqual(
            p_dual.this_seat,
            SeriousEventSeatScope(
                posture_scope="campus_wide",
                may_activate_campus_wide=True,
                allowed_zones=[],
            ),
        )

        # Multi-zone approver -> zone_scoped, deterministically sorted allowed_zones
        p_ops = read_serious_event_posture(
            _FakeConn(episodes=episodes), tenant_id=TENANT_ID, now=at, actor_ref="ops-lead",
        )
        self.assertEqual(
            p_ops.this_seat,
            SeriousEventSeatScope(
                posture_scope="zone_scoped",
                may_activate_campus_wide=False,
                allowed_zones=["bldg-aspen", "bldg-cedar", "zone-north"],
            ),
        )
        self.assertTrue(p_ops.active)
        self.assertFalse(p_ops.campus_wide_active)
        self.assertFalse(p_ops.automation_suspended)
        self.assertEqual([ep.mode_id for ep in p_ops.episodes], [MODE_NORTH_ID])

        # Single-zone approver -> zone_scoped with single zone
        p_solo = read_serious_event_posture(
            _FakeConn(episodes=episodes), tenant_id=TENANT_ID, now=at, actor_ref="north-solo",
        )
        self.assertEqual(
            p_solo.this_seat,
            SeriousEventSeatScope(
                posture_scope="zone_scoped",
                may_activate_campus_wide=False,
                allowed_zones=["zone-north"],
            ),
        )

        # Non-approver, inactive approver, shield seat, non-canonical handle -> posture_scope="none"
        for handle in ("r-okafor", "retired-approver", "shield-officer", "shield-backup", "NOT A HANDLE"):
            with self.subTest(handle=handle):
                p_none = read_serious_event_posture(
                    _FakeConn(episodes=episodes), tenant_id=TENANT_ID, now=at, actor_ref=handle,
                )
                self.assertEqual(
                    p_none,
                    SeriousEventPosture(
                        active=False,
                        campus_wide_active=False,
                        automation_suspended=False,
                        episodes=[],
                        this_seat=SeriousEventSeatScope(
                            posture_scope="none",
                            may_activate_campus_wide=False,
                            allowed_zones=[],
                        ),
                    ),
                )

    def test_concealment_invariance_zero_episode_leak_for_non_approver_and_zone_scoped(self):
        """this_seat depends ONLY on operator_roles, NEVER on live episodes:
        responses are byte-for-byte identical whether foreign/campus episodes exist or not."""
        campus_and_south = [
            _episode(mode_id=MODE_CAMPUS_ID, scope_zone=None, reason="Campus-wide sentinel alpha"),
            _episode(mode_id=MODE_SOUTH_ID, scope_zone="zone-south", reason="South-zone sentinel beta"),
        ]

        # Non-approver: 0 live episodes vs live campus-wide + zoned episodes -> byte-for-byte identical
        op_oncall = _witnessed("r-okafor", OP_ONCALL_ID)
        r_nc_empty = self._call_as(op_oncall, [], "GET", "/api/console/send-posture/serious-event")
        r_nc_live = self._call_as(op_oncall, self._three_episodes(), "GET", "/api/console/send-posture/serious-event")
        self.assertEqual(r_nc_empty.status_code, 200, r_nc_empty.text)
        self.assertEqual(r_nc_live.status_code, 200, r_nc_live.text)
        self.assertEqual(r_nc_empty.text, r_nc_live.text)
        self.assertEqual(
            r_nc_live.json(),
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
        for secret in (MODE_CAMPUS_ID, MODE_NORTH_ID, MODE_SOUTH_ID, "zone-south", "sentinel alpha"):
            self.assertNotIn(secret, r_nc_live.text)

        # Zone-scoped approver: 0 live episodes vs live campus-wide + foreign zone-south -> byte-for-byte identical
        op_ops = _witnessed("ops-lead", OP_OPS_ID)
        r_ops_empty = self._call_as(op_ops, [], "GET", "/api/console/send-posture/serious-event")
        r_ops_foreign = self._call_as(op_ops, campus_and_south, "GET", "/api/console/send-posture/serious-event")
        self.assertEqual(r_ops_empty.status_code, 200, r_ops_empty.text)
        self.assertEqual(r_ops_foreign.status_code, 200, r_ops_foreign.text)
        self.assertEqual(r_ops_empty.text, r_ops_foreign.text)
        self.assertEqual(
            r_ops_foreign.json(),
            {
                "active": False,
                "campus_wide_active": False,
                "automation_suspended": False,
                "episodes": [],
                "this_seat": {
                    "posture_scope": "zone_scoped",
                    "may_activate_campus_wide": False,
                    "allowed_zones": ["bldg-aspen", "bldg-cedar", "zone-north"],
                },
            },
        )
        for secret in (MODE_CAMPUS_ID, MODE_SOUTH_ID, "zone-south", "sentinel alpha", "sentinel beta"):
            self.assertNotIn(secret, r_ops_foreign.text)

    def test_all_four_http_routes_populate_this_seat_and_preserve_concealment(self):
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
        expected_ops_seat = {
            "posture_scope": "zone_scoped",
            "may_activate_campus_wide": False,
            "allowed_zones": ["bldg-aspen", "bldg-cedar", "zone-north"],
        }

        # 1. GET
        r_get = self._call_as(op_ops, [campus_ep, north_ep, south_ep], "GET", "/api/console/send-posture/serious-event")
        self.assertEqual(r_get.status_code, 200, r_get.text)
        self.assertEqual(r_get.json()["this_seat"], expected_ops_seat)
        self.assertEqual([e["mode_id"] for e in r_get.json()["episodes"]], [MODE_NORTH_ID])
        for secret in (MODE_CAMPUS_ID, MODE_SOUTH_ID, "zone-south", "sentinel alpha"):
            self.assertNotIn(secret, r_get.text)

        # 2. POST /activate (zone-north succeeds; blank campus-wide rejected 403)
        r_act_cw = self._call_as(
            op_ops,
            [campus_ep, south_ep],
            "POST",
            "/api/console/send-posture/serious-event/activate",
            json_body={"reason": "Blank scope attempt", "ttl_minutes": 30, "scope_zone": None},
        )
        self.assertEqual(r_act_cw.status_code, 403, r_act_cw.text)

        r_act = self._call_as(
            op_ops,
            [campus_ep, north_ep, south_ep],
            "POST",
            "/api/console/send-posture/serious-event/activate",
            json_body={"reason": "North drill", "ttl_minutes": 60, "scope_zone": "zone-north"},
            extra_patches=[mock.patch.object(console_api, "activate_serious_event_mode", return_value=north_ep)],
        )
        self.assertEqual(r_act.status_code, 200, r_act.text)
        self.assertEqual(r_act.json()["this_seat"], expected_ops_seat)
        self.assertEqual([e["mode_id"] for e in r_act.json()["episodes"]], [MODE_NORTH_ID])
        for secret in (MODE_CAMPUS_ID, MODE_SOUTH_ID, "zone-south"):
            self.assertNotIn(secret, r_act.text)

        # 3. POST /{mode_id}/renew
        r_ren = self._call_as(
            op_ops,
            [campus_ep, renewed_north, south_ep],
            "POST",
            f"/api/console/send-posture/serious-event/{MODE_NORTH_ID}/renew",
            json_body={"reason": "Renew north drill", "ttl_minutes": 60},
            extra_patches=[mock.patch.object(console_api, "renew_serious_event_mode", return_value=renewed_north)],
        )
        self.assertEqual(r_ren.status_code, 200, r_ren.text)
        self.assertEqual(r_ren.json()["this_seat"], expected_ops_seat)
        self.assertEqual([e["mode_id"] for e in r_ren.json()["episodes"]], [MODE_NORTH_RENEWED_ID])
        for secret in (MODE_CAMPUS_ID, MODE_SOUTH_ID, "zone-south"):
            self.assertNotIn(secret, r_ren.text)

        # 4. POST /{mode_id}/stand-down
        r_sd = self._call_as(
            op_ops,
            [campus_ep, south_ep],
            "POST",
            f"/api/console/send-posture/serious-event/{MODE_NORTH_RENEWED_ID}/stand-down",
            json_body={"reason": "North drill complete"},
            extra_patches=[mock.patch.object(console_api, "stand_down_serious_event_mode", return_value=renewed_north)],
        )
        self.assertEqual(r_sd.status_code, 200, r_sd.text)
        self.assertEqual(
            r_sd.json(),
            {
                "active": False,
                "campus_wide_active": False,
                "automation_suspended": False,
                "episodes": [],
                "this_seat": expected_ops_seat,
            },
        )

        # Campus-wide approver GET carries campus_wide this_seat and full posture
        op_dean = _witnessed("dean-rivera", OP_DEAN_ID)
        r_dean = self._call_as(op_dean, [campus_ep, north_ep, south_ep], "GET", "/api/console/send-posture/serious-event")
        self.assertEqual(r_dean.status_code, 200, r_dean.text)
        self.assertEqual(
            r_dean.json()["this_seat"],
            {
                "posture_scope": "campus_wide",
                "may_activate_campus_wide": True,
                "allowed_zones": [],
            },
        )
        self.assertTrue(r_dean.json()["campus_wide_active"])
        self.assertTrue(r_dean.json()["automation_suspended"])

    def test_shield_seats_receive_403_with_zero_leak(self):
        episodes = self._three_episodes()
        for handle, op_id in (("shield-officer", OP_SHIELD_ID), ("shield-backup", OP_BACKUP_ID)):
            with self.subTest(handle=handle):
                op = _witnessed(handle, op_id)
                r_get = self._call_as(op, episodes, "GET", "/api/console/send-posture/serious-event")
                self.assertEqual(r_get.status_code, 403, r_get.text)
                self.assertEqual(r_get.json()["detail"]["code"], "shield_seat")
                for secret in (MODE_CAMPUS_ID, MODE_NORTH_ID, MODE_SOUTH_ID, "zone-south", "sentinel alpha"):
                    self.assertNotIn(secret, r_get.text)

                r_act = self._call_as(
                    op,
                    episodes,
                    "POST",
                    "/api/console/send-posture/serious-event/activate",
                    json_body={"reason": "Shield attempt", "ttl_minutes": 30},
                )
                self.assertEqual(r_act.status_code, 403, r_act.text)
                self.assertEqual(r_act.json()["detail"]["code"], "shield_seat")


if __name__ == "__main__":
    unittest.main()
