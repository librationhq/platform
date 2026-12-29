"""Live PostgreSQL 18 + FastAPI single-model sweep for journey #485 on 6fb4cb42.

Exercises the real FastAPI app (`packages/spine/api/app.py`, `ask_door.py`,
`receipt_door.py`), the real intake damper and standing worker drain
(`damper.py`, `intake.py`, `worker.py`), and anchored/un-anchored contest
routes (`appeal.py`) on a live migrated PostgreSQL 18 database connected as
unprivileged `spine_app` (`NOSUPERUSER NOBYPASSRLS`, `FORCE ROW LEVEL SECURITY`
active on every tenant-scoped table), with zero mocking of admission caps.

Structure:
  - CONTROLS (`test_control_*`): pin everything verified main `6fb4cb42`
    actually delivers and protects (unprivileged `spine_app` + `FORCE RLS`,
    immediately admitted controls acquiring zero queued references, real
    20-report window saturation, slice-1 reserved report IDs surviving worker
    drain under `spine_app`, priority drain ordering, payload scrubbing,
    exact link/form/header traces across `/ask`, `/ask/{token}`, `/ask/report`,
    `/api/reports`, and `/r/{receipt}`, safety guidance retention, retry
    behavior after lost replies, and zero non-fictional PII).
  - WITNESSES (`test_witness_*`): assert end-to-end journey #485 writer
    acceptance criteria (returning to the same queued report, tracking it
    before and across admission, reaching the post-admission challenge/contest
    route from both direct web-app and script-free Ask flows, and recovering
    the same report after a lost reply). Each failing witness isolates an
    unmet #485 product gap (or functional failure if any control also fails).

Fictional data only (`example.edu`, dialable `201-555-01xx`).
"""
from __future__ import annotations

from html.parser import HTMLParser
import os
import pathlib
import secrets
import sys
import unittest
from unittest import mock
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import record_requests, ride_back  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.intake import damper, worker  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.pii import non_fictional_pii  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = db_util.TENANT
FOREIGN_TENANT = "00000000-0000-4000-8000-000000000485"
#: Fictional ordinary & urgent/emergency phrases (verified via damper.priority_of).
CALM_TMPL = (
    "The fictional {tag} south hall door is not shutting and the hallway "
    "light is out on the second floor."
)
URGENT_TMPL = (
    "There is smoke and a gas leak in fictional {tag} east stairwell and "
    "people are inside."
)
CONTEST_CALM_TMPL = (
    "Fictional contest {tag}: the hallway lock was never inspected by campus staff."
)
CONTEST_URGENT_TMPL = (
    "Fictional urgent contest {tag}: smoke is spreading in the west stairwell now."
)


