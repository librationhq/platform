"""Independent first-journey baseline witness on main@60b7c032.

Core question:
    On main@60b7c032, can every admitted web danger signal start the
    authorized campus handoff if the browser never shows help?

This module is a read-only baseline witness (zero product edits, fictional
data only, physically closed sending boundary via GovernedHandoffFake and
LocalFakeReceiver). Every HTTP door, worker beat, drain, and readmission runs
against live PostgreSQL 18 as the restricted application role ``spine_app``
(NOSUPERUSER, NOBYPASSRLS, FORCE RLS). Fixture setup and raw-table reads use
the owner connection.
"""
from __future__ import annotations

import json
import os
import pathlib
import sqlite3
import sys
import tempfile
import unittest
import uuid
from contextlib import closing
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import escalation, worker  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage import handoff, handoff_fake, release  # noqa: E402

SEAT = "dean-rivera"
ONCALL = "ops-lead"
SHIELD_OFFICER = "shield-officer"
SANDBOX_PW = "meridian-sandbox"
SESSION_SECRET = "fictional-urgent-admission-baseline-secret"

EP_PRIMARY = "+12015550171"
EP_BACKUP = "+12015550172"
REPORTER_EMAIL = "alex.reporter@example.edu"
APPELLANT_EMAIL = "jordan.appeal@example.edu"


class LocalFakeReceiver:
    """In-process fake SMS wire implementing notify.sms.SmsAdapter (wire='fake').

    Physically closed boundary: zero network calls, zero live contacts.
    """

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        ref = f"fake-sms-{len(self.sent) + 1:04d}"
        self.sent.append({
            "endpoint": endpoint,
            "body": body,
            "client_ref": client_ref,
            "provider_ref": ref,
        })
        return ref


def _tag() -> str:
    """Alphabetic-only tag so no random digits trip phone-number checks."""
    return uuid.uuid4().hex.translate(str.maketrans("0123456789", "ghijklmnop"))


def _danger(tag: str, kind: str = "fire") -> str:
    text = {
        "fire": f"There is a fire and smoke in fictional {tag} hall and someone is trapped.",
        "collapse": f"The roof in fictional {tag} wing just collapsed and someone is bleeding.",
        "gas": f"Strong gas leak in fictional {tag} lab, people are dizzy, call 911.",
    }[kind]
    if not tripwire_hit(text):
        raise AssertionError("fixture danger text missed tripwire")
    return text


def _calm(tag: str) -> str:
    text = f"The west corridor lamp in fictional {tag} hall flickers intermittently."
    if tripwire_hit(text):
        raise AssertionError("fixture calm text unexpectedly tripped wire")
    return text


