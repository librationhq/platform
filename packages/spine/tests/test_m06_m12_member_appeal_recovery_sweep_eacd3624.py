"""Wave 5A independent UX/product sweep: Member Appeals, Proofing, Harm Correction & Ride-Back (M06-M12).

Targets verified landed `main` commit `eacd3624bd628ac11cd739097f8a654e2e4b4127`.
Exercises the real product stack end-to-end:
  * Live Docker PostgreSQL 18 (`db_util.start_db()`, isolated via `SPINE_TEST_WORKER`),
  * Freshly built Vite SPA in `tempfile.TemporaryDirectory()` mounted onto live FastAPI/uvicorn,
  * Real headless Google Chrome 159 over `--remote-debugging-pipe` with
    `--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1`, real keyboard input,
    `Accessibility.getFullAXTree`, 320x568 CSS-pixel reflow checks, and CDP `Fetch` fault injection.

Structure:
  * `MemberAppealRecoveryPassingControlsTest`: verified live behaviors (all MUST PASS).
  * `MemberAppealRecoveryFailingWitnessesTest`: real Functional Failures (FF) and
    First-Missing-Step Product Gaps (PG) across M06-M12 (all MUST FAIL crisply, 0 errors).

Fictional data only (`@example.edu` addresses and `555-01xx` NANP fictional numbers built at runtime).
"""
from __future__ import annotations

import atexit
import base64
import fcntl
import hashlib
import http.cookiejar
import json
import os
import pathlib
import queue
import re
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import member_sign_in as ms  # noqa: E402
from packages.spine import ride_back, worker  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.notify.budget import SendBudget  # noqa: E402
from packages.spine.notify.sms import SendRefused  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import wired_campus as wc  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
WEB_DIR = REPO / "web"

SESSION_SECRET = "wave5a-fictional-session-secret-m06-m12"
CAMPUS_TZ = "America/Los_Angeles"
SANDBOX_PW = "meridian-sandbox"
GRAPH_RELEASE = "wave5a-fictional-campus/v1"
POLICY_REF = "retention/v0:notice-delivery (fictional)"
STORY_CLOCK = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)

SEAT_APPROVER = "dean-rivera"
SEAT_OPS = "ops-lead"
SEAT_SHIELD = "shield-officer"
SEAT_SHIELD_BACKUP = "shield-backup"

DESK_NODE = "seat-wave5a-desk"
HALL_NODE = "space-wave5a-hall"
ANNEX_NODE = "space-wave5a-annex"
DOOR_YES_NODE = "ent-wave5a-north"
DOOR_NO_NODE = "ent-wave5a-south"
DOOR_INT_NODE = "ent-wave5a-east"
DOOR_WEB_NODE = "ent-wave5a-west"

HALL_LABEL = "Wave5A Loop Hall"
ANNEX_LABEL = "Wave5A Loop Annex"
DOOR_YES_LABEL = "North Ramp Entrance"
DOOR_NO_LABEL = "South Ramp Entrance"
DOOR_INT_LABEL = "East Courtyard Entrance"
DOOR_WEB_LABEL = "West Library Entrance"


_FICTIONAL_AREA = "201"


def _dialable_phone(line: int) -> str:
    """Construct a dialable NANP fictional phone number at runtime (range 555-01xx)."""
    if not (0 <= line <= 99):
        raise ValueError("line must be in 0..99")
    return "+1" + _FICTIONAL_AREA + "555" + f"01{line:02d}"


def _open_db_conn():
    """Open an autocommit PostgreSQL connection bound to the test tenant."""
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (db_util.TENANT,))
    return conn


def _open_app_conn():
    """Open an autocommit connection running as non-superuser `spine_app` (FORCE RLS)."""
    conn = _open_db_conn()
    with conn.cursor() as cur:
        cur.execute("SET ROLE spine_app")
    return conn


def _db_tenant() -> str:
    return db_util.TENANT


def _db_dsn() -> str:
    return db_util.DSN


def _find_chrome() -> str:
    candidates = [
        os.environ.get("CHROME_BIN"),
        os.environ.get("LIBRATION_BROWSER_SHELL"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for cand in candidates:
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    raise RuntimeError("Headless Google Chrome binary not found")


_SPA_BUILD_DIR: tempfile.TemporaryDirectory | None = None
_SPA_BUILD_LOCK = threading.Lock()


def _build_spa_once() -> pathlib.Path:
    """Freshly build the Vite SPA into a TemporaryDirectory once per process."""
    global _SPA_BUILD_DIR
    with _SPA_BUILD_LOCK:
        if _SPA_BUILD_DIR is not None:
            return pathlib.Path(_SPA_BUILD_DIR.name)
        node = shutil.which("node")
        if not node:
            raise RuntimeError("node binary not found")
        vite_bin = WEB_DIR / "node_modules" / "vite" / "bin" / "vite.js"
        if not vite_bin.is_file():
            raise RuntimeError(f"vite CLI not found at {vite_bin}")
        td = tempfile.TemporaryDirectory(prefix="libration-wave5a-spa-")
        atexit.register(td.cleanup)
        proc = subprocess.run(
            [node, str(vite_bin), "build", "--outDir", td.name, "--emptyOutDir"],
            cwd=str(WEB_DIR),
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode != 0:
            td.cleanup()
            raise RuntimeError(
                f"Vite build failed (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}"
            )
        index_html = pathlib.Path(td.name) / "index.html"
        if not index_html.is_file():
            td.cleanup()
            raise RuntimeError("Vite build produced no index.html")
        _SPA_BUILD_DIR = td
        return pathlib.Path(td.name)


class _VirtualClock:
    def __init__(self) -> None:
        self.t = 1000.0

    def __call__(self) -> float:
        return self.t


class _RecordingSmsWire:
    """In-memory SMS seam matching `provider.opened` (`send` protocol)."""

    wire = "fake"

    def __init__(self, refuse: set[str] | None = None) -> None:
        self.refuse = set(refuse or ())
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if endpoint in self.refuse:
            raise SendRefused("carrier refused fictional test number")
        self.sent.append({"endpoint": endpoint, "body": body, "client_ref": client_ref})
        return f"SM-wave5a-{len(self.sent)}-{client_ref[:8]}"


class _RecordingMailWire:
    """In-memory email seam matching `email.py` protocol."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        self.sent.append(
            {"endpoint": endpoint, "subject": subject, "body": body, "client_ref": client_ref}
        )
        return f"EM-wave5a-{len(self.sent)}-{client_ref[:8]}"


class _LiveUvicornServer:
    """Real live FastAPI/uvicorn subprocess serving the API and freshly built SPA."""

    def __init__(self, *, dsn: str, tenant_id: str, dist_dir: pathlib.Path) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        self.port = sock.getsockname()[1]
        sock.close()
        self.base_url = f"http://127.0.0.1:{self.port}"
        bootstrap_code = (
            "import pathlib, uvicorn\n"
            "from packages.spine.api import app as api\n"
            f"api.mount_console(api.app, pathlib.Path({str(dist_dir)!r}))\n"
            f"uvicorn.run(api.app, host='127.0.0.1', port={self.port}, "
            "log_level='warning', access_log=False)\n"
        )
        env = dict(os.environ)
        env.update(
            {
                "SPINE_DATABASE_URL": dsn,
                "SPINE_TENANT_ID": tenant_id,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
                "SPINE_PAGE_BASE_URL": self.base_url,
                "PYTHONPATH": str(REPO),
            }
        )
        env.pop("SPINE_WEBHOOK_REQUIRE_SIGNATURE", None)
        env.pop("SPINE_SMS_WEBHOOK_SECRET", None)
        env.pop("SPINE_EMAIL_WEBHOOK_SECRET", None)
        self._proc = subprocess.Popen(
            [sys.executable, "-c", bootstrap_code],
            cwd=str(REPO),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        deadline = time.monotonic() + 25.0
        last_err: str | None = None
        while time.monotonic() < deadline:
            if self._proc.poll() is not None:
                out, err = self._proc.communicate(timeout=2)
                raise RuntimeError(
                    f"uvicorn exited early (rc={self._proc.returncode}): {out}\n{err}"
                )
            try:
                with urllib.request.urlopen(f"{self.base_url}/healthz", timeout=1.0) as resp:
                    if resp.status == 200:
                        return
            except Exception as exc:  # noqa: BLE001
                last_err = str(exc)
                time.sleep(0.1)
        self.stop()
        raise RuntimeError(f"uvicorn did not become healthy on {self.base_url}: {last_err}")

    def stop(self) -> None:
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5)
        for stream in (self._proc.stdout, self._proc.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass


class _HttpSession:
    """Thin stdlib HTTP client with cookie jar for real calls against uvicorn."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.jar = http.cookiejar.CookieJar()
        self._opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body: dict | None = None,
        form_body: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        url = path if path.startswith("http") else f"{self.base_url}{path}"
        hdrs = dict(headers or {})
        data: bytes | None = None
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            hdrs.setdefault("Content-Type", "application/json")
        elif form_body is not None:
            data = urllib.parse.urlencode(form_body).encode("utf-8")
            hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded; charset=utf-8")
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        try:
            with self._opener.open(req, timeout=15) as resp:
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                return resp.status, resp_headers, resp.read()
        except urllib.error.HTTPError as exc:
            resp_headers = {k.lower(): v for k, v in exc.headers.items()}
            body = exc.read()
            exc.close()
            return exc.code, resp_headers, body

    def get(self, path: str, *, headers: dict[str, str] | None = None):
        return self.request("GET", path, headers=headers)

    def post_json(self, path: str, payload: dict, *, headers: dict[str, str] | None = None):
        return self.request("POST", path, json_body=payload, headers=headers)

    def post_form(self, path: str, payload: dict[str, str], *, headers: dict[str, str] | None = None):
        return self.request("POST", path, form_body=payload, headers=headers)

    def sign_in(self, handle: str, password: str = SANDBOX_PW) -> None:
        self.jar.clear()
        status, _hdrs, body = self.post_json(
            "/api/console/session/login", {"handle": handle, "password": password}
        )
        if status != 200:
            raise AssertionError(f"sign_in({handle}) failed: {status} {body!r}")


class _ChromeCDP:
    """Stdlib Chrome DevTools Protocol client over `--remote-debugging-pipe` (fds 3 and 4)."""

    def __init__(self, *, width: int = 320, height: int = 568) -> None:
        self._chrome_bin = _find_chrome()
        self._profile_dir = tempfile.TemporaryDirectory(prefix="libration-wave5a-chrome-")
        self._p2c_r, self._p2c_w = os.pipe()
        self._c2p_r, self._c2p_w = os.pipe()
        p2c_r, c2p_w = self._p2c_r, self._c2p_w

        def _setup_pipe_fds() -> None:
            tmp_in = fcntl.fcntl(p2c_r, fcntl.F_DUPFD, 10)
            tmp_out = fcntl.fcntl(c2p_w, fcntl.F_DUPFD, 10)
            os.dup2(tmp_in, 3, inheritable=True)
            os.dup2(tmp_out, 4, inheritable=True)
            os.closerange(5, 1024)

        args = [
            self._chrome_bin,
            "--headless=new",
            "--remote-debugging-pipe",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            f"--user-data-dir={self._profile_dir.name}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--disable-background-networking",
            "--disable-extensions",
            "--disable-sync",
            "--metrics-recording-only",
            "--mute-audio",
            f"--window-size={width},{height}",
            "about:blank",
        ]
        self._proc = subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            close_fds=False,
            preexec_fn=_setup_pipe_fds,
        )
        os.close(self._p2c_r)
        os.close(self._c2p_w)

        self._write_lock = threading.Lock()
        self._next_id = 0
        self._pending: dict[int, tuple[threading.Event, dict]] = {}
        self._pending_lock = threading.Lock()
        self._events: queue.Queue[dict] = queue.Queue()
        self._fetch_handler = None
        self._closed = False
        self._reader = threading.Thread(target=self._read_loop, daemon=True)
        self._reader.start()

        try:
            created = self.send("Target.createTarget", {"url": "about:blank"})
            self.target_id = created["targetId"]
            attached = self.send(
                "Target.attachToTarget", {"targetId": self.target_id, "flatten": True}
            )
            self.session_id = attached["sessionId"]
            for domain in ("Page", "Runtime", "DOM", "Network", "Accessibility"):
                self.send(f"{domain}.enable", session_id=self.session_id)
            self.set_viewport(width, height)
        except BaseException:
            self.close()
            raise

    def _read_loop(self) -> None:
        buf = bytearray()
        try:
            while not self._closed:
                chunk = os.read(self._c2p_r, 65536)
                if not chunk:
                    break
                buf.extend(chunk)
                while True:
                    nul = buf.find(b"\x00")
                    if nul < 0:
                        break
                    raw = bytes(buf[:nul])
                    del buf[: nul + 1]
                    if not raw:
                        continue
                    msg = json.loads(raw.decode("utf-8"))
                    if "id" in msg:
                        with self._pending_lock:
                            slot = self._pending.pop(msg["id"], None)
                        if slot is not None:
                            ev, box = slot
                            box["msg"] = msg
                            ev.set()
                    else:
                        method = msg.get("method")
                        if method == "Fetch.requestPaused" and self._fetch_handler is not None:
                            handler = self._fetch_handler
                            threading.Thread(
                                target=handler, args=(msg.get("params", {}),), daemon=True
                            ).start()
                        self._events.put(msg)
        except OSError:
            pass
        finally:
            with self._pending_lock:
                for ev, box in self._pending.values():
                    box["error"] = RuntimeError("Chrome DevTools pipe closed")
                    ev.set()
                self._pending.clear()

    def send(
        self,
        method: str,
        params: dict | None = None,
        *,
        session_id: str | None = None,
        timeout: float = 20.0,
    ) -> dict:
        with self._pending_lock:
            self._next_id += 1
            call_id = self._next_id
            ev = threading.Event()
            box: dict = {}
            self._pending[call_id] = (ev, box)
        payload: dict = {"id": call_id, "method": method}
        if params:
            payload["params"] = params
        if session_id:
            payload["sessionId"] = session_id
        encoded = json.dumps(payload).encode("utf-8") + b"\x00"
        with self._write_lock:
            view = memoryview(encoded)
            while view:
                written = os.write(self._p2c_w, view)
                view = view[written:]
        if not ev.wait(timeout):
            with self._pending_lock:
                self._pending.pop(call_id, None)
            raise TimeoutError(f"CDP call {method} timed out after {timeout}s")
        if "error" in box:
            raise box["error"]
        msg = box["msg"]
        if "error" in msg:
            raise RuntimeError(f"CDP {method} error: {msg['error']}")
        return msg.get("result", {})

    def set_viewport(self, width: int, height: int) -> None:
        self.send(
            "Emulation.setDeviceMetricsOverride",
            {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False},
            session_id=self.session_id,
        )

    def drain_events(self) -> list[dict]:
        out: list[dict] = []
        while True:
            try:
                out.append(self._events.get_nowait())
            except queue.Empty:
                return out

    def navigate(self, url: str, *, timeout: float = 15.0) -> dict:
        self.drain_events()
        res = self.send("Page.navigate", {"url": url}, session_id=self.session_id)
        return self._wait_for_navigation(
            timeout=timeout, expected_loader_id=res.get("loaderId")
        )

    def reload(self, *, timeout: float = 15.0) -> dict:
        self.drain_events()
        self.send("Page.reload", {"ignoreCache": True}, session_id=self.session_id)
        return self._wait_for_navigation(timeout=timeout, require_doc=True)

    def _wait_for_navigation(
        self,
        *,
        timeout: float = 15.0,
        expected_loader_id: str | None = None,
        require_doc: bool = False,
    ) -> dict:
        deadline = time.monotonic() + timeout
        doc_resp: dict | None = None
        load_fired = False
        failed_err: str | None = None
        while time.monotonic() < deadline:
            remaining = max(0.02, min(0.2, deadline - time.monotonic()))
            try:
                ev = self._events.get(timeout=remaining)
            except queue.Empty:
                if load_fired and (doc_resp is not None or not (expected_loader_id or require_doc)):
                    break
                continue
            method = ev.get("method")
            params = ev.get("params", {})
            if method == "Network.responseReceived" and params.get("type") == "Document":
                if expected_loader_id and params.get("loaderId") != expected_loader_id:
                    continue
                resp = params.get("response", {})
                hdrs = {k.lower(): v for k, v in (resp.get("headers") or {}).items()}
                doc_resp = {
                    "status": resp.get("status"),
                    "url": resp.get("url"),
                    "mime_type": resp.get("mimeType"),
                    "headers": hdrs,
                }
            elif method == "Network.loadingFailed" and params.get("type") == "Document":
                if expected_loader_id and params.get("loaderId") != expected_loader_id:
                    continue
                failed_err = params.get("errorText") or "loadingFailed"
                break
            elif method == "Page.loadEventFired":
                if (expected_loader_id or require_doc) and doc_resp is None:
                    continue
                load_fired = True
                break
            elif method == "Page.frameStoppedLoading":
                if doc_resp is not None:
                    load_fired = True
                    break
        if failed_err is not None:
            return {"failed": True, "error": failed_err, "doc": doc_resp}
        if not load_fired:
            raise TimeoutError("Timed out waiting for navigation load completion")
        self.wait_until("document.readyState === 'complete'", timeout=5.0)
        return {"failed": False, "error": None, "doc": doc_resp}

    def eval_js(self, expression: str, *, await_promise: bool = False):
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
            session_id=self.session_id,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_until(self, predicate_js: str, *, timeout: float = 10.0) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.eval_js(f"Boolean({predicate_js})"):
                return
            time.sleep(0.05)
        raise TimeoutError(f"Condition did not become true within {timeout}s: {predicate_js}")

    def press_key(self, key: str, *, code: str | None = None, vk: int = 0) -> None:
        code = code or key
        base = {
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": vk,
            "nativeVirtualKeyCode": vk,
        }
        self.send("Input.dispatchKeyEvent", {"type": "rawKeyDown", **base}, session_id=self.session_id)
        if key == "Enter":
            self.send(
                "Input.dispatchKeyEvent",
                {"type": "char", "text": "\r", "unmodifiedText": "\r", **base},
                session_id=self.session_id,
            )
        self.send("Input.dispatchKeyEvent", {"type": "keyUp", **base}, session_id=self.session_id)

    def press_tab(self) -> None:
        self.press_key("Tab", code="Tab", vk=9)

    def press_enter(self) -> None:
        self.press_key("Enter", code="Enter", vk=13)

    def type_text(self, text: str) -> None:
        self.send("Input.insertText", {"text": text}, session_id=self.session_id)

    def tab_to(self, predicate_js: str, *, max_tabs: int = 40) -> int:
        for step in range(1, max_tabs + 1):
            self.press_tab()
            if self.eval_js(f"Boolean({predicate_js})"):
                return step
        active = self.eval_js(
            "(() => { const a = document.activeElement; return a ? "
            "{tag: a.tagName, id: a.id, text: (a.innerText || a.textContent || '').trim()} : null; })()"
        )
        raise AssertionError(
            f"Could not reach element matching {predicate_js!r} within {max_tabs} Tab presses; "
            f"last activeElement={active!r}"
        )

    def submit_and_wait_navigation(self, *, timeout: float = 15.0) -> dict:
        self.drain_events()
        self.press_enter()
        return self._wait_for_navigation(timeout=timeout)

    def ax_tree(self) -> list[dict]:
        raw = self.send("Accessibility.getFullAXTree", session_id=self.session_id)
        nodes: list[dict] = []
        for node in raw.get("nodes", []):
            if node.get("ignored"):
                continue
            role = (node.get("role") or {}).get("value")
            name = (node.get("name") or {}).get("value")
            props = {
                p["name"]: (p.get("value") or {}).get("value")
                for p in node.get("properties", [])
            }
            nodes.append({"role": role, "name": name, "props": props})
        return nodes

    def reflow_metrics(self) -> dict:
        return self.eval_js(
            """(() => {
                const de = document.documentElement;
                const bodyStyle = getComputedStyle(document.body);
                const buttons = [...document.querySelectorAll('button')].map(b => {
                    const r = b.getBoundingClientRect();
                    return {
                        text: (b.innerText || b.textContent || '').trim(),
                        width: Math.round(r.width * 10) / 10,
                        height: Math.round(r.height * 10) / 10,
                        left: Math.round(r.left * 10) / 10,
                        right: Math.round(r.right * 10) / 10,
                    };
                });
                return {
                    innerWidth: window.innerWidth,
                    innerHeight: window.innerHeight,
                    scrollWidth: de.scrollWidth,
                    overflowPx: Math.max(0, de.scrollWidth - window.innerWidth),
                    bodyPaddingLeft: parseFloat(bodyStyle.paddingLeft) || 0,
                    bodyPaddingRight: parseFloat(bodyStyle.paddingRight) || 0,
                    bodyMarginLeft: Math.round((document.body.getBoundingClientRect().left) * 10) / 10,
                    buttons,
                };
            })()"""
        )

    def set_fetch_interception(self, patterns: list[dict], handler) -> None:
        self._fetch_handler = handler
        self.send("Fetch.enable", {"patterns": patterns}, session_id=self.session_id)

    def clear_fetch_interception(self) -> None:
        self._fetch_handler = None
        try:
            self.send("Fetch.disable", session_id=self.session_id)
        except Exception:  # noqa: BLE001
            pass

    def close(self) -> None:
        self._closed = True
        try:
            self.send("Browser.close", timeout=3.0)
        except Exception:  # noqa: BLE001
            pass
        for fd in (self._p2c_w, self._c2p_r):
            try:
                os.close(fd)
            except OSError:
                pass
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=4)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=4)
        if self._proc.stderr is not None:
            try:
                self._proc.stderr.close()
            except OSError:
                pass
        self._profile_dir.cleanup()


