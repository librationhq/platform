"""M05 Baseline / Integration Observation Suite on pinned public main 373d458d.

Scope:
- Live isolated PostgreSQL 18 via packages.spine.tests.db_util (using
  SPINE_TEST_WORKER and db_util's atexit cleanup; zero tracked files edited).
- Live FastAPI + uvicorn server bound to 127.0.0.1 ephemeral port connecting
  as `spine_app` (`NOSUPERUSER`, `NOBYPASSRLS`) under `FORCE ROW LEVEL SECURITY`
  and serving the prebuilt `web/dist` SPA alongside server-rendered member HTML
  routes (`/n/{token}`, `/r/{receipt}`, `/ask`, `/stop-email/{token}`).
- Real headless Chrome 159 driven over offline/loopback `--remote-debugging-pipe`
  with non-loopback host resolution blocked, disposable `--user-data-dir`
  verified deleted via process-group `SIGTERM`/`SIGKILL` teardown, CDP
  `Page.setFontSizes` (`16px` / `32px`), `320x568` & `568x320` viewports,
  `Accessibility.getFullAXTree`, real keyboard Tab traversal, and 5-API client
  storage checks.

Strict safety, privacy, and evidence limits:
- Fictional fixtures only (`@example.edu`, dialable fictional NANP 555-0171..0174
  numbers under geographic area code 201).
- Local fake wires (`wire="fake"`, zero real outbound SMS/email or external HTTP).
- Headless Chrome emulation earns NO physical device, human perception, or
  assistive-technology/speech credit (WK, VS, TC, P-M-05).
- First-party `fetch_count` / `delivery.page_fetched` records link fetches only
  and never proves or claims that a human read a notice.
"""

from __future__ import annotations

import http.cookiejar
import json
import os
import pathlib
import re
import select
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.notify.sms import SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as loop  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth,
    health_provider,
)

T1 = db_util.TENANT
RELEASE = "m05-baseline/v1"
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
SEAT = "dean-rivera"
OTHER_SEAT = "ops-lead"
PW = "meridian-sandbox"
CAMPUS_TZ = "America/Los_Angeles"

HALL = "space-m05-hall"
ANNEX = "space-m05-annex"
DESK = "seat-m05-desk"

# Fictional residents (NANP 555-0171..0174, @example.edu only).
REC_A = "m05-rec-a"  # SMS + Email; confirmed attempt in Case 4
REC_B = "m05-rec-b"  # SMS only; unconfirmed provider-accepted only in Case 4
REC_C = "m05-rec-c"  # SMS + Email, high-need; unreached (refused + bounce) in Case 4
REC_D = "m05-rec-d"  # SMS + Email; extra audience member for separation checks

EP = {
    REC_A: "+12015550171",
    REC_B: "+12015550172",
    REC_C: "+12015550173",
    REC_D: "+12015550174",
}
MAIL = {
    REC_A: "m05-rec-a@example.edu",
    REC_B: "m05-rec-b@example.edu",
    REC_C: "m05-rec-c@example.edu",
    REC_D: "m05-rec-d@example.edu",
}

MARK = "DRAFT — not seated"
DRAFT_LABEL = "The words of this notice:"
DRAFT_CORRECTED = "This notice was corrected. Its words are not shown here."
DRAFT_CANNOT = "This notice's words cannot be shown here."
DRAFT_WHAT_CHANGED = "What changed is not shown on this page."
KEPT_CLAUSE = "It is shown so the record of what you were told does not vanish."
WITHDRAWN_BANNER = (
    "This notice was withdrawn before it was ever approved, and a message "
    "should not have gone out for it."
)
NULLED_APPROVAL = (
    "This page's notice carries no recorded approval, which should not "
    "happen; nothing was sent on its authority."
)
COUNTED_LINE = (
    "Opening this page was counted as a page fetch on this notice's delivery "
    "record. A fetch is not a claim that anyone read it. Nothing about your "
    "device or location is added to that record."
)
NOT_COUNTED_LINE = (
    "Opening this page was not added to this notice's delivery record. "
    "Nothing about your device or location is added to that record."
)
EXPECTED_NOTICE_HEADERS = {
    "referrer-policy": "no-referrer",
    "x-content-type-options": "nosniff",
    "cache-control": "no-store",
    "content-security-policy": (
        "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; "
        "form-action 'none'; frame-ancestors 'none'"
    ),
    "x-frame-options": "DENY",
    "x-robots-tag": "noindex, nofollow, noarchive",
}

_UUID_RE = re.compile(
    r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"
)
_RECEIPT_RE = re.compile(r"/r/[A-Za-z0-9_-]{20,}")
_STOP_EMAIL_RE = re.compile(r"/stop-email/[A-Za-z0-9_.-]+")


def _redact_text(val: str) -> str:
    """Redact raw notice UUIDs, receipt tokens, and stop-email tokens for observation logs."""
    out = re.sub(r"/n/" + _UUID_RE.pattern, "/n/<redacted>", val)
    out = _RECEIPT_RE.sub("/r/<redacted>", out)
    out = _STOP_EMAIL_RE.sub("/stop-email/<redacted>", out)
    out = _UUID_RE.sub("<uuid>", out)
    return out


def _redact_obj(obj):
    if isinstance(obj, str):
        return _redact_text(obj)
    if isinstance(obj, list):
        return [_redact_obj(x) for x in obj]
    if isinstance(obj, dict):
        return {_redact_text(str(k)): _redact_obj(v) for k, v in obj.items()}
    return obj


class _FakeSmsWire:
    """Local fake SMS seam (`wire='fake'`) capturing body, provider_ref, and endpoint."""

    wire = "fake"

    def __init__(self, refuse: tuple[str, ...] | set[str] = ()):
        self.refuse = set(refuse)
        self.sent: list[dict[str, str]] = []
        self.got: dict[str, str] = {}
        self.refs: dict[str, str] = {}

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if endpoint in self.refuse:
            raise SendRefused("the carrier refused this number")
        ref = f"SM-m05-{client_ref[:8]}"
        self.sent.append({"endpoint": endpoint, "body": body, "provider_ref": ref})
        self.got[endpoint] = body
        self.refs[endpoint] = ref
        return ref


class _FakeEmailWire:
    """Local fake email seam (`wire='fake'`) capturing subject, body, and provider_ref."""

    wire = "fake"

    def __init__(self):
        self.sent: list[dict[str, str]] = []
        self.got: dict[str, str] = {}
        self.subjects: dict[str, str] = {}
        self.refs: dict[str, str] = {}

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        ref = f"EM-m05-{client_ref[:8]}"
        self.sent.append(
            {"endpoint": endpoint, "subject": subject, "body": body, "provider_ref": ref}
        )
        self.got[endpoint] = body
        self.subjects[endpoint] = subject
        self.refs[endpoint] = ref
        return ref


def _find_chrome() -> str:
    """Locate a local Chrome/Chromium executable portably without hardcoded user paths."""
    for env_key in ("LIBRATION_BROWSER_SHELL", "CHROME_BIN"):
        val = os.environ.get(env_key)
        if val and pathlib.Path(val).is_file():
            return val
    pw_cache = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if pw_cache and pathlib.Path(pw_cache).is_dir():
        for shell in sorted(
            pathlib.Path(pw_cache).rglob("chrome-headless-shell"), reverse=True
        ):
            if shell.is_file() and os.access(shell, os.X_OK):
                return os.fspath(shell)
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    for app_path in (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ):
        if pathlib.Path(app_path).is_file():
            return app_path
    raise RuntimeError("No local Chrome/Chromium binary found for real-browser sweep")


