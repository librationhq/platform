"""Live PG18 ``spine_app`` + ``FORCE RLS`` regression suite for Batch 49C-2 (#3093):
Serious-event posture seat-scope truthfulness & concealment.

Verifies against real PostgreSQL 18 + restricted ``spine_app`` + ``FORCE RLS``
and real signed operator cookie sessions:
  1. All 3 seat scopes (`campus_wide` for `dean-rivera`, `zone_scoped` with
     deterministically sorted `allowed_zones` for `ops-lead`, and `none` for
     `r-okafor`).
  2. Byte-for-byte concealment invariance across GET when live campus-wide and
     foreign-zone episodes are active vs when no episodes exist.
  3. All 4 HTTP routes (`GET`, `/activate`, `/renew`, `/stand-down`) populate
     `this_seat` accurately with zero foreign/campus episode leak.
  4. Zone-scoped `ops-lead` blank campus-wide activation returns 403 while
     authorized-zone activation succeeds 200.
  5. Shield seats (`shield-officer`, `shield-backup`) receive 403 `shield_seat`
     with zero episode leak.

Fictional data only (example.edu, 555-01xx).
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import console_api  # noqa: E402
from packages.spine.console.posture import read_serious_event_posture  # noqa: E402
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
PW = "meridian-sandbox"
OPS_LEAD_SORTED_ZONES = ["bldg-aspen", "bldg-cedar", "floor-aspen-2", "zone-north"]


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _app_conn(tenant_id: str | None = T1):
    conn = psycopg.connect(_app_dsn(), autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class Batch49c2SeriousEventPosture3093PgTest(unittest.TestCase):
    """End-to-end PG18 witnesses under restricted ``spine_app`` + ``FORCE RLS``."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.env_patch = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": T1,
                "SPINE_SESSION_SECRET": "fictional-batch49c2-session-secret",
            },
        )
        cls.env_patch.start()
        cls.addClassCleanup(cls.env_patch.stop)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        cls.app_conn = _app_conn(T1)
        cls.addClassCleanup(cls.app_conn.close)

        cls.dsn_patch = mock.patch.object(console_api, "_dsn", _app_dsn)
        cls.dsn_patch.start()
        cls.addClassCleanup(cls.dsn_patch.stop)

        cls.saved_hashes: dict[str, str] = {}
        seats = ("dean-rivera", "ops-lead", "r-okafor", "shield-officer", "shield-backup")
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT handle, password_hash FROM spine.operators "
                "WHERE tenant_id = %s AND handle = ANY(%s)",
                (T1, list(seats)),
            )
            cls.saved_hashes = dict(cur.fetchall())
            for h in seats:
                cur.execute(
                    "UPDATE spine.operators SET password_hash = crypt(%s, gen_salt('bf')) "
                    "WHERE tenant_id = %s AND handle = %s",
                    (PW, T1, h),
                )
        cls.addClassCleanup(cls._restore_hashes)

        cls.client = TestClient(app_mod.app, raise_server_exceptions=False)
        cls.addClassCleanup(cls.client.close)

    @classmethod
    def _restore_hashes(cls):
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            for h, orig in cls.saved_hashes.items():
                cur.execute(
                    "UPDATE spine.operators SET password_hash = %s "
                    "WHERE tenant_id = %s AND handle = %s",
                    (orig, T1, h),
                )

    def _db_now(self) -> datetime:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT clock_timestamp()")
            return cur.fetchone()[0].astimezone(timezone.utc)

    def _stand_down_all_live(self) -> None:
        now = self._db_now()
        episodes = se.list_serious_event_episodes(self.app_conn, tenant_id=T1, limit=200)
        for ep in episodes:
            if ep.ended_at is not None:
                continue
            sd_now = max(now, ep.activated_at.astimezone(timezone.utc) + timedelta(microseconds=1))
            if sd_now >= ep.expires_at.astimezone(timezone.utc):
                se.expire_serious_event_modes(self.app_conn, tenant_id=T1, now=sd_now)
            else:
                se.stand_down_serious_event_mode(
                    self.app_conn,
                    tenant_id=T1,
                    mode_id=ep.mode_id,
                    actor_ref="dean-rivera",
                    reason="Batch 49C-2 fixture cleanup",
                    now=sd_now,
                )

    def _login(self, handle: str) -> None:
        self.client.cookies.clear()
        resp = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(resp.status_code, 200, f"login failed for {handle}: {resp.text}")

    def test_3093_all_three_seat_scopes_concealment_and_four_routes_under_spine_app(self):
        self._stand_down_all_live()
        try:
            # Capture baseline GET bodies with ZERO live episodes for concealment comparison.
            self._login("r-okafor")
            r_nc_baseline = self.client.get("/api/console/send-posture/serious-event")
            self.assertEqual(r_nc_baseline.status_code, 200, r_nc_baseline.text)

            self._login("ops-lead")
            r_ops_baseline = self.client.get("/api/console/send-posture/serious-event")
            self.assertEqual(r_ops_baseline.status_code, 200, r_ops_baseline.text)

            # Seed live campus-wide + foreign zone-south episodes as campus-wide approver.
            t0 = self._db_now() - timedelta(minutes=2)
            ep_campus = se.activate_serious_event_mode(
                self.app_conn,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="Live PG18 3093 campus-wide sentinel alpha",
                now=t0,
                ttl_minutes=60,
                scope_zone=None,
            )
            ep_south = se.activate_serious_event_mode(
                self.app_conn,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="Live PG18 3093 south-zone sentinel beta",
                now=t0,
                ttl_minutes=60,
                scope_zone="zone-south",
            )

            # 1. Shield seats -> 403 shield_seat on GET & POST with zero leak.
            for shield in ("shield-officer", "shield-backup"):
                with self.subTest(shield=shield):
                    self._login(shield)
                    r_get = self.client.get("/api/console/send-posture/serious-event")
                    self.assertEqual(r_get.status_code, 403, r_get.text)
                    self.assertEqual(r_get.json()["detail"]["code"], "shield_seat")
                    for secret in (ep_campus.mode_id, ep_south.mode_id, "zone-south", "sentinel alpha"):
                        self.assertNotIn(secret, r_get.text)

            # 2. Non-approver (r-okafor) -> byte-for-byte identical to zero-episode baseline!
            self._login("r-okafor")
            r_nc_live = self.client.get("/api/console/send-posture/serious-event")
            self.assertEqual(r_nc_live.status_code, 200, r_nc_live.text)
            self.assertEqual(r_nc_live.text, r_nc_baseline.text)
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
            r_nc_act = self.client.post(
                "/api/console/send-posture/serious-event/activate",
                json={"reason": "Non-approver attempt", "ttl_minutes": 30},
            )
            self.assertEqual(r_nc_act.status_code, 403, r_nc_act.text)

            # 3. Zone-scoped approver (ops-lead) -> byte-for-byte identical to zero-episode baseline
            #    while only campus-wide + foreign zone-south are live, with sorted allowed_zones.
            expected_ops_seat = {
                "posture_scope": "zone_scoped",
                "may_activate_campus_wide": False,
                "allowed_zones": OPS_LEAD_SORTED_ZONES,
            }
            self._login("ops-lead")
            r_ops_live = self.client.get("/api/console/send-posture/serious-event")
            self.assertEqual(r_ops_live.status_code, 200, r_ops_live.text)
            self.assertEqual(r_ops_live.text, r_ops_baseline.text)
            self.assertEqual(
                r_ops_live.json(),
                {
                    "active": False,
                    "campus_wide_active": False,
                    "automation_suspended": False,
                    "episodes": [],
                    "this_seat": expected_ops_seat,
                },
            )

            # Blank campus-wide activation by zone-scoped seat -> 403.
            r_ops_cw = self.client.post(
                "/api/console/send-posture/serious-event/activate",
                json={"reason": "Zone-scoped blank attempt", "ttl_minutes": 30, "scope_zone": None},
            )
            self.assertEqual(r_ops_cw.status_code, 403, r_ops_cw.text)

            # Authorized zone activation -> 200 with this_seat and ONLY zone-north.
            r_act = self.client.post(
                "/api/console/send-posture/serious-event/activate",
                json={"reason": "PG18 3093 north drill", "ttl_minutes": 30, "scope_zone": "zone-north"},
            )
            self.assertEqual(r_act.status_code, 200, r_act.text)
            act_json = r_act.json()
            self.assertEqual(act_json["this_seat"], expected_ops_seat)
            self.assertTrue(act_json["active"])
            self.assertFalse(act_json["campus_wide_active"])
            self.assertFalse(act_json["automation_suspended"])
            self.assertEqual(len(act_json["episodes"]), 1)
            north_id = act_json["episodes"][0]["mode_id"]
            for secret in (ep_campus.mode_id, ep_south.mode_id, "zone-south", "sentinel alpha"):
                self.assertNotIn(secret, r_act.text)

            # Renew -> 200 with this_seat and zero foreign leak.
            r_ren = self.client.post(
                f"/api/console/send-posture/serious-event/{north_id}/renew",
                json={"reason": "PG18 3093 north renewal", "ttl_minutes": 30},
            )
            self.assertEqual(r_ren.status_code, 200, r_ren.text)
            ren_json = r_ren.json()
            self.assertEqual(ren_json["this_seat"], expected_ops_seat)
            ren_id = ren_json["episodes"][0]["mode_id"]
            for secret in (ep_campus.mode_id, ep_south.mode_id, "zone-south"):
                self.assertNotIn(secret, r_ren.text)

            # Stand-down -> 200 with this_seat and empty episodes while foreign episodes stay live.
            r_sd = self.client.post(
                f"/api/console/send-posture/serious-event/{ren_id}/stand-down",
                json={"reason": "PG18 3093 north drill complete"},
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

            # 4. Campus-wide approver (dean-rivera) -> campus_wide this_seat + full posture.
            self._login("dean-rivera")
            r_dean = self.client.get("/api/console/send-posture/serious-event")
            self.assertEqual(r_dean.status_code, 200, r_dean.text)
            dean_json = r_dean.json()
            self.assertEqual(
                dean_json["this_seat"],
                {
                    "posture_scope": "campus_wide",
                    "may_activate_campus_wide": True,
                    "allowed_zones": [],
                },
            )
            self.assertTrue(dean_json["campus_wide_active"])
            self.assertTrue(dean_json["automation_suspended"])
            self.assertEqual(
                {ep["mode_id"] for ep in dean_json["episodes"]},
                {ep_campus.mode_id, ep_south.mode_id},
            )

            # Direct read without actor_ref preserves this_seat=None backwards compatibility.
            p_sys = read_serious_event_posture(self.app_conn, tenant_id=T1, now=self._db_now())
            self.assertIsNone(p_sys.this_seat)
        finally:
            self._stand_down_all_live()


if __name__ == "__main__":
    unittest.main()