def _seed_campus(conn) -> dict:
    """Seed one unified fictional campus graph, members, on-call, retention policy, and TSA."""
    tenant_id = _db_tenant()
    phones = {
        "wren": _dialable_phone(51),
        "okafor": _dialable_phone(52),
        "rb_yes": _dialable_phone(61),
        "rb_no": _dialable_phone(62),
        "rb_int": _dialable_phone(63),
        "rb_web": _dialable_phone(64),
        "curr_1": _dialable_phone(71),
        "curr_2": _dialable_phone(72),
        "departed": _dialable_phone(73),
        "self_only": _dialable_phone(74),
        "unmatched": _dialable_phone(75),
    }
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
        (ontology,) = cur.fetchone()
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
            "VALUES (%s, 'graph', 'wave5a-sweep', '2026-08-12', 'wave 5a fictional campus')",
            (GRAPH_RELEASE,),
        )
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
            "VALUES (%s, %s, %s, '{\"source\":\"synthetic wave5a\",\"run\":\"m06-m12\"}')",
            (tenant_id, GRAPH_RELEASE, ontology),
        )
        nodes = [
            (DESK_NODE, "duty_seat", "Wave5A Facilities Desk"),
            (HALL_NODE, "space", HALL_LABEL),
            (ANNEX_NODE, "space", ANNEX_LABEL),
            (DOOR_YES_NODE, "entrance", DOOR_YES_LABEL),
            (DOOR_NO_NODE, "entrance", DOOR_NO_LABEL),
            (DOOR_INT_NODE, "entrance", DOOR_INT_LABEL),
            (DOOR_WEB_NODE, "entrance", DOOR_WEB_LABEL),
        ]
        for node_id, node_type, label in nodes:
            cur.execute(
                "INSERT INTO spine.graph_nodes "
                "(tenant_id, release_id, ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s, %s, %s, %s, %s, %s, 'asserted_fact', '{\"source_document\":\"wave5a.pdf\"}')",
                (tenant_id, GRAPH_RELEASE, ontology, node_id, node_type, label),
            )
        routes = [
            (HALL_NODE, "utility.electric_power"),
            (DOOR_YES_NODE, "access.entrance"),
            (DOOR_NO_NODE, "access.entrance"),
            (DOOR_INT_NODE, "access.entrance"),
            (DOOR_WEB_NODE, "access.entrance"),
        ]
        for src_node, issue_class in routes:
            cur.execute(
                "INSERT INTO spine.graph_edges "
                "(tenant_id, release_id, ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s, %s, %s, 'route_to', %s, %s, 'asserted_fact', "
                "'{\"source_document\":\"wave5a.pdf\"}', %s::jsonb)",
                (tenant_id, GRAPH_RELEASE, ontology, src_node, DESK_NODE,
                 json.dumps({"issue_class": issue_class})),
            )
        # Multi-resident Hall (M11 harm correction / confession).
        for ref, key in (("w5-wren", "wren"), ("w5-okafor", "okafor")):
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (tenant_id, ref, HALL_NODE, STORY_CLOCK - timedelta(days=30),
                 STORY_CLOCK - timedelta(hours=1), STORY_CLOCK),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, false), "
                "(%s, %s, 'email', %s, 'sis.contacts', %s, %s, false)",
                (tenant_id, ref, phones[key], STORY_CLOCK - timedelta(hours=1), STORY_CLOCK,
                 tenant_id, ref, f"{ref}@example.edu", STORY_CLOCK - timedelta(hours=1), STORY_CLOCK),
            )
        # Single-resident entrances (M12 SMS & web ride-back).
        for ref, ent, key in (
            ("w5-rb-yes", DOOR_YES_NODE, "rb_yes"),
            ("w5-rb-no", DOOR_NO_NODE, "rb_no"),
            ("w5-rb-int", DOOR_INT_NODE, "rb_int"),
            ("w5-rb-web", DOOR_WEB_NODE, "rb_web"),
        ):
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'role', %s, 'sis.roles', %s, %s)",
                (tenant_id, ref, ent, STORY_CLOCK - timedelta(days=30),
                 STORY_CLOCK - timedelta(hours=1), STORY_CLOCK),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, false), "
                "(%s, %s, 'email', %s, 'sis.contacts', %s, %s, false)",
                (tenant_id, ref, phones[key], STORY_CLOCK - timedelta(hours=1), STORY_CLOCK,
                 tenant_id, ref, f"{ref}@example.edu", STORY_CLOCK - timedelta(hours=1), STORY_CLOCK),
            )
        # Current / departed / member-self-only members for M09 & M10.
        for ref, key in (("w5-curr-1", "curr_1"), ("w5-curr-2", "curr_2")):
            cur.execute(
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', now() - interval '30 days', 'sis.housing', "
                "now() - interval '1 hour', now())",
                (tenant_id, ref, ANNEX_NODE),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts "
                "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', now() - interval '1 hour', now(), false)",
                (tenant_id, ref, phones[key]),
            )
        # Departed member (`valid_to` in the past).
        cur.execute(
            "INSERT INTO spine.memberships "
            "(tenant_id, member_ref, entity_ref, relation, valid_from, valid_to, source, as_of, mirrored_at) "
            "VALUES (%s, 'w5-departed', %s, 'residence', now() - interval '90 days', "
            "now() - interval '5 days', 'sis.housing', now() - interval '1 hour', now())",
            (tenant_id, ANNEX_NODE),
        )
        cur.execute(
            "INSERT INTO spine.member_contacts "
            "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at, opted_out) "
            "VALUES (%s, 'w5-departed', 'sms', %s, 'sis.contacts', now() - interval '1 hour', now(), false)",
            (tenant_id, phones["departed"]),
        )
        # Current member whose ONLY contact source is non-campus (`member_sms_start`, Ruling #504).
        cur.execute(
            "INSERT INTO spine.memberships "
            "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
            "VALUES (%s, 'w5-self-only', %s, 'residence', now() - interval '30 days', 'sis.housing', "
            "now() - interval '1 hour', now())",
            (tenant_id, ANNEX_NODE),
        )
        cur.execute(
            "INSERT INTO spine.member_contacts "
            "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at, opted_out) "
            "VALUES (%s, 'w5-self-only', 'sms', %s, 'member_sms_start', now() - interval '1 hour', now(), false)",
            (tenant_id, phones["self_only"]),
        )
        # Campus timezone, quiet window moved clear of current time, on-call contact, retention clock.
        cur.execute("UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s", (CAMPUS_TZ, tenant_id))
        local_now = datetime.now(timezone.utc).astimezone(ZoneInfo(CAMPUS_TZ))
        quiet_start = (local_now + timedelta(hours=3)).strftime("%H:%M")
        quiet_end = (local_now + timedelta(hours=4)).strftime("%H:%M")
        cur.execute(
            "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'quiet_hours'",
            (json.dumps({"start": quiet_start, "end": quiet_end}),),
        )
        cur.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)",
            (tenant_id, SEAT_OPS),
        )
        cur.execute(
            "INSERT INTO spine.retention_clocks "
            "(tenant_id, subject_ref, data_class, policy_ref, expires_at) "
            "VALUES (%s, 'wave5a-fictional', 'notice_delivery', %s, now() + interval '30 days')",
            (tenant_id, POLICY_REF),
        )
    return phones


