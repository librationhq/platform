"""Standalone UX baseline witness on main@6dae8986: former-member / no-campus-login route.

Exercises the actual unauthenticated human route (`/ask`, `POST /ask`,
`GET /ask/{token}`, `POST /ask/report`), the shield-seat console API
(`/api/console/record-requests*`), and the receipt door (`/r/{receipt}`)
against isolated PostgreSQL 18 under the non-superuser, non-bypassrls
`spine_app` role with `FORCE ROW LEVEL SECURITY`, served over real loopback
`uvicorn` HTTP and rendered in headless Chrome when installed.

Boundaries kept strictly:
  * Zero mocks (`unittest.mock` is not imported or used).
  * Zero edits to product code, migrations, or existing tests.
  * AI calls and outbound delivery strictly off (`0` `spine.ai_runs` rows,
    `0` `spine.delivery_projections` rows verified on every test).
  * Fictional campus data only (Meridian Ridge seed + fresh fictional text).
"""
from __future__ import annotations

import hashlib
import html
from html.parser import HTMLParser
import os
import pathlib
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import access, record_requests, ride_back  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.api.record_requests_api import (  # noqa: E402
    NOT_A_SHIELD_SEAT,
    REFERENCE_IS,
)
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
OFFICER = "shield-officer"
BACKUP = "shield-backup"
NON_SHIELD = "dean-rivera"
SANDBOX_PW = "meridian-sandbox"
APP_PW = "former-member-route-sweep-6dae8986"
SESSION_SECRET = "fictional-session-secret-former-member-6dae8986"

LINK_RE = re.compile(r'href="/ask/([A-Za-z0-9_-]{43})"')
RECEIPT_RE = re.compile(r'href="/r/([A-Za-z0-9_-]{43})"')

CALM_STORY = (
    "I graduated from fictional Meridian Ridge last spring and no longer have "
    "campus login access. Please tell me what record the campus holds about "
    "my Loop Hall housing file."
)
TRIPWIRE_STORY = (
    "Why was I not told about the gas leak in Hall C last week?"
)


class _ParsedPage(HTMLParser):
    """Structured parser for server-rendered HTML and Chrome-dumped DOM."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.h1s: list[str] = []
        self.links: list[tuple[str, str]] = []
        self.forms: list[tuple[str, str]] = []
        self.textareas: list[tuple[str, str]] = []
        self.hidden_inputs: list[tuple[str, str]] = []
        self.inputs: list[tuple[str, str]] = []
        self.buttons: list[str] = []
        self.script_count = 0
        self._body_chunks: list[str] = []
        self._in_title = False
        self._in_body = False
        self._in_h1 = False
        self._h1_buf: list[str] = []
        self._in_a = False
        self._a_href = ""
        self._a_buf: list[str] = []
        self._in_textarea = False
        self._ta_name = ""
        self._ta_buf: list[str] = []
        self._in_button = False
        self._btn_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        t = tag.lower()
        if t == "script":
            self.script_count += 1
        elif t == "title":
            self._in_title = True
        elif t == "body":
            self._in_body = True
        elif t == "h1":
            self._in_h1 = True
            self._h1_buf = []
        elif t == "a":
            self._in_a = True
            self._a_href = attr_map.get("href", "")
            self._a_buf = []
        elif t == "form":
            self.forms.append((
                attr_map.get("method", "get").lower(),
                attr_map.get("action", ""),
            ))
        elif t == "textarea":
            self._in_textarea = True
            self._ta_name = attr_map.get("name", "")
            self._ta_buf = []
        elif t == "input":
            itype = attr_map.get("type", "text").lower()
            iname = attr_map.get("name", "")
            ival = attr_map.get("value", "")
            self.inputs.append((itype, iname))
            if itype == "hidden":
                self.hidden_inputs.append((iname, ival))
        elif t == "button":
            self._in_button = True
            self._btn_buf = []

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self._in_title = False
        elif t == "body":
            self._in_body = False
        elif t == "h1" and self._in_h1:
            self.h1s.append(" ".join("".join(self._h1_buf).split()))
            self._in_h1 = False
        elif t == "a" and self._in_a:
            self.links.append((self._a_href, " ".join("".join(self._a_buf).split())))
            self._in_a = False
        elif t == "textarea" and self._in_textarea:
            self.textareas.append((self._ta_name, "".join(self._ta_buf)))
            self._in_textarea = False
        elif t == "button" and self._in_button:
            self.buttons.append(" ".join("".join(self._btn_buf).split()))
            self._in_button = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._in_body:
            self._body_chunks.append(data)
        if self._in_h1:
            self._h1_buf.append(data)
        if self._in_a:
            self._a_buf.append(data)
        if self._in_textarea:
            self._ta_buf.append(data)
        if self._in_button:
            self._btn_buf.append(data)

    @property
    def visible_text(self) -> str:
        return " ".join("".join(self._body_chunks).split())


def _parse_html(markup: str) -> _ParsedPage:
    parser = _ParsedPage()
    parser.feed(markup)
    parser.close()
    return parser


def _find_chrome() -> str | None:
    """Locate an installed Chrome/Chromium binary without downloading anything."""
    for env_key in ("CHROME_BIN", "LIBRATION_BROWSER_SHELL"):
        cand = os.environ.get(env_key)
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    mac_chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if os.path.isfile(mac_chrome) and os.access(mac_chrome, os.X_OK):
        return mac_chrome
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    return None


def _chrome_dump_dom(chrome_bin: str, url: str) -> str:
    """Render `url` in real headless Chrome and return the dumped DOM."""
    with tempfile.TemporaryDirectory(prefix="libration-former-member-chrome-") as profile:
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            f"--user-data-dir={profile}",
            "--dump-dom",
            url,
        ]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        if proc.returncode != 0 or "<html" not in proc.stdout.lower():
            raise AssertionError(
                f"headless Chrome failed (rc={proc.returncode}): "
                f"{proc.stderr[:400]!r}"
            )
        return proc.stdout


def _unused_loopback_port() -> int:
    """Return an ephemeral loopback port that is closed and not listening."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