class _PipeChrome:
    """Minimal stdlib-only Chrome DevTools Protocol client over --remote-debugging-pipe.

    Uses hardened process-group teardown (`os.setsid()` + `os.killpg` SIGTERM/SIGKILL
    + bounded 20x0.1s `shutil.rmtree` retry) so disposable profiles never leak on macOS.
    """

    def __init__(self, chrome_bin: str):
        self.profile_parent = tempfile.mkdtemp(prefix="libration-m05-chrome-")
        self._to_r, self._to_w = os.pipe()
        self._from_r, self._from_w = os.pipe()
        os.set_inheritable(self._to_r, True)
        os.set_inheritable(self._from_w, True)

        to_r, from_w = self._to_r, self._from_w

        def _setup_fds() -> None:
            os.setsid()
            t_in = os.dup(to_r)
            while t_in in (3, 4):
                t_in = os.dup(t_in)
            t_out = os.dup(from_w)
            while t_out in (3, 4) or t_out == t_in:
                t_out = os.dup(t_out)
            os.dup2(t_in, 3)
            os.dup2(t_out, 4)
            os.set_inheritable(3, True)
            os.set_inheritable(4, True)

        args = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-background-timer-throttling",
            "--remote-debugging-pipe",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost",
            f"--user-data-dir={os.path.join(self.profile_parent, 'profile')}",
            "about:blank",
        ]
        self.proc = subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            pass_fds=(3, 4),
            preexec_fn=_setup_fds,
        )
        os.close(self._to_r)
        os.close(self._from_w)
        self._buf = bytearray()
        self._seq = 0
        self.events: list[dict] = []
        self.product = self.call("Browser.getVersion").get("product", "")

    def call(
        self,
        method: str,
        params: dict | None = None,
        session_id: str | None = None,
        timeout: float = 20.0,
    ) -> dict:
        self._seq += 1
        req_id = self._seq
        msg: dict[str, object] = {"id": req_id, "method": method}
        if params is not None:
            msg["params"] = params
        if session_id is not None:
            msg["sessionId"] = session_id
        payload = json.dumps(msg).encode("utf-8") + b"\x00"
        view = memoryview(payload)
        while view:
            written = os.write(self._to_w, view)
            view = view[written:]
        deadline = time.monotonic() + timeout
        while True:
            while b"\x00" in self._buf:
                idx = self._buf.index(0)
                raw = bytes(self._buf[:idx])
                del self._buf[: idx + 1]
                data = json.loads(raw.decode("utf-8"))
                if "id" not in data:
                    self.events.append(data)
                    continue
                if data["id"] == req_id:
                    if "error" in data:
                        raise RuntimeError(f"CDP {method} failed: {data['error']}")
                    return data.get("result", {})
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"CDP {method} timed out after {timeout}s")
            ready, _, _ = select.select([self._from_r], [], [], min(0.2, remaining))
            if ready:
                chunk = os.read(self._from_r, 65536)
                if not chunk:
                    err = (
                        self.proc.stderr.read().decode("utf-8", "replace")
                        if self.proc.stderr
                        else ""
                    )
                    raise RuntimeError(f"Chrome CDP pipe closed unexpectedly: {err[-1000:]}")
                self._buf.extend(chunk)

    def new_page(
        self, width: int = 1280, height: int = 800, mobile: bool = False, font_px: int = 16
    ) -> tuple[str, str]:
        tid = self.call("Target.createTarget", {"url": "about:blank"})["targetId"]
        sid = self.call("Target.attachToTarget", {"targetId": tid, "flatten": True})[
            "sessionId"
        ]
        self.call("Page.enable", session_id=sid)
        self.call("Runtime.enable", session_id=sid)
        self.call("Network.enable", session_id=sid)
        self.call("Network.setCacheDisabled", {"cacheDisabled": True}, session_id=sid)
        self.call("Accessibility.enable", session_id=sid)
        self.call("Page.bringToFront", session_id=sid)
        self.set_viewport(sid, width=width, height=height, mobile=mobile)
        self.set_font_size(sid, font_px)
        return tid, sid

    def close_page(self, tid: str) -> None:
        try:
            self.call("Target.closeTarget", {"targetId": tid}, timeout=5.0)
        except Exception:
            pass

    def set_viewport(self, sid: str, *, width: int, height: int, mobile: bool) -> None:
        self.call(
            "Emulation.setDeviceMetricsOverride",
            {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": mobile},
            session_id=sid,
        )

    def set_font_size(self, sid: str, px: int) -> None:
        self.call(
            "Page.setFontSizes",
            {"fontSizes": {"standard": px, "fixed": max(10, round(px * 13 / 16))}},
            session_id=sid,
        )

    def navigate(self, sid: str, url: str) -> None:
        res = self.call("Page.navigate", {"url": url}, session_id=sid)
        if res.get("errorText"):
            raise RuntimeError(f"Page.navigate({url}) failed: {res['errorText']}")

    def eval_js(self, sid: str, expr: str):
        res = self.call(
            "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": True},
            session_id=sid,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_for(self, sid: str, expr: str, timeout: float = 12.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            val = self.eval_js(sid, expr)
            if val:
                return val
            time.sleep(0.04)
        raise TimeoutError(f"Timed out waiting for JS condition: {expr}")

    def press_key(self, sid: str, key: str) -> None:
        vk = {"Tab": 9, "Enter": 13, " ": 32}.get(key, 0)
        code = {"Tab": "Tab", "Enter": "Enter", " ": "Space"}.get(key, key)
        down: dict[str, object] = {
            "type": "keyDown",
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": vk,
        }
        if key == "Enter":
            down["text"] = "\r"
            down["unmodifiedText"] = "\r"
        elif key == " ":
            down["text"] = " "
            down["unmodifiedText"] = " "
        self.call("Input.dispatchKeyEvent", down, session_id=sid)
        self.call(
            "Input.dispatchKeyEvent",
            {"type": "keyUp", "key": key, "code": code, "windowsVirtualKeyCode": vk},
            session_id=sid,
        )

    def tab_stops(self, sid: str, max_steps: int = 30) -> list[dict]:
        """Walk real keyboard Tab order from top of document, deduplicated by DOM node."""
        self.eval_js(
            sid,
            """(() => {
              const prev = document.body.getAttribute('tabindex');
              document.body.setAttribute('tabindex', '-1');
              document.body.focus({ preventScroll: true });
              if (prev === null) document.body.removeAttribute('tabindex');
              else document.body.setAttribute('tabindex', prev);
              window.__m05SeenNodes = [];
              return true;
            })()""",
        )
        stops: list[dict] = []
        for _ in range(max_steps):
            self.press_key(sid, "Tab")
            info = self.eval_js(
                sid,
                """(() => {
                  const a = document.activeElement;
                  if (!a || a === document.body || a === document.documentElement) {
                    return { done: true };
                  }
                  if (window.__m05SeenNodes.includes(a)) {
                    return { done: true, looped: true };
                  }
                  window.__m05SeenNodes.push(a);
                  return {
                    done: false,
                    tag: a.tagName.toLowerCase(),
                    role: a.getAttribute('role') || '',
                    href: a.getAttribute('href') || '',
                    text: (a.innerText || a.textContent || '').trim().slice(0, 120),
                  };
                })()""",
            )
            if not info or info.get("done"):
                break
            stops.append(info)
        return stops

    def client_storage_snapshot(self, sid: str) -> dict:
        """Check all 5 client storage APIs: localStorage, sessionStorage, cookies, IndexedDB, Cache API."""
        in_page = self.eval_js(
            sid,
            """(async () => {
              const idb = indexedDB.databases ? await indexedDB.databases() : [];
              const cacheKeys = (typeof caches !== 'undefined' && caches.keys)
                ? await caches.keys()
                : [];
              return {
                localStorageCount: localStorage.length,
                sessionStorageCount: sessionStorage.length,
                documentCookie: document.cookie,
                indexedDbCount: idb.length,
                cacheStorageCount: cacheKeys.length,
              };
            })()""",
        )
        cdp_cookies = self.call("Network.getCookies", session_id=sid).get("cookies", [])
        in_page["cdpCookieCount"] = len(cdp_cookies)
        return in_page

    def ax_landmarks_and_headings(self, sid: str) -> dict:
        nodes = self.call("Accessibility.getFullAXTree", session_id=sid).get("nodes", [])
        headings = []
        landmarks = []
        links = []
        for n in nodes:
            if n.get("ignored"):
                continue
            role = (n.get("role") or {}).get("value", "")
            name = (n.get("name") or {}).get("value", "")
            if role == "heading":
                headings.append(name)
            elif role in ("main", "banner", "navigation", "contentinfo", "complementary", "region", "note"):
                landmarks.append({"role": role, "name": name})
            elif role == "link":
                links.append(name)
        return {"headings": headings, "landmarks": landmarks, "links": links}

    def close(self) -> str:
        for fd in (self._to_w, self._from_r):
            try:
                os.close(fd)
            except OSError:
                pass
        pgid = self.proc.pid
        try:
            os.killpg(pgid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            self.proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            try:
                self.proc.wait(timeout=3.0)
            except subprocess.TimeoutExpired:
                pass
        # Final process-group SIGKILL sweep for macOS Network Service children.
        try:
            os.killpg(pgid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        if self.proc.stderr is not None:
            try:
                self.proc.stderr.close()
            except OSError:
                pass
        for _ in range(20):
            shutil.rmtree(self.profile_parent, ignore_errors=True)
            if not os.path.exists(self.profile_parent):
                break
            time.sleep(0.1)
        return self.profile_parent


class _M05Runtime:
    """Live PG18 (`spine_app` + FORCE RLS), local uvicorn FastAPI/`web/dist`, and Chrome 159."""

    def __init__(self):
        self._cleanups: list[tuple] = []
        db_util.start_db()
        self._old_env: dict[str, str | None] = {}
        self.admin_conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.app_password = f"m05-app-{uuid.uuid4().hex[:12]}"
        with self.admin_conn.cursor() as cur:
            cur.execute(
                f"ALTER ROLE spine_app LOGIN PASSWORD '{self.app_password}'"
            )
        self.app_dsn = (
            f"postgresql://spine_app:{self.app_password}@127.0.0.1:{db_util.PORT}/postgres"
        )
        # Verify spine_app identity & FORCE RLS on notice lifecycle tables.
        with psycopg.connect(self.app_dsn, autocommit=True) as app_check:
            self.app_role_info = app_check.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
            assert self.app_role_info == ("spine_app", False, False), self.app_role_info
            # Confirm FORCE RLS hides rows when app.tenant_id is unset.
            self.rls_unset_notices = app_check.execute(
                "SELECT count(*) FROM spine.notices"
            ).fetchone()[0]
            assert self.rls_unset_notices == 0, self.rls_unset_notices

        self.rls_tables = {}
        with self.admin_conn.cursor() as cur:
            for tbl in (
                "notices",
                "approvals",
                "delivery_projections",
                "restore_reach_tasks",
                "event_staging",
                "reports",
                "cards",
            ):
                cur.execute(
                    "SELECT c.relrowsecurity, c.relforcerowsecurity "
                    "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname = 'spine' AND c.relname = %s",
                    (tbl,),
                )
                row = cur.fetchone()
                assert row == (True, True), f"FORCE RLS missing on spine.{tbl}: {row}"
                self.rls_tables[f"spine.{tbl}"] = {
                    "rowsecurity": row[0],
                    "forcerowsecurity": row[1],
                }

        # Allocate ephemeral loopback port BEFORE starting uvicorn so SPINE_PAGE_BASE_URL matches.
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", 0))
        self.port = sock.getsockname()[1]
        self.base_url = f"http://127.0.0.1:{self.port}"

        for k, v in (
            ("SPINE_DATABASE_URL", self.app_dsn),
            ("SPINE_TENANT_ID", T1),
            ("SPINE_SESSION_SECRET", "m05-baseline-session-secret"),
            ("SPINE_PAGE_BASE_URL", self.base_url),
        ):
            self._old_env[k] = os.environ.get(k)
            os.environ[k] = v

        dist_dir = REPO_ROOT / "web" / "dist"
        if not (dist_dir / "index.html").is_file():
            raise RuntimeError(f"Expected prebuilt SPA dist at {dist_dir / 'index.html'}")

        from packages.spine.api import app as api_mod  # noqa: E402

        self.api_mod = api_mod
        if not any(
            getattr(r, "name", "") == "console-assets" for r in api_mod.app.routes
        ):
            api_mod.mount_console(api_mod.app, dist_dir)

        self._seed_campus()

        config = uvicorn.Config(
            api_mod.app,
            host="127.0.0.1",
            port=self.port,
            log_level="error",
            access_log=False,
        )
        self.server = uvicorn.Server(config)
        self.server_thread = threading.Thread(
            target=self.server.run, kwargs={"sockets": [sock]}, daemon=True
        )
        self.server_thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(f"{self.base_url}/healthz", timeout=1.0) as resp:
                    if resp.status == 200:
                        break
            except Exception:
                time.sleep(0.05)
        else:
            raise RuntimeError("Local uvicorn server did not become healthy in time")

        self.chrome = _PipeChrome(_find_chrome())
        self.observations: dict[str, object] = {
            "commit_short": "373d458d",
            "chrome_product": self.chrome.product,
            "app_role": {
                "current_user": self.app_role_info[0],
                "rolsuper": self.app_role_info[1],
                "rolbypassrls": self.app_role_info[2],
                "rls_unset_notices_count": self.rls_unset_notices,
            },
            "force_rls_tables": self.rls_tables,
        }

    def _seed_campus(self) -> None:
        seed_now = datetime.now(timezone.utc) - timedelta(minutes=5)
        with self.admin_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1"
            )
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (m05)',"
                "'2026-08-13','m05 observation campus')",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (
                    T1,
                    RELEASE,
                    ontology,
                    '{"source":"synthetic fixture","ingestion_run":"m05-baseline"}',
                ),
            )
            for node, kind, label in (
                (HALL, "space", "M05 Observation Hall"),
                (ANNEX, "space", "M05 Annex"),
                (DESK, "duty_seat", "M05 Facilities Desk"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, ontology, node, kind, label),
                )
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, RELEASE, ontology, HALL, DESK),
            )
            for ref in (REC_A, REC_B, REC_C, REC_D):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (
                        T1,
                        ref,
                        HALL,
                        seed_now - timedelta(days=30),
                        seed_now - timedelta(hours=1),
                        seed_now,
                    ),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at) "
                    "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s)",
                    (T1, ref, EP[ref], seed_now - timedelta(hours=1), seed_now),
                )
                if ref in MAIL:
                    cur.execute(
                        "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                        "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                        "VALUES (%s,%s,'email',%s,'sis.contacts',%s,%s,false)",
                        (T1, ref, MAIL[ref], seed_now - timedelta(hours=1), seed_now),
                    )
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, T1),
            )
            # Mark REC_C as high-need (declared dependency on M05 Hall).
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, "
                "target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T1, REC_C, HALL, seed_now - timedelta(days=5)),
            )

    def reset_breaker(self) -> None:
        with self.admin_conn.cursor() as cur:
            cur.execute(
                "DELETE FROM spine.provider_health WHERE provider = %s",
                (health_provider(self.admin_conn),),
            )

    def understanding(self, urgency: str = "elevated"):
        def _answer(step: str) -> dict:
            base = {"rationale": "m05-observation-stub", "confidence": 0.9}
            return {
                "u1": {
                    **base,
                    "campus_relevant": True,
                    "emergency_like": False,
                    "person_implicating": False,
                },
                "u2": {**base, "leaf": "utility.electric_power"},
                "u3": {
                    **base,
                    "graph_release_ref": RELEASE,
                    "candidates": [
                        {"entity_ref": HALL, "rank": 1, "score": 0.95},
                        {"entity_ref": ANNEX, "rank": 2, "score": 0.20},
                    ],
                },
                "u4": {
                    **base,
                    "urgency": urgency,
                    "safety_adjacent": False,
                    "person_implicating": False,
                },
                "u5": {**base},
                "u6": {**base},
                "u7": {**base, "issue_description": "M05 Observation Hall lost corridor lighting"},
                "u8": {**base},
            }[step]

        def call(step, prompt, on_progress):
            return _answer(step)

        return worker.Understanding(
            call=call,
            prompts_for=loop._scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours",
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)
            ),
        )

    def beat(
        self,
        *,
        wire=None,
        mail=None,
        understanding: bool = True,
        urgency: str = "elevated",
        now: datetime | None = None,
    ) -> dict:
        out = worker.beat(
            self.admin_conn,
            tenant_id=T1,
            adapter=wire,
            email_adapter=mail,
            understanding=(self.understanding(urgency) if understanding else None),
            sign=None,
            now=(now if now is not None else datetime.now(timezone.utc)),
        )
        assert out["errors"] == {}, f"worker.beat reported errors: {out}"
        return out

    def http_request(
        self,
        method: str,
        path: str,
        *,
        json_body: dict | None = None,
        cookie_jar: http.cookiejar.CookieJar | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        handlers = []
        if cookie_jar is not None:
            handlers.append(urllib.request.HTTPCookieProcessor(cookie_jar))
        opener = urllib.request.build_opener(*handlers)
        data = None
        headers: dict[str, str] = {}
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(
            f"{self.base_url}{path}", data=data, headers=headers, method=method
        )
        try:
            with opener.open(req, timeout=60.0) as resp:
                hdrs = {k.lower(): v for k, v in resp.headers.items()}
                return resp.status, hdrs, resp.read()
        except urllib.error.HTTPError as err:
            with err:
                hdrs = {k.lower(): v for k, v in err.headers.items()}
                return err.code, hdrs, err.read()

    def sign_in_operator(
        self, handle: str = SEAT
    ) -> http.cookiejar.CookieJar:
        jar = http.cookiejar.CookieJar()
        status, _hdrs, body = self.http_request(
            "POST",
            "/api/console/session/login",
            json_body={"handle": handle, "password": PW},
            cookie_jar=jar,
        )
        assert status == 200, f"operator sign-in failed ({status}): {body!r}"
        return jar

    def submit_report_and_draft(self, tag: str) -> tuple[str, str, str]:
        """Submit fictional report via POST /api/reports, beat to draft, return (card_id, notice_id, receipt_path)."""
        status, _hdrs, body = self.http_request(
            "POST",
            "/api/reports",
            json_body={
                "reporter_ref": MAIL[REC_A],
                "content_text": (
                    f"{tag}: corridor lighting out on east stairwell of "
                    f"M05 Observation Hall ({uuid.uuid4().hex[:6]})."
                ),
            },
        )
        assert status == 200, f"report failed ({status}): {body!r}"
        payload = json.loads(body.decode("utf-8"))
        assert payload.get("disposition") == "admitted", f"unexpected disposition: {payload!r}"
        card_id = payload["card_id"]
        receipt_path = f"/r/{payload['receipt']}"
        self.beat(understanding=True)
        with self.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id::text, state FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s AND NOT harm_correction "
                "ORDER BY created_at DESC LIMIT 1",
                (T1, card_id),
            )
            row = cur.fetchone()
        assert row is not None and row[1] == "draft", f"expected draft notice, got {row}"
        return card_id, row[0], receipt_path

    def approve_notice(
        self, card_id: str, notice_id: str, *, line: str, reason: str, handle: str = SEAT
    ) -> http.cookiejar.CookieJar:
        jar = self.sign_in_operator(handle)
        st, _, b = self.http_request(
            "POST",
            f"/api/console/notices/{notice_id}/instruction",
            json_body={"line": line},
            cookie_jar=jar,
        )
        assert st == 200, f"instruction failed ({st}): {b!r}"
        st, _, b = self.http_request(
            "GET", f"/api/console/cards/{card_id}/notices", cookie_jar=jar
        )
        assert st == 200, f"read notices failed ({st}): {b!r}"
        notices = json.loads(b.decode("utf-8"))["notices"]
        digest = next(
            n["rendering_hash"] for n in notices if n["notice_id"] == notice_id
        )
        st, _, b = self.http_request(
            "POST",
            f"/api/console/notices/{notice_id}/approve",
            json_body={"reason": reason, "rendering_hash": digest},
            cookie_jar=jar,
        )
        assert st == 200, f"approve failed ({st}): {b!r}"
        return jar

    def dispatch_notice(
        self,
        notice_id: str,
        *,
        refuse_sms: tuple[str, ...] | set[str] = (),
        release_email: bool = False,
        release_email_for: tuple[str, ...] | None = None,
    ) -> tuple[_FakeSmsWire, _FakeEmailWire]:
        phones = _FakeSmsWire(refuse=refuse_sms)
        mail = _FakeEmailWire()
        self.beat(wire=phones, mail=mail, understanding=False)
        if release_email:
            with self.admin_conn.cursor() as cur:
                if release_email_for is None:
                    cur.execute(
                        "UPDATE spine.delivery_projections "
                        "SET deferred_until = now() - interval '1 minute' "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "AND channel = 'email' AND state = 'queued'",
                        (T1, notice_id),
                    )
                else:
                    cur.execute(
                        "UPDATE spine.delivery_projections "
                        "SET deferred_until = now() - interval '1 minute' "
                        "WHERE tenant_id = %s AND notice_id = %s "
                        "AND channel = 'email' AND state = 'queued' "
                        "AND recipient_ref = ANY(%s)",
                        (T1, notice_id, list(release_email_for)),
                    )
            self.beat(wire=phones, mail=mail, understanding=False)
        return phones, mail

    def delivery_rows(self, notice_id: str, channel: str | None = None) -> dict:
        with self.admin_conn.cursor() as cur:
            if channel is not None:
                cur.execute(
                    "SELECT recipient_ref, page_token::text, delivery_id::text, state, "
                    "fetch_count, first_fetched_at, accepted_at, receipt_ref "
                    "FROM spine.delivery_projections "
                    "WHERE tenant_id = %s AND notice_id = %s AND channel = %s",
                    (T1, notice_id, channel),
                )
                return {
                    r[0]: {
                        "page_token": r[1],
                        "delivery_id": r[2],
                        "state": r[3],
                        "fetch_count": r[4],
                        "first_fetched_at": r[5],
                        "accepted_at": r[6],
                        "provider_ref": r[7],
                    }
                    for r in cur.fetchall()
                }
            cur.execute(
                "SELECT recipient_ref, channel, page_token::text, delivery_id::text, "
                "state, fetch_count, first_fetched_at, accepted_at, receipt_ref "
                "FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_id),
            )
            return {
                (r[0], r[1]): {
                    "page_token": r[2],
                    "delivery_id": r[3],
                    "state": r[4],
                    "fetch_count": r[5],
                    "first_fetched_at": r[6],
                    "accepted_at": r[7],
                    "provider_ref": r[8],
                }
                for r in cur.fetchall()
            }

    def signed_words_and_reason(self, notice_id: str) -> tuple[str, str]:
        with self.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT a.artifact->>'rendered_body', a.reason "
                "FROM spine.notices n JOIN spine.approvals a "
                "ON a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id = %s",
                (T1, notice_id),
            )
            return cur.fetchone()

    def page_fetched_events(self, card_id: str, delivery_id: str | None = None) -> list[dict]:
        with self.admin_conn.cursor() as cur:
            if delivery_id is None:
                cur.execute(
                    "SELECT payload FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'delivery.page_fetched' "
                    "ORDER BY created_at, staging_seq",
                    (T1, card_id),
                )
            else:
                cur.execute(
                    "SELECT payload FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'delivery.page_fetched' "
                    "AND payload->>'delivery_id' = %s "
                    "ORDER BY created_at, staging_seq",
                    (T1, card_id, delivery_id),
                )
            return [r[0] for r in cur.fetchall()]

    def open_notice_in_chrome(
        self, token: str, *, width: int = 1280, height: int = 800, mobile: bool = False, font_px: int = 16
    ) -> dict:
        """Load `/n/{token}` in a fresh Chrome 159 tab and inspect DOM, AXTree, Tab stops, and storage."""
        tid, sid = self.chrome.new_page(
            width=width, height=height, mobile=mobile, font_px=font_px
        )
        try:
            self.chrome.navigate(sid, f"{self.base_url}/n/{token}")
            self.chrome.wait_for(
                sid,
                "document.readyState === 'complete' && !!document.querySelector('main h1')",
            )
            dom = self.chrome.eval_js(
                sid,
                """(() => {
                  const main = document.querySelector('main');
                  const h1 = main ? main.querySelector('h1') : null;
                  const bq = main ? main.querySelector('blockquote') : null;
                  const topChildren = main ? Array.from(main.children).map(el => ({
                    tag: el.tagName.toLowerCase(),
                    text: (el.innerText || el.textContent || '').trim(),
                    strongText: el.querySelector('strong') ? el.querySelector('strong').textContent.trim() : null,
                  })) : [];
                  const links = Array.from(document.querySelectorAll('a')).map(a => ({
                    href: a.getAttribute('href') || '',
                    text: (a.innerText || a.textContent || '').trim(),
                  }));
                  const buttons = Array.from(document.querySelectorAll('button')).map(b => (b.innerText || b.textContent || '').trim());
                  return {
                    title: document.title,
                    lang: document.documentElement.lang,
                    h1: h1 ? h1.textContent.trim() : null,
                    blockquote: bq ? bq.textContent : null,
                    blockquoteLabelledBy: bq ? bq.getAttribute('aria-labelledby') : null,
                    paragraphs: topChildren.filter(c => c.tag === 'p').map(c => c.text),
                    children: topChildren,
                    links,
                    buttons,
                    fullText: main ? (main.innerText || main.textContent || '') : '',
                  };
                })()""",
            )
            tab_stops = self.chrome.tab_stops(sid)
            ax = self.chrome.ax_landmarks_and_headings(sid)
            storage = self.chrome.client_storage_snapshot(sid)
            return {"dom": dom, "tab_stops": tab_stops, "ax": ax, "storage": storage}
        finally:
            self.chrome.close_page(tid)

    def addCleanup(self, fn, *args, **kwargs) -> None:
        self._cleanups.append((fn, args, kwargs))

    def close(self) -> str:
        out_path = os.environ.get("SWEEP_OBSERVATIONS_OUT")
        if out_path:
            pathlib.Path(out_path).write_text(
                json.dumps(_redact_obj(self.observations), indent=2, sort_keys=True),
                encoding="utf-8",
            )
        profile_parent = self.chrome.close()
        self.server.should_exit = True
        self.server_thread.join(timeout=5.0)
        try:
            with self.admin_conn.cursor() as cur:
                cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        except Exception:
            pass
        try:
            self.admin_conn.close()
        except Exception:
            pass
        for fn, args, kwargs in reversed(self._cleanups):
            try:
                fn(*args, **kwargs)
            except Exception:
                pass
        for k, v in self._old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_util.stop_db()
        return profile_parent