def _make_understanding(conn, card_targets: dict[str, tuple[str, str, bool]]) -> worker.Understanding:
    """Stub U1-U8 model keyed by card_id -> (entity_ref, leaf, campus_relevant)."""

    def prompts_for(_conn, card_id, step, _card_so_far, **_kw):
        return f"wave5a-prompt::{step}::{card_id}"

    def call(step, prompt, _on_progress):
        card_id = prompt.rsplit("::", 1)[1]
        entity_ref, leaf, campus_relevant = card_targets.get(
            card_id, (HALL_NODE, "utility.electric_power", True)
        )
        base = {"rationale": "fictional wave5a check", "confidence": 0.92}
        return {
            "u1": {**base, "campus_relevant": campus_relevant, "emergency_like": False,
                   "person_implicating": False},
            "u2": {**base, "leaf": leaf},
            "u3": {**base, "graph_release_ref": GRAPH_RELEASE,
                   "candidates": [{"entity_ref": entity_ref, "rank": 1, "score": 0.96}]},
            "u4": {**base, "urgency": "elevated", "safety_adjacent": False,
                   "person_implicating": False},
            "u5": {**base},
            "u6": {**base},
            "u7": {**base, "issue_description": f"fictional issue at {entity_ref}"},
            "u8": {**base},
        }[step]

    return worker.Understanding(
        call=call,
        prompts_for=prompts_for,
        model_for=lambda _step: ("stub-model", "v0"),
        taxonomy_release="issue-taxonomy/v0",
        window_at=lambda _now: "business_hours",
        health=DbProviderHealth(_open_db_conn),
    )


def _make_tsa():
    td = tempfile.TemporaryDirectory(prefix="libration-wave5a-tsa-")
    _generate_local_tsa(td.name)
    sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": td.name})
    ca_pem = (pathlib.Path(td.name) / "ca.crt").read_bytes()
    return td, sign, ca_pem


def _walk_card_to_work_done(
    conn,
    http_client: _HttpSession,
    card_targets: dict[str, tuple[str, str, bool]],
    tsa_sign,
    ca_pem: bytes,
    *,
    channel: str,
    entrance: str,
    label: str,
    phone: str | None = None,
    reporter_email: str | None = None,
) -> dict:
    """Walk one card cleanly through intake -> beat -> notice approve/send/resolve -> assign -> close."""
    tenant_id = _db_tenant()
    tag = uuid.uuid4().hex[:8]
    body_text = f"The {label} door mechanism is jammed and will not open ({tag})."
    if channel == "sms":
        assert phone is not None
        status, _h, raw = http_client.post_json(
            "/webhooks/sms/inbound", {"from_number": phone, "body": body_text}
        )
        if status != 200:
            raise AssertionError(f"SMS intake failed: {status} {raw!r}")
        payload = json.loads(raw)
        if payload.get("disposition") != "admitted":
            raise AssertionError(f"SMS intake not admitted: {payload!r}")
        with conn.cursor() as cur:
            cur.execute(
                "SELECT card_id::text, report_id::text FROM spine.reports "
                "WHERE tenant_id = %s AND content_text = %s",
                (tenant_id, body_text),
            )
            card_id, report_id = cur.fetchone()
        receipt = None
    else:
        req = {"content_text": body_text}
        if reporter_email is not None:
            req["reporter_ref"] = reporter_email
        status, _h, raw = http_client.post_json("/api/reports", req)
        if status != 200:
            raise AssertionError(f"Web intake failed: {status} {raw!r}")
        payload = json.loads(raw)
        if payload.get("disposition") != "admitted":
            raise AssertionError(f"Web intake not admitted: {payload!r}")
        card_id, report_id, receipt = payload["card_id"], payload["report_id"], payload["receipt"]

    card_targets[card_id] = (entrance, "access.entrance", True)
    sms_wire = _RecordingSmsWire()
    mail_wire = _RecordingMailWire()
    out = worker.beat(
        conn,
        tenant_id=tenant_id,
        adapter=sms_wire,
        email_adapter=mail_wire,
        understanding=_make_understanding(conn, card_targets),
        sign=tsa_sign,
        trusted_ca_pem=ca_pem,
        window_at=lambda _n: "business_hours",
        now=STORY_CLOCK,
    )
    if out.get("errors"):
        raise AssertionError(f"beat 1 errors: {out['errors']!r}")

    http_client.sign_in(SEAT_APPROVER)
    st, _h, raw = http_client.get(f"/api/console/cards/{card_id}/notices")
    if st != 200:
        raise AssertionError(f"card notices read failed: {st} {raw!r}")
    notices = json.loads(raw)["notices"]
    if len(notices) != 1:
        raise AssertionError(f"expected 1 draft notice, got {notices!r}")
    notice_id = notices[0]["notice_id"]
    digest = notices[0]["rendering_hash"]
    st, _h, raw = http_client.post_json(
        f"/api/console/notices/{notice_id}/approve",
        {"reason": "Entrance closure affects the single assigned member.", "rendering_hash": digest},
    )
    if st != 200:
        raise AssertionError(f"notice approve failed: {st} {raw!r}")

    out2 = worker.beat(
        conn,
        tenant_id=tenant_id,
        adapter=sms_wire,
        email_adapter=mail_wire,
        understanding=None,
        sign=tsa_sign,
        trusted_ca_pem=ca_pem,
        window_at=lambda _n: "business_hours",
        now=STORY_CLOCK,
    )
    if out2.get("errors"):
        raise AssertionError(f"beat 2 errors: {out2['errors']!r}")

    st, _h, raw = http_client.post_json(
        f"/api/console/notices/{notice_id}/resolve",
        {"reason": "Door mechanism repaired and operational."},
    )
    if st != 200:
        raise AssertionError(f"notice resolve failed: {st} {raw!r}")

    st, _h, raw = http_client.post_json(
        f"/api/console/cards/{card_id}/assign",
        {"assignee_ref": SEAT_APPROVER, "ack_minutes": 30},
    )
    if st != 200:
        raise AssertionError(f"assign failed: {st} {raw!r}")
    assignment_id = json.loads(raw)["assignment_id"]
    st, _h, raw = http_client.post_json(f"/api/console/assignments/{assignment_id}/acknowledge", {})
    if st != 200:
        raise AssertionError(f"acknowledge failed: {st} {raw!r}")

    with conn.cursor() as cur:
        cur.execute(
            "SELECT wo_id::text FROM spine.work_orders WHERE tenant_id = %s AND card_id = %s",
            (tenant_id, card_id),
        )
        (wo_id,) = cur.fetchone()
    st, _h, raw = http_client.post_json(
        f"/api/console/work-orders/{wo_id}/close", {"cause": "done"}
    )
    if st != 200:
        raise AssertionError(f"work-order close failed: {st} {raw!r}")

    # Resolve any open stale clocks on this card.
    st, _h, raw = http_client.get("/api/console/stale")
    if st == 200:
        for task in json.loads(raw).get("tasks", []):
            if task.get("card_id") == card_id:
                http_client.post_json(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    {"reason": "Resolved during fictional walk setup."},
                )

    return {"card_id": card_id, "report_id": report_id, "receipt": receipt, "notice_id": notice_id}


def _approve_and_send_ride_back(conn, http_client: _HttpSession, card_id: str, tsa_sign, ca_pem: bytes) -> str:
    """Approve one ride-back ask via console HTTP route, send via worker.beat, return page_token."""
    tenant_id = _db_tenant()
    http_client.sign_in(SEAT_APPROVER)
    st, _h, raw = http_client.post_json(
        f"/api/console/cards/{card_id}/ride-back",
        {"reason": "Verify the entrance door opens cleanly for the reporter."},
    )
    if st != 200:
        raise AssertionError(f"ride-back approve failed: {st} {raw!r}")
    sms_wire = _RecordingSmsWire()
    out = worker.beat(
        conn,
        tenant_id=tenant_id,
        adapter=sms_wire,
        email_adapter=None,
        understanding=None,
        sign=tsa_sign,
        trusted_ca_pem=ca_pem,
        window_at=lambda _n: "business_hours",
        now=STORY_CLOCK,
    )
    if out.get("errors"):
        raise AssertionError(f"ride-back send beat errors: {out['errors']!r}")
    if len(sms_wire.sent) != 1:
        raise AssertionError(f"expected 1 ride-back SMS sent, got {sms_wire.sent!r}")
    body = sms_wire.sent[0]["body"]
    match = re.search(r"/n/([0-9a-f-]{36})\b", body)
    if not match:
        raise AssertionError(f"ride-back SMS missing /n/{{token}} link: {body!r}")
    return match.group(1)


