"""Live PG18 ``spine_app`` + ``FORCE RLS`` regression suite for Wave L-2a:
- [P0] #2694: Ruling-140 shield exclusion on GET /send-posture/serious-event
  and scope-zone concealment across read_serious_event_posture() and all four
  serious-event HTTP routes (GET + POST activate/renew/stand-down).
- [P0] #2697: Ruling-140 shield exclusion across all 3 governed emergency-handoff
  GET routes and all 10 remaining operational console GET routes (keeping
  shield-aware /appeals intact).
- [P1] #2696: Serious-event HTTP boundary U2f non-reflection (uuid.UUID mode_id
  and static value-free 403/404/409/422), elimination of pre-auth 422-vs-403
  role oracle, and DB clock_timestamp() monotonic sourcing / static 409 fallback
  under worker clock skew.
- [P0] #2683 (HTTP CheckViolation part): static value-free 403/409 translation
  of real 0154 trigger/CHECK psycopg.errors.CheckViolation across all 3
  serious-event POST endpoints.
- [P1] #2719 (console_api 2-route ordering part): _forbid_shield_seat before
  has_visible_character() on console_attest_verification and
  console_approve_ride_back.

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
from packages.spine.console.posture import (  # noqa: E402
    authorized_serious_event_scopes,
    read_serious_event_posture,
)
from packages.spine.notify import serious_event as se  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
PW = "meridian-sandbox"
VALID_ATTEST_CODE = "effect_requires_instrumented_or_regulated_test"
FICTIONAL_CARD_ABSENT = "00000000-0000-4000-8000-00000000a201"
FICTIONAL_ARTIFACT_ABSENT = "00000000-0000-4000-8000-00000000a202"


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _app_conn(tenant_id: str | None = T1):
    conn = psycopg.connect(_app_dsn(), autocommit=True)
    if tenant_id is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


class ConsoleWaveL2aLivePg18Test(unittest.TestCase):
    """End-to-end PG18 witnesses under restricted ``spine_app`` + ``FORCE RLS``
    and real ``TestClient`` operator sessions."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.env_patch = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": T1,
                "SPINE_SESSION_SECRET": "fictional-wave-l2a-session-secret",
            },
        )
        cls.env_patch.start()
        cls.addClassCleanup(cls.env_patch.stop)
        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        cls.app_conn = _app_conn(T1)
        cls.addClassCleanup(cls.app_conn.close)

        # Route all console_api DB connections through restricted spine_app + FORCE RLS.
        cls.dsn_patch = mock.patch.object(console_api, "_dsn", _app_dsn)
        cls.dsn_patch.start()
        cls.addClassCleanup(cls.dsn_patch.stop)

        # Ensure every seeded operator uses the known sandbox password for real login.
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
                    reason="Wave L-2a fixture cleanup",
                    now=sd_now,
                )

    def _login(self, handle: str) -> None:
        self.client.cookies.clear()
        resp = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(resp.status_code, 200, f"login failed for {handle}: {resp.text}")

    def test_2694_scope_zone_concealment_and_shield_exclusion_under_spine_app(self):
        self._stand_down_all_live()
        try:
            # Verify authorized_serious_event_scopes directly under spine_app + FORCE RLS.
            self.assertEqual(
                authorized_serious_event_scopes(self.app_conn, tenant_id=T1, actor_ref="dean-rivera"),
                (True, frozenset()),
            )
            ops_cw, ops_zones = authorized_serious_event_scopes(
                self.app_conn, tenant_id=T1, actor_ref="ops-lead"
            )
            self.assertFalse(ops_cw)
            self.assertIn("zone-north", ops_zones)
            self.assertNotIn("zone-south", ops_zones)
            for seat in ("r-okafor", "shield-officer", "shield-backup"):
                self.assertEqual(
                    authorized_serious_event_scopes(self.app_conn, tenant_id=T1, actor_ref=seat),
                    (False, frozenset()),
                )

            # Seed live campus-wide + zone-south episodes as campus-wide approver dean-rivera.
            t0 = self._db_now() - timedelta(minutes=2)
            ep_campus = se.activate_serious_event_mode(
                self.app_conn,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="Live PG18 campus-wide sentinel alpha",
                now=t0,
                ttl_minutes=60,
                scope_zone=None,
            )
            ep_south = se.activate_serious_event_mode(
                self.app_conn,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="Live PG18 south-zone sentinel beta",
                now=t0,
                ttl_minutes=60,
                scope_zone="zone-south",
            )

            # Shield seats -> 403 shield_seat on GET /send-posture/serious-event.
            for shield in ("shield-officer", "shield-backup"):
                with self.subTest(shield=shield):
                    self._login(shield)
                    r = self.client.get("/api/console/send-posture/serious-event")
                    self.assertEqual(r.status_code, 403, r.text)
                    self.assertEqual(r.json()["detail"]["code"], "shield_seat")
                    for secret in (ep_campus.mode_id, ep_south.mode_id, "zone-south", "sentinel alpha"):
                        self.assertNotIn(secret, r.text)

            # Non-approver (r-okafor) -> 200 empty inactive posture.
            self._login("r-okafor")
            r_nc = self.client.get("/api/console/send-posture/serious-event")
            self.assertEqual(r_nc.status_code, 200, r_nc.text)
            self.assertEqual(
                r_nc.json(),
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

            # Zoned approver (ops-lead) sees empty posture while only campus-wide + zone-south are live.
            self._login("ops-lead")
            r_ops_0 = self.client.get("/api/console/send-posture/serious-event")
            self.assertEqual(r_ops_0.status_code, 200, r_ops_0.text)
            self.assertEqual(
                r_ops_0.json(),
                {
                    "active": False,
                    "campus_wide_active": False,
                    "automation_suspended": False,
                    "episodes": [],
                    "this_seat": {
                        "posture_scope": "zone_scoped",
                        "may_activate_campus_wide": False,
                        "allowed_zones": sorted(ops_zones),
                    },
                },
            )

            # ops-lead activates zone-north -> HTTP 200 posture contains ONLY zone-north!
            r_act = self.client.post(
                "/api/console/send-posture/serious-event/activate",
                json={"reason": "Live PG18 north drill", "ttl_minutes": 30, "scope_zone": "zone-north"},
            )
            self.assertEqual(r_act.status_code, 200, r_act.text)
            act_json = r_act.json()
            self.assertTrue(act_json["active"])
            self.assertFalse(act_json["campus_wide_active"])
            self.assertFalse(act_json["automation_suspended"])
            self.assertEqual(len(act_json["episodes"]), 1)
            north_id = act_json["episodes"][0]["mode_id"]
            self.assertEqual(act_json["episodes"][0]["scope_zone"], "zone-north")
            for secret in (ep_campus.mode_id, ep_south.mode_id, "zone-south", "sentinel alpha", "sentinel beta"):
                self.assertNotIn(secret, r_act.text)

            # ops-lead renews zone-north -> HTTP 200 posture contains ONLY renewed zone-north!
            r_ren = self.client.post(
                f"/api/console/send-posture/serious-event/{north_id}/renew",
                json={"reason": "Live PG18 north renewal", "ttl_minutes": 30},
            )
            self.assertEqual(r_ren.status_code, 200, r_ren.text)
            ren_json = r_ren.json()
            self.assertTrue(ren_json["active"])
            self.assertFalse(ren_json["campus_wide_active"])
            self.assertFalse(ren_json["automation_suspended"])
            self.assertEqual(len(ren_json["episodes"]), 1)
            ren_id = ren_json["episodes"][0]["mode_id"]
            self.assertEqual(ren_json["episodes"][0]["supersedes_mode_id"], north_id)
            for secret in (ep_campus.mode_id, ep_south.mode_id, "zone-south"):
                self.assertNotIn(secret, r_ren.text)

            # Campus-wide approver (dean-rivera) sees all 3 episodes (campus, north, south).
            self._login("dean-rivera")
            r_dean = self.client.get("/api/console/send-posture/serious-event")
            self.assertEqual(r_dean.status_code, 200, r_dean.text)
            dean_json = r_dean.json()
            self.assertTrue(dean_json["active"])
            self.assertTrue(dean_json["campus_wide_active"])
            self.assertTrue(dean_json["automation_suspended"])
            self.assertEqual(
                {ep["mode_id"] for ep in dean_json["episodes"]},
                {ep_campus.mode_id, ep_south.mode_id, ren_id},
            )

            # ops-lead stands down zone-north -> HTTP 200 posture returns empty even while
            # campus-wide and zone-south remain live.
            self._login("ops-lead")
            r_sd = self.client.post(
                f"/api/console/send-posture/serious-event/{ren_id}/stand-down",
                json={"reason": "Live PG18 north drill complete"},
            )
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
                        "allowed_zones": sorted(ops_zones),
                    },
                },
            )

            # Direct read_serious_event_posture without actor_ref remains backwards compatible.
            p_sys = read_serious_event_posture(self.app_conn, tenant_id=T1, now=self._db_now())
            self.assertTrue(p_sys.campus_wide_active)
            self.assertEqual({ep.mode_id for ep in p_sys.episodes}, {ep_campus.mode_id, ep_south.mode_id})
        finally:
            self._stand_down_all_live()

    def test_2697_all_13_operational_get_routes_forbid_shield_seats_under_spine_app(self):
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) RETURNING card_id::text", (T1,))
            card_id = cur.fetchone()[0]

        paths = (
            # 3 governed emergency-handoff GET routes
            f"/api/console/emergency-handoff/artifacts/{FICTIONAL_ARTIFACT_ABSENT}",
            "/api/console/emergency-handoffs",
            "/api/console/emergency-handoffs?limit=bad",
            f"/api/console/cards/{card_id}/emergency-handoff",
            # 10 remaining operational console GET routes
            "/api/console/send-posture",
            "/api/console/health",
            "/api/console/quarantine",
            f"/api/console/cards/{card_id}/ledger",
            f"/api/console/cards/{card_id}/ledger/as-recorded?recorded_before=2026-09-01T12:00:00Z",
            f"/api/console/cards/{card_id}/ledger/as-recorded",
            f"/api/console/cards/{card_id}/notices",
            "/api/console/stale",
            f"/api/console/cards/{card_id}/late-disposition",
            f"/api/console/cards/{card_id}/holds",
            "/api/console/dispatch",
        )

        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view'",
                (T1,),
            )
            seals_before = cur.fetchone()[0]

        for shield in ("shield-officer", "shield-backup"):
            self._login(shield)
            for path in paths:
                with self.subTest(shield=shield, path=path):
                    r = self.client.get(path)
                    self.assertEqual(r.status_code, 403, f"{shield} on {path}: {r.text}")
                    self.assertEqual(r.json()["detail"]["code"], "shield_seat")
            # Shield-aware /appeals route stays intact (200).
            r_app = self.client.get("/api/console/appeals")
            self.assertEqual(r_app.status_code, 200, r_app.text)

        # Verify no access.member_view seal was staged by any refused operational GET
        # (only the two lawful /appeals reads may stage seals).
        with self.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT payload->>'route' FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view'",
                (T1,),
            )
            all_routes = [row[0] for row in cur.fetchall()]
        new_routes = all_routes[seals_before:]
        for route in new_routes:
            self.assertEqual(route, "GET /api/console/appeals", f"unexpected seal on refused route: {route}")

        # Control: non-shield operator dean-rivera still gets 200 on operational reads.
        self._login("dean-rivera")
        for ok_path in (
            "/api/console/send-posture",
            "/api/console/health",
            "/api/console/quarantine",
            "/api/console/stale",
            "/api/console/dispatch",
            "/api/console/emergency-handoffs",
        ):
            with self.subTest(control=ok_path):
                r = self.client.get(ok_path)
                self.assertEqual(r.status_code, 200, f"{ok_path}: {r.text}")

        # [P2-1] Malformed UUIDs on the 5 newly-guarded UUID GET routes return
        # 403 shield_seat for shield seats and 422 for operational seats.
        malformed_uuid_paths = (
            "/api/console/cards/not-a-uuid/ledger",
            "/api/console/cards/not-a-uuid/notices",
            "/api/console/cards/not-a-uuid/late-disposition",
            "/api/console/emergency-handoff/artifacts/not-a-uuid",
            "/api/console/cards/not-a-uuid/emergency-handoff",
        )
        for shield in ("shield-officer", "shield-backup"):
            self._login(shield)
            for path in malformed_uuid_paths:
                with self.subTest(malformed_shield=shield, path=path):
                    r = self.client.get(path)
                    self.assertEqual(r.status_code, 403, f"{shield} on {path}: {r.text}")
                    self.assertEqual(r.json()["detail"]["code"], "shield_seat")
        self._login("dean-rivera")
        for path in malformed_uuid_paths:
            with self.subTest(malformed_control=path):
                r = self.client.get(path)
                self.assertEqual(r.status_code, 422, f"dean-rivera on {path}: {r.text}")

    def test_2696_and_2683_boundary_clock_skew_and_check_violation_under_spine_app(self):
        self._stand_down_all_live()
        try:
            # 1. Pre-auth 422-vs-403 oracle elimination for shield & non-approver.
            for seat, expect_shield in (
                ("shield-officer", True),
                ("shield-backup", True),
                ("r-okafor", False),
            ):
                self._login(seat)
                for path, payload in (
                    ("/api/console/send-posture/serious-event/activate", {"reason": "   ", "ttl_minutes": 999}),
                    ("/api/console/send-posture/serious-event/not-a-uuid-pg/renew", {"reason": ""}),
                    ("/api/console/send-posture/serious-event/not-a-uuid-pg/stand-down", {}),
                ):
                    with self.subTest(oracle_seat=seat, path=path):
                        r = self.client.post(path, json=payload)
                        self.assertEqual(r.status_code, 403, r.text)
                        if expect_shield:
                            self.assertEqual(r.json()["detail"]["code"], "shield_seat")
                        self.assertNotIn("not-a-uuid-pg", r.text)

            # 2. U2f non-reflection for approver on malformed UUID & invalid scope_zone.
            self._login("dean-rivera")
            r_bad_uuid = self.client.post(
                "/api/console/send-posture/serious-event/probe-bad-uuid-42/renew",
                json={"reason": "Fictional renew", "ttl_minutes": 30},
            )
            self.assertEqual(r_bad_uuid.status_code, 422, r_bad_uuid.text)
            self.assertNotIn("probe-bad-uuid-42", r_bad_uuid.text)

            r_bad_zone = self.client.post(
                "/api/console/send-posture/serious-event/activate",
                json={"reason": "Fictional act", "ttl_minutes": 30, "scope_zone": "bad zone 99"},
            )
            self.assertEqual(r_bad_zone.status_code, 422, r_bad_zone.text)
            self.assertNotIn("bad zone 99", r_bad_zone.text)

            # 3. Worker clock skew: even with Python datetime.now() skewed 3 hours into the past,
            # activate -> get -> renew -> stand-down use DB clock_timestamp() and all succeed 200!
            skewed_past = datetime(2020, 1, 1, 0, 0, tzinfo=timezone.utc)

            class _SkewedClock(datetime):
                @classmethod
                def now(cls, tz=None):
                    return skewed_past if tz is None else skewed_past.astimezone(tz)

            with mock.patch.object(console_api, "datetime", _SkewedClock):
                r_act = self.client.post(
                    "/api/console/send-posture/serious-event/activate",
                    json={"reason": "Live clock-skew activate", "ttl_minutes": 30},
                )
                self.assertEqual(r_act.status_code, 200, r_act.text)
                mid = r_act.json()["episodes"][0]["mode_id"]

                r_ren = self.client.post(
                    f"/api/console/send-posture/serious-event/{mid}/renew",
                    json={"reason": "Live clock-skew renew", "ttl_minutes": 30},
                )
                self.assertEqual(r_ren.status_code, 200, r_ren.text)
                mid2 = r_ren.json()["episodes"][0]["mode_id"]
                self.assertEqual(r_ren.json()["episodes"][0]["supersedes_mode_id"], mid)

                r_sd = self.client.post(
                    f"/api/console/send-posture/serious-event/{mid2}/stand-down",
                    json={"reason": "Live clock-skew stand-down"},
                )
                self.assertEqual(r_sd.status_code, 200, r_sd.text)
                self.assertFalse(r_sd.json()["active"])

            # 4. Future-dated episode clock-ordering conflict -> static value-free 409, NEVER 422!
            future_t = self._db_now() + timedelta(hours=2)
            ep_future = se.activate_serious_event_mode(
                self.app_conn,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="Future-dated clock conflict fixture",
                now=future_t,
                ttl_minutes=60,
            )
            r_cc_ren = self.client.post(
                f"/api/console/send-posture/serious-event/{ep_future.mode_id}/renew",
                json={"reason": "Clock conflict renew probe", "ttl_minutes": 30},
            )
            r_cc_sd = self.client.post(
                f"/api/console/send-posture/serious-event/{ep_future.mode_id}/stand-down",
                json={"reason": "Clock conflict stand-down probe"},
            )
            self.assertEqual(r_cc_ren.status_code, 409, r_cc_ren.text)
            self.assertEqual(r_cc_sd.status_code, 409, r_cc_sd.text)
            self.assertNotIn(future_t.isoformat()[:16], r_cc_ren.text)
            self.assertNotIn(future_t.isoformat()[:16], r_cc_sd.text)
            self.assertNotIn(ep_future.mode_id, r_cc_ren.text)
            self.assertNotIn(ep_future.mode_id, r_cc_sd.text)

            # 5. Real PG18 CheckViolation from 0154 trigger (deactivated seat mid-flight) -> 403, NEVER 500!
            self._stand_down_all_live()
            orig_activate = console_api.activate_serious_event_mode

            def deactivate_then_insert(conn, **kwargs):
                # Bypass Python precheck inside activate to exercise real 0154 trigger CheckViolation.
                with conn.transaction(), conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO spine.serious_event_modes "
                        "(tenant_id, activated_by, reason, scope_zone, activated_at, ttl_minutes, expires_at) "
                        "VALUES (%s, 'shield-officer', %s, %s, %s, %s, %s)",
                        (
                            kwargs["tenant_id"],
                            kwargs["reason"],
                            kwargs["scope_zone"],
                            kwargs["now"],
                            kwargs["ttl_minutes"],
                            kwargs["now"] + timedelta(minutes=kwargs["ttl_minutes"]),
                        ),
                    )
                return orig_activate(conn, **kwargs)

            with mock.patch.object(console_api, "activate_serious_event_mode", side_effect=deactivate_then_insert):
                r_cv = self.client.post(
                    "/api/console/send-posture/serious-event/activate",
                    json={"reason": "Real 0154 trigger CheckViolation test", "ttl_minutes": 30},
                )
            self.assertEqual(r_cv.status_code, 403, r_cv.text)
            self.assertEqual(r_cv.json()["detail"]["code"], "shield_seat")

            # 6. Real PG18 CheckViolation from 0154 constraint (causal/frozen row) -> 409, NEVER 500!
            ep_cv = se.activate_serious_event_mode(
                self.app_conn,
                tenant_id=T1,
                actor_ref="dean-rivera",
                reason="Real 0154 causal CheckViolation fixture",
                now=self._db_now() - timedelta(minutes=1),
                ttl_minutes=30,
            )

            def causal_check_violation(conn, **kwargs):
                with conn.transaction(), conn.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.serious_event_modes "
                        "SET ended_at = activated_at, ended_reason = 'renewed', "
                        "    ended_by = 'dean-rivera', end_reason_text = 'trigger causal check' "
                        "WHERE tenant_id = %s AND mode_id = %s",
                        (kwargs["tenant_id"], kwargs["mode_id"]),
                    )

            with mock.patch.object(console_api, "renew_serious_event_mode", side_effect=causal_check_violation):
                r_cv_409 = self.client.post(
                    f"/api/console/send-posture/serious-event/{ep_cv.mode_id}/renew",
                    json={"reason": "Real 0154 causal CheckViolation probe", "ttl_minutes": 30},
                )
            self.assertEqual(r_cv_409.status_code, 409, r_cv_409.text)
            self.assertNotIn("serious_event_modes_end_is_causal", r_cv_409.text)
            self.assertNotIn(ep_cv.mode_id, r_cv_409.text)

            # 7. [P1-2] Deactivated non-shield operational seat (ops-lead) mid-flight on
            # activate/renew/stand-down must return 403 _SERIOUS_EVENT_FORBIDDEN, NEVER shield_seat!
            self._stand_down_all_live()
            ep_north = se.activate_serious_event_mode(
                self.app_conn,
                tenant_id=T1,
                actor_ref="ops-lead",
                reason="Mid-flight deactivation fixture on zone-north",
                now=self._db_now() - timedelta(minutes=1),
                ttl_minutes=30,
                scope_zone="zone-north",
            )
            self._login("ops-lead")
            orig_activate_fn = console_api.activate_serious_event_mode
            orig_renew_fn = console_api.renew_serious_event_mode
            orig_sd_fn = console_api.stand_down_serious_event_mode

            def _deactivate_ops_and_call(real_fn):
                def _wrapped(conn, **kwargs):
                    with self.su_conn.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                        cur.execute(
                            "UPDATE spine.operators SET active = false "
                            "WHERE tenant_id = %s AND handle = 'ops-lead'",
                            (T1,),
                        )
                    return real_fn(conn, **kwargs)
                return _wrapped

            for action, fn_name, real_fn, url, payload in (
                (
                    "activate",
                    "activate_serious_event_mode",
                    orig_activate_fn,
                    "/api/console/send-posture/serious-event/activate",
                    {"reason": "Mid-flight deactivated activate", "ttl_minutes": 30, "scope_zone": "bldg-aspen"},
                ),
                (
                    "renew",
                    "renew_serious_event_mode",
                    orig_renew_fn,
                    f"/api/console/send-posture/serious-event/{ep_north.mode_id}/renew",
                    {"reason": "Mid-flight deactivated renew", "ttl_minutes": 30},
                ),
                (
                    "stand-down",
                    "stand_down_serious_event_mode",
                    orig_sd_fn,
                    f"/api/console/send-posture/serious-event/{ep_north.mode_id}/stand-down",
                    {"reason": "Mid-flight deactivated stand-down"},
                ),
            ):
                with self.subTest(deactivated_ops_lead=action):
                    try:
                        with mock.patch.object(console_api, fn_name, side_effect=_deactivate_ops_and_call(real_fn)):
                            r_deact = self.client.post(url, json=payload)
                    finally:
                        with self.su_conn.cursor() as cur:
                            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                            cur.execute(
                                "UPDATE spine.operators SET active = true "
                                "WHERE tenant_id = %s AND handle = 'ops-lead'",
                                (T1,),
                            )
                    self.assertEqual(r_deact.status_code, 403, r_deact.text)
                    self.assertEqual(r_deact.json()["detail"], console_api._SERIOUS_EVENT_FORBIDDEN)
                    self.assertNotIn("shield_seat", r_deact.text)
        finally:
            self._stand_down_all_live()

    def test_2719_attest_and_ride_back_forbid_shield_before_invisible_422_under_spine_app(self):
        for shield in ("shield-officer", "shield-backup"):
            self._login(shield)
            for inv in ("   ", "\u200b", "", "a\nb", "\x07", "a\u202eb"):
                with self.subTest(shield=shield, inv=repr(inv)):
                    r1 = self.client.post(
                        f"/api/console/cards/{FICTIONAL_CARD_ABSENT}/attest-verification",
                        json={"reason_code": VALID_ATTEST_CODE, "evidence": inv},
                    )
                    self.assertEqual(r1.status_code, 403, r1.text)
                    self.assertEqual(r1.json()["detail"]["code"], "shield_seat")

                    r2 = self.client.post(
                        f"/api/console/cards/{FICTIONAL_CARD_ABSENT}/attest-verification",
                        json={
                            "reason_code": VALID_ATTEST_CODE,
                            "evidence": "Fictional functional check",
                            "override_reason": inv,
                        },
                    )
                    self.assertEqual(r2.status_code, 403, r2.text)
                    self.assertEqual(r2.json()["detail"]["code"], "shield_seat")

                    r3 = self.client.post(
                        f"/api/console/cards/{FICTIONAL_CARD_ABSENT}/ride-back",
                        json={"reason": inv},
                    )
                    self.assertEqual(r3.status_code, 403, r3.text)
                    self.assertEqual(r3.json()["detail"]["code"], "shield_seat")

        # Control: non-shield operator dean-rivera still receives 422 on invisible text.
        self._login("dean-rivera")
        r_ok1 = self.client.post(
            f"/api/console/cards/{FICTIONAL_CARD_ABSENT}/attest-verification",
            json={"reason_code": VALID_ATTEST_CODE, "evidence": "   "},
        )
        r_ok2 = self.client.post(
            f"/api/console/cards/{FICTIONAL_CARD_ABSENT}/ride-back",
            json={"reason": "   "},
        )
        self.assertEqual(r_ok1.status_code, 422, r_ok1.text)
        self.assertEqual(r_ok2.status_code, 422, r_ok2.text)


if __name__ == "__main__":
    unittest.main()