class UrgentAdmissionBaseline60b7c032Test(unittest.TestCase):
    """Live PG18 (spine_app + FORCE RLS) baseline witnesses on main@60b7c032."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        cls.owner = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner.close)

    def setUp(self) -> None:
        self.tenant_id = self._provision_campus(synthetic=True)
        self.env_patch = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": self.app_dsn,
                "SPINE_TENANT_ID": self.tenant_id,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        self.env_patch.start()
        self.addCleanup(self.env_patch.stop)

        self.client = TestClient(api_app.app, raise_server_exceptions=False)
        self.addCleanup(self.client.close)

        self.app = self._open_app_conn(self.tenant_id)
        who = self.app.execute(
            "SELECT current_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user"
        ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))

        self.fake_path, self.fake = self._make_handoff_fake()
        self.sms_wire = LocalFakeReceiver()

    def _open_app_conn(self, tenant_id: str) -> psycopg.Connection:
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _provision_campus(self, *, synthetic: bool) -> str:
        """Clone seeded Meridian Ridge graph, operators, and roles onto a fresh campus."""
        seed = db_util.TENANT
        tid = str(uuid.uuid4())
        slug = f"urgent-baseline-{_tag()[:12]}"
        with self.owner.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, %s)",
                (tid, slug, f"Fictional Baseline Campus {slug}", synthetic),
            )
            for table in ("graph_releases", "graph_nodes", "graph_edges"):
                cols = [
                    r[0]
                    for r in cur.execute(
                        "SELECT a.attname FROM pg_attribute a "
                        "JOIN pg_class c ON c.oid = a.attrelid "
                        "WHERE c.relnamespace = 'spine'::regnamespace "
                        "AND c.relname = %s AND a.attnum > 0 "
                        "AND NOT a.attisdropped AND a.attgenerated = '' "
                        "ORDER BY a.attnum",
                        (table,),
                    ).fetchall()
                ]
                names = ",".join('"' + c.replace('"', '""') + '"' for c in cols)
                sel = ",".join(
                    "%s::uuid" if c == "tenant_id" else 'g."' + c.replace('"', '""') + '"'
                    for c in cols
                )
                cur.execute(
                    f"INSERT INTO spine.{table} ({names}) "
                    f"SELECT {sel} FROM spine.{table} g WHERE g.tenant_id = %s",
                    (tid, seed),
                )
            cur.execute(
                "INSERT INTO spine.operators "
                "(tenant_id, handle, display_name, password_hash, active) "
                "SELECT %s, handle, display_name, password_hash, active "
                "FROM spine.operators WHERE tenant_id = %s",
                (tid, seed),
            )
            if synthetic:
                cur.execute(
                    "INSERT INTO spine.operator_roles "
                    "(tenant_id, handle, role, zone, granted_by) "
                    "SELECT %s, handle, role, zone, granted_by "
                    "FROM spine.operator_roles WHERE tenant_id = %s",
                    (tid, seed),
                )
            else:
                cur.execute(
                    "INSERT INTO spine.operator_roles "
                    "(tenant_id, handle, role, zone, granted_by) "
                    "SELECT %s, handle, role, zone, granted_by "
                    "FROM spine.operator_roles WHERE tenant_id = %s "
                    "AND role NOT IN ('shield_officer', 'shield_backup')",
                    (tid, seed),
                )
        return tid

    def _make_handoff_fake(self) -> tuple[pathlib.Path, handoff_fake.GovernedHandoffFake]:
        tmp_store = tempfile.TemporaryDirectory(prefix="fictional-eh-store-")
        self.addCleanup(tmp_store.cleanup)
        tmp_enroll = tempfile.TemporaryDirectory(prefix="fictional-eh-enroll-")
        self.addCleanup(tmp_enroll.cleanup)
        enrollment = pathlib.Path(tmp_enroll.name).resolve() / "enrollment.json"
        path, store_uuid = handoff_fake.initialize_fake_store(
            pathlib.Path(tmp_store.name).resolve(), enrollment=enrollment
        )
        return path, handoff_fake.GovernedHandoffFake(
            path, store_uuid=store_uuid, enrollment=enrollment
        )

    def _login(self, handle: str = SEAT) -> None:
        self.client.cookies.clear()
        resp = self.client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": SANDBOX_PW},
        )
        self.assertEqual(resp.status_code, 200, resp.text)

    def _setup_oncall_roster(self) -> None:
        self._login(SEAT)
        resp = self.client.put(
            "/api/console/oncall/roster",
            json={
                "primary_ref": ONCALL,
                "primary_endpoint": EP_PRIMARY,
                "backup_ref": SEAT,
                "backup_endpoint": EP_BACKUP,
            },
        )
        self.client.cookies.clear()
        self.assertEqual(resp.status_code, 200, resp.text)

    def _ratify_handoff_artifact(self, *, mode: str = "fake_auto", fold: bool = True) -> dict:
        self._login(SEAT)
        row = self.owner.execute(
            "SELECT artifact_id FROM spine.emergency_handoff_heads WHERE tenant_id = %s",
            (self.tenant_id,),
        ).fetchone()
        body = {
            "request_id": str(uuid.uuid4()),
            "replaces_artifact_id": str(row[0]) if row else None,
            "reason": "Fictional standing emergency handoff authorization for baseline.",
            "owner_handle": SEAT,
            "contacts": [
                {"contact_ref": "fictional-safety-desk", "endpoint": "555-0171"},
                {"contact_ref": "fictional-backup-desk", "endpoint": "555-0172"},
            ],
            "template_id": "fictional_referral_v1",
            "mode": mode,
        }
        resp = self.client.post("/api/console/emergency-handoff/artifacts", json=body)
        self.client.cookies.clear()
        self.assertEqual(resp.status_code, 201, resp.text)
        if fold:
            fold_staging(self.app, tenant_id=self.tenant_id)
        return resp.json()

    def _beat(
        self,
        *,
        adapter=None,
        window: str | None = "business_hours",
        expect_errors: bool = False,
    ) -> dict:
        now = self.owner.execute("SELECT clock_timestamp()").fetchone()[0]
        window_at = (lambda _ts: window) if window is not None else None
        out = worker.beat(
            self.app,
            tenant_id=self.tenant_id,
            adapter=adapter,
            window_at=window_at,
            now=now,
            claimant="fictional-baseline-worker",
        )
        if not expect_errors:
            self.assertEqual(out["errors"], {}, out["errors"])
        return out

    def _fake_receipts(self, tenant_id: str | None = None) -> list[dict]:
        tid = tenant_id or self.tenant_id
        with closing(
            sqlite3.connect(self.fake_path.as_uri() + "?mode=rw", uri=True)
        ) as store:
            return [
                json.loads(r[0])
                for r in store.execute(
                    "SELECT receipt FROM receipts WHERE tenant_id = ? ORDER BY attempt_id",
                    (tid,),
                ).fetchall()
            ]

    def _console_get(self, path: str, *, handle: str = SEAT) -> dict:
        self._login(handle)
        try:
            resp = self.client.get(path)
        finally:
            self.client.cookies.clear()
        self.assertEqual(resp.status_code, 200, f"GET {path}: {resp.status_code} {resp.text}")
        return resp.json()

    def _console_post(self, path: str, body: dict, *, handle: str = SEAT):
        self._login(handle)
        try:
            return self.client.post(path, json=body)
        finally:
            self.client.cookies.clear()

    def _staging_rows(self, card_id: str, literal: str) -> list[tuple]:
        return self.owner.execute(
            "SELECT staging_seq, created_at, folded, payload "
            "FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = %s "
            "ORDER BY staging_seq",
            (self.tenant_id, card_id, literal),
        ).fetchall()

    def _card_row(self, card_id: str) -> tuple:
        return self.owner.execute(
            "SELECT base, overlay, created_at, stale_pending "
            "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (self.tenant_id, card_id),
        ).fetchone()

    def _episode_row(self, card_id: str) -> dict | None:
        row = self.owner.execute(
            "SELECT to_jsonb(h) FROM spine.emergency_handoffs h "
            "WHERE tenant_id = %s AND card_id = %s",
            (self.tenant_id, card_id),
        ).fetchone()
        return row[0] if row else None

    def _pages_for_card(self, card_id: str) -> list[dict]:
        return [
            r[0]
            for r in self.owner.execute(
                "SELECT to_jsonb(p) FROM spine.pages p "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY sent_at, page_id",
                (self.tenant_id, card_id),
            ).fetchall()
        ]

    def _age_card(self, card_id: str, minutes: int = 3) -> None:
        """FIXTURE clock helper (owner connection): age card birth clock."""
        self.owner.execute(
            "UPDATE spine.cards SET created_at = clock_timestamp() - make_interval(mins => %s) "
            "WHERE tenant_id = %s AND card_id = %s",
            (minutes, self.tenant_id, card_id),
        )

    def _submit_calm_report(self, tag: str | None = None) -> dict:
        resp = self.client.post(
            "/api/reports",
            json={"content_text": _calm(tag or _tag()), "reporter_ref": REPORTER_EMAIL},
        )
        self.assertEqual(resp.status_code, 200, resp.text)
        data = resp.json()
        self.assertEqual(data["disposition"], "admitted")
        self.assertIs(data["emergency_redirect"], False)
        return data

    def _close_not_campus(self, card_id: str) -> None:
        resp = self._console_post(
            f"/api/console/cards/{card_id}/not-campus",
            {"reason": "Fictional baseline fixture: closed not-campus."},
        )
        self.assertEqual(resp.status_code, 200, resp.text)

    def _fill_web_window(self) -> list[str]:
        """Land exactly ADMISSION['unverified_per_window'] (20) calm web reports."""
        cap = damper.ADMISSION["unverified_per_window"]
        card_ids = []
        for _ in range(cap):
            data = self._submit_calm_report()
            card_ids.append(data["card_id"])
        return card_ids

    def _expire_filler_reports(self, card_ids: list[str], minutes: int = 3) -> None:
        """FIXTURE clock helper (owner connection): move filler reports outside 60s window."""
        self.owner.execute(
            "UPDATE spine.reports SET received_at = now() - make_interval(mins => %s) "
            "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[])",
            (minutes, self.tenant_id, card_ids),
        )

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 1 — Direct web report: rendered control vs browser disappeared
    # ═══════════════════════════════════════════════════════════════════════
    def test_01_direct_web_report_control_rendered_vs_browser_disappeared(self) -> None:
        self._setup_oncall_roster()
        artifact = self._ratify_handoff_artifact(mode="fake_auto", fold=True)

        # Control: browser submits AND confirms deflection-rendered.
        ctrl_resp = self.client.post(
            "/api/reports",
            json={"content_text": _danger(_tag(), "fire"), "reporter_ref": REPORTER_EMAIL},
        )
        self.assertEqual(ctrl_resp.status_code, 200, ctrl_resp.text)
        ctrl = ctrl_resp.json()
        self.assertEqual(ctrl["disposition"], "admitted")
        self.assertIs(ctrl["emergency_redirect"], True)
        self.assertIsNotNone(ctrl["render_token"])
        self.assertIsNotNone(ctrl["receipt"])

        seal_resp = self.client.post(
            f"/api/reports/{ctrl['report_id']}/deflection-rendered",
            json={"render_token": ctrl["render_token"]},
        )
        self.assertEqual(seal_resp.status_code, 200, seal_resp.text)
        self.assertEqual(seal_resp.json(), {"sealed": True, "already_sealed": False})

        # Beat 1 discovers waiting_proof (callback_stage) and folds staging.
        b1 = self._beat(adapter=self.fake)
        self.assertEqual(b1["emergency_handoff"]["discovered"], 1)
        ctrl_ep = self._episode_row(ctrl["card_id"])
        self.assertEqual(ctrl_ep["phase"], "waiting_proof")
        self.assertEqual(ctrl_ep["origin_basis"], "callback_stage")
        self.assertIsNotNone(ctrl_ep["first_due_at"])
        origin_dt = datetime.fromisoformat(ctrl_ep["origin_at"])
        due_dt = datetime.fromisoformat(ctrl_ep["first_due_at"])
        self.assertEqual(due_dt - origin_dt, timedelta(seconds=60))

        # Beat 2 binds queued and starts the authorized fake_auto handoff ladder.
        b2 = self._beat(adapter=self.fake)
        self.assertEqual(b2["emergency_handoff"]["bound"], 1)
        self.assertEqual(b2["emergency_handoff"]["accepted"], 1)
        ctrl_ep2 = self._episode_row(ctrl["card_id"])
        self.assertEqual(ctrl_ep2["phase"], "awaiting_human")
        self.assertEqual(ctrl_ep2["artifact_id"], artifact["artifact_id"])
        self.assertIsNotNone(ctrl_ep2["first_attempt_at"])
        self.assertEqual(len(self._fake_receipts()), 1)
        gov_contacts = [
            p for _, _, _, p in self._staging_rows(ctrl["card_id"], "redirect.contact_attempted")
            if p.get("variant") == "governed_staff_fake"
        ]
        self.assertEqual(len(gov_contacts), 1)
        self.assertIs(gov_contacts[0]["first_deadline_met"], True)

        # Subject: browser submits direct web danger report and DISAPPEARS immediately
        # (never calls /deflection-rendered, never renders /emergency-help).
        lost_resp = self.client.post(
            "/api/reports",
            json={"content_text": _danger(_tag(), "collapse"), "reporter_ref": REPORTER_EMAIL},
        )
        self.assertEqual(lost_resp.status_code, 200, lost_resp.text)
        lost = lost_resp.json()
        lost_card = lost["card_id"]
        self.assertEqual(lost["disposition"], "admitted")
        self.assertIs(lost["emergency_redirect"], True)

        # Presentation evidence: none sealed, overlay stuck at engaged.
        self.assertEqual(self._staging_rows(lost_card, "redirect.deflection_sealed"), [])
        self.assertEqual(self._staging_rows(lost_card, "redirect.contact_attempted"), [])
        self.assertEqual(self._card_row(lost_card)[1], "engaged")

        # While younger than UNRENDERED_MINUTES (2m): beats discover NOTHING, fire ZERO handoff, send ZERO page.
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)
        self.assertIsNone(self._episode_row(lost_card))
        self.assertEqual(self._pages_for_card(lost_card), [])
        self.assertEqual(len(self._fake_receipts()), 1)  # control only

        # Check all operator surfaces before 2 minutes elapse.
        queue = self._console_get("/api/console/queue")
        lost_q = [r for r in queue["rows"] if r["card_id"] == lost_card]
        self.assertEqual(len(lost_q), 1)
        self.assertEqual(lost_q[0]["overlay"], "engaged")
        self.assertEqual(lost_q[0]["intake_priority"], "tripwire_lexicon")
        self.assertEqual(lost_q[0]["intake_rank"], 1)
        # 0171_triage_signals_w6_3_shield.sql:325 defines floored = (degraded OR refused);
        # a fresh not_run tripwire card holds intake_rank=1 with floored=False.
        self.assertIs(lost_q[0]["floored"], False)

        holds = self._console_get(f"/api/console/cards/{lost_card}/holds")
        self.assertEqual(holds["overlay"], "engaged")
        self.assertIs(holds["attempt_open"], False)
        self.assertIs(holds["unrendered_web"], True)
        self.assertEqual(holds["unrendered_minutes"], release.UNRENDERED_MINUTES)

        # Human attempt and confirmation are BOTH refused before 2m.
        early_attempt = self._console_post(
            f"/api/console/cards/{lost_card}/contact-attempted",
            {"reason": "Fictional early check before 2m."},
        )
        self.assertEqual(early_attempt.status_code, 409)
        early_confirm = self._console_post(
            f"/api/console/cards/{lost_card}/handoff-confirmed",
            {"reason": "Fictional premature confirm."},
        )
        self.assertEqual(early_confirm.status_code, 409)

        eh_card = self._console_get(f"/api/console/cards/{lost_card}/emergency-handoff")
        self.assertIsNone(eh_card["episode"])
        self.assertEqual(eh_card["eligibility"], "no_compatible_predecessor")
        self.assertEqual(
            [e for e in self._console_get("/api/console/emergency-handoffs")["items"] if e["card_id"] == lost_card],
            [],
        )
        self.assertEqual(
            [p for p in self._console_get("/api/console/dispatch")["pages"] if p["card_id"] == lost_card],
            [],
        )
        self.assertEqual(self._console_get("/api/console/escalations")["escalations"], [])

        # Confirm spine_app cannot backdate created_at (0160 guard active).
        with self.assertRaises(psycopg.errors.CheckViolation) as cv:
            self.app.execute(
                "UPDATE spine.cards SET created_at = now() - interval '3 minutes' "
                "WHERE tenant_id = %s AND card_id = %s",
                (self.tenant_id, lost_card),
            )
        self.assertEqual(cv.exception.diag.constraint_name, "cards_monotonic_state_guard")

        # After UNRENDERED_MINUTES (2m): Pass 1c discovers directly into manual_required,
        # NEVER starting the authorized fake_auto handoff ladder.
        self._age_card(lost_card, minutes=3)
        b3 = self._beat(adapter=self.fake)
        self.assertEqual(b3["emergency_handoff"]["discovered"], 1)
        self.assertEqual(b3["emergency_handoff"]["accepted"], 0)
        self.assertEqual(b3["emergency_handoff"]["pages"]["sent"], 1)
        self.assertEqual(len(self._fake_receipts()), 1)  # still control only!

        lost_ep = self._episode_row(lost_card)
        self.assertEqual(lost_ep["phase"], "manual_required")
        self.assertEqual(lost_ep["manual_reason"], "no_compatible_predecessor")
        self.assertEqual(lost_ep["origin_basis"], "discovery_only")
        self.assertIsNone(lost_ep["first_due_at"])
        self.assertIsNone(lost_ep["next_due_at"])
        self.assertIsNone(lost_ep["artifact_id"])
        self.assertIsNone(lost_ep["owner_operator_id"])
        self.assertEqual(lost_ep["page_status"], "recorded_seam")
        self.assertIsNotNone(lost_ep["page_id"])

        # Follow-up beat with fake SMS wire delivers the emergency_handoff page.
        self._beat(adapter=self.sms_wire)
        pages = self._pages_for_card(lost_card)
        self.assertEqual(len(pages), 1)
        self.assertEqual(pages[0]["subject_kind"], "emergency_handoff")
        sent_dt = datetime.fromisoformat(pages[0]["sent_at"])
        ack_dt = datetime.fromisoformat(pages[0]["ack_deadline"])
        self.assertEqual(ack_dt - sent_dt, timedelta(minutes=30))

        dispatch = self._console_get("/api/console/dispatch")
        lost_pages = [p for p in dispatch["pages"] if p["card_id"] == lost_card]
        self.assertEqual(len(lost_pages), 1)
        self.assertEqual(len(lost_pages[0]["attempts"]), 1)
        self.assertEqual(lost_pages[0]["attempts"][0]["state"], "accepted")
        self.assertEqual(lost_pages[0]["attempts"][0]["seat_ref"], ONCALL)
        self.assertEqual(len(self.sms_wire.sent), 1)
        self.assertEqual(self.sms_wire.sent[0]["endpoint"], EP_PRIMARY)

        # Operator human-obligation closure works after 2m.
        holds_after = self._console_get(f"/api/console/cards/{lost_card}/holds")
        self.assertIs(holds_after["attempt_open"], True)
        ok_attempt = self._console_post(
            f"/api/console/cards/{lost_card}/contact-attempted",
            {"reason": "Fictional: called campus desk and checked stairwell."},
        )
        self.assertEqual(ok_attempt.status_code, 200, ok_attempt.text)
        ok_confirm = self._console_post(
            f"/api/console/cards/{lost_card}/handoff-confirmed",
            {"reason": "Fictional: safety desk confirmed person reached help."},
        )
        self.assertEqual(ok_confirm.status_code, 200, ok_confirm.text)
        self.assertEqual(self._episode_row(lost_card)["phase"], "human_confirmed")

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 2 — Private-receipt challenges (HTML /r/{receipt} vs JSON appeal
    #          on open & closed cards, plus un-anchored web appeal)
    # ═══════════════════════════════════════════════════════════════════════
    def test_02_private_receipt_challenges_html_vs_json_open_closed_and_unanchored(self) -> None:
        self._setup_oncall_roster()
        self._ratify_handoff_artifact(mode="fake_auto", fold=True)

        # (A1) HTML receipt form POST /r/{receipt} on OPEN calm card.
        open_html_rep = self._submit_calm_report()
        r_open_html = self.client.post(
            f"/r/{open_html_rep['receipt']}",
            content=f"why={_danger(_tag(), 'fire')}",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(r_open_html.status_code, 200, r_open_html.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, r_open_html.text)
        self.assertIn(receipt_door.CONTEST_RECEIVED, r_open_html.text)

        # Server ALREADY sealed deflection + contact_attempted BEFORE browser rendered!
        self.assertEqual(
            len(self._staging_rows(open_html_rep["card_id"], "redirect.deflection_sealed")), 1
        )
        self.assertEqual(
            len(self._staging_rows(open_html_rep["card_id"], "redirect.contact_attempted")), 1
        )
        self.assertEqual(self._card_row(open_html_rep["card_id"])[1], "contact_attempted")

        # (A2) HTML receipt form POST /r/{receipt} on CLOSED (not_campus) card -> _born_emergency.
        closed_html_rep = self._submit_calm_report()
        self._close_not_campus(closed_html_rep["card_id"])
        r_closed_html = self.client.post(
            f"/r/{closed_html_rep['receipt']}",
            content=f"why={_danger(_tag(), 'gas')}",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(r_closed_html.status_code, 200, r_closed_html.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, r_closed_html.text)
        closed_appeals = [
            a
            for a in self._console_get("/api/console/appeals", handle=ONCALL)["appeals"]
            if a["concerns"].get("report_id") == closed_html_rep["report_id"]
        ]
        self.assertEqual(len(closed_appeals), 1)
        born_html_card = closed_appeals[0]["concerns"]["emergency"]["card_id"]
        # Original closed card untouched; born card ALREADY sealed server-side!
        self.assertEqual(self._card_row(closed_html_rep["card_id"])[:2], ("closed_not_campus", "none"))
        self.assertEqual(self._card_row(born_html_card)[1], "contact_attempted")
        self.assertEqual(len(self._staging_rows(born_html_card, "redirect.deflection_sealed")), 1)

        # (A3) JSON receipt challenge POST /api/reports {appeal: {receipt}} on OPEN calm card.
        open_json_rep = self._submit_calm_report()
        r_open_json = self.client.post(
            "/api/reports",
            json={
                "content_text": _danger(_tag(), "collapse"),
                "appeal": {"receipt": open_json_rep["receipt"]},
            },
        )
        self.assertEqual(r_open_json.status_code, 200, r_open_json.text)
        open_json_out = r_open_json.json()
        self.assertEqual(open_json_out["disposition"], "appealed")
        self.assertIs(open_json_out["emergency_redirect"], True)
        self.assertNotIn("emergency_report", open_json_out)
        # Browser disappears (never calls /deflection-rendered): ZERO seal, overlay stays engaged!
        self.assertEqual(self._staging_rows(open_json_rep["card_id"], "redirect.deflection_sealed"), [])
        self.assertEqual(self._card_row(open_json_rep["card_id"])[1], "engaged")

        # (A4) JSON receipt challenge POST /api/reports {appeal: {receipt}} on CLOSED card.
        closed_json_rep = self._submit_calm_report()
        self._close_not_campus(closed_json_rep["card_id"])
        r_closed_json = self.client.post(
            "/api/reports",
            json={
                "content_text": _danger(_tag(), "fire"),
                "appeal": {"receipt": closed_json_rep["receipt"]},
            },
        )
        self.assertEqual(r_closed_json.status_code, 200, r_closed_json.text)
        closed_json_out = r_closed_json.json()
        self.assertEqual(closed_json_out["disposition"], "appealed")
        self.assertIs(closed_json_out["emergency_redirect"], True)
        born_json_report = closed_json_out["emergency_report"]["report_id"]
        self.assertIsNotNone(closed_json_out["emergency_report"]["render_token"])
        born_json_card = str(
            self.owner.execute(
                "SELECT card_id FROM spine.reports WHERE tenant_id = %s AND report_id = %s",
                (self.tenant_id, born_json_report),
            ).fetchone()[0]
        )
        # Browser disappears (never calls /deflection-rendered on born report): ZERO seal!
        self.assertEqual(self._staging_rows(born_json_card, "redirect.deflection_sealed"), [])
        self.assertEqual(self._card_row(born_json_card)[1], "engaged")

        # (A5) Un-anchored danger appeal POST /api/reports {appeal: {where, when}}.
        r_unanchored = self.client.post(
            "/api/reports",
            json={
                "content_text": _danger(_tag(), "gas"),
                "reporter_ref": APPELLANT_EMAIL,
                "appeal": {"where": "Fictional North Quad", "when": "just now"},
            },
        )
        self.assertEqual(r_unanchored.status_code, 200, r_unanchored.text)
        unanchored_out = r_unanchored.json()
        unanchored_card = unanchored_out["card_id"]
        self.assertEqual(unanchored_out["disposition"], "appealed")
        self.assertIsNone(unanchored_out["report_id"])
        self.assertIsNone(unanchored_out["render_token"])
        self.assertIs(unanchored_out["emergency_redirect"], True)
        self.assertEqual(self._card_row(unanchored_card)[1], "engaged")

        # Migration 0177 queue check: live engaged/contact_attempted report-backed cards rank 1;
        # bare un-anchored appeal card has NO report so it is ABSENT from /api/console/queue!
        queue_rows = {r["card_id"]: r for r in self._console_get("/api/console/queue")["rows"]}
        self.assertEqual(queue_rows[open_html_rep["card_id"]]["intake_rank"], 1)
        self.assertEqual(queue_rows[open_html_rep["card_id"]]["intake_priority"], "normal")
        self.assertEqual(queue_rows[open_json_rep["card_id"]]["intake_rank"], 1)
        self.assertEqual(queue_rows[born_html_card]["intake_rank"], 1)
        self.assertEqual(queue_rows[born_json_card]["intake_rank"], 1)
        self.assertNotIn(unanchored_card, queue_rows)

        # Beat 1 & Beat 2 (all cards still < 2m old):
        # - A1 (HTML open) & A2 (HTML closed born) START authorized fake_auto (2 SQLite receipts!)
        # - A5 (un-anchored bare card) IMMEDIATELY discovered by Pass 1d -> manual_required + paged (0 fake_auto!)
        # - A3 (JSON open) & A4 (JSON closed born) NOT EVEN DISCOVERED YET (0 episode, 0 page, 0 fake_auto!)
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)

        self.assertEqual(self._episode_row(open_html_rep["card_id"])["phase"], "awaiting_human")
        self.assertEqual(self._episode_row(open_html_rep["card_id"])["origin_basis"], "callback_stage")
        self.assertEqual(self._episode_row(born_html_card)["phase"], "awaiting_human")
        self.assertEqual(self._episode_row(born_html_card)["origin_basis"], "callback_stage")
        self.assertEqual(len(self._fake_receipts()), 2)

        unanchored_ep = self._episode_row(unanchored_card)
        self.assertEqual(unanchored_ep["phase"], "manual_required")
        self.assertEqual(unanchored_ep["manual_reason"], "no_compatible_predecessor")
        self.assertEqual(unanchored_ep["origin_basis"], "discovery_only")
        self.assertIsNone(unanchored_ep["first_due_at"])
        self.assertEqual(len(self._pages_for_card(unanchored_card)), 1)
        self.assertIs(self._console_get(f"/api/console/cards/{unanchored_card}/holds")["attempt_open"], True)

        self.assertIsNone(self._episode_row(open_json_rep["card_id"]))
        self.assertIsNone(self._episode_row(born_json_card))
        self.assertEqual(self._pages_for_card(open_json_rep["card_id"]), [])
        self.assertEqual(self._pages_for_card(born_json_card), [])

        # Age A3 & A4 past UNRENDERED_MINUTES (2m): Pass 1c discovers both as manual_required,
        # pages on-call, and STILL starts ZERO fake_auto attempts!
        self._age_card(open_json_rep["card_id"], minutes=3)
        self._age_card(born_json_card, minutes=3)
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)

        for cid in (open_json_rep["card_id"], born_json_card):
            ep = self._episode_row(cid)
            self.assertEqual(ep["phase"], "manual_required")
            self.assertEqual(ep["manual_reason"], "no_compatible_predecessor")
            self.assertEqual(ep["origin_basis"], "discovery_only")
            self.assertIsNone(ep["first_due_at"])
            self.assertEqual(len(self._pages_for_card(cid)), 1)
        self.assertEqual(len(self._fake_receipts()), 2)  # STILL only A1 & A2!

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 3 — Admitted after waiting: drain_overflow (web report + HTML
    #          receipt challenges) AND readmit_quarantined comparison
    # ═══════════════════════════════════════════════════════════════════════
    def test_03_admitted_after_waiting_overflow_drain_and_quarantine_readmit(self) -> None:
        self._setup_oncall_roster()
        self._ratify_handoff_artifact(mode="fake_auto", fold=True)

        # Pre-create one calm open card (aged > 2m, realistic later contest)
        # and one closed card before filling the web cap.
        calm_open = self._submit_calm_report()
        self._age_card(calm_open["card_id"], minutes=10)
        calm_closed = self._submit_calm_report()
        self._close_not_campus(calm_closed["card_id"])
        self._expire_filler_reports([calm_open["card_id"], calm_closed["card_id"]], minutes=10)

        # Fill the 20/60s member_web window so next danger submissions queue into intake_overflow.
        fillers = self._fill_web_window()

        # (B1) Queued direct web danger report.
        q_rep_resp = self.client.post(
            "/api/reports",
            json={"content_text": _danger(_tag(), "fire"), "reporter_ref": REPORTER_EMAIL},
        )
        self.assertEqual(q_rep_resp.status_code, 200, q_rep_resp.text)
        q_rep = q_rep_resp.json()
        self.assertEqual(q_rep["disposition"], "queued")
        self.assertIs(q_rep["emergency_redirect"], True)
        self.assertIsNone(q_rep["card_id"])
        self.assertIsNone(q_rep["report_id"])
        self.assertIsNone(q_rep["render_token"])

        # (B2) Queued HTML private-receipt challenge on OPEN calm card.
        q_open_resp = self.client.post(
            f"/r/{calm_open['receipt']}",
            content=f"why={_danger(_tag(), 'collapse')}",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(q_open_resp.status_code, 200, q_open_resp.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, q_open_resp.text)
        self.assertIn(receipt_door.CONTEST_QUEUED, q_open_resp.text)
        self.assertEqual(self._staging_rows(calm_open["card_id"], "redirect.deflection_sealed"), [])
        self.assertEqual(self._card_row(calm_open["card_id"])[1], "none")

        # (B3) Queued HTML private-receipt challenge on CLOSED card.
        q_closed_resp = self.client.post(
            f"/r/{calm_closed['receipt']}",
            content=f"why={_danger(_tag(), 'gas')}",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(q_closed_resp.status_code, 200, q_closed_resp.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, q_closed_resp.text)
        self.assertIn(receipt_door.CONTEST_QUEUED, q_closed_resp.text)

        # Backdate all 3 overflow rows by 10 minutes (simulating measurable wait)
        # and move filler reports out of the 60s admission window.
        wait_ts = (datetime.now(timezone.utc) - timedelta(minutes=10)).isoformat()
        self.owner.execute(
            "UPDATE spine.intake_overflow "
            "SET enqueued_at = now() - interval '10 minutes', "
            "    payload = jsonb_set(payload, '{provenance,time}', to_jsonb(%s::text)) "
            "WHERE tenant_id = %s AND drained_at IS NULL",
            (wait_ts, self.tenant_id),
        )
        self._expire_filler_reports(fillers, minutes=3)

        # Drain via real damper.drain_overflow as spine_app!
        drained = damper.drain_overflow(
            self.app, tenant_id=self.tenant_id, source_channel="member_web", limit=10
        )
        self.assertEqual(len(drained), 3)
        drained_report_item = [d for d in drained if "appeal_id" not in d][0]
        drained_rep_card = drained_report_item["card_id"]
        drained_open_item = [d for d in drained if d.get("report_id") == calm_open["report_id"]][0]
        drained_closed_item = [d for d in drained if d.get("report_id") == calm_closed["report_id"]][0]
        drained_born_card = drained_closed_item["emergency"]["card_id"]

        # Verify timestamps: provenance.time keeps ~10m ago submission time,
        # while cards.created_at & reports.received_at are anchored to DRAIN time!
        rep_meta = self.owner.execute(
            "SELECT r.received_at, r.provenance->>'time', c.created_at, c.overlay "
            "FROM spine.reports r JOIN spine.cards c "
            "  ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
            "WHERE r.tenant_id = %s AND r.card_id = %s",
            (self.tenant_id, drained_rep_card),
        ).fetchone()
        self.assertEqual(rep_meta[3], "engaged")
        prov_dt = datetime.fromisoformat(rep_meta[1])
        self.assertGreater((rep_meta[2] - prov_dt).total_seconds(), 540.0)  # ~10m gap
        self.assertLess(abs((rep_meta[0] - rep_meta[2]).total_seconds()), 5.0)

        # Appeal clocks on BOTH drained contests ARE anchored to original submission time (~10m ago)!
        for appeal_id in (drained_open_item["appeal_id"], drained_closed_item["appeal_id"]):
            clk = self.owner.execute(
                "SELECT started_at, created_at FROM spine.appeal_clocks k "
                "JOIN spine.appeals a USING (tenant_id, appeal_id) "
                "WHERE k.tenant_id = %s AND k.appeal_id = %s",
                (self.tenant_id, appeal_id),
            ).fetchone()
            self.assertGreater((clk[1] - clk[0]).total_seconds(), 540.0)

        # Zero deflection seals staged for ANY of the 3 drained items.
        for cid in (drained_rep_card, calm_open["card_id"], drained_born_card):
            self.assertEqual(self._staging_rows(cid, "redirect.deflection_sealed"), [])
            self.assertEqual(self._staging_rows(cid, "redirect.contact_attempted"), [])

        # Beat immediately after drain:
        # - calm_open (card birth was 10m ago) is discovered immediately by Pass 1c -> manual_required!
        # - drained_rep_card and drained_born_card (card birth = DRAIN time!) are NOT discovered yet
        #   despite having waited 10 minutes in overflow!
        # - ZERO fake_auto attempts across ALL THREE!
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)

        open_drained_ep = self._episode_row(calm_open["card_id"])
        self.assertEqual(open_drained_ep["phase"], "manual_required")
        self.assertEqual(open_drained_ep["manual_reason"], "no_compatible_predecessor")
        self.assertEqual(open_drained_ep["origin_basis"], "discovery_only")
        self.assertIsNone(open_drained_ep["first_due_at"])
        self.assertEqual(len(self._pages_for_card(calm_open["card_id"])), 1)

        self.assertIsNone(self._episode_row(drained_rep_card))
        self.assertIsNone(self._episode_row(drained_born_card))
        self.assertEqual(self._pages_for_card(drained_rep_card), [])
        self.assertEqual(self._pages_for_card(drained_born_card), [])
        self.assertEqual(len(self._fake_receipts()), 0)

        # Only after ANOTHER 2 minutes past drain do drained_rep_card and drained_born_card
        # reach Pass 1c (still manual_required, still 0 fake_auto!).
        self._age_card(drained_rep_card, minutes=3)
        self._age_card(drained_born_card, minutes=3)
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)
        for cid in (drained_rep_card, drained_born_card):
            ep = self._episode_row(cid)
            self.assertEqual(ep["phase"], "manual_required")
            self.assertEqual(ep["manual_reason"], "no_compatible_predecessor")
            self.assertEqual(ep["origin_basis"], "discovery_only")
            self.assertIsNone(ep["first_due_at"])
            self.assertEqual(len(self._pages_for_card(cid)), 1)
        self.assertEqual(len(self._fake_receipts()), 0)

        # (B4) Comparison: readmit_quarantined via console route on a quarantined web danger report.
        reserved_report_id = str(uuid.uuid4())
        q_row_id = str(
            self.owner.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason, created_at) "
                "VALUES (%s, %s, %s, now() - interval '10 minutes') RETURNING quarantine_id",
                (
                    self.tenant_id,
                    json.dumps({
                        "source": damper.INTAKE_SOURCE,
                        "overflow_id": reserved_report_id,
                        "payload": {
                            "source_channel": "member_web",
                            "reporter_ref": REPORTER_EMAIL,
                            "verification_tier": "unverified",
                            "content_text": _danger(_tag(), "fire"),
                            "provenance": {"source": "member_web", "chain": "direct", "time": wait_ts},
                            "occurred_at": None,
                            "queued_report_id": reserved_report_id,
                        },
                    }),
                    "fictional baseline quarantine defect before readmit",
                ),
            ).fetchone()[0]
        )
        readmit_resp = self._console_post(
            f"/api/console/quarantine/{q_row_id}/readmit",
            {"reason": "Fictional: defect fixed, restoring member web emergency report."},
        )
        self.assertEqual(readmit_resp.status_code, 200, readmit_resp.text)
        readmit = readmit_resp.json()
        self.assertEqual(readmit["disposition"], "admitted")
        self.assertEqual(readmit["report_id"], reserved_report_id)
        readmit_card = readmit["card_id"]
        self.assertEqual(self._card_row(readmit_card)[1], "engaged")
        self.assertEqual(self._staging_rows(readmit_card, "redirect.deflection_sealed"), [])
        self.assertEqual(len(self._staging_rows(readmit_card, "quarantine.readmitted")), 1)

        # Immediately after readmit: Pass 1c STILL waits 2m from readmit time (ignores 10m quarantine wait!).
        self._beat(adapter=self.fake)
        self.assertIsNone(self._episode_row(readmit_card))
        self.assertEqual(self._pages_for_card(readmit_card), [])

        # After 2m past readmit: Pass 1c discovers manual_required, pages on-call, ZERO fake_auto!
        self._age_card(readmit_card, minutes=3)
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)
        readmit_ep = self._episode_row(readmit_card)
        self.assertEqual(readmit_ep["phase"], "manual_required")
        self.assertEqual(readmit_ep["manual_reason"], "no_compatible_predecessor")
        self.assertEqual(readmit_ep["origin_basis"], "discovery_only")
        self.assertIsNone(readmit_ep["first_due_at"])
        self.assertEqual(len(self._pages_for_card(readmit_card)), 1)
        self.assertEqual(len(self._fake_receipts()), 0)

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 4 — Ask door: POST /ask (no admission) vs POST /ask/report
    #          (direct server-sealed vs queued overflow)
    # ═══════════════════════════════════════════════════════════════════════
    def test_04_ask_door_danger_handling_post_ask_vs_post_ask_report(self) -> None:
        self._setup_oncall_roster()
        self._ratify_handoff_artifact(mode="fake_auto", fold=True)

        # (D1) POST /ask with danger words; browser disappears (never presses report control).
        ask_resp = self.client.post(
            "/ask",
            content=f"words={_danger(_tag(), 'fire')}",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(ask_resp.status_code, 200, ask_resp.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, ask_resp.text)
        self.assertIn("action='/ask/report'", ask_resp.text)

        # Zero cards, zero reports, zero emergency handoffs, zero pages on beats (day or night < 240m).
        self.assertEqual(
            self.owner.execute(
                "SELECT count(*) FROM spine.cards WHERE tenant_id = %s", (self.tenant_id,)
            ).fetchone()[0],
            0,
        )
        self.assertEqual(
            self.owner.execute(
                "SELECT count(*) FROM spine.reports WHERE tenant_id = %s", (self.tenant_id,)
            ).fetchone()[0],
            0,
        )
        self._beat(adapter=self.fake, window="business_hours")
        self._beat(adapter=self.sms_wire, window="after_hours")
        self.assertEqual(len(self._fake_receipts()), 0)
        self.assertEqual(
            self.owner.execute(
                "SELECT count(*) FROM spine.pages WHERE tenant_id = %s", (self.tenant_id,)
            ).fetchone()[0],
            0,
        )

        # Record request exists with tripwire=True, readable ONLY by shield seats (ordinary operator -> 403).
        self._login(SEAT)
        forbidden_rr = self.client.get("/api/console/record-requests")
        self.client.cookies.clear()
        self.assertEqual(forbidden_rr.status_code, 403)

        rr_list = self._console_get("/api/console/record-requests", handle=SHIELD_OFFICER)
        self.assertEqual(len(rr_list["requests"]), 1)
        self.assertIs(rr_list["requests"][0]["tripwire"], True)
        req_id = rr_list["requests"][0]["request_id"]

        # Age record request past 240m clock: escalates to shield_backup, NO page during business hours,
        # ONE record_request_unanswered page after hours.
        self.owner.execute(
            "UPDATE spine.record_requests SET created_at = now() - interval '245 minutes' "
            "WHERE tenant_id = %s AND request_id = %s",
            (self.tenant_id, req_id),
        )
        self._beat(adapter=self.sms_wire, window="business_hours")
        self.assertEqual(
            self.owner.execute(
                "SELECT routed_to, escalated_at IS NOT NULL FROM spine.record_requests "
                "WHERE tenant_id = %s AND request_id = %s",
                (self.tenant_id, req_id),
            ).fetchone(),
            ("shield_backup", True),
        )
        self.assertEqual(
            self.owner.execute(
                "SELECT count(*) FROM spine.pages WHERE tenant_id = %s", (self.tenant_id,)
            ).fetchone()[0],
            0,
        )
        self._beat(adapter=self.sms_wire, window="after_hours")
        rr_pages = self.owner.execute(
            "SELECT subject_kind, card_id FROM spine.pages WHERE tenant_id = %s",
            (self.tenant_id,),
        ).fetchall()
        self.assertEqual(rr_pages, [("record_request_unanswered", None)])

        # (D2) POST /ask/report directly admitted: server seals deflection BEFORE returning HTML,
        # so Beat 1+2 starts authorized fake_auto even if browser disappears immediately!
        ask_rep = self.client.post(
            "/ask/report",
            content=f"words={_danger(_tag(), 'collapse')}",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(ask_rep.status_code, 200, ask_rep.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, ask_rep.text)
        ask_card = str(
            self.owner.execute(
                "SELECT card_id FROM spine.cards WHERE tenant_id = %s "
                "ORDER BY created_at DESC LIMIT 1",
                (self.tenant_id,),
            ).fetchone()[0]
        )
        self.assertEqual(self._card_row(ask_card)[1], "contact_attempted")
        self.assertEqual(len(self._staging_rows(ask_card, "redirect.deflection_sealed")), 1)
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)
        self.assertEqual(self._episode_row(ask_card)["phase"], "awaiting_human")
        self.assertEqual(self._episode_row(ask_card)["origin_basis"], "callback_stage")
        self.assertEqual(len(self._fake_receipts()), 1)

        # (D3) POST /ask/report queued past web cap -> drained via drain_overflow:
        # server does NOT seal deflection; drained card stays engaged, waits 2m, manual_required, 0 fake_auto!
        self._expire_filler_reports([ask_card], minutes=3)
        fillers = self._fill_web_window()
        ask_q = self.client.post(
            "/ask/report",
            content=f"words={_danger(_tag(), 'gas')}",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(ask_q.status_code, 200, ask_q.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, ask_q.text)
        self.assertIn("still waiting in line", ask_q.text)
        self._expire_filler_reports(fillers, minutes=3)
        drained = damper.drain_overflow(
            self.app, tenant_id=self.tenant_id, source_channel="member_web", limit=5
        )
        self.assertEqual(len(drained), 1)
        ask_q_card = drained[0]["card_id"]
        self.assertEqual(self._card_row(ask_q_card)[1], "engaged")
        self.assertEqual(self._staging_rows(ask_q_card, "redirect.deflection_sealed"), [])
        self._beat(adapter=self.fake)
        self.assertIsNone(self._episode_row(ask_q_card))
        self._age_card(ask_q_card, minutes=3)
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)
        self.assertEqual(self._episode_row(ask_q_card)["phase"], "manual_required")
        self.assertEqual(self._episode_row(ask_q_card)["manual_reason"], "no_compatible_predecessor")
        self.assertEqual(len(self._fake_receipts()), 1)  # still only D2!

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 5 — Late browser return (/deflection-rendered) & replay idempotence
    # ═══════════════════════════════════════════════════════════════════════
    def test_05_late_browser_return_and_replay_idempotence(self) -> None:
        self._setup_oncall_roster()
        self._ratify_handoff_artifact(mode="fake_auto", fold=True)

        # (L1) Late return BEFORE Pass 1c (< 2m, after Beat 1 saw nothing):
        # shifts origin_at & first_due_at to late render time, then starts fake_auto.
        r1 = self.client.post(
            "/api/reports",
            json={"content_text": _danger(_tag(), "fire"), "reporter_ref": REPORTER_EMAIL},
        ).json()
        # Backdate card & report by 45s (still < 2m!) so submission vs late render gap is measurable.
        self.owner.execute(
            "UPDATE spine.cards SET created_at = clock_timestamp() - interval '45 seconds' "
            "WHERE tenant_id = %s AND card_id = %s",
            (self.tenant_id, r1["card_id"]),
        )
        self.owner.execute(
            "UPDATE spine.reports SET received_at = clock_timestamp() - interval '45 seconds' "
            "WHERE tenant_id = %s AND report_id = %s",
            (self.tenant_id, r1["report_id"]),
        )
        self._beat(adapter=self.fake)
        self.assertIsNone(self._episode_row(r1["card_id"]))

        # Status receipt forgery refused 404 before DB.
        forged = self.client.post(
            f"/api/reports/{r1['report_id']}/deflection-rendered",
            json={"render_token": r1["receipt"]},
        )
        self.assertEqual(forged.status_code, 404)
        bodyless = self.client.post(f"/api/reports/{r1['report_id']}/deflection-rendered")
        self.assertEqual(bodyless.status_code, 404)

        # Legitimate late render arrives +45s after submit; then replayed a second time!
        late1 = self.client.post(
            f"/api/reports/{r1['report_id']}/deflection-rendered",
            json={"render_token": r1["render_token"]},
        )
        self.assertEqual(late1.status_code, 200)
        self.assertEqual(late1.json(), {"sealed": True, "already_sealed": False})
        replay1 = self.client.post(
            f"/api/reports/{r1['report_id']}/deflection-rendered",
            json={"render_token": r1["render_token"]},
        )
        self.assertEqual(replay1.status_code, 200)
        self.assertEqual(replay1.json(), {"sealed": True, "already_sealed": True})
        self.assertEqual(len(self._staging_rows(r1["card_id"], "redirect.deflection_sealed")), 1)
        self.assertEqual(len(self._staging_rows(r1["card_id"], "redirect.contact_attempted")), 1)

        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)
        ep1 = self._episode_row(r1["card_id"])
        self.assertEqual(ep1["phase"], "awaiting_human")
        self.assertEqual(ep1["origin_basis"], "callback_stage")
        # Origin is late render timestamp (~40s+ AFTER card/report creation!), NOT submission!
        card1_created = self._card_row(r1["card_id"])[2]
        ep1_origin = datetime.fromisoformat(ep1["origin_at"])
        ep1_due = datetime.fromisoformat(ep1["first_due_at"])
        self.assertGreater((ep1_origin - card1_created).total_seconds(), 35.0)
        self.assertEqual(ep1_due - ep1_origin, timedelta(seconds=60))
        self.assertEqual(len(self._fake_receipts()), 1)

        # (L2) Late return AFTER Pass 1c already discovered manual_required & paged on-call.
        r2 = self.client.post(
            "/api/reports",
            json={"content_text": _danger(_tag(), "collapse"), "reporter_ref": REPORTER_EMAIL},
        ).json()
        self._age_card(r2["card_id"], minutes=3)
        self._beat(adapter=self.fake)
        ep2_before = self._episode_row(r2["card_id"])
        self.assertEqual(ep2_before["phase"], "manual_required")
        self.assertEqual(ep2_before["manual_reason"], "no_compatible_predecessor")
        self.assertEqual(len(self._pages_for_card(r2["card_id"])), 1)

        late2 = self.client.post(
            f"/api/reports/{r2['report_id']}/deflection-rendered",
            json={"render_token": r2["render_token"]},
        )
        self.assertEqual(late2.status_code, 200)
        self.assertEqual(late2.json(), {"sealed": True, "already_sealed": False})
        replay2 = self.client.post(
            f"/api/reports/{r2['report_id']}/deflection-rendered",
            json={"render_token": r2["render_token"]},
        )
        self.assertEqual(replay2.status_code, 200)
        self.assertEqual(replay2.json(), {"sealed": True, "already_sealed": True})
        self.assertEqual(self._card_row(r2["card_id"])[1], "contact_attempted")

        # Subsequent beats fold the late callback but NEVER start fake_auto, NEVER double episode/page,
        # and NEVER shift origin_at/first_due_at!
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)
        ep2_after = self._episode_row(r2["card_id"])
        self.assertEqual(ep2_after["episode_id"], ep2_before["episode_id"])
        self.assertEqual(ep2_after["phase"], "manual_required")
        self.assertEqual(ep2_after["manual_reason"], "no_compatible_predecessor")
        self.assertEqual(ep2_after["origin_basis"], "discovery_only")
        self.assertEqual(ep2_after["origin_at"], ep2_before["origin_at"])
        self.assertIsNone(ep2_after["first_due_at"])
        self.assertEqual(len(self._pages_for_card(r2["card_id"])), 1)
        self.assertEqual(len(self._fake_receipts()), 1)  # still only L1!

        # Read/runtime divergence observed: read_card_handoff reports eligibility='eligible'
        # while the pinned episode stays absorbing manual_required / no_compatible_predecessor!
        card2_eh = self._console_get(f"/api/console/cards/{r2['card_id']}/emergency-handoff")
        self.assertEqual(card2_eh["eligibility"], "eligible")
        self.assertEqual(card2_eh["episode"]["phase"], "manual_required")
        self.assertEqual(card2_eh["episode"]["manual_reason"], "no_compatible_predecessor")

        # Human contact-attempted is now refused (render sealed); handoff-confirmed succeeds.
        refused_attempt = self._console_post(
            f"/api/console/cards/{r2['card_id']}/contact-attempted",
            {"reason": "Fictional attempt after late render."},
        )
        self.assertEqual(refused_attempt.status_code, 409)
        confirm2 = self._console_post(
            f"/api/console/cards/{r2['card_id']}/handoff-confirmed",
            {"reason": "Fictional confirm after late render."},
        )
        self.assertEqual(confirm2.status_code, 200)
        self.assertEqual(self._episode_row(r2["card_id"])["phase"], "human_confirmed")

        # (L3) Late return AFTER human already called record_contact_attempt (engaged -> contact_attempted).
        r3 = self.client.post(
            "/api/reports",
            json={"content_text": _danger(_tag(), "gas"), "reporter_ref": REPORTER_EMAIL},
        ).json()
        self._age_card(r3["card_id"], minutes=3)
        self._beat(adapter=self.fake)
        human_try = self._console_post(
            f"/api/console/cards/{r3['card_id']}/contact-attempted",
            {"reason": "Fictional human call-back before late render."},
        )
        self.assertEqual(human_try.status_code, 200)
        late3 = self.client.post(
            f"/api/reports/{r3['report_id']}/deflection-rendered",
            json={"render_token": r3["render_token"]},
        )
        self.assertEqual(late3.status_code, 200)
        self.assertEqual(late3.json(), {"sealed": True, "already_sealed": False})
        # Stages deflection_sealed ONLY (no member_web contact_attempted because overlay was already contact_attempted).
        self.assertEqual(len(self._staging_rows(r3["card_id"], "redirect.deflection_sealed")), 1)
        contacts3 = [p for _, _, _, p in self._staging_rows(r3["card_id"], "redirect.contact_attempted")]
        self.assertEqual([c.get("variant") for c in contacts3], ["human_recorded"])
        self._beat(adapter=self.fake)
        self.assertEqual(len(self._pages_for_card(r3["card_id"])), 1)
        self.assertEqual(len(self._fake_receipts()), 1)

        # (L4) Late return AFTER human confirmed handoff (overlay='handoff_confirmed') -> refused 409.
        confirm3 = self._console_post(
            f"/api/console/cards/{r3['card_id']}/handoff-confirmed",
            {"reason": "Fictional human confirmation completed."},
        )
        self.assertEqual(confirm3.status_code, 200)
        r4 = self.client.post(
            "/api/reports",
            json={"content_text": _danger(_tag(), "fire"), "reporter_ref": REPORTER_EMAIL},
        ).json()
        self._age_card(r4["card_id"], minutes=3)
        self._beat(adapter=self.fake)
        self.assertEqual(
            self._console_post(
                f"/api/console/cards/{r4['card_id']}/contact-attempted",
                {"reason": "Fictional human reach."},
            ).status_code,
            200,
        )
        self.assertEqual(
            self._console_post(
                f"/api/console/cards/{r4['card_id']}/handoff-confirmed",
                {"reason": "Fictional handoff done."},
            ).status_code,
            200,
        )
        late4 = self.client.post(
            f"/api/reports/{r4['report_id']}/deflection-rendered",
            json={"render_token": r4["render_token"]},
        )
        self.assertEqual(late4.status_code, 409)
        self.assertEqual(self._staging_rows(r4["card_id"], "redirect.deflection_sealed"), [])

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 6 — Pre-admission waiting distinction: intake_overflow vs
    #          staging_quarantine (before drain / before readmit)
    # ═══════════════════════════════════════════════════════════════════════
    def test_06_pre_admission_waiting_overflow_vs_quarantine_distinct_duties(self) -> None:
        self._setup_oncall_roster()
        self._ratify_handoff_artifact(mode="fake_auto", fold=True)

        calm_rep = self._submit_calm_report()
        self._expire_filler_reports([calm_rep["card_id"]], minutes=5)
        self._fill_web_window()

        # Queue one web danger report and one HTML receipt danger contest into spine.intake_overflow.
        r_q1 = self.client.post(
            "/api/reports",
            json={"content_text": _danger(_tag(), "fire"), "reporter_ref": REPORTER_EMAIL},
        )
        self.assertEqual(r_q1.json()["disposition"], "queued")
        r_q2 = self.client.post(
            f"/r/{calm_rep['receipt']}",
            content=f"why={_danger(_tag(), 'collapse')}",
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )
        self.assertEqual(r_q2.status_code, 200)
        self.assertIn(receipt_door.CONTEST_QUEUED, r_q2.text)

        # Age overflow rows > 10 minutes while still waiting (no drain worker running).
        self.owner.execute(
            "UPDATE spine.intake_overflow SET enqueued_at = now() - interval '12 minutes' "
            "WHERE tenant_id = %s AND drained_at IS NULL",
            (self.tenant_id,),
        )
        age = damper.overflow_age_seconds(self.app, tenant_id=self.tenant_id)
        self.assertIsNotNone(age)
        self.assertGreater(age, 600.0)

        # Run beats in BOTH business_hours AND after_hours (both fake handoff & SMS wire):
        # ZERO pages, ZERO episodes, ZERO escalation tasks, ZERO appeals, ZERO fake_auto!
        self._beat(adapter=self.fake, window="business_hours")
        self._beat(adapter=self.sms_wire, window="after_hours")

        queue = self._console_get("/api/console/queue")
        self.assertEqual(queue["backlog"]["waiting"], 2)
        self.assertEqual(queue["backlog"]["waiting_tripwire"], 2)
        self.assertEqual(queue["backlog"]["waiting_deferred"], 0)
        self.assertIsNotNone(queue["backlog"]["oldest_enqueued_at"])

        # Pre-admission hold (#690): the queued danger contest on an open calm card
        # sets alarm_waiting=True on that card's holds even while still undrained.
        calm_holds = self._console_get(f"/api/console/cards/{calm_rep['card_id']}/holds")
        self.assertIs(calm_holds["alarm_waiting"], True)
        self.assertEqual(calm_holds["overlay"], "none")

        self.assertEqual(self._console_get("/api/console/emergency-handoffs")["items"], [])
        self.assertEqual(self._console_get("/api/console/appeals", handle=ONCALL)["appeals"], [])
        self.assertEqual(self._console_get("/api/console/dispatch")["pages"], [])
        self.assertEqual(self._console_get("/api/console/stale")["tasks"], [])
        self.assertEqual(self._console_get("/api/console/escalations")["escalations"], [])
        self.assertEqual(self._console_get("/api/console/quarantine")["quarantined"], [])
        self.assertEqual(len(self._fake_receipts()), 0)
        self.assertEqual(len(self.sms_wire.sent), 0)

        # Durable Ruling-165 throttle logs (degrade.entered) ARE folded into spine.events.
        throttle_events = self.owner.execute(
            "SELECT count(*) FROM spine.events "
            "WHERE tenant_id = %s AND literal = 'degrade.entered' "
            "AND payload->>'scope' = 'intake.damper' "
            "AND payload->>'priority_lane' = 'tripwire_lexicon'",
            (self.tenant_id,),
        ).fetchone()[0]
        self.assertEqual(throttle_events, 2)

        # Now place one quarantined intake_overflow web danger report in spine.staging_quarantine.
        qid = str(
            self.owner.execute(
                "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, reason) "
                "VALUES (%s, %s, %s) RETURNING quarantine_id",
                (
                    self.tenant_id,
                    json.dumps({
                        "source": damper.INTAKE_SOURCE,
                        "overflow_id": str(uuid.uuid4()),
                        "payload": {
                            "source_channel": "member_web",
                            "reporter_ref": REPORTER_EMAIL,
                            "verification_tier": "unverified",
                            "content_text": _danger(_tag(), "gas"),
                            "provenance": {"source": "member_web", "chain": "direct"},
                        },
                    }),
                    "fictional baseline pre-readmit quarantine wait",
                ),
            ).fetchone()[0]
        )

        # Visible immediately on /api/console/quarantine (with zero reporter words/contact).
        q_view = self._console_get("/api/console/quarantine")
        self.assertEqual(len(q_view["quarantined"]), 1)
        self.assertEqual(q_view["quarantined"][0]["quarantine_id"], qid)
        self.assertIs(q_view["quarantined"][0]["readmittable"], True)
        self.assertEqual(q_view["quarantined"][0]["claimed_lane"], "tripwire_lexicon")
        self.assertEqual(q_view["quarantined"][0]["claimed_channel"], "member_web")

        # Business hours: STILL zero pages for quarantine!
        self._beat(adapter=self.sms_wire, window="business_hours")
        self.assertEqual(self._console_get("/api/console/dispatch")["pages"], [])
        self.assertEqual(len(self.sms_wire.sent), 0)

        # After hours: paging Arm 2 creates ONE fold_quarantine page (30m ack_deadline),
        # delivered via LocalFakeReceiver and marked on staging_quarantine.paged_at!
        self._beat(adapter=self.sms_wire, window="after_hours")
        dispatch = self._console_get("/api/console/dispatch")
        self.assertEqual(len(dispatch["pages"]), 1)
        self.assertEqual(dispatch["pages"][0]["subject_kind"], "fold_quarantine")
        self.assertEqual(dispatch["pages"][0]["subject_id"], qid)
        self.assertIsNone(dispatch["pages"][0]["card_id"])
        self.assertEqual(len(self.sms_wire.sent), 1)
        self.assertEqual(self.sms_wire.sent[0]["endpoint"], EP_PRIMARY)
        self.assertIsNotNone(
            self.owner.execute(
                "SELECT paged_at FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND quarantine_id = %s",
                (self.tenant_id, qid),
            ).fetchone()[0]
        )

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 7 — Right to automatic action restraints, unpaged human duty,
    #          synthetic=false enclosure, and FORCE RLS isolation
    # ═══════════════════════════════════════════════════════════════════════
    def test_07_authorization_restraints_unpaged_obligation_nonsynthetic_and_rls(self) -> None:
        # Helper: submit a rendered web danger report (eligible predecessor).
        def _rendered_danger() -> str:
            rep = self.client.post(
                "/api/reports",
                json={"content_text": _danger(_tag(), "fire"), "reporter_ref": REPORTER_EMAIL},
            ).json()
            seal = self.client.post(
                f"/api/reports/{rep['report_id']}/deflection-rendered",
                json={"render_token": rep["render_token"]},
            )
            self.assertEqual(seal.status_code, 200)
            return rep["card_id"]

        # (R5) No on-call contact AND no standing artifact on an unrendered web card past 2m:
        # Pass 5 marks unconfigured_contact (zero fabricated pages), then sweep_stale opens
        # one handoff_unpaged escalation task visible on /api/console/stale!
        unpaged_card = self.client.post(
            "/api/reports",
            json={"content_text": _danger(_tag(), "collapse"), "reporter_ref": REPORTER_EMAIL},
        ).json()["card_id"]
        self._age_card(unpaged_card, minutes=3)
        self._beat(adapter=self.fake)
        ep_u = self._episode_row(unpaged_card)
        self.assertEqual(ep_u["phase"], "manual_required")
        self.assertEqual(ep_u["manual_reason"], "no_compatible_predecessor")
        self.assertEqual(ep_u["page_status"], "unconfigured_contact")
        self.assertIsNone(ep_u["page_id"])
        self.assertEqual(self._pages_for_card(unpaged_card), [])
        with mock.patch.object(escalation, "HANDOFF_MINUTES_PER_CONTACT", 0):
            self._beat(adapter=self.fake)
        stale_tasks = [
            t for t in self._console_get("/api/console/stale")["tasks"] if t["card_id"] == unpaged_card
        ]
        self.assertEqual([t["kind"] for t in stale_tasks], ["handoff_unpaged"])

        # Configure on-call roster for the remaining authorization restraint checks.
        self._setup_oncall_roster()

        # (R2) Missing standing artifact on an eligible rendered card -> artifact_missing, 0 fake_auto!
        no_art_card = _rendered_danger()
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)
        ep_na = self._episode_row(no_art_card)
        self.assertEqual(ep_na["phase"], "manual_required")
        self.assertEqual(ep_na["manual_reason"], "artifact_missing")
        self.assertIsNone(ep_na["owner_operator_id"])
        self.assertEqual(len(self._pages_for_card(no_art_card)), 1)
        self.assertEqual(len(self._fake_receipts()), 0)

        # (R1) mode='human_relay' standing artifact -> shadow_relay, 0 fake_auto!
        self._ratify_handoff_artifact(mode="human_relay", fold=True)
        relay_card = _rendered_danger()
        self._beat(adapter=self.fake)
        self._beat(adapter=self.fake)
        ep_sr = self._episode_row(relay_card)
        self.assertEqual(ep_sr["phase"], "manual_required")
        self.assertEqual(ep_sr["manual_reason"], "shadow_relay")
        self.assertEqual(len(self._pages_for_card(relay_card)), 1)
        self.assertEqual(len(self._fake_receipts()), 0)

        # (R3) Active campus send freeze with valid fake_auto artifact -> held.drift, 0 fake_auto!
        self._ratify_handoff_artifact(mode="fake_auto", fold=True)
        freeze = self._console_post(
            "/api/console/send-posture/freeze",
            {"reason": "Fictional baseline send-freeze restraint check."},
        )
        self.assertEqual(freeze.status_code, 200, freeze.text)
        frozen_card = _rendered_danger()
        self._beat(adapter=self.fake)
        b_frz = self._beat(adapter=self.fake)
        self.assertEqual(b_frz["emergency_handoff"]["held"]["drift"], 1)
        self.assertEqual(b_frz["emergency_handoff"]["accepted"], 0)
        self.assertEqual(self._episode_row(frozen_card)["phase"], "queued")
        self.assertEqual(len(self._fake_receipts()), 0)

        # Lift freeze for (R4): closed seam (adapter=None) -> adapter_missing, 0 calls!
        self.assertIs(freeze.json()["frozen_for_campus"], True)
        self.assertIsNotNone(freeze.json()["campus_episode"])
        lift = self._console_post(
            "/api/console/send-posture/freeze/lift",
            {
                "reason": "Fictional baseline freeze lifted.",
                "freeze_episode": freeze.json()["campus_episode"],
            },
        )
        self.assertEqual(lift.status_code, 200, lift.text)
        no_seam_card = _rendered_danger()
        self._beat(adapter=None)
        b_ns = self._beat(adapter=None)
        self.assertEqual(b_ns["emergency_handoff"]["manual"].get("adapter_missing", 0) >= 1, True)
        self.assertEqual(self._episode_row(no_seam_card)["phase"], "manual_required")
        self.assertEqual(self._episode_row(no_seam_card)["manual_reason"], "adapter_missing")
        self.assertEqual(len(self._fake_receipts()), 0)

        # (R7) FORCE RLS cross-tenant isolation check under spine_app:
        # a second synthetic campus sees ZERO cards, episodes, or pages from campus 1.
        other_tid = self._provision_campus(synthetic=True)
        other_app = self._open_app_conn(other_tid)
        for tbl in ("cards", "reports", "emergency_handoffs", "pages"):
            cnt = other_app.execute(f"SELECT count(*) FROM spine.{tbl}").fetchone()[0]
            self.assertEqual(cnt, 0, f"FORCE RLS leak on spine.{tbl}")

        # (R6) Non-synthetic campus (synthetic=false):
        # report still admits with overlay='engaged' and receipt=None,
        # while governed handoff ratify/sweep/read ALL refuse not_fictional (0 fake_auto)!
        nonsyn_tid = self._provision_campus(synthetic=False)
        nonsyn_app = self._open_app_conn(nonsyn_tid)
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": nonsyn_tid}):
            ns_rep = self.client.post(
                "/api/reports",
                json={"content_text": _danger(_tag(), "fire"), "reporter_ref": REPORTER_EMAIL},
            )
            self.assertEqual(ns_rep.status_code, 200, ns_rep.text)
            ns_data = ns_rep.json()
            self.assertEqual(ns_data["disposition"], "admitted")
            self.assertIs(ns_data["emergency_redirect"], True)
            self.assertIsNone(ns_data["receipt"])

            self._login(SEAT)
            ns_rat = self.client.post(
                "/api/console/emergency-handoff/artifacts",
                json={
                    "request_id": str(uuid.uuid4()),
                    "replaces_artifact_id": None,
                    "reason": "Fictional non-synthetic refusal check.",
                    "owner_handle": SEAT,
                    "contacts": [{"contact_ref": "fictional-safety-desk", "endpoint": "555-0171"}],
                    "template_id": "fictional_referral_v1",
                    "mode": "fake_auto",
                },
            )
            self.assertEqual(ns_rat.status_code, 409)
            self.assertEqual(ns_rat.json()["detail"]["code"], "not_fictional")

            ns_list = self.client.get("/api/console/emergency-handoffs")
            self.assertEqual(ns_list.status_code, 409)
            self.assertEqual(ns_list.json()["detail"]["code"], "not_fictional")
            self.client.cookies.clear()

        now = self.owner.execute("SELECT clock_timestamp()").fetchone()[0]
        ns_beat = worker.beat(
            nonsyn_app,
            tenant_id=nonsyn_tid,
            adapter=self.fake,
            window_at=lambda _ts: "business_hours",
            now=now,
            claimant="fictional-nonsyn-worker",
        )
        self.assertIn("emergency_handoff", ns_beat["errors"])
        self.assertIn("HandoffRefused", ns_beat["errors"]["emergency_handoff"])
        self.assertEqual(self._fake_receipts(nonsyn_tid), [])
        self.assertEqual(
            self.owner.execute(
                "SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id = %s",
                (nonsyn_tid,),
            ).fetchone()[0],
            0,
        )
        # Keep module reference live for static handoff-gate verification.
        self.assertTrue(callable(handoff.sweep))


if __name__ == "__main__":
    unittest.main()