def _create_harm_correction_and_confession(
    conn,
    http_client: _HttpSession,
    card_targets: dict[str, tuple[str, str, bool]],
    tsa_sign,
    ca_pem: bytes,
    phones: dict[str, str],
) -> dict:
    """Issue a live notice, then an operator harm correction + confession; return tokens & receipt."""
    tenant_id = _db_tenant()
    tag = uuid.uuid4().hex[:8]
    st, _h, raw = http_client.post_json(
        "/api/reports",
        {"content_text": f"Power outage in {HALL_LABEL} east stairwell ({tag})."},
    )
    if st != 200:
        raise AssertionError(f"M11 report failed: {st} {raw!r}")
    filed = json.loads(raw)
    card_id = filed["card_id"]
    receipt = filed["receipt"]
    card_targets[card_id] = (HALL_NODE, "utility.electric_power", True)

    sms_wire = _RecordingSmsWire(refuse={phones["wren"]})
    mail_wire = _RecordingMailWire()
    out1 = worker.beat(
        conn,
        tenant_id=tenant_id,
        adapter=sms_wire,
        email_adapter=mail_wire,
        understanding=_make_understanding(conn, card_targets),
        sign=tsa_sign,
        trusted_ca_pem=ca_pem,
        window_at=lambda _n: "business_hours",
        now=STORY_CLOCK,
    )
    if out1.get("errors"):
        raise AssertionError(f"M11 beat 1 errors: {out1['errors']!r}")

    http_client.sign_in(SEAT_APPROVER)
    st, _h, raw = http_client.get(f"/api/console/cards/{card_id}/notices")
    if st != 200:
        raise AssertionError(f"M11 card notices failed: {st} {raw!r}")
    orig_notice = json.loads(raw)["notices"][0]
    orig_notice_id = orig_notice["notice_id"]
    st, _h, raw = http_client.post_json(
        f"/api/console/notices/{orig_notice_id}/instruction",
        {"line": "Use the west corridor while east stairwell power is inspected."},
    )
    if st != 200:
        raise AssertionError(f"M11 instruction failed: {st} {raw!r}")
    st, _h, raw = http_client.get(f"/api/console/cards/{card_id}/notices")
    digest = next(
        n["rendering_hash"]
        for n in json.loads(raw)["notices"]
        if n["notice_id"] == orig_notice_id
    )
    st, _h, raw = http_client.post_json(
        f"/api/console/notices/{orig_notice_id}/approve",
        {"reason": "Fictional internal approval reason: residents need stairwell notice.",
         "rendering_hash": digest},
    )
    if st != 200:
        raise AssertionError(f"M11 approve failed: {st} {raw!r}")

    out2 = worker.beat(
        conn,
        tenant_id=tenant_id,
        adapter=sms_wire,
        email_adapter=mail_wire,
        understanding=None,
        sign=tsa_sign,
        trusted_ca_pem=ca_pem,
        window_at=lambda _n: "business_hours",
        now=STORY_CLOCK,
    )
    if out2.get("errors"):
        raise AssertionError(f"M11 beat 2 errors: {out2['errors']!r}")

    with conn.cursor() as cur:
        cur.execute(
            "SELECT recipient_ref, page_token::text, delivery_id::text, state "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND channel = 'sms'",
            (tenant_id, orig_notice_id),
        )
        orig_rows = {m: (tok, did, state) for m, tok, did, state in cur.fetchall()}
        cur.execute(
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.approved' "
            "ORDER BY seq DESC LIMIT 1",
            (tenant_id, card_id),
        )
        (approved_event_id,) = cur.fetchone()

    orig_okafor_msg = next(
        m["body"] for m in sms_wire.sent if m["endpoint"] == phones["okafor"]
    )
    orig_signed_words = orig_okafor_msg.rsplit("\n", 1)[0]

    # Issue harm correction (by dean-rivera) naming w5-okafor as harmed.
    internal_corr_reason = "Fictional internal confession reason: west corridor was also blocked."
    st, _h, raw = http_client.post_json(
        f"/api/console/cards/{card_id}/corrections",
        {
            "reason": internal_corr_reason,
            "corrects_event_id": approved_event_id,
            "corrects_notice_id": orig_notice_id,
            "harmed_recipients": ["w5-okafor"],
        },
    )
    if st != 200:
        raise AssertionError(f"M11 issue correction failed: {st} {raw!r}")

    # Fold correction.issued into spine.events.
    out3 = worker.beat(
        conn,
        tenant_id=tenant_id,
        adapter=None,
        email_adapter=None,
        understanding=None,
        sign=tsa_sign,
        trusted_ca_pem=ca_pem,
        window_at=lambda _n: "business_hours",
        now=STORY_CLOCK,
    )
    if out3.get("errors"):
        raise AssertionError(f"M11 fold beat errors: {out3['errors']!r}")

    with conn.cursor() as cur:
        cur.execute(
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
            "ORDER BY seq DESC LIMIT 1",
            (tenant_id, card_id),
        )
        (correction_event_id,) = cur.fetchone()

    # Authorize confession from a second witnessed seat (ops-lead); approver stays dean-rivera.
    http_client.sign_in(SEAT_OPS)
    st, _h, raw = http_client.post_json(
        f"/api/console/cards/{card_id}/confessions",
        {
            "correction_event_id": correction_event_id,
            "expiry": (datetime.now(timezone.utc) + timedelta(days=2)).isoformat(),
        },
    )
    if st != 200:
        raise AssertionError(f"M11 authorize confession failed: {st} {raw!r}")
    confession_out = json.loads(raw)
    confession_notice_id = confession_out["notice_id"]

    conf_sms = _RecordingSmsWire()
    conf_mail = _RecordingMailWire()
    out4 = worker.beat(
        conn,
        tenant_id=tenant_id,
        adapter=conf_sms,
        email_adapter=conf_mail,
        understanding=None,
        sign=tsa_sign,
        trusted_ca_pem=ca_pem,
        window_at=lambda _n: "business_hours",
        now=STORY_CLOCK,
    )
    if out4.get("errors"):
        raise AssertionError(f"M11 confession send beat errors: {out4['errors']!r}")

    with conn.cursor() as cur:
        cur.execute(
            "SELECT page_token::text, delivery_id::text, state "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND channel = 'sms' "
            "AND recipient_ref = 'w5-okafor'",
            (tenant_id, confession_notice_id),
        )
        conf_token, conf_delivery_id, conf_state = cur.fetchone()

    conf_msg = next(m["body"] for m in conf_sms.sent if m["endpoint"] == phones["okafor"])
    conf_signed_words = conf_msg.rsplit("\n", 1)[0]

    return {
        "card_id": card_id,
        "receipt": receipt,
        "orig_notice_id": orig_notice_id,
        "orig_okafor_token": orig_rows["w5-okafor"][0],
        "orig_wren_token": orig_rows["w5-wren"][0],
        "orig_wren_delivery_id": orig_rows["w5-wren"][1],
        "orig_signed_words": orig_signed_words,
        "conf_notice_id": confession_notice_id,
        "conf_token": conf_token,
        "conf_delivery_id": conf_delivery_id,
        "conf_state": conf_state,
        "conf_signed_words": conf_signed_words,
        "internal_corr_reason": internal_corr_reason,
    }


def _ax_landmarks(nodes: list[dict]) -> list[str]:
    landmark_roles = {
        "main", "banner", "navigation", "contentinfo", "complementary", "region", "search",
    }
    return [n["role"] for n in nodes if n.get("role") in landmark_roles]


def _ax_headings(nodes: list[dict]) -> list[tuple[int | None, str]]:
    return [
        (n["props"].get("level"), n.get("name") or "")
        for n in nodes
        if n.get("role") == "heading"
    ]