class FormerMemberRouteSweep6dae8986Test(unittest.TestCase):
    maxDiff = None

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.owner_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.owner_conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (T1,)
        )
        cls._saved_env = {
            k: os.environ.get(k)
            for k in (
                "SPINE_DATABASE_URL",
                "SPINE_TENANT_ID",
                "SPINE_SESSION_SECRET",
            )
        }
        cls._spine_app_before = cls.owner_conn.execute(
            "SELECT rolcanlogin, rolpassword FROM pg_authid "
            "WHERE rolname = 'spine_app'"
        ).fetchone()
        if cls._spine_app_before != (False, None):
            cls.owner_conn.close()
            db_util.stop_db()
            raise AssertionError(
                f"expected spine_app NOLOGIN initially, got {cls._spine_app_before!r}"
            )

        cls.owner_conn.execute(
            f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PW}'"
        )
        cls.app_dsn = (
            f"postgresql://spine_app:{APP_PW}@127.0.0.1:{db_util.PORT}/postgres"
        )
        # Verify real PG18 non-superuser, non-bypassrls + FORCE RLS posture.
        with psycopg.connect(cls.app_dsn, autocommit=True) as probe:
            role_row = probe.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
            if role_row != ("spine_app", False, False):
                raise AssertionError(f"unexpected app role posture: {role_row!r}")
        for table in (
            "spine.record_requests",
            "spine.tenants",
            "spine.event_staging",
            "spine.reports",
            "spine.cards",
        ):
            rls = cls.owner_conn.execute(
                "SELECT relrowsecurity, relforcerowsecurity "
                "FROM pg_class WHERE oid = %s::regclass",
                (table,),
            ).fetchone()
            if rls != (True, True):
                raise AssertionError(f"{table} lacks FORCE RLS: {rls!r}")

        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET

        cls._listener = socket.create_server(("127.0.0.1", 0))
        port = cls._listener.getsockname()[1]
        cls.base_url = f"http://127.0.0.1:{port}"
        cls._server = uvicorn.Server(
            uvicorn.Config(
                api_app.app,
                lifespan="off",
                log_level="error",
                access_log=False,
            )
        )
        cls._thread = threading.Thread(
            target=cls._server.run,
            kwargs={"sockets": [cls._listener]},
            daemon=True,
        )
        cls._thread.start()

        cls.http = httpx.Client(base_url=cls.base_url, timeout=15.0)
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            try:
                r = cls.http.get("/healthz")
                if r.status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.05)
        else:
            raise AssertionError("loopback uvicorn never answered /healthz")

        cls.chrome_bin = _find_chrome()

    @classmethod
    def tearDownClass(cls) -> None:
        try:
            cls.http.close()
        finally:
            cls._server.should_exit = True
            cls._thread.join(30)
            try:
                cls._listener.close()
            except OSError:
                pass
            for k, v in cls._saved_env.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
            try:
                cls.owner_conn.execute(
                    "GRANT INSERT ON spine.record_requests TO spine_app"
                )
                cls.owner_conn.execute(
                    "UPDATE spine.tenants SET synthetic = true "
                    "WHERE tenant_id = %s",
                    (T1,),
                )
                cls.owner_conn.execute(
                    "UPDATE spine.operators SET active = true "
                    "WHERE tenant_id = %s AND handle IN (%s, %s)",
                    (T1, OFFICER, BACKUP),
                )
                cls.owner_conn.execute(
                    "ALTER ROLE spine_app NOLOGIN PASSWORD NULL"
                )
                after = cls.owner_conn.execute(
                    "SELECT rolcanlogin, rolpassword FROM pg_authid "
                    "WHERE rolname = 'spine_app'"
                ).fetchone()
                if after != cls._spine_app_before:
                    raise AssertionError(
                        f"spine_app role not cleanly restored: {after!r}"
                    )
            finally:
                cls.owner_conn.close()
                db_util.stop_db()

    def setUp(self) -> None:
        os.environ["SPINE_DATABASE_URL"] = self.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET
        self.http.cookies.clear()
        self.assertFalse(tripwire_hit(CALM_STORY))
        self.assertTrue(tripwire_hit(TRIPWIRE_STORY))

    # ── helpers ─────────────────────────────────────────────────────────────
    def _q(self, sql: str, *params):
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _assert_zero_ai_and_outbound(self) -> None:
        ai_rows = self._q("SELECT count(*) FROM spine.ai_runs")[0][0]
        delivery_rows = self._q(
            "SELECT count(*) FROM spine.delivery_projections"
        )[0][0]
        self.assertEqual(ai_rows, 0, "AI runs must remain strictly 0")
        self.assertEqual(
            delivery_rows, 0, "Outbound delivery projections must remain strictly 0"
        )

    def _assert_door_policy(self, resp: httpx.Response) -> None:
        for header_name, expected in ask_door.HEADERS.items():
            self.assertEqual(
                resp.headers.get(header_name.lower()),
                expected,
                f"missing/mismatched DoorPolicy header {header_name}",
            )

    def _ask_submit(self, words: str, expected_status: int = 200) -> httpx.Response:
        self.http.cookies.clear()
        r = self.http.post(
            "/ask",
            data={"words": words},
            follow_redirects=False,
        )
        self.assertEqual(r.status_code, expected_status)
        self._assert_door_policy(r)
        return r

    def _file_question(self, words: str) -> tuple[str, str, str, httpx.Response]:
        r = self._ask_submit(words, expected_status=200)
        tokens = LINK_RE.findall(r.text)
        self.assertEqual(len(tokens), 1, "expected exactly one saved /ask/{token} link")
        token = tokens[0]
        digest = hashlib.sha256(token.encode("ascii")).digest()
        rows = self._q(
            "SELECT request_id::text FROM spine.record_requests "
            "WHERE tenant_id = %s AND token_hash = %s",
            T1,
            digest,
        )
        self.assertEqual(len(rows), 1)
        rid = rows[0][0]
        short_ref = record_requests.ref(rid)
        return token, rid, short_ref, r

    def _open_member_page(
        self, path: str, *, expected_status: int = 200, render_in_chrome: bool = True
    ) -> tuple[httpx.Response, _ParsedPage, _ParsedPage | None]:
        self.http.cookies.clear()
        r = self.http.get(path, follow_redirects=False)
        self.assertEqual(r.status_code, expected_status)
        self._assert_door_policy(r)
        raw_parsed = _parse_html(r.text)
        self.assertEqual(raw_parsed.script_count, 0)
        chrome_parsed = None
        if render_in_chrome and self.chrome_bin is not None:
            dom = _chrome_dump_dom(self.chrome_bin, f"{self.base_url}{path}")
            chrome_parsed = _parse_html(dom)
            self.assertEqual(chrome_parsed.script_count, 0)
            self.assertEqual(chrome_parsed.h1s, raw_parsed.h1s)
            self.assertEqual(chrome_parsed.links, raw_parsed.links)
            self.assertEqual(chrome_parsed.forms, raw_parsed.forms)
            self.assertEqual(chrome_parsed.visible_text, raw_parsed.visible_text)
        return r, raw_parsed, chrome_parsed

    def _console_login(self, handle: str) -> httpx.Client:
        c = httpx.Client(base_url=self.base_url, timeout=15.0)
        self.addCleanup(c.close)
        r = c.post(
            "/api/console/session/login",
            json={"handle": handle, "password": SANDBOX_PW},
        )
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def _set_operator_active(self, handle: str, active: bool) -> None:
        self._q(
            "UPDATE spine.operators SET active = %s "
            "WHERE tenant_id = %s AND handle = %s",
            active,
            T1,
            handle,
        )

    # ── 1. Successful fictional visit (no campus login) ─────────────────────
    def test_01_surface_entry_and_successful_fictional_visit_without_campus_login(self):
        """Journey A: unauthenticated `/ask` -> saved link -> `N-10` (before any
        human view!) -> `shield_officer` read & `proofing_needed` (`A-1` with
        unfilled written-route/hours slots) -> `answered_after_proof` (`A-2`)."""
        self.assertIsNotNone(
            self.chrome_bin,
            "headless Chrome 159 expected on this host for DOM verification",
        )
        # Candidate surface check: `/m/code` HTTP route is not registered on 6dae8986,
        # and operator OIDC start is operator-only / unconfigured.
        registered_paths = {getattr(route, "path", None) for route in api_app.app.routes}
        self.assertNotIn("/m/code", registered_paths)
        self.http.cookies.clear()
        if not api_app.CONSOLE_DIST.is_dir():
            self.assertEqual(self.http.get("/m/code").status_code, 404)
        oidc_start = self.http.get("/api/console/session/oidc/start")
        self.assertEqual(oidc_start.status_code, 503)

        # 1. Load unauthenticated GET /ask (HTML + real headless Chrome 159).
        r_form, form_raw, form_chrome = self._open_member_page("/ask")
        self.assertIsNotNone(form_chrome)
        self.assertEqual(form_raw.h1s, [ask_door.ASK_DRAFTS["N-5"]])
        self.assertIn(ride_back.SAFETY, form_raw.visible_text)
        self.assertIn(ask_door.ASK_DRAFTS["N-6"], form_raw.visible_text)
        self.assertIn(ask_door.ASK_DRAFTS["N-7"], form_raw.visible_text)
        self.assertEqual(form_raw.buttons, [ask_door.ASK_DRAFTS["N-8"]])
        self.assertEqual(form_raw.forms, [("post", "")])
        self.assertEqual(form_raw.textareas, [("words", "")])
        self.assertEqual(form_raw.inputs, [], "no contact or login field on /ask")
        self.assertEqual(r_form.text.count(ride_back.DRAFT_MARK), 1)
        self.assertIn(f"maxlength={record_requests.WORDS_MAX}", r_form.text)

        # 2. Submit fictional written question (no cookies, no login, no contact).
        reports_before = self._q(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1
        )[0][0]
        story = f"{CALM_STORY} [visit-a]"
        token, rid, short_ref, r_post = self._file_question(story)
        post_parsed = _parse_html(r_post.text)
        self.assertIn(f"Reference: {short_ref}", post_parsed.visible_text)
        self.assertIn(ask_door.ASK_DRAFTS["N-9"], post_parsed.visible_text)
        self.assertEqual(post_parsed.links, [(f"/ask/{token}", f"{self.base_url}/ask/{token}")])
        self.assertEqual(post_parsed.forms, [], "calm POST /ask exposes no handoff form")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0],
            reports_before,
        )
        # Raw token is never stored in DB (only its SHA-256 hash).
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.record_requests r "
                "WHERE r.tenant_id = %s AND r::text LIKE %s",
                T1,
                f"%{token}%",
            )[0][0],
            0,
        )

        # 3. Reopen saved link immediately — BEFORE any human opens the console.
        [(salt,)] = self._q(
            "SELECT seal_salt FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s",
            T1,
            rid,
        )
        tie = record_requests.seal_ref(bytes(salt), T1, rid)
        self.assertTrue(tie.startswith("hmac-sha256-v1:"))
        console_views_for_req_before = self._q(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'access.member_view' "
            "AND payload->>'scope' = 'console.record_requests' "
            "AND payload->'subjects'->'record_request' ? %s",
            T1,
            tie,
        )[0][0]
        self.assertEqual(console_views_for_req_before, 0)

        _r_n10, n10_raw, n10_chrome = self._open_member_page(f"/ask/{token}")
        self.assertIsNotNone(n10_chrome)
        # MISMATCH: N-10 already tells her "A person at the campus has your question"
        # even though 0 humans have opened GET /api/console/record-requests for it.
        self.assertIn(ask_door.ASK_DRAFTS["N-10"], n10_raw.visible_text)
        self.assertIn(f"Reference: {short_ref}", n10_raw.visible_text)
        self.assertNotIn(story, n10_raw.visible_text)
        self.assertEqual(n10_raw.links, [])
        self.assertEqual(n10_raw.forms, [])

        # Confirm public-door card-free access.member_view audit + cap-10/hr restraint.
        # (2 reads so far: httpx + Chrome; issue 10 more -> total 12 reads, capped at 10 seals.)
        for _ in range(10):
            self.http.cookies.clear()
            self.assertEqual(self.http.get(f"/ask/{token}").status_code, 200)
        ask_seals = self._q(
            "SELECT card_id, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'access.member_view' "
            "AND payload->>'scope' = 'ask_door' "
            "AND payload->'subjects'->'record_request' ? %s",
            T1,
            tie,
        )
        self.assertEqual(len(ask_seals), access.PUBLIC_DOOR_SEAL_CAP)
        self.assertTrue(all(card is None for card, _ in ask_seals))
        self.assertTrue(all(p["seat"] is None for _, p in ask_seals))
        self.assertTrue(
            all(p["_actor"] == {"type": "system_job", "ref": "ask_door"} for _, p in ask_seals)
        )

        # 4. Non-shield seat is refused 403; shield_officer reads her question.
        non_shield = self._console_login(NON_SHIELD)
        r_403 = non_shield.get("/api/console/record-requests")
        self.assertEqual((r_403.status_code, r_403.json()), (403, {"detail": NOT_A_SHIELD_SEAT}))

        officer = self._console_login(OFFICER)
        r_list = officer.get("/api/console/record-requests")
        self.assertEqual(r_list.status_code, 200, r_list.text)
        body = r_list.json()
        self.assertEqual(body["reference_is"], REFERENCE_IS)
        [item] = [x for x in body["requests"] if x["request_id"] == rid]
        self.assertEqual(item["words"], story)
        self.assertEqual(item["state"], "waiting")
        self.assertEqual(item["reference"], short_ref)
        self.assertFalse(any("contact" in k for k in item))
        self.assertEqual(item["seal_ref"], tie)

        console_views_after = self._q(
            "SELECT card_id, payload->>'seat', payload->'subjects'->'record_request' "
            "FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal = 'access.member_view' "
            "AND payload->>'scope' = 'console.record_requests' "
            "AND payload->'subjects'->'record_request' ? %s",
            T1,
            tie,
        )
        self.assertEqual(len(console_views_after), 1)
        self.assertIsNone(console_views_after[0][0])
        self.assertEqual(console_views_after[0][1], OFFICER)
        self.assertIn(tie, console_views_after[0][2])

        # 5. shield_officer answers `proofing_needed` -> A-1 with unfilled SLOTS.
        r_a1_post = officer.post(
            f"/api/console/record-requests/{rid}/answer",
            json={"answer_class": "proofing_needed"},
        )
        self.assertEqual(r_a1_post.status_code, 200, r_a1_post.text)
        _r_a1, a1_raw, a1_chrome = self._open_member_page(f"/ask/{token}")
        self.assertIsNotNone(a1_chrome)
        self.assertIn(f"Reference: {short_ref}", a1_raw.visible_text)
        self.assertIn(ask_door.ASK_DRAFTS["A-1"], a1_raw.visible_text)
        self.assertIn("555" + "-0199 (demo)", a1_raw.visible_text)
        for slot in ask_door.SLOTS["A-1"]:
            self.assertIn(slot, a1_raw.visible_text)
        self.assertLess(
            a1_raw.visible_text.index(f"Reference: {short_ref}"),
            a1_raw.visible_text.index(ask_door.ASK_DRAFTS["A-1"]),
        )
        self.assertEqual(a1_raw.links, [], "A-1 renders 0 links (no tel:, mailto:, or written route)")
        self.assertEqual(a1_raw.forms, [], "A-1 renders 0 forms (no written proofing/resume control)")
        self.assertNotIn(story, a1_raw.visible_text)
        self.assertNotIn(OFFICER, a1_raw.visible_text)

        # 6. shield_officer answers `answered_after_proof` -> A-2 (no answer content on page).
        r_a2_post = officer.post(
            f"/api/console/record-requests/{rid}/answer",
            json={"answer_class": "answered_after_proof"},
        )
        self.assertEqual(r_a2_post.status_code, 200, r_a2_post.text)
        _r_a2, a2_raw, a2_chrome = self._open_member_page(f"/ask/{token}")
        self.assertIsNotNone(a2_chrome)
        self.assertIn(ask_door.ASK_DRAFTS["A-2"], a2_raw.visible_text)
        self.assertNotIn(ask_door.ASK_DRAFTS["A-1"], a2_raw.visible_text)
        self.assertEqual(a2_raw.links, [])
        self.assertEqual(a2_raw.forms, [])
        self.assertNotIn(story, a2_raw.visible_text)
        self.assertNotIn(OFFICER, a2_raw.visible_text)

        # Verify card-free `access.door_answered` seals match DB and omit `proofed_ref`.
        door_seals = self._q(
            "SELECT card_id, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'access.door_answered' "
            "AND payload->>'request_ref' = %s ORDER BY staging_seq",
            T1,
            tie,
        )
        self.assertEqual(len(door_seals), 2)
        self.assertTrue(all(card is None for card, _ in door_seals))
        self.assertEqual(
            [p["answer_class"] for _, p in door_seals],
            ["proofing_needed", "answered_after_proof"],
        )
        self.assertTrue(all("proofed_ref" not in p for _, p in door_seals))
        self.assertTrue(
            all(p["_actor"] == {"type": "human", "ref": OFFICER} for _, p in door_seals)
        )
        self._assert_zero_ai_and_outbound()

    # ── 2. Tripwire handoff vs calm question + non-fictional campus gate ────
    def test_02_tripwire_handoff_vs_ordinary_question_and_non_fictional_gate(self):
        """Journey A extras: optional tripwire handoff (`POST /ask/report` forwards
        words without re-typing) vs. calm question (no handoff) + non-fictional 404."""
        reports_before = self._q(
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1
        )[0][0]
        hit_words = f"{TRIPWIRE_STORY} [tripwire-handoff]"
        token, rid, _short_ref, r_post = self._file_question(hit_words)
        parsed = _parse_html(r_post.text)

        # Tripwire hit does NOT auto-file a report; deflection leads above link.
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0],
            reports_before,
        )
        self.assertEqual(parsed.h1s, [receipt_door.DEFLECTION_HEADING])
        self.assertLess(
            parsed.visible_text.index(ride_back.SAFETY),
            parsed.visible_text.index(receipt_door.DEFLECTION_HEADING),
        )
        self.assertLess(
            parsed.visible_text.index(receipt_door.DEFLECTION_HEADING),
            parsed.visible_text.index(f"/ask/{token}"),
        )
        self.assertEqual(parsed.forms, [("post", "/ask/report")])
        self.assertEqual(parsed.buttons, [ask_door.CONTROL])
        self.assertEqual(parsed.hidden_inputs, [("words", hit_words)])

        # Pressing "Send this as a report now" forwards her exact words without re-typing.
        self.http.cookies.clear()
        r_rep = self.http.post(
            "/ask/report",
            data={"words": parsed.hidden_inputs[0][1]},
            follow_redirects=False,
        )
        self.assertEqual(r_rep.status_code, 200)
        self._assert_door_policy(r_rep)
        rep_parsed = _parse_html(r_rep.text)
        self.assertIn(ask_door.REPORT_SENT, rep_parsed.visible_text)
        self.assertIn(ask_door.RECEIPT_SAID, rep_parsed.visible_text)
        receipts = RECEIPT_RE.findall(r_rep.text)
        self.assertEqual(len(receipts), 1)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0],
            reports_before + 1,
        )
        [(channel, tier, reporter_ref, stored_text, card_id)] = self._q(
            "SELECT source_channel, verification_tier, reporter_ref, "
            "content_text, card_id::text FROM spine.reports "
            "WHERE tenant_id = %s ORDER BY received_at DESC LIMIT 1",
            T1,
        )
        self.assertEqual((channel, tier, reporter_ref, stored_text), ("member_web", "unverified", None, hit_words))
        self.assertEqual(
            self._q(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND literal = 'redirect.deflection_sealed'",
                T1,
                card_id,
            )[0][0],
            1,
        )
        # Her new receipt opens on GET /r/{receipt} without login.
        r_rcpt = self.http.get(f"/r/{receipts[0]}", follow_redirects=False)
        self.assertEqual(r_rcpt.status_code, 200)
        # Original /ask/{token} remains a separate record request.
        self.assertEqual(
            self._q(
                "SELECT tripwire FROM spine.record_requests "
                "WHERE tenant_id = %s AND request_id = %s",
                T1,
                rid,
            ),
            [(True,)],
        )

        # Non-fictional campus gating (`synthetic = false`) returns 404 safety-line-only.
        reqs_before = self._q(
            "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", T1
        )[0][0]
        self._q("UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s", T1)
        try:
            for label, method, path, data in (
                ("GET /ask", "GET", "/ask", None),
                ("POST /ask", "POST", "/ask", {"words": f"{CALM_STORY} [real]"}),
                ("GET /ask/{token}", "GET", f"/ask/{token}", None),
                ("POST /ask/report", "POST", "/ask/report", {"words": hit_words}),
            ):
                with self.subTest(non_fictional=label):
                    self.http.cookies.clear()
                    resp = self.http.request(
                        method, path, data=data, follow_redirects=False
                    )
                    self.assertEqual(resp.status_code, 404)
                    self._assert_door_policy(resp)
                    p = _parse_html(resp.text)
                    self.assertEqual(p.h1s, [])
                    self.assertIn(ride_back.SAFETY, p.visible_text)
                    self.assertNotIn(receipt_door.NOT_SEATED, p.visible_text)
                    self.assertNotIn(ask_door.ASK_DRAFTS["N-5"], p.visible_text)
                    self.assertEqual(resp.text.count(ride_back.DRAFT_MARK), 1)
            self.assertEqual(
                self._q(
                    "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", T1
                )[0][0],
                reqs_before,
            )
        finally:
            self._q("UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s", T1)
        self._assert_zero_ai_and_outbound()

    # ── 3. Incomplete verification (A-3) & non-record-request (A-4) ─────────
    def test_03_incomplete_verification_not_proved_and_not_a_record_request_reentry(self):
        """Journey B: `not_proved` (A-3) prints unfilled proof slot + 'You can ask
        again' with 0 links/forms and forces re-entering her private story as an
        unlinked fresh request; `not_a_record_request` (A-4) redirects in prose
        only with 0 links and 0 word carry-forward."""
        officer = self._console_login(OFFICER)

        # A-3 (`not_proved`): incomplete / failed verification.
        story = f"{CALM_STORY} [not-proved-reentry]"
        token1, rid1, short_ref1, _ = self._file_question(story)
        r_ans = officer.post(
            f"/api/console/record-requests/{rid1}/answer",
            json={"answer_class": "not_proved"},
        )
        self.assertEqual(r_ans.status_code, 200, r_ans.text)

        _r_a3, a3_raw, a3_chrome = self._open_member_page(f"/ask/{token1}")
        self.assertIsNotNone(a3_chrome)
        self.assertIn(f"Reference: {short_ref1}", a3_raw.visible_text)
        self.assertIn(ask_door.ASK_DRAFTS["A-3"], a3_raw.visible_text)
        for slot in ask_door.SLOTS["A-3"]:
            self.assertIn(slot, a3_raw.visible_text)
        self.assertEqual(a3_raw.links, [], "A-3 says 'You can ask again' but provides 0 links")
        self.assertEqual(a3_raw.forms, [], "A-3 provides 0 forms to resume or amend")

        # Existing request is terminal; seat cannot reopen or re-answer it.
        self.assertEqual(
            officer.post(
                f"/api/console/record-requests/{rid1}/answer",
                json={"answer_class": "proofing_needed"},
            ).status_code,
            409,
        )

        # Asking again with the exact same private story creates an unlinked brand-new request.
        token2, rid2, _short_ref2, _ = self._file_question(story)
        self.assertNotEqual(rid2, rid1)
        self.assertNotEqual(token2, token1)
        [(folded_into, final_class)] = self._q(
            "SELECT folded_into, final_class FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s",
            T1,
            rid2,
        )
        self.assertIsNone(
            folded_into,
            "re-asking after terminal A-3 creates an unlinked row (no prior story carry-forward)",
        )
        self.assertIsNone(final_class)

        # A-4 (`not_a_record_request`): prose redirect with no link and no word carry-forward.
        story_a4 = "The fictional north walkway lamp near Loop Hall has been out since Tuesday."
        token_a4, rid_a4, _short_a4, _ = self._file_question(story_a4)
        self.assertEqual(
            officer.post(
                f"/api/console/record-requests/{rid_a4}/answer",
                json={"answer_class": "not_a_record_request"},
            ).status_code,
            200,
        )
        _r_a4, a4_raw, a4_chrome = self._open_member_page(f"/ask/{token_a4}")
        self.assertIsNotNone(a4_chrome)
        self.assertIn(ask_door.ASK_DRAFTS["A-4"], a4_raw.visible_text)
        self.assertEqual(a4_raw.links, [], "A-4 names 'the report page' with 0 links")
        self.assertEqual(a4_raw.forms, [], "A-4 carries no report handoff form")
        self.assertNotIn(story_a4, a4_raw.visible_text)
        self._assert_zero_ai_and_outbound()

    # ── 4. Unavailable office (0 active shield seats, N-13) & passed (N-11) ─
    def test_04_unavailable_office_zero_shield_seats_and_passed_to_second_person(self):
        """Journey B: zero active shield seats -> POST /ask saves without warning,
        GET /ask/{token} renders N-13 + ROW_14 while nobody can read it; then
        restored seats -> authorized pass to backup (`N-11`) omits `pass_reason`."""
        self._set_operator_active(OFFICER, False)
        self._set_operator_active(BACKUP, False)
        self.addCleanup(self._set_operator_active, OFFICER, True)
        self.addCleanup(self._set_operator_active, BACKUP, True)

        story = f"{CALM_STORY} [no-shield-seat]"
        token, rid, short_ref, r_post = self._file_question(story)
        post_parsed = _parse_html(r_post.text)
        # MISMATCH / GAP: POST /ask confirms filing and shows N-9 with NO warning
        # that zero active shield seats currently exist on campus.
        self.assertIn(ask_door.ASK_DRAFTS["N-9"], post_parsed.visible_text)
        self.assertNotIn(ask_door.ASK_DRAFTS["N-13"], post_parsed.visible_text)

        # Row IS saved in PG18, while deactivated shield seats cannot sign in
        # and non-shield seats get 403 -> nobody can read her words.
        [(stored_words, routed_to, final_class)] = self._q(
            "SELECT words, routed_to, final_class FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s",
            T1,
            rid,
        )
        self.assertEqual((stored_words, routed_to, final_class), (story, "shield_officer", None))
        for handle in (OFFICER, BACKUP):
            self.http.cookies.clear()
            r_login = self.http.post(
                "/api/console/session/login",
                json={"handle": handle, "password": SANDBOX_PW},
            )
            self.assertEqual(r_login.status_code, 401)
        non_shield = self._console_login(NON_SHIELD)
        self.assertEqual(non_shield.get("/api/console/record-requests").status_code, 403)

        # Opening her saved link shows N-13 + ROW_14 (HTML + Chrome).
        _r_n13, n13_raw, n13_chrome = self._open_member_page(f"/ask/{token}")
        self.assertIsNotNone(n13_chrome)
        self.assertIn(f"Reference: {short_ref}", n13_raw.visible_text)
        self.assertIn(ask_door.ASK_DRAFTS["N-13"], n13_raw.visible_text)
        self.assertIn(ask_door.ROW_14, n13_raw.visible_text)
        self.assertNotIn(ask_door.ASK_DRAFTS["N-10"], n13_raw.visible_text)
        self.assertEqual(n13_raw.links, [])
        self.assertEqual(n13_raw.forms, [])

        # Restore shield seats: same link resumes as N-10 without re-entering story.
        self._set_operator_active(OFFICER, True)
        self._set_operator_active(BACKUP, True)
        _r_back, back_raw, _ = self._open_member_page(
            f"/ask/{token}", render_in_chrome=False
        )
        self.assertIn(ask_door.ASK_DRAFTS["N-10"], back_raw.visible_text)

        [(created_before,)] = self._q(
            "SELECT created_at FROM spine.record_requests "
            "WHERE tenant_id = %s AND request_id = %s",
            T1,
            rid,
        )
        officer = self._console_login(OFFICER)
        [item] = [
            x
            for x in officer.get("/api/console/record-requests").json()["requests"]
            if x["request_id"] == rid
        ]
        tie = item["seal_ref"]
        r_pass = officer.post(
            f"/api/console/record-requests/{rid}/pass",
            json={"reason": "may_concern_me"},
        )
        self.assertEqual(r_pass.status_code, 200, r_pass.text)

        # Member page shows N-11; omits pass_reason, seat handles, and words.
        _r_n11, n11_raw, n11_chrome = self._open_member_page(f"/ask/{token}")
        self.assertIsNotNone(n11_chrome)
        self.assertIn(ask_door.ASK_DRAFTS["N-11"], n11_raw.visible_text)
        self.assertNotIn("may_concern_me", n11_raw.visible_text)
        self.assertNotIn(OFFICER, n11_raw.visible_text)
        self.assertNotIn(BACKUP, n11_raw.visible_text)
        self.assertNotIn(story, n11_raw.visible_text)
        self.assertEqual(n11_raw.links, [])
        self.assertEqual(n11_raw.forms, [])

        # DB retains pass_reason + original clock; seal records only passed_to.
        [(routed_after, passed_by, pass_reason, created_after)] = self._q(
            "SELECT routed_to, passed_by, pass_reason, created_at "
            "FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
            T1,
            rid,
        )
        self.assertEqual(
            (routed_after, passed_by, pass_reason, created_after),
            ("shield_backup", OFFICER, "may_concern_me", created_before),
        )
        [(seal_card, seal_payload)] = self._q(
            "SELECT card_id, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'access.door_answered' "
            "AND payload->>'request_ref' = %s",
            T1,
            tie,
        )
        self.assertIsNone(seal_card)
        self.assertEqual(
            seal_payload,
            {
                "scope": "record_request",
                "request_ref": tie,
                "passed_to": "shield_backup",
                "_actor": {"type": "human", "ref": OFFICER},
            },
        )
        # Passing officer cannot answer while active backup exists; backup can.
        self.assertEqual(
            officer.post(
                f"/api/console/record-requests/{rid}/answer",
                json={"answer_class": "proofing_needed"},
            ).status_code,
            409,
        )
        backup = self._console_login(BACKUP)
        self.assertEqual(
            backup.post(
                f"/api/console/record-requests/{rid}/answer",
                json={"answer_class": "proofing_needed"},
            ).status_code,
            200,
        )
        self._assert_zero_ai_and_outbound()

    # ── 5. Real PG18 write/DB 503 unavailability & byte-for-byte N-12 404 ──
    def test_05_write_unavailable_503_and_lost_truncated_link_404(self):
        """Journey B: real PG18 write refusal (503 with ROW_14, no fake link,
        calm words dropped), real DB unreachable (seated-only 503), and
        byte-for-byte N-12 404 across lost/truncated/wrong links."""
        # Part A: real PG18 write failure AFTER synthetic=true is proven (zero mocks).
        reqs_before = self._q(
            "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", T1
        )[0][0]
        self._q("REVOKE INSERT ON spine.record_requests FROM spine_app")
        try:
            calm = f"{CALM_STORY} [write-fault-calm]"
            r_calm_503 = self._ask_submit(calm, expected_status=503)
            p_calm = _parse_html(r_calm_503.text)
            self.assertEqual(p_calm.h1s, [ask_door.ASK_DRAFTS["N-5"]])
            self.assertIn(ride_back.SAFETY, p_calm.visible_text)
            self.assertIn(receipt_door.UNAVAILABLE, p_calm.visible_text)
            self.assertIn(ask_door.ROW_14, p_calm.visible_text)
            self.assertEqual(LINK_RE.findall(r_calm_503.text), [], "no fake saved link")
            self.assertEqual(p_calm.forms, [], "calm 503 drops words and offers no retry form")
            self.assertEqual(p_calm.links, [], "calm 503 offers no link back to /ask")
            self.assertNotIn(calm, html.unescape(r_calm_503.text))

            hit = f"{TRIPWIRE_STORY} [write-fault-hit]"
            r_hit_503 = self._ask_submit(hit, expected_status=503)
            p_hit = _parse_html(r_hit_503.text)
            self.assertEqual(p_hit.h1s, [receipt_door.DEFLECTION_HEADING])
            self.assertIn(receipt_door.UNAVAILABLE, p_hit.visible_text)
            self.assertIn(ask_door.ROW_14, p_hit.visible_text)
            self.assertEqual(LINK_RE.findall(r_hit_503.text), [])
            self.assertEqual(p_hit.forms, [("post", "/ask/report")])
            self.assertEqual(p_hit.hidden_inputs, [("words", hit)])
        finally:
            self._q("GRANT INSERT ON spine.record_requests TO spine_app")
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", T1)[0][0],
            reqs_before,
        )

        # File a genuine request so we can compare real vs. broken links + DB-down.
        token, _rid, _short, _ = self._file_question(f"{CALM_STORY} [link-oracle]")

        # Part B: real DB unreachable BEFORE synthetic=true is proven -> seated-only 503.
        closed_port = _unused_loopback_port()
        dead_dsn = f"postgresql://spine_app:{APP_PW}@127.0.0.1:{closed_port}/postgres"
        os.environ["SPINE_DATABASE_URL"] = dead_dsn
        try:
            bodies = set()
            for method, path, data in (
                ("GET", "/ask", None),
                ("POST", "/ask", {"words": f"{CALM_STORY} [db-down]"}),
                ("POST", "/ask", {"words": f"{TRIPWIRE_STORY} [db-down]"}),
                ("GET", f"/ask/{token}", None),
            ):
                self.http.cookies.clear()
                resp = self.http.request(
                    method, path, data=data, follow_redirects=False
                )
                self.assertEqual(resp.status_code, 503)
                self._assert_door_policy(resp)
                p = _parse_html(resp.text)
                self.assertEqual(p.h1s, [receipt_door.UNAVAILABLE])
                self.assertIn(ride_back.SAFETY, p.visible_text)
                self.assertNotIn("draft", p.visible_text.lower())
                self.assertNotIn(ask_door.ROW_14, p.visible_text)
                self.assertEqual(p.forms, [])
                self.assertEqual(p.links, [])
                bodies.add(resp.content)
            self.assertEqual(len(bodies), 1, "DB-down seated-only 503 must be byte-identical")
        finally:
            os.environ["SPINE_DATABASE_URL"] = self.app_dsn

        # Part C: lost / truncated / flipped / over-long / non-ASCII link -> byte-for-byte N-12 404.
        flipped = ("B" if token[0] != "B" else "C") + token[1:]
        variants = {
            "truncated": token[:-1],
            "flipped": flipped,
            "overlong": token + "A",
            "non_ascii": token[:-1] + "é",
            "unknown_43": "Z" * record_requests.TOKEN_LENGTH,
        }
        responses: dict[str, tuple[int, bytes]] = {}
        for label, bad_token in variants.items():
            r_bad, p_bad, chrome_bad = self._open_member_page(
                f"/ask/{bad_token}",
                expected_status=404,
                render_in_chrome=(label == "truncated"),
            )
            self.assertIn(ask_door.ASK_DRAFTS["N-12"], p_bad.visible_text)
            self.assertEqual(p_bad.links, [], "N-12 offers 0 recovery or /ask links")
            self.assertEqual(p_bad.forms, [])
            if label == "truncated":
                self.assertIsNotNone(chrome_bad)
            responses[label] = (r_bad.status_code, r_bad.content)
        self.assertEqual(
            len(set(responses.values())),
            1,
            "all unknown/truncated/malformed links must return byte-identical N-12 404",
        )
        # Genuine saved link still opens cleanly.
        _r_ok, p_ok, _ = self._open_member_page(f"/ask/{token}", render_in_chrome=False)
        self.assertIn(ask_door.ASK_DRAFTS["N-10"], p_ok.visible_text)
        self._assert_zero_ai_and_outbound()


if __name__ == "__main__":
    unittest.main()