class _PageTrace(HTMLParser):
    """Exact HTML trace extractor for `<title>`, `<h1>`, `<a href>`, `<form>`,
    `<input>`, `<textarea>`, and `<button>` elements."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.titles: list[str] = []
        self.h1s: list[str] = []
        self.links: list[dict[str, str]] = []
        self.forms: list[dict[str, object]] = []
        self._in_tag: str | None = None
        self._buf: list[str] = []
        self._cur_link: dict[str, str] | None = None
        self._cur_form: dict[str, object] | None = None
        self._in_button = False
        self._button_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): ("" if v is None else v) for k, v in attrs}
        t = tag.lower()
        if t in ("title", "h1"):
            self._in_tag = t
            self._buf = []
        elif t == "a":
            self._cur_link = {"href": attr_map.get("href", ""), "text": ""}
        elif t == "form":
            self._cur_form = {
                "method": attr_map.get("method", "").lower(),
                "action": attr_map.get("action"),
                "fields": [],
                "buttons": [],
            }
            self.forms.append(self._cur_form)
        elif t in ("input", "textarea") and self._cur_form is not None:
            fields = self._cur_form["fields"]
            assert isinstance(fields, list)
            fields.append({
                "tag": t,
                "type": attr_map.get("type", ""),
                "name": attr_map.get("name", ""),
                "value": attr_map.get("value", ""),
            })
        elif t == "button" and self._cur_form is not None:
            self._in_button = True
            self._button_buf = []

    def handle_data(self, data: str) -> None:
        if self._in_tag is not None:
            self._buf.append(data)
        if self._cur_link is not None:
            self._cur_link["text"] += data
        if self._in_button:
            self._button_buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == self._in_tag:
            text = "".join(self._buf).strip()
            if t == "title":
                self.titles.append(text)
            elif t == "h1":
                self.h1s.append(text)
            self._in_tag = None
            self._buf = []
        elif t == "a" and self._cur_link is not None:
            self._cur_link["text"] = self._cur_link["text"].strip()
            self.links.append(self._cur_link)
            self._cur_link = None
        elif t == "button" and self._in_button:
            if self._cur_form is not None:
                buttons = self._cur_form["buttons"]
                assert isinstance(buttons, list)
                buttons.append("".join(self._button_buf).strip())
            self._in_button = False
            self._button_buf = []
        elif t == "form":
            self._cur_form = None


def _parse_html(body: str) -> _PageTrace:
    parser = _PageTrace()
    parser.feed(body)
    parser.close()
    return parser


class QueuedReportJourney485SweepTest(unittest.TestCase):
    """Live PG18 (`spine_app` + `FORCE RLS`) sweep of journey #485."""

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.addClassCleanup(db_util.reset_clock)

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)

        # Grant temporary LOGIN on unprivileged `spine_app` so EVERY FastAPI
        # handler (`app._conn`, `ask_door._conn`, `access.seal_page`, etc.)
        # and worker drain authenticates as real `spine_app` under FORCE RLS.
        cls.app_password = secrets.token_urlsafe(32)
        verifier = cls.admin.pgconn.encrypt_password(
            cls.app_password.encode(), b"spine_app", b"scram-sha-256"
        )
        cls.admin.execute(
            sql.SQL("ALTER ROLE spine_app LOGIN PASSWORD {}").format(
                sql.Literal(verifier.decode())
            )
        )
        cls.addClassCleanup(
            cls.admin.execute, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL"
        )

        # Seed a second synthetic campus solely for RLS isolation controls.
        with cls.admin.transaction():
            cls.admin.execute(
                "SELECT set_config('app.tenant_id', %s, true)",
                (FOREIGN_TENANT,),
            )
            cls.admin.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'fictional-485-foreign', "
                "'Fictional 485 Foreign Campus (synthetic)', true) "
                "ON CONFLICT (tenant_id) DO NOTHING",
                (FOREIGN_TENANT,),
            )

        cls.app_dsn = make_conninfo(
            db_util.DSN, user="spine_app", password=cls.app_password
        )
        cls.env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "fictional-485-sweep-session-secret",
        })
        cls.env.start()
        cls.addClassCleanup(cls.env.stop)

        cls.app_conn = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.app_conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (TENANT,)
        )
        cls.addClassCleanup(cls.app_conn.close)

        from fastapi.testclient import TestClient
        from packages.spine.api import app as api

        cls.api = api
        cls.client = TestClient(api.app)
        cls.addClassCleanup(cls.client.close)

        # Verify test phrases against live tripwire & LEP classifiers before running.
        if tripwire_hit(CALM_TMPL.format(tag="preflight")):
            raise AssertionError("CALM_TMPL unexpectedly tripped the wire")
        if (
            damper.priority_of(
                CALM_TMPL.format(tag="preflight"), source_channel="member_web"
            )
            != "normal"
        ):
            raise AssertionError("CALM_TMPL did not classify as normal priority")
        if not tripwire_hit(URGENT_TMPL.format(tag="preflight")):
            raise AssertionError("URGENT_TMPL did not trip the wire")
        if (
            damper.priority_of(
                URGENT_TMPL.format(tag="preflight"), source_channel="member_web"
            )
            != "tripwire_lexicon"
        ):
            raise AssertionError("URGENT_TMPL did not classify as tripwire_lexicon")
        if tripwire_hit(CONTEST_CALM_TMPL.format(tag="preflight")):
            raise AssertionError("CONTEST_CALM_TMPL unexpectedly tripped the wire")
        if not tripwire_hit(CONTEST_URGENT_TMPL.format(tag="preflight")):
            raise AssertionError("CONTEST_URGENT_TMPL did not trip the wire")

    def setUp(self) -> None:
        self.client.cookies.clear()
        damper._reset_claim_turns()
        # Advance PostgreSQL clock past the 60s admission window and drain any
        # prior test's queued rows so every test starts with a clean real window.
        self._step_past_window(120)
        for _ in range(5):
            tick = worker.drain_tick(self.app_conn, tenant_id=TENANT)
            if tick["drained"] == 0:
                break
        self._step_past_window(120)
        damper._reset_claim_turns()
        landed, queued = damper.window_counts(
            self.app_conn, tenant_id=TENANT, source_channel="member_web"
        )
        self.assertEqual((landed, queued), (0, 0), "window did not reset cleanly")

    # ── Helpers (real routes + real `spine_app` reads) ──────────────────────

    def _step_past_window(self, seconds: float = 65.0) -> None:
        db_util.step_clock(seconds, self.app_conn, self.admin)

    def _fill_admission_window(self, prefix: str) -> dict:
        """Fill the REAL `ADMISSION['unverified_per_window']` (20) slots with
        distinct fictional admitted reports; return the designated admitted
        control (slot 0) and all admitted responses."""
        cap = damper.ADMISSION["unverified_per_window"]
        admitted_control = None
        for i in range(cap):
            tag = f"{prefix}-fill-{i:02d}-{uuid.uuid4().hex[:8]}"
            text = (
                f"Fictional admitted filler {i:02d} ({tag}): bench slat "
                f"number {200 + i} squeaks in North Quad."
            )
            r = self.client.post("/api/reports", json={"content_text": text})
            self.assertEqual(r.status_code, 200, r.text)
            body = r.json()
            self.assertEqual(body["disposition"], "admitted", body)
            if i == 0:
                admitted_control = {"tag": tag, "body": body}
        landed, queued = damper.window_counts(
            self.app_conn, tenant_id=TENANT, source_channel="member_web"
        )
        self.assertEqual(landed, cap)
        self.assertEqual(queued, 0)
        assert admitted_control is not None
        return admitted_control

    def _drain_all_under_spine_app(self) -> list[dict]:
        """Step clock past the admission window and run `worker.drain_tick` as
        unprivileged `spine_app` until the web queue is empty."""
        self.assertEqual(
            self.app_conn.execute("SELECT current_user").fetchone()[0],
            "spine_app",
        )
        ticks: list[dict] = []
        for _ in range(10):
            self._step_past_window(65.0)
            out = worker.drain_tick(self.app_conn, tenant_id=TENANT)
            ticks.append(out)
            if out["age_seconds"] is None:
                break
        return ticks

    def _overflow_rows(self, tag: str) -> list[tuple]:
        return self.app_conn.execute(
            "SELECT overflow_id::text, priority, payload->>'queued_report_id', "
            "drained_at IS NOT NULL, payload "
            "FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND position(%s in payload::text) > 0 "
            "ORDER BY enqueued_at, overflow_id",
            (TENANT, tag),
        ).fetchall()

    def _overflow_by_id(self, overflow_id: str) -> tuple | None:
        return self.app_conn.execute(
            "SELECT overflow_id::text, priority, drained_at IS NOT NULL, payload "
            "FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND overflow_id = %s",
            (TENANT, overflow_id),
        ).fetchone()

    def _reports_by_tag(self, tag: str) -> list[tuple]:
        return self.app_conn.execute(
            "SELECT r.report_id::text, r.card_id::text, r.intake_priority, "
            "c.overlay, r.source_channel, r.verification_tier "
            "FROM spine.reports r "
            "JOIN spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
            "WHERE r.tenant_id = %s AND position(%s in r.content_text) > 0 "
            "ORDER BY r.received_at, r.report_id",
            (TENANT, tag),
        ).fetchall()

    def _appeals_for_report(self, report_id: str) -> list[tuple]:
        return self.app_conn.execute(
            "SELECT appeal_id::text, card_id::text, concerns->>'report_id', state "
            "FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s "
            "ORDER BY created_at, appeal_id",
            (TENANT, report_id),
        ).fetchall()

    def _assert_zero_pii(self, label: str, text: str) -> None:
        hits = non_fictional_pii(text)
        self.assertEqual(hits, [], f"{label} leaked non-fictional PII: {hits}")

    def _assert_ask_headers(self, resp) -> None:
        for key, expected in ask_door.HEADERS.items():
            self.assertEqual(
                resp.headers.get(key.lower()),
                expected,
                f"header {key} mismatch on {resp.request.method} {resp.request.url}",
            )

    def _assert_receipt_headers(self, resp) -> None:
        for key, expected in self.api._PAGE_HEADERS.items():
            self.assertEqual(
                resp.headers.get(key.lower()),
                expected,
                f"header {key} mismatch on {resp.request.method} {resp.request.url}",
            )

    # ════════════════════════════════════════════════════════════════════════
    # CONTROLS — expected to PASS on verified main 6fb4cb42
    # ════════════════════════════════════════════════════════════════════════

    def test_control_01_spine_app_role_and_force_rls_enforced(self) -> None:
        """Control: live PG18 runs as unprivileged `spine_app` (NOSUPERUSER,
        NOBYPASSRLS) with FORCE RLS enforced on all journey tables."""
        who = self.app_conn.execute(
            "SELECT current_user, session_user"
        ).fetchone()
        self.assertEqual(who, ("spine_app", "spine_app"))

        flags = self.admin.execute(
            "SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = 'spine_app'"
        ).fetchone()
        self.assertEqual(flags, (False, False))

        tables = (
            "intake_overflow",
            "reports",
            "cards",
            "appeals",
            "record_requests",
            "event_staging",
        )
        for tbl in tables:
            row = self.admin.execute(
                "SELECT c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND c.relname = %s",
                (tbl,),
            ).fetchone()
            self.assertEqual(row, (True, True), f"spine.{tbl} lacks FORCE RLS")

        # Write one admitted report in TENANT, prove foreign tenant sees 0 rows.
        tag = f"rls-{uuid.uuid4().hex[:8]}"
        r = self.client.post(
            "/api/reports", json={"content_text": CALM_TMPL.format(tag=tag)}
        )
        self.assertEqual(r.status_code, 200, r.text)
        rid = r.json()["report_id"]

        with psycopg.connect(self.app_dsn, autocommit=True) as foreign_conn:
            foreign_conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (FOREIGN_TENANT,),
            )
            seen = foreign_conn.execute(
                "SELECT count(*) FROM spine.reports WHERE report_id = %s",
                (rid,),
            ).fetchone()[0]
            self.assertEqual(seen, 0, "FORCE RLS leaked a report across tenants")

    def test_control_02_immediately_admitted_controls_never_acquire_queued_reference_and_reach_contest(
        self,
    ) -> None:
        """Control: immediately admitted ordinary and urgent reports (both via
        POST /api/reports and script-free POST /ask/report) acquire NO queued
        reference in `spine.intake_overflow`, receive valid `/r/{receipt}` links,
        and reach the live contest/challenge route under `spine_app`."""
        # Singular `/api/report` is NOT registered (real route is `/api/reports`).
        r_singular = self.client.post(
            "/api/report", json={"content_text": "Fictional singular path probe."}
        )
        self.assertEqual(r_singular.status_code, 404)

        # Safety posture endpoint succeeds cleanly under unprivileged `spine_app`.
        r_posture = self.client.get("/api/intake/safety-posture")
        self.assertEqual(r_posture.status_code, 200)
        self.assertEqual(r_posture.json(), {"elevate_safety_line": False})

        # Root `/` when `web/dist` is absent returns 404 with 911 HTML page for browsers.
        r_root_html = self.client.get("/", headers={"Accept": "text/html"})
        self.assertEqual(r_root_html.status_code, 404)
        self.assertIn("tel:911", r_root_html.text)
        self.assertEqual(_parse_html(r_root_html.text).forms, [])

        # 1) Immediately admitted ordinary web report via POST /api/reports.
        ord_tag = f"imm-ord-{uuid.uuid4().hex[:8]}"
        r_ord = self.client.post(
            "/api/reports",
            json={"content_text": CALM_TMPL.format(tag=ord_tag)},
        )
        self.assertEqual(r_ord.status_code, 200, r_ord.text)
        ord_body = r_ord.json()
        self.assertEqual(ord_body["disposition"], "admitted")
        self.assertFalse(ord_body["emergency_redirect"])
        self.assertFalse(ord_body["safety_line_elevated"])
        self.assertIsNotNone(ord_body["report_id"])
        self.assertIsNotNone(ord_body["card_id"])
        self.assertIsNotNone(ord_body["receipt"])
        self.assertIsNotNone(ord_body["render_token"])
        self.assertEqual(
            receipt_door.read(ord_body["receipt"], TENANT), ord_body["report_id"]
        )
        self.assertEqual(
            receipt_door.read(
                ord_body["render_token"], TENANT, domain=self.api._RENDER_DOMAIN
            ),
            ord_body["report_id"],
        )
        # Must NOT acquire any queued reference in spine.intake_overflow.
        self.assertIsNone(self._overflow_by_id(ord_body["report_id"]))
        self.assertEqual(self._overflow_rows(ord_tag), [])

        # Follow GET /r/{receipt} -> status + contest form.
        r_status = self.client.get(f"/r/{ord_body['receipt']}")
        self.assertEqual(r_status.status_code, 200)
        self._assert_receipt_headers(r_status)
        self._assert_zero_pii("GET /r/{receipt}", r_status.text)
        self.assertIn(ride_back.SAFETY, r_status.text)
        self.assertIn(receipt_door.NO_NEED_TO_REPORT_AGAIN, r_status.text)
        self.assertIn(receipt_door.ANYONE_WITH_THE_LINK, r_status.text)
        st_trace = _parse_html(r_status.text)
        self.assertEqual(st_trace.h1s, [receipt_door.TITLE])
        self.assertEqual(st_trace.links, [])
        self.assertEqual(len(st_trace.forms), 1)
        self.assertEqual(st_trace.forms[0]["method"], "post")
        self.assertIsNone(st_trace.forms[0]["action"])
        self.assertEqual(st_trace.forms[0]["buttons"], [receipt_door.CONTEST_BUTTON])

        # Submit anchored contest via POST /r/{receipt}.
        ctag = f"imm-contest-{uuid.uuid4().hex[:8]}"
        r_contest = self.client.post(
            f"/r/{ord_body['receipt']}",
            data={"why": CONTEST_CALM_TMPL.format(tag=ctag)},
        )
        self.assertEqual(r_contest.status_code, 200)
        self._assert_receipt_headers(r_contest)
        self._assert_zero_pii("POST /r/{receipt}", r_contest.text)
        self.assertIn(ride_back.SAFETY, r_contest.text)
        appeals = self._appeals_for_report(ord_body["report_id"])
        self.assertEqual(len(appeals), 1)

        # 2) Immediately admitted urgent report via POST /api/reports + render seal.
        urg_tag = f"imm-urg-{uuid.uuid4().hex[:8]}"
        r_urg = self.client.post(
            "/api/reports",
            json={"content_text": URGENT_TMPL.format(tag=urg_tag)},
        )
        self.assertEqual(r_urg.status_code, 200, r_urg.text)
        urg_body = r_urg.json()
        self.assertEqual(urg_body["disposition"], "admitted")
        self.assertTrue(urg_body["emergency_redirect"])
        self.assertIsNotNone(urg_body["receipt"])
        self.assertIsNotNone(urg_body["render_token"])
        self.assertIsNone(self._overflow_by_id(urg_body["report_id"]))
        self.assertEqual(self._overflow_rows(urg_tag), [])

        r_seal = self.client.post(
            f"/api/reports/{urg_body['report_id']}/deflection-rendered",
            json={"render_token": urg_body["render_token"]},
        )
        self.assertEqual(r_seal.status_code, 200, r_seal.text)
        self.assertEqual(r_seal.json(), {"sealed": True, "already_sealed": False})
        [(rid, _cid, prio, overlay, _ch, _tier)] = self._reports_by_tag(urg_tag)
        self.assertEqual(rid, urg_body["report_id"])
        self.assertEqual(prio, "tripwire_lexicon")
        self.assertEqual(overlay, "contact_attempted")

        # 3) Immediately admitted urgent report via script-free Ask -> /ask/report.
        ask_tag = f"imm-ask-{uuid.uuid4().hex[:8]}"
        ask_words = URGENT_TMPL.format(tag=ask_tag)
        r_ask_post = self.client.post("/ask", data={"words": ask_words})
        self.assertEqual(r_ask_post.status_code, 200)
        self._assert_ask_headers(r_ask_post)
        ask_trace = _parse_html(r_ask_post.text)
        self.assertEqual(len(ask_trace.links), 1)
        q_href = ask_trace.links[0]["href"]
        self.assertTrue(q_href.startswith("/ask/"))
        self.assertEqual(len(ask_trace.forms), 1)
        self.assertEqual(ask_trace.forms[0]["action"], "/ask/report")
        # Asking a question alone files ZERO reports (ruling #838).
        self.assertEqual(self._reports_by_tag(ask_tag), [])
        self.assertEqual(self._overflow_rows(ask_tag), [])

        r_ask_rep = self.client.post("/ask/report", data={"words": ask_words})
        self.assertEqual(r_ask_rep.status_code, 200)
        self._assert_ask_headers(r_ask_rep)
        self._assert_zero_pii("POST /ask/report admitted", r_ask_rep.text)
        self.assertIn(ride_back.SAFETY, r_ask_rep.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, r_ask_rep.text)
        for line in receipt_door.DEFLECTION_SAYS:
            self.assertIn(line, r_ask_rep.text)
        self.assertIn(ask_door.REPORT_SENT, r_ask_rep.text)
        self.assertIn(ask_door.RECEIPT_SAID, r_ask_rep.text)
        rep_trace = _parse_html(r_ask_rep.text)
        self.assertEqual(len(rep_trace.links), 1)
        r_href = rep_trace.links[0]["href"]
        self.assertTrue(r_href.startswith("/r/"))
        self.assertEqual(rep_trace.links[0]["text"], ask_door.RECEIPT_LABEL)
        self.assertNotEqual(q_href, r_href)
        # No queued reference for admitted ask-report press either.
        self.assertEqual(self._overflow_rows(ask_tag), [])
        [(ask_rid, _ask_cid, _ask_prio, ask_overlay, _ch, _tier)] = (
            self._reports_by_tag(ask_tag)
        )
        self.assertIsNone(self._overflow_by_id(ask_rid))
        self.assertEqual(ask_overlay, "contact_attempted")
        # Following the report link reaches status + contest form.
        r_follow = self.client.get(r_href)
        self.assertEqual(r_follow.status_code, 200)
        self.assertEqual(len(_parse_html(r_follow.text).forms), 1)

    def test_control_03_full_window_queues_ordinary_and_urgent_with_reserved_ids_and_drains_under_spine_app(
        self,
    ) -> None:
        """Control: filling the real 20-report window queues both ordinary and
        urgent web reports with reserved IDs (`overflow_id == queued_report_id`),
        preserves immediate `emergency_redirect=True` without premature seal,
        drains priority-first under `spine_app` + FORCE RLS into `spine.reports`
        under those exact reserved IDs, scrubs overflow payloads, and leaves
        post-admission receipt/contest routes operational for those IDs."""
        admitted_ctrl = self._fill_admission_window("ctrl03")

        ord_tag = f"q-ord-{uuid.uuid4().hex[:8]}"
        urg_tag = f"q-urg-{uuid.uuid4().hex[:8]}"

        r_ord = self.client.post(
            "/api/reports", json={"content_text": CALM_TMPL.format(tag=ord_tag)}
        )
        r_urg = self.client.post(
            "/api/reports", json={"content_text": URGENT_TMPL.format(tag=urg_tag)}
        )
        self.assertEqual(r_ord.status_code, 200, r_ord.text)
        self.assertEqual(r_urg.status_code, 200, r_urg.text)
        ord_json, urg_json = r_ord.json(), r_urg.json()
        self._assert_zero_pii("queued ordinary json", r_ord.text)
        self._assert_zero_pii("queued urgent json", r_urg.text)

        # Exact JSON contract on 6fb4cb42 when queued.
        self.assertEqual(ord_json["disposition"], "queued")
        self.assertFalse(ord_json["emergency_redirect"])
        self.assertIsNone(ord_json["report_id"])
        self.assertIsNone(ord_json["card_id"])
        self.assertIsNone(ord_json["receipt"])
        self.assertIsNone(ord_json["render_token"])

        self.assertEqual(urg_json["disposition"], "queued")
        self.assertTrue(urg_json["emergency_redirect"])
        self.assertIsNone(urg_json["report_id"])
        self.assertIsNone(urg_json["card_id"])
        self.assertIsNone(urg_json["receipt"])
        self.assertIsNone(urg_json["render_token"])

        # Slice-1 DB reservation check under spine_app.
        [(ord_oid, ord_prio, ord_qrid, ord_done, _)] = self._overflow_rows(ord_tag)
        [(urg_oid, urg_prio, urg_qrid, urg_done, _)] = self._overflow_rows(urg_tag)
        self.assertEqual(ord_prio, "normal")
        self.assertEqual(ord_qrid, ord_oid)
        self.assertFalse(ord_done)
        self.assertEqual(urg_prio, "tripwire_lexicon")
        self.assertEqual(urg_qrid, urg_oid)
        self.assertFalse(urg_done)
        self.assertEqual(self._reports_by_tag(ord_tag), [])
        self.assertEqual(self._reports_by_tag(urg_tag), [])

        # Admitted control still has zero overflow rows.
        self.assertIsNone(self._overflow_by_id(admitted_ctrl["body"]["report_id"]))

        # Deflection-rendered callback refuses without a render token (no false seal).
        synth_urg_receipt = receipt_door.token(TENANT, urg_oid)
        r_forged_seal = self.client.post(
            f"/api/reports/{urg_oid}/deflection-rendered",
            json={"render_token": synth_urg_receipt},
        )
        self.assertEqual(r_forged_seal.status_code, 404)

        # Drain through admission under unprivileged `spine_app`.
        ticks = self._drain_all_under_spine_app()
        self.assertGreaterEqual(sum(t["drained"] for t in ticks), 2)

        # Both reports landed under their EXACT reserved IDs and lanes.
        [(ord_rid, ord_cid, ord_rprio, ord_overlay, ord_ch, ord_tier)] = (
            self._reports_by_tag(ord_tag)
        )
        [(urg_rid, urg_cid, urg_rprio, urg_overlay, urg_ch, urg_tier)] = (
            self._reports_by_tag(urg_tag)
        )
        self.assertEqual(ord_rid, ord_oid)
        self.assertEqual(ord_rprio, "normal")
        self.assertEqual(ord_overlay, "none")
        self.assertEqual((ord_ch, ord_tier), ("member_web", "unverified"))

        self.assertEqual(urg_rid, urg_oid)
        self.assertEqual(urg_rprio, "tripwire_lexicon")
        self.assertEqual(urg_overlay, "engaged")
        self.assertEqual((urg_ch, urg_tier), ("member_web", "unverified"))

        # Verify priority drain order: tripwire_lexicon was staged BEFORE normal
        # even though the ordinary report was queued first.
        [(urg_seq,)] = self.app_conn.execute(
            "SELECT staging_seq FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'report.received'",
            (TENANT, urg_cid),
        ).fetchall()
        [(ord_seq,)] = self.app_conn.execute(
            "SELECT staging_seq FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'report.received'",
            (TENANT, ord_cid),
        ).fetchall()
        self.assertLess(
            urg_seq,
            ord_seq,
            "tripwire_lexicon queued report did not drain ahead of normal report",
        )

        # Overflow rows were marked drained_at and scrubbed to source_channel only.
        self.assertEqual(
            self._overflow_by_id(ord_oid),
            (ord_oid, "normal", True, {"source_channel": "member_web"}),
        )
        self.assertEqual(
            self._overflow_by_id(urg_oid),
            (urg_oid, "tripwire_lexicon", True, {"source_channel": "member_web"}),
        )

        # Post-admission: if a receipt for the reserved ID exists, GET /r/{receipt}
        # and POST /r/{receipt} (both calm and urgent contests) succeed under spine_app.
        synth_ord_receipt = receipt_door.token(TENANT, ord_rid)
        r_ord_page = self.client.get(f"/r/{synth_ord_receipt}")
        self.assertEqual(r_ord_page.status_code, 200)
        self.assertIn(ride_back.SAFETY, r_ord_page.text)
        self.assertEqual(len(_parse_html(r_ord_page.text).forms), 1)

        r_ord_contest = self.client.post(
            f"/r/{synth_ord_receipt}",
            data={"why": CONTEST_CALM_TMPL.format(tag=ord_tag)},
        )
        self.assertEqual(r_ord_contest.status_code, 200)
        self.assertEqual(len(self._appeals_for_report(ord_rid)), 1)

        # JSON anchored appeal route POST /api/reports with appeal.receipt also works post-drain
        # (here collapses cleanly into the open appeal on ord_rid under spine_app).
        r_ord_json_contest = self.client.post(
            "/api/reports",
            json={
                "content_text": CONTEST_CALM_TMPL.format(tag=ord_tag + "json"),
                "appeal": {"receipt": synth_ord_receipt},
            },
        )
        self.assertEqual(r_ord_json_contest.status_code, 200, r_ord_json_contest.text)
        self.assertEqual(r_ord_json_contest.json()["disposition"], "appealed")
        self.assertEqual(r_ord_json_contest.json()["report_id"], ord_rid)

        r_urg_page = self.client.get(f"/r/{synth_urg_receipt}")
        self.assertEqual(r_urg_page.status_code, 200)
        self.assertIn(ride_back.SAFETY, r_urg_page.text)

        # Urgent contest on drained urgent report renders deflection & seals.
        r_urg_contest = self.client.post(
            f"/r/{synth_urg_receipt}",
            data={"why": CONTEST_URGENT_TMPL.format(tag=urg_tag)},
        )
        self.assertEqual(r_urg_contest.status_code, 200)
        self.assertIn(ride_back.SAFETY, r_urg_contest.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, r_urg_contest.text)
        self.assertIn(receipt_door.CONTEST_RECEIVED, r_urg_contest.text)
        self.assertEqual(len(self._appeals_for_report(urg_rid)), 1)
        overlay_after = self.app_conn.execute(
            "SELECT overlay FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (TENANT, urg_cid),
        ).fetchone()[0]
        self.assertEqual(overlay_after, "contact_attempted")

    def test_control_04_script_free_ask_door_traces_question_vs_queued_report_and_safety_guidance(
        self,
    ) -> None:
        """Control: script-free `/ask` flow (`default-src 'none'`, plain HTML
        form POST, zero JS) traces exact links/forms/headers/safety lines for
        both urgent and ordinary words while the admission window is full."""
        self._fill_admission_window("ctrl04")

        # 1) GET /ask
        r_form = self.client.get("/ask")
        self.assertEqual(r_form.status_code, 200)
        self._assert_ask_headers(r_form)
        self._assert_zero_pii("GET /ask", r_form.text)
        self.assertIn(ride_back.SAFETY, r_form.text)
        form_trace = _parse_html(r_form.text)
        self.assertEqual(form_trace.h1s, [ask_door.ASK_DRAFTS["N-5"]])
        self.assertEqual(form_trace.links, [])
        self.assertEqual(len(form_trace.forms), 1)
        self.assertEqual(form_trace.forms[0]["method"], "post")
        self.assertIsNone(form_trace.forms[0]["action"])
        self.assertEqual(form_trace.forms[0]["buttons"], [ask_door.ASK_DRAFTS["N-8"]])

        # 2) POST /ask with URGENT words -> question link + deflection + /ask/report button.
        urg_tag = f"ask-q-urg-{uuid.uuid4().hex[:8]}"
        urg_words = URGENT_TMPL.format(tag=urg_tag)
        r_ask_urg = self.client.post("/ask", data={"words": urg_words})
        self.assertEqual(r_ask_urg.status_code, 200)
        self._assert_ask_headers(r_ask_urg)
        self._assert_zero_pii("POST /ask urgent", r_ask_urg.text)
        self.assertIn(ride_back.SAFETY, r_ask_urg.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, r_ask_urg.text)
        for line in receipt_door.DEFLECTION_SAYS:
            self.assertIn(line, r_ask_urg.text)
        self.assertIn(ask_door.ASK_DRAFTS["N-9"], r_ask_urg.text)
        ask_urg_trace = _parse_html(r_ask_urg.text)
        self.assertEqual(ask_urg_trace.h1s, [receipt_door.DEFLECTION_HEADING])
        self.assertEqual(len(ask_urg_trace.links), 1)
        q_urg_href = ask_urg_trace.links[0]["href"]
        self.assertTrue(q_urg_href.startswith("/ask/"))
        self.assertEqual(len(ask_urg_trace.forms), 1)
        self.assertEqual(ask_urg_trace.forms[0]["action"], "/ask/report")
        self.assertEqual(ask_urg_trace.forms[0]["buttons"], [ask_door.CONTROL])
        self.assertEqual(self._overflow_rows(urg_tag), [])

        # Follow question link GET /ask/{token} before report press.
        r_q_read = self.client.get(q_urg_href)
        self.assertEqual(r_q_read.status_code, 200)
        self._assert_ask_headers(r_q_read)
        self._assert_zero_pii("GET /ask/{token}", r_q_read.text)
        self.assertIn(ride_back.SAFETY, r_q_read.text)
        self.assertIn(ask_door.ASK_DRAFTS["N-10"], r_q_read.text)
        q_read_trace = _parse_html(r_q_read.text)
        self.assertEqual(q_read_trace.links, [])
        self.assertEqual(q_read_trace.forms, [])

        # 3) Script-free report press POST /ask/report (URGENT, queued).
        hidden_words = ask_urg_trace.forms[0]["fields"][0]["value"]
        self.assertEqual(hidden_words, urg_words)
        r_press_urg = self.client.post("/ask/report", data={"words": hidden_words})
        self.assertEqual(r_press_urg.status_code, 200)
        self._assert_ask_headers(r_press_urg)
        self._assert_zero_pii("POST /ask/report urgent queued", r_press_urg.text)
        self.assertIn(ride_back.SAFETY, r_press_urg.text)
        self.assertIn(receipt_door.DEFLECTION_HEADING, r_press_urg.text)
        for line in receipt_door.DEFLECTION_SAYS:
            self.assertIn(line, r_press_urg.text)
        self.assertIn(ask_door.REPORT_QUEUED, r_press_urg.text)
        press_urg_trace = _parse_html(r_press_urg.text)
        self.assertEqual(press_urg_trace.h1s, [receipt_door.DEFLECTION_HEADING])
        self.assertEqual(press_urg_trace.links, [])
        self.assertEqual(press_urg_trace.forms, [])

        [(ask_urg_oid, ask_urg_prio, ask_urg_qrid, ask_urg_done, _)] = (
            self._overflow_rows(urg_tag)
        )
        self.assertFalse(ask_urg_done)
        self.assertEqual(ask_urg_prio, "tripwire_lexicon")
        self.assertEqual(ask_urg_qrid, ask_urg_oid)

        # 4) POST /ask with ORDINARY words -> question link ONLY (no report press form).
        ord_tag = f"ask-q-ord-{uuid.uuid4().hex[:8]}"
        ord_words = CALM_TMPL.format(tag=ord_tag)
        r_ask_ord = self.client.post("/ask", data={"words": ord_words})
        self.assertEqual(r_ask_ord.status_code, 200)
        self._assert_ask_headers(r_ask_ord)
        self.assertIn(ride_back.SAFETY, r_ask_ord.text)
        ask_ord_trace = _parse_html(r_ask_ord.text)
        self.assertEqual(ask_ord_trace.h1s, [ask_door.ASK_DRAFTS["N-5"]])
        self.assertEqual(len(ask_ord_trace.links), 1)
        self.assertTrue(ask_ord_trace.links[0]["href"].startswith("/ask/"))
        self.assertEqual(ask_ord_trace.forms, [])

        # 5) Direct plain-HTML POST /ask/report with ORDINARY words while queued.
        r_press_ord = self.client.post("/ask/report", data={"words": ord_words})
        self.assertEqual(r_press_ord.status_code, 200)
        self._assert_ask_headers(r_press_ord)
        self._assert_zero_pii("POST /ask/report ordinary queued", r_press_ord.text)
        self.assertIn(ride_back.SAFETY, r_press_ord.text)
        self.assertIn(ask_door.REPORT_QUEUED, r_press_ord.text)
        press_ord_trace = _parse_html(r_press_ord.text)
        self.assertEqual(press_ord_trace.h1s, [ask_door.ASK_DRAFTS["N-5"]])
        self.assertEqual(press_ord_trace.links, [])
        self.assertEqual(press_ord_trace.forms, [])
        [(ask_ord_oid, ask_ord_prio, ask_ord_qrid, ask_ord_done, _)] = (
            self._overflow_rows(ord_tag)
        )
        self.assertFalse(ask_ord_done)
        self.assertEqual(ask_ord_prio, "normal")
        self.assertEqual(ask_ord_qrid, ask_ord_oid)

        # Drain under `spine_app` and verify both land under their reserved IDs
        # while `/ask/{token}` stays strictly the question's page.
        self._drain_all_under_spine_app()
        [(u_rid, _, u_prio, u_ov, _, _)] = self._reports_by_tag(urg_tag)
        [(o_rid, _, o_prio, o_ov, _, _)] = self._reports_by_tag(ord_tag)
        self.assertEqual((u_rid, u_prio, u_ov), (ask_urg_oid, "tripwire_lexicon", "engaged"))
        self.assertEqual((o_rid, o_prio, o_ov), (ask_ord_oid, "normal", "none"))

        r_q_after = self.client.get(q_urg_href)
        self.assertEqual(r_q_after.status_code, 200)
        self.assertIn(ask_door.ASK_DRAFTS["N-10"], r_q_after.text)
        self.assertEqual(_parse_html(r_q_after.text).links, [])

    def test_control_05_retry_after_lost_reply_never_drops_and_retains_safety_guidance(
        self,
    ) -> None:
        """Control: retrying identical words after a lost queued reply (direct
        API ordinary/urgent AND script-free `/ask/report`) never drops the
        submission, retains safety guidance / `emergency_redirect`, and drains
        each distinct reserved row under `spine_app`."""
        self._fill_admission_window("ctrl05")

        api_urg_tag = f"retry-api-urg-{uuid.uuid4().hex[:8]}"
        api_urg_words = URGENT_TMPL.format(tag=api_urg_tag)
        r1 = self.client.post("/api/reports", json={"content_text": api_urg_words})
        r2 = self.client.post("/api/reports", json={"content_text": api_urg_words})
        for resp in (r1, r2):
            self.assertEqual(resp.status_code, 200)
            self.assertEqual(resp.json()["disposition"], "queued")
            self.assertTrue(resp.json()["emergency_redirect"])
            self.assertIsNone(resp.json()["receipt"])
        rows = self._overflow_rows(api_urg_tag)
        self.assertEqual(len(rows), 2)
        self.assertNotEqual(rows[0][0], rows[1][0])

        ask_urg_tag = f"retry-ask-urg-{uuid.uuid4().hex[:8]}"
        ask_urg_words = URGENT_TMPL.format(tag=ask_urg_tag)
        a1 = self.client.post("/ask/report", data={"words": ask_urg_words})
        a2 = self.client.post("/ask/report", data={"words": ask_urg_words})
        for resp in (a1, a2):
            self.assertEqual(resp.status_code, 200)
            self.assertIn(ride_back.SAFETY, resp.text)
            self.assertIn(receipt_door.DEFLECTION_HEADING, resp.text)
            self.assertIn(ask_door.REPORT_QUEUED, resp.text)
        ask_rows = self._overflow_rows(ask_urg_tag)
        self.assertEqual(len(ask_rows), 2)
        self.assertNotEqual(ask_rows[0][0], ask_rows[1][0])

        self._drain_all_under_spine_app()
        self.assertEqual(
            sorted(r[0] for r in self._reports_by_tag(api_urg_tag)),
            sorted(row[0] for row in rows),
        )
        self.assertEqual(
            sorted(r[0] for r in self._reports_by_tag(ask_urg_tag)),
            sorted(row[0] for row in ask_rows),
        )

    def test_control_06_unanchored_appeal_while_full_also_queues_without_receipt_and_names_no_report(
        self,
    ) -> None:
        """Control: an un-anchored appeal via `POST /api/reports` while the
        admission window is full also queues with `receipt=None, appeal_id=None`,
        and cannot link back to an anonymous writer's queued report."""
        self._fill_admission_window("ctrl06")
        tag = f"unanch-{uuid.uuid4().hex[:8]}"
        r = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "fictional-student@example.edu",
                "content_text": CONTEST_CALM_TMPL.format(tag=tag),
                "appeal": {
                    "where": "Fictional North Hall",
                    "when": "Today at noon",
                },
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertEqual(body["disposition"], "queued")
        self.assertIsNone(body["report_id"])
        self.assertIsNone(body["appeal_id"])
        self.assertIsNone(body["receipt"])

    # ════════════════════════════════════════════════════════════════════════
    # WITNESSES — expected to FAIL on 6fb4cb42 where #485 acceptance is unmet
    # ════════════════════════════════════════════════════════════════════════

    def test_witness_01_direct_queued_ordinary_report_gives_writer_return_receipt_through_admission_and_contest(
        self,
    ) -> None:
        """WITNESS (PRODUCT GAP on 6fb4cb42): an ordinary web report queued at
        `POST /api/reports` gives the writer a return receipt to follow the
        SAME report through worker admission and reach its contest route."""
        self._fill_admission_window("wit01")
        tag = f"wit01-ord-{uuid.uuid4().hex[:8]}"
        r = self.client.post(
            "/api/reports", json={"content_text": CALM_TMPL.format(tag=tag)}
        )
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertEqual(body["disposition"], "queued")
        self.assertIsNotNone(
            body["receipt"],
            "PRODUCT GAP (#485): queued ordinary POST /api/reports returns "
            "receipt=None and report_id=None, so the writer has no link back "
            "to her report or its post-admission challenge/contest route.",
        )

        # If a receipt were emitted, trace it through drain to status & contest.
        self._drain_all_under_spine_app()
        r_status = self.client.get(f"/r/{body['receipt']}")
        self.assertEqual(r_status.status_code, 200)
        self.assertEqual(len(_parse_html(r_status.text).forms), 1)
        r_contest = self.client.post(
            f"/r/{body['receipt']}",
            data={"why": CONTEST_CALM_TMPL.format(tag=tag)},
        )
        self.assertEqual(r_contest.status_code, 200)

    def test_witness_02_direct_queued_urgent_report_gives_writer_return_receipt_without_premature_render_token(
        self,
    ) -> None:
        """WITNESS (PRODUCT GAP on 6fb4cb42): an urgent/emergency web report
        queued at `POST /api/reports` keeps immediate `emergency_redirect=True`
        and withholds `render_token`, while giving the writer a return receipt
        to track the SAME report through admission to its contest route."""
        self._fill_admission_window("wit02")
        tag = f"wit02-urg-{uuid.uuid4().hex[:8]}"
        r = self.client.post(
            "/api/reports", json={"content_text": URGENT_TMPL.format(tag=tag)}
        )
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        self.assertEqual(body["disposition"], "queued")
        self.assertTrue(body["emergency_redirect"])
        self.assertIsNone(body["render_token"])
        self.assertIsNotNone(
            body["receipt"],
            "PRODUCT GAP (#485): queued urgent POST /api/reports returns "
            "receipt=None and report_id=None, so the writer cannot return to "
            "her emergency report after admission or reach its contest route.",
        )

        self._drain_all_under_spine_app()
        r_status = self.client.get(f"/r/{body['receipt']}")
        self.assertEqual(r_status.status_code, 200)
        self.assertEqual(len(_parse_html(r_status.text).forms), 1)

    def test_witness_03_script_free_ask_queued_urgent_press_offers_report_link_distinct_from_question_link(
        self,
    ) -> None:
        """WITNESS (PRODUCT GAP on 6fb4cb42): script-free `POST /ask/report`
        press on an urgent queued report offers a `/r/{receipt}` report link
        (distinct from `/ask/{token}`) so the writer can follow the report
        through admission and find its contest form."""
        self._fill_admission_window("wit03")
        tag = f"wit03-ask-urg-{uuid.uuid4().hex[:8]}"
        words = URGENT_TMPL.format(tag=tag)

        r_ask = self.client.post("/ask", data={"words": words})
        self.assertEqual(r_ask.status_code, 200)
        q_links = _parse_html(r_ask.text).links
        self.assertEqual(len(q_links), 1)
        q_href = q_links[0]["href"]

        r_press = self.client.post("/ask/report", data={"words": words})
        self.assertEqual(r_press.status_code, 200)
        self.assertIn(ride_back.SAFETY, r_press.text)
        report_links = [
            lk["href"]
            for lk in _parse_html(r_press.text).links
            if lk["href"].startswith("/r/")
        ]
        self.assertTrue(
            report_links,
            "PRODUCT GAP (#485): queued script-free POST /ask/report renders "
            "zero <a href='/r/...'> links and tells the writer the report "
            "'has no reference number', leaving only the unrelated question "
            f"link ({q_href}) which never tracks the report or its contest route.",
        )
        self.assertNotEqual(report_links[0], q_href)

    def test_witness_04_script_free_ordinary_queued_press_offers_report_link_and_coherent_guidance(
        self,
    ) -> None:
        """WITNESS (PRODUCT GAP on 6fb4cb42): script-free `POST /ask/report`
        for an ordinary queued report offers a `/r/{receipt}` report link
        instead of a linkless page under the Ask heading."""
        self._fill_admission_window("wit04")
        tag = f"wit04-ask-ord-{uuid.uuid4().hex[:8]}"
        words = CALM_TMPL.format(tag=tag)

        r_press = self.client.post("/ask/report", data={"words": words})
        self.assertEqual(r_press.status_code, 200)
        self.assertIn(ride_back.SAFETY, r_press.text)
        report_links = [
            lk["href"]
            for lk in _parse_html(r_press.text).links
            if lk["href"].startswith("/r/")
        ]
        self.assertTrue(
            report_links,
            "PRODUCT GAP (#485): queued script-free ordinary POST /ask/report "
            "renders zero <a href='/r/...'> links (and displays Ask heading "
            "'Ask a person at the campus' with 'Call the numbers above.' "
            "despite no campus phone number above — tracked in #1127).",
        )

    def test_witness_05_pre_admission_receipt_page_shows_waiting_status_instead_of_404_make_new_report(
        self,
    ) -> None:
        """WITNESS (PRODUCT GAP on 6fb4cb42): while a queued report is still in
        `spine.intake_overflow` awaiting drain, `GET /r/{receipt}` for its
        reserved ID must show a waiting-in-line status rather than 404
        'This link does not open a report here... make a new report'."""
        self._fill_admission_window("wit05")
        tag = f"wit05-pre-{uuid.uuid4().hex[:8]}"
        r = self.client.post(
            "/api/reports", json={"content_text": CALM_TMPL.format(tag=tag)}
        )
        self.assertEqual(r.status_code, 200)
        [(reserved_id, _prio, qrid, pre_done, _)] = self._overflow_rows(tag)
        self.assertFalse(pre_done)
        self.assertEqual(qrid, reserved_id)

        receipt = receipt_door.token(TENANT, reserved_id)
        r_pre = self.client.get(f"/r/{receipt}")
        self.assertEqual(
            r_pre.status_code,
            200,
            "PRODUCT GAP (#485): GET /r/{receipt} for a reserved queued "
            f"report_id returns HTTP {r_pre.status_code} ({receipt_door.REFUSED!r}) "
            "while waiting in `spine.intake_overflow`, because "
            "`receipt_door.status()` queries only `spine.reports`.",
        )

    def test_witness_06_retry_after_lost_reply_recovers_same_queued_report_without_duplicating(
        self,
    ) -> None:
        """WITNESS (PRODUCT GAP on 6fb4cb42): retrying a queued web report after
        a lost reply lets the writer return to the SAME queued report rather
        than creating a second distinct queued row with no return link."""
        self._fill_admission_window("wit06")
        tag = f"wit06-retry-{uuid.uuid4().hex[:8]}"
        words = CALM_TMPL.format(tag=tag)

        r1 = self.client.post("/api/reports", json={"content_text": words})
        r2 = self.client.post("/api/reports", json={"content_text": words})
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)
        rows = self._overflow_rows(tag)
        self.assertEqual(
            len(rows),
            1,
            "PRODUCT GAP (#485): retrying after a lost queued reply creates "
            f"{len(rows)} separate `spine.intake_overflow` rows with distinct "
            "reserved IDs and returns receipt=None on both replies (web intake "
            "has no retry recovery or idempotency key).",
        )
        self.assertIsNotNone(r2.json()["receipt"])


if __name__ == "__main__":
    unittest.main()