class MemberAppealRecoveryPassingControlsTest(unittest.TestCase):
    """Verified passing live controls across M06-M12 (all MUST PASS)."""

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = _open_db_conn()
        cls.addClassCleanup(cls.conn.close)
        cls.phones = _seed_campus(cls.conn)
        cls.card_targets: dict[str, tuple[str, str, bool]] = {}
        cls.tsa_dir, tsa_sign, ca_pem = _make_tsa()
        cls.tsa = (tsa_sign, ca_pem)
        cls.addClassCleanup(cls.tsa_dir.cleanup)
        cls.dist_dir = _build_spa_once()
        cls.server = _LiveUvicornServer(
            dsn=_db_dsn(), tenant_id=_db_tenant(), dist_dir=cls.dist_dir
        )
        cls.addClassCleanup(cls.server.stop)
        cls.chrome = _ChromeCDP(width=320, height=568)
        cls.addClassCleanup(cls.chrome.close)

    def setUp(self) -> None:
        self._env_prev = os.environ.get("SPINE_SESSION_SECRET")
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET
        self.addCleanup(self._restore_secret)
        self.http = _HttpSession(self.server.base_url)

    def _restore_secret(self) -> None:
        if self._env_prev is None:
            os.environ.pop("SPINE_SESSION_SECRET", None)
        else:
            os.environ["SPINE_SESSION_SECRET"] = self._env_prev

    def test_m06_control_spa_report_receipt_and_anti_oracle_refusal(self) -> None:
        """M06 control: SPA report submission via keyboard at 320x568 yields durable receipt,
        focus recovery to #report-status, honest /r/{receipt}, and byte-identical 404 anti-oracle."""
        nav = self.chrome.navigate(f"{self.server.base_url}/")
        self.assertFalse(nav["failed"], nav)
        self.chrome.wait_until("document.querySelector('textarea#content') !== null")

        ax = self.chrome.ax_tree()
        self.assertIn("main", _ax_landmarks(ax))
        self.assertIn((1, "Report a campus issue"), _ax_headings(ax))
        metrics = self.chrome.reflow_metrics()
        self.assertEqual(metrics["overflowPx"], 0, metrics)

        self.chrome.tab_to("document.activeElement && document.activeElement.id === 'content'")
        report_text = f"Fictional M06 stairwell light out at {HALL_LABEL} ({uuid.uuid4().hex[:6]})."
        self.chrome.type_text(report_text)
        self.chrome.tab_to(
            "document.activeElement && document.activeElement.tagName === 'BUTTON' "
            "&& document.activeElement.textContent.includes('Send report')"
        )
        self.chrome.press_enter()
        self.chrome.wait_until("document.querySelector('#report-status a[href^=\"/r/\"]') !== null")

        active_id = self.chrome.eval_js("document.activeElement && document.activeElement.id")
        self.assertEqual(active_id, "report-status")
        receipt_href = self.chrome.eval_js(
            "document.querySelector('#report-status a[href^=\"/r/\"]').getAttribute('href')"
        )
        self.assertTrue(receipt_href.startswith("/r/"), receipt_href)
        self.assertTrue(
            self.chrome.eval_js("document.querySelector('textarea#contest-why') !== null")
        )

        # Open /r/{receipt} in real Chrome 159 at 320x568.
        nav_r = self.chrome.navigate(f"{self.server.base_url}{receipt_href}")
        self.assertEqual(nav_r["doc"]["status"], 200)
        self.assertEqual(nav_r["doc"]["headers"].get("referrer-policy"), "no-referrer")
        self.assertEqual(nav_r["doc"]["headers"].get("cache-control"), "no-store")
        self.assertEqual(nav_r["doc"]["headers"].get("x-content-type-options"), "nosniff")
        body_text = self.chrome.eval_js("document.body.innerText")
        self.assertIn("Report status", body_text)
        self.assertIn("We have your report.", body_text)
        self.assertEqual(self.chrome.reflow_metrics()["overflowPx"], 0)

        # Anti-oracle non-disclosure: forged, nonexistent-signed, and malformed receipts match byte-for-byte.
        forged = "A" * 43
        signed_missing = receipt_door.token(_db_tenant(), str(uuid.uuid4()))
        malformed = "not-a-valid-receipt"
        answers = []
        for candidate in (forged, signed_missing, malformed):
            st_g, h_g, b_g = self.http.get(f"/r/{candidate}")
            st_p, h_p, b_p = self.http.post_form(f"/r/{candidate}", {"why": "Fictional contest."})
            st_a, h_a, b_a = self.http.post_json(
                "/api/reports",
                {"content_text": "Fictional contest.", "appeal": {"receipt": candidate}},
            )
            for st, hdrs, body in ((st_g, h_g, b_g), (st_p, h_p, b_p), (st_a, h_a, b_a)):
                self.assertEqual(st, 404)
                self.assertEqual(hdrs.get("referrer-policy"), "no-referrer")
                self.assertEqual(hdrs.get("cache-control"), "no-store")
                answers.append(body)
        self.assertEqual(len(set(answers)), 1, "Anti-oracle refusal bodies diverged across probes")

    def test_m07_control_disposition_contest_keyboard_durable_and_answered(self) -> None:
        """M07 control: closed_not_campus disposition contested via keyboard on /r/{receipt},
        persists durably in PG18, routes away from contested seat, refuses invalid API payloads,
        and displays honest answer after operator review."""
        tag = uuid.uuid4().hex[:8]
        st, _h, raw = self.http.post_json(
            "/api/reports",
            {"content_text": f"Fictional M07 hallway light out near {HALL_LABEL} ({tag})."},
        )
        self.assertEqual(st, 200, raw)
        filed = json.loads(raw)
        card_id, report_id, receipt = filed["card_id"], filed["report_id"], filed["receipt"]
        self.card_targets[card_id] = (HALL_NODE, "utility.electric_power", False)

        out = worker.beat(
            self.conn,
            tenant_id=_db_tenant(),
            adapter=None,
            understanding=_make_understanding(self.conn, self.card_targets),
            sign=self.tsa[0],
            trusted_ca_pem=self.tsa[1],
            window_at=lambda _n: "business_hours",
            now=STORY_CLOCK,
        )
        self.assertEqual(out["errors"], {}, out)

        internal_reason = "Fictional internal reason: building is outside campus jurisdiction."
        self.http.sign_in(SEAT_APPROVER)
        st, _h, raw = self.http.post_json(
            f"/api/console/cards/{card_id}/not-campus", {"reason": internal_reason}
        )
        self.assertEqual(st, 200, raw)

        # Open /r/{receipt} in Chrome 159 at 320x568 and inspect disposition + non-leakage.
        nav = self.chrome.navigate(f"{self.server.base_url}/r/{receipt}")
        self.assertEqual(nav["doc"]["status"], 200)
        self.assertEqual(self.chrome.reflow_metrics()["overflowPx"], 0)
        page_text = self.chrome.eval_js("document.body.innerText")
        self.assertIn("Your report is not something the campus can act on.", page_text)
        self.assertIn("If you think that is wrong, say why in the form below.", page_text)
        self.assertNotIn(internal_reason, page_text)

        # Keyboard-only contest submission in Chrome 159.
        self.chrome.tab_to("document.activeElement && document.activeElement.id === 'why'")
        contest_words = f"Fictional M07 contest: {HALL_LABEL} is operated by the campus ({tag})."
        self.chrome.type_text(contest_words)
        self.chrome.tab_to(
            "document.activeElement && document.activeElement.tagName === 'BUTTON' "
            "&& document.activeElement.textContent.includes('Say this is wrong')"
        )
        sub = self.chrome.submit_and_wait_navigation()
        self.assertFalse(sub["failed"], sub)
        self.assertEqual(sub["doc"]["status"], 200)
        after_text = self.chrome.eval_js("document.body.innerText")
        self.assertIn("You said this was wrong. A named human holds that.", after_text)

        # Verify durable PG18 appeal row + staged events + non-contested holder routing.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT appeal_id::text, routed_to, state, concerns->>'description' "
                "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s",
                (_db_tenant(), card_id),
            )
            rows = cur.fetchall()
            self.assertEqual(len(rows), 1, rows)
            appeal_id, holder, state, stored_desc = rows[0]
            self.assertEqual(state, "routed")
            self.assertEqual(stored_desc, contest_words)
            self.assertIsNotNone(holder)
            self.assertNotEqual(holder, SEAT_APPROVER, "Contested decider must not hold the appeal")
            cur.execute(
                "SELECT literal FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal IN ('appeal.opened', 'appeal.routed')",
                (_db_tenant(), card_id),
            )
            self.assertEqual({r[0] for r in cur.fetchall()}, {"appeal.opened", "appeal.routed"})

        # Invalid API contest payloads refused with 422 without adding rows.
        st_blank, _h, _b = self.http.post_json(
            "/api/reports", {"content_text": "   ", "appeal": {"receipt": receipt}}
        )
        st_named, _h, _b = self.http.post_json(
            "/api/reports",
            {
                "reporter_ref": "member@example.edu",
                "content_text": "Valid words",
                "appeal": {"receipt": receipt},
            },
        )
        self.assertEqual(st_blank, 422)
        self.assertEqual(st_named, 422)

        # Answering handling_was_wrong while card is still closed_not_campus refuses 409;
        # reopening the card first via POST /cards/{id}/reopen lets the holding seat answer 200.
        internal_answer_reason = "Fictional internal review note: verified campus map."
        self.http.sign_in(holder)
        st_closed, _h, _raw_c = self.http.post_json(
            f"/api/console/appeals/{appeal_id}/answer",
            {"outcome": "handling_was_wrong", "reason": internal_answer_reason},
        )
        self.assertEqual(st_closed, 409)
        self.http.sign_in(SEAT_APPROVER)
        st_reopen, _h, raw_reopen = self.http.post_json(
            f"/api/console/cards/{card_id}/reopen",
            {"reason": "Fictional reopen after appeal showed building is on campus."},
        )
        self.assertEqual(st_reopen, 200, raw_reopen)
        self.http.sign_in(holder)
        st, _h, raw = self.http.post_json(
            f"/api/console/appeals/{appeal_id}/answer",
            {"outcome": "handling_was_wrong", "reason": internal_answer_reason},
        )
        self.assertEqual(st, 200, raw)
        nav2 = self.chrome.navigate(f"{self.server.base_url}/r/{receipt}")
        self.assertEqual(nav2["doc"]["status"], 200)
        final_text = self.chrome.eval_js("document.body.innerText")
        self.assertIn("Answered: the way your report was handled was wrong.", final_text)
        self.assertIn("found that your report had been handled wrongly.", final_text)
        self.assertNotIn(internal_answer_reason, final_text)

    def test_m08_control_unanchored_appeal_api_receipt_and_ask_door(self) -> None:
        """M08 control: unanchored appeal succeeds through POST /api/reports JSON API, mints
        APPEAL_DOMAIN receipt viewable at /r/{receipt}, refuses invalid payloads, and /ask works."""
        st_no_id, _h, _b = self.http.post_json(
            "/api/reports",
            {"content_text": "I should have been covered.", "appeal": {"where": HALL_LABEL}},
        )
        self.assertEqual(st_no_id, 422)
        st_mixed, _h, _b = self.http.post_json(
            "/api/reports",
            {
                "content_text": "Mixed anchor.",
                "appeal": {"receipt": "A" * 43, "where": HALL_LABEL},
            },
        )
        self.assertEqual(st_mixed, 422)

        st, _h, raw = self.http.post_json(
            "/api/reports",
            {
                "reporter_ref": "unwarned-w5@example.edu",
                "content_text": f"I was inside {HALL_LABEL} and should have received the outage notice.",
                "appeal": {"where": HALL_LABEL, "when": "2026-08-12 14:00"},
            },
        )
        self.assertEqual(st, 200, raw)
        opened = json.loads(raw)
        self.assertEqual(opened["disposition"], "appealed")
        self.assertIsNotNone(opened["appeal_id"])
        self.assertIsNotNone(opened["receipt"])
        appeal_id = opened["appeal_id"]
        appeal_receipt = opened["receipt"]

        nav = self.chrome.navigate(f"{self.server.base_url}/r/{appeal_receipt}")
        self.assertEqual(nav["doc"]["status"], 200)
        self.assertEqual(self.chrome.reflow_metrics()["overflowPx"], 0)
        self.assertIn(
            "You said this was wrong. A named human holds that.",
            self.chrome.eval_js("document.body.innerText"),
        )
        self.assertEqual(self.chrome.eval_js("document.querySelectorAll('form').length"), 0)

        # POST to an unanchored appeal's receipt refuses with flat 404 anti-oracle.
        st_post, _h, _b = self.http.post_form(f"/r/{appeal_receipt}", {"why": "Not allowed here."})
        self.assertEqual(st_post, 404)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT routed_to FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
                (_db_tenant(), appeal_id),
            )
            (holder,) = cur.fetchone()
        self.http.sign_in(holder)
        st, _h, raw = self.http.post_json(
            f"/api/console/appeals/{appeal_id}/answer",
            {
                "outcome": "should_have_been",
                "reason": "Fictional check confirmed omission.",
                "checked_cards": [],
            },
        )
        self.assertEqual(st, 200, raw)

        nav2 = self.chrome.navigate(f"{self.server.base_url}/r/{appeal_receipt}")
        self.assertEqual(nav2["doc"]["status"], 200)
        self.assertIn(
            "Answered: you should have been covered, and a correction follows.",
            self.chrome.eval_js("document.body.innerText"),
        )

        # /ask browser door control: blank refused with explicit reason; valid question filed to shield seats.
        st_empty, _h, empty_body = self.http.post_form("/ask", {"words": "   "})
        self.assertEqual(st_empty, 422)
        self.assertIn(b"Your question was not sent because it is empty.", empty_body)

        nav_ask = self.chrome.navigate(f"{self.server.base_url}/ask")
        self.assertEqual(nav_ask["doc"]["status"], 200)
        self.assertEqual(self.chrome.reflow_metrics()["overflowPx"], 0)
        self.chrome.tab_to("document.activeElement && document.activeElement.id === 'words'")
        self.chrome.type_text("Fictional question about campus notices for my address.")
        self.chrome.tab_to("document.activeElement && document.activeElement.tagName === 'BUTTON'")
        sub_ask = self.chrome.submit_and_wait_navigation()
        self.assertEqual(sub_ask["doc"]["status"], 200)
        ask_link = self.chrome.eval_js("document.querySelector('a[href^=\"/ask/\"]').getAttribute('href')")
        self.assertTrue(ask_link.startswith("/ask/"), ask_link)

        # Non-shield seat refused 403 on record-requests; shield-officer reads 200.
        self.http.sign_in(SEAT_APPROVER)
        st_forbid, _h, _b = self.http.get("/api/console/record-requests")
        self.assertEqual(st_forbid, 403)
        self.http.sign_in(SEAT_SHIELD)
        st_shield, _h, raw_shield = self.http.get("/api/console/record-requests")
        self.assertEqual(st_shield, 200, raw_shield)
        self.assertGreaterEqual(len(json.loads(raw_shield)["requests"]), 1)

    def test_m09_control_departed_member_sms_refusal_and_ask_shield_workflow(self) -> None:
        """M09 control: member_sign_in refuses SMS OTP for departed, unmatched, and self-only
        numbers while issuing OTP to a sole current member; /ask allows non-SSO question + shield workflow."""
        app_conn = _open_app_conn()
        self.addCleanup(app_conn.close)
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
        self.addCleanup(fake.stop)
        adapter = TwilioShapedSms(
            port=fake.port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
            connect_seconds=0.5, total_seconds=1.5,
        )

        for key in ("curr_1", "departed", "self_only", "unmatched"):
            challenge = hashlib.sha256(secrets.token_bytes(32)).digest()
            ms.request(
                app_conn,
                tenant_id=_db_tenant(),
                challenge_hash=challenge,
                endpoint=self.phones[key],
            )
        report = ms.lane(
            app_conn,
            tenant_id=_db_tenant(),
            adapter=adapter,
            budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
        )
        self.assertEqual(report.get("sent"), 1, report)
        self.assertEqual(report.get("not_sent_departed"), 1, report)
        self.assertEqual(report.get("not_on_file"), 2, report)
        delivered_to = [r["to_number"] for r in fake.rows()]
        self.assertEqual(delivered_to, [self.phones["curr_1"]])

        # Departed member files /ask without SSO; shield officer answers proofing_needed -> answered_after_proof.
        st, _h, raw_html = self.http.post_form(
            "/ask", {"words": "Departed member requesting standing record review."}
        )
        self.assertEqual(st, 200)
        m = re.search(r'href="(/ask/[A-Za-z0-9_-]{43})"', raw_html.decode("utf-8"))
        self.assertIsNotNone(m, raw_html)
        ask_path = m.group(1)
        ref_m = re.search(r"Reference:\s*<b>([0-9a-f]{8})</b>", raw_html.decode("utf-8"))
        self.assertIsNotNone(ref_m, raw_html)
        short_ref = ref_m.group(1)

        self.http.sign_in(SEAT_SHIELD)
        st, _h, raw = self.http.get("/api/console/record-requests")
        self.assertEqual(st, 200, raw)
        reqs = json.loads(raw)["requests"]
        req_row = next(r for r in reqs if r["reference"] == short_ref)
        req_id = req_row["request_id"]

        st, _h, raw = self.http.post_json(
            f"/api/console/record-requests/{req_id}/answer",
            {"answer_class": "proofing_needed"},
        )
        self.assertEqual(st, 200, raw)
        nav1 = self.chrome.navigate(f"{self.server.base_url}{ask_path}")
        self.assertEqual(nav1["doc"]["status"], 200)
        self.assertIn(
            "To answer, the campus needs to confirm who you are.",
            self.chrome.eval_js("document.body.innerText"),
        )

        st, _h, raw = self.http.post_json(
            f"/api/console/record-requests/{req_id}/answer",
            {"answer_class": "answered_after_proof"},
        )
        self.assertEqual(st, 200, raw)
        nav2 = self.chrome.navigate(f"{self.server.base_url}{ask_path}")
        self.assertEqual(nav2["doc"]["status"], 200)
        self.assertIn(
            "A person at the campus answered your question after confirming who you are.",
            self.chrome.eval_js("document.body.innerText"),
        )

    def test_m10_control_proofing_throttle_anti_oracle_stale_and_recovery(self) -> None:
        """M10 control: member_sign_in enforces CAP_SHORT throttling per handle_mac, stale expiry,
        recovery after window expiry, human-help preservation while throttled, and /ask anti-oracle."""
        app_conn = _open_app_conn()
        self.addCleanup(app_conn.close)
        self.addCleanup(db_util.reset_clock, self.conn, app_conn)
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
        self.addCleanup(fake.stop)
        adapter = TwilioShapedSms(
            port=fake.port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
            connect_seconds=0.5, total_seconds=1.5,
        )

        # 1. Stale queued request settles 'stale' without sending SMS.
        stale_ch = hashlib.sha256(secrets.token_bytes(32)).digest()
        ms.request(app_conn, tenant_id=_db_tenant(), challenge_hash=stale_ch, endpoint=self.phones["curr_2"])
        db_util.step_clock(11 * 60, self.conn, app_conn)
        stale_rep = ms.lane(
            app_conn,
            tenant_id=_db_tenant(),
            adapter=adapter,
            budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
        )
        self.assertEqual(stale_rep.get("stale"), 1, stale_rep)
        self.assertEqual([r for r in fake.rows() if r["to_number"] == self.phones["curr_2"]], [])

        # 2. CAP_SHORT (3 sends / 15m) throttles the 4th attempt on curr_2 while curr_1 stays unthrottled.
        for _ in range(ms.CAP_SHORT[0] + 1):
            ch = hashlib.sha256(secrets.token_bytes(32)).digest()
            ms.request(app_conn, tenant_id=_db_tenant(), challenge_hash=ch, endpoint=self.phones["curr_2"])
        cap_rep = ms.lane(
            app_conn,
            tenant_id=_db_tenant(),
            adapter=adapter,
            budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
        )
        self.assertEqual(cap_rep, {"sent": ms.CAP_SHORT[0], "throttled": 1}, cap_rep)

        # Distinct member curr_1 is unaffected by curr_2's throttle.
        other_ch = hashlib.sha256(secrets.token_bytes(32)).digest()
        ms.request(app_conn, tenant_id=_db_tenant(), challenge_hash=other_ch, endpoint=self.phones["curr_1"])
        other_rep = ms.lane(
            app_conn,
            tenant_id=_db_tenant(),
            adapter=adapter,
            budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
        )
        self.assertEqual(other_rep, {"sent": 1}, other_rep)

        # 3. While throttled, /ask and ordinary/emergency /api/reports stay completely unblocked.
        st_ask, _h, _b = self.http.post_form("/ask", {"words": "Need human help while throttled."})
        self.assertEqual(st_ask, 200)
        st_rep, _h, rep_raw = self.http.post_json(
            "/api/reports", {"content_text": "There is a gas leak and fire in the corridor right now."}
        )
        self.assertEqual(st_rep, 200)
        self.assertTrue(json.loads(rep_raw)["emergency_redirect"])

        # 4. After CAP_SHORT window elapses (16 min), curr_2 recovers and sends cleanly.
        db_util.step_clock(16 * 60, self.conn, app_conn)
        rec_ch = hashlib.sha256(secrets.token_bytes(32)).digest()
        ms.request(app_conn, tenant_id=_db_tenant(), challenge_hash=rec_ch, endpoint=self.phones["curr_2"])
        rec_rep = ms.lane(
            app_conn,
            tenant_id=_db_tenant(),
            adapter=adapter,
            budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
        )
        self.assertEqual(rec_rep, {"sent": 1}, rec_rep)

        # 5. Anti-oracle uniform 404 on /ask/{token}.
        st1, h1, b1 = self.http.get("/ask/" + "a" * 43)
        st2, h2, b2 = self.http.get("/ask/short-bad-token")
        self.assertEqual((st1, st2), (404, 404))
        self.assertEqual(b1, b2)
        self.assertEqual(h1.get("referrer-policy"), "no-referrer")
        self.assertEqual(h1.get("x-frame-options"), "DENY")

    def test_m11_control_live_harm_correction_confession_and_honest_ceiling(self) -> None:
        """M11 control: live operator harm correction withholds original harmful words on /n/{orig},
        dispatches signed confession words on /n/{conf}, preserves privacy (no private delivery history
        or internal reasons on capability links), and enforces AC-3 honesty ceiling."""
        m11 = _create_harm_correction_and_confession(
            self.conn, self.http, self.card_targets, self.tsa[0], self.tsa[1], self.phones
        )

        # Original notice link after correction: harmful words withheld, privacy intact, 320px clean.
        nav_orig = self.chrome.navigate(f"{self.server.base_url}/n/{m11['orig_okafor_token']}")
        self.assertEqual(nav_orig["doc"]["status"], 200)
        self.assertEqual(self.chrome.reflow_metrics()["overflowPx"], 0)
        ax_orig = self.chrome.ax_tree()
        self.assertIn("main", _ax_landmarks(ax_orig))
        self.assertIn((1, "Campus notice"), _ax_headings(ax_orig))
        orig_text = self.chrome.eval_js("document.body.innerText")
        self.assertIn("This notice was corrected. Its words are not shown here.", orig_text)
        self.assertNotIn(m11["orig_signed_words"], orig_text)
        self.assertNotIn("w5-okafor", orig_text)
        self.assertNotIn(m11["internal_corr_reason"], orig_text)

        # Confession notice link: signed words shown, approver is dean-rivera, honest ceiling holds.
        nav_conf = self.chrome.navigate(f"{self.server.base_url}/n/{m11['conf_token']}")
        self.assertEqual(nav_conf["doc"]["status"], 200)
        self.assertEqual(self.chrome.reflow_metrics()["overflowPx"], 0)
        ax_conf = self.chrome.ax_tree()
        self.assertIn("main", _ax_landmarks(ax_conf))
        self.assertIn((1, "Campus notice"), _ax_headings(ax_conf))
        conf_text = self.chrome.eval_js("document.body.innerText")
        self.assertIn(m11["conf_signed_words"], conf_text)
        self.assertIn(f"Approved by {SEAT_APPROVER}", conf_text)
        self.assertIn("What changed is not shown on this page.", conf_text)
        self.assertNotIn(m11["internal_corr_reason"], conf_text)
        self.assertNotIn("w5-okafor", conf_text)

        # AC-3 honesty ceiling: page fetches never promote delivery state to confirmed_read.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                (_db_tenant(), m11["conf_delivery_id"]),
            )
            (state_after,) = cur.fetchone()
            self.assertNotEqual(state_after, "confirmed_read")

    def test_m12_control_sms_ride_back_affirmative_negative_precommit_500_and_no_dup(self) -> None:
        """M12 control: SMS ride-back on /n/{token} supports keyboard Yes/No/Unsure, pre-commit
        HTTP 500 recovery, durable verification seals, and zero duplicate commit on replay."""
        # Card 1: Affirmative Yes via keyboard.
        c_yes = _walk_card_to_work_done(
            self.conn, self.http, self.card_targets, self.tsa[0], self.tsa[1],
            channel="sms", entrance=DOOR_YES_NODE, label=DOOR_YES_LABEL, phone=self.phones["rb_yes"],
        )
        tok_yes = _approve_and_send_ride_back(
            self.conn, self.http, c_yes["card_id"], self.tsa[0], self.tsa[1]
        )
        nav_y = self.chrome.navigate(f"{self.server.base_url}/n/{tok_yes}")
        self.assertEqual(nav_y["doc"]["status"], 200)
        self.assertEqual(self.chrome.reflow_metrics()["overflowPx"], 0)
        self.chrome.tab_to(
            "document.activeElement && document.activeElement.tagName === 'BUTTON' "
            "&& document.activeElement.textContent.trim() === 'Yes'"
        )
        sub_y = self.chrome.submit_and_wait_navigation()
        self.assertEqual(sub_y["doc"]["status"], 200)
        self.assertIn(
            "Thank you. That is recorded against your report.",
            self.chrome.eval_js("document.body.innerText"),
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (_db_tenant(), c_yes["card_id"]),
            )
            self.assertEqual(cur.fetchone()[0], "verified_resolved")
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.confirmed'",
                (_db_tenant(), c_yes["card_id"]),
            )
            self.assertEqual(cur.fetchone()[0], 1)

        # Replaying POST /n/{tok_yes}/yes must NOT commit a duplicate event.
        st_dup, _h, _b = self.http.request("POST", f"/n/{tok_yes}/yes")
        self.assertEqual(st_dup, 404)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.confirmed'",
                (_db_tenant(), c_yes["card_id"]),
            )
            self.assertEqual(cur.fetchone()[0], 1)

        # Card 2: Unsure (keeps ask live), pre-commit HTTP 500 recovery, then keyboard Negative No.
        c_no = _walk_card_to_work_done(
            self.conn, self.http, self.card_targets, self.tsa[0], self.tsa[1],
            channel="sms", entrance=DOOR_NO_NODE, label=DOOR_NO_LABEL, phone=self.phones["rb_no"],
        )
        tok_no = _approve_and_send_ride_back(
            self.conn, self.http, c_no["card_id"], self.tsa[0], self.tsa[1]
        )
        # First answer "I can't tell from here" — records unsure_at and leaves ask live.
        nav_u = self.chrome.navigate(f"{self.server.base_url}/n/{tok_no}")
        self.assertEqual(nav_u["doc"]["status"], 200)
        self.chrome.tab_to(
            "document.activeElement && document.activeElement.tagName === 'BUTTON' "
            "&& document.activeElement.textContent.includes(\"can't tell\")"
        )
        sub_u = self.chrome.submit_and_wait_navigation()
        self.assertEqual(sub_u["doc"]["status"], 200)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, unsure_at IS NOT NULL FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND card_id = %s",
                (_db_tenant(), c_no["card_id"]),
            )
            self.assertEqual(cur.fetchone(), ("sent", True))

        # Pre-commit HTTP 500 fault on POST /n/{tok_no}/no via CDP Fetch.enable.
        self.chrome.navigate(f"{self.server.base_url}/n/{tok_no}")
        err_html = base64.b64encode(
            receipt_door.browser_error_page(
                "Something went wrong here", unavailable=True, report_form=True
            ).encode("utf-8")
        ).decode("ascii")

        def _inject_500(params: dict) -> None:
            self.chrome.send(
                "Fetch.fulfillRequest",
                {
                    "requestId": params["requestId"],
                    "responseCode": 500,
                    "responseHeaders": [{"name": "Content-Type", "value": "text/html; charset=utf-8"}],
                    "body": err_html,
                },
                session_id=self.chrome.session_id,
            )

        self.chrome.set_fetch_interception(
            [{"urlPattern": f"*/n/{tok_no}/no", "requestStage": "Request"}], _inject_500
        )
        try:
            self.chrome.tab_to(
                "document.activeElement && document.activeElement.tagName === 'BUTTON' "
                "&& document.activeElement.textContent.trim() === 'No'"
            )
            sub_500 = self.chrome.submit_and_wait_navigation()
            self.assertEqual(sub_500["doc"]["status"], 500)
        finally:
            self.chrome.clear_fetch_interception()

        # Verify PG18 was untouched by pre-commit 500, then recover by navigating back and submitting No.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s",
                (_db_tenant(), c_no["card_id"]),
            )
            self.assertEqual(cur.fetchone()[0], "sent")

        self.chrome.navigate(f"{self.server.base_url}/n/{tok_no}")
        self.chrome.tab_to(
            "document.activeElement && document.activeElement.tagName === 'BUTTON' "
            "&& document.activeElement.textContent.trim() === 'No'"
        )
        sub_no = self.chrome.submit_and_wait_navigation()
        self.assertEqual(sub_no["doc"]["status"], 200)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (_db_tenant(), c_no["card_id"]),
            )
            self.assertEqual(cur.fetchone()[0], "in_progress")
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.negative'",
                (_db_tenant(), c_no["card_id"]),
            )
            self.assertEqual(cur.fetchone()[0], 1)


