"""Live baseline witness for UX O09 + M11 (corrections, older-message-arrives-last,
last-inch open duty & reasoned closure, 6-way separation, and disclosure boundaries).

Runs strictly against real PG18 (`spine_app` + `FORCE RLS`, isolated via
`SPINE_TEST_WORKER=5877`), local synthetic RFC-3161 TSA, loopback `uvicorn`
serving a temp-built Vite SPA from this worktree, closed local fake SMS/email
wires, and live headless Chrome 159 via CDP pipe (`--remote-debugging-pipe`)
with hardened `os.killpg` + `try/finally` teardown.

Fictional data only (`@example.edu`, dialable fictional numbers
`+12015550181`..`+12015550189`). Zero mocks of core app, DB, or browser behavior.
"""
from __future__ import annotations

import asyncio
import contextlib
import json
import os
import pathlib
import re
import secrets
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
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit

import httpx
import psycopg
import uvicorn

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine import worker  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.notify.sms import SendRefused  # noqa: E402
from packages.spine.tests import db_util, local_tsa  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.workorder.contract import PollResult  # noqa: E402
from packages.spine.workorder.store import record_poll  # noqa: E402

T1 = db_util.TENANT
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"
RELEASE = "o09-m11-sweep/v1"
HALL = "space-o09-hall"
CTRL_HALL = "space-o09-control-hall"
DESK = "seat-o09-desk"
TAXONOMY = "issue-taxonomy/v0"

# Seeded sandbox seats (migrations 0092 + 0137)
DEAN = "dean-rivera"
OPS = "ops-lead"
SHIELD = "shield-officer"
SANDBOX_PW = "meridian-sandbox"

# Fictional residents (dialable fictional NANP range +12015550181..+12015550189)
MEMBER_A = "member-a"
MEMBER_B = "member-b"
MEMBER_C = "member-c"
CTRL_MEMBER = "member-ctrl"

PHONES = {
    MEMBER_A: "+12015550181",
    MEMBER_B: "+12015550182",
    MEMBER_C: "+12015550183",
    CTRL_MEMBER: "+12015550189",
}
EMAILS = {
    MEMBER_A: "member-a@example.edu",
    MEMBER_B: "member-b@example.edu",
    MEMBER_C: "member-c@example.edu",
    CTRL_MEMBER: "member-ctrl@example.edu",
}
REPORTER_EMAIL = "o09-reporter@example.edu"
CTRL_REPORTER_EMAIL = "o09-control-reporter@example.edu"

# Independent expected notice-page copies (not imported from product constants)
DRAFT_MARK = "DRAFT — not seated"
TEXT_CORRECTED = "This notice was corrected. Its words are not shown here."
TEXT_WHAT_CHANGED = "What changed is not shown on this page."
TEXT_RESOLVED_BANNER = "This notice has been resolved."
EXPECTED_NOTICE_HEADERS = {
    "referrer-policy": "no-referrer",
    "x-content-type-options": "nosniff",
    "cache-control": "no-store",
    "content-security-policy": (
        "default-src 'none'; style-src 'unsafe-inline'; "
        "base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
    ),
    "x-frame-options": "DENY",
    "x-robots-tag": "noindex, nofollow, noarchive",
}

CHROME_CANDIDATES = (
    os.environ.get("CHROME_BIN"),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome"),
    shutil.which("chromium"),
)
SHARED_NODE_MODULES = pathlib.Path("/tmp/ux-review-ws/repo/web/node_modules")


def _find_chrome() -> str:
    for candidate in CHROME_CANDIDATES:
        if candidate and pathlib.Path(candidate).is_file():
            return candidate
    raise RuntimeError("Headless Chrome binary not found for O09+M11 sweep")


def _build_temp_spa(staging_root: pathlib.Path) -> pathlib.Path:
    """Build this worktree's Vite SPA into a temp directory using shared
    node_modules, leaving ZERO files or symlinks inside the worktree."""
    web_src = REPO / "web"
    node_modules = (
        web_src / "node_modules"
        if (web_src / "node_modules").exists()
        else SHARED_NODE_MODULES
    )
    vite_bin = node_modules / ".bin" / "vite"
    if not vite_bin.exists():
        raise RuntimeError(f"Vite binary missing at {vite_bin}")
    web_copy = staging_root / "web"
    dist_dir = staging_root / "dist"
    shutil.copytree(
        web_src,
        web_copy,
        ignore=shutil.ignore_patterns("node_modules", "dist", ".vite"),
    )
    os.symlink(str(node_modules), str(web_copy / "node_modules"))
    res = subprocess.run(
        [str(vite_bin), "build", str(web_copy), "--outDir", str(dist_dir), "--emptyOutDir"],
        capture_output=True,
        text=True,
        timeout=120,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"Vite SPA build failed (exit {res.returncode}):\n{res.stdout}\n{res.stderr}"
        )
    if not (dist_dir / "index.html").is_file():
        raise RuntimeError(f"Vite SPA build produced no index.html at {dist_dir}")
    return dist_dir


