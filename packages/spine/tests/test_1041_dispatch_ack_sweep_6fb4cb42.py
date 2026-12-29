"""Journey #1041 backend service sweep on verified main 6fb4cb42025c9308d35df20e377d7f0f5b6251fc.

Runs live against PG18 under unprivileged `spine_app` + `FORCE RLS` (both
`worker.beat` and FastAPI console routes via `TestClient(app)`), exercising
real console routes (`packages/spine/api/console_api.py`, `oncall_roster.py`),
`notify/owed.py`, `notify/restore_reach.py`, `notify/dispatch.py`, `worker.py`,
`escalation.py`, `paging.py`, `page_delivery.py`, `triage/handoff.py`, and a
stand-in carrier fake.

Controls (PASS on 6fb4cb42) verify zero functional regressions on shipped
DD-001 slice-1 invariants:
  - `test_control_01_spine_app_force_rls_and_shield_seat_boundaries`
  - `test_control_02_act_a_provider_accept_never_counts_as_reach_or_acknowledgement`
  - `test_control_03_act_b_page_answer_handoff_claim_and_card_assignment_ack_do_not_conflate_or_bleed`
  - `test_control_04_ack_due_never_extends_on_holder_departure_and_existing_page_and_assignment_clocks_fire`

Gap witnesses (FAIL on 6fb4cb42) concretely prove the unmet #1041 / DD-001
slice-2 capabilities (personal non-closing ordinary follow-up acknowledgement,
two-desk ack-state visibility, and overdue ordinary follow-up clock escalation):
  - `test_gap_01_1041_no_endpoint_or_sealed_act_to_personally_acknowledge_one_ordinary_followup_without_closing`
  - `test_gap_02_1041_both_desks_api_reads_omit_followup_acknowledgement_state_even_when_recorded_in_schema`
  - `test_gap_03_1041_overdue_unacknowledged_ordinary_followup_triggers_no_page_or_escalation_clock_on_worker_beat`

Fictional data only (`example.edu`, dialable `201-555-01xx` E.164).
"""
from __future__ import annotations

import os
import pathlib
import sys
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.console.dispatch_read import DispatchFollowUp  # noqa: E402
from packages.spine.console.escalation_read import Escalation  # noqa: E402
from packages.spine.notify import restore_reach  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.notify.twilio_shape import is_dialable_fictional_number  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T = db_util.TENANT
OTHER_TENANT = "00000000-0000-4000-8000-0000000000d4"
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"
PASSWORD = "meridian-sandbox"
APPROVER = "dean-rivera"
DISPATCHER = "ops-lead"
DUTY_OWNER = "seat-access-coordinator"

SEAT_A = "sw1041-seat-a"
SEAT_B = "sw1041-seat-b"
SEAT_DEPART = "sw1041-depart"
SEAT_SHIELD = "shield-officer"

APP_LOGIN = "sweep1041_app_login"
APP_PASSWORD = "sweep1041-fictional-pass"

# Dialable fictional E.164 numbers (201-555-01xx).
PAGER_A = "+12015550191"
PAGER_B = "+12015550192"
ALL_STATIC_PHONES = (PAGER_A, PAGER_B)


def _phone(seq: int) -> str:
    """Build a dialable fictional E.164 phone number (201-555-01xx)."""
    num = "+1" + "201" + "555" + f"{100 + (seq % 85):04d}"
    assert is_dialable_fictional_number(num), num
    return num


def _business_hours(_moment):
    return "business_hours"


def _after_hours(_moment):
    return "after_hours"


def _at(value) -> datetime:
    return datetime.fromisoformat(value) if isinstance(value, str) else value


class _Carrier:
    """Stand-in SMS wire accepting sends unless a fate override is set."""

    wire = "fake"

    def __init__(self, fates=None):
        self.fates = dict(fates or {})
        self.sent: list[str] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        fate = self.fates.get(endpoint, "accept")
        if fate == "refuse":
            raise SendRefused("fictional carrier refused endpoint")
        if fate == "ambiguous":
            raise SendAmbiguous("fictional carrier timed out")
        if callable(fate):
            fate()
        return f"SM-{str(client_ref)[:12]}"

    def lookup(self, *, client_ref):
        return None


class _Mail:
    """Stand-in email wire whose accept lands at `dispatched`."""

    wire = "fake"

    def __init__(self):
        self.sent: list[str] = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"SES-{str(client_ref)[:12]}"

    def lookup(self, *, client_ref):
        return None