class MemberAppealRecoveryFailingWitnessesTest(unittest.TestCase):
    """Empirical failing witnesses for real Functional Failures (FF) and Product Gaps (PG).

    Every witness in this class MUST FAIL with exact, measured evidence (0 errors).
    """

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = _open_db_conn()
        cls.addClassCleanup(cls.conn.close)
        cls.phones = _seed_campus(cls.conn)
        cls.card_targets: dict[str, tuple[str, str, bool]] = {}
        cls.tsa_dir, tsa_sign, ca_pem = _make_tsa()
        cls.tsa = (tsa_sign, ca_pem)
        cls.addClassCleanup(cls.tsa_dir.cleanup)
        cls.dist_dir = _build_spa_once()
        cls.server = _LiveUvicornServer(
            dsn=_db_dsn(), tenant_id=_db_tenant(), dist_dir=cls.dist_dir
        )
        cls.addClassCleanup(cls.server.stop)
        cls.chrome = _ChromeCDP(width=320, height=568)
        cls.addClassCleanup(cls.chrome.close)

    def setUp(self) -> None:
        self._env_prev = os.environ.get("SPINE_SESSION_SECRET")
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET
        self.addCleanup(self._restore_secret)
        self.http = _HttpSession(self.server.base_url)

    def _restore_secret(self) -> None:
        if self._env_prev is None:
            os.environ.pop("SPINE_SESSION_SECRET", None)
        else:
            os.environ["SPINE_SESSION_SECRET"] = self._env_prev

    def test_m06_pg_no_member_record_door_or_notice_anchored_appeal(self) -> None:
        """[PG] M06 First Missing Step: no dedicated member record/sign-in browser door exists
        on eacd3624, and visible notice pages (/n/{token}) offer zero notice-anchored appeal path."""
        stranded_paths = {}
        for path in ("/m", "/m/code", "/m/record", "/record"):
            self.chrome.navigate(f"{self.server.base_url}{path}")
            self.chrome.wait_until("document.querySelector('h1') !== null")
            h1 = self.chrome.eval_js("document.querySelector('h1').textContent.trim()")
            stranded_paths[path] = h1

        # Create a live visible notice and check whether /n/{token} has any appeal control.
        m11 = _create_harm_correction_and_confession(
            self.conn, self.http, self.card_targets, self.tsa[0], self.tsa[1], self.phones
        )
        self.chrome.navigate(f"{self.server.base_url}/n/{m11['conf_token']}")
        notice_controls = self.chrome.eval_js(
            "({forms: document.querySelectorAll('form').length, "
            "links: [...document.querySelectorAll('a')].map(a => a.getAttribute('href')), "
            "buttons: document.querySelectorAll('button').length})"
        )
        st_notice_anchor, _h, raw_notice_anchor = self.http.post_json(
            "/api/reports",
            {
                "content_text": "Contesting this notice.",
                "appeal": {"receipt": m11["conf_token"]},
            },
        )
        self.assertTrue(
            any(h1 != "That page does not exist" for h1 in stranded_paths.values())
            and (notice_controls["forms"] > 0 or len(notice_controls["links"]) > 0),
            f"[PG][M06] First Missing Step: no member record door exists "
            f"(candidate paths all render Stranded 404 fallback: {stranded_paths!r}); "
            f"visible notice page /n/{{token}} has zero appeal form/link ({notice_controls!r}); "
            f"anchoring POST /api/reports on notice token refused with HTTP {st_notice_anchor} "
            f"({len(raw_notice_anchor)} bytes).",
        )

    def test_m07_ff_ordinary_validation_422_silently_drops_error_and_draft_on_receipt_contest(self) -> None:
        """[FF] M07: non-emergency validation failure on POST /r/{receipt} returns HTTP 422 with
        ZERO error text, ZERO aria-invalid, and silently erases the member's draft."""
        st, _h, raw = self.http.post_json(
            "/api/reports", {"content_text": f"Fictional M07 validation test ({uuid.uuid4().hex[:6]})."}
        )
        self.assertEqual(st, 200, raw)
        receipt = json.loads(raw)["receipt"]

        # 1. Live Chrome 159 keyboard submission of spaces-only ("   "): passes HTML5 `required`,
        # returns HTTP 422 with zero error feedback.
        self.chrome.navigate(f"{self.server.base_url}/r/{receipt}")
        baseline_text = self.chrome.eval_js("document.body.innerText")
        self.chrome.tab_to("document.activeElement && document.activeElement.id === 'why'")
        self.chrome.type_text("   ")
        self.chrome.tab_to("document.activeElement && document.activeElement.tagName === 'BUTTON'")
        sub = self.chrome.submit_and_wait_navigation()
        after_422_text = self.chrome.eval_js("document.body.innerText")
        aria_invalid = self.chrome.eval_js(
            "document.querySelector('#why').getAttribute('aria-invalid')"
        )

        # 2. Over-limit non-emergency draft (>20,000 chars) returns 422 with zero error AND wipes textarea.
        oversized = "Fictional detail " + ("x" * 20_050)
        st_over, _h, over_html = self.http.post_form(f"/r/{receipt}", {"why": oversized})
        over_text = over_html.decode("utf-8", "replace")
        preserves_draft = "Fictional detail" in over_text
        has_error_copy = any(
            phrase in after_422_text.lower() or phrase in over_text.lower()
            for phrase in ("not sent", "is empty", "longer than", "cannot keep", "invalid")
        )

        self.assertTrue(
            has_error_copy and preserves_draft and aria_invalid == "true",
            f"[FF][M07] POST /r/{{receipt}} ordinary validation failure is silent and destructive: "
            f"whitespace submit in Chrome 159 returned HTTP {sub['doc']['status']} with "
            f"identical body text ({after_422_text == baseline_text}), aria-invalid={aria_invalid!r}, "
            f"has_error_copy={has_error_copy}; oversized submit returned HTTP {st_over} with "
            f"preserves_draft={preserves_draft} (draft wiped to empty textarea).",
        )

    def test_m07_ff_duplicate_open_contest_silently_discarded_via_live_form(self) -> None:
        """[FF] M07: while an open calm contest exists, /r/{receipt} still renders an active
        contest form, accepts a second distinct submission with HTTP 200 OK, and silently drops
        the member's new words without saving them or disclosing collapse."""
        tag = uuid.uuid4().hex[:8]
        st, _h, raw = self.http.post_json(
            "/api/reports", {"content_text": f"Fictional M07 duplicate test ({tag})."}
        )
        self.assertEqual(st, 200, raw)
        filed = json.loads(raw)
        card_id, receipt = filed["card_id"], filed["receipt"]

        first_words = f"First contest reason: wrong room ({tag})."
        second_words = f"Second distinct contest reason: ramp gate chained shut ({tag})."

        # Submit Contest #1 in Chrome 159.
        self.chrome.navigate(f"{self.server.base_url}/r/{receipt}")
        self.chrome.tab_to("document.activeElement && document.activeElement.id === 'why'")
        self.chrome.type_text(first_words)
        self.chrome.tab_to("document.activeElement && document.activeElement.tagName === 'BUTTON'")
        sub1 = self.chrome.submit_and_wait_navigation()
        self.assertEqual(sub1["doc"]["status"], 200)

        # Page STILL renders an enabled contest form despite st.folds == True.
        form_still_live = self.chrome.eval_js(
            "Boolean(document.querySelector('form textarea#why:not([disabled])') "
            "&& document.querySelector('form button[type=submit]:not([disabled])'))"
        )
        self.chrome.tab_to("document.activeElement && document.activeElement.id === 'why'")
        self.chrome.type_text(second_words)
        self.chrome.tab_to("document.activeElement && document.activeElement.tagName === 'BUTTON'")
        sub2 = self.chrome.submit_and_wait_navigation()
        body2 = self.chrome.eval_js("document.body.innerText")

        # Also check JSON API response for duplicate calm contest: exposes no `collapsed` disclosure.
        st_api2, _h, raw_api2 = self.http.post_json(
            "/api/reports",
            {"content_text": f"Third distinct API contest ({tag}).", "appeal": {"receipt": receipt}},
        )
        api2 = json.loads(raw_api2)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT appeal_id::text, concerns->>'description' "
                "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s",
                (_db_tenant(), card_id),
            )
            appeals_in_db = cur.fetchall()

        second_saved = any(second_words in (d or "") for _aid, d in appeals_in_db)
        disclosed_collapse = any(
            w in body2.lower() for w in ("already open", "duplicate", "folded", "collapsed", "not saved")
        )
        self.assertTrue(
            second_saved or sub2["doc"]["status"] in (409, 422) or disclosed_collapse,
            f"[FF][M07] Duplicate open contest silently discarded: form_still_live={form_still_live}, "
            f"second POST /r/{{receipt}} returned HTTP {sub2['doc']['status']} with zero collapse/duplicate "
            f"disclosure (disclosed_collapse={disclosed_collapse}), PG18 spine.appeals={appeals_in_db!r} "
            f"(second_saved={second_saved}); JSON POST /api/reports also returned HTTP {st_api2} "
            f"keys={sorted(api2.keys())} without disclosing collapsed=True.",
        )

    def test_m07_m08_m10_m12_ff_server_rendered_member_pages_axtree_landmarks_headings_and_targets(self) -> None:
        """[FF] M07/M08/M10/M12: server-rendered member doors via `ride_back._html` (/r/{receipt},
        /ask, /ask/{token}, /n/{ride_back_token} GET & thanks POST) omit <main> landmarks, omit <h1>
        on ride-back pages, omit horizontal body padding at 320px, and render <24px native buttons."""
        # Prepare a live /r/{receipt}, /ask + /ask/{token}, and SMS ride-back /n/{token}.
        st, _h, raw = self.http.post_json(
            "/api/reports", {"content_text": f"Fictional AXTree report ({uuid.uuid4().hex[:6]})."}
        )
        self.assertEqual(st, 200, raw)
        receipt = json.loads(raw)["receipt"]

        st_a, _h, raw_a = self.http.post_form("/ask", {"words": "Fictional AXTree ask question."})
        self.assertEqual(st_a, 200)
        ask_path = re.search(r'href="(/ask/[A-Za-z0-9_-]{43})"', raw_a.decode("utf-8")).group(1)

        c_rb = _walk_card_to_work_done(
            self.conn, self.http, self.card_targets, self.tsa[0], self.tsa[1],
            channel="sms", entrance=DOOR_YES_NODE, label=DOOR_YES_LABEL, phone=self.phones["rb_yes"],
        )
        tok_rb = _approve_and_send_ride_back(
            self.conn, self.http, c_rb["card_id"], self.tsa[0], self.tsa[1]
        )

        inspected = {}
        for label, path in (
            ("receipt", f"/r/{receipt}"),
            ("ask_form", "/ask"),
            ("ask_status", ask_path),
            ("ride_back_ask", f"/n/{tok_rb}"),
        ):
            self.chrome.navigate(f"{self.server.base_url}{path}")
            ax = self.chrome.ax_tree()
            metrics = self.chrome.reflow_metrics()
            inspected[label] = {
                "landmarks": _ax_landmarks(ax),
                "h1": [txt for lvl, txt in _ax_headings(ax) if lvl == 1],
                "bodyPaddingLeft": metrics["bodyPaddingLeft"],
                "buttons": metrics["buttons"],
            }

        # Submit Yes on ride_back_ask to inspect ride_back.thanks() AXTree too.
        self.chrome.tab_to(
            "document.activeElement && document.activeElement.tagName === 'BUTTON' "
            "&& document.activeElement.textContent.trim() === 'Yes'"
        )
        self.chrome.submit_and_wait_navigation()
        ax_thanks = self.chrome.ax_tree()
        inspected["ride_back_thanks"] = {
            "landmarks": _ax_landmarks(ax_thanks),
            "h1": [txt for lvl, txt in _ax_headings(ax_thanks) if lvl == 1],
            "bodyPaddingLeft": self.chrome.reflow_metrics()["bodyPaddingLeft"],
            "buttons": self.chrome.reflow_metrics()["buttons"],
        }

        missing_main = [k for k, v in inspected.items() if "main" not in v["landmarks"]]
        missing_h1 = [k for k, v in inspected.items() if not v["h1"]]
        undersized_buttons = {
            k: [b for b in v["buttons"] if b["height"] < 24.0 or b["width"] < 24.0]
            for k, v in inspected.items()
            if any(b["height"] < 24.0 or b["width"] < 24.0 for b in v["buttons"])
        }
        self.assertTrue(
            not missing_main and not missing_h1 and not undersized_buttons,
            f"[FF][M07/M08/M10/M12] Chrome 159 AXTree & 320x568 geometry failures on server-rendered "
            f"member pages: missing_main_landmark={missing_main!r}, missing_h1={missing_h1!r}, "
            f"undersized_buttons_below_24px={undersized_buttons!r}, full={inspected!r}",
        )

    def test_m08_pg_no_browser_door_for_unanchored_should_have_been_covered_appeal(self) -> None:
        """[PG] M08 First Missing Step: no browser UI exists to file an unanchored 'I should have
        been covered' appeal (`spine.appeals` with `uncovered_claim`); `/` only contests after a
        report receipt, `/ask` creates `spine.record_requests` only, and `/appeals` is Stranded."""
        self.chrome.navigate(f"{self.server.base_url}/")
        self.chrome.wait_until("document.querySelector('textarea#content') !== null")
        home_links = self.chrome.eval_js(
            "[...document.querySelectorAll('a')].map(a => ({href: a.getAttribute('href'), "
            "text: a.textContent.trim()}))"
        )
        home_has_unanchored_form = self.chrome.eval_js(
            "Boolean(document.querySelector('#contest-why, [name=where], [name=when], [name=reporter_ref]'))"
        )

        # Filing via /ask writes spine.record_requests (shield officer), NOT spine.appeals.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.appeals WHERE tenant_id = %s", (_db_tenant(),))
            appeals_before = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", (_db_tenant(),))
            rr_before = cur.fetchone()[0]
        self.chrome.navigate(f"{self.server.base_url}/ask")
        self.chrome.tab_to("document.activeElement && document.activeElement.id === 'words'")
        self.chrome.type_text("I believe I should have been covered for the Loop Hall outage.")
        self.chrome.tab_to("document.activeElement && document.activeElement.tagName === 'BUTTON'")
        self.chrome.submit_and_wait_navigation()
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.appeals WHERE tenant_id = %s", (_db_tenant(),))
            appeals_after = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", (_db_tenant(),))
            rr_after = cur.fetchone()[0]

        candidate_routes = {}
        for path in ("/appeal", "/appeals", "/appeals/new"):
            self.chrome.navigate(f"{self.server.base_url}{path}")
            self.chrome.wait_until("document.querySelector('h1') !== null")
            candidate_routes[path] = self.chrome.eval_js("document.querySelector('h1').textContent.trim()")

        self.assertTrue(
            home_has_unanchored_form
            or appeals_after > appeals_before
            or any(h != "That page does not exist" for h in candidate_routes.values()),
            f"[PG][M08] First Missing Step: no browser form exists for unanchored 'should have been "
            f"covered' appeals: home_has_unanchored_form={home_has_unanchored_form}, "
            f"home_links={home_links!r}, /ask incremented record_requests ({rr_before}->{rr_after}) "
            f"but created 0 spine.appeals ({appeals_before}->{appeals_after}), "
            f"candidate_routes={candidate_routes!r}.",
        )

    def test_m09_pg_no_non_sso_stronger_proofing_door_and_unfilled_ask_slots(self) -> None:
        """[PG] M09 First Missing Step: /m/code and stronger-proofing endpoints are unmounted,
        member_sign_in exposes no code verification or session creation, and /ask A-1 renders
        literal unfilled template placeholders."""
        self.chrome.navigate(f"{self.server.base_url}/m/code")
        self.chrome.wait_until("document.querySelector('h1') !== null")
        m_code_h1 = self.chrome.eval_js("document.querySelector('h1').textContent.trim()")
        st_api_m, _h, _b = self.http.post_json("/api/member/code", {"endpoint": self.phones["departed"]})

        verify_exports = [
            name for name in dir(ms)
            if not name.startswith("_")
            and getattr(getattr(ms, name, None), "__module__", None) == ms.__name__
            and any(tok in name.lower() for tok in ("verify", "redeem", "session", "proof", "check_code"))
        ]

        # Exercise /ask -> shield answers proofing_needed (A-1) -> inspect rendered placeholders in Chrome 159.
        st, _h, raw_html = self.http.post_form(
            "/ask", {"words": "Departed member M09 non-SSO stronger proofing check."}
        )
        self.assertEqual(st, 200)
        ask_path = re.search(r'href="(/ask/[A-Za-z0-9_-]{43})"', raw_html.decode("utf-8")).group(1)
        short_ref = re.search(r"Reference:\s*<b>([0-9a-f]{8})</b>", raw_html.decode("utf-8")).group(1)
        self.http.sign_in(SEAT_SHIELD)
        st, _h, raw = self.http.get("/api/console/record-requests")
        req_id = next(r["request_id"] for r in json.loads(raw)["requests"] if r["reference"] == short_ref)
        self.http.post_json(
            f"/api/console/record-requests/{req_id}/answer", {"answer_class": "proofing_needed"}
        )
        self.chrome.navigate(f"{self.server.base_url}{ask_path}")
        a1_text = self.chrome.eval_js("document.body.innerText")
        unfilled_slots = re.findall(r"\{[^}]+\}", a1_text)

        self.assertTrue(
            m_code_h1 != "That page does not exist"
            and st_api_m != 404
            and bool(verify_exports)
            and not unfilled_slots,
            f"[PG][M09] First Missing Step: departed-member non-SSO stronger proofing door is unbuilt: "
            f"GET /m/code renders {m_code_h1!r}, POST /api/member/code returns HTTP {st_api_m}, "
            f"member_sign_in public verify/session exports={verify_exports!r}, "
            f"and interim /ask A-1 renders literal unfilled template placeholders={unfilled_slots!r}.",
        )

    def test_m10_pg_no_code_entry_or_uniform_proofing_failure_recovery_door(self) -> None:
        """[PG/FF] M10: no HTTP/browser code-submission/bad-code/expired-code verification door exists
        (spine.member_sign_ins.tries is never checked or incremented), and /ask A-3 (not_proved)
        renders an unfilled placeholder with no clickable /ask recovery link."""
        app_conn = _open_app_conn()
        self.addCleanup(app_conn.close)
        fake = FakeProvider(account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER)
        self.addCleanup(fake.stop)
        adapter = TwilioShapedSms(
            port=fake.port, account=wc.ACCOUNT, secret=wc.SECRET, sender=wc.SENDER,
            connect_seconds=0.5, total_seconds=1.5,
        )
        ch = hashlib.sha256(secrets.token_bytes(32)).digest()
        ms.request(app_conn, tenant_id=_db_tenant(), challenge_hash=ch, endpoint=self.phones["curr_1"])
        rep = ms.lane(
            app_conn, tenant_id=_db_tenant(), adapter=adapter,
            budget=SendBudget(ms.MEMBER_CODE_BUDGET_SECONDS, clock=_VirtualClock()),
        )
        self.assertEqual(rep, {"sent": 1}, rep)

        # Probe candidate HTTP endpoints to submit a bad code.
        bad_code_statuses = {}
        for path in ("/m/code", "/m/code/verify", "/api/member/verify", "/api/member/code/verify"):
            st, _h, _b = self.http.post_json(path, {"code": "00000000"})
            bad_code_statuses[path] = st

        # Exercise /ask -> shield answers not_proved (A-3) -> inspect recovery link & placeholders in Chrome.
        st, _h, raw_html = self.http.post_form("/ask", {"words": "M10 proofing failure recovery probe."})
        self.assertEqual(st, 200)
        ask_path = re.search(r'href="(/ask/[A-Za-z0-9_-]{43})"', raw_html.decode("utf-8")).group(1)
        short_ref = re.search(r"Reference:\s*<b>([0-9a-f]{8})</b>", raw_html.decode("utf-8")).group(1)
        self.http.sign_in(SEAT_SHIELD)
        st, _h, raw = self.http.get("/api/console/record-requests")
        req_id = next(r["request_id"] for r in json.loads(raw)["requests"] if r["reference"] == short_ref)
        self.http.post_json(
            f"/api/console/record-requests/{req_id}/answer", {"answer_class": "not_proved"}
        )
        self.chrome.navigate(f"{self.server.base_url}{ask_path}")
        a3_text = self.chrome.eval_js("document.body.innerText")
        a3_links = self.chrome.eval_js("[...document.querySelectorAll('a')].map(a => a.getAttribute('href'))")
        a3_slots = re.findall(r"\{[^}]+\}", a3_text)

        self.assertTrue(
            any(code not in (404, 405) for code in bad_code_statuses.values())
            and "/ask" in a3_links
            and not a3_slots,
            f"[PG/FF][M10] No code-verification / bad-code / expired-code HTTP door exists "
            f"(candidate POST statuses={bad_code_statuses!r}); and /ask/{{token}} A-3 (not_proved) "
            f"renders unfilled slot={a3_slots!r} and says 'You can ask again.' with ZERO recovery link "
            f"(links={a3_links!r}).",
        )

    def test_m11_pg_harm_correction_lacks_public_diff_cross_links_receipt_visibility_and_record_door(self) -> None:
        """[PG] M11: after a live harm correction + confession (respecting the privacy boundary that
        unauthenticated /n/{token} never reveals private recipient delivery history), /n/{orig} has no
        pointer to the public correction, /n/{conf} states 'What changed is not shown on this page.'
        with no contest path, /r/{receipt} shows zero correction visibility, and no authenticated member
        record door exists."""
        m11 = _create_harm_correction_and_confession(
            self.conn, self.http, self.card_targets, self.tsa[0], self.tsa[1], self.phones
        )

        # 1. Original notice page: withholds words, offers zero link to updated/corrected guidance.
        self.chrome.navigate(f"{self.server.base_url}/n/{m11['orig_okafor_token']}")
        orig_links = self.chrome.eval_js("[...document.querySelectorAll('a')].map(a => a.getAttribute('href'))")

        # 2. Confession notice page: explicitly states what changed is not shown; zero contest control.
        self.chrome.navigate(f"{self.server.base_url}/n/{m11['conf_token']}")
        conf_text = self.chrome.eval_js("document.body.innerText")
        conf_links = self.chrome.eval_js("[...document.querySelectorAll('a')].map(a => a.getAttribute('href'))")
        conf_forms = self.chrome.eval_js("document.querySelectorAll('form').length")
        lacks_what_changed = "What changed is not shown on this page." in conf_text

        # 3. Reporter's receipt page /r/{receipt}: shows zero indication of harm correction/confession.
        self.chrome.navigate(f"{self.server.base_url}/r/{m11['receipt']}")
        receipt_text = self.chrome.eval_js("document.body.innerText")
        receipt_mentions_correction = any(
            w in receipt_text.lower() for w in ("correct", "confess", "apolog", "updated notice")
        )

        # 4. Authenticated member record door absent.
        self.chrome.navigate(f"{self.server.base_url}/m/record")
        self.chrome.wait_until("document.querySelector('h1') !== null")
        record_door_h1 = self.chrome.eval_js("document.querySelector('h1').textContent.trim()")

        self.assertTrue(
            bool(orig_links)
            and (not lacks_what_changed)
            and (bool(conf_links) or conf_forms > 0)
            and receipt_mentions_correction
            and record_door_h1 != "That page does not exist",
            f"[PG][M11] Harm correction visibility & navigation gaps: /n/{{orig}} links={orig_links!r} "
            f"(no pointer to corrected guidance), /n/{{conf}} lacks_what_changed={lacks_what_changed} "
            f"with links={conf_links!r}/forms={conf_forms} (no contest path), /r/{{receipt}} "
            f"receipt_mentions_correction={receipt_mentions_correction} (zero correction visibility), "
            f"and authenticated member record door /m/record renders {record_door_h1!r}.",
        )

    def test_m12_pg_no_web_reporter_ride_back_on_receipt_door(self) -> None:
        """[PG] M12 First Missing Step (web reporters): web report at ('active', 'work_done') +
        protect_complete is refused by ride_back.askable ('not_an_sms_report', HTTP 409) and
        /r/{receipt} renders zero ride-back verification controls."""
        c_web = _walk_card_to_work_done(
            self.conn, self.http, self.card_targets, self.tsa[0], self.tsa[1],
            channel="web", entrance=DOOR_WEB_NODE, label=DOOR_WEB_LABEL,
            reporter_email="w5-rb-web@example.edu",
        )
        self.http.sign_in(SEAT_APPROVER)
        st_rb, _h, raw_rb = self.http.post_json(
            f"/api/console/cards/{c_web['card_id']}/ride-back",
            {"reason": "Attempt ride-back on web report."},
        )
        self.chrome.navigate(f"{self.server.base_url}/r/{c_web['receipt']}")
        buttons = [
            b["text"] for b in self.chrome.reflow_metrics()["buttons"]
        ]
        page_text = self.chrome.eval_js("document.body.innerText")
        has_ride_back_controls = any(b in ("Yes", "No", "I can't tell from here") for b in buttons)

        self.assertTrue(
            st_rb == 200 and has_ride_back_controls,
            f"[PG][M12] First Missing Step for web reporters: POST /api/console/cards/{{id}}/ride-back "
            f"refused web report with HTTP {st_rb} ({raw_rb.decode('utf-8', 'replace')!r}); "
            f"GET /r/{{receipt}} renders {page_text!r} with buttons={buttons!r} "
            f"(zero Yes/No/Unsure ride-back controls).",
        )

    def test_m12_ff_sms_ride_back_post_commit_interruption_and_reload_returns_raw_json_404(self) -> None:
        """[FF] M12: when a network drop interrupts POST /n/{token}/yes right after PG18 commit
        (or a member reloads the non-PRG POST confirmation page), Chrome 159 receives raw JSON 404
        `{"detail":"no such notice page"}` with ZERO HTML, ZERO 911 safety line, and ZERO confirmation
        that the answer was recorded."""
        # Case 1: Post-commit response drop via CDP Fetch (requestStage="Response").
        c_int = _walk_card_to_work_done(
            self.conn, self.http, self.card_targets, self.tsa[0], self.tsa[1],
            channel="sms", entrance=DOOR_INT_NODE, label=DOOR_INT_LABEL, phone=self.phones["rb_int"],
        )
        tok_int = _approve_and_send_ride_back(
            self.conn, self.http, c_int["card_id"], self.tsa[0], self.tsa[1]
        )
        self.chrome.navigate(f"{self.server.base_url}/n/{tok_int}")
        intercepted_status = []

        def _drop_after_commit(params: dict) -> None:
            intercepted_status.append(params.get("responseStatusCode"))
            self.chrome.send(
                "Fetch.failRequest",
                {"requestId": params["requestId"], "errorReason": "ConnectionReset"},
                session_id=self.chrome.session_id,
            )

        self.chrome.set_fetch_interception(
            [{"urlPattern": f"*/n/{tok_int}/yes", "requestStage": "Response"}],
            _drop_after_commit,
        )
        try:
            self.chrome.tab_to(
                "document.activeElement && document.activeElement.tagName === 'BUTTON' "
                "&& document.activeElement.textContent.trim() === 'Yes'"
            )
            dropped = self.chrome.submit_and_wait_navigation()
            self.assertTrue(dropped["failed"], dropped)
        finally:
            self.chrome.clear_fetch_interception()

        # Verify server DID commit Yes to PG18 before response dropped.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, answer FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s",
                (_db_tenant(), c_int["card_id"]),
            )
            committed_row = cur.fetchone()
        self.assertEqual(committed_row, ("answered", "yes"))

        # Member never saw confirmation, so they revisit /n/{tok_int} in Chrome 159.
        revisit = self.chrome.navigate(f"{self.server.base_url}/n/{tok_int}")
        revisit_status = revisit["doc"]["status"]
        revisit_ct = revisit["doc"]["headers"].get("content-type", "")
        revisit_body = self.chrome.eval_js("document.body.innerText").strip()

        # Case 2: Ordinary non-interrupted POST /n/{tok_no}/no followed by browser Reload.
        c_no = _walk_card_to_work_done(
            self.conn, self.http, self.card_targets, self.tsa[0], self.tsa[1],
            channel="sms", entrance=DOOR_NO_NODE, label=DOOR_NO_LABEL, phone=self.phones["rb_no"],
        )
        tok_no = _approve_and_send_ride_back(
            self.conn, self.http, c_no["card_id"], self.tsa[0], self.tsa[1]
        )
        self.chrome.navigate(f"{self.server.base_url}/n/{tok_no}")
        self.chrome.tab_to(
            "document.activeElement && document.activeElement.tagName === 'BUTTON' "
            "&& document.activeElement.textContent.trim() === 'No'"
        )
        sub_no = self.chrome.submit_and_wait_navigation()
        self.assertEqual(sub_no["doc"]["status"], 200)
        reloaded = self.chrome.reload()
        reload_status = reloaded["doc"]["status"]
        reload_ct = reloaded["doc"]["headers"].get("content-type", "")
        reload_body = self.chrome.eval_js("document.body.innerText").strip()

        self.assertTrue(
            revisit_status == 200
            and "text/html" in revisit_ct
            and "911" in revisit_body
            and reload_status == 200
            and "text/html" in reload_ct
            and "911" in reload_body,
            f"[FF][M12] Ride-back post-commit interruption and browser reload both dump raw JSON 404 "
            f"with zero HTML, zero 911 safety line, and zero confirmation: "
            f"post-commit drop intercepted server HTTP {intercepted_status!r} then revisit GET /n/{{tok}} "
            f"returned HTTP {revisit_status} content-type={revisit_ct!r} body={revisit_body!r}; "
            f"ordinary POST /n/{{tok}}/no followed by Page.reload() returned HTTP {reload_status} "
            f"content-type={reload_ct!r} body={reload_body!r}.",
        )


if __name__ == "__main__":
    unittest.main()