class LocalSmsWire:
    """Closed local SMS fake recording exact outbound deliveries without
    touching any external destination."""

    wire = "fake"

    def __init__(self, refuse: set[str] | None = None):
        self.refuse = set(refuse or ())
        self.messages: list[dict[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if endpoint in self.refuse:
            raise SendRefused("local fake wire refused endpoint")
        receipt = f"SM-{client_ref[:12]}"
        self.messages.append({
            "endpoint": endpoint,
            "body": body,
            "client_ref": client_ref,
            "receipt": receipt,
        })
        return receipt

    def last_for(self, endpoint: str) -> dict[str, str]:
        matches = [m for m in self.messages if m["endpoint"] == endpoint]
        if not matches:
            raise AssertionError(
                f"No SMS recorded for {endpoint}; recorded={self.messages!r}"
            )
        return matches[-1]


class LocalEmailWire:
    """Closed local email fake recording exact outbound messages."""

    wire = "fake"

    def __init__(self):
        self.messages: list[dict[str, str]] = []

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        receipt = f"EM-{client_ref[:12]}"
        self.messages.append({
            "endpoint": endpoint,
            "subject": subject,
            "body": body,
            "client_ref": client_ref,
            "receipt": receipt,
        })
        return receipt


class LoopbackUvicorn:
    """Real loopback uvicorn serving the FastAPI app + temp-built Vite SPA."""

    def __init__(self, app_obj):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(128)
        self.port = self.sock.getsockname()[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        config = uvicorn.Config(
            app_obj,
            host="127.0.0.1",
            port=self.port,
            log_level="warning",
            access_log=False,
        )
        self.server = uvicorn.Server(config)
        self.server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(self.server.serve(sockets=[self.sock]))
        finally:
            loop.close()

    def start(self) -> None:
        self._thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if self.server.started:
                r = httpx.get(f"{self.base_url}/healthz", timeout=2.0)
                if r.status_code == 200:
                    return
            time.sleep(0.05)
        raise RuntimeError("Loopback uvicorn server did not become ready")

    def stop(self) -> None:
        self.server.should_exit = True
        self._thread.join(timeout=10.0)
        try:
            self.sock.close()
        except OSError:
            pass


class ChromeCDP:
    """Headless Chrome 159 driven over `--remote-debugging-pipe` (fds 3 & 4)
    with isolated browser contexts and hardened process-group teardown."""

    def __init__(self, chrome_bin: str):
        self.chrome_bin = chrome_bin
        self.user_data_dir = tempfile.mkdtemp(prefix="o09-chrome-cdp-")
        self.proc: subprocess.Popen | None = None
        self._w_in: int | None = None
        self._r_out: int | None = None
        self._buf = bytearray()
        self._next_id = 0
        self._events: list[dict] = []

    def start(self) -> None:
        r_in, w_in = os.pipe()
        r_out, w_out = os.pipe()

        def _preexec() -> None:
            os.setsid()
            src_in, src_out = r_in, w_out
            if src_out == 3:
                src_out = os.dup(src_out)
            if src_in != 3:
                os.dup2(src_in, 3)
            if src_out != 4:
                os.dup2(src_out, 4)
            os.set_inheritable(3, True)
            os.set_inheritable(4, True)

        self.proc = subprocess.Popen(
            [
                self.chrome_bin,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--no-first-run",
                "--disable-background-networking",
                "--disable-sync",
                "--disable-extensions",
                "--window-size=1280,960",
                "--remote-debugging-pipe",
                f"--user-data-dir={self.user_data_dir}",
                "about:blank",
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            pass_fds=(r_in, w_out, 3, 4),
            preexec_fn=_preexec,
            close_fds=True,
        )
        os.close(r_in)
        os.close(w_out)
        self._w_in = w_in
        self._r_out = r_out
        ver = self.call("Browser.getVersion")
        if "Chrome/159" not in ver.get("product", ""):
            raise RuntimeError(f"Unexpected browser version: {ver!r}")

    def close(self) -> None:
        try:
            if self.proc is not None and self.proc.poll() is None and self._w_in is not None:
                try:
                    self._send({"id": self._alloc_id(), "method": "Browser.close", "params": {}})
                except OSError:
                    pass
        finally:
            for fd_attr in ("_w_in", "_r_out"):
                fd = getattr(self, fd_attr)
                if fd is not None:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
                    setattr(self, fd_attr, None)
            if self.proc is not None:
                if self.proc.poll() is None:
                    try:
                        os.killpg(self.proc.pid, signal.SIGTERM)
                    except (ProcessLookupError, PermissionError):
                        try:
                            self.proc.terminate()
                        except ProcessLookupError:
                            pass
                    try:
                        self.proc.wait(timeout=4.0)
                    except subprocess.TimeoutExpired:
                        try:
                            os.killpg(self.proc.pid, signal.SIGKILL)
                        except (ProcessLookupError, PermissionError):
                            try:
                                self.proc.kill()
                            except ProcessLookupError:
                                pass
                        self.proc.wait(timeout=4.0)
                if self.proc.stderr is not None:
                    try:
                        self.proc.stderr.close()
                    except OSError:
                        pass
                self.proc = None
            shutil.rmtree(self.user_data_dir, ignore_errors=True)

    def _alloc_id(self) -> int:
        self._next_id += 1
        return self._next_id

    def _send(self, msg: dict) -> None:
        assert self._w_in is not None
        raw = json.dumps(msg).encode("utf-8") + b"\0"
        view = memoryview(raw)
        sent = 0
        while sent < len(raw):
            n = os.write(self._w_in, view[sent:])
            if n <= 0:
                raise RuntimeError("CDP pipe write failed")
            sent += n

    def _recv_one(self, deadline: float) -> dict:
        assert self._r_out is not None
        while True:
            nul = self._buf.find(0)
            if nul != -1:
                frame = bytes(self._buf[:nul])
                del self._buf[: nul + 1]
                return json.loads(frame.decode("utf-8"))
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Timed out waiting for Chrome CDP response")
            ready, _, _ = select.select([self._r_out], [], [], min(remaining, 0.25))
            if ready:
                chunk = os.read(self._r_out, 65536)
                if not chunk:
                    stderr_text = ""
                    if self.proc and self.proc.stderr:
                        stderr_text = self.proc.stderr.read().decode("utf-8", "replace")[:800]
                    raise RuntimeError(f"Chrome CDP pipe closed unexpectedly: {stderr_text}")
                self._buf.extend(chunk)

    def call(
        self,
        method: str,
        params: dict | None = None,
        *,
        session_id: str | None = None,
        timeout: float = 20.0,
    ) -> dict:
        req_id = self._alloc_id()
        payload: dict = {"id": req_id, "method": method, "params": params or {}}
        if session_id is not None:
            payload["sessionId"] = session_id
        self._send(payload)
        deadline = time.monotonic() + timeout
        while True:
            msg = self._recv_one(deadline)
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']!r}")
                return msg.get("result", {})
            self._events.append(msg)

    def new_page(self) -> "ChromePage":
        ctx = self.call("Target.createBrowserContext")["browserContextId"]
        target = self.call(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": ctx},
        )["targetId"]
        sid = self.call(
            "Target.attachToTarget",
            {"targetId": target, "flatten": True},
        )["sessionId"]
        self.call("Page.enable", session_id=sid)
        self.call("Runtime.enable", session_id=sid)
        self.call("Network.enable", session_id=sid)
        self.call(
            "Emulation.setDeviceMetricsOverride",
            {"width": 1280, "height": 960, "deviceScaleFactor": 1, "mobile": False},
            session_id=sid,
        )
        return ChromePage(self, ctx, target, sid)


class ChromePage:
    """Single isolated browser-context tab (fresh cookie jar per page)."""

    def __init__(self, cdp: ChromeCDP, context_id: str, target_id: str, session_id: str):
        self.cdp = cdp
        self.context_id = context_id
        self.target_id = target_id
        self.session_id = session_id

    def close(self) -> None:
        try:
            self.cdp.call("Target.closeTarget", {"targetId": self.target_id})
        except Exception:
            pass
        try:
            self.cdp.call("Target.disposeBrowserContext", {"browserContextId": self.context_id})
        except Exception:
            pass

    def goto(self, url: str, *, wait_seconds: float = 15.0) -> None:
        self.cdp.call("Page.navigate", {"url": url}, session_id=self.session_id)
        deadline = time.monotonic() + wait_seconds
        while time.monotonic() < deadline:
            ready = self.eval("document.readyState === 'complete'")
            if ready:
                return
            time.sleep(0.05)
        raise TimeoutError(f"Page did not reach readyState=complete for {url}")

    def eval(self, expression: str, *, await_promise: bool = False):
        res = self.cdp.call(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
            session_id=self.session_id,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception in page: {res['exceptionDetails']!r}")
        return res.get("result", {}).get("value")

    def wait_for(self, js_predicate: str, *, timeout: float = 15.0, desc: str = "") -> None:
        deadline = time.monotonic() + timeout
        last_err: Exception | None = None
        while time.monotonic() < deadline:
            try:
                if self.eval(f"Boolean({js_predicate})"):
                    return
            except Exception as exc:  # noqa: BLE001
                last_err = exc
            time.sleep(0.06)
        snap = ""
        try:
            snap = str(self.eval("document.body ? document.body.innerText.slice(0, 1200) : ''"))
        except Exception:
            pass
        raise AssertionError(
            f"Timed out waiting for {desc or js_predicate} (last_err={last_err!r}); "
            f"page text snapshot:\n{snap}"
        )

    def body_text(self) -> str:
        return str(self.eval("document.body ? document.body.innerText : ''"))

    def document_html(self) -> str:
        return str(self.eval("document.documentElement.outerHTML"))

    def section_text(self, selector: str) -> str:
        return str(
            self.eval(
                f"(() => {{ const el = document.querySelector({json.dumps(selector)}); "
                f"return el ? (el.textContent || '') : ''; }})()"
            )
        )

    def cookies(self) -> list[dict]:
        return self.cdp.call("Network.getCookies", session_id=self.session_id).get("cookies", [])

    def set_input_value(self, selector: str, value: str) -> None:
        ok = self.eval(
            f"""(() => {{
                const el = document.querySelector({json.dumps(selector)});
                if (!el) return false;
                el.focus();
                const proto = el instanceof HTMLTextAreaElement
                    ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
                const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
                setter.call(el, {json.dumps(value)});
                el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                el.dispatchEvent(new Event('change', {{ bubbles: true }}));
                return true;
            }})()"""
        )
        if not ok:
            raise AssertionError(f"Input selector not found: {selector}")

    def click(self, selector: str) -> None:
        ok = self.eval(
            f"""(() => {{
                const el = document.querySelector({json.dumps(selector)});
                if (!el || el.disabled) return false;
                el.scrollIntoView({{ block: 'center' }});
                el.click();
                return true;
            }})()"""
        )
        if not ok:
            raise AssertionError(f"Clickable selector missing or disabled: {selector}")

    def press_enter(self, selector: str) -> None:
        ok = self.eval(
            f"""(() => {{
                const el = document.querySelector({json.dumps(selector)});
                if (!el || el.disabled) return false;
                el.scrollIntoView({{ block: 'center' }});
                el.focus();
                return true;
            }})()"""
        )
        if not ok:
            raise AssertionError(f"Focusable selector missing or disabled: {selector}")
        self.cdp.call(
            "Input.dispatchKeyEvent",
            {"type": "keyDown", "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13},
            session_id=self.session_id,
        )
        self.cdp.call(
            "Input.dispatchKeyEvent",
            {"type": "keyUp", "key": "Enter", "code": "Enter", "windowsVirtualKeyCode": 13},
            session_id=self.session_id,
        )

    def sign_in_console(self, base_url: str, handle: str, password: str, card_id: str | None = None) -> None:
        target = f"{base_url}/console?card={card_id}" if card_id else f"{base_url}/console"
        self.goto(target)
        self.wait_for("document.querySelector('section.signin form')", desc="console sign-in form")
        self.set_input_value("section.signin input[type='text'], section.signin input:not([type='password'])", handle)
        self.set_input_value("section.signin input[type='password']", password)
        self.click("section.signin button[type='submit']")
        # Masthead renders tenant + display_name (uppercased by CSS); sign-in form disappears once whoami resolves.
        self.wait_for(
            "!document.querySelector('section.signin') && "
            "document.querySelector('.mast .meta') && "
            "!document.querySelector('.mast .meta').innerText.toLowerCase().includes('no operator')",
            desc=f"console signed in as {handle}",
        )


def _extract_token(sms_body: str) -> str:
    match = re.search(r"/n/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\b", sms_body)
    if not match:
        raise AssertionError(f"No canonical /n/<uuid> token found in SMS body: {sms_body!r}")
    return match.group(1)


class SweepO09M11CorrectionTest(unittest.TestCase):
    """Five live end-to-end tests proving UX O09 + M11 baseline behavior on
    main@60b7c032 across PG18 (`spine_app` + FORCE RLS), FastAPI/uvicorn,
    temp-built Vite SPA, closed local wires, and live Chrome 159 CDP."""

    @classmethod
    def setUpClass(cls):
        if os.environ.get("SPINE_TEST_WORKER") != "5877":
            raise RuntimeError(
                "Run with SPINE_TEST_WORKER=5877 for isolated PG18 container"
            )
        cls._tmpdir = pathlib.Path(tempfile.mkdtemp(prefix="o09-m11-sweep-"))
        cls.addClassCleanup(shutil.rmtree, cls._tmpdir, True)

        # 1. Start isolated PG18 container and prepare spine_app login
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

        cls.admin_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin_conn.close)
        cls._app_pw = "o09-m11-spine-app-" + secrets.token_hex(8)
        with cls.admin_conn.cursor() as cur:
            cur.execute(f"ALTER ROLE spine_app LOGIN PASSWORD '{cls._app_pw}'")
        cls.addClassCleanup(
            cls.admin_conn.execute, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL"
        )
        cls.app_dsn = (
            f"postgresql://spine_app:{cls._app_pw}@127.0.0.1:{db_util.PORT}/postgres"
        )

        # 2. Seed fictional campus graph, members, contacts, and timezone
        cls._seed_campus()

        # 3. Verify spine_app identity + FORCE RLS enforcement on real PG18
        cls.app_conn = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)
        with cls.app_conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_roles WHERE rolname = current_user"
            )
            role, is_super, is_bypass = cur.fetchone()
            assert role == "spine_app" and not is_super and not is_bypass, (
                f"Expected non-superuser non-bypassrls spine_app, got {(role, is_super, is_bypass)}"
            )
            # Without app.tenant_id set, FORCE RLS hides all cards
            cur.execute("SELECT count(*) FROM spine.cards")
            assert cur.fetchone()[0] == 0
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # 4. Generate local synthetic RFC-3161 TSA
        tsa_dir = cls._tmpdir / "tsa"
        tsa_dir.mkdir()
        local_tsa._generate_local_tsa(str(tsa_dir))
        cls.tsa_sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": str(tsa_dir)})
        cls.tsa_ca_pem = cls.tsa_sign.pin

        # 5. Build Vite SPA into temp directory & mount on FastAPI app
        spa_stage = cls._tmpdir / "spa-stage"
        spa_stage.mkdir()
        cls.spa_dist = _build_temp_spa(spa_stage)
        cls._orig_routes = list(api_app.app.routes)
        api_app.mount_console(api_app.app, cls.spa_dist)
        cls.addClassCleanup(cls._restore_routes)

        # 6. Start real loopback uvicorn + set app environment to spine_app DSN
        cls._saved_env = {
            k: os.environ.get(k)
            for k in (
                "SPINE_DATABASE_URL",
                "SPINE_TENANT_ID",
                "SPINE_SESSION_SECRET",
                "SPINE_PAGE_BASE_URL",
            )
        }
        cls.server = LoopbackUvicorn(api_app.app)
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "o09-m11-session-secret-" + secrets.token_hex(16)
        os.environ["SPINE_PAGE_BASE_URL"] = cls.server.base_url
        cls.addClassCleanup(cls._restore_env)
        cls.server.start()
        cls.addClassCleanup(cls.server.stop)
        cls.base_url = cls.server.base_url

        # 7. Launch live headless Chrome 159 via CDP pipe with hardened killpg teardown
        cls.chrome = ChromeCDP(_find_chrome())
        cls.chrome.start()
        cls.addClassCleanup(cls.chrome.close)

        # 8. Seed a dedicated untouched control card + notice + recipient
        cls._seed_control_card()

    @classmethod
    def _restore_routes(cls) -> None:
        api_app.app.router.routes[:] = cls._orig_routes

    @classmethod
    def _restore_env(cls) -> None:
        for key, old in cls._saved_env.items():
            if old is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = old

    @classmethod
    def _seed_campus(cls) -> None:
        with cls.admin_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, T1),
            )
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (o09-m11)', "
                "'2026-08-13', 'o09+m11 sweep campus') ON CONFLICT DO NOTHING",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s) "
                "ON CONFLICT DO NOTHING",
                (
                    T1,
                    RELEASE,
                    cls.ontology,
                    '{"source":"synthetic fixture","ingestion_run":"o09-m11"}',
                ),
            )
            for node, kind, label in (
                (HALL, "space", "Meridian O09 Hall"),
                (CTRL_HALL, "space", "Meridian Control Annex"),
                (DESK, "duty_seat", "Meridian Facilities Desk"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, epistemic_class, "
                    "provenance) VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', "
                    "'{\"source_document\":\"o09-plan.pdf\"}') ON CONFLICT DO NOTHING",
                    (T1, RELEASE, cls.ontology, node, kind, label),
                )
            for src in (HALL, CTRL_HALL):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                    "ontology_release, edge_type, src_node, dst_node, epistemic_class, "
                    "provenance, attrs) VALUES (%s, %s, %s, 'route_to', %s, %s, "
                    "'asserted_fact', '{\"source_document\":\"o09-plan.pdf\"}', "
                    "'{\"issue_class\":\"utility.electric_power\"}')",
                    (T1, RELEASE, cls.ontology, src, DESK),
                )
            # Grant ops-lead approver authority on HALL so ops-lead can issue
            # and own harm corrections in test_3 (making held_by='ops-lead').
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, %s, 'approver', %s, 'hand:o09-m11-fixture') "
                "ON CONFLICT DO NOTHING",
                (T1, OPS, HALL),
            )
            # Residents of HALL: member-a, member-b, member-c
            for ref in (MEMBER_A, MEMBER_B, MEMBER_C):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (T1, ref, HALL, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                    (T1, ref, PHONES[ref], NOW - timedelta(hours=1), NOW),
                )
                # member-b opts out of email too so SMS STOP leaves zero reachable channels
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s, %s, 'email', %s, 'sis.contacts', %s, %s, %s)",
                    (T1, ref, EMAILS[ref], NOW - timedelta(hours=1), NOW, ref == MEMBER_B),
                )
            # Untouched control resident on CTRL_HALL
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (T1, CTRL_MEMBER, CTRL_HALL, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (T1, CTRL_MEMBER, PHONES[CTRL_MEMBER], NOW - timedelta(hours=1), NOW),
            )

    @classmethod
    def _understanding(cls, *, entity_ref: str = HALL, urgency: str = "elevated"):
        def call(step, prompt, on_progress):
            on_progress()
            base = {"rationale": "fictional sweep fixture", "confidence": 0.94}
            return {
                "u1": {**base, "campus_relevant": True, "emergency_like": False, "person_implicating": False},
                "u2": {**base, "leaf": "utility.electric_power"},
                "u3": {
                    **base,
                    "graph_release_ref": RELEASE,
                    "candidates": [{"entity_ref": entity_ref, "rank": 1, "score": 0.96}],
                },
                "u4": {**base, "urgency": urgency, "safety_adjacent": False, "person_implicating": False},
                "u5": {**base},
                "u6": {**base},
                "u7": {**base, "issue_description": f"power outage at {entity_ref}"},
                "u8": {**base},
            }[step]

        def scripted_prompt(conn, card_id, step, card_so_far, *, taxonomy_release=None, graph_release=None):
            return f"fictional prompt for {step} on {card_id}"

        return worker.Understanding(
            call=call,
            prompts_for=scripted_prompt,
            model_for=lambda _step: ("fictional-sweep-model", "v1"),
            taxonomy_release=TAXONOMY,
            window_at=lambda _now: "business_hours",
            health=DbProviderHealth(lambda: psycopg.connect(cls.app_dsn, autocommit=True)),
        )

    @classmethod
    def _beat(
        cls,
        *,
        sms: LocalSmsWire | None = None,
        email: LocalEmailWire | None = None,
        entity_ref: str = HALL,
        understanding: bool = True,
        send_clock: datetime | None = None,
        now: datetime = NOW,
    ) -> dict:
        with cls.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        out = worker.beat(
            cls.app_conn,
            tenant_id=T1,
            adapter=sms,
            email_adapter=email,
            understanding=cls._understanding(entity_ref=entity_ref) if understanding else None,
            sign=cls.tsa_sign,
            trusted_ca_pem=cls.tsa_ca_pem,
            now=now,
            send_clock=send_clock,
        )
        assert out["errors"] == {}, f"worker.beat reported errors: {out!r}"
        return out

    @classmethod
    def _login_client(cls, handle: str = DEAN, password: str = SANDBOX_PW) -> httpx.Client:
        client = httpx.Client(base_url=cls.base_url, timeout=15.0)
        try:
            r = client.post(
                "/api/console/session/login",
                json={"handle": handle, "password": password},
            )
            assert r.status_code == 200, f"Login failed for {handle}: {r.status_code} {r.text}"
        except BaseException:
            client.close()
            raise
        # httpx.Client cannot re-enter __enter__ after a request unless used via contextlib.closing
        return contextlib.closing(client)

    @classmethod
    def _seed_control_card(cls) -> None:
        with httpx.Client(base_url=cls.base_url, timeout=15.0) as anon:
            rep = anon.post(
                "/api/reports",
                json={
                    "reporter_ref": CTRL_REPORTER_EMAIL,
                    "content_text": "Control Annex hallway lights flickered during test setup.",
                },
            )
            assert rep.status_code == 200, rep.text
            cls.ctrl_card_id = rep.json()["card_id"]
        cls._beat(entity_ref=CTRL_HALL, understanding=True)
        with cls.app_conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id::text FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s AND harm_correction = false",
                (T1, cls.ctrl_card_id),
            )
            cls.ctrl_notice_id = cur.fetchone()[0]
        with cls._login_client(DEAN) as ops:
            r_inst = ops.post(
                f"/api/console/notices/{cls.ctrl_notice_id}/instruction",
                json={"line": "Control Annex direction stays untouched throughout sweep."},
            )
            assert r_inst.status_code == 200, r_inst.text
            notices = ops.get(f"/api/console/cards/{cls.ctrl_card_id}/notices").json()["notices"]
            digest = next(n["rendering_hash"] for n in notices if n["notice_id"] == cls.ctrl_notice_id)
            r_app = ops.post(
                f"/api/console/notices/{cls.ctrl_notice_id}/approve",
                json={"reason": "Control Annex routine notice", "rendering_hash": digest},
            )
            assert r_app.status_code == 200, r_app.text
        ctrl_sms = LocalSmsWire()
        cls._beat(
            sms=ctrl_sms,
            understanding=False,
            send_clock=datetime.now(timezone.utc) - timedelta(seconds=30),
        )
        cls.ctrl_sms_body = ctrl_sms.last_for(PHONES[CTRL_MEMBER])["body"]
        cls.ctrl_token = _extract_token(cls.ctrl_sms_body)
        with cls.app_conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve, protect, overlay FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, cls.ctrl_card_id),
            )
            cls.ctrl_initial_card_tuple = cur.fetchone()
            cur.execute(
                "SELECT delivery_id::text, state, fetch_count FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s",
                (T1, cls.ctrl_notice_id, CTRL_MEMBER),
            )
            cls.ctrl_delivery_id, state, fetches = cur.fetchone()
            assert state == "dispatched" and fetches == 0
        with httpx.Client(base_url=cls.base_url, timeout=15.0) as anon:
            r_page = anon.get(f"/n/{cls.ctrl_token}")
            assert r_page.status_code == 200
            cls.ctrl_initial_html = r_page.text
        with cls.app_conn.cursor() as cur:
            cur.execute(
                "SELECT fetch_count FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, cls.ctrl_delivery_id),
            )
            cls.ctrl_initial_fetches = cur.fetchone()[0]
            assert cls.ctrl_initial_fetches == 1

    def setUp(self) -> None:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        # Reset SMS consent for member-a / member-b / member-c via the real
        # inbound START webhook (channel_suppressions is append-only under trigger)
        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon:
            for ref in (MEMBER_A, MEMBER_B, MEMBER_C):
                r = anon.post(
                    "/webhooks/sms/inbound",
                    json={"from_number": PHONES[ref], "body": "START"},
                )
                self.assertEqual(r.status_code, 200, r.text)
        # Clear provider_health window so breaker never leaks across tests
        with self.admin_conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")

    def _new_draft_card(self, tag: str, instruction_line: str) -> tuple[str, str]:
        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon:
            r = anon.post(
                "/api/reports",
                json={
                    "reporter_ref": REPORTER_EMAIL,
                    "content_text": f"[{tag}] Meridian O09 Hall east stairwell is dark ({secrets.token_hex(4)}).",
                },
            )
            self.assertEqual(r.status_code, 200, r.text)
            card_id = r.json()["card_id"]
        self._beat(entity_ref=HALL, understanding=True)
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id::text, state FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s AND harm_correction = false "
                "ORDER BY created_at DESC LIMIT 1",
                (T1, card_id),
            )
            notice_id, state = cur.fetchone()
            self.assertEqual(state, "draft")
        with self._login_client(DEAN) as ops:
            r_inst = ops.post(
                f"/api/console/notices/{notice_id}/instruction",
                json={"line": instruction_line},
            )
            self.assertEqual(r_inst.status_code, 200, r_inst.text)
        return card_id, notice_id

    def _approve_notice(self, notice_id: str, card_id: str, reason: str, handle: str = DEAN) -> str:
        with self._login_client(handle) as ops:
            notices = ops.get(f"/api/console/cards/{card_id}/notices").json()["notices"]
            digest = next(n["rendering_hash"] for n in notices if n["notice_id"] == notice_id)
            r = ops.post(
                f"/api/console/notices/{notice_id}/approve",
                json={"reason": reason, "rendering_hash": digest},
            )
            self.assertEqual(r.status_code, 200, r.text)
            return r.json()["approval_id"]

    def _event_id(self, card_id: str, literal: str, *, notice_id: str | None = None) -> str:
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT event_id::text, payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = %s "
                "ORDER BY seq ASC",
                (T1, card_id, literal),
            )
            rows = cur.fetchall()
        for eid, payload in rows:
            if notice_id is None or payload.get("notice_id") == notice_id:
                return eid
        self.fail(f"No folded event {literal!r} (notice_id={notice_id}) on card {card_id}")

    def _delivery_row(self, notice_id: str, member_ref: str, channel: str = "sms") -> tuple:
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT delivery_id::text, page_token::text, state, fetch_count, "
                "       first_fetched_at, receipt_ref, detail "
                "FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s "
                "  AND recipient_ref = %s AND channel = %s",
                (T1, notice_id, member_ref, channel),
            )
            row = cur.fetchone()
            self.assertIsNotNone(row, f"Missing {channel} delivery row for {member_ref} on {notice_id}")
            return row

    def _fetch_notice_in_zero_cookie_chrome(self, token: str) -> dict:
        page = self.chrome.new_page()
        try:
            self.assertEqual(page.cookies(), [])
            page.goto(f"{self.base_url}/n/{token}")
            self.assertEqual(page.cookies(), [], "Notice page must set zero cookies")
            return {
                "text": page.body_text(),
                "html": page.document_html(),
                "anchors": page.eval("document.querySelectorAll('a[href]').length"),
                "forms": page.eval("document.querySelectorAll('form').length"),
                "buttons": page.eval("document.querySelectorAll('button').length"),
                "inputs": page.eval("document.querySelectorAll('input,select,textarea').length"),
            }
        finally:
            page.close()

    def _advance_card_to_resolved(
        self, card_id: str, notice_id: str, *, assignee: str = DEAN
    ) -> None:
        """Walk an active card (whose N1 is already notice_active) to `resolved`
        via HTTP console acts + record_poll + worker.beat."""
        with self._login_client(DEAN) as ops:
            r_res = ops.post(
                f"/api/console/notices/{notice_id}/resolve",
                json={"reason": "Initial Hall east stairwell outage declared resolved"},
            )
            self.assertEqual(r_res.status_code, 200, r_res.text)
            r_assign = ops.post(
                f"/api/console/cards/{card_id}/assign",
                json={"assignee_ref": assignee, "ack_minutes": 30},
            )
            self.assertEqual(r_assign.status_code, 200, r_assign.text)
            aid = r_assign.json()["assignment_id"]
        with self._login_client(assignee) as assignee_client:
            r_ack = assignee_client.post(f"/api/console/assignments/{aid}/acknowledge", json={})
            self.assertEqual(r_ack.status_code, 200, r_ack.text)
        with self._login_client(DEAN) as ops:
            with self.app_conn.cursor() as cur:
                cur.execute(
                    "SELECT wo_id::text FROM spine.work_orders "
                    "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at LIMIT 1",
                    (T1, card_id),
                )
                wo_id = cur.fetchone()[0]
            record_poll(
                self.app_conn,
                tenant_id=T1,
                wo_id=wo_id,
                result=PollResult(their_ref=wo_id, status="closed"),
            )
            for t in ops.get("/api/console/stale").json()["tasks"]:
                if t["card_id"] == card_id:
                    r_st = ops.post(
                        f"/api/console/stale/{t['task_id']}/resolve",
                        json={"reason": "Assigned and acknowledged at desk"},
                    )
                    self.assertEqual(r_st.status_code, 200, r_st.text)
            r_att = ops.post(
                f"/api/console/cards/{card_id}/attest-verification",
                json={
                    "reason_code": "effect_requires_instrumented_or_regulated_test",
                    "evidence": "Panel meter verified east stairwell circuit energized.",
                    "override_reason": "Instrumented electrical check replaces sample send.",
                },
            )
            self.assertEqual(r_att.status_code, 200, r_att.text)
        with self.app_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET protect = 'protect_complete' "
                "WHERE tenant_id = %s AND card_id = %s AND protect <> 'protect_complete'",
                (T1, card_id),
            )
        out = self._beat(sms=LocalSmsWire(), understanding=False)
        self.assertGreaterEqual(out["terminal"]["resolved"], 1, out["terminal"])
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve, protect FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone(), ("resolved", "verified_resolved", "protect_complete"))

    # =========================================================================
    # TEST 1
    # =========================================================================
    def test_1_first_missing_ui_steps_and_correction_boundary_before_after(self):
        """Prove first missing UI steps vs. existing UI/API controls, capture
        immediate BEFORE vs. AFTER POST /cards/{id}/corrections across console
        views + zero-cookie Chrome 159 on N1, contrast with N1 resolve and with
        a pre-dispatch Chrome CardNoticeActions withdrawal."""
        console_src = REPO / "web" / "src" / "console"
        non_test_ts = sorted(
            p for p in console_src.glob("*.ts*") if ".test." not in p.name
        )
        # Strip JS comments when verifying zero executable UI controls for
        # corrections, confessions, reopen, or last_inch_holders acknowledgment:
        ui_code_only = "\n".join(
            re.sub(r"//.*|/\*[\s\S]*?\*/", "", p.read_text(encoding="utf-8"))
            for p in non_test_ts
        )
        self.assertNotIn("/corrections", ui_code_only)
        self.assertNotIn("/confessions", ui_code_only)
        self.assertNotIn("/reopen", ui_code_only)
        self.assertNotIn("acked_at", ui_code_only)
        self.assertNotIn("acked_by", ui_code_only)
        self.assertNotIn("last_inch_holders", ui_code_only)
        # Meanwhile Holds.tsx DOES wire POST /api/console/notices/{id}/resolve
        # for notice_active notices, and CardNoticeActions.tsx wires only withdraw + instruction:
        cna_code = (console_src / "CardNoticeActions.tsx").read_text(encoding="utf-8")
        holds_code = (console_src / "Holds.tsx").read_text(encoding="utf-8")
        self.assertIn("/withdraw", cna_code)
        self.assertIn("/instruction", cna_code)
        self.assertNotIn("/resolve", cna_code)
        self.assertIn("/notices/${n.notice_id}/resolve", holds_code)

        # ── Part A: Pre-dispatch Chrome CardNoticeActions withdrawal contrast ─
        w_card, w_notice = self._new_draft_card(
            "t1-withdraw", "Use the south stairs while lights are serviced."
        )
        self._approve_notice(w_notice, w_card, "Approved before recall contrast")
        w_page = self.chrome.new_page()
        try:
            w_page.sign_in_console(self.base_url, DEAN, SANDBOX_PW, card_id=w_card)
            w_page.wait_for(
                "document.querySelector('section[aria-label=\"Card and notice actions\"] summary')",
                desc="CardNoticeActions summary",
            )
            w_page.click('section[aria-label="Card and notice actions"] summary')
            w_page.wait_for(
                f"document.querySelector('#cna-withdraw-reason-{w_notice}')",
                desc="CardNoticeActions withdraw reason input",
            )
            cna_text = w_page.section_text('section[aria-label="Card and notice actions"]')
            self.assertIn("Withdraw approved notice", cna_text)
            self.assertIn("Draft instruction line", cna_text)
            self.assertNotIn("correction", cna_text.lower())
            self.assertNotIn("confession", cna_text.lower())
            self.assertNotIn("reopen", cna_text.lower())

            w_page.set_input_value(
                f"#cna-withdraw-reason-{w_notice}",
                "Superseded before dispatch; south stairs reopened.",
            )
            # Trigger accessible #961 Confirm/Cancel step via Enter, then click Confirm
            w_page.press_enter(f"#cna-withdraw-act-{w_notice}")
            w_page.wait_for(
                f"document.querySelector('#cna-withdraw-act-{w_notice}-confirm')",
                desc="withdraw confirm button",
            )
            w_page.click(f"#cna-withdraw-act-{w_notice}-confirm")
            w_page.wait_for(
                "document.querySelector('section[aria-label=\"Card and notice actions\"]')"
                ".innerText.includes('Notice withdrawn')",
                desc="withdraw confirmation banner",
            )
            w_page.wait_for(
                "document.querySelector('section.caseroom') && "
                "document.querySelector('section.caseroom').textContent.includes('withdrawn before it flew')",
                desc="CaseRoom shows withdrawn state",
            )
        finally:
            w_page.close()
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT state, approval_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, w_notice),
            )
            self.assertEqual(cur.fetchone(), ("withdrawn", None))

        # ── Part B: Live dispatched N1 -> BEFORE vs AFTER POST /corrections ──
        n1_instruction = "Use the east stair immediately while power is off."
        card_id, n1_id = self._new_draft_card("t1-n1", n1_instruction)
        self._approve_notice(n1_id, card_id, "Initial guidance for Meridian O09 Hall")
        sms_wire = LocalSmsWire()
        # Dispatch with send_clock 30s in the past so accepted_at is past Q-28 10s prefetch window
        self._beat(
            sms=sms_wire,
            understanding=False,
            send_clock=datetime.now(timezone.utc) - timedelta(seconds=30),
        )
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT state, expiry FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (T1, n1_id),
            )
            n1_state, n1_expiry = cur.fetchone()
            self.assertEqual(n1_state, "notice_active")
            self.assertIsNotNone(n1_expiry)
        n1_sms = sms_wire.last_for(PHONES[MEMBER_A])["body"]
        n1_token = _extract_token(n1_sms)
        n1_delivery_id, _, _, fetches_0, _, _, _ = self._delivery_row(n1_id, MEMBER_A)
        self.assertEqual(fetches_0, 0)

        # Verify POST /notices/{N1}/withdraw is refused 409 once notice_active
        with self._login_client(DEAN) as ops:
            r_wd = ops.post(
                f"/api/console/notices/{n1_id}/withdraw",
                json={"reason": "Too late to recall after dispatch"},
            )
            self.assertEqual(r_wd.status_code, 409, r_wd.text)

        # BEFORE correction: inspect ordinary operator views in live Chrome 159
        op_page = self.chrome.new_page()
        try:
            op_page.sign_in_console(self.base_url, DEAN, SANDBOX_PW, card_id=card_id)
            op_page.wait_for("document.querySelector('section.caseroom article.casenote')", desc="CaseRoom loaded")
            op_page.wait_for(
                "document.querySelector('section[aria-label=\"What holds this card open\"]')",
                desc="Holds loaded",
            )
            op_page.wait_for("document.querySelector('section.escalations')", desc="Escalations loaded")
            op_page.click('section[aria-label="Card and notice actions"] summary')
            op_page.wait_for(
                "document.querySelector('section[aria-label=\"Card and notice actions\"]')"
                ".textContent.includes('No approved notices on this card to withdraw.')",
                desc="CardNoticeActions empty approved list on notice_active",
            )
            before_caseroom = op_page.section_text("section.caseroom")
            before_holds = op_page.section_text('section[aria-label="What holds this card open"]')
            before_esc = op_page.section_text("section.escalations")
            before_cna = op_page.section_text('section[aria-label="Card and notice actions"]')
            # CaseRoom renders triad + delivery honesty for notice_active (note:
            # draftwell only mounts inside SignPanel for approvable drafts, so
            # once dispatched the notice's words are on the API `words.body` and
            # reader page, NOT in CaseRoom's rendered DOM).
            self.assertIn("live · elevated", before_caseroom)
            self.assertIn("Initial guidance for Meridian O09 Hall", before_caseroom)
            self.assertIn("the wire proves dispatched, no more — never a read", before_caseroom)
            self.assertNotIn(n1_instruction, before_caseroom)
            with self._login_client(DEAN) as ops:
                before_n1_api = next(
                    n for n in ops.get(f"/api/console/cards/{card_id}/notices").json()["notices"]
                    if n["notice_id"] == n1_id
                )
            self.assertIn(n1_instruction, before_n1_api["words"]["body"])
            self.assertEqual(before_n1_api["words"]["source"], "signed_artifact")
            self.assertIn("notice_active", before_holds)
            self.assertIn("Hold to resolve the notice", before_holds)
            self.assertNotIn("correction_not_sealed", before_holds)
            self.assertIn("No approved notices on this card to withdraw.", before_cna)
            self.assertIn("No draft or pending-approval notices on this card.", before_cna)

            # BEFORE correction: zero-cookie Chrome 159 reads N1 reader link
            n1_before = self._fetch_notice_in_zero_cookie_chrome(n1_token)
            self.assertIn(n1_instruction, n1_before["text"])
            self.assertIn("This notice is valid until", n1_before["text"])
            self.assertNotIn(TEXT_CORRECTED, n1_before["text"])
            self.assertNotIn(TEXT_RESOLVED_BANNER, n1_before["text"])
            self.assertEqual(self._delivery_row(n1_id, MEMBER_A)[3], 1)

            # Trigger POST /cards/{id}/corrections naming corrects_notice_id = N1
            # BEFORE worker.beat folds!
            n1_approved_event = self._event_id(card_id, "notice.approved", notice_id=n1_id)
            with self._login_client(DEAN) as ops:
                r_corr = ops.post(
                    f"/api/console/cards/{card_id}/corrections",
                    json={
                        "corrects_event_id": n1_approved_event,
                        "corrects_notice_id": n1_id,
                        "reason": "East stair was actually dark; residents were misdirected.",
                        "harmed_recipients": [MEMBER_A, MEMBER_B],
                    },
                )
                self.assertEqual(r_corr.status_code, 200, r_corr.text)
                self.assertEqual(
                    r_corr.json(),
                    {"staged": True, "harm_correction": True, "issued_by": DEAN},
                )

            # Verify correction is STAGED (not yet folded)
            with self.app_conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s "
                    "  AND literal = 'correction.issued' AND NOT folded",
                    (T1, card_id),
                )
                self.assertEqual(cur.fetchone()[0], 1)

            # IMMEDIATE AFTER (before worker.beat folds): reload operator console
            op_page.goto(f"{self.base_url}/console?card={card_id}")
            op_page.wait_for("document.querySelector('section.caseroom article.casenote')", desc="CaseRoom reloaded")
            op_page.wait_for(
                "document.querySelector('section[aria-label=\"What holds this card open\"]') && "
                "document.querySelector('section[aria-label=\"What holds this card open\"]').textContent.includes('correction_not_sealed')",
                desc="Holds shows correction_not_sealed before fold",
            )
            after_caseroom = op_page.section_text("section.caseroom")
            after_holds = op_page.section_text('section[aria-label="What holds this card open"]')
            after_esc = op_page.section_text("section.escalations")
            # CaseRoom DOM and API notice record for N1 are 100% unchanged after
            # staging POST /cards/{id}/corrections (no correction flag on N1!)
            self.assertEqual(after_caseroom, before_caseroom)
            with self._login_client(DEAN) as ops:
                after_n1_api = next(
                    n for n in ops.get(f"/api/console/cards/{card_id}/notices").json()["notices"]
                    if n["notice_id"] == n1_id
                )
            self.assertEqual(after_n1_api, before_n1_api)
            # Holds immediately surfaces active correction_not_sealed (2 harmed, no member_ref)
            self.assertIn("correction_not_sealed", after_holds)
            self.assertIn("2 harmed", after_holds)
            self.assertNotIn(MEMBER_A, after_holds)
            self.assertNotIn(MEMBER_B, after_holds)
            # Escalations unchanged (no restore_reach task opened by staging correction alone)
            self.assertEqual(after_esc, before_esc)

            # IMMEDIATE AFTER (before fold): zero-cookie Chrome 159 on N1 reader link
            n1_after_corr = self._fetch_notice_in_zero_cookie_chrome(n1_token)
            self.assertNotIn(n1_instruction, n1_after_corr["text"])
            self.assertIn(TEXT_CORRECTED, n1_after_corr["text"])
            self.assertIn(DRAFT_MARK, n1_after_corr["text"])
            # STILL notice_active -> NO ending banner, STILL valid until <future_expiry>,
            # STILL increments fetch_count, ZERO link to N2, ZERO explanation of what changed
            self.assertNotIn(TEXT_RESOLVED_BANNER, n1_after_corr["text"])
            self.assertIn("This notice is valid until", n1_after_corr["text"])
            self.assertNotIn("Its recorded expiry was", n1_after_corr["text"])
            self.assertEqual(n1_after_corr["anchors"], 0)
            self.assertEqual(n1_after_corr["forms"], 0)
            self.assertEqual(n1_after_corr["buttons"], 0)
            self.assertNotIn("East stair was actually dark", n1_after_corr["text"])
            self.assertEqual(self._delivery_row(n1_id, MEMBER_A)[3], 2)

            # Fold + authorize confession N2 to also verify CaseRoom disables standard
            # approval on harm_correction notices (note: confession is already 'approved'
            # when created; also verify API /approve returns 409 on harm_correction and
            # CaseRoom renders zero SignPanel for N2).
            self._beat(sms=None, understanding=False)
            corr_ev_id = self._event_id(card_id, "correction.issued")
            with self._login_client(DEAN) as ops:
                r_conf = ops.post(
                    f"/api/console/cards/{card_id}/confessions",
                    json={
                        "correction_event_id": corr_ev_id,
                        "expiry": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
                    },
                )
                self.assertEqual(r_conf.status_code, 200, r_conf.text)
                n2_id = r_conf.json()["notice_id"]
                r_std_approve = ops.post(
                    f"/api/console/notices/{n2_id}/approve",
                    json={"reason": "Attempt standard approval on harm_correction"},
                )
                self.assertEqual(r_std_approve.status_code, 409, r_std_approve.text)
                card_notices = ops.get(f"/api/console/cards/{card_id}/notices").json()["notices"]
                n2_meta = next(n for n in card_notices if n["notice_id"] == n2_id)
                self.assertTrue(n2_meta["harm_correction"])
                self.assertFalse(n2_meta["approvable"])

            op_page.goto(f"{self.base_url}/console?card={card_id}")
            op_page.wait_for(
                "document.querySelector('section.caseroom') && "
                "document.querySelector('section.caseroom').textContent.includes('harm correction')",
                desc="CaseRoom renders N2 harm correction",
            )
            self.assertEqual(
                op_page.eval("document.querySelectorAll('section.caseroom .theact').length"),
                0,
                "CaseRoom must render zero standard SignPanel/RefusePanel on N1/N2",
            )

            # ── Part C: Contrast with post-correction POST /notices/{N1}/resolve ──
            with self._login_client(DEAN) as ops:
                r_n1_res = ops.post(
                    f"/api/console/notices/{n1_id}/resolve",
                    json={"reason": "Superseded notice N1 closed after correction issued"},
                )
                self.assertEqual(r_n1_res.status_code, 200, r_n1_res.text)

            n1_after_resolve = self._fetch_notice_in_zero_cookie_chrome(n1_token)
            self.assertIn(TEXT_RESOLVED_BANNER, n1_after_resolve["text"])
            self.assertIn("Its recorded expiry was", n1_after_resolve["text"])
            self.assertNotIn("This notice is valid until", n1_after_resolve["text"])
            self.assertIn(TEXT_CORRECTED, n1_after_resolve["text"])
            self.assertIn(DRAFT_MARK, n1_after_resolve["text"])
            self.assertNotIn(n1_instruction, n1_after_resolve["text"])
            self.assertIn("Opening this page was not added to this notice's delivery record.", n1_after_resolve["text"])
            self.assertEqual(n1_after_resolve["anchors"], 0)
            self.assertNotIn(n2_id, n1_after_resolve["html"])
            # fetch_count stopped incrementing once resolved (stays at 2)
            self.assertEqual(self._delivery_row(n1_id, MEMBER_A)[3], 2)
        finally:
            op_page.close()

    # =========================================================================
    # TEST 2
    # =========================================================================
    def test_2_older_message_arrives_last_and_reader_actions(self):
        """Simulate out-of-order SMS arrival (N2 arrives first, older N1 arrives
        last), verify exact SMS bodies and live Chrome 159 reader pages for N1
        and N2, plus negative control when corrects_notice_id is omitted."""
        n1_instruction = "Take the east corridor exit; west lobby closed."
        card_id, n1_id = self._new_draft_card("t2-ooo", n1_instruction)
        self._approve_notice(n1_id, card_id, "Original east corridor guidance")
        sms_n1 = LocalSmsWire()
        t_n1_send = datetime.now(timezone.utc) - timedelta(seconds=60)
        self._beat(sms=sms_n1, understanding=False, send_clock=t_n1_send)
        n1_sms_body = sms_n1.last_for(PHONES[MEMBER_A])["body"]
        n1_token = _extract_token(n1_sms_body)

        # Issue harm correction naming corrects_notice_id = N1, fold, authorize N2, dispatch N2
        n1_approved_event = self._event_id(card_id, "notice.approved", notice_id=n1_id)
        with self._login_client(DEAN) as ops:
            r_corr = ops.post(
                f"/api/console/cards/{card_id}/corrections",
                json={
                    "corrects_event_id": n1_approved_event,
                    "corrects_notice_id": n1_id,
                    "reason": "East corridor was obstructed; use the north ramp instead.",
                    "harmed_recipients": [MEMBER_A],
                },
            )
            self.assertEqual(r_corr.status_code, 200, r_corr.text)
        self._beat(sms=None, understanding=False)
        corr_event_id = self._event_id(card_id, "correction.issued")
        with self._login_client(DEAN) as ops:
            r_conf = ops.post(
                f"/api/console/cards/{card_id}/confessions",
                json={
                    "correction_event_id": corr_event_id,
                    "expiry": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
                },
            )
            self.assertEqual(r_conf.status_code, 200, r_conf.text)
            n2_id = r_conf.json()["notice_id"]
        sms_n2 = LocalSmsWire()
        t_n2_send = datetime.now(timezone.utc) - timedelta(seconds=30)
        self._beat(sms=sms_n2, understanding=False, send_clock=t_n2_send)
        n2_sms_body = sms_n2.last_for(PHONES[MEMBER_A])["body"]
        n2_token = _extract_token(n2_sms_body)

        # Simulate handset inbox receiving N2 FIRST, and older superseded N1 LAST
        handset_inbox = [
            {"arrival_order": 1, "notice": "N2", "body": n2_sms_body, "token": n2_token},
            {"arrival_order": 2, "notice": "N1", "body": n1_sms_body, "token": n1_token},
        ]
        # Verify N1 SMS body still carries old superseded direction text with zero
        # sequence number or withdrawal/correction marker
        self.assertIn(n1_instruction, handset_inbox[1]["body"])
        self.assertNotIn("corrected", handset_inbox[1]["body"].lower())
        self.assertNotIn("withdrawn", handset_inbox[1]["body"].lower())
        self.assertNotIn("superseded", handset_inbox[1]["body"].lower())
        self.assertNotIn(n2_token, handset_inbox[1]["body"])
        self.assertNotEqual(n1_token, n2_token)

        # Read both approval timestamps from DB for comparison with Chrome DOM
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT n.notice_id::text, a.approver_ref, a.approved_at, a.artifact->>'rendered_body' "
                "FROM spine.notices n JOIN spine.approvals a "
                "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                "WHERE n.tenant_id = %s AND n.notice_id IN (%s, %s)",
                (T1, n1_id, n2_id),
            )
            approvals = {nid: (ref, ts, body) for nid, ref, ts, body in cur.fetchall()}
        n1_approver, n1_approved_at, _ = approvals[n1_id]
        n2_approver, n2_approved_at, n2_signed_words = approvals[n2_id]
        self.assertLess(n1_approved_at, n2_approved_at)

        # Open N2 first, then N1 last in zero-cookie live Chrome 159
        n2_view = self._fetch_notice_in_zero_cookie_chrome(n2_token)
        n1_view = self._fetch_notice_in_zero_cookie_chrome(n1_token)

        # Check N2 page: new signed words + what_changed draft, zero link to N1,
        # zero interactive buttons/forms, form-action 'none'
        self.assertIn(n2_signed_words, n2_view["text"])
        self.assertIn(TEXT_WHAT_CHANGED, n2_view["text"])
        self.assertIn(DRAFT_MARK, n2_view["text"])
        self.assertNotIn(n1_id, n2_view["html"])
        self.assertNotIn(n1_token, n2_view["html"])
        self.assertEqual(n2_view["anchors"], 0)
        self.assertEqual(n2_view["forms"], 0)
        self.assertEqual(n2_view["buttons"], 0)
        self.assertEqual(n2_view["inputs"], 0)
        self.assertIn(f"Approved by {n2_approver} on {n2_approved_at}.", n2_view["text"])

        # Check N1 page (arrived last): corrected draft, zero link to N2, zero current
        # direction, zero interactive forms/buttons
        self.assertIn(TEXT_CORRECTED, n1_view["text"])
        self.assertIn(DRAFT_MARK, n1_view["text"])
        self.assertNotIn(n1_instruction, n1_view["text"])
        self.assertNotIn(n2_signed_words, n1_view["text"])
        self.assertNotIn(n2_id, n1_view["html"])
        self.assertNotIn(n2_token, n1_view["html"])
        self.assertEqual(n1_view["anchors"], 0)
        self.assertEqual(n1_view["forms"], 0)
        self.assertEqual(n1_view["buttons"], 0)
        self.assertEqual(n1_view["inputs"], 0)
        self.assertIn(f"Approved by {n1_approver} on {n1_approved_at}.", n1_view["text"])

        # Verify CSP header enforces form-action 'none' on both N1 and N2
        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon:
            for tok in (n1_token, n2_token):
                r = anon.get(f"/n/{tok}")
                self.assertEqual(r.status_code, 200)
                self.assertIn("form-action 'none'", r.headers["content-security-policy"])

        # ── Control: POST /cards/{id}/corrections OMITTING optional corrects_notice_id ─
        ctrl_instr = "Wait at the courtyard fountain until further notice."
        omit_card, omit_n1 = self._new_draft_card("t2-omit-nid", ctrl_instr)
        self._approve_notice(omit_n1, omit_card, "Control notice for omitted corrects_notice_id")
        sms_omit = LocalSmsWire()
        self._beat(
            sms=sms_omit,
            understanding=False,
            send_clock=datetime.now(timezone.utc) - timedelta(seconds=30),
        )
        omit_token = _extract_token(sms_omit.last_for(PHONES[MEMBER_A])["body"])
        omit_ev = self._event_id(omit_card, "notice.approved", notice_id=omit_n1)
        with self._login_client(DEAN) as ops:
            r_omit = ops.post(
                f"/api/console/cards/{omit_card}/corrections",
                json={
                    "corrects_event_id": omit_ev,
                    "reason": "Correction staged without optional corrects_notice_id.",
                    "harmed_recipients": [MEMBER_A],
                },
            )
            self.assertEqual(r_omit.status_code, 200, r_omit.text)
            self.assertEqual(r_omit.json()["harm_correction"], True)
        self._beat(sms=None, understanding=False)

        # Without corrects_notice_id, N1's reader page STILL shows old wrong words verbatim as valid!
        omit_view = self._fetch_notice_in_zero_cookie_chrome(omit_token)
        self.assertIn(ctrl_instr, omit_view["text"])
        self.assertIn("This notice is valid until", omit_view["text"])
        self.assertNotIn(TEXT_CORRECTED, omit_view["text"])

    # =========================================================================
    # TEST 3
    # =========================================================================
    def test_3_correction_through_open_duty_and_reasoned_closure_boundary(self):
        """Follow a reopened-card harm correction through open last-inch duty
        (member-a gateway_accepted, member-b STOP -> R1 veto -> endpoint_suppressed
        -> task_b held_by='ops-lead'), resolve N2 so Holds holds last_inch_open,
        then compare Escalations, Dispatch, Holds, CaseRoom, Ledger, and N1/N2
        reader pages BEFORE vs. AFTER closing task_b through live Chrome 159
        Escalations.tsx + worker.beat."""
        # Step 1: Member-b texts STOP on SMS through the real inbound webhook
        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon:
            r_stop = anon.post(
                "/webhooks/sms/inbound",
                json={"from_number": PHONES[MEMBER_B], "body": "STOP"},
            )
            self.assertEqual(r_stop.status_code, 200, r_stop.text)
            self.assertEqual(r_stop.json()["disposition"], "consent")

        # Step 2: Walk N1 on card -> notice_active -> resolved -> card base='resolved'
        n1_instruction = "Stay inside Meridian O09 Hall east wing during electrical check."
        card_id, n1_id = self._new_draft_card("t3-reopen", n1_instruction)
        self._approve_notice(n1_id, card_id, "Initial east wing notice")
        sms_n1 = LocalSmsWire()
        self._beat(
            sms=sms_n1,
            understanding=False,
            send_clock=datetime.now(timezone.utc) - timedelta(seconds=60),
        )
        n1_token = _extract_token(sms_n1.last_for(PHONES[MEMBER_A])["body"])
        self._advance_card_to_resolved(card_id, n1_id, assignee=OPS)

        # Step 3: Reopen card, issue correction AS ops-lead (so N2 owner_ref='ops-lead'
        # and last_inch_holders resolves held_by='ops-lead'), fold, authorize confession N2
        n1_approved_ev = self._event_id(card_id, "notice.approved", notice_id=n1_id)
        with self._login_client(OPS) as ops_client:
            r_reopen = ops_client.post(
                f"/api/console/cards/{card_id}/reopen",
                json={"reason": "Post-closure audit found east wing guidance harmed residents."},
            )
            self.assertEqual(r_reopen.status_code, 200, r_reopen.text)
            self.assertEqual(r_reopen.json()["base"], "reopened_for_correction")
            r_corr = ops_client.post(
                f"/api/console/cards/{card_id}/corrections",
                json={
                    "corrects_event_id": n1_approved_ev,
                    "corrects_notice_id": n1_id,
                    "reason": "East wing had no lighting; residents should exit via north corridor.",
                    "harmed_recipients": [MEMBER_A, MEMBER_B],
                },
            )
            self.assertEqual(r_corr.status_code, 200, r_corr.text)

        self._beat(sms=None, understanding=False)
        corr_event_id = self._event_id(card_id, "correction.issued")

        with self._login_client(OPS) as ops_client:
            r_conf = ops_client.post(
                f"/api/console/cards/{card_id}/confessions",
                json={
                    "correction_event_id": corr_event_id,
                    "expiry": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
                },
            )
            self.assertEqual(r_conf.status_code, 200, r_conf.text)
            n2_id = r_conf.json()["notice_id"]
            self.assertEqual(r_conf.json()["approved_by"], OPS)

        # Step 4: Dispatch N2 with both SMS and email local wires
        # member-a gets SMS dispatched; member-b is opted out on SMS & email -> R1 veto -> endpoint_suppressed -> task_b
        sms_n2 = LocalSmsWire()
        email_n2 = LocalEmailWire()
        self._beat(
            sms=sms_n2,
            email=email_n2,
            understanding=False,
            send_clock=datetime.now(timezone.utc) - timedelta(seconds=30),
        )
        # Verify member-b's phone was NEVER sent to by the SMS wire (R1 veto)
        self.assertNotIn(PHONES[MEMBER_B], [m["endpoint"] for m in sms_n2.messages])
        n2_sms_a = sms_n2.last_for(PHONES[MEMBER_A])
        n2_token_a = _extract_token(n2_sms_a["body"])

        # Advance member-a's SMS row via carrier DLR delivered -> gateway_accepted (0 open duties for member-a)
        record_dlr(
            self.app_conn,
            tenant_id=T1,
            provider_ref=n2_sms_a["receipt"],
            status="delivered",
            channel="sms",
        )
        self.assertEqual(self._delivery_row(n2_id, MEMBER_A, "sms")[2], "gateway_accepted")
        self.assertEqual(self._delivery_row(n2_id, MEMBER_B, "sms")[2], "endpoint_suppressed")

        # Step 5: Resolve N2 so Holds holds `last_inch_open`, blocking worker._corrected return to resolved
        with self._login_client(DEAN) as ops:
            r_res_n2 = ops.post(
                f"/api/console/notices/{n2_id}/resolve",
                json={"reason": "Confession notice window closed while manual outreach continues."},
            )
            self.assertEqual(r_res_n2.status_code, 200, r_res_n2.text)

        beat_held = self._beat(sms=LocalSmsWire(), email=LocalEmailWire(), understanding=False)
        self.assertEqual(beat_held["terminal"]["returned"], 0)
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], "reopened_for_correction")

        # Read task_b and API snapshots BEFORE closure
        with self._login_client(OPS) as ops_client:
            esc_before = ops_client.get("/api/console/escalations").json()["escalations"]
            n2_tasks = [e for e in esc_before if e["notice_id"] == n2_id]
            self.assertEqual(len(n2_tasks), 1, n2_tasks)
            task_b = n2_tasks[0]
            task_b_id = task_b["task_id"]
            self.assertEqual(task_b["member_ref"], MEMBER_B)
            self.assertTrue(task_b["notice_harm_correction"])
            self.assertEqual(task_b["reason"], "endpoint_suppressed")
            self.assertEqual(task_b["held_by"], OPS)
            # Zero open duties for member-a on N2
            self.assertFalse(any(e["member_ref"] == MEMBER_A and e["notice_id"] == n2_id for e in esc_before))

            holds_before_api = ops_client.get(f"/api/console/cards/{card_id}/holds").json()
            self.assertEqual(
                [(h["notice_id"], h["reason"], h["people"]) for h in holds_before_api["correction_holds"]],
                [(n2_id, "last_inch_open", 1)],
            )
            notices_before_api = ops_client.get(f"/api/console/cards/{card_id}/notices").json()["notices"]
            n2_deliveries_before = next(n["deliveries"] for n in notices_before_api if n["notice_id"] == n2_id)
            self.assertTrue(all(d["claims_read"] is False for d in n2_deliveries_before))

            dispatch_before_api = ops_client.get("/api/console/dispatch").json()
            fups_before = [f for f in dispatch_before_api["follow_ups"] if f["task_id"] == task_b_id]
            self.assertEqual(len(fups_before), 1)
            self.assertEqual(fups_before[0]["held_by"], OPS)
            self.assertNotIn("member_ref", fups_before[0])
            self.assertNotIn("reason", fups_before[0])
            self.assertNotIn("notice_harm_correction", fups_before[0])

        # Capture reader pages N1 & N2 HTML BEFORE closure (both resolved -> byte-stable)
        n1_html_before = self._fetch_notice_in_zero_cookie_chrome(n1_token)["html"]
        n2_html_before = self._fetch_notice_in_zero_cookie_chrome(n2_token_a)["html"]

        # Step 6: Open live Chrome 159 console signed in as ops-lead on ?card=<card_id>
        page = self.chrome.new_page()
        try:
            page.sign_in_console(self.base_url, OPS, SANDBOX_PW, card_id=card_id)
            page.wait_for(
                f"document.querySelector('#walk-{task_b_id}')",
                desc="Escalations task_b input rendered",
            )
            page.wait_for(
                f"document.querySelector('section.dispatch') && "
                f"document.querySelector('section.dispatch').innerText.includes({json.dumps(task_b_id)})",
                desc="Dispatch shows follow-up task_b",
            )
            page.wait_for(
                "document.querySelector('section[aria-label=\"What holds this card open\"]') && "
                "document.querySelector('section[aria-label=\"What holds this card open\"]').textContent.includes('last_inch_open')",
                desc="Holds shows last_inch_open",
            )
            page.wait_for("document.querySelector('section.caseroom article.casenote')", desc="CaseRoom rendered")

            esc_dom_before = page.section_text("section.escalations")
            disp_dom_before = page.section_text("section.dispatch")
            holds_dom_before = page.section_text('section[aria-label="What holds this card open"]')
            case_dom_before = page.section_text("section.caseroom")

            # Escalations is the ONLY surface naming member-b + harm_correction (for N2's task_b)
            task_b_row_text = page.eval(
                f"(() => {{ const el = document.querySelector('#walk-{task_b_id}'); "
                f"const row = el ? el.closest('.esc') : null; return row ? row.innerText : ''; }})()"
            )
            self.assertIn(MEMBER_B, task_b_row_text)
            self.assertIn("a harm correction: this person is owed an apology", task_b_row_text)
            self.assertIn(OPS, task_b_row_text)

            # Dispatch shows task_b_id & holder, omits member_ref/reason/harm_correction
            self.assertIn(task_b_id, disp_dom_before)
            self.assertIn(OPS, disp_dom_before)
            self.assertNotIn(MEMBER_B, disp_dom_before)
            self.assertNotIn("endpoint_suppressed", disp_dom_before)
            self.assertNotIn("harm correction", disp_dom_before.lower())

            # Holds shows last_inch_open without member_ref
            self.assertIn("last_inch_open", holds_dom_before)
            self.assertNotIn(MEMBER_B, holds_dom_before)
            self.assertNotIn(MEMBER_B, case_dom_before)

            # Step 7: Close task_b through live Chrome 159 Escalations.tsx (accessible Confirm flow)
            closure_note = "Visited member-b in person at hall desk and delivered north corridor notice."
            page.set_input_value(f"#walk-{task_b_id}", closure_note)
            page.press_enter(f"#close-{task_b_id}")
            page.wait_for(
                f"document.querySelector('#close-{task_b_id}-confirm')",
                desc="Escalations confirm button",
            )
            page.click(f"#close-{task_b_id}-confirm")

            # IMMEDIATELY AFTER closure (NO page reload yet):
            # - Escalations re-reads via useActed('escalations') (clearing data to null
            #   while refetching, then re-rendering without task_b)
            page.wait_for(
                f"document.querySelector('section.escalations') && "
                f"!document.querySelector('#walk-{task_b_id}')",
                desc="Escalations re-rendered without task_b immediately after closure",
            )
            self.assertIsNone(page.eval(f"document.querySelector('#close-{task_b_id}')"))
            self.assertNotIn(task_b_id, page.eval("document.querySelector('section.escalations').innerHTML"))

            # - Dispatch uses separate scope useActed('dispatch'), so it STAYS STALE until reload!
            disp_dom_stale = page.section_text("section.dispatch")
            self.assertIn(
                task_b_id,
                disp_dom_stale,
                "Dispatch should remain stale with task_b until page reload / dispatch refresh",
            )

            # Step 8: Run worker.beat -> transitions reopened_for_correction -> resolved
            # and folds restore_reach.resolved
            beat_after = self._beat(sms=LocalSmsWire(), email=LocalEmailWire(), understanding=False)
            self.assertEqual(beat_after["terminal"]["returned"], 1, beat_after["terminal"])
            with self.app_conn.cursor() as cur:
                cur.execute(
                    "SELECT base, resolve, protect, prior_terminal FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_id),
                )
                self.assertEqual(
                    cur.fetchone(),
                    ("resolved", "verified_resolved", "protect_complete", None),
                )

            # Reload console in Chrome 159 AFTER worker.beat
            page.goto(f"{self.base_url}/console?card={card_id}")
            page.wait_for(
                "document.querySelector('section[aria-label=\"What holds this card open\"] .esccalm')",
                desc="Holds calm after closure",
            )
            page.wait_for("document.querySelector('section.ledgrid article.lentry')", desc="Ledger rendered")
            page.wait_for("document.querySelector('section.dispatch')", desc="Dispatch reloaded")

            disp_dom_reloaded = page.section_text("section.dispatch")
            holds_dom_reloaded = page.section_text('section[aria-label="What holds this card open"]')
            case_dom_reloaded = page.section_text("section.caseroom")
            ledger_dom_reloaded = page.section_text("section.ledgrid")

            # Dispatch cleared on reload
            self.assertNotIn(task_b_id, disp_dom_reloaded)
            # Holds cleared last_inch_open
            self.assertNotIn("last_inch_open", holds_dom_reloaded)
            self.assertIn("Nothing holds this card open", holds_dom_reloaded)
            # Ledger renders founder-ratified headline for restore_reach.resolved with payload stripped
            self.assertIn("A human says they reached them", ledger_dom_reloaded)
            self.assertNotIn(closure_note, ledger_dom_reloaded)
            self.assertNotIn(MEMBER_B, ledger_dom_reloaded)
            # CaseRoom DOM text & aggregate delivery totals 100% unchanged
            self.assertEqual(case_dom_reloaded, case_dom_before)
        finally:
            page.close()

        # Verify CaseRoom API aggregate totals 100% unchanged & claims_read=False
        with self._login_client(OPS) as ops_client:
            notices_after_api = ops_client.get(f"/api/console/cards/{card_id}/notices").json()["notices"]
            n2_deliveries_after = next(n["deliveries"] for n in notices_after_api if n["notice_id"] == n2_id)
            self.assertEqual(n2_deliveries_after, n2_deliveries_before)
            self.assertTrue(all(d["claims_read"] is False for d in n2_deliveries_after))
            # Verify Ledger API stripped payload values (payload_keys only)
            ledger_api = ops_client.get(f"/api/console/cards/{card_id}/ledger").json()
            rr_entries = [e for e in ledger_api["entries"] if e["literal"] == "restore_reach.resolved"]
            self.assertEqual(len(rr_entries), 1)
            self.assertEqual(rr_entries[0]["actor_ref"], OPS)
            self.assertNotIn("payload", rr_entries[0])
            self.assertIn("resolved_reason", rr_entries[0]["payload_keys"])
            self.assertNotIn(MEMBER_B, json.dumps(ledger_api))
            self.assertNotIn(closure_note, json.dumps(ledger_api))

        # Verify N1 and N2 reader HTML are byte-for-byte unchanged across closure
        n1_html_after = self._fetch_notice_in_zero_cookie_chrome(n1_token)["html"]
        n2_html_after = self._fetch_notice_in_zero_cookie_chrome(n2_token_a)["html"]
        self.assertEqual(n1_html_after, n1_html_before)
        self.assertEqual(n2_html_after, n2_html_before)

    # =========================================================================
    # TEST 4
    # =========================================================================
    def test_4_six_way_separation_across_correction_lifecycle(self):
        """Empirically prove 6-way separation across DB, API, and Chrome DOM:
        (1) assignment, (2) acceptance, (3) provider evidence, (4) human contact,
        (5) closure, (6) actual reading."""
        # member-b opts out on SMS -> R1 veto -> endpoint_suppressed -> last-inch task
        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon:
            r_stop = anon.post(
                "/webhooks/sms/inbound",
                json={"from_number": PHONES[MEMBER_B], "body": "STOP"},
            )
            self.assertEqual(r_stop.status_code, 200, r_stop.text)

        card_id, n1_id = self._new_draft_card("t4-6way", "Evacuate east corridor immediately.")
        self._approve_notice(n1_id, card_id, "Six-way separation baseline notice")
        self._beat(
            sms=LocalSmsWire(),
            understanding=False,
            send_clock=datetime.now(timezone.utc) - timedelta(seconds=60),
        )
        n1_ev = self._event_id(card_id, "notice.approved", notice_id=n1_id)

        # Issue harm correction naming member-a, member-b, member-c
        with self._login_client(OPS) as ops_client:
            r_corr = ops_client.post(
                f"/api/console/cards/{card_id}/corrections",
                json={
                    "corrects_event_id": n1_ev,
                    "corrects_notice_id": n1_id,
                    "reason": "North corridor is the safe route.",
                    "harmed_recipients": [MEMBER_A, MEMBER_B, MEMBER_C],
                },
            )
            self.assertEqual(r_corr.status_code, 200, r_corr.text)
        self._beat(sms=None, understanding=False)
        corr_ev = self._event_id(card_id, "correction.issued")
        with self._login_client(OPS) as ops_client:
            r_conf = ops_client.post(
                f"/api/console/cards/{card_id}/confessions",
                json={
                    "correction_event_id": corr_ev,
                    "expiry": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
                },
            )
            self.assertEqual(r_conf.status_code, 200, r_conf.text)
            n2_id = r_conf.json()["notice_id"]

        # Dispatch N2: member-a -> dispatched then DLR gateway_accepted;
        # member-c -> stays dispatched (no DLR); member-b -> endpoint_suppressed -> task_b
        sms_n2 = LocalSmsWire()
        email_n2 = LocalEmailWire()
        self._beat(
            sms=sms_n2,
            email=email_n2,
            understanding=False,
            send_clock=datetime.now(timezone.utc) - timedelta(seconds=30),
        )
        rec_a = sms_n2.last_for(PHONES[MEMBER_A])
        token_a = _extract_token(rec_a["body"])
        record_dlr(
            self.app_conn,
            tenant_id=T1,
            provider_ref=rec_a["receipt"],
            status="delivered",
            channel="sms",
        )

        # (3) PROVIDER EVIDENCE in DB: three distinct provider states on N2 SMS
        row_a = self._delivery_row(n2_id, MEMBER_A, "sms")
        row_b = self._delivery_row(n2_id, MEMBER_B, "sms")
        row_c = self._delivery_row(n2_id, MEMBER_C, "sms")
        self.assertEqual(row_a[2], "gateway_accepted")
        self.assertEqual(row_b[2], "endpoint_suppressed")
        self.assertEqual(row_c[2], "dispatched")
        self.assertEqual(row_a[3], 0)
        self.assertEqual(row_b[3], 0)
        self.assertEqual(row_c[3], 0)

        # (1) ASSIGNMENT vs. (2) ACCEPTANCE in DB, API, and Chrome DOM
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT t.task_id::text, h.holder_ref, h.basis, h.assigned_at, "
                "       h.acked_at, h.acked_by, t.resolved_at, t.resolved_by, t.resolved_reason "
                "FROM spine.restore_reach_tasks t "
                "JOIN spine.last_inch_holders h "
                "  ON h.tenant_id = t.tenant_id AND h.task_id = t.task_id AND h.ended_at IS NULL "
                "WHERE t.tenant_id = %s AND t.notice_id = %s AND t.member_ref = %s",
                (T1, n2_id, MEMBER_B),
            )
            (
                task_b_id,
                holder_ref,
                basis,
                assigned_at,
                acked_at,
                acked_by,
                resolved_at,
                resolved_by,
                resolved_reason,
            ) = cur.fetchone()
        self.assertEqual(holder_ref, OPS)
        self.assertEqual(basis, "notice_owner")
        self.assertIsNotNone(assigned_at)
        self.assertIsNone(acked_at, "Assignment must NOT populate last_inch_holders.acked_at")
        self.assertIsNone(acked_by, "Assignment must NOT populate last_inch_holders.acked_by")
        self.assertIsNone(resolved_at)
        self.assertIsNone(resolved_by)
        self.assertIsNone(resolved_reason)

        # Confirm zero console API routes exist to acknowledge a last_inch_holder
        openapi_paths = set(api_app.app.openapi().get("paths", {}).keys())
        self.assertFalse(
            any("last-inch" in p or "holding" in p or "holder" in p for p in openapi_paths),
            f"Unexpected holder-ack route found: {sorted(openapi_paths)}",
        )
        # Verify Escalations + Dispatch API expose held_by/held_since/ack_due and ZERO acked_at/acked_by
        with self._login_client(OPS) as ops_client:
            esc_row = next(
                e for e in ops_client.get("/api/console/escalations").json()["escalations"]
                if e["task_id"] == task_b_id
            )
            self.assertEqual(esc_row["held_by"], OPS)
            self.assertIsNotNone(esc_row["held_since"])
            self.assertNotIn("acked_at", esc_row)
            self.assertNotIn("acked_by", esc_row)
            fup_row = next(
                f for f in ops_client.get("/api/console/dispatch").json()["follow_ups"]
                if f["task_id"] == task_b_id
            )
            self.assertEqual(fup_row["held_by"], OPS)
            self.assertNotIn("acked_at", fup_row)
            self.assertNotIn("acked_by", fup_row)

        # (6) ACTUAL READING: opening a notice page increments anonymous fetch_count
        # but NEVER moves delivery state to confirmed_read, NEVER sets claims_read=True,
        # NEVER proves a specific person read it, and NEVER closes member-b's open duty.
        token_b = row_b[1]
        for tok in (token_a, token_b):
            view = self._fetch_notice_in_zero_cookie_chrome(tok)
            self.assertIn("A fetch is not a claim that anyone read it.", view["text"])
        self.assertEqual(self._delivery_row(n2_id, MEMBER_A, "sms")[2], "gateway_accepted")
        self.assertEqual(self._delivery_row(n2_id, MEMBER_A, "sms")[3], 1)
        self.assertEqual(self._delivery_row(n2_id, MEMBER_B, "sms")[2], "endpoint_suppressed")
        self.assertEqual(self._delivery_row(n2_id, MEMBER_B, "sms")[3], 1)
        # Task_b is STILL open even after member-b's token was fetched
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT resolved_at FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (T1, task_b_id),
            )
            self.assertIsNone(cur.fetchone()[0])

        with self._login_client(OPS) as ops_client:
            notices_before = ops_client.get(f"/api/console/cards/{card_id}/notices").json()["notices"]
            n2_delivs_before = next(n["deliveries"] for n in notices_before if n["notice_id"] == n2_id)
            self.assertTrue(all(d["claims_read"] is False for d in n2_delivs_before))
            self.assertTrue(all(d["honesty"] != "confirmed" for d in n2_delivs_before))

        # (4) HUMAN CONTACT vs. (5) CLOSURE: close task_b with an operator note
        human_note = "Spoke directly with member-b at front desk; unverified by any wire."
        page = self.chrome.new_page()
        try:
            page.sign_in_console(self.base_url, OPS, SANDBOX_PW, card_id=card_id)
            page.wait_for(f"document.querySelector('#walk-{task_b_id}')", desc="task_b resolve box")
            esc_text = page.section_text("section.escalations")
            # UI weight-note explicitly states human claim != delivery proof
            self.assertIn("your claim to have reached them — never a delivery the wire proved", esc_text)
            page.set_input_value(f"#walk-{task_b_id}", human_note)
            page.press_enter(f"#close-{task_b_id}")
            page.wait_for(f"document.querySelector('#close-{task_b_id}-confirm')", desc="confirm btn")
            page.click(f"#close-{task_b_id}-confirm")
            page.wait_for(f"!document.querySelector('#walk-{task_b_id}')", desc="task_b closed")
        finally:
            page.close()

        self._beat(sms=None, understanding=False)

        # Verify DB state across all 6 dimensions AFTER closure:
        with self.app_conn.cursor() as cur:
            # (1)+(2) Holder row still exists; acked_at & acked_by STILL NULL
            cur.execute(
                "SELECT holder_ref, assigned_at, acked_at, acked_by "
                "FROM spine.last_inch_holders "
                "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL",
                (T1, task_b_id),
            )
            h_ref, h_assigned, h_acked_at, h_acked_by = cur.fetchone()
            self.assertEqual(h_ref, OPS)
            self.assertIsNotNone(h_assigned)
            self.assertIsNone(h_acked_at)
            self.assertIsNone(h_acked_by)

            # (4)+(5) Task closed with operator's unverified human contact note, sealed in chain
            cur.execute(
                "SELECT resolved_at, resolved_by, resolved_reason "
                "FROM spine.restore_reach_tasks WHERE tenant_id = %s AND task_id = %s",
                (T1, task_b_id),
            )
            res_at, res_by, res_reason = cur.fetchone()
            self.assertIsNotNone(res_at)
            self.assertEqual(res_by, OPS)
            self.assertEqual(res_reason, human_note)

            cur.execute(
                "SELECT actor_type, actor_ref, payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'restore_reach.resolved'",
                (T1, card_id),
            )
            ev_atype, ev_aref, ev_payload = cur.fetchone()
            self.assertEqual((ev_atype, ev_aref), ("human", OPS))
            self.assertEqual(ev_payload["resolved_reason"], human_note)
            self.assertEqual(ev_payload["task_id"], task_b_id)

        # (3)+(6) Provider states, delivery aggregate totals, and fetch_count UNCHANGED by closure
        self.assertEqual(self._delivery_row(n2_id, MEMBER_A, "sms")[2], "gateway_accepted")
        self.assertEqual(self._delivery_row(n2_id, MEMBER_B, "sms")[2], "endpoint_suppressed")
        self.assertEqual(self._delivery_row(n2_id, MEMBER_C, "sms")[2], "dispatched")
        self.assertEqual(self._delivery_row(n2_id, MEMBER_A, "sms")[3], 1)
        self.assertEqual(self._delivery_row(n2_id, MEMBER_B, "sms")[3], 1)
        self.assertEqual(self._delivery_row(n2_id, MEMBER_C, "sms")[3], 0)
        with self._login_client(OPS) as ops_client:
            notices_after = ops_client.get(f"/api/console/cards/{card_id}/notices").json()["notices"]
            n2_delivs_after = next(n["deliveries"] for n in notices_after if n["notice_id"] == n2_id)
            self.assertEqual(n2_delivs_after, n2_delivs_before)

        # Verify Chrome Ledger DOM after fold renders "A human says they reached them"
        l_page = self.chrome.new_page()
        try:
            l_page.sign_in_console(self.base_url, OPS, SANDBOX_PW, card_id=card_id)
            l_page.wait_for("document.querySelector('section.ledgrid article.lentry')", desc="Ledger rendered")
            l_page.wait_for("document.querySelector('section.caseroom article.casenote')", desc="CaseRoom rendered")
            l_text = l_page.section_text("section.ledgrid")
            self.assertIn("A human says they reached them", l_text)
            c_text = l_page.section_text("section.caseroom")
            self.assertIn("the wire proves gateway_accepted, no more — never a read", c_text)
            self.assertIn("the wire proves dispatched, no more — never a read", c_text)
            self.assertIn("Recipient identities are withheld from this seat", c_text)
        finally:
            l_page.close()

    # =========================================================================
    # TEST 5
    # =========================================================================
    def test_5_disclosure_boundaries_authority_and_untouched_control(self):
        """Verify zero recipient PII on CaseRoom, Dispatch, Holds, Ledger, and
        public notice pages; byte-identical public notice pages with vs. without
        operator cookie and all 6 _NOTICE_PAGE_HEADERS; shield-officer 403 and
        unauthenticated 401; and untouched control card/notice/recipient."""
        # Create a fresh card with opted-out member-b + dispatched N2 + open task_b
        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon:
            r_stop = anon.post(
                "/webhooks/sms/inbound",
                json={"from_number": PHONES[MEMBER_B], "body": "STOP"},
            )
            self.assertEqual(r_stop.status_code, 200, r_stop.text)

        card_id, n1_id = self._new_draft_card("t5-disc", "Use north doorway during panel test.")
        self._approve_notice(n1_id, card_id, "Disclosure boundary test N1")
        sms1 = LocalSmsWire()
        self._beat(
            sms=sms1,
            understanding=False,
            send_clock=datetime.now(timezone.utc) - timedelta(seconds=60),
        )
        n1_token = _extract_token(sms1.last_for(PHONES[MEMBER_A])["body"])
        n1_ev = self._event_id(card_id, "notice.approved", notice_id=n1_id)

        with self._login_client(DEAN) as ops:
            r_corr = ops.post(
                f"/api/console/cards/{card_id}/corrections",
                json={
                    "corrects_event_id": n1_ev,
                    "corrects_notice_id": n1_id,
                    "reason": "North doorway is blocked; use west terrace instead.",
                    "harmed_recipients": [MEMBER_A, MEMBER_B],
                },
            )
            self.assertEqual(r_corr.status_code, 200, r_corr.text)
        self._beat(sms=None, understanding=False)
        corr_ev = self._event_id(card_id, "correction.issued")
        with self._login_client(DEAN) as ops:
            r_conf = ops.post(
                f"/api/console/cards/{card_id}/confessions",
                json={
                    "correction_event_id": corr_ev,
                    "expiry": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
                },
            )
            self.assertEqual(r_conf.status_code, 200, r_conf.text)
            n2_id = r_conf.json()["notice_id"]
        sms2 = LocalSmsWire()
        self._beat(
            sms=sms2,
            email=LocalEmailWire(),
            understanding=False,
            send_clock=datetime.now(timezone.utc) - timedelta(seconds=30),
        )
        n2_token = _extract_token(sms2.last_for(PHONES[MEMBER_A])["body"])

        with self._login_client(DEAN) as ops:
            task_b_id = next(
                e["task_id"]
                for e in ops.get("/api/console/escalations").json()["escalations"]
                if e["notice_id"] == n2_id and e["member_ref"] == MEMBER_B
            )

        # ── A. Zero recipient PII on CaseRoom, Dispatch, Holds, Ledger (API + Chrome DOM) ─
        pii_tokens = [
            MEMBER_A, MEMBER_B, MEMBER_C, CTRL_MEMBER,
            PHONES[MEMBER_A], PHONES[MEMBER_B], PHONES[MEMBER_C], PHONES[CTRL_MEMBER],
            EMAILS[MEMBER_A], EMAILS[MEMBER_B], EMAILS[MEMBER_C], EMAILS[CTRL_MEMBER],
            REPORTER_EMAIL,
        ]
        with self._login_client(DEAN) as ops:
            for path in (
                f"/api/console/cards/{card_id}/notices",
                f"/api/console/cards/{card_id}/holds",
                f"/api/console/cards/{card_id}/ledger",
                "/api/console/dispatch",
            ):
                resp = ops.get(path)
                self.assertEqual(resp.status_code, 200, f"{path}: {resp.text}")
                body_str = resp.text
                for secret in pii_tokens:
                    self.assertNotIn(secret, body_str, f"Recipient PII {secret!r} leaked on {path}")

        op_page = self.chrome.new_page()
        try:
            op_page.sign_in_console(self.base_url, DEAN, SANDBOX_PW, card_id=card_id)
            op_page.wait_for("document.querySelector('section.caseroom article.casenote')", desc="CaseRoom")
            op_page.wait_for("document.querySelector('section.dispatch')", desc="Dispatch")
            op_page.wait_for(
                "document.querySelector('section[aria-label=\"What holds this card open\"]')",
                desc="Holds",
            )
            op_page.wait_for("document.querySelector('section.ledgrid article.lentry')", desc="Ledger")
            for sel in (
                "section.caseroom",
                "section.dispatch",
                'section[aria-label="What holds this card open"]',
                "section.ledgrid",
            ):
                dom_text = op_page.section_text(sel)
                for secret in pii_tokens:
                    self.assertNotIn(secret, dom_text, f"Recipient PII {secret!r} leaked in Chrome DOM {sel}")
        finally:
            op_page.close()

        # ── B. Public notice pages: zero PII, byte-identical with vs. without
        # operator cookie, and all 6 _NOTICE_PAGE_HEADERS present ──
        # Resolve N1 and N2 first so both pages are in steady state (counted=False)
        # before byte-for-byte comparison with vs. without operator cookie; ALSO
        # check live N2 headers before resolve.
        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon, self._login_client(DEAN) as ops:
            # First live check on N2 (both fetches counted=True -> also byte-identical!)
            r_live_anon = anon.get(f"/n/{n2_token}")
            r_live_ops = ops.get(f"/n/{n2_token}")
            self.assertEqual(r_live_anon.status_code, 200)
            self.assertEqual(r_live_ops.status_code, 200)
            self.assertEqual(r_live_anon.content, r_live_ops.content)
            for hdr, expected in EXPECTED_NOTICE_HEADERS.items():
                self.assertEqual(r_live_anon.headers.get(hdr), expected, f"Header mismatch on {hdr}")
                self.assertEqual(r_live_ops.headers.get(hdr), expected, f"Header mismatch with cookie on {hdr}")
            for secret in pii_tokens:
                self.assertNotIn(secret, r_live_anon.text)

            # Same byte-identity & 6-header proof on corrected N1
            r_n1_anon = anon.get(f"/n/{n1_token}")
            r_n1_ops = ops.get(f"/n/{n1_token}")
            self.assertEqual(r_n1_anon.status_code, 200)
            self.assertEqual(r_n1_ops.status_code, 200)
            self.assertEqual(r_n1_anon.content, r_n1_ops.content)
            for hdr, expected in EXPECTED_NOTICE_HEADERS.items():
                self.assertEqual(r_n1_anon.headers.get(hdr), expected, f"N1 header mismatch on {hdr}")
            for secret in pii_tokens:
                self.assertNotIn(secret, r_n1_anon.text)

        # ── C. Authority boundaries: unauthenticated 401 and shield-officer 403 ─
        future_exp = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
        protected_calls = [
            ("POST", f"/api/console/cards/{card_id}/corrections", {
                "corrects_event_id": n1_ev,
                "corrects_notice_id": n1_id,
                "reason": "Authority test correction",
                "harmed_recipients": [MEMBER_A],
            }),
            ("POST", f"/api/console/cards/{card_id}/confessions", {
                "correction_event_id": corr_ev,
                "expiry": future_exp,
            }),
            ("GET", "/api/console/escalations", None),
            ("POST", f"/api/console/escalations/{task_b_id}/resolve", {
                "reason": "Authority test escalation resolve",
            }),
            ("POST", f"/api/console/notices/{n2_id}/resolve", {
                "reason": "Authority test notice resolve",
            }),
        ]
        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon:
            for method, path, payload in protected_calls:
                r = anon.request(method, path, json=payload) if payload is not None else anon.request(method, path)
                self.assertEqual(r.status_code, 401, f"Expected 401 unauth for {method} {path}, got {r.status_code} {r.text}")

        with self._login_client(SHIELD) as shield:
            for method, path, payload in protected_calls:
                r = shield.request(method, path, json=payload) if payload is not None else shield.request(method, path)
                self.assertEqual(r.status_code, 403, f"Expected 403 shield-officer for {method} {path}, got {r.status_code} {r.text}")
                detail = r.json().get("detail")
                self.assertIsInstance(detail, dict, r.text)
                self.assertEqual(detail.get("code"), "shield_seat", r.text)

        # ── D. Untouched control card, notice, and recipient remain completely unaffected ─
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve, protect, overlay FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, self.ctrl_card_id),
            )
            self.assertEqual(cur.fetchone(), self.ctrl_initial_card_tuple)
            cur.execute(
                "SELECT state, harm_correction, correction_event_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, self.ctrl_notice_id),
            )
            self.assertEqual(cur.fetchone(), ("notice_active", False, None))
            cur.execute(
                "SELECT count(*) FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued'",
                (T1, self.ctrl_card_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute(
                "SELECT count(*) FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T1, self.ctrl_notice_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute(
                "SELECT state, fetch_count FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (T1, self.ctrl_delivery_id),
            )
            self.assertEqual(cur.fetchone(), ("dispatched", self.ctrl_initial_fetches))
        ctrl_view = self._fetch_notice_in_zero_cookie_chrome(self.ctrl_token)
        self.assertIn("Control Annex direction stays untouched throughout sweep.", ctrl_view["text"])
        self.assertNotIn(TEXT_CORRECTED, ctrl_view["text"])
        self.assertIn("This notice is valid until", ctrl_view["text"])
        self.assertEqual(
            self._delivery_row(self.ctrl_notice_id, CTRL_MEMBER, "sms")[3],
            self.ctrl_initial_fetches + 1,
        )


if __name__ == "__main__":
    unittest.main()