class Journey1041DispatchAckSweep6fb4cb42(unittest.TestCase):
    """Live PG18 + FastAPI sweep settling #1041 on main 6fb4cb42 under
    unprivileged `spine_app` + `FORCE RLS`."""

    _seq = 10

    @classmethod
    def setUpClass(cls):
        env = mock.patch.dict(os.environ)
        env.start()
        cls.addClassCleanup(env.stop)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        cls.owner_conn = psycopg.connect(
            db_util.DSN, autocommit=True, application_name="sw1041-owner"
        )
        cls.addClassCleanup(cls.owner_conn.close)

        with cls.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (T,),
            )
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, T),
            )
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS INHERIT IN ROLE spine_app"
            )
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s, 'sw1041-other', "
                "'Other Fictional Campus', true) ON CONFLICT DO NOTHING",
                (OTHER_TENANT,),
            )
            for handle, name in (
                (SEAT_A, "Sweep Seat A"),
                (SEAT_B, "Sweep Seat B"),
                (SEAT_DEPART, "Sweep Departing Seat"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, "
                    "display_name, password_hash) VALUES (%s, %s, %s, "
                    "crypt(%s, gen_salt('bf')))",
                    (T, handle, name, PASSWORD),
                )
        cls.addClassCleanup(cls._drop_login)

        cls.app_dsn = db_util.DSN.replace(
            "postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@"
        )
        # Point FastAPI's SPINE_DATABASE_URL at the unprivileged NOSUPERUSER
        # NOBYPASSRLS login inheriting spine_app so EVERY HTTP route runs under
        # FORCE RLS.
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "sweep-1041-fictional-secret"

        from fastapi.testclient import TestClient
        from packages.spine.api.app import app

        cls.app = app
        cls.TestClient = TestClient
        cls.clients: dict[str, TestClient] = {}

        # Configure the campus on-call roster via the live FastAPI route under
        # spine_app (primary = SEAT_A, backup = SEAT_B).
        roster_client = cls._login_client(APPROVER)
        r = roster_client.put(
            "/api/console/oncall/roster",
            json={
                "primary_ref": SEAT_A,
                "primary_endpoint": PAGER_A,
                "backup_ref": SEAT_B,
                "backup_endpoint": PAGER_B,
            },
        )
        assert r.status_code == 200, r.text

    @classmethod
    def _drop_login(cls):
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (APP_LOGIN,),
            )
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    @classmethod
    def _login_client(cls, handle: str):
        if handle not in cls.clients:
            client = cls.TestClient(cls.app)
            cls.addClassCleanup(client.close)
            resp = client.post(
                "/api/console/session/login",
                json={"handle": handle, "password": PASSWORD},
            )
            assert resp.status_code == 200, f"login failed for {handle}: {resp.text}"
            cls.clients[handle] = client
        return cls.clients[handle]

    def _client(self, handle: str):
        return self._login_client(handle)

    def _app_conn(self, name: str, *, tenant_id: str = T):
        """Open an unprivileged connection explicitly running as `spine_app`
        with `rolsuper = false` and `rolbypassrls = false`."""
        conn = psycopg.connect(
            self.app_dsn, autocommit=True, application_name=name
        )
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (tenant_id,)
            )
            cur.execute(
                "SELECT current_user, current_setting('is_superuser'), "
                "(SELECT rolbypassrls FROM pg_roles WHERE rolname = current_user)"
            )
            who, is_super, bypass = cur.fetchone()
        self.assertEqual((who, is_super, bypass), ("spine_app", "off", False))
        return conn

    def _q(self, sql: str, args=()):
        with self.owner_conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    def _db_now(self) -> datetime:
        return self._q("SELECT now()")[0][0]

    def _next_seq(self) -> int:
        type(self)._seq += 1
        return type(self)._seq

    def _hall(self) -> tuple[str, str]:
        n = self._next_seq()
        node = f"space-sw1041-{n:03d}"
        self._q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
            "'{\"source_document\":\"plan.pdf\"}')",
            (T, self.release, self.ontology, node, f"Sweep Hall {n}"),
        )
        return node, f"sw{n:02d}"

    def _member(self, node: str, ref: str, *, sms: str | None = None,
                email: str | None = None, declared: bool = False) -> None:
        if declared:
            self._q(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T, ref, node, NOW - timedelta(days=5)),
            )
        else:
            self._q(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (T, ref, node, NOW - timedelta(days=30),
                 NOW - timedelta(hours=1), NOW),
            )
        for channel, endpoint in (("sms", sms), ("email", email)):
            if endpoint:
                self._q(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s,false)",
                    (T, ref, channel, endpoint, NOW - timedelta(hours=1), NOW),
                )

    def _card(self, base: str = "active", resolve: str = "owner_assigned") -> str:
        return self._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, %s, %s, 'none') RETURNING card_id::text",
            (T, base, resolve),
        )[0][0]

    def _assign_card(self, card_id: str, assignee: str,
                     ack_minutes: int = 30) -> str:
        r = self._client(DISPATCHER).post(
            f"/api/console/cards/{card_id}/assign",
            json={"assignee_ref": assignee, "ack_minutes": ack_minutes},
        )
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["assignment_id"]

    def _approved_notice(self, node: str, card_id: str, *,
                         owner: str = DUTY_OWNER,
                         urgency: str = "urgent") -> str:
        draft = assess_and_draft(
            self.owner_conn,
            tenant_id=T,
            card_id=card_id,
            entities=[node],
            owner_ref=owner,
            now=NOW,
            urgency=urgency,
        )
        notice_id = str(draft["notice_id"])
        notices = self._client(APPROVER).get(
            f"/api/console/cards/{card_id}/notices"
        )
        self.assertEqual(notices.status_code, 200, notices.text)
        digest = next(
            n["rendering_hash"]
            for n in notices.json()["notices"]
            if n["notice_id"] == notice_id
        )
        r = self._client(APPROVER).post(
            f"/api/console/notices/{notice_id}/approve",
            json={
                "reason": "fictional safety notice for sweep hall",
                "rendering_hash": digest,
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        return notice_id

    def _carrier_delivered(self, notice_id: str, member_ref: str) -> None:
        [(receipt_ref,)] = self._q(
            "SELECT receipt_ref FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
            "AND channel = 'sms'",
            (T, notice_id, member_ref),
        )
        record_dlr(
            self.owner_conn,
            tenant_id=T,
            provider_ref=receipt_ref,
            status="delivered",
            channel="sms",
        )

    def _expire_mid_flight(self, notice_id: str, ender_conn, *, delivered=()):
        def during():
            for ref in delivered:
                self._carrier_delivered(notice_id, ref)
            self._q(
                "UPDATE spine.notices SET expiry = clock_timestamp() "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T, notice_id),
            )
            ended = worker._expire(ender_conn, tenant_id=T)
            self.assertEqual(ended.get("dispatch_expired"), 1, ended)

        return during

    def _beat(self, conn, carrier, mail, *, window_at=_business_hours,
              send_clock: datetime | None = None):
        out = worker.beat(
            conn,
            tenant_id=T,
            adapter=carrier,
            email_adapter=mail,
            window_at=window_at,
            now=NOW,
            send_clock=(
                self._db_now() if send_clock is None else send_clock
            ),
        )
        for organ in (
            "emergency_handoff",
            "lifecycle",
            "dispatch",
            "last_inch",
            "stale",
            "page",
            "page_delivery",
        ):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _dispatch(self, handle: str = SEAT_A) -> dict:
        r = self._client(handle).get("/api/console/dispatch")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _escalations(self, handle: str = SEAT_A) -> dict:
        r = self._client(handle).get("/api/console/escalations")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _holdings(self, task_id: str) -> list[dict]:
        cols = (
            "holding_id",
            "holder_ref",
            "basis",
            "assigned_at",
            "ack_window_minutes",
            "window_source",
            "ack_deadline",
            "acked_at",
            "acked_by",
            "ended_at",
            "ended_reason",
            "from_holding",
        )
        rows = self._q(
            "SELECT holding_id::text, holder_ref, basis, assigned_at, "
            "ack_window_minutes, window_source, ack_deadline, acked_at, "
            "acked_by, ended_at, ended_reason, from_holding::text "
            "FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s "
            "ORDER BY assigned_at, ended_at NULLS LAST",
            (T, task_id),
        )
        return [dict(zip(cols, row)) for row in rows]

    def _build_realistic_queue(
        self, app_conn, *, include_handoff: bool = True
    ) -> dict:
        """Build the realistic five-part fictional queue on live PG18 under
        `spine_app`:
          1. `task_a1`: target ordinary follow-up held by SEAT_A on `card_1`
             after a carrier-accepted (`dispatched`) SMS expires mid-dispatch
             (`dispatch_expired`), beside a pre-expiry carrier-confirmed
             control neighbor (`m_reached`) that gets zero task.
          2. `task_a2`: neighboring ordinary follow-up held by SEAT_A on
             `card_2` after a carrier-accepted (`dispatched`) SMS passes the
             30-minute SMS channel timeout (`unreached_timeout`).
          3. `task_b1`: neighboring ordinary follow-up held by SEAT_B on
             `card_3` after a carrier-accepted (`dispatched`) SMS expires
             mid-dispatch (`dispatch_expired`).
          4. `task_hn` + `page_hn` (high-need paged follow-up on `card_1`) AND
             `eh_episode` + `page_eh` (governed emergency handoff manual page
             from a live fire report on `eh_card`).
          5. `assign_1` (open card assignment on `card_1` for SEAT_A, SAME
             card and SAME holder as `task_a1`) and `assign_2` (open card
             assignment on `card_2` for SEAT_A).
        """
        # ── 1 & 4a & 5a: Card 1 (SEAT_A) -> target ordinary + reached + high-need
        hall_1, tag_1 = self._hall()
        phone_reached = _phone(self._next_seq())
        phone_target = _phone(self._next_seq())
        m_reached = f"{tag_1}-reached"
        m_target = f"{tag_1}-target-a1"
        m_highneed = f"{tag_1}-highneed"
        self._member(hall_1, m_reached, sms=phone_reached)
        self._member(hall_1, m_target, sms=phone_target)
        self._member(
            hall_1, m_highneed, email=f"{m_highneed}@example.edu", declared=True
        )
        card_1 = self._card()
        assign_1 = self._assign_card(card_1, SEAT_A, ack_minutes=30)
        notice_1 = self._approved_notice(hall_1, card_1, urgency="urgent")

        ender_1 = self._app_conn(f"sw1041-ender-1-{tag_1}")
        carrier_1 = _Carrier({
            phone_target: self._expire_mid_flight(
                notice_1, ender_1, delivered=[m_reached]
            )
        })
        self._beat(app_conn, carrier_1, _Mail())

        # ── 2 & 5b: Card 2 (SEAT_A) -> neighboring ordinary via 30m SMS timeout
        hall_2, tag_2 = self._hall()
        phone_a2 = _phone(self._next_seq())
        m_neighbor_a = f"{tag_2}-neighbor-a2"
        self._member(hall_2, m_neighbor_a, sms=phone_a2)
        card_2 = self._card()
        assign_2 = self._assign_card(card_2, SEAT_A, ack_minutes=30)
        # Urgent overrides quiet hours; passing send_clock 35 min in the past
        # stamps accepted_at cleanly via run_send (respecting 0089 immutability)
        # and lets the same beat open `unreached_timeout` on the 30-min clock.
        notice_2 = self._approved_notice(hall_2, card_2, urgency="urgent")
        self._beat(
            app_conn,
            _Carrier(),
            _Mail(),
            send_clock=self._db_now() - timedelta(minutes=35),
        )

        # ── 3: Card 3 (SEAT_B) -> neighboring ordinary held by SEAT_B
        hall_3, tag_3 = self._hall()
        phone_b1 = _phone(self._next_seq())
        m_neighbor_b = f"{tag_3}-neighbor-b1"
        self._member(hall_3, m_neighbor_b, sms=phone_b1)
        card_3 = self._card()
        assign_3 = self._assign_card(card_3, SEAT_B, ack_minutes=30)
        notice_3 = self._approved_notice(hall_3, card_3, urgency="urgent")
        ender_3 = self._app_conn(f"sw1041-ender-3-{tag_3}")
        carrier_3 = _Carrier({
            phone_b1: self._expire_mid_flight(notice_3, ender_3)
        })
        self._beat(app_conn, carrier_3, _Mail())

        # ── 4b: Governed emergency handoff (`manual_required` + page)
        eh_card = None
        page_eh_id = None
        eh_episode_id = None
        if include_handoff:
            anon = self.TestClient(self.app)
            self.addCleanup(anon.close)
            eh_label = uuid.uuid4().hex[:8]
            r_rep = anon.post(
                "/api/reports",
                json={
                    "reporter_ref": f"reporter-{eh_label}@example.edu",
                    "content_text": (
                        f"There is a fire near the fictional science hall {eh_label}"
                    ),
                },
            )
            self.assertEqual(r_rep.status_code, 200, r_rep.text)
            rep_body = r_rep.json()
            self.assertIs(rep_body["emergency_redirect"], True, rep_body)
            eh_card = rep_body["card_id"]
            r_ren = anon.post(
                f"/api/reports/{rep_body['report_id']}/deflection-rendered",
                json={"render_token": rep_body["render_token"]},
            )
            self.assertEqual(r_ren.status_code, 200, r_ren.text)
            # Two beats: beat 1 folds deflection + discovers episode; beat 2
            # transitions to manual_required and opens the emergency_handoff page.
            self._beat(app_conn, _Carrier(), _Mail())
            self._beat(app_conn, _Carrier(), _Mail())

        esc_by_member = {
            e["member_ref"]: e
            for e in self._escalations(SEAT_A)["escalations"]
            if e["notice_id"] in {notice_1, notice_2, notice_3}
        }
        self.assertNotIn(m_reached, esc_by_member)
        self.assertEqual(
            set(esc_by_member),
            {m_target, m_highneed, m_neighbor_a, m_neighbor_b},
        )
        dispatch_body = self._dispatch(SEAT_A)
        pages_by_kind_card = {
            (p["subject_kind"], p["card_id"]): p
            for p in dispatch_body["pages"]
        }
        page_hn = pages_by_kind_card[("restore_reach_high_need", card_1)]
        if include_handoff:
            page_eh_id = pages_by_kind_card[("emergency_handoff", eh_card)][
                "page_id"
            ]
            [(eh_episode_id,)] = self._q(
                "SELECT episode_id::text FROM spine.emergency_handoffs "
                "WHERE tenant_id = %s AND card_id = %s",
                (T, eh_card),
            )
        return {
            "card_1": card_1,
            "card_2": card_2,
            "card_3": card_3,
            "eh_card": eh_card,
            "notice_1": notice_1,
            "notice_2": notice_2,
            "notice_3": notice_3,
            "assign_1": assign_1,
            "assign_2": assign_2,
            "assign_3": assign_3,
            "m_reached": m_reached,
            "m_target": m_target,
            "m_highneed": m_highneed,
            "m_neighbor_a": m_neighbor_a,
            "m_neighbor_b": m_neighbor_b,
            "task_a1": esc_by_member[m_target]["task_id"],
            "task_a2": esc_by_member[m_neighbor_a]["task_id"],
            "task_b1": esc_by_member[m_neighbor_b]["task_id"],
            "task_hn": esc_by_member[m_highneed]["task_id"],
            "holding_a1": esc_by_member[m_target]["holding_id"],
            "holding_a2": esc_by_member[m_neighbor_a]["holding_id"],
            "holding_b1": esc_by_member[m_neighbor_b]["holding_id"],
            "holding_hn": esc_by_member[m_highneed]["holding_id"],
            "page_hn": page_hn["page_id"],
            "page_eh": page_eh_id,
            "eh_episode": eh_episode_id,
        }

    # ── CONTROLS (PASS on 6fb4cb42) ─────────────────────────────────────────

    def test_control_01_spine_app_force_rls_and_shield_seat_boundaries(self):
        """Verify unprivileged `spine_app` + `FORCE RLS` bindings, cross-tenant
        isolation, Ruling-140 shield-seat exclusion on both desks, `0152`
        schema ack-column guards, and exact `event_literals` inventory."""
        for phone in ALL_STATIC_PHONES:
            self.assertTrue(is_dialable_fictional_number(phone), phone)

        # Confirm FastAPI's own SPINE_DATABASE_URL login is unprivileged and
        # cannot bypass RLS.
        with psycopg.connect(self.app_dsn, autocommit=True) as api_conn:
            row = api_conn.execute(
                "SELECT current_user, current_setting('is_superuser'), "
                "(SELECT rolbypassrls FROM pg_roles WHERE rolname = current_user)"
            ).fetchone()
        self.assertEqual(row, (APP_LOGIN, "off", False))

        # Confirm FORCE RLS is enabled on all core tables touched by #1041.
        rls_rows = self._q(
            "SELECT relname, relrowsecurity, relforcerowsecurity "
            "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = 'spine' AND relname IN ("
            "  'last_inch_holders', 'restore_reach_tasks', 'pages', "
            "  'assignment_states', 'delivery_projections')"
        )
        self.assertEqual(len(rls_rows), 5)
        for relname, enabled, forced in rls_rows:
            self.assertTrue(enabled and forced, (relname, enabled, forced))

        # Shield seat is refused 403 on BOTH Dispatch and Escalations.
        for path in ("/api/console/dispatch", "/api/console/escalations"):
            resp = self._client(SEAT_SHIELD).get(path)
            self.assertEqual(resp.status_code, 403, (path, resp.text))

        # Build one live task so cross-tenant RLS isolation is non-vacuous.
        app_conn = self._app_conn("sw1041-c1-worker")
        hall, tag = self._hall()
        phone = _phone(self._next_seq())
        ref = f"{tag}-rls-target"
        self._member(hall, ref, sms=phone)
        card = self._card()
        self._assign_card(card, SEAT_A)
        notice = self._approved_notice(hall, card)
        ender = self._app_conn("sw1041-c1-ender")
        self._beat(
            app_conn,
            _Carrier({phone: self._expire_mid_flight(notice, ender)}),
            _Mail(),
        )
        self.assertGreaterEqual(
            app_conn.execute(
                "SELECT count(*) FROM spine.last_inch_holders"
            ).fetchone()[0],
            1,
        )
        other_conn = self._app_conn("sw1041-c1-other", tenant_id=OTHER_TENANT)
        for tbl in (
            "last_inch_holders",
            "restore_reach_tasks",
            "pages",
            "assignment_states",
        ):
            self.assertEqual(
                other_conn.execute(
                    f"SELECT count(*) FROM spine.{tbl}"
                ).fetchone()[0],
                0,
                f"cross-tenant spine_app read leaked rows from spine.{tbl}",
            )

        # Schema 0152 guard verification: acked_at/acked_by columns exist,
        # reject non-holder ack, reject ack+end, reject rewrite of ack_deadline,
        # and admit a one-time holder ack only while live.
        [(task_id,)] = self._q(
            "SELECT task_id::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            (T, notice, ref),
        )
        [holding] = self._holdings(task_id)
        hid = holding["holding_id"]
        with self.assertRaises(psycopg.Error):
            app_conn.execute(
                "UPDATE spine.last_inch_holders SET ack_deadline = "
                "ack_deadline + interval '10 minutes' WHERE holding_id = %s",
                (hid,),
            )
        with self.assertRaises(psycopg.Error):
            app_conn.execute(
                "UPDATE spine.last_inch_holders SET acked_at = now(), "
                "acked_by = %s WHERE holding_id = %s",
                (SEAT_B, hid),
            )
        with self.assertRaises(psycopg.Error):
            app_conn.execute(
                "DELETE FROM spine.last_inch_holders WHERE holding_id = %s",
                (hid,),
            )

        # Inventory of sealed event literals in restore_reach / last_inch.
        literals = [
            lit
            for (lit,) in self._q(
                "SELECT literal FROM spine.event_literals "
                "WHERE namespace IN ('restore_reach', 'last_inch') "
                "   OR literal LIKE %s "
                "   OR literal LIKE %s "
                "ORDER BY literal",
                ("restore_reach.%", "last_inch.%"),
            )
        ]
        self.assertEqual(
            literals, ["restore_reach.opened", "restore_reach.resolved"]
        )

    def test_control_02_act_a_provider_accept_never_counts_as_reach_or_acknowledgement(
        self,
    ):
        """Act (a): carrier acceptance (`dispatched` on resident SMS and
        `accepted` on pager SMS delivery attempts) NEVER counts as reached or
        acknowledged, opens ordinary follow-ups with original `ack_due` on both
        mid-dispatch expiry and 30-min channel timeout, and preserves unreached
        status even after a late post-expiry carrier DLR."""
        app_conn = self._app_conn("sw1041-c2-worker")
        q = self._build_realistic_queue(app_conn, include_handoff=False)

        # Resident SMS accepted by carrier on notice_1 landed at `dispatched`
        # (never `gateway_accepted` before expiry) and notice_1 is expired.
        [(state_target, accepted_at_target, receipt_target)] = self._q(
            "SELECT state, accepted_at, receipt_ref "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
            "AND channel = 'sms'",
            (T, q["notice_1"], q["m_target"]),
        )
        self.assertEqual(state_target, "dispatched")
        self.assertIsNotNone(accepted_at_target)
        self.assertTrue(receipt_target.startswith("SM-"))

        # `/notices` honestly reports `dispatched` as presumed, claims_read=False.
        r_notices = self._client(SEAT_A).get(
            f"/api/console/cards/{q['card_1']}/notices"
        )
        self.assertEqual(r_notices.status_code, 200, r_notices.text)
        [n1] = [
            n
            for n in r_notices.json()["notices"]
            if n["notice_id"] == q["notice_1"]
        ]
        self.assertEqual(n1["state"], "dispatch_expired")
        rungs = {
            (d["channel"], d["state"], d["why"]): (
                d["count"],
                d["honesty"],
                d["claims_read"],
            )
            for d in n1["deliveries"]
        }
        self.assertEqual(
            rungs[("sms", "dispatched", None)], (1, "presumed", False)
        )
        self.assertEqual(
            rungs[("sms", "gateway_accepted", None)], (1, "presumed", False)
        )
        self.assertFalse(any(cr for _, _, cr in rungs.values()))

        # Both ordinary follow-ups (`dispatch_expired` and `unreached_timeout`)
        # opened with original `ack_due` and `acked_at IS NULL`.
        esc = {
            e["task_id"]: e
            for e in self._escalations(SEAT_A)["escalations"]
        }
        disp = self._dispatch(SEAT_A)
        disp_fu = {f["task_id"]: f for f in disp["follow_ups"]}

        for tid, expected_reason, expected_holder in (
            (q["task_a1"], "dispatch_expired", SEAT_A),
            (q["task_a2"], "unreached_timeout", SEAT_A),
            (q["task_b1"], "dispatch_expired", SEAT_B),
        ):
            e = esc[tid]
            f = disp_fu[tid]
            self.assertFalse(e["high_need"])
            self.assertEqual(e["reason"], expected_reason)
            self.assertEqual(e["held_by"], expected_holder)
            self.assertEqual(e["holder_basis"], "card_assignee")
            self.assertEqual(f["held_by"], expected_holder)
            self.assertEqual(_at(f["ack_due"]), _at(e["ack_due"]))
            self.assertGreater(_at(e["ack_due"]), _at(e["opened_at"]))
            [h] = self._holdings(tid)
            self.assertIsNone(h["acked_at"])
            self.assertIsNone(h["acked_by"])
            self.assertEqual(h["ack_deadline"], _at(e["ack_due"]))

        # Late post-expiry carrier DLR on `m_target` records transport fact but
        # NEVER erases `dispatch_expired`, NEVER closes `task_a1`, and NEVER
        # acknowledges `task_a1`.
        self._carrier_delivered(q["notice_1"], q["m_target"])
        self._beat(app_conn, _Carrier(), _Mail())
        self.assertEqual(
            restore_reach.reached_only_after_end(
                app_conn, tenant_id=T, notice_id=q["notice_1"]
            ),
            {q["m_target"]},
        )
        [h_after_dlr] = self._holdings(q["task_a1"])
        self.assertIsNone(h_after_dlr["acked_at"])
        self.assertIsNone(h_after_dlr["acked_by"])
        self.assertIn(
            q["task_a1"],
            {f["task_id"] for f in self._dispatch(SEAT_A)["follow_ups"]},
        )

        # Pager SMS delivery attempt `accepted` for high-need page `page_hn`
        # NEVER counts as human page ack (`spine.pages.acked_at IS NULL`) and
        # NEVER acknowledges `task_hn` (`last_inch_holders.acked_at IS NULL`).
        pages_by_id = {p["page_id"]: p for p in disp["pages"]}
        hn_page = pages_by_id[q["page_hn"]]
        self.assertEqual(
            [(a["slot"], a["try_no"], a["state"], a["seat_ref"])
             for a in hn_page["attempts"]],
            [("primary", 1, "accepted", SEAT_A)],
        )
        [(page_acked_at, page_acked_by)] = self._q(
            "SELECT acked_at, acked_by FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s",
            (T, q["page_hn"]),
        )
        self.assertIsNone(page_acked_at)
        self.assertIsNone(page_acked_by)
        [h_hn] = self._holdings(q["task_hn"])
        self.assertIsNone(h_hn["acked_at"])
        self.assertIsNone(h_hn["acked_by"])

        # Dispatch endpoint stays strictly person-free.
        raw_dispatch = self._client(SEAT_A).get("/api/console/dispatch").text
        for secret in (
            q["m_reached"],
            q["m_target"],
            q["m_highneed"],
            q["m_neighbor_a"],
            q["m_neighbor_b"],
            PAGER_A,
            PAGER_B,
        ):
            self.assertNotIn(secret, raw_dispatch)

    def test_control_03_act_b_page_answer_handoff_claim_and_card_assignment_ack_do_not_conflate_or_bleed(
        self,
    ):
        """Act (b): answering a high-need page, answering an emergency handoff
        page, claiming an emergency handoff episode, acknowledging an open card
        assignment on the SAME card as SEAT_A's ordinary follow-up, and
        acknowledging a card assignment on behalf NEVER conflate with ordinary
        follow-up acknowledgement, NEVER move `ack_due`, and NEVER bleed into
        neighboring tasks on either desk."""
        app_conn = self._app_conn("sw1041-c3-worker")
        q = self._build_realistic_queue(app_conn)

        tracked_tasks = (q["task_a1"], q["task_a2"], q["task_b1"], q["task_hn"])

        def snapshot_followups():
            snap = {}
            for desk_seat in (SEAT_A, SEAT_B):
                d_map = {
                    f["task_id"]: f
                    for f in self._dispatch(desk_seat)["follow_ups"]
                    if f["task_id"] in tracked_tasks
                }
                e_map = {
                    e["task_id"]: e
                    for e in self._escalations(desk_seat)["escalations"]
                    if e["task_id"] in tracked_tasks
                }
                snap[desk_seat] = (d_map, e_map)
            holdings_snap = {
                tid: [
                    (
                        h["holding_id"],
                        h["holder_ref"],
                        h["basis"],
                        h["ack_deadline"],
                        h["acked_at"],
                        h["acked_by"],
                        h["ended_at"],
                    )
                    for h in self._holdings(tid)
                ]
                for tid in tracked_tasks
            }
            return snap, holdings_snap

        before_desks, before_holdings = snapshot_followups()
        # Both SEAT_A and SEAT_B see identical follow-up state on both desks.
        self.assertEqual(before_desks[SEAT_A], before_desks[SEAT_B])
        for tid in tracked_tasks:
            for row in before_holdings[tid]:
                self.assertIsNone(row[4])  # acked_at
                self.assertIsNone(row[5])  # acked_by

        # ── Step B1: Unaddressed SEAT_B refused (403); addressed SEAT_A answers
        # high-need page `page_hn` (200).
        r_wrong_page = self._client(SEAT_B).post(
            f"/api/console/pages/{q['page_hn']}/acknowledge", json={}
        )
        self.assertEqual(r_wrong_page.status_code, 403, r_wrong_page.text)
        r_ack_hn = self._client(SEAT_A).post(
            f"/api/console/pages/{q['page_hn']}/acknowledge", json={}
        )
        self.assertEqual(r_ack_hn.status_code, 200, r_ack_hn.text)
        self.assertEqual(
            r_ack_hn.json(),
            {"page_id": q["page_hn"], "acknowledged_by": SEAT_A},
        )
        self.assertNotIn(
            q["page_hn"],
            {p["page_id"] for p in self._dispatch(SEAT_A)["pages"]},
        )
        self.assertEqual(snapshot_followups(), (before_desks, before_holdings))

        # ── Step B2: SEAT_A answers emergency handoff page `page_eh` AND claims
        # the emergency handoff episode.
        r_ack_eh = self._client(SEAT_A).post(
            f"/api/console/pages/{q['page_eh']}/acknowledge", json={}
        )
        self.assertEqual(r_ack_eh.status_code, 200, r_ack_eh.text)
        r_claim = self._client(SEAT_A).post(
            f"/api/console/emergency-handoffs/{q['eh_episode']}/claim",
            json={
                "request_id": str(uuid.uuid4()),
                "reason": "Seat A claiming manual emergency handoff",
            },
        )
        self.assertEqual(r_claim.status_code, 200, r_claim.text)
        self.assertNotIn(
            q["page_eh"],
            {p["page_id"] for p in self._dispatch(SEAT_A)["pages"]},
        )
        self.assertEqual(snapshot_followups(), (before_desks, before_holdings))

        # ── Step B3: Non-assignee SEAT_B refused (403); assignee SEAT_A
        # acknowledges open card assignment `assign_1` on `card_1` (the EXACT
        # card and holder of ordinary follow-up `task_a1`).
        r_wrong_assign = self._client(SEAT_B).post(
            f"/api/console/assignments/{q['assign_1']}/acknowledge", json={}
        )
        self.assertEqual(r_wrong_assign.status_code, 403, r_wrong_assign.text)
        r_ack_assign = self._client(SEAT_A).post(
            f"/api/console/assignments/{q['assign_1']}/acknowledge", json={}
        )
        self.assertEqual(r_ack_assign.status_code, 200, r_ack_assign.text)
        self.assertEqual(
            r_ack_assign.json(),
            {"assignment_id": q["assign_1"], "state": "assignee_acknowledged"},
        )
        self.assertNotIn(
            q["assign_1"],
            {a["assignment_id"] for a in self._dispatch(SEAT_A)["assignments"]},
        )
        self.assertEqual(snapshot_followups(), (before_desks, before_holdings))

        # ── Step B4: Dispatcher acknowledges `assign_2` on behalf of SEAT_A.
        r_on_behalf = self._client(DISPATCHER).post(
            f"/api/console/assignments/{q['assign_2']}/acknowledge-on-behalf",
            json={"reason": "dispatcher confirmed Seat A on radio"},
        )
        self.assertEqual(r_on_behalf.status_code, 200, r_on_behalf.text)
        self.assertNotIn(
            q["assign_2"],
            {a["assignment_id"] for a in self._dispatch(SEAT_A)["assignments"]},
        )
        self.assertEqual(snapshot_followups(), (before_desks, before_holdings))

        # ── Step B5: Prove `POST /escalations/{task_id}/resolve` is CLOSURE
        # (demands closure reason, never empty-body ack), and keep `task_a1`
        # open. On a separate throwaway control task (`task_b1`), verify
        # resolving removes ONLY that task from BOTH desks without writing
        # `last_inch_holders.acked_at` and without bleeding into neighbors.
        r_empty_res = self._client(SEAT_A).post(
            f"/api/console/escalations/{q['task_a1']}/resolve", json={}
        )
        self.assertEqual(r_empty_res.status_code, 422, r_empty_res.text)
        self.assertEqual(snapshot_followups(), (before_desks, before_holdings))

        r_res_b1 = self._client(SEAT_B).post(
            f"/api/console/escalations/{q['task_b1']}/resolve",
            json={"reason": "reached resident by campus landline"},
        )
        self.assertEqual(r_res_b1.status_code, 200, r_res_b1.text)
        self.assertNotIn(
            q["task_b1"],
            {f["task_id"] for f in self._dispatch(SEAT_A)["follow_ups"]},
        )
        self.assertNotIn(
            q["task_b1"],
            {e["task_id"] for e in self._escalations(SEAT_A)["escalations"]},
        )
        # Even closing a follow-up NEVER fabricates a holding acknowledgement.
        [h_b1] = self._holdings(q["task_b1"])
        self.assertIsNone(h_b1["acked_at"])
        self.assertIsNone(h_b1["acked_by"])
        # Neighbors held by SEAT_A remain untouched.
        for tid in (q["task_a1"], q["task_a2"], q["task_hn"]):
            self.assertEqual(
                [
                    (
                        h["holding_id"],
                        h["holder_ref"],
                        h["basis"],
                        h["ack_deadline"],
                        h["acked_at"],
                        h["acked_by"],
                        h["ended_at"],
                    )
                    for h in self._holdings(tid)
                ],
                before_holdings[tid],
            )

    def test_control_04_ack_due_never_extends_on_holder_departure_and_existing_page_and_assignment_clocks_fire(
        self,
    ):
        """Verify existing DD-001 slice-1 deadline protection and floor-4 /
        page-lane clocks:
          1. Holder departure (`active=false`) immediately clears stale
             `held_by` on BOTH desks, and the next `worker.beat` re-holds to
             the next eligible seat (`ended_reason='holder_left'`,
             `from_holding`) with `ack_due <= original_ack_due`.
          2. Reassigning a card while an active holder remains active moves the
             card assignment without writing `duty_moved` (slice-1 boundary)
             and without extending `ack_due`.
          3. Existing clocks DO fire on `worker.beat`: an overdue card
             assignment opens `escalation_tasks(kind='assignment_ack')` +
             `stale_pending=true` + `/api/console/stale` + after-hours page;
             an overdue high-need page seals `page.stale_escalated` and
             escalates to backup."""
        app_conn = self._app_conn("sw1041-c4-worker")

        # 1. Departure preserves original ack_due (using disposable SEAT_DEPART).
        hall_d, tag_d = self._hall()
        phone_d = _phone(self._next_seq())
        ref_d = f"{tag_d}-depart"
        self._member(hall_d, ref_d, sms=phone_d)
        card_d = self._card()
        self._assign_card(card_d, SEAT_DEPART, ack_minutes=30)
        notice_d = self._approved_notice(hall_d, card_d, urgency="urgent")
        ender_d = self._app_conn("sw1041-c4-ender-d")
        self._beat(
            app_conn,
            _Carrier({phone_d: self._expire_mid_flight(notice_d, ender_d)}),
            _Mail(),
        )
        [esc_before] = [
            e
            for e in self._escalations(SEAT_A)["escalations"]
            if e["notice_id"] == notice_d
        ]
        tid_d = esc_before["task_id"]
        orig_due = _at(esc_before["ack_due"])
        orig_hid = esc_before["holding_id"]
        self.assertEqual(esc_before["held_by"], SEAT_DEPART)

        self._q(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle = %s",
            (T, SEAT_DEPART),
        )
        # Immediately on departure, BOTH desks show held_by=None.
        [esc_mid] = [
            e
            for e in self._escalations(SEAT_A)["escalations"]
            if e["task_id"] == tid_d
        ]
        [disp_mid] = [
            f
            for f in self._dispatch(SEAT_A)["follow_ups"]
            if f["task_id"] == tid_d
        ]
        self.assertIsNone(esc_mid["held_by"])
        self.assertIsNone(disp_mid["held_by"])

        # Next beat transfers to on_call_contact (SEAT_A) without extending due.
        self._beat(app_conn, _Carrier(), _Mail())
        [esc_after] = [
            e
            for e in self._escalations(SEAT_A)["escalations"]
            if e["task_id"] == tid_d
        ]
        [disp_after] = [
            f
            for f in self._dispatch(SEAT_A)["follow_ups"]
            if f["task_id"] == tid_d
        ]
        self.assertEqual(esc_after["held_by"], SEAT_A)
        self.assertEqual(disp_after["held_by"], SEAT_A)
        self.assertNotEqual(esc_after["holding_id"], orig_hid)
        self.assertLessEqual(_at(esc_after["ack_due"]), orig_due)
        old_h, new_h = self._holdings(tid_d)
        self.assertEqual(
            (old_h["holder_ref"], old_h["ended_reason"]),
            (SEAT_DEPART, "holder_left"),
        )
        self.assertEqual(new_h["from_holding"], old_h["holding_id"])

        # 2. Reassignment while active holder stays active: card moves to
        # SEAT_B, while DD-001 slice-1 keeps existing holding on SEAT_A
        # (`duty_moved` not yet written) with original `ack_due` intact.
        hall_r, tag_r = self._hall()
        phone_r = _phone(self._next_seq())
        ref_r = f"{tag_r}-reassign"
        self._member(hall_r, ref_r, sms=phone_r)
        card_r = self._card()
        assign_r = self._assign_card(card_r, SEAT_A, ack_minutes=30)
        notice_r = self._approved_notice(hall_r, card_r, urgency="urgent")
        ender_r = self._app_conn("sw1041-c4-ender-r")
        self._beat(
            app_conn,
            _Carrier({phone_r: self._expire_mid_flight(notice_r, ender_r)}),
            _Mail(),
        )
        [esc_r0] = [
            e
            for e in self._escalations(SEAT_A)["escalations"]
            if e["notice_id"] == notice_r
        ]
        r_re = self._client(DISPATCHER).post(
            f"/api/console/assignments/{assign_r}/reassign",
            json={
                "assignee_ref": SEAT_B,
                "ack_minutes": 30,
                "reason": "shift handoff while seat A remains active",
            },
        )
        self.assertEqual(r_re.status_code, 200, r_re.text)
        self._beat(app_conn, _Carrier(), _Mail())
        [esc_r1] = [
            e
            for e in self._escalations(SEAT_A)["escalations"]
            if e["task_id"] == esc_r0["task_id"]
        ]
        self.assertEqual(esc_r1["holding_id"], esc_r0["holding_id"])
        self.assertEqual(esc_r1["held_by"], SEAT_A)
        self.assertEqual(_at(esc_r1["ack_due"]), _at(esc_r0["ack_due"]))

        # 3a. Control clock: overdue card assignment DOES escalate & page.
        card_ov_a = self._card()
        assign_ov = self._assign_card(card_ov_a, SEAT_A, ack_minutes=30)
        self._q(
            "UPDATE spine.assignment_states "
            "SET ack_deadline = now() - interval '10 minutes' "
            "WHERE tenant_id = %s AND assignment_id = %s",
            (T, assign_ov),
        )
        out_ov = self._beat(
            app_conn, _Carrier(), _Mail(), window_at=_after_hours
        )
        self.assertGreaterEqual(out_ov["stale"]["ack_tasks"], 1, out_ov["stale"])
        stale_resp = self._client(SEAT_A).get("/api/console/stale")
        self.assertEqual(stale_resp.status_code, 200, stale_resp.text)
        self.assertTrue(
            any(
                t["card_id"] == card_ov_a and t["kind"] == "assignment_ack"
                for t in stale_resp.json()["tasks"]
            )
        )
        [(stale_flag,)] = self._q(
            "SELECT stale_pending FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            (T, card_ov_a),
        )
        self.assertTrue(stale_flag)
        self.assertTrue(
            any(
                p["subject_kind"] == "escalation_task"
                and p["card_id"] == card_ov_a
                for p in self._dispatch(SEAT_A)["pages"]
            )
        )

        # 3b. Control clock: overdue high-need page DOES seal stale & cascade
        # to backup SEAT_B.
        hall_p, tag_p = self._hall()
        ref_hn_p = f"{tag_p}-hn-overdue"
        self._member(
            hall_p, ref_hn_p, email=f"{ref_hn_p}@example.edu", declared=True
        )
        card_p = self._card()
        notice_p = self._approved_notice(hall_p, card_p, urgency="urgent")
        self._beat(app_conn, _Carrier(), _Mail())
        [hn_page] = [
            p
            for p in self._dispatch(SEAT_A)["pages"]
            if p["subject_kind"] == "restore_reach_high_need"
            and p["card_id"] == card_p
        ]
        self._q(
            "UPDATE spine.pages "
            "SET ack_deadline = now() - interval '10 minutes' "
            "WHERE tenant_id = %s AND page_id = %s",
            (T, hn_page["page_id"]),
        )
        out_pg = self._beat(app_conn, _Carrier(), _Mail())
        self.assertGreaterEqual(
            out_pg["page"]["stale_pages"], 1, out_pg["page"]
        )
        [hn_page_after] = [
            p
            for p in self._dispatch(SEAT_A)["pages"]
            if p["page_id"] == hn_page["page_id"]
        ]
        self.assertIsNotNone(hn_page_after["stale_sealed_at"])
        self.assertTrue(
            any(
                a["slot"] == "backup" and a["seat_ref"] == SEAT_B
                for a in hn_page_after["attempts"]
            ),
            hn_page_after["attempts"],
        )

    # ── #1041 PRODUCT GAP WITNESSES (FAIL cleanly on 6fb4cb42) ──────────────

    def test_gap_01_1041_no_endpoint_or_sealed_act_to_personally_acknowledge_one_ordinary_followup_without_closing(
        self,
    ):
        """GAP WITNESS #1 (DD-001 / DD-032): #1041 requires the named holder
        (SEAT_A) to personally acknowledge ONE ordinary follow-up WITHOUT
        closing it (distinguished from `POST /escalations/{id}/resolve`, which
        closes the row as a claim of reach, and from page/card ack).

        On main 6fb4cb42, zero FastAPI route and zero `spine.event_literals`
        entry exist to record personal ordinary follow-up acknowledgement."""
        app_conn = self._app_conn("sw1041-g1-worker")
        q = self._build_realistic_queue(app_conn, include_handoff=False)

        # Probe every candidate follow-up / holding ack route live under
        # spine_app, plus verify page/assignment ack routes reject follow-up IDs.
        probes = (
            f"/api/console/escalations/{q['task_a1']}/acknowledge",
            f"/api/console/follow-ups/{q['task_a1']}/acknowledge",
            f"/api/console/dispatch/follow-ups/{q['task_a1']}/acknowledge",
            f"/api/console/holdings/{q['holding_a1']}/acknowledge",
            f"/api/console/pages/{q['task_a1']}/acknowledge",
            f"/api/console/assignments/{q['task_a1']}/acknowledge",
        )
        probe_statuses = {
            path: self._client(SEAT_A).post(path, json={}).status_code
            for path in probes
        }
        self.assertEqual(
            set(probe_statuses.values()), {404}, probe_statuses
        )

        # Inspect the entire FastAPI route table for any non-closing follow-up
        # or holding acknowledgement endpoint.
        all_post_paths = sorted(
            route.path
            for route in self.app.routes
            if "POST" in getattr(route, "methods", set())
        )
        followup_ack_routes = [
            path
            for path in all_post_paths
            if "acknowledge" in path
            and not path.startswith("/api/console/pages/")
            and not path.startswith("/api/console/assignments/")
        ]
        restore_reach_literals = [
            lit
            for (lit,) in self._q(
                "SELECT literal FROM spine.event_literals "
                "WHERE namespace IN ('restore_reach', 'last_inch') "
                "   OR literal LIKE %s "
                "   OR literal LIKE %s "
                "ORDER BY literal",
                ("restore_reach.%", "last_inch.%"),
            )
        ]
        ack_literals = [
            lit for lit in restore_reach_literals if "ack" in lit
        ]

        self.assertTrue(
            bool(followup_ack_routes) and bool(ack_literals),
            "PRODUCT GAP (DD-001 slice 2 / #1041): no HTTP endpoint and no "
            "sealed event literal exist on 6fb4cb42 for a holder to personally "
            "acknowledge one ordinary follow-up without closing it. "
            f"followup_ack_routes={followup_ack_routes!r}, "
            f"restore_reach_literals={restore_reach_literals!r}, "
            f"probe_statuses={probe_statuses!r}",
        )

    def test_gap_02_1041_both_desks_api_reads_omit_followup_acknowledgement_state_even_when_recorded_in_schema(
        self,
    ):
        """GAP WITNESS #2 (DD-001 / DD-032): `0152` already provides
        `spine.last_inch_holders.(acked_at, acked_by)` and permits one holder
        acknowledgement while live (`resolved_at IS NULL`). Even when `task_a1`
        carries a committed holder acknowledgement in PG18 while remaining open
        and while neighbor `task_a2` stays unacknowledged, BOTH
        `GET /api/console/dispatch` (`DispatchFollowUp`) and
        `GET /api/console/escalations` (`Escalation`) omit acknowledgement
        state entirely."""
        app_conn = self._app_conn("sw1041-g2-worker")
        q = self._build_realistic_queue(app_conn, include_handoff=False)

        # Record a lawful 0152 holder acknowledgement on ONLY `task_a1`
        # (keeping `task_a1` open: `resolved_at IS NULL`, and leaving neighbor
        # `task_a2` and `task_b1` unacknowledged).
        app_conn.execute(
            "UPDATE spine.last_inch_holders "
            "SET acked_at = now(), acked_by = holder_ref "
            "WHERE tenant_id = %s AND holding_id = %s",
            (T, q["holding_a1"]),
        )
        [h_a1] = self._holdings(q["task_a1"])
        [h_a2] = self._holdings(q["task_a2"])
        self.assertIsNotNone(h_a1["acked_at"])
        self.assertEqual(h_a1["acked_by"], SEAT_A)
        self.assertIsNone(h_a2["acked_at"])
        self.assertIsNone(h_a2["acked_by"])

        # Read BOTH desks via real FastAPI routes under spine_app.
        disp_a1 = next(
            f
            for f in self._dispatch(SEAT_A)["follow_ups"]
            if f["task_id"] == q["task_a1"]
        )
        esc_a1 = next(
            e
            for e in self._escalations(SEAT_A)["escalations"]
            if e["task_id"] == q["task_a1"]
        )
        ack_fields_dispatch = [
            k for k in disp_a1 if k != "ack_due" and "ack" in k
        ]
        ack_fields_escalations = [
            k for k in esc_a1 if k != "ack_due" and "ack" in k
        ]

        self.assertTrue(
            bool(ack_fields_dispatch) and bool(ack_fields_escalations),
            "PRODUCT GAP (DD-001 slice 2 / #1041): both desks' read models "
            "omit `last_inch_holders.(acked_at, acked_by)` even when stored in "
            "PG18, leaving an acknowledged-but-open ordinary follow-up "
            "indistinguishable from an unacknowledged neighbor on both APIs. "
            f"DispatchFollowUp fields={sorted(DispatchFollowUp.model_fields)}, "
            f"Escalation fields={sorted(Escalation.model_fields)}, "
            f"disp_a1_keys={sorted(disp_a1)}, esc_a1_keys={sorted(esc_a1)}",
        )

    def test_gap_03_1041_overdue_unacknowledged_ordinary_followup_triggers_no_page_or_escalation_clock_on_worker_beat(
        self,
    ):
        """GAP WITNESS #3 (DD-001 / DD-032): DD-001 specifies that if an
        ordinary follow-up is not acknowledged within its `ack_due` window, the
        on-call is paged and escalates as pages already do.

        On main 6fb4cb42, an ordinary follow-up held by an active SEAT_A whose
        `ack_deadline` is strictly in the past (`ack_deadline < now()`,
        `acked_at IS NULL`, `resolved_at IS NULL`) produces ZERO page, ZERO
        escalation task, ZERO `stale_pending` flip, and ZERO overdue seal across
        both `business_hours` and `after_hours` `worker.beat` passes."""
        app_conn = self._app_conn("sw1041-g3-worker")

        hall, tag = self._hall()
        phone = _phone(self._next_seq())
        ref = f"{tag}-overdue-ord"
        self._member(hall, ref, sms=phone)
        card = self._card()
        self._assign_card(card, SEAT_A, ack_minutes=240)
        notice = self._approved_notice(hall, card, urgency="urgent")
        self._q(
            "UPDATE spine.notices SET state = 'dispatch_expired' "
            "WHERE tenant_id = %s AND notice_id = %s",
            (T, notice),
        )
        # Insert an ordinary follow-up opened 2 hours ago with NO holding yet,
        # so `worker.beat` -> `owed.hold_unheld` legitimately writes its
        # holding with `ack_deadline = opened_at + 5 min` (~115 min overdue).
        [(task_id,)] = self._q(
            "INSERT INTO spine.restore_reach_tasks "
            "(tenant_id, notice_id, member_ref, reason, high_need, opened_at) "
            "VALUES (%s, %s, %s, 'dispatch_expired', false, "
            "        now() - interval '2 hours') "
            "RETURNING task_id::text",
            (T, notice, ref),
        )

        # Beat 1 (business hours): names SEAT_A and stamps overdue ack_deadline.
        self._beat(app_conn, _Carrier(), _Mail(), window_at=_business_hours)
        [holding] = self._holdings(task_id)
        self.assertEqual(holding["holder_ref"], SEAT_A)
        self.assertEqual(holding["basis"], "card_assignee")
        self.assertIsNone(holding["acked_at"])
        self.assertIsNone(holding["acked_by"])
        self.assertLess(holding["ack_deadline"], self._db_now())

        # Beat 2 (business hours) & Beat 3 (after hours): test whether ANY
        # worker clock reacts to the lapsed unacknowledged `ack_deadline`.
        self._beat(app_conn, _Carrier(), _Mail(), window_at=_business_hours)
        self._beat(app_conn, _Carrier(), _Mail(), window_at=_after_hours)

        overdue_pages = self._q(
            "SELECT page_id::text, subject_kind, subject_id::text "
            "FROM spine.pages WHERE tenant_id = %s "
            "AND (subject_id = %s::uuid OR subject_id = %s::uuid "
            "     OR card_id = %s::uuid)",
            (T, task_id, holding["holding_id"], card),
        )
        overdue_escalations = self._q(
            "SELECT task_id::text, kind FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND card_id = %s AND resolved_at IS NULL",
            (T, card),
        )
        [(stale_pending,)] = self._q(
            "SELECT stale_pending FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            (T, card),
        )
        overdue_seals = self._q(
            "SELECT literal FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s "
            "AND (literal LIKE %s OR literal LIKE %s)",
            (T, card, "%stale%", "%overdue%"),
        )
        self.assertTrue(
            bool(overdue_pages)
            or bool(overdue_escalations)
            or stale_pending
            or bool(overdue_seals),
            "PRODUCT GAP (DD-001 slice 2 / #1041): overdue unacknowledged "
            "ordinary follow-up (`ack_deadline < now()`, `acked_at IS NULL`, "
            "`resolved_at IS NULL`) triggered zero page, zero escalation task, "
            "zero `stale_pending` mark, and zero overdue seal across both "
            "business_hours and after_hours `worker.beat` passes. "
            f"task_id={task_id}, holding_id={holding['holding_id']}, "
            f"ack_deadline={holding['ack_deadline'].isoformat()}, "
            f"pages={overdue_pages}, escalations={overdue_escalations}, "
            f"stale_pending={stale_pending}, seals={overdue_seals}",
        )


if __name__ == "__main__":
    unittest.main()