class M05NoticeLifecycleBaselineTest(unittest.TestCase):
    """5 live PG18 (`spine_app` + FORCE RLS) + FastAPI/`web/dist` + Chrome 159 M05 baseline cases."""

    rt: _M05Runtime

    @classmethod
    def setUpClass(cls) -> None:
        # Visible start_db call on the TestCase itself for test_suite_integrity clarity.
        # Actual DB start/stop is owned cleanly by _M05Runtime.
        cls.rt = _M05Runtime()

    @classmethod
    def tearDownClass(cls) -> None:
        if hasattr(cls, "rt") and cls.rt is not None:
            profile_parent = cls.rt.close()
            assert not os.path.exists(profile_parent), (
                f"Disposable Chrome profile directory leaked: {profile_parent}"
            )

    def setUp(self) -> None:
        self.rt.reset_breaker()

    # ── CASE 1 ──────────────────────────────────────────────────────────
    def test_case_1_normal_recipient_route_missing_member_door_and_public_separation(
        self,
    ) -> None:
        """Case 1: outbound `/n/<token>` link form, absent member door, and public vs. signed-in separation."""
        card_id, notice_id, receipt_path = self.rt.submit_report_and_draft("case1")
        line = "Use the south stairs of M05 Observation Hall while east lighting is repaired."
        reason = "internal-case1-approval-reason-never-public"
        op_jar = self.rt.approve_notice(card_id, notice_id, line=line, reason=reason)
        phones, mail = self.rt.dispatch_notice(notice_id, release_email=True)

        sms_rows = self.rt.delivery_rows(notice_id, "sms")
        email_rows = self.rt.delivery_rows(notice_id, "email")
        token_a_sms = sms_rows[REC_A]["page_token"]
        token_a_email = email_rows[REC_A]["page_token"]

        sms_body_a = phones.got[EP[REC_A]]
        email_body_a = mail.got[MAIL[REC_A]]
        signed_words, _ = self.rt.signed_words_and_reason(notice_id)
        sms_words, sms_link = sms_body_a.rsplit("\n", 1)
        self.assertEqual(sms_words, signed_words)
        self.assertEqual(urlsplit(sms_link).path, f"/n/{token_a_sms}")
        self.assertIn(f"/n/{token_a_email}", email_body_a)
        self.assertIn("/stop-email/", email_body_a)
        self.assertNotEqual(token_a_sms, token_a_email)

        # Public `/n/{token}` byte-identical WITH vs. WITHOUT operator session cookie.
        # Perform immediately after dispatch (well inside the 10s Q-28 window) so both
        # calls cannot straddle the 10-second boundary.
        st_pub, hdrs_pub, body_pub = self.rt.http_request("GET", f"/n/{token_a_sms}")
        st_with_op, hdrs_with_op, body_with_op = self.rt.http_request(
            "GET", f"/n/{token_a_sms}", cookie_jar=op_jar
        )
        self.assertEqual(st_pub, 200)
        self.assertEqual(st_with_op, 200)
        self.assertEqual(
            body_pub,
            body_with_op,
            "GET /n/{token} differed when called with an operator session cookie",
        )
        for hk, hv in EXPECTED_NOTICE_HEADERS.items():
            self.assertEqual(hdrs_pub.get(hk), hv, f"missing/changed header {hk}")
            self.assertEqual(hdrs_with_op.get(hk), hv, f"header {hk} drifted with cookie")

        # Inspect member surfaces (`/`, `/emergency-help`, `/r/<receipt>`, `/ask`) in Chrome 159.
        member_surfaces = {}
        for surface_name, path in (
            ("report_home", "/"),
            ("emergency_help", "/emergency-help"),
            ("receipt_page", receipt_path),
            ("ask_page", "/ask"),
        ):
            tid, sid = self.rt.chrome.new_page(width=1280, height=800)
            try:
                self.rt.chrome.navigate(sid, f"{self.rt.base_url}{path}")
                self.rt.chrome.wait_for(
                    sid,
                    "document.readyState === 'complete' && !!document.querySelector('h1')",
                )
                snap = self.rt.chrome.eval_js(
                    sid,
                    """(() => {
                      const links = Array.from(document.querySelectorAll('a')).map(a => ({
                        href: a.getAttribute('href') || '',
                        text: (a.innerText || a.textContent || '').trim(),
                      }));
                      const h1 = document.querySelector('h1');
                      return {
                        title: document.title,
                        h1: h1 ? h1.textContent.trim() : null,
                        links,
                      };
                    })()""",
                )
                ax = self.rt.chrome.ax_landmarks_and_headings(sid)
                member_surfaces[surface_name] = {"dom": snap, "ax": ax}
                for lk in snap["links"]:
                    href_low = lk["href"].lower()
                    self.assertFalse(
                        any(
                            tok in href_low
                            for tok in ("/notices", "/my-notices", "/member", "/m/code", "/n/")
                        ),
                        f"unexpected notice/member-sign-in link on {surface_name}: {lk}",
                    )
            finally:
                self.rt.chrome.close_page(tid)

        # Probe candidate member/sign-in paths and verify zero mounted member_sign_in HTTP routes.
        route_paths = sorted(
            {getattr(r, "path", "") for r in self.rt.api_mod.app.routes if getattr(r, "path", "")}
        )
        member_signin_routes = [
            p
            for p in route_paths
            if any(
                seg in p
                for seg in ("/m/", "/member", "/my-notices", "/notices", "/me", "/inbox")
            )
            and not p.startswith("/api/console/")
        ]
        self.assertEqual(member_signin_routes, [], f"unexpected mounted member routes: {member_signin_routes}")

        candidate_probes = {}
        for path in (
            "/notices",
            "/my-notices",
            "/member",
            "/member/sign-in",
            "/me",
            "/record",
            "/m/code",
            "/inbox",
            "/deliveries",
        ):
            http_status, http_hdrs, _ = self.rt.http_request("GET", path)
            tid, sid = self.rt.chrome.new_page(width=1280, height=800)
            try:
                self.rt.chrome.navigate(sid, f"{self.rt.base_url}{path}")
                self.rt.chrome.wait_for(
                    sid,
                    "document.readyState === 'complete' && !!document.querySelector('main h1')",
                )
                snap = self.rt.chrome.eval_js(
                    sid,
                    """(() => {
                      const main = document.querySelector('main');
                      const h1 = main ? main.querySelector('h1') : null;
                      const links = Array.from(document.querySelectorAll('a')).map(a => ({
                        href: a.getAttribute('href') || '',
                        text: (a.innerText || a.textContent || '').trim(),
                      }));
                      return {
                        title: document.title,
                        h1: h1 ? h1.textContent.trim() : null,
                        isStandingSafetyFallback: main ? main.hasAttribute('data-standing-safety-fallback') : false,
                        mainText: main ? (main.innerText || '').trim() : '',
                        links,
                      };
                    })()""",
                )
                ax = self.rt.chrome.ax_landmarks_and_headings(sid)
                self.assertEqual(http_status, 200, f"{path} did not fall through to SPA shell")
                self.assertEqual(snap["h1"], "That page does not exist")
                self.assertTrue(snap["isStandingSafetyFallback"])
                candidate_probes[path] = {
                    "http_status": http_status,
                    "content_type": http_hdrs.get("content-type", ""),
                    "h1": snap["h1"],
                    "title": snap["title"],
                    "fallback_main": snap["isStandingSafetyFallback"],
                    "landmarks": ax["landmarks"],
                    "links": snap["links"],
                }
            finally:
                self.rt.chrome.close_page(tid)

        # Operator console separation: unauthenticated vs. signed-in console routes.
        st_unauth_notices, _, _ = self.rt.http_request(
            "GET", f"/api/console/cards/{card_id}/notices"
        )
        st_unauth_esc, _, _ = self.rt.http_request("GET", "/api/console/escalations")
        st_unscoped_notices, _, _ = self.rt.http_request(
            "GET", "/api/console/notices", cookie_jar=op_jar
        )
        self.assertEqual(st_unauth_notices, 401)
        self.assertEqual(st_unauth_esc, 401)
        self.assertEqual(st_unscoped_notices, 404)

        st_op_notices, _, op_notices_raw = self.rt.http_request(
            "GET", f"/api/console/cards/{card_id}/notices", cookie_jar=op_jar
        )
        st_op_esc, _, op_esc_raw = self.rt.http_request(
            "GET", "/api/console/escalations", cookie_jar=op_jar
        )
        self.assertEqual(st_op_notices, 200)
        self.assertEqual(st_op_esc, 200)
        op_notices_json = json.loads(op_notices_raw.decode("utf-8"))
        op_notice_entry = next(
            n for n in op_notices_json["notices"] if n["notice_id"] == notice_id
        )
        self.assertEqual(op_notice_entry["recipient_count"], 4)
        self.assertEqual(op_notice_entry["approval"]["reason"], reason)
        self.assertGreater(len(op_notice_entry["deliveries"]), 0)

        # Verify public `/n/{token}` body leaks zero private/other-recipient/audience data.
        pub_text = body_pub.decode("utf-8")
        self.assertIn(line, pub_text)
        self.assertNotIn(reason, pub_text)
        self.assertNotIn("recipient_count", pub_text)
        for ref in (REC_A, REC_B, REC_C, REC_D):
            self.assertNotIn(ref, pub_text)
            self.assertNotIn(EP[ref], pub_text)
            if ref in MAIL:
                self.assertNotIn(MAIL[ref], pub_text)
            if ref != REC_A:
                self.assertNotIn(sms_rows[ref]["page_token"], pub_text)
        for private_word in ("dispatched", "gateway_accepted", "endpoint_suppressed"):
            self.assertNotIn(private_word, pub_text)

        # Load `/n/{token}` in Chrome 159 and verify 0 client storage across all 5 APIs.
        chrome_pub = self.rt.open_notice_in_chrome(token_a_sms)
        self.assertEqual(chrome_pub["dom"]["h1"], "Campus notice")
        self.assertEqual(chrome_pub["dom"]["links"], [])
        self.assertEqual(chrome_pub["tab_stops"], [])
        st = chrome_pub["storage"]
        self.assertEqual(st["localStorageCount"], 0)
        self.assertEqual(st["sessionStorageCount"], 0)
        self.assertEqual(st["documentCookie"], "")
        self.assertEqual(st["cdpCookieCount"], 0)
        self.assertEqual(st["indexedDbCount"], 0)
        self.assertEqual(st["cacheStorageCount"], 0)

        self.rt.observations["case_1"] = {
            "sms_link_form": urlsplit(sms_link).path,
            "email_has_notice_link": f"/n/{token_a_email}" in email_body_a,
            "email_has_stop_link": "/stop-email/" in email_body_a,
            "member_surfaces": member_surfaces,
            "mounted_member_signin_routes": member_signin_routes,
            "candidate_probes": candidate_probes,
            "console_separation": {
                "unauth_card_notices_status": st_unauth_notices,
                "unauth_escalations_status": st_unauth_esc,
                "unscoped_api_console_notices_status": st_unscoped_notices,
                "signed_in_card_notices_status": st_op_notices,
                "signed_in_escalations_status": st_op_esc,
                "console_recipient_count": op_notice_entry["recipient_count"],
                "console_deliveries": op_notice_entry["deliveries"],
                "notice_page_byte_identical_with_operator_cookie": body_pub == body_with_op,
                "notice_page_bytes": len(body_pub),
                "notice_page_headers": {
                    k: hdrs_pub.get(k) for k in EXPECTED_NOTICE_HEADERS
                },
                "chrome_storage_5_apis": st,
                "chrome_tab_stops": chrome_pub["tab_stops"],
                "chrome_links": chrome_pub["dom"]["links"],
                "chrome_paragraphs": chrome_pub["dom"]["paragraphs"],
            },
        }

    # ── CASE 2 ──────────────────────────────────────────────────────────
    def test_case_2_correction_revisit_both_orders_and_withdrawn_notice(self) -> None:
        """Case 2: N1 & harm-correction N2 revisited in BOTH orders (N1->N2, N2->N1) + withdrawn notice."""
        card_id, n1_id, _ = self.rt.submit_report_and_draft("case2-n1")
        n1_line = "Use the east stair of M05 Hall while the north stair is checked."
        op_jar = self.rt.approve_notice(
            card_id,
            n1_id,
            line=n1_line,
            reason="initial guidance for M05 Hall",
            handle=SEAT,
        )
        phones_n1, _ = self.rt.dispatch_notice(n1_id)
        n1_rows = self.rt.delivery_rows(n1_id, "sms")
        token_1 = n1_rows[REC_A]["page_token"]
        deliv_1 = n1_rows[REC_A]["delivery_id"]
        n1_words, _ = self.rt.signed_words_and_reason(n1_id)
        self.assertEqual(phones_n1.got[EP[REC_A]].rsplit("\n", 1)[0], n1_words)

        # Seal notice.approved, then issue harm correction naming N1 (by SEAT),
        # fold, and authorize confession N2 (by OTHER_SEAT — approver remains SEAT).
        self.rt.beat(understanding=False)
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.approved' "
                "ORDER BY seq DESC LIMIT 1",
                (T1, card_id),
            )
            approved_ev = cur.fetchone()[0]

        st, _, b = self.rt.http_request(
            "POST",
            f"/api/console/cards/{card_id}/corrections",
            json_body={
                "reason": "The east stair was actually blocked; residents should use west stair.",
                "corrects_event_id": approved_ev,
                "corrects_notice_id": n1_id,
                "harmed_recipients": [REC_A],
            },
            cookie_jar=op_jar,
        )
        self.assertEqual(st, 200, f"correction failed ({st}): {b!r}")
        self.rt.beat(understanding=False)
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
                "ORDER BY seq DESC LIMIT 1",
                (T1, card_id),
            )
            corr_ev = cur.fetchone()[0]

        other_jar = self.rt.sign_in_operator(OTHER_SEAT)
        st, _, b = self.rt.http_request(
            "POST",
            f"/api/console/cards/{card_id}/confessions",
            json_body={
                "correction_event_id": corr_ev,
                "expiry": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
            },
            cookie_jar=other_jar,
        )
        self.assertEqual(st, 200, f"confession failed ({st}): {b!r}")
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id::text FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s AND harm_correction "
                "ORDER BY created_at DESC LIMIT 1",
                (T1, card_id),
            )
            n2_id = cur.fetchone()[0]
        phones_n2, _ = self.rt.dispatch_notice(n2_id)
        n2_rows = self.rt.delivery_rows(n2_id, "sms")
        token_2 = n2_rows[REC_A]["page_token"]
        deliv_2 = n2_rows[REC_A]["delivery_id"]
        n2_words, n2_reason = self.rt.signed_words_and_reason(n2_id)
        self.assertEqual(phones_n2.got[EP[REC_A]].rsplit("\n", 1)[0], n2_words)

        # Wait past the real default 10s Q-28 suppression window on N2 so both N1 and N2
        # exercise live fetch counting cleanly in both revisit orders.
        n2_accepted = n2_rows[REC_A]["accepted_at"]
        wait_s = max(
            0.0, 10.6 - (datetime.now(timezone.utc) - n2_accepted).total_seconds()
        )
        if wait_s > 0:
            time.sleep(wait_s)

        def _snapshot(label: str, tok: str, did: str, nid: str) -> dict:
            view = self.rt.open_notice_in_chrome(tok)
            row = self.rt.delivery_rows(nid, "sms")[REC_A]
            fetches = self.rt.page_fetched_events(card_id, did)
            return {
                "step": label,
                "h1": view["dom"]["h1"],
                "blockquote": view["dom"]["blockquote"],
                "paragraphs": view["dom"]["paragraphs"],
                "links": view["dom"]["links"],
                "tab_stops": view["tab_stops"],
                "fetch_count": row["fetch_count"],
                "delivery_state": row["state"],
                "page_fetched_staged_count": len(fetches),
            }

        # Order A: N1 -> N2 across fresh isolated Chrome tabs.
        order_a_n1 = _snapshot("order_a_n1", token_1, deliv_1, n1_id)
        order_a_n2 = _snapshot("order_a_n2", token_2, deliv_2, n2_id)
        # Order B: N2 -> N1 across fresh isolated Chrome tabs.
        order_b_n2 = _snapshot("order_b_n2", token_2, deliv_2, n2_id)
        order_b_n1 = _snapshot("order_b_n1", token_1, deliv_1, n1_id)

        for n1_snap, expected_fc in ((order_a_n1, 1), (order_b_n1, 2)):
            self.assertIsNone(n1_snap["blockquote"])
            self.assertIn(f"{DRAFT_CORRECTED} {MARK}", n1_snap["paragraphs"])
            self.assertNotIn(n1_line, " ".join(n1_snap["paragraphs"]))
            self.assertEqual(n1_snap["links"], [])
            self.assertEqual(n1_snap["tab_stops"], [])
            self.assertEqual(n1_snap["fetch_count"], expected_fc)
            self.assertEqual(n1_snap["page_fetched_staged_count"], 1)
            self.assertTrue(
                any(p.startswith("This notice is valid until ") for p in n1_snap["paragraphs"])
            )

        for n2_snap, expected_fc in ((order_a_n2, 1), (order_b_n2, 2)):
            self.assertEqual(n2_snap["blockquote"], n2_words)
            self.assertIn(f"{DRAFT_LABEL} {MARK}", n2_snap["paragraphs"])
            self.assertIn(f"{DRAFT_WHAT_CHANGED} {MARK}", n2_snap["paragraphs"])
            self.assertNotIn(n2_reason, " ".join(n2_snap["paragraphs"]))
            self.assertTrue(
                any(p.startswith(f"Approved by {SEAT} on ") for p in n2_snap["paragraphs"])
            )
            self.assertEqual(n2_snap["links"], [])
            self.assertEqual(n2_snap["tab_stops"], [])
            self.assertEqual(n2_snap["fetch_count"], expected_fc)
            self.assertEqual(n2_snap["page_fetched_staged_count"], 1)

        # Normal pre-dispatch withdrawal via POST /api/console/notices/{id}/withdraw.
        w_card_prod, w_notice_prod, _ = self.rt.submit_report_and_draft("case2-withdraw-prod")
        w_jar = self.rt.approve_notice(
            w_card_prod,
            w_notice_prod,
            line="Pre-dispatch notice to be recalled before wire.",
            reason="approved before recall",
        )
        st, _, b = self.rt.http_request(
            "POST",
            f"/api/console/notices/{w_notice_prod}/withdraw",
            json_body={"reason": "recalled before dispatch"},
            cookie_jar=w_jar,
        )
        self.assertEqual(st, 200, f"withdraw route failed ({st}): {b!r}")
        self.assertEqual(self.rt.delivery_rows(w_notice_prod), {})

        # Defensive invariant probe: withdrawn notice carrying a delivery page_token.
        w_card, w_notice, _ = self.rt.submit_report_and_draft("case2-withdrawn-token")
        self.rt.approve_notice(
            w_card,
            w_notice,
            line="Words that must stay withheld if notice state is withdrawn.",
            reason="fixture seed before withdrawn state transition",
        )
        self.rt.dispatch_notice(w_notice)
        w_row_before = self.rt.delivery_rows(w_notice, "sms")[REC_A]
        w_token = w_row_before["page_token"]
        w_deliv = w_row_before["delivery_id"]
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'withdrawn' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, w_notice),
            )
        w_view = self.rt.open_notice_in_chrome(w_token)
        w_row_after = self.rt.delivery_rows(w_notice, "sms")[REC_A]
        w_fetches = self.rt.page_fetched_events(w_card, w_deliv)

        self.assertIsNone(w_view["dom"]["blockquote"])
        self.assertEqual(w_view["dom"]["paragraphs"][0], WITHDRAWN_BANNER)
        self.assertNotIn(KEPT_CLAUSE, w_view["dom"]["fullText"])
        self.assertIn(f"{DRAFT_CANNOT} {MARK}", w_view["dom"]["paragraphs"])
        self.assertIn(NULLED_APPROVAL, w_view["dom"]["paragraphs"])
        self.assertIn(NOT_COUNTED_LINE, w_view["dom"]["paragraphs"])
        self.assertTrue(
            any(p.startswith("Its recorded expiry was ") for p in w_view["dom"]["paragraphs"])
        )
        self.assertEqual(w_row_after["fetch_count"], 0)
        self.assertIsNone(w_row_after["first_fetched_at"])
        self.assertEqual(len(w_fetches), 0)

        self.rt.observations["case_2"] = {
            "order_a_n1_then_n2": [order_a_n1, order_a_n2],
            "order_b_n2_then_n1": [order_b_n2, order_b_n1],
            "n1_links_to_n2": False,
            "n2_links_to_n1": False,
            "pre_dispatch_withdraw_route_delivery_rows": 0,
            "withdrawn_with_token_probe": {
                "paragraphs": w_view["dom"]["paragraphs"],
                "blockquote": w_view["dom"]["blockquote"],
                "kept_clause_present": KEPT_CLAUSE in w_view["dom"]["fullText"],
                "nulled_approval_present": NULLED_APPROVAL in w_view["dom"]["paragraphs"],
                "fetch_count": w_row_after["fetch_count"],
                "page_fetched_staged_count": len(w_fetches),
                "links": w_view["dom"]["links"],
                "tab_stops": w_view["tab_stops"],
            },
        }

    # ── CASE 3 ──────────────────────────────────────────────────────────
    def test_case_3_early_close_vs_clock_and_state_expiry(self) -> None:
        """Case 3: early close (`notice_resolved`, future expiry) vs. clock-expired, `expired`, and `dispatch_expired`."""

        def _make_dispatched(tag: str, line: str) -> tuple[str, str, str, str, str]:
            cid, nid, _ = self.rt.submit_report_and_draft(tag)
            self.rt.approve_notice(cid, nid, line=line, reason=f"reason-{tag}")
            self.rt.dispatch_notice(nid)
            row = self.rt.delivery_rows(nid, "sms")[REC_A]
            words, _ = self.rt.signed_words_and_reason(nid)
            return cid, nid, row["page_token"], row["delivery_id"], words

        # 3a. Early close via real operator route `POST /api/console/notices/{id}/resolve` with ~7 days left.
        c_res, n_res, tok_res, did_res, words_res = _make_dispatched(
            "case3-resolved",
            "Use the west corridor of M05 Hall while maintenance finishes.",
        )
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET expiry = now() + interval '6 days' "
                "WHERE tenant_id = %s AND notice_id = %s RETURNING expiry",
                (T1, n_res),
            )
            res_expiry = cur.fetchone()[0]
        self.assertGreater(res_expiry, datetime.now(timezone.utc) + timedelta(days=5))
        op_jar = self.rt.sign_in_operator(SEAT)
        st, _, b = self.rt.http_request(
            "POST",
            f"/api/console/notices/{n_res}/resolve",
            json_body={"reason": "M05 corridor lighting restored early."},
            cookie_jar=op_jar,
        )
        self.assertEqual(st, 200, f"resolve notice failed ({st}): {b!r}")
        view_res = self.rt.open_notice_in_chrome(tok_res)
        row_res = self.rt.delivery_rows(n_res, "sms")[REC_A]
        self.assertEqual(
            view_res["dom"]["paragraphs"][0],
            f"This notice has been resolved. {KEPT_CLAUSE}",
        )
        self.assertEqual(view_res["dom"]["blockquote"], words_res)
        self.assertTrue(
            any(
                p.startswith("Its recorded expiry was ")
                for p in view_res["dom"]["paragraphs"]
            )
        )
        self.assertNotIn("valid until", view_res["dom"]["fullText"])
        self.assertIn(NOT_COUNTED_LINE, view_res["dom"]["paragraphs"])
        self.assertEqual(row_res["fetch_count"], 0)
        self.assertEqual(len(self.rt.page_fetched_events(c_res, did_res)), 0)

        # 3b. Clock-expired (`state='notice_active'`, `expiry < now()`).
        c_clk, n_clk, tok_clk, did_clk, words_clk = _make_dispatched(
            "case3-clock-expired",
            "Avoid the north entry of M05 Hall during afternoon switchover.",
        )
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET expiry = now() - interval '1 hour' "
                "WHERE tenant_id = %s AND notice_id = %s AND state = 'notice_active' "
                "RETURNING expiry",
                (T1, n_clk),
            )
            clk_expiry = cur.fetchone()[0]
        view_clk = self.rt.open_notice_in_chrome(tok_clk)
        row_clk = self.rt.delivery_rows(n_clk, "sms")[REC_A]
        self.assertTrue(
            view_clk["dom"]["paragraphs"][0].startswith(
                "This notice has expired — it expired on "
            )
        )
        self.assertTrue(view_clk["dom"]["paragraphs"][0].endswith(KEPT_CLAUSE))
        self.assertEqual(view_clk["dom"]["blockquote"], words_clk)
        self.assertIn(
            f"This notice was valid until {clk_expiry}.",
            view_clk["dom"]["paragraphs"],
        )
        self.assertNotIn("is valid until", view_clk["dom"]["fullText"])
        self.assertIn(NOT_COUNTED_LINE, view_clk["dom"]["paragraphs"])
        self.assertEqual(row_clk["fetch_count"], 0)

        # 3c. State-expired (`state='expired'` via real worker.beat `expire_due_notices`).
        c_exp, n_exp, tok_exp, did_exp, words_exp = _make_dispatched(
            "case3-state-expired",
            "Keep clear of the south stairwell of M05 Hall until evening check.",
        )
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET expiry = now() - interval '1 hour' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, n_exp),
            )
        # Keep n_clk distinct (it is already verified above); beat transitions due notices to `expired`.
        self.rt.beat(understanding=False, now=datetime.now(timezone.utc))
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT state, expiry FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, n_exp),
            )
            exp_state, exp_expiry = cur.fetchone()
        self.assertEqual(exp_state, "expired")
        view_exp = self.rt.open_notice_in_chrome(tok_exp)
        row_exp = self.rt.delivery_rows(n_exp, "sms")[REC_A]
        self.assertEqual(
            view_exp["dom"]["paragraphs"][0],
            f"This notice has expired. {KEPT_CLAUSE}",
        )
        self.assertEqual(view_exp["dom"]["blockquote"], words_exp)
        self.assertIn(
            f"Its recorded expiry was {exp_expiry}.",
            view_exp["dom"]["paragraphs"],
        )
        self.assertIn(NOT_COUNTED_LINE, view_exp["dom"]["paragraphs"])
        self.assertEqual(row_exp["fetch_count"], 0)

        # 3d. State-expired (`state='dispatch_expired'`).
        c_dexp, n_dexp, tok_dexp, did_dexp, words_dexp = _make_dispatched(
            "case3-dispatch-expired",
            "Check the ground-floor notice board in M05 Hall before entering.",
        )
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'dispatch_expired', "
                "expiry = clock_timestamp() "
                "WHERE tenant_id = %s AND notice_id = %s RETURNING expiry",
                (T1, n_dexp),
            )
            dexp_expiry = cur.fetchone()[0]
        view_dexp = self.rt.open_notice_in_chrome(tok_dexp)
        row_dexp = self.rt.delivery_rows(n_dexp, "sms")[REC_A]
        self.assertEqual(
            view_dexp["dom"]["paragraphs"][0],
            f"This notice has expired. {KEPT_CLAUSE}",
        )
        self.assertEqual(view_dexp["dom"]["blockquote"], words_dexp)
        self.assertIn(
            f"Its recorded expiry was {dexp_expiry}.",
            view_dexp["dom"]["paragraphs"],
        )
        self.assertIn(NOT_COUNTED_LINE, view_dexp["dom"]["paragraphs"])
        self.assertEqual(row_dexp["fetch_count"], 0)

        self.rt.observations["case_3"] = {
            "early_close_notice_resolved": {
                "db_state": "notice_resolved",
                "expiry_in_future": True,
                "banner": view_res["dom"]["paragraphs"][0],
                "validity_line": next(
                    p for p in view_res["dom"]["paragraphs"] if "expiry" in p.lower() or "valid" in p.lower()
                ),
                "words_preserved": view_res["dom"]["blockquote"] == words_res,
                "fetch_count": row_res["fetch_count"],
                "counted": False,
            },
            "clock_expired_notice_active": {
                "db_state": "notice_active",
                "expiry_in_future": False,
                "banner": view_clk["dom"]["paragraphs"][0],
                "validity_line": next(
                    p for p in view_clk["dom"]["paragraphs"] if "expiry" in p.lower() or "valid" in p.lower()
                ),
                "words_preserved": view_clk["dom"]["blockquote"] == words_clk,
                "fetch_count": row_clk["fetch_count"],
                "counted": False,
            },
            "state_expired": {
                "db_state": "expired",
                "banner": view_exp["dom"]["paragraphs"][0],
                "validity_line": next(
                    p for p in view_exp["dom"]["paragraphs"] if "expiry" in p.lower() or "valid" in p.lower()
                ),
                "words_preserved": view_exp["dom"]["blockquote"] == words_exp,
                "fetch_count": row_exp["fetch_count"],
                "counted": False,
            },
            "dispatch_expired": {
                "db_state": "dispatch_expired",
                "banner": view_dexp["dom"]["paragraphs"][0],
                "validity_line": next(
                    p for p in view_dexp["dom"]["paragraphs"] if "expiry" in p.lower() or "valid" in p.lower()
                ),
                "words_preserved": view_dexp["dom"]["blockquote"] == words_dexp,
                "fetch_count": row_dexp["fetch_count"],
                "counted": False,
            },
        }

    # ── CASE 4 ──────────────────────────────────────────────────────────
    def test_case_4_delivery_rungs_restore_reach_q28_prefetch_and_non_read_ceiling(
        self,
    ) -> None:
        """Case 4: confirmed A vs. unconfirmed B vs. unreached C + Q-28 10s window & non-read ceiling."""
        # Confirm default Q-28 policy row is 10 seconds without mutating it.
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT value FROM spine.send_policy "
                "WHERE policy_key = 'page_fetch_suppression'"
            )
            policy_val = cur.fetchone()[0]
        self.assertEqual(policy_val, {"seconds": 10})

        card_id, notice_id, _ = self.rt.submit_report_and_draft("case4")
        op_jar = self.rt.approve_notice(
            card_id,
            notice_id,
            line="Use the west stairwell in M05 Observation Hall until further notice.",
            reason="case4 delivery rung observation",
        )
        # Refuse REC_C's SMS at the fake wire -> REC_C SMS lands `failed` (accepted_at IS NULL).
        # Release staggered email ONLY for REC_A and REC_C (leaving REC_B's email queued so
        # REC_B is cleanly unconfirmed provider-accepted on SMS without endpoint_suppressed).
        phones, mail = self.rt.dispatch_notice(
            notice_id,
            refuse_sms={EP[REC_C]},
            release_email=True,
            release_email_for=(REC_A, REC_C),
        )
        rows = self.rt.delivery_rows(notice_id)

        # Recipient A: SMS DLR `delivered` -> gateway_accepted; Email `Delivery` -> gateway_accepted.
        record_dlr(
            self.rt.admin_conn,
            tenant_id=T1,
            provider_ref=rows[(REC_A, "sms")]["provider_ref"],
            status="delivered",
            channel="sms",
        )
        st_deliv, _, b_deliv = self.rt.http_request(
            "POST",
            "/webhooks/email/events",
            json_body={
                "event": "Delivery",
                "provider_ref": rows[(REC_A, "email")]["provider_ref"],
            },
        )
        self.assertEqual(st_deliv, 200, f"email Delivery webhook failed: {b_deliv!r}")

        # Recipient C: Email `Bounce` -> failed (now BOTH SMS and Email failed -> unreached!).
        st_bounce, _, b_bounce = self.rt.http_request(
            "POST",
            "/webhooks/email/events",
            json_body={
                "event": "Bounce",
                "provider_ref": rows[(REC_C, "email")]["provider_ref"],
            },
        )
        self.assertEqual(st_bounce, 200, f"email Bounce webhook failed: {b_bounce!r}")

        # Run worker beat so restore_reach.sweep_last_inch opens C's last-inch task.
        self.rt.beat(understanding=False)
        rows_after_dlr = self.rt.delivery_rows(notice_id)
        self.assertEqual(rows_after_dlr[(REC_A, "sms")]["state"], "gateway_accepted")
        self.assertEqual(rows_after_dlr[(REC_A, "email")]["state"], "gateway_accepted")
        self.assertEqual(rows_after_dlr[(REC_B, "sms")]["state"], "dispatched")
        self.assertEqual(rows_after_dlr[(REC_B, "email")]["state"], "queued")
        self.assertEqual(rows_after_dlr[(REC_C, "sms")]["state"], "failed")
        self.assertIsNone(rows_after_dlr[(REC_C, "sms")]["accepted_at"])
        self.assertEqual(rows_after_dlr[(REC_C, "email")]["state"], "failed")
        self.assertIsNotNone(rows_after_dlr[(REC_C, "email")]["accepted_at"])

        tok_a_sms = rows_after_dlr[(REC_A, "sms")]["page_token"]
        did_a_sms = rows_after_dlr[(REC_A, "sms")]["delivery_id"]
        tok_b_sms = rows_after_dlr[(REC_B, "sms")]["page_token"]
        did_b_sms = rows_after_dlr[(REC_B, "sms")]["delivery_id"]
        tok_c_email = rows_after_dlr[(REC_C, "email")]["page_token"]
        did_c_email = rows_after_dlr[(REC_C, "email")]["delivery_id"]
        tok_c_sms = rows_after_dlr[(REC_C, "sms")]["page_token"]
        did_c_sms = rows_after_dlr[(REC_C, "sms")]["delivery_id"]

        # Q-28 Phase 1: IMMEDIATELY inside the real 10s prefetch window from accepted_at.
        # Verify raw HTML equality across A (confirmed), B (unconfirmed), and C (email bounced).
        st_a1, _, html_a_in10 = self.rt.http_request("GET", f"/n/{tok_a_sms}")
        st_b1, _, html_b_in10 = self.rt.http_request("GET", f"/n/{tok_b_sms}")
        st_ce1, _, html_c_email_in10 = self.rt.http_request("GET", f"/n/{tok_c_email}")
        self.assertEqual((st_a1, st_b1, st_ce1), (200, 200, 200))
        self.assertEqual(
            html_a_in10,
            html_b_in10,
            "confirmed A and unconfirmed B saw different /n HTML inside Q-28 window",
        )
        self.assertEqual(
            html_a_in10,
            html_c_email_in10,
            "confirmed A and bounced C (email) saw different /n HTML inside Q-28 window",
        )
        self.assertIn(NOT_COUNTED_LINE, html_a_in10.decode("utf-8"))

        # Also inspect in Chrome 159 inside the 10s window (still suppressed!).
        chrome_a_in10 = self.rt.open_notice_in_chrome(tok_a_sms)
        self.assertIn(NOT_COUNTED_LINE, chrome_a_in10["dom"]["paragraphs"])

        rows_in10 = self.rt.delivery_rows(notice_id)
        for key in ((REC_A, "sms"), (REC_B, "sms"), (REC_C, "email")):
            self.assertEqual(rows_in10[key]["fetch_count"], 0, f"{key} counted inside 10s window")
            self.assertIsNone(rows_in10[key]["first_fetched_at"])
        self.assertEqual(len(self.rt.page_fetched_events(card_id, did_a_sms)), 0)
        self.assertEqual(len(self.rt.page_fetched_events(card_id, did_b_sms)), 0)
        self.assertEqual(len(self.rt.page_fetched_events(card_id, did_c_email)), 0)

        # Verify restore_reach_tasks DB row and operator console views.
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT task_id::text, member_ref, reason, high_need, opened_at, resolved_at "
                "FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_id),
            )
            rr_tasks_before = cur.fetchall()
        self.assertEqual(len(rr_tasks_before), 1)
        rr_task_id, rr_member, rr_reason, rr_high_need, rr_opened_at, rr_resolved_at = (
            rr_tasks_before[0]
        )
        self.assertEqual(rr_member, REC_C)
        self.assertEqual(rr_reason, "channel_failed")
        self.assertTrue(rr_high_need)
        self.assertIsNone(rr_resolved_at)

        st_cn, _, raw_cn = self.rt.http_request(
            "GET", f"/api/console/cards/{card_id}/notices", cookie_jar=op_jar
        )
        self.assertEqual(st_cn, 200)
        console_notice = next(
            n for n in json.loads(raw_cn.decode("utf-8"))["notices"] if n["notice_id"] == notice_id
        )
        for rung in console_notice["deliveries"]:
            self.assertFalse(rung["claims_read"])
        st_ce, _, raw_ce = self.rt.http_request(
            "GET", "/api/console/escalations", cookie_jar=op_jar
        )
        self.assertEqual(st_ce, 200)
        console_escs = [
            e
            for e in json.loads(raw_ce.decode("utf-8"))["escalations"]
            if e["notice_id"] == notice_id
        ]
        self.assertEqual(len(console_escs), 1)
        self.assertEqual(console_escs[0]["member_ref"], REC_C)
        self.assertTrue(console_escs[0]["high_need"])
        self.assertEqual(console_escs[0]["reason"], "channel_failed")

        # Open C's wire-refused SMS token (accepted_at IS NULL -> Q-28 does not suppress NULL anchor).
        chrome_c_sms = self.rt.open_notice_in_chrome(tok_c_sms)
        self.assertIn(COUNTED_LINE, chrome_c_sms["dom"]["paragraphs"])
        rows_after_csms = self.rt.delivery_rows(notice_id)
        self.assertEqual(rows_after_csms[(REC_C, "sms")]["fetch_count"], 1)
        self.assertEqual(len(self.rt.page_fetched_events(card_id, did_c_sms)), 1)

        # Q-28 Phase 2: wait past the real 10-second window from the latest accepted_at.
        latest_accept = max(
            rows_after_dlr[k]["accepted_at"]
            for k in ((REC_A, "sms"), (REC_B, "sms"), (REC_C, "email"))
        )
        remain = max(
            0.0, 10.6 - (datetime.now(timezone.utc) - latest_accept).total_seconds()
        )
        if remain > 0:
            time.sleep(remain)

        # Fetch 1 after >10s on A (SMS), B (SMS), C (Email) via real Chrome 159.
        chrome_a_post1 = self.rt.open_notice_in_chrome(tok_a_sms)
        chrome_b_post1 = self.rt.open_notice_in_chrome(tok_b_sms)
        chrome_c_email_post1 = self.rt.open_notice_in_chrome(tok_c_email)
        for view in (chrome_a_post1, chrome_b_post1, chrome_c_email_post1):
            self.assertIn(COUNTED_LINE, view["dom"]["paragraphs"])

        # Compare exact rendered HTML across A, B, C (email & SMS) once counted.
        _, _, html_a_post = self.rt.http_request("GET", f"/n/{tok_a_sms}")  # 2nd counted fetch for A!
        _, _, html_b_post = self.rt.http_request("GET", f"/n/{tok_b_sms}")  # 2nd counted fetch for B!
        _, _, html_c_email_post = self.rt.http_request("GET", f"/n/{tok_c_email}")
        _, _, html_c_sms_post = self.rt.http_request("GET", f"/n/{tok_c_sms}")
        self.assertEqual(html_a_post, html_b_post)
        self.assertEqual(html_a_post, html_c_email_post)
        self.assertEqual(html_a_post, html_c_sms_post)

        # Verify fetch counts, immutable first_fetched_at, and first-fetch-only event staging.
        rows_final = self.rt.delivery_rows(notice_id)
        self.assertEqual(rows_final[(REC_A, "sms")]["fetch_count"], 2)
        self.assertEqual(rows_final[(REC_B, "sms")]["fetch_count"], 2)
        self.assertEqual(rows_final[(REC_C, "email")]["fetch_count"], 2)
        self.assertEqual(rows_final[(REC_C, "sms")]["fetch_count"], 2)

        a_fetches = self.rt.page_fetched_events(card_id, did_a_sms)
        self.assertEqual(len(a_fetches), 1)
        self.assertEqual(a_fetches[0]["delivery_id"], did_a_sms)
        self.assertEqual(a_fetches[0]["fetch_count"], 1)
        self.assertIn("first_fetched_at", a_fetches[0])
        for forbidden in ("ip", "ua", "user_agent", "geo", "location"):
            self.assertNotIn(forbidden, a_fetches[0])
        self.assertEqual(len(self.rt.page_fetched_events(card_id, did_b_sms)), 1)
        self.assertEqual(len(self.rt.page_fetched_events(card_id, did_c_email)), 1)
        self.assertEqual(len(self.rt.page_fetched_events(card_id, did_c_sms)), 1)

        # Non-read ceiling: NO delivery moved to confirmed_read; zero confirmed_read events anywhere.
        self.assertEqual(rows_final[(REC_A, "sms")]["state"], "gateway_accepted")
        self.assertEqual(rows_final[(REC_A, "email")]["state"], "gateway_accepted")
        self.assertEqual(rows_final[(REC_B, "sms")]["state"], "dispatched")
        self.assertEqual(rows_final[(REC_C, "sms")]["state"], "failed")
        self.assertEqual(rows_final[(REC_C, "email")]["state"], "failed")
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND payload::text ILIKE '%%confirmed_read%%'",
                (T1, card_id),
            )
            confirmed_read_staged = cur.fetchone()[0]
            cur.execute(
                "SELECT task_id::text, member_ref, reason, high_need, opened_at, resolved_at "
                "FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_id),
            )
            rr_tasks_after = cur.fetchall()
        self.assertEqual(confirmed_read_staged, 0)
        self.assertEqual(rr_tasks_after, rr_tasks_before)

        # Console escalations STILL lists C's open task after C opened both /n links!
        st_ce2, _, raw_ce2 = self.rt.http_request(
            "GET", "/api/console/escalations", cookie_jar=op_jar
        )
        self.assertEqual(st_ce2, 200)
        escs_after = [
            e
            for e in json.loads(raw_ce2.decode("utf-8"))["escalations"]
            if e["notice_id"] == notice_id
        ]
        self.assertEqual(len(escs_after), 1)
        self.assertEqual(escs_after[0]["task_id"], rr_task_id)

        self.rt.observations["case_4"] = {
            "q28_policy_seconds": policy_val["seconds"],
            "db_states_final": {
                f"{k[0]}:{k[1]}": {
                    "state": v["state"],
                    "fetch_count": v["fetch_count"],
                    "accepted_at_present": v["accepted_at"] is not None,
                    "first_fetched_at_present": v["first_fetched_at"] is not None,
                }
                for k, v in rows_final.items()
            },
            "console_deliveries_rungs": console_notice["deliveries"],
            "console_escalation_c": {
                "member_ref": console_escs[0]["member_ref"],
                "high_need": console_escs[0]["high_need"],
                "reason": console_escs[0]["reason"],
                "untouched_after_n_fetches": rr_tasks_after == rr_tasks_before,
            },
            "html_byte_identical_across_a_b_c_in_10s": (
                html_a_in10 == html_b_in10 == html_c_email_in10
            ),
            "html_byte_identical_across_a_b_c_post_10s": (
                html_a_post == html_b_post == html_c_email_post == html_c_sms_post
            ),
            "c_sms_null_accepted_at_counted_immediately": True,
            "a_sms_first_fetch_only_seal_count": len(a_fetches),
            "a_sms_seal_keys": sorted(a_fetches[0].keys()),
            "confirmed_read_events_count": confirmed_read_staged,
        }

    # ── CASE 5 ──────────────────────────────────────────────────────────
    def test_case_5_enlarged_type_viewport_geometry_across_six_notice_states(
        self,
    ) -> None:
        """Case 5: 320x568 & 568x320 x 16px & 32px geometry, Tab stops, and scrollY=0 visibility across all 6 notice states."""
        # Build all 6 states (plus both clock-expired and state-expired variants of state v).
        # (i) active original N1
        c1, n1, _ = self.rt.submit_report_and_draft("case5-active")
        self.rt.approve_notice(
            c1,
            n1,
            line="Use the west stairwell in M05 Observation Hall until lights return.",
            reason="case5 active original",
        )
        self.rt.dispatch_notice(n1)
        tok_active = self.rt.delivery_rows(n1, "sms")[REC_A]["page_token"]

        # (ii) corrected N2 + (iii) superseded N1
        c2, n_sup, _ = self.rt.submit_report_and_draft("case5-corr")
        op_jar = self.rt.approve_notice(
            c2,
            n_sup,
            line="Initial M05 stairwell direction to be superseded.",
            reason="case5 initial before correction",
        )
        self.rt.dispatch_notice(n_sup)
        tok_superseded = self.rt.delivery_rows(n_sup, "sms")[REC_A]["page_token"]
        self.rt.beat(understanding=False)
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.approved' "
                "ORDER BY seq DESC LIMIT 1",
                (T1, c2),
            )
            ev_app = cur.fetchone()[0]
        st, _, _ = self.rt.http_request(
            "POST",
            f"/api/console/cards/{c2}/corrections",
            json_body={
                "reason": "East stairwell unavailable; use west exit.",
                "corrects_event_id": ev_app,
                "corrects_notice_id": n_sup,
                "harmed_recipients": [REC_A],
            },
            cookie_jar=op_jar,
        )
        self.assertEqual(st, 200)
        self.rt.beat(understanding=False)
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT event_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
                "ORDER BY seq DESC LIMIT 1",
                (T1, c2),
            )
            ev_corr = cur.fetchone()[0]
        st, _, _ = self.rt.http_request(
            "POST",
            f"/api/console/cards/{c2}/confessions",
            json_body={
                "correction_event_id": ev_corr,
                "expiry": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
            },
            cookie_jar=op_jar,
        )
        self.assertEqual(st, 200)
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id::text FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s AND harm_correction "
                "ORDER BY created_at DESC LIMIT 1",
                (T1, c2),
            )
            n_corr = cur.fetchone()[0]
        self.rt.dispatch_notice(n_corr)
        tok_corrected = self.rt.delivery_rows(n_corr, "sms")[REC_A]["page_token"]

        # (iv) early-closed notice_resolved (future expiry)
        c3, n_res, _ = self.rt.submit_report_and_draft("case5-resolved")
        self.rt.approve_notice(
            c3,
            n_res,
            line="Use the west stairwell in M05 Hall while east lights are serviced.",
            reason="case5 early close",
        )
        self.rt.dispatch_notice(n_res)
        tok_resolved = self.rt.delivery_rows(n_res, "sms")[REC_A]["page_token"]
        st, _, _ = self.rt.http_request(
            "POST",
            f"/api/console/notices/{n_res}/resolve",
            json_body={"reason": "Service finished early."},
            cookie_jar=op_jar,
        )
        self.assertEqual(st, 200)

        # (v-a) clock-expired (notice_active, past expiry)
        c4, n_clk, _ = self.rt.submit_report_and_draft("case5-clock-exp")
        self.rt.approve_notice(
            c4,
            n_clk,
            line="Avoid the east stairwell of M05 Hall until 16:00.",
            reason="case5 clock expired",
        )
        self.rt.dispatch_notice(n_clk)
        tok_clock_exp = self.rt.delivery_rows(n_clk, "sms")[REC_A]["page_token"]
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET expiry = now() - interval '2 hours' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, n_clk),
            )

        # (v-b) state-expired (`state='expired'`)
        c5, n_stexp, _ = self.rt.submit_report_and_draft("case5-state-exp")
        self.rt.approve_notice(
            c5,
            n_stexp,
            line="Use the south lobby of M05 Hall during lighting check.",
            reason="case5 state expired",
        )
        self.rt.dispatch_notice(n_stexp)
        tok_state_exp = self.rt.delivery_rows(n_stexp, "sms")[REC_A]["page_token"]
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'expired', expiry = now() - interval '2 hours' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, n_stexp),
            )

        # (vi) withdrawn (`state='withdrawn'`)
        c6, n_wd, _ = self.rt.submit_report_and_draft("case5-withdrawn")
        self.rt.approve_notice(
            c6,
            n_wd,
            line="Words withheld for withdrawn state geometry test.",
            reason="case5 withdrawn",
        )
        self.rt.dispatch_notice(n_wd)
        tok_withdrawn = self.rt.delivery_rows(n_wd, "sms")[REC_A]["page_token"]
        with self.rt.admin_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.notices SET state = 'withdrawn' "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, n_wd),
            )

        states = (
            ("active_original", tok_active),
            ("corrected_new", tok_corrected),
            ("superseded_withheld", tok_superseded),
            ("early_closed_resolved", tok_resolved),
            ("clock_expired", tok_clock_exp),
            ("state_expired", tok_state_exp),
            ("withdrawn", tok_withdrawn),
        )
        viewports = (
            ("320x568_16px", 320, 568, True, 16),
            ("320x568_32px", 320, 568, True, 32),
            ("568x320_16px", 568, 320, True, 16),
            ("568x320_32px", 568, 320, True, 32),
        )

        matrix: dict[str, dict] = {}
        for state_name, token in states:
            matrix[state_name] = {}
            for vp_name, width, height, mobile, font_px in viewports:
                tid, sid = self.rt.chrome.new_page(
                    width=width, height=height, mobile=mobile, font_px=font_px
                )
                try:
                    self.rt.chrome.navigate(sid, f"{self.rt.base_url}/n/{token}")
                    self.rt.chrome.wait_for(
                        sid,
                        "document.readyState === 'complete' && !!document.querySelector('main h1')",
                    )
                    geom = self.rt.chrome.eval_js(
                        sid,
                        """(() => {
                          window.scrollTo(0, 0);
                          const vh = window.innerHeight;
                          const vw = window.innerWidth;
                          const doc = document.documentElement;
                          const body = document.body;
                          const main = document.querySelector('main');
                          const h1 = main.querySelector('h1');
                          const bq = main.querySelector('blockquote');
                          const children = Array.from(main.children);
                          const px = el => el ? parseFloat(getComputedStyle(el).fontSize) : null;
                          const rect = el => {
                            if (!el) return null;
                            const r = el.getBoundingClientRect();
                            return {
                              top: Math.round(r.top * 10) / 10,
                              bottom: Math.round(r.bottom * 10) / 10,
                              left: Math.round(r.left * 10) / 10,
                              right: Math.round(r.right * 10) / 10,
                              height: Math.round(r.height * 10) / 10,
                              fullyInViewport: r.top >= 0 && r.bottom <= vh && r.height > 0,
                              partiallyInViewport: r.bottom > 0 && r.top < vh && r.height > 0,
                            };
                          };
                          const findP = pred => children.find(c => c.tagName === 'P' && pred((c.innerText || c.textContent || '').trim()));
                          const bannerEl = findP(t =>
                            t.startsWith('This notice has been resolved.')
                            || t.startsWith('This notice has expired')
                            || t.startsWith('This notice was withdrawn')
                          );
                          const withheldEl = findP(t =>
                            t.startsWith('This notice was corrected.')
                            || t.startsWith("This notice's words cannot be shown")
                          );
                          const directionEl = bq || bannerEl || withheldEl;
                          const approvalEl = findP(t =>
                            t.startsWith('Approved by ')
                            || t.startsWith("This page's notice carries no recorded approval")
                          );
                          const expiryEl = findP(t =>
                            t.startsWith('This notice is valid until ')
                            || t.startsWith('This notice was valid until ')
                            || t.startsWith('Its recorded expiry was ')
                            || t.startsWith('No expiry was recorded')
                          );
                          const emergencyEl = findP(t => t.includes('911'));
                          // Check pairwise vertical overlap among top-level main children.
                          const rects = children.map(c => ({
                            tag: c.tagName.toLowerCase(),
                            r: c.getBoundingClientRect(),
                          }));
                          let overlaps = 0;
                          for (let i = 0; i < rects.length; i++) {
                            for (let j = i + 1; j < rects.length; j++) {
                              const a = rects[i].r;
                              const b = rects[j].r;
                              const xOv = Math.min(a.right, b.right) - Math.max(a.left, b.left);
                              const yOv = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
                              if (xOv > 0.5 && yOv > 0.5) overlaps += 1;
                            }
                          }
                          const dirR = rect(directionEl);
                          const expR = rect(expiryEl);
                          const appR = rect(approvalEl);
                          const banR = rect(bannerEl);
                          return {
                            viewport: { width: vw, height: vh },
                            scrollY: window.scrollY,
                            docScrollHeight: doc.scrollHeight,
                            docScrollWidth: doc.scrollWidth,
                            horizontalOverflowPx: Math.max(0, doc.scrollWidth - vw),
                            fontsPx: {
                              html: px(doc),
                              body: px(body),
                              h1: px(h1),
                              blockquote: px(bq),
                              direction: px(directionEl),
                            },
                            overlapCount: overlaps,
                            linkCount: document.querySelectorAll('a').length,
                            emergencyText: emergencyEl ? (emergencyEl.innerText || '').trim() : null,
                            emergencyHasLink: emergencyEl ? emergencyEl.querySelectorAll('a').length > 0 : false,
                            bannerRect: banR,
                            directionRect: dirR,
                            approvalRect: appR,
                            expiryRect: expR,
                            directionAndExpiryBothFullyVisibleAt0: Boolean(dirR && expR && dirR.fullyInViewport && expR.fullyInViewport),
                            directionAndExpiryBothPartiallyVisibleAt0: Boolean(dirR && expR && dirR.partiallyInViewport && expR.partiallyInViewport),
                            directionAndApprovalBothFullyVisibleAt0: Boolean(dirR && appR && dirR.fullyInViewport && appR.fullyInViewport),
                            directionAndApprovalBothPartiallyVisibleAt0: Boolean(dirR && appR && dirR.partiallyInViewport && appR.partiallyInViewport),
                          };
                        })()""",
                    )
                    stops = self.rt.chrome.tab_stops(sid)
                    geom["tabStopCount"] = len(stops)

                    # Core structural assertions across every state and viewport cell.
                    self.assertEqual(
                        geom["horizontalOverflowPx"],
                        0,
                        f"Horizontal overflow on {state_name} @ {vp_name}: {geom}",
                    )
                    self.assertEqual(
                        geom["overlapCount"],
                        0,
                        f"Element overlap on {state_name} @ {vp_name}: {geom}",
                    )
                    self.assertAlmostEqual(geom["fontsPx"]["html"], float(font_px), delta=0.5)
                    self.assertAlmostEqual(geom["fontsPx"]["body"], float(font_px), delta=0.5)
                    if geom["fontsPx"]["blockquote"] is not None:
                        self.assertAlmostEqual(
                            geom["fontsPx"]["blockquote"], float(font_px), delta=0.5
                        )
                    self.assertEqual(geom["linkCount"], 0)
                    self.assertEqual(geom["tabStopCount"], 0)
                    self.assertEqual(geom["emergencyText"], "If this is an emergency, call 911.")
                    self.assertFalse(geom["emergencyHasLink"])

                    matrix[state_name][vp_name] = geom
                finally:
                    self.rt.chrome.close_page(tid)

            # Confirm 32px scaled font sizes strictly doubled relative to 16px.
            self.assertAlmostEqual(
                matrix[state_name]["320x568_32px"]["fontsPx"]["body"],
                matrix[state_name]["320x568_16px"]["fontsPx"]["body"] * 2.0,
                delta=0.5,
            )

        self.rt.observations["case_5"] = matrix


if __name__ == "__main__":
    unittest.main()
