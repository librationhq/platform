"""Receiving-side handover baseline witness for issue #1182 on commit 79aa0630.

Exercises the real PostgreSQL 18 database (runtime role ``spine_app``,
``NOSUPERUSER NOBYPASSRLS``, ``FORCE ROW LEVEL SECURITY``, and ``ENABLE ALWAYS``
triggers), live FastAPI/uvicorn serving the built ``web/dist`` operator console
SPA, real headless Google Chrome 159 over CDP, and the standalone third-party
export verifier (``verifier/verify_libration_export.py``) in a separate Python
subprocess against a self-contained local OpenSSL RFC-3161 test TSA.

Five-group receiving-side baseline matrix:
  Group 1 — Existing service routes vs. mounted operator panel
            (``Escalations.tsx`` & ``Dispatch.tsx``), separating UI limits from
            service behavior.
  Group 2 — Shift handover survival (card assignment reassignment, transfer
            away and back, on-call roster rotation, and departed-seat
            ``holder_left`` transfer).
  Group 3 — Next-shift close in Chrome 159 by non-holder ``shift-b``, stale and
            invalid refusals, and preservation of untouched control Notice 2
            for the same fictional person ``member-handover-1``.
  Group 4 — Distinguishing an unavailable result from a negative answer in both
            service routes and mounted Chrome 159, plus client-side
            ``ackDueInfo`` rendering against DB-stored ``ack_deadline``.
  Group 5 — Facts the exported record itself supports vs. does not support,
            verified in a separate ``verify_libration_export.py`` process with
            pinned ``--ca`` and ``--head``.

Fictional data only (``@example.edu`` / ``@example.com`` and NANP fictional
numbers ``+12015550171`` through ``+12015550179``); zero external network calls;
zero live sends.
"""
from __future__ import annotations

import base64
from contextlib import contextmanager
import hashlib
import http.client
import json
import os
import pathlib
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.parse
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

import httpx  # noqa: E402
import psycopg  # noqa: E402
from psycopg.types.json import Jsonb  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.console.dispatch_read import DispatchFollowUp  # noqa: E402
from packages.spine.console.escalation_read import Escalation  # noqa: E402
from packages.spine.notify import owed, restore_reach  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card,
    checkpoint_tenant,
    local_tsa_signer,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
VERIFIER = str(REPO / "verifier" / "verify_libration_export.py")

T1 = "00000000-0000-4000-8000-000000001182"
T2 = "00000000-0000-4000-8000-000000001183"
T3 = "00000000-0000-4000-8000-000000001184"

CAMPUS_TZ = "America/Los_Angeles"
PASSWORD = "handover-sandbox-pass"
APP_LOGIN = "sweep1182_app_login"
APP_PASSWORD = "sweep1182-fictional-pass"

# Domain clocks: safely in the past for mirror freshness, daytime in Pacific TZ.
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
DAYTIME_SEND_CLOCK = datetime(2026, 8, 12, 20, 0, tzinfo=timezone.utc)

# Seats on T1 (non-personal seat labels only).
SHIFT_A = "shift-a"
SHIFT_B = "shift-b"
SHIFT_OUT = "shift-out"
APPROVER = "approver-seat"
SHIELD_OFFICER = "shield-officer"
EMPTY_SEAT = "empty-seat"
CROSS_SEAT = "cross-seat"

# Fictional duty seat and spaces on T1.
DUTY_DESK = "seat-handover-desk"
POLICY_SLA = "pol-handover-sla"
SPACE_1 = "space-handover-1"
SPACE_2 = "space-handover-2"
SPACE_3 = "space-handover-3"

# Fictional members and dialable fictional numbers (+12015550171..+12015550179).
MEMBER_1 = "member-handover-1"
MEMBER_2 = "member-handover-2"
MEMBER_3 = "member-handover-3"
MEMBER_T2 = "member-empty-1"
MEMBER_T3 = "member-cross-1"

PHONE_MEMBER_1 = "+12015550171"
PHONE_MEMBER_2 = "+12015550172"
PHONE_MEMBER_3 = "+12015550173"
PAGER_PRIMARY_1 = "+12015550174"
PAGER_BACKUP_1 = "+12015550175"
PAGER_PRIMARY_2 = "+12015550176"
PAGER_BACKUP_2 = "+12015550177"
PHONE_MEMBER_T2 = "+12015550178"
PHONE_MEMBER_T3 = "+12015550179"

EXPECTED_ESCALATION_KEYS = frozenset({
    "task_id",
    "member_ref",
    "notice_id",
    "reason",
    "high_need",
    "opened_at",
    "notice_owner_ref",
    "notice_urgency",
    "notice_harm_correction",
    "notice_state",
    "holding_id",
    "held_by",
    "holder_basis",
    "held_since",
    "ack_due",
})
EXPECTED_DISPATCH_FOLLOWUP_KEYS = frozenset({
    "task_id",
    "notice_id",
    "card_id",
    "holding_id",
    "held_by",
    "held_since",
    "ack_due",
})


class _LocalFakeSmsWire:
    """Local fake SMS seam: records any attempted send and never leaves host."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[str] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append(endpoint)
        return f"SM-{str(client_ref)[:12]}"

    def lookup(self, *, client_ref: str):
        return None


class _FaultableAsgiApp:
    """Pass-through ASGI wrapper around the real FastAPI app.

    When ``escalations_fault`` is ``None`` (default for all normal operations),
    every request goes straight to the live FastAPI application unchanged.
    Group 4 enables targeted HTTP fault responses strictly on
    ``GET /api/console/escalations`` to observe how the built ``Escalations.tsx``
    bundle distinguishes unavailable and malformed responses from a true empty
    ``200 {"escalations": []}``.
    """

    def __init__(self, inner) -> None:
        self.inner = inner
        self.escalations_fault: tuple[int, bytes, str] | None = None

    async def __call__(self, scope, receive, send):
        if (
            self.escalations_fault is not None
            and scope.get("type") == "http"
            and scope.get("method") == "GET"
            and scope.get("path") == "/api/console/escalations"
        ):
            status, body, content_type = self.escalations_fault
            await send({
                "type": "http.response.start",
                "status": status,
                "headers": [
                    (b"content-type", content_type.encode("ascii")),
                    (b"content-length", str(len(body)).encode("ascii")),
                    (b"cache-control", b"no-store"),
                ],
            })
            await send({"type": "http.response.body", "body": body})
            return
        await self.inner(scope, receive, send)


class _LoopbackWebSocket:
    """Minimal RFC-6455 client over loopback TCP for Chromium CDP."""

    def __init__(self, ws_url: str, timeout: float = 20.0) -> None:
        parsed = urllib.parse.urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path + (f"?{parsed.query}" if parsed.query else "")
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self._buf = bytearray()
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self.sock.sendall(req)
        head = self._read_until(b"\r\n\r\n").decode("latin-1")
        status_line = head.splitlines()[0] if head else ""
        if " 101 " not in status_line:
            self.sock.close()
            raise RuntimeError(f"CDP websocket upgrade failed: {status_line!r}")

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("CDP websocket closed unexpectedly")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def _read_until(self, marker: bytes) -> bytes:
        while True:
            idx = self._buf.find(marker)
            if idx != -1:
                end = idx + len(marker)
                out = bytes(self._buf[:end])
                del self._buf[:end]
                return out
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("CDP websocket closed during handshake")
            self._buf.extend(chunk)

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        mask = os.urandom(4)
        length = len(payload)
        header = bytearray([0x80 | (opcode & 0x0F)])
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def send_text(self, text: str) -> None:
        self._send_frame(0x1, text.encode("utf-8"))

    def recv_text(self) -> str:
        parts: list[bytes] = []
        while True:
            b1, b2 = self._read_exact(2)
            fin = bool(b1 & 0x80)
            opcode = b1 & 0x0F
            masked = bool(b2 & 0x80)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            mask = self._read_exact(4) if masked else b""
            data = self._read_exact(length)
            if masked:
                data = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
            if opcode == 0x8:
                raise EOFError("CDP websocket received close frame")
            if opcode == 0x9:
                self._send_frame(0xA, data)
                continue
            if opcode == 0xA:
                continue
            parts.append(data)
            if fin:
                return b"".join(parts).decode("utf-8")

    def close(self) -> None:
        try:
            self._send_frame(0x8, b"")
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass


class _HeadlessChrome:
    """Headless Google Chrome 159 controller over loopback CDP."""

    def __init__(self) -> None:
        if not os.path.isfile(CHROME_BIN):
            raise RuntimeError(f"Chrome binary absent at {CHROME_BIN}")
        self.profile_dir = tempfile.mkdtemp(prefix="libration-chrome-1182-")
        self.stderr_path = os.path.join(self.profile_dir, "chrome.stderr.log")
        self._stderr_file = open(self.stderr_path, "wb")
        self.proc = subprocess.Popen(
            [
                CHROME_BIN,
                "--headless=new",
                "--disable-gpu",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-background-networking",
                "--disable-component-update",
                "--disable-sync",
                "--disable-background-timer-throttling",
                "--disable-renderer-backgrounding",
                "--remote-debugging-port=0",
                "--remote-allow-origins=*",
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost",
                f"--user-data-dir={self.profile_dir}",
                "--window-size=1280,1000",
                "about:blank",
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=self._stderr_file,
            start_new_session=True,
        )
        self._msg_id = 0
        self.ws: _LoopbackWebSocket | None = None
        try:
            self.port = self._wait_for_debug_port(timeout=20.0)
            ws_url = self._get_page_ws_url(timeout=15.0)
            self.ws = _LoopbackWebSocket(ws_url, timeout=25.0)
            self.cdp("Page.enable")
            self.cdp("Runtime.enable")
            self.cdp("Network.enable")
            self.cdp("DOM.enable")
        except BaseException:
            self.close()
            raise

    def _wait_for_debug_port(self, timeout: float) -> int:
        active_port = os.path.join(self.profile_dir, "DevToolsActivePort")
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(
                    f"Chrome exited early with code {self.proc.returncode}"
                )
            if os.path.exists(active_port):
                text = pathlib.Path(active_port).read_text(encoding="utf-8").strip()
                first = text.splitlines()[0] if text else ""
                if first.isdigit():
                    return int(first)
            if os.path.exists(self.stderr_path):
                log = pathlib.Path(self.stderr_path).read_text(
                    encoding="utf-8", errors="replace"
                )
                m = re.search(r"ws://127\.0\.0\.1:(\d+)/devtools/", log)
                if m:
                    return int(m.group(1))
            time.sleep(0.05)
        raise TimeoutError("Chrome DevTools listening port did not appear")

    def _get_page_ws_url(self, timeout: float) -> str:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            try:
                conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=3)
                conn.request("GET", "/json/list")
                resp = conn.getresponse()
                raw = resp.read().decode("utf-8")
                conn.close()
                targets = json.loads(raw)
                for t in targets:
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        return t["webSocketDebuggerUrl"]
            except Exception:
                pass
            time.sleep(0.05)
        raise TimeoutError("Chrome page target websocket URL not found")

    def cdp(self, method: str, params: dict | None = None) -> dict:
        assert self.ws is not None
        self._msg_id += 1
        req_id = self._msg_id
        payload = {"id": req_id, "method": method}
        if params is not None:
            payload["params"] = params
        self.ws.send_text(json.dumps(payload))
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            msg = json.loads(self.ws.recv_text())
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})
        raise TimeoutError(f"CDP command {method} timed out")

    def eval_js(self, expr: str):
        res = self.cdp(
            "Runtime.evaluate",
            {
                "expression": f"(async () => {{ {expr} }})()",
                "returnByValue": True,
                "awaitPromise": True,
            },
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS evaluation error: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_for(self, js_expr: str, *, timeout: float = 15.0, desc: str = ""):
        deadline = time.monotonic() + timeout
        last_val = None
        while time.monotonic() < deadline:
            last_val = self.eval_js(f"return Boolean({js_expr});")
            if last_val:
                return True
            time.sleep(0.05)
        diag = self.eval_js("return document.body ? document.body.innerText : '';")
        raise TimeoutError(
            f"Timed out waiting for {desc or js_expr}; last={last_val!r}; "
            f"body={str(diag)[:600]!r}"
        )

    def clear_cookies(self) -> None:
        self.cdp("Network.clearBrowserCookies")

    def navigate(self, url: str) -> None:
        self.cdp("Page.navigate", {"url": url})
        self.wait_for("document.readyState === 'complete'", desc=f"load {url}")

    def _center_of(self, selector: str) -> tuple[float, float]:
        pos = self.eval_js(
            f"const el = document.querySelector({json.dumps(selector)});"
            "if (!el) return null;"
            "el.scrollIntoView({block: 'center', inline: 'center'});"
            "const r = el.getBoundingClientRect();"
            "return {x: r.left + r.width / 2, y: r.top + r.height / 2, w: r.width, h: r.height};"
        )
        if not pos or pos["w"] <= 0 or pos["h"] <= 0:
            raise AssertionError(f"Element {selector!r} not visible: {pos!r}")
        return float(pos["x"]), float(pos["y"])

    def click(self, selector: str) -> None:
        x, y = self._center_of(selector)
        self.cdp("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
        self.cdp(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": x, "y": y, "button": "left", "buttons": 1, "clickCount": 1},
        )
        self.cdp(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": x, "y": y, "button": "left", "buttons": 0, "clickCount": 1},
        )

    def type_text(self, selector: str, text: str) -> None:
        self.click(selector)
        self.eval_js(
            f"const el = document.querySelector({json.dumps(selector)});"
            "if (el) { el.focus(); el.select(); }"
        )
        self.cdp("Input.insertText", {"text": text})
        val = self.eval_js(
            f"const el = document.querySelector({json.dumps(selector)}); return el ? el.value : null;"
        )
        if val != text:
            raise AssertionError(f"Typing into {selector!r} produced {val!r}, expected {text!r}")

    def hold_mouse(self, selector: str, seconds: float) -> bool:
        """Press left mouse button on ``selector``, verify ``.holding`` appears,
        keep holding for ``seconds``, then release. Returns whether ``.holding``
        was observed during the hold."""
        x, y = self._center_of(selector)
        self.cdp("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
        self.cdp(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": x, "y": y, "button": "left", "buttons": 1, "clickCount": 1},
        )
        saw_holding = False
        try:
            probe_delay = min(0.15, seconds / 2.0)
            time.sleep(probe_delay)
            saw_holding = bool(
                self.eval_js(
                    f"const el = document.querySelector({json.dumps(selector)});"
                    "return Boolean(el && el.classList.contains('holding'));"
                )
            )
            rem = max(0.0, seconds - probe_delay)
            if rem > 0:
                time.sleep(rem)
        finally:
            self.cdp(
                "Input.dispatchMouseEvent",
                {"type": "mouseReleased", "x": x, "y": y, "button": "left", "buttons": 0, "clickCount": 1},
            )
        return saw_holding

    def sign_in(self, base_url: str, handle: str, password: str, expected_seat_text: str) -> None:
        self.clear_cookies()
        self.navigate(f"{base_url}/console")
        self.wait_for("document.querySelector('#op-handle') !== null", desc="sign-in form")
        self.type_text("#op-handle", handle)
        self.type_text("#op-password", password)
        self.click('section[aria-label="Operator sign-in"] button[type="submit"]')
        self.wait_for(
            f"document.querySelector('section[aria-label=\"Operator sign-in\"]') === null "
            f"&& (document.querySelector('.mast .meta')?.textContent || '').includes({json.dumps(expected_seat_text)})",
            desc=f"signed-in masthead for {handle}",
        )

    def close(self) -> None:
        if self.ws is not None:
            try:
                self.cdp("Browser.close")
            except Exception:
                pass
            self.ws.close()
            self.ws = None
        if self.proc.poll() is None:
            try:
                os.killpg(os.getpgid(self.proc.pid), signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(os.getpgid(self.proc.pid), signal.SIGKILL)
                except ProcessLookupError:
                    pass
                self.proc.wait(timeout=5)
        try:
            self._stderr_file.close()
        except Exception:
            pass
        shutil.rmtree(self.profile_dir, ignore_errors=True)


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class _LiveConsoleServer:
    """Live uvicorn server hosting the real FastAPI app and built web/dist SPA."""

    def __init__(self, asgi_app) -> None:
        self.port = _find_free_port()
        self.base_url = f"http://127.0.0.1:{self.port}"
        config = uvicorn.Config(
            asgi_app,
            host="127.0.0.1",
            port=self.port,
            log_level="warning",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(target=self._server.run, daemon=True)
        self._thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            try:
                r = httpx.get(f"{self.base_url}/healthz", timeout=2.0)
                if r.status_code == 200:
                    return
            except Exception:
                pass
            time.sleep(0.05)
        raise RuntimeError("Live uvicorn server failed to start")

    def close(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10.0)


class TestSweep1182HandoverBaseline(unittest.TestCase):
    """5-group receiving-side baseline for #1182 on commit 79aa0630."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._env = mock.patch.dict(os.environ)
        cls._env.start()
        cls.addClassCleanup(cls._env.stop)

        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

        cls.owner_conn = psycopg.connect(
            db_util.DSN, autocommit=True, application_name="sweep1182-owner"
        )
        cls.addClassCleanup(cls.owner_conn.close)

        # Create NOSUPERUSER NOBYPASSRLS login role granted spine_app.
        with cls.owner_conn.cursor() as cur:
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_app_login)

        cls.app_dsn = (
            db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
            + "?options=-c%20role%3Dspine_app"
        )
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "sweep-1182-handover-session-secret"

        cls.app_conn = psycopg.connect(
            cls.app_dsn, autocommit=True, application_name="sweep1182-app"
        )
        cls.addClassCleanup(cls.app_conn.close)

        # Shared scenario handles populated across ordered group tests
        # (initialized BEFORE _seed_campuses_and_graph so task_t3 is preserved).
        cls.card_1: str = ""
        cls.card_2: str = ""
        cls.card_3: str = ""
        cls.notice_1: str = ""
        cls.notice_2: str = ""
        cls.notice_3: str = ""
        cls.notice_handover: str = ""
        cls.assign_1: str = ""
        cls.assign_2: str = ""
        cls.task_1: str = ""
        cls.task_2: str = ""
        cls.task_oncall: str = ""
        cls.task_handover: str = ""
        cls.task_t3: str = ""
        cls.holding_1_initial: dict = {}
        cls.holding_2_initial: dict = {}

        cls._seed_campuses_and_graph()

        # Import real FastAPI app (with mounted web/dist SPA) after env setup.
        from packages.spine.api.app import app as real_app

        cls.fault_wrapper = _FaultableAsgiApp(real_app)
        cls.server = _LiveConsoleServer(cls.fault_wrapper)
        cls.addClassCleanup(cls.server.close)

        cls.chrome = _HeadlessChrome()
        cls.addClassCleanup(cls.chrome.close)

        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-tsa-1182-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir)
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        cls.ca_pem = pathlib.Path(cls.ca_path).read_bytes()

        cls.workdir = tempfile.mkdtemp(prefix="libration-export-1182-")
        cls.addClassCleanup(shutil.rmtree, cls.workdir, True)

        cls._seed_group1_two_notices_same_person()

    @classmethod
    def _drop_app_login(cls) -> None:
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (APP_LOGIN,),
            )
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    @classmethod
    def _set_tenant(cls, conn, tenant_id: str) -> None:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))

    @classmethod
    def _seed_seat(cls, cur, tenant_id: str, handle: str, display_name: str) -> None:
        cur.execute(
            "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
            "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
            (tenant_id, handle, display_name, PASSWORD),
        )

    @classmethod
    def _seed_campuses_and_graph(cls) -> None:
        prov = Jsonb({"source_document": "handover-baseline.pdf"})
        with cls.owner_conn.cursor() as cur:
            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            ontology = cur.fetchone()[0]
            cls.ontology = ontology

            for tid, slug, name in (
                (T1, "handover-campus-1", "Handover Campus One"),
                (T2, "handover-campus-2", "Handover Empty Campus"),
                (T3, "handover-campus-3", "Handover Cross Campus"),
            ):
                cur.execute(
                    "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic, timezone) "
                    "VALUES (%s, %s, %s, true, %s)",
                    (tid, slug, name, CAMPUS_TZ),
                )

            # Seed T1 seats and roles.
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            for handle, label in (
                (SHIFT_A, "Shift Seat A"),
                (SHIFT_B, "Shift Seat B"),
                (SHIFT_OUT, "Outgoing Shift Seat"),
                (APPROVER, "Approver Seat"),
                (SHIELD_OFFICER, "Shield Officer Seat"),
            ):
                cls._seed_seat(cur, T1, handle, label)
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, %s, 'approver', NULL, 'sweep:1182'), "
                "       (%s, %s, 'shield_officer', NULL, 'sweep:1182')",
                (T1, APPROVER, T1, SHIELD_OFFICER),
            )

            # Seed T1 graph release, spaces, duty seat, and SLA policy (120 min routine).
            rel_t1 = "handover-campus-1-graph/v1"
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'sweep:1182', '2026-08-01', 'fictional handover graph')",
                (rel_t1,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{}')",
                (T1, rel_t1, ontology),
            )
            for nid, ntype, label, attrs in (
                (SPACE_1, "space", "Handover Hall One", {}),
                (SPACE_2, "space", "Handover Hall Two", {}),
                (SPACE_3, "space", "Handover Hall Three", {}),
                (DUTY_DESK, "duty_seat", "Handover Duty Desk", {}),
                (
                    POLICY_SLA,
                    "escalation_policy",
                    "Handover Policy SLA",
                    {"ack_minutes": {"routine": 120, "elevated": 60, "urgent": 30, "critical": 15}, "sla_minutes": {}},
                ),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance, attrs) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s, %s)",
                    (T1, rel_t1, ontology, nid, ntype, label, prov, Jsonb(attrs)),
                )
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) "
                "VALUES (%s, %s, %s, 'governed_by', %s, %s, 'asserted_fact', %s, '{}')",
                (T1, rel_t1, ontology, DUTY_DESK, POLICY_SLA, prov),
            )

            # Seed T1 members (opted out of routine SMS, no email).
            for member_ref, space, phone in (
                (MEMBER_1, SPACE_1, PHONE_MEMBER_1),
                (MEMBER_2, SPACE_2, PHONE_MEMBER_2),
                (MEMBER_3, SPACE_3, PHONE_MEMBER_3),
            ):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (T1, member_ref, space, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                    "source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, true)",
                    (T1, member_ref, phone, NOW - timedelta(hours=1), NOW),
                )

            # Seed T2 (empty campus for Group 4 true negative + overdue clock demo).
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cls._seed_seat(cur, T2, EMPTY_SEAT, "Empty Campus Seat")
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, %s, 'approver', NULL, 'sweep:1182')",
                (T2, EMPTY_SEAT),
            )
            rel_t2 = "handover-campus-2-graph/v1"
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'sweep:1182', '2026-08-01', 'empty campus graph')",
                (rel_t2,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{}')",
                (T2, rel_t2, ontology),
            )
            for nid, ntype, label, attrs in (
                ("space-empty-1", "space", "Empty Hall One", {}),
                ("seat-empty-desk", "duty_seat", "Empty Duty Desk", {}),
                (
                    "pol-empty-sla",
                    "escalation_policy",
                    "Empty Policy SLA",
                    {"ack_minutes": {"routine": 120, "elevated": 60, "urgent": 30, "critical": 15}, "sla_minutes": {}},
                ),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance, attrs) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s, %s)",
                    (T2, rel_t2, ontology, nid, ntype, label, prov, Jsonb(attrs)),
                )
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) "
                "VALUES (%s, %s, %s, 'governed_by', 'seat-empty-desk', 'pol-empty-sla', 'asserted_fact', %s, '{}')",
                (T2, rel_t2, ontology, prov),
            )
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-empty-1', 'residence', %s, 'sis.housing', %s, %s)",
                (T2, MEMBER_T2, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                "source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, true)",
                (T2, MEMBER_T2, PHONE_MEMBER_T2, NOW - timedelta(hours=1), NOW),
            )

            # Seed T3 (cross-tenant open task for Group 3 flat-404 probe).
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T3,))
            cls._seed_seat(cur, T3, CROSS_SEAT, "Cross Campus Seat")
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, %s, 'approver', NULL, 'sweep:1182')",
                (T3, CROSS_SEAT),
            )
            rel_t3 = "handover-campus-3-graph/v1"
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'sweep:1182', '2026-08-01', 'cross campus graph')",
                (rel_t3,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{}')",
                (T3, rel_t3, ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                "node_id, node_type, label, epistemic_class, provenance, attrs) "
                "VALUES (%s, %s, %s, 'space-cross-1', 'space', 'Cross Hall One', 'asserted_fact', %s, '{}')",
                (T3, rel_t3, ontology, prov),
            )
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'space-cross-1', 'residence', %s, 'sis.housing', %s, %s)",
                (T3, MEMBER_T3, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                "source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, true)",
                (T3, MEMBER_T3, PHONE_MEMBER_T3, NOW - timedelta(hours=1), NOW),
            )

        # Open one real task in T3 using spine_app.
        cls._set_tenant(cls.app_conn, T3)
        with cls.app_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id::text",
                (T3,),
            )
            card_t3 = cur.fetchone()[0]
        draft_t3 = assess_and_draft(
            cls.app_conn,
            tenant_id=T3,
            card_id=card_t3,
            entities=["space-cross-1"],
            owner_ref=CROSS_SEAT,
            now=NOW,
            urgency="routine",
        )
        record_approval(
            cls.app_conn,
            tenant_id=T3,
            notice_id=str(draft_t3["notice_id"]),
            approver_ref=CROSS_SEAT,
            reason="cross-tenant routine notice",
        )
        sms_t3 = _LocalFakeSmsWire()
        worker._dispatch(
            cls.app_conn,
            tenant_id=T3,
            adapter=sms_t3,
            claimant="sweep-1182-t3",
            send_clock=DAYTIME_SEND_CLOCK,
        )
        assert sms_t3.sent == [], sms_t3.sent
        opened_t3 = restore_reach.open_restore_reach_tasks(cls.app_conn, tenant_id=T3)
        assert len(opened_t3) == 1 and opened_t3[0]["opened"] is True, opened_t3
        cls.task_t3 = opened_t3[0]["task_id"]

        # Switch app_conn and owner_conn back to T1.
        cls._set_tenant(cls.owner_conn, T1)
        cls._set_tenant(cls.app_conn, T1)

    @classmethod
    @contextmanager
    def _http_client(cls, handle: str | None = None):
        with httpx.Client(base_url=cls.server.base_url, timeout=15.0) as client:
            if handle is not None:
                r = client.post(
                    "/api/console/session/login",
                    json={"handle": handle, "password": PASSWORD},
                )
                assert r.status_code == 200, (
                    f"login failed for {handle}: {r.status_code} {r.text}"
                )
            yield client

    @classmethod
    def _create_card(cls, tenant_id: str = T1) -> str:
        cls._set_tenant(cls.app_conn, tenant_id)
        with cls.app_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id::text",
                (tenant_id,),
            )
            return cur.fetchone()[0]

    @classmethod
    def _seed_group1_two_notices_same_person(cls) -> None:
        cls._set_tenant(cls.app_conn, T1)
        cls.card_1 = cls._create_card(T1)
        cls.card_2 = cls._create_card(T1)

        with cls._http_client(APPROVER) as approver_http:
            r1 = approver_http.post(
                f"/api/console/cards/{cls.card_1}/assign",
                json={"assignee_ref": SHIFT_A, "ack_minutes": 30},
            )
            assert r1.status_code == 200, r1.text
            cls.assign_1 = r1.json()["assignment_id"]

            r2 = approver_http.post(
                f"/api/console/cards/{cls.card_2}/assign",
                json={"assignee_ref": SHIFT_A, "ack_minutes": 30},
            )
            assert r2.status_code == 200, r2.text
            cls.assign_2 = r2.json()["assignment_id"]

        d1 = assess_and_draft(
            cls.app_conn,
            tenant_id=T1,
            card_id=cls.card_1,
            entities=[SPACE_1],
            owner_ref=DUTY_DESK,
            now=NOW,
            urgency="routine",
        )
        cls.notice_1 = str(d1["notice_id"])
        record_approval(
            cls.app_conn,
            tenant_id=T1,
            notice_id=cls.notice_1,
            approver_ref=APPROVER,
            reason="ordinary routine notice one for hall one",
        )

        d2 = assess_and_draft(
            cls.app_conn,
            tenant_id=T1,
            card_id=cls.card_2,
            entities=[SPACE_1],
            owner_ref=DUTY_DESK,
            now=NOW,
            urgency="routine",
        )
        cls.notice_2 = str(d2["notice_id"])
        record_approval(
            cls.app_conn,
            tenant_id=T1,
            notice_id=cls.notice_2,
            approver_ref=APPROVER,
            reason="ordinary routine notice two control for hall one",
        )

        sms_wire = _LocalFakeSmsWire()
        worker._dispatch(
            cls.app_conn,
            tenant_id=T1,
            adapter=sms_wire,
            claimant="sweep-1182-g1",
            send_clock=DAYTIME_SEND_CLOCK,
        )
        assert sms_wire.sent == [], f"Opted-out routine SMS must never send: {sms_wire.sent}"

        opened = restore_reach.open_restore_reach_tasks(cls.app_conn, tenant_id=T1)
        by_notice = {row["notice_id"]: row for row in opened}
        assert cls.notice_1 in by_notice and cls.notice_2 in by_notice, opened
        assert by_notice[cls.notice_1]["opened"] is True
        assert by_notice[cls.notice_2]["opened"] is True
        cls.task_1 = by_notice[cls.notice_1]["task_id"]
        cls.task_2 = by_notice[cls.notice_2]["task_id"]
        cls.holding_1_initial = cls._fetch_holdings(cls.task_1, T1)[0]
        cls.holding_2_initial = cls._fetch_holdings(cls.task_2, T1)[0]

    @classmethod
    def _fetch_holdings(cls, task_id: str, tenant_id: str = T1) -> list[dict]:
        cls._set_tenant(cls.app_conn, tenant_id)
        cols = (
            "holding_id",
            "holder_ref",
            "basis",
            "assigned_at",
            "ack_window_minutes",
            "window_source",
            "window_policy",
            "ack_deadline",
            "acked_at",
            "acked_by",
            "ended_at",
            "ended_reason",
            "from_holding",
        )
        with cls.app_conn.cursor() as cur:
            cur.execute(
                "SELECT holding_id::text, holder_ref, basis, assigned_at, "
                "ack_window_minutes, window_source, window_policy, ack_deadline, "
                "acked_at, acked_by, ended_at, ended_reason, from_holding::text "
                "FROM spine.last_inch_holders "
                "WHERE tenant_id = %s AND task_id = %s "
                "ORDER BY assigned_at ASC, ended_at NULLS LAST",
                (tenant_id, task_id),
            )
            return [dict(zip(cols, row)) for row in cur.fetchall()]

    def _holdings(self, task_id: str, tenant_id: str = T1) -> list[dict]:
        return self._fetch_holdings(task_id, tenant_id)

    @staticmethod
    def _find_openssl3() -> str:
        candidates = [
            shutil.which("openssl"),
            "/opt/homebrew/opt/openssl@3/bin/openssl",
            "/usr/local/opt/openssl@3/bin/openssl",
        ]
        for path in candidates:
            if not path or not os.path.isfile(path):
                continue
            r = subprocess.run(
                [path, "version"],
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
            if r.returncode == 0 and r.stdout.startswith("OpenSSL 3."):
                return path
        raise RuntimeError(
            "OpenSSL 3.x binary required by verifier/verify_libration_export.py was not found"
        )

    def _staging_count(self, tenant_id: str = T1) -> int:
        self._set_tenant(self.app_conn, tenant_id)
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s",
                (tenant_id,),
            )
            return int(cur.fetchone()[0])

    # ── GROUP 1 ──────────────────────────────────────────────────────────
    def test_01_group1_existing_routes_vs_mounted_chrome_operator_panel(self) -> None:
        # 1a. Verify runtime PG18 role, FORCE RLS, ENABLE ALWAYS triggers, and 0152 schema.
        self._set_tenant(self.app_conn, T1)
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, "
                "(SELECT rolsuper FROM pg_roles WHERE rolname = current_user), "
                "(SELECT rolbypassrls FROM pg_roles WHERE rolname = current_user)"
            )
            role_name, is_super, bypass_rls = cur.fetchone()
            self.assertEqual((role_name, is_super, bypass_rls), ("spine_app", False, False))

            # Confirm FORCE RLS on core tables.
            cur.execute(
                "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND c.relname = ANY(%s)",
                ([
                    "restore_reach_tasks",
                    "last_inch_holders",
                    "assignment_states",
                    "notices",
                    "events",
                    "event_staging",
                    "operators",
                    "operator_roles",
                    "pages",
                    "oncall_contacts",
                ],),
            )
            rls_map = {name: (rls, force) for name, rls, force in cur.fetchall()}
            self.assertEqual(len(rls_map), 10)
            for tbl, flags in rls_map.items():
                self.assertEqual(flags, (True, True), f"FORCE RLS missing on spine.{tbl}")

            # Confirm ENABLE ALWAYS triggers on 0152 / immutable chain / on-call tables.
            cur.execute(
                "SELECT tgname, tgenabled FROM pg_trigger "
                "WHERE tgname = ANY(%s) AND NOT tgisinternal",
                ([
                    "a_last_inch_holding_is_kept",
                    "a_last_inch_holding_is_kept_by_truncate",
                    "events_insert_only",
                    "checkpoints_insert_only",
                    "card_merkle_insert_only",
                    "oncall_roster_insert_only",
                    "oncall_contacts_guard",
                ],),
            )
            triggers = dict(cur.fetchall())
            self.assertEqual(len(triggers), 7, triggers)
            for tg, mode in triggers.items():
                self.assertEqual(mode, "A", f"Trigger {tg} not ENABLE ALWAYS")

            # Confirm 0091/0094/0095/0115/0120/0152 migrations applied and 0152 schema columns exist.
            cur.execute(
                "SELECT version FROM spine.schema_migrations "
                "WHERE version = ANY(%s)",
                (["0091", "0094", "0095", "0115", "0120", "0152"],),
            )
            self.assertEqual(
                {r[0] for r in cur.fetchall()},
                {"0091", "0094", "0095", "0115", "0120", "0152"},
            )

            cur.execute(
                "SELECT column_name FROM information_schema.columns "
                "WHERE table_schema = 'spine' AND table_name = 'last_inch_holders'"
            )
            holder_cols = {r[0] for r in cur.fetchall()}
            self.assertTrue(
                {"acked_at", "acked_by", "ended_at", "ended_reason", "from_holding"} <= holder_cols,
                holder_cols,
            )

            cur.execute(
                "SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint "
                "WHERE conrelid = 'spine.last_inch_holders'::regclass "
                "AND conname IN ('last_inch_end_reason_is_known', 'last_inch_ack_is_the_holders')"
            )
            con_defs = dict(cur.fetchall())
            for word in ("named", "holder_left", "taken_over", "duty_moved"):
                self.assertIn(word, con_defs["last_inch_end_reason_is_known"])
            self.assertIn("acked_by = holder_ref", con_defs["last_inch_ack_is_the_holders"])

        # Static source scan: confirm packages/spine/notify/owed.py is the ONLY
        # production writer to spine.last_inch_holders, and zero production
        # writers touch acked_at, acked_by, taken_over, or duty_moved on it.
        spine_py = [
            p for p in (REPO / "packages" / "spine").rglob("*.py")
            if "tests" not in p.parts
        ]
        writer_files = []
        holder_writers = []
        write_re = re.compile(
            r"(?:INSERT\s+INTO|UPDATE)\s+spine\.last_inch_holders",
            re.IGNORECASE,
        )
        for path in spine_py:
            src = path.read_text(encoding="utf-8")
            if write_re.search(src):
                rel = str(path.relative_to(REPO))
                writer_files.append(rel)
                for token in ("acked_at", "acked_by", "taken_over", "duty_moved"):
                    if re.search(rf"\b{token}\b", src):
                        holder_writers.append((rel, token))
        self.assertEqual(writer_files, ["packages/spine/notify/owed.py"])
        self.assertEqual(holder_writers, [], f"Unexpected production holder writers: {holder_writers}")

        # Verify initial holdings for task_1 and task_2 (same person, both held by shift-a).
        h1_rows = self._holdings(self.task_1)
        h2_rows = self._holdings(self.task_2)
        self.assertEqual(len(h1_rows), 1)
        self.assertEqual(len(h2_rows), 1)
        for h in (h1_rows[0], h2_rows[0]):
            self.assertEqual(h["holder_ref"], SHIFT_A)
            self.assertEqual(h["basis"], "card_assignee")
            self.assertEqual(h["ack_window_minutes"], 120)
            self.assertEqual(h["window_source"], "policy")
            self.assertEqual(h["window_policy"], POLICY_SLA)
            self.assertIsNone(h["acked_at"])
            self.assertIsNone(h["acked_by"])
            self.assertIsNone(h["ended_at"])
            self.assertIsNone(h["ended_reason"])

        # 1b. Service probe as shift-a and shift-b.
        self.assertEqual(set(Escalation.model_fields), EXPECTED_ESCALATION_KEYS)
        self.assertEqual(set(DispatchFollowUp.model_fields), EXPECTED_DISPATCH_FOLLOWUP_KEYS)

        for seat in (SHIFT_A, SHIFT_B):
            with self._http_client(seat) as http:
                esc_r = http.get("/api/console/escalations")
                self.assertEqual(esc_r.status_code, 200, esc_r.text)
                esc_body = esc_r.json()
                self.assertEqual(set(esc_body.keys()), {"escalations"})
                by_task = {e["task_id"]: e for e in esc_body["escalations"]}
                self.assertEqual(set(by_task.keys()), {self.task_1, self.task_2})
                for tid, expected_notice, expected_h in (
                    (self.task_1, self.notice_1, self.holding_1_initial),
                    (self.task_2, self.notice_2, self.holding_2_initial),
                ):
                    row = by_task[tid]
                    self.assertEqual(set(row.keys()), EXPECTED_ESCALATION_KEYS)
                    self.assertNotIn("acked_at", row)
                    self.assertNotIn("acked_by", row)
                    self.assertEqual(row["member_ref"], MEMBER_1)
                    self.assertEqual(row["notice_id"], expected_notice)
                    self.assertEqual(row["reason"], "endpoint_suppressed")
                    self.assertFalse(row["high_need"])
                    self.assertEqual(row["holding_id"], expected_h["holding_id"])
                    self.assertEqual(row["held_by"], SHIFT_A)
                    self.assertEqual(row["holder_basis"], "card_assignee")
                    self.assertIsNotNone(row["held_since"])
                    self.assertIsNotNone(row["ack_due"])

                disp_r = http.get("/api/console/dispatch")
                self.assertEqual(disp_r.status_code, 200, disp_r.text)
                disp_body = disp_r.json()
                self.assertEqual(set(disp_body.keys()), {"pages", "assignments", "follow_ups"})
                fu_by_task = {f["task_id"]: f for f in disp_body["follow_ups"]}
                self.assertEqual(set(fu_by_task.keys()), {self.task_1, self.task_2})
                for tid, expected_card, expected_h in (
                    (self.task_1, self.card_1, self.holding_1_initial),
                    (self.task_2, self.card_2, self.holding_2_initial),
                ):
                    f = fu_by_task[tid]
                    self.assertEqual(set(f.keys()), EXPECTED_DISPATCH_FOLLOWUP_KEYS)
                    self.assertNotIn("member_ref", f)
                    self.assertNotIn("acked_at", f)
                    self.assertNotIn("acked_by", f)
                    self.assertEqual(f["card_id"], expected_card)
                    self.assertEqual(f["holding_id"], expected_h["holding_id"])
                    self.assertEqual(f["held_by"], SHIFT_A)

                # Non-existent follow-up personal-check / accept / takeover / transfer routes -> 404.
                for method, path in (
                    ("GET", f"/api/console/escalations/{self.task_1}/ack"),
                    ("POST", f"/api/console/escalations/{self.task_1}/acknowledge"),
                    ("POST", f"/api/console/escalations/{self.task_1}/take-over"),
                    ("POST", f"/api/console/escalations/{self.task_1}/transfer"),
                ):
                    probe = http.request(method, path, json={}) if method == "POST" else http.request(method, path)
                    self.assertEqual(
                        probe.status_code,
                        404,
                        f"{method} {path} as {seat} returned {probe.status_code}: {probe.text}",
                    )

        # 1c. Real mounted Chrome 159 operator panel as shift-a, then shift-b.
        for seat, seat_label, expect_mine in (
            (SHIFT_A, "Shift Seat A", True),
            (SHIFT_B, "Shift Seat B", False),
        ):
            self.chrome.sign_in(self.server.base_url, seat, PASSWORD, seat_label)
            self.chrome.wait_for(
                'document.querySelector(\'section[aria-label="Unreached — the last inch"] .esccard\') !== null '
                '&& document.querySelector(\'section[aria-label="Dispatch — pages, assignments and follow-ups"] .esccard\') !== null',
                desc=f"Escalations and Dispatch cards for {seat}",
            )
            snap = self.chrome.eval_js(
                """
                const escSec = document.querySelector('section[aria-label="Unreached — the last inch"]');
                const escRows = [...escSec.querySelectorAll('.esc')].map((row) => ({
                  cls: row.className,
                  kick: row.querySelector('.esckick')?.textContent?.trim(),
                  who: row.querySelector('.escwho')?.textContent?.trim(),
                  whoId: row.querySelector('.escwho')?.id,
                  why: row.querySelector('.escwhy')?.textContent?.trim(),
                  holder: row.querySelector('.escholder')?.textContent?.trim(),
                  inputs: [...row.querySelectorAll('input')].map((i) => ({
                    id: i.id,
                    labelledby: i.getAttribute('aria-labelledby'),
                    describedby: i.getAttribute('aria-describedby'),
                  })),
                  buttons: [...row.querySelectorAll('button')].map((b) => ({
                    id: b.id,
                    text: b.textContent?.replace(/\\s+/g, ' ').trim(),
                    disabled: b.disabled,
                    labelledby: b.getAttribute('aria-labelledby'),
                    describedby: b.getAttribute('aria-describedby'),
                  })),
                }));

                const dispSec = document.querySelector('section[aria-label="Dispatch — pages, assignments and follow-ups"]');
                const dispCards = [...dispSec.querySelectorAll('.card.esccard')].map((card) => ({
                  heading: card.querySelector('.escwhat')?.textContent?.trim(),
                  rows: [...card.querySelectorAll('.esc')].map((row) => ({
                    kick: row.querySelector('.esckick')?.textContent?.trim(),
                    who: row.querySelector('.escwho')?.textContent?.trim(),
                    meta: row.querySelector('.escmeta')?.textContent?.trim(),
                    buttonTexts: [...row.querySelectorAll('button')].map((b) => b.textContent?.replace(/\\s+/g, ' ').trim()),
                    inputCount: row.querySelectorAll('input').length,
                  })),
                }));
                return {
                  escCountText: escSec.querySelector('.escwhat')?.textContent?.trim(),
                  escRows,
                  dispCards,
                  dispText: dispSec.textContent || '',
                };
                """
            )
            self.assertEqual(snap["escCountText"], "2 unreached · a named human is owed")
            self.assertEqual(len(snap["escRows"]), 2)
            row_by_who_id = {r["whoId"]: r for r in snap["escRows"]}
            self.assertEqual(
                set(row_by_who_id.keys()),
                {f"esc-who-{self.task_1}", f"esc-who-{self.task_2}"},
            )
            for tid in (self.task_1, self.task_2):
                r = row_by_who_id[f"esc-who-{tid}"]
                self.assertEqual(r["cls"], "esc")
                self.assertEqual(r["kick"], "unreached")
                self.assertEqual(r["who"], MEMBER_1)
                expected_prefix = (
                    f"follow-up held by you · {SHIFT_A}"
                    if expect_mine
                    else f"follow-up held by {SHIFT_A}"
                )
                self.assertTrue(
                    r["holder"].startswith(expected_prefix),
                    f"seat={seat} holder={r['holder']!r}",
                )
                self.assertIn("basis card_assignee", r["holder"])
                self.assertIn("ack due in", r["holder"])
                # Exactly one reason input and one Close hold button — zero ack/takeover/transfer controls.
                self.assertEqual(len(r["inputs"]), 1)
                self.assertEqual(r["inputs"][0]["id"], f"walk-{tid}")
                self.assertEqual(
                    r["inputs"][0]["labelledby"], f"esc-who-{tid} walk-label-{tid}"
                )
                self.assertEqual(r["inputs"][0]["describedby"], f"esc-meta-{tid}")
                self.assertEqual(len(r["buttons"]), 1)
                btn = r["buttons"][0]
                self.assertEqual(btn["id"], f"close-{tid}")
                self.assertIn("Hold to close the last inch", btn["text"])
                self.assertIn(f"closed by {seat_label}", btn["text"])
                self.assertTrue(btn["disabled"])
                self.assertEqual(btn["labelledby"], f"esc-who-{tid} close-{tid}")
                self.assertEqual(
                    btn["describedby"], f"esc-meta-{tid} weight-{tid}"
                )

            # Dispatch panel: follow-ups are read-only and never carry member_ref; Reassign is on assignments only.
            self.assertNotIn(MEMBER_1, snap["dispText"])
            cards_by_head = {c["heading"]: c for c in snap["dispCards"]}
            self.assertIn("2 follow-ups open", cards_by_head)
            fu_rows = cards_by_head["2 follow-ups open"]["rows"]
            self.assertEqual(len(fu_rows), 2)
            for fr in fu_rows:
                self.assertEqual(
                    fr["kick"],
                    "follow-up · held by you" if expect_mine else "follow-up",
                )
                self.assertIn("closed from the escalations list", fr["meta"])
                self.assertEqual(fr["buttonTexts"], [])
                self.assertEqual(fr["inputCount"], 0)

            self.assertIn("2 assigned · awaiting acknowledgment", cards_by_head)
            assign_rows = cards_by_head["2 assigned · awaiting acknowledgment"]["rows"]
            self.assertEqual(len(assign_rows), 2)
            for ar in assign_rows:
                self.assertTrue(
                    any("Hold to reassign" in t for t in ar["buttonTexts"]),
                    ar["buttonTexts"],
                )
                if expect_mine:
                    self.assertTrue(
                        any("Hold to acknowledge the assignment" in t for t in ar["buttonTexts"]),
                        ar["buttonTexts"],
                    )
                else:
                    self.assertTrue(
                        any("Hold to close on their behalf" in t for t in ar["buttonTexts"]),
                        ar["buttonTexts"],
                    )

    # ── GROUP 2a ─────────────────────────────────────────────────────────
    def test_02_group2a_card_reassignment_shift_handover_and_away_back(self) -> None:
        orig_h1 = self.holding_1_initial
        with self._http_client(APPROVER) as approver_http:
            # shift-a -> shift-b
            r = approver_http.post(
                f"/api/console/assignments/{self.assign_1}/reassign",
                json={
                    "assignee_ref": SHIFT_B,
                    "ack_minutes": 30,
                    "reason": "shift handover from shift-a to shift-b",
                },
            )
            self.assertEqual(r.status_code, 200, r.text)
            assign_b1 = r.json()["assignment_id"]
            type(self).assign_1 = assign_b1

            # Verify Dispatch API shows Card 1 now assigned to shift-b.
            disp = approver_http.get("/api/console/dispatch").json()
            c1_assigns = [a for a in disp["assignments"] if a["card_id"] == self.card_1]
            self.assertEqual(len(c1_assigns), 1)
            self.assertEqual(c1_assigns[0]["assignee_ref"], SHIFT_B)

        # Verify Dispatch.tsx in mounted Chrome reflects Card 1 assigned to shift-b,
        # while task_1 follow-up still shows shift-a!
        self.chrome.sign_in(self.server.base_url, SHIFT_B, PASSWORD, "Shift Seat B")
        self.chrome.wait_for(
            'document.querySelector(\'section[aria-label="Dispatch — pages, assignments and follow-ups"] .esccard\') !== null',
            desc="Dispatch panel after Card 1 reassignment",
        )
        disp_dom = self.chrome.eval_js(
            f"""
            const disp = document.querySelector('section[aria-label="Dispatch — pages, assignments and follow-ups"]');
            const cards = [...disp.querySelectorAll('.card.esccard')];
            const assignCard = cards.find((c) => (c.querySelector('.escwhat')?.textContent || '').includes('assigned'));
            const fuCard = cards.find((c) => (c.querySelector('.escwhat')?.textContent || '').includes('follow-up'));
            const c1Assign = [...assignCard.querySelectorAll('.esc')].find((r) => r.textContent.includes({json.dumps(self.card_1)}));
            const t1Fu = [...fuCard.querySelectorAll('.esc')].find((r) => r.textContent.includes({json.dumps(self.task_1)}));
            return {{
              assignMeta: c1Assign?.querySelector('.escmeta')?.textContent?.trim(),
              assignButtons: [...(c1Assign?.querySelectorAll('button') || [])].map((b) => b.textContent.replace(/\\s+/g, ' ').trim()),
              fuKick: t1Fu?.querySelector('.esckick')?.textContent?.trim(),
              fuMeta: t1Fu?.querySelector('.escmeta')?.textContent?.trim(),
            }};
            """
        )
        self.assertIn(f"→ {SHIFT_B}", disp_dom["assignMeta"])
        self.assertTrue(
            any("Hold to acknowledge the assignment" in b for b in disp_dom["assignButtons"]),
            disp_dom["assignButtons"],
        )
        self.assertEqual(disp_dom["fuKick"], "follow-up")
        self.assertIn(f"→ {SHIFT_A}", disp_dom["fuMeta"])

        # Run owed.hold_unheld and open_restore_reach_tasks -> task_1 stays pinned to shift-a.
        self._set_tenant(self.app_conn, T1)
        owed.hold_unheld(self.app_conn, tenant_id=T1)
        restore_reach.open_restore_reach_tasks(self.app_conn, tenant_id=T1)

        rows_after_1 = self._holdings(self.task_1)
        self.assertEqual(len(rows_after_1), 1)
        self.assertEqual(rows_after_1[0]["holding_id"], orig_h1["holding_id"])
        self.assertEqual(rows_after_1[0]["holder_ref"], SHIFT_A)
        self.assertIsNone(rows_after_1[0]["ended_at"])
        self.assertIsNone(rows_after_1[0]["ended_reason"])
        self.assertEqual(rows_after_1[0]["ack_deadline"], orig_h1["ack_deadline"])

        # Transfer away and back: shift-b -> shift-a -> shift-b.
        with self._http_client(APPROVER) as approver_http:
            for target, note in (
                (SHIFT_A, "transfer back to shift-a"),
                (SHIFT_B, "transfer again to shift-b"),
            ):
                rr = approver_http.post(
                    f"/api/console/assignments/{self.assign_1}/reassign",
                    json={"assignee_ref": target, "ack_minutes": 30, "reason": note},
                )
                self.assertEqual(rr.status_code, 200, rr.text)
                type(self).assign_1 = rr.json()["assignment_id"]
                owed.hold_unheld(self.app_conn, tenant_id=T1)

        rows_after_bounce = self._holdings(self.task_1)
        self.assertEqual(len(rows_after_bounce), 1)
        self.assertEqual(rows_after_bounce[0]["holding_id"], orig_h1["holding_id"])
        self.assertEqual(rows_after_bounce[0]["holder_ref"], SHIFT_A)
        self.assertIsNone(rows_after_bounce[0]["ended_at"])
        self.assertEqual(rows_after_bounce[0]["ack_deadline"], orig_h1["ack_deadline"])

        # Confirm zero duty_moved rows anywhere in spine.last_inch_holders.
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.last_inch_holders "
                "WHERE tenant_id = %s AND ended_reason = 'duty_moved'",
                (T1,),
            )
            self.assertEqual(cur.fetchone()[0], 0)

    # ── GROUP 2b ─────────────────────────────────────────────────────────
    def test_03_group2b_oncall_roster_rotation_retains_active_holder(self) -> None:
        with self._http_client(APPROVER) as approver_http:
            r1 = approver_http.put(
                "/api/console/oncall/roster",
                json={
                    "primary_ref": SHIFT_A,
                    "primary_endpoint": PAGER_PRIMARY_1,
                    "backup_ref": APPROVER,
                    "backup_endpoint": PAGER_BACKUP_1,
                },
            )
            self.assertEqual(r1.status_code, 200, r1.text)

        # Create unassigned Card 3 and routine Notice 3 for member-handover-2 -> held via on_call_contact by shift-a.
        type(self).card_3 = self._create_card(T1)
        d3 = assess_and_draft(
            self.app_conn,
            tenant_id=T1,
            card_id=self.card_3,
            entities=[SPACE_2],
            owner_ref=DUTY_DESK,
            now=NOW,
            urgency="routine",
        )
        type(self).notice_3 = str(d3["notice_id"])
        record_approval(
            self.app_conn,
            tenant_id=T1,
            notice_id=self.notice_3,
            approver_ref=APPROVER,
            reason="routine notice three on unassigned card for on-call test",
        )
        sms_wire = _LocalFakeSmsWire()
        worker._dispatch(
            self.app_conn,
            tenant_id=T1,
            adapter=sms_wire,
            claimant="sweep-1182-g2b",
            send_clock=DAYTIME_SEND_CLOCK,
        )
        self.assertEqual(sms_wire.sent, [])
        opened = restore_reach.open_restore_reach_tasks(
            self.app_conn, tenant_id=T1, notice_id=self.notice_3
        )
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0]["opened"])
        type(self).task_oncall = opened[0]["task_id"]

        before = self._holdings(self.task_oncall)
        self.assertEqual(len(before), 1)
        self.assertEqual(before[0]["holder_ref"], SHIFT_A)
        self.assertEqual(before[0]["basis"], "on_call_contact")

        # Rotate on-call roster primary from shift-a -> shift-b.
        with self._http_client(APPROVER) as approver_http:
            r2 = approver_http.put(
                "/api/console/oncall/roster",
                json={
                    "primary_ref": SHIFT_B,
                    "primary_endpoint": PAGER_PRIMARY_2,
                    "backup_ref": APPROVER,
                    "backup_endpoint": PAGER_BACKUP_2,
                },
            )
            self.assertEqual(r2.status_code, 200, r2.text)
            self.assertEqual(r2.json()["primary"]["seat_ref"], SHIFT_B)

        owed.hold_unheld(self.app_conn, tenant_id=T1)
        restore_reach.open_restore_reach_tasks(self.app_conn, tenant_id=T1)

        after = self._holdings(self.task_oncall)
        self.assertEqual(len(after), 1)
        self.assertEqual(after[0]["holding_id"], before[0]["holding_id"])
        self.assertEqual(after[0]["holder_ref"], SHIFT_A)
        self.assertEqual(after[0]["basis"], "on_call_contact")
        self.assertIsNone(after[0]["ended_at"])
        self.assertEqual(after[0]["ack_deadline"], before[0]["ack_deadline"])

    # ── GROUP 2c ─────────────────────────────────────────────────────────
    def test_04_group2c_departed_seat_holder_left_handover(self) -> None:
        # Put task_handover on Card 1 (reassigned to shift-out), leaving Notice 2 / task_2 untouched on shift-a.
        with self._http_client(APPROVER) as approver_http:
            rr = approver_http.post(
                f"/api/console/assignments/{self.assign_1}/reassign",
                json={
                    "assignee_ref": SHIFT_OUT,
                    "ack_minutes": 30,
                    "reason": "temporary shift coverage by outgoing seat",
                },
            )
            self.assertEqual(rr.status_code, 200, rr.text)
            type(self).assign_1 = rr.json()["assignment_id"]

        dh = assess_and_draft(
            self.app_conn,
            tenant_id=T1,
            card_id=self.card_1,
            entities=[SPACE_3],
            owner_ref=DUTY_DESK,
            now=NOW,
            urgency="routine",
        )
        type(self).notice_handover = str(dh["notice_id"])
        record_approval(
            self.app_conn,
            tenant_id=T1,
            notice_id=self.notice_handover,
            approver_ref=APPROVER,
            reason="routine notice on card one for departed-seat handover probe",
        )
        sms_wire = _LocalFakeSmsWire()
        worker._dispatch(
            self.app_conn,
            tenant_id=T1,
            adapter=sms_wire,
            claimant="sweep-1182-g2c",
            send_clock=DAYTIME_SEND_CLOCK,
        )
        self.assertEqual(sms_wire.sent, [])
        opened = restore_reach.open_restore_reach_tasks(
            self.app_conn, tenant_id=T1, notice_id=self.notice_handover
        )
        self.assertEqual(len(opened), 1)
        self.assertTrue(opened[0]["opened"])
        type(self).task_handover = opened[0]["task_id"]

        h_before = self._holdings(self.task_handover)
        self.assertEqual(len(h_before), 1)
        old_holding_id = h_before[0]["holding_id"]
        old_ack_deadline = h_before[0]["ack_deadline"]
        self.assertEqual(h_before[0]["holder_ref"], SHIFT_OUT)
        self.assertEqual(h_before[0]["basis"], "card_assignee")

        # Deactivate shift-out (active = false).
        self._set_tenant(self.owner_conn, T1)
        with self.owner_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.operators SET active = false "
                "WHERE tenant_id = %s AND handle = %s",
                (T1, SHIFT_OUT),
            )

        # (i) BEFORE owed.hold_unheld:
        #     SEAT_HOLDS immediately suppresses held_by (and holder_basis on /escalations) to None,
        #     while holding_id, held_since, and ack_due remain populated from the still-live
        #     last_inch_holders row (Dispatch.tsx 'unheld' state, not 'unwritten').
        with self._http_client(SHIFT_B) as shift_b_http:
            esc_pre = {
                e["task_id"]: e
                for e in shift_b_http.get("/api/console/escalations").json()["escalations"]
            }[self.task_handover]
            self.assertIsNone(esc_pre["held_by"])
            self.assertIsNone(esc_pre["holder_basis"])
            self.assertEqual(esc_pre["holding_id"], old_holding_id)
            self.assertIsNotNone(esc_pre["held_since"])
            self.assertIsNotNone(esc_pre["ack_due"])

            disp_pre = {
                f["task_id"]: f
                for f in shift_b_http.get("/api/console/dispatch").json()["follow_ups"]
            }[self.task_handover]
            self.assertIsNone(disp_pre["held_by"])
            self.assertEqual(disp_pre["holding_id"], old_holding_id)
            self.assertIsNotNone(disp_pre["held_since"])
            self.assertIsNotNone(disp_pre["ack_due"])

        # Mounted Chrome BEFORE owed.hold_unheld: renders "nobody holds this follow-up now".
        self.chrome.sign_in(self.server.base_url, SHIFT_B, PASSWORD, "Shift Seat B")
        self.chrome.wait_for(
            f'document.querySelector("#esc-who-{self.task_handover}") !== null',
            desc="task_handover visible in Chrome before hold_unheld",
        )
        chrome_pre = self.chrome.eval_js(
            f"""
            const escRow = document.querySelector('#esc-who-{self.task_handover}').closest('.esc');
            const dispSec = document.querySelector('section[aria-label="Dispatch — pages, assignments and follow-ups"]');
            const fuRow = [...dispSec.querySelectorAll('.esc')].find((r) => r.textContent.includes({json.dumps(self.task_handover)}));
            return {{
              escHolder: escRow.querySelector('.escholder')?.textContent?.trim(),
              dispKick: fuRow?.querySelector('.esckick')?.textContent?.trim(),
              dispMeta: fuRow?.querySelector('.escmeta')?.textContent?.trim(),
            }};
            """
        )
        self.assertIn("nobody holds this follow-up now", chrome_pre["escHolder"])
        self.assertEqual(chrome_pre["dispKick"], "follow-up · nobody holds it now")
        self.assertIn("listed here until a seat holds it", chrome_pre["dispMeta"])

        # (ii) AFTER owed.hold_unheld:
        #      Navigate Chrome off /console first so concurrent console panel reads
        #      (access.member_view) cannot race the event_staging count measurement.
        #      shift-out's row ends with ended_reason='holder_left', shift-b takes over with
        #      from_holding=old_holding_id and ack_deadline <= old_ack_deadline, AND
        #      owed.hold_unheld stages ZERO events into spine.event_staging!
        self.chrome.navigate("about:blank")
        time.sleep(0.25)
        staging_before = self._staging_count(T1)
        owed.hold_unheld(self.app_conn, tenant_id=T1)
        staging_after = self._staging_count(T1)
        self.assertEqual(
            staging_after,
            staging_before,
            "owed.hold_unheld must stage ZERO events into spine.event_staging on 79aa0630",
        )

        h_after = self._holdings(self.task_handover)
        self.assertEqual(len(h_after), 2)
        ended_row, live_row = h_after[0], h_after[1]
        self.assertEqual(ended_row["holding_id"], old_holding_id)
        self.assertEqual(ended_row["holder_ref"], SHIFT_OUT)
        self.assertIsNotNone(ended_row["ended_at"])
        self.assertEqual(ended_row["ended_reason"], "holder_left")

        self.assertNotEqual(live_row["holding_id"], old_holding_id)
        self.assertEqual(live_row["holder_ref"], SHIFT_B)
        # Card 1 assignee shift-out is inactive -> resolver falls through to on_call_contact shift-b.
        self.assertEqual(live_row["basis"], "on_call_contact")
        self.assertEqual(live_row["from_holding"], old_holding_id)
        self.assertLessEqual(live_row["ack_deadline"], old_ack_deadline)
        self.assertEqual(live_row["ack_deadline"], old_ack_deadline)
        self.assertIsNone(live_row["ended_at"])

        # Confirm Dispatch lists task_handover ONCE (never duplicated per holding) and Chrome shows shift-b.
        with self._http_client(SHIFT_B) as shift_b_http:
            fu_list = shift_b_http.get("/api/console/dispatch").json()["follow_ups"]
            matches = [f for f in fu_list if f["task_id"] == self.task_handover]
            self.assertEqual(len(matches), 1)
            self.assertEqual(matches[0]["held_by"], SHIFT_B)
            self.assertEqual(matches[0]["holding_id"], live_row["holding_id"])

        self.chrome.navigate(f"{self.server.base_url}/console")
        self.chrome.wait_for(
            f'document.querySelector("#esc-who-{self.task_handover}") !== null',
            desc="task_handover visible in Chrome after hold_unheld",
        )
        chrome_post = self.chrome.eval_js(
            f"""
            const escRow = document.querySelector('#esc-who-{self.task_handover}').closest('.esc');
            return escRow.querySelector('.escholder')?.textContent?.trim();
            """
        )
        self.assertTrue(
            chrome_post.startswith(f"follow-up held by you · {SHIFT_B}"),
            chrome_post,
        )

        # (iii) Reactivate shift-out -> shift-b retains task_handover.
        with self.owner_conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.operators SET active = true "
                "WHERE tenant_id = %s AND handle = %s",
                (T1, SHIFT_OUT),
            )
        owed.hold_unheld(self.app_conn, tenant_id=T1)
        h_reactivated = self._holdings(self.task_handover)
        self.assertEqual(len(h_reactivated), 2)
        self.assertEqual(h_reactivated[1]["holding_id"], live_row["holding_id"])
        self.assertEqual(h_reactivated[1]["holder_ref"], SHIFT_B)
        self.assertIsNone(h_reactivated[1]["ended_at"])

        # Control Notice 2 / task_2 remains completely untouched on shift-a.
        h2_now = self._holdings(self.task_2)
        self.assertEqual(len(h2_now), 1)
        self.assertEqual(h2_now[0]["holding_id"], self.holding_2_initial["holding_id"])
        self.assertEqual(h2_now[0]["holder_ref"], SHIFT_A)
        self.assertEqual(h2_now[0]["ack_deadline"], self.holding_2_initial["ack_deadline"])
        self.assertIsNone(h2_now[0]["ended_at"])

    # ── GROUP 3 ──────────────────────────────────────────────────────────
    def test_05_group3_next_shift_close_in_chrome_refusals_and_control_preservation(self) -> None:
        # Confirm task_1 is STILL held by shift-a before shift-b closes it in Chrome.
        h1_pre = self._holdings(self.task_1)
        self.assertEqual(len(h1_pre), 1)
        self.assertEqual(h1_pre[0]["holder_ref"], SHIFT_A)
        self.assertIsNone(h1_pre[0]["ended_at"])

        # Sign into real Chrome 159 as non-holder shift-b.
        self.chrome.sign_in(self.server.base_url, SHIFT_B, PASSWORD, "Shift Seat B")
        self.chrome.wait_for(
            f'document.querySelector("#close-{self.task_1}") !== null '
            f'&& document.querySelector("#close-{self.task_2}") !== null',
            desc="task_1 and task_2 visible to shift-b in Chrome",
        )

        # Verify HolderLine shows shift-a, and Close button starts disabled until reason typed.
        pre_dom = self.chrome.eval_js(
            f"""
            const row1 = document.querySelector('#esc-who-{self.task_1}').closest('.esc');
            const btn1 = document.querySelector('#close-{self.task_1}');
            return {{
              holder1: row1.querySelector('.escholder')?.textContent?.trim(),
              disabledBefore: btn1.disabled,
              btnText: btn1.textContent.replace(/\\s+/g, ' ').trim(),
            }};
            """
        )
        self.assertTrue(
            pre_dom["holder1"].startswith(f"follow-up held by {SHIFT_A}"),
            pre_dom["holder1"],
        )
        self.assertTrue(pre_dom["disabledBefore"])
        self.assertIn("closed by Shift Seat B", pre_dom["btnText"])

        close_reason = "Reached member by campus desk relay during shift-b handover"
        self.chrome.type_text(f"#walk-{self.task_1}", close_reason)
        self.chrome.wait_for(
            f'!document.querySelector("#close-{self.task_1}").disabled',
            desc="Close button enabled after entering reason",
        )

        # Short press (< 900 ms) opens .confirmstep without closing; Cancel dismisses cleanly.
        self.chrome.hold_mouse(f"#close-{self.task_1}", 0.18)
        self.chrome.wait_for(
            f'document.querySelector("#close-{self.task_1}-confirm") !== null',
            desc="two-step confirm panel after short click",
        )
        self.chrome.click(f'#esc-who-{self.task_1} ~ .escact .confirmstep button.quiet')
        self.chrome.wait_for(
            f'document.querySelector("#close-{self.task_1}-confirm") === null',
            desc="confirm panel dismissed on Cancel",
        )
        # Verify still open in DB after cancelled short press.
        self._set_tenant(self.app_conn, T1)
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT resolved_at FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (T1, self.task_1),
            )
            self.assertIsNone(cur.fetchone()[0])

        # Real >= 900 ms pointer-hold on #close-{task_1} commits POST .../resolve as shift-b!
        saw_holding = self.chrome.hold_mouse(f"#close-{self.task_1}", 1.15)
        self.assertTrue(saw_holding, "Expected .holding class during 900 ms pointer-hold")

        # Escalations.tsx automatically re-reads GET /api/console/escalations, drops task_1,
        # and keeps control task_2 visible for the exact same person member-handover-1.
        self.chrome.wait_for(
            f'document.querySelector("#esc-who-{self.task_1}") === null '
            f'&& document.querySelector("#esc-who-{self.task_2}") !== null',
            desc="task_1 dropped and control task_2 preserved in Chrome DOM",
        )
        control_dom = self.chrome.eval_js(
            f"""
            const row2 = document.querySelector('#esc-who-{self.task_2}').closest('.esc');
            return {{
              who2: row2.querySelector('.escwho')?.textContent?.trim(),
              holder2: row2.querySelector('.escholder')?.textContent?.trim(),
            }};
            """
        )
        self.assertEqual(control_dom["who2"], MEMBER_1)
        self.assertTrue(
            control_dom["holder2"].startswith(f"follow-up held by {SHIFT_A}"),
            control_dom["holder2"],
        )

        # Verify DB + event_staging after close by non-holder shift-b.
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT resolved_at, resolved_by, resolved_reason "
                "FROM spine.restore_reach_tasks WHERE tenant_id = %s AND task_id = %s",
                (T1, self.task_1),
            )
            resolved_at, resolved_by, resolved_reason = cur.fetchone()
            self.assertIsNotNone(resolved_at)
            self.assertEqual(resolved_by, SHIFT_B)
            self.assertEqual(resolved_reason, close_reason)

            # Critical baseline fact: last_inch_holders live row for task_1 STILL has ended_at IS NULL!
            h1_post = self._holdings(self.task_1)
            self.assertEqual(len(h1_post), 1)
            self.assertEqual(h1_post[0]["holding_id"], self.holding_1_initial["holding_id"])
            self.assertEqual(h1_post[0]["holder_ref"], SHIFT_A)
            self.assertIsNone(h1_post[0]["ended_at"])
            self.assertIsNone(h1_post[0]["ended_reason"])
            self.assertIsNone(h1_post[0]["acked_at"])
            self.assertIsNone(h1_post[0]["acked_by"])

            # Verify staged restore_reach.resolved payload carries ZERO holding_id/holder/held_by.
            cur.execute(
                "SELECT card_id::text, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'restore_reach.resolved' "
                "AND payload->>'task_id' = %s",
                (T1, self.task_1),
            )
            staged_rows = cur.fetchall()
            self.assertEqual(len(staged_rows), 1)
            staged_card, payload = staged_rows[0]
            self.assertEqual(staged_card, self.card_1)
            self.assertEqual(
                set(payload.keys()),
                {
                    "task_id",
                    "notice_id",
                    "member_ref",
                    "opened_reason",
                    "high_need",
                    "resolved_by",
                    "resolved_reason",
                    "_actor",
                },
            )
            self.assertNotIn("holding_id", payload)
            self.assertNotIn("holder", payload)
            self.assertNotIn("held_by", payload)
            self.assertEqual(payload["task_id"], self.task_1)
            self.assertEqual(payload["notice_id"], self.notice_1)
            self.assertEqual(payload["member_ref"], MEMBER_1)
            self.assertEqual(payload["opened_reason"], "endpoint_suppressed")
            self.assertFalse(payload["high_need"])
            self.assertEqual(payload["resolved_by"], SHIFT_B)
            self.assertEqual(payload["resolved_reason"], close_reason)
            self.assertEqual(payload["_actor"], {"type": "human", "ref": SHIFT_B})

        # Verify ALL refusal behaviors on POST /api/console/escalations/{task_id}/resolve.
        # Park Chrome on about:blank so no background panel read races staging counts.
        self.chrome.navigate("about:blank")
        time.sleep(0.25)
        staging_before_refusals = self._staging_count(T1)

        # (a) Second resolve by shift-a AND by shift-b -> HTTP 409 naming shift-b and timestamp, never member_ref.
        for seat in (SHIFT_A, SHIFT_B):
            with self._http_client(seat) as http:
                dup = http.post(
                    f"/api/console/escalations/{self.task_1}/resolve",
                    json={"reason": "duplicate attempt after close"},
                )
                self.assertEqual(dup.status_code, 409, dup.text)
                detail = dup.json()["detail"]
                self.assertIn(SHIFT_B, detail)
                self.assertIn(resolved_at.isoformat(), detail)
                self.assertNotIn(MEMBER_1, detail)

        # (b) Extra body fields (holding_id / resolver_ref) -> HTTP 422 (extra="forbid").
        with self._http_client(SHIFT_A) as http_a:
            for bad_body in (
                {"reason": "valid words", "holding_id": self.holding_1_initial["holding_id"]},
                {"reason": "valid words", "resolver_ref": SHIFT_A},
                {"reason": ""},
                {"reason": "   \t   "},
            ):
                r422 = http_a.post(
                    f"/api/console/escalations/{self.task_1}/resolve",
                    json=bad_body,
                )
                self.assertEqual(r422.status_code, 422, f"{bad_body!r} -> {r422.status_code} {r422.text}")

            # (c) Unknown UUID and cross-tenant T3 task_id -> identical flat HTTP 404.
            unknown_id = str(uuid.uuid4())
            r404_unknown = http_a.post(
                f"/api/console/escalations/{unknown_id}/resolve",
                json={"reason": "unknown task probe"},
            )
            r404_cross = http_a.post(
                f"/api/console/escalations/{self.task_t3}/resolve",
                json={"reason": "cross tenant task probe"},
            )
            self.assertEqual(r404_unknown.status_code, 404)
            self.assertEqual(r404_cross.status_code, 404)
            self.assertEqual(r404_unknown.json(), r404_cross.json())
            self.assertNotIn(MEMBER_T3, r404_cross.text)

        # (d) Unauthenticated -> flat HTTP 401.
        with self._http_client(None) as anon:
            r401 = anon.post(
                f"/api/console/escalations/{self.task_1}/resolve",
                json={"reason": "unauthenticated probe"},
            )
            self.assertEqual(r401.status_code, 401)
            self.assertNotIn(MEMBER_1, r401.text)

        # (e) Shield seat -> HTTP 403 shield_seat.
        with self._http_client(SHIELD_OFFICER) as shield_http:
            r403 = shield_http.post(
                f"/api/console/escalations/{self.task_1}/resolve",
                json={"reason": "shield seat probe"},
            )
            self.assertEqual(r403.status_code, 403)
            self.assertEqual(r403.json()["detail"]["code"], "shield_seat")

        # Zero DB/staging writes from any refusal above.
        self.assertEqual(self._staging_count(T1), staging_before_refusals)

        # Control preservation check on DB + API (/escalations and /dispatch) for Notice 2 / task_2.
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT resolved_at, resolved_by, resolved_reason "
                "FROM spine.restore_reach_tasks WHERE tenant_id = %s AND task_id = %s",
                (T1, self.task_2),
            )
            self.assertEqual(cur.fetchone(), (None, None, None))
        h2_post = self._holdings(self.task_2)
        self.assertEqual(len(h2_post), 1)
        self.assertEqual(h2_post[0]["holding_id"], self.holding_2_initial["holding_id"])
        self.assertEqual(h2_post[0]["holder_ref"], SHIFT_A)
        self.assertEqual(h2_post[0]["ack_deadline"], self.holding_2_initial["ack_deadline"])

        with self._http_client(SHIFT_B) as shift_b_http:
            esc_now = {
                e["task_id"]: e
                for e in shift_b_http.get("/api/console/escalations").json()["escalations"]
            }
            self.assertNotIn(self.task_1, esc_now)
            self.assertIn(self.task_2, esc_now)
            self.assertEqual(esc_now[self.task_2]["member_ref"], MEMBER_1)
            self.assertEqual(esc_now[self.task_2]["held_by"], SHIFT_A)
            self.assertEqual(
                esc_now[self.task_2]["holding_id"],
                self.holding_2_initial["holding_id"],
            )
            self.assertEqual(
                datetime.fromisoformat(esc_now[self.task_2]["ack_due"]),
                self.holding_2_initial["ack_deadline"],
            )

            disp_now = {
                f["task_id"]: f
                for f in shift_b_http.get("/api/console/dispatch").json()["follow_ups"]
            }
            self.assertNotIn(self.task_1, disp_now)
            self.assertIn(self.task_2, disp_now)
            self.assertEqual(disp_now[self.task_2]["held_by"], SHIFT_A)
            self.assertEqual(
                disp_now[self.task_2]["holding_id"],
                self.holding_2_initial["holding_id"],
            )
            self.assertEqual(
                datetime.fromisoformat(disp_now[self.task_2]["ack_due"]),
                self.holding_2_initial["ack_deadline"],
            )

    # ── GROUP 4 ──────────────────────────────────────────────────────────
    def test_06_group4_unavailable_vs_negative_service_chrome_and_ack_clock(self) -> None:
        # 4a. Service layer distinctions on T1: 401, 403, 404 (unavailable capability).
        with self._http_client(None) as anon:
            r401 = anon.get("/api/console/escalations")
            self.assertEqual(r401.status_code, 401)

        with self._http_client(SHIELD_OFFICER) as shield_http:
            r403 = shield_http.get("/api/console/escalations")
            self.assertEqual(r403.status_code, 403)
            self.assertEqual(r403.json()["detail"]["code"], "shield_seat")

        with self._http_client(SHIFT_B) as shift_b_http:
            r404 = shift_b_http.get(f"/api/console/escalations/{self.task_2}/ack")
            self.assertEqual(r404.status_code, 404)

        # 4b. Mounted Chrome on T1 — cold signed-out load (no cookie -> /whoami 401 -> SignIn, 0 .esccalm).
        self.chrome.clear_cookies()
        self.chrome.navigate(f"{self.server.base_url}/console")
        self.chrome.wait_for(
            'document.querySelector(\'section[aria-label="Operator sign-in"]\') !== null',
            desc="signed-out SignIn card",
        )
        cold_out = self.chrome.eval_js(
            """
            return {
              masthead: document.querySelector('.mast .meta')?.textContent?.trim(),
              calmCount: document.querySelectorAll('.esccalm').length,
              refusedCount: document.querySelectorAll('.escrefused').length,
              escSectionCount: document.querySelectorAll('section[aria-label="Unreached — the last inch"]').length,
            };
            """
        )
        self.assertEqual(cold_out["masthead"], "no operator signed in")
        self.assertEqual(cold_out["calmCount"], 0)
        self.assertEqual(cold_out["escSectionCount"], 0)

        # 4c. Mounted Chrome on T1 — live shield-officer seat -> real HTTP 403 from backend -> .escrefused.
        self.chrome.sign_in(
            self.server.base_url, SHIELD_OFFICER, PASSWORD, "Shield Officer Seat"
        )
        self.chrome.wait_for(
            'document.querySelector(\'section[aria-label="Unreached — the last inch"] .escrefused\') !== null',
            desc="shield-officer .escrefused in Chrome",
        )
        shield_dom = self.chrome.eval_js(
            """
            const sec = document.querySelector('section[aria-label="Unreached — the last inch"]');
            return {
              refused: sec.querySelector('.escrefused')?.textContent?.trim(),
              calmCount: sec.querySelectorAll('.esccalm').length,
            };
            """
        )
        self.assertEqual(shield_dom["calmCount"], 0)
        self.assertIn("the last inch could not be read from this seat", shield_dom["refused"])
        self.assertIn("the read failed (403)", shield_dom["refused"])

        # 4d. Mounted Chrome on T1 — real HTTP 401, 503, and malformed 200 ({} and bad row)
        #     on GET /api/console/escalations while signed in as shift-b.
        self.chrome.sign_in(self.server.base_url, SHIFT_B, PASSWORD, "Shift Seat B")
        self.chrome.wait_for(
            'document.querySelector(\'section[aria-label="Unreached — the last inch"] .esccard\') !== null',
            desc="shift-b normal escalations card before fault probes",
        )
        bad_row_payload = json.dumps({
            "escalations": [{
                "task_id": self.task_2,
                "member_ref": MEMBER_1,
                "notice_id": self.notice_2,
                "reason": "endpoint_suppressed",
                "high_need": False,
                "opened_at": NOW.isoformat(),
                "notice_owner_ref": DUTY_DESK,
                "notice_urgency": "routine",
                "notice_harm_correction": False,
                "notice_state": "dispatching",
                # Partial holding keys (missing held_by/holder_basis/held_since/ack_due) -> validEscalation false.
                "holding_id": self.holding_2_initial["holding_id"],
            }]
        }).encode("utf-8")

        fault_cases = [
            (
                "http_401",
                (401, json.dumps({"detail": "unwitnessed"}).encode("utf-8"), "application/json"),
                "no operator is signed in",
            ),
            (
                "http_503",
                (503, json.dumps({"detail": "escalation store unavailable"}).encode("utf-8"), "application/json"),
                "escalation store unavailable",
            ),
            (
                "malformed_200_empty_obj",
                (200, b"{}", "application/json"),
                "the read answered with no record",
            ),
            (
                "malformed_200_bad_row",
                (200, bad_row_payload, "application/json"),
                "the read answered with no record",
            ),
        ]
        try:
            for label, spec, expected_fragment in fault_cases:
                with self.subTest(fault=label):
                    self.fault_wrapper.escalations_fault = spec
                    self.chrome.navigate(f"{self.server.base_url}/console")
                    self.chrome.wait_for(
                        'document.querySelector(\'section[aria-label="Unreached — the last inch"] .escrefused\') !== null',
                        desc=f".escrefused for {label}",
                    )
                    res = self.chrome.eval_js(
                        """
                        const sec = document.querySelector('section[aria-label="Unreached — the last inch"]');
                        return {
                          refused: sec.querySelector('.escrefused')?.textContent?.trim(),
                          calmCount: sec.querySelectorAll('.esccalm').length,
                          cardCount: sec.querySelectorAll('.esccard').length,
                        };
                        """
                    )
                    self.assertEqual(res["calmCount"], 0, f"{label} falsely rendered .esccalm")
                    self.assertEqual(res["cardCount"], 0, f"{label} falsely rendered .esccard")
                    self.assertIn(
                        "the last inch could not be read from this seat",
                        res["refused"],
                    )
                    self.assertIn(expected_fragment, res["refused"])
        finally:
            self.fault_wrapper.escalations_fault = None

        # 4e. True negative 200 {"escalations": []} on isolated empty tenant T2 (service + Chrome)
        #     + real DB-stored overdue ack_deadline vs client-side ackDueInfo rendering.
        prev_tenant = os.environ["SPINE_TENANT_ID"]
        try:
            os.environ["SPINE_TENANT_ID"] = T2
            with self._http_client(EMPTY_SEAT) as empty_http:
                r200_empty = empty_http.get("/api/console/escalations")
                self.assertEqual(r200_empty.status_code, 200)
                self.assertEqual(r200_empty.json(), {"escalations": []})

            self.chrome.sign_in(
                self.server.base_url, EMPTY_SEAT, PASSWORD, "Empty Campus Seat"
            )
            self.chrome.wait_for(
                'document.querySelector(\'section[aria-label="Unreached — the last inch"] .esccalm\') !== null',
                desc="true negative .esccalm on empty tenant T2",
            )
            calm_dom = self.chrome.eval_js(
                """
                const sec = document.querySelector('section[aria-label="Unreached — the last inch"]');
                return {
                  calm: sec.querySelector('.esccalm')?.textContent?.trim(),
                  refusedCount: sec.querySelectorAll('.escrefused').length,
                };
                """
            )
            self.assertEqual(calm_dom["refusedCount"], 0)
            self.assertTrue(calm_dom["calm"].startswith("No one is unreached"), calm_dom["calm"])

            # Step DB clock back 3h on T2 so a real 120m-window task has ack_deadline 1h in the past,
            # then immediately reset DB clock and verify Chrome renders "ack overdue by 1h" without .high.
            db_util.step_clock(-3 * 3600, self.owner_conn, self.app_conn)
            try:
                card_t2 = self._create_card(T2)
                self._set_tenant(self.app_conn, T2)
                d_t2 = assess_and_draft(
                    self.app_conn,
                    tenant_id=T2,
                    card_id=card_t2,
                    entities=["space-empty-1"],
                    owner_ref="seat-empty-desk",
                    now=NOW,
                    urgency="routine",
                )
                n_t2 = str(d_t2["notice_id"])
                record_approval(
                    self.app_conn,
                    tenant_id=T2,
                    notice_id=n_t2,
                    approver_ref=EMPTY_SEAT,
                    reason="overdue ack clock witness on empty campus",
                )
                sms_t2 = _LocalFakeSmsWire()
                worker._dispatch(
                    self.app_conn,
                    tenant_id=T2,
                    adapter=sms_t2,
                    claimant="sweep-1182-t2",
                    send_clock=DAYTIME_SEND_CLOCK,
                )
                self.assertEqual(sms_t2.sent, [])
                opened_t2 = restore_reach.open_restore_reach_tasks(self.app_conn, tenant_id=T2)
                self.assertEqual(len(opened_t2), 1)
                task_overdue = opened_t2[0]["task_id"]
            finally:
                db_util.reset_clock(self.owner_conn, self.app_conn)

            h_overdue = self._holdings(task_overdue, tenant_id=T2)
            self.assertEqual(len(h_overdue), 1)
            self.assertLess(h_overdue[0]["ack_deadline"], datetime.now(timezone.utc))

            self.chrome.navigate(f"{self.server.base_url}/console")
            self.chrome.wait_for(
                f'document.querySelector("#esc-who-{task_overdue}") !== null',
                desc="overdue task visible in Chrome on T2",
            )
            overdue_dom = self.chrome.eval_js(
                f"""
                const row = document.querySelector('#esc-who-{task_overdue}').closest('.esc');
                return {{
                  cls: row.className,
                  holder: row.querySelector('.escholder')?.textContent?.trim(),
                }};
                """
            )
            self.assertEqual(overdue_dom["cls"], "esc")
            self.assertIn("ack overdue by", overdue_dom["holder"])
        finally:
            os.environ["SPINE_TENANT_ID"] = prev_tenant
            self._set_tenant(self.owner_conn, T1)
            self._set_tenant(self.app_conn, T1)

    # ── GROUP 5 ──────────────────────────────────────────────────────────
    def test_07_group5_exported_record_facts_and_separate_process_verifier(self) -> None:
        self._set_tenant(self.app_conn, T1)

        # Fold all staged events on T1 under spine_app and verify zero quarantined.
        folded = fold_staging(self.app_conn, tenant_id=T1)
        self.assertGreater(folded["sealed"], 0, folded)
        self.assertEqual(folded["quarantined"], 0, folded)

        # Anchor every card with folded events on T1 + tenant chain checkpoint via local OpenSSL TSA.
        signer = local_tsa_signer(self.tsa_dir)
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT DISTINCT card_id::text FROM spine.events "
                "WHERE tenant_id = %s AND card_id IS NOT NULL ORDER BY 1",
                (T1,),
            )
            all_cards = [row[0] for row in cur.fetchall()]
        self.assertTrue({self.card_1, self.card_2, self.card_3} <= set(all_cards), all_cards)

        for cid in all_cards:
            cp_id = checkpoint_card(
                self.app_conn,
                tenant_id=T1,
                card_id=cid,
                sign=signer,
                trusted_ca_pem=self.ca_pem,
            )
            self.assertIsNotNone(cp_id)

        tenant_cp = checkpoint_tenant(
            self.app_conn,
            tenant_id=T1,
            sign=signer,
            trusted_ca_pem=self.ca_pem,
        )
        self.assertIsNotNone(tenant_cp)

        # Read pinned chain head (seq, row_hash) out of band from spine.events.
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT seq, row_hash FROM spine.events "
                "WHERE tenant_id = %s ORDER BY seq DESC LIMIT 1",
                (T1,),
            )
            head_seq, head_hash = cur.fetchone()
        head_arg = f"{head_seq}:{bytes(head_hash).hex()}"

        # Fetch real export bundles via signed GET /api/console/cards/{card_id}/export
        # (note: export stages access.export_generated into event_staging without mutating spine.events).
        with self._http_client(SHIFT_B) as shift_b_http:
            exp1_r = shift_b_http.get(f"/api/console/cards/{self.card_1}/export")
            self.assertEqual(exp1_r.status_code, 200, exp1_r.text)
            bundle_1 = exp1_r.json()

            exp2_r = shift_b_http.get(f"/api/console/cards/{self.card_2}/export")
            self.assertEqual(exp2_r.status_code, 200, exp2_r.text)
            bundle_2 = exp2_r.json()

            # Also inspect /cards/{card_1}/notices for claims_read = False honesty check.
            notices_r = shift_b_http.get(f"/api/console/cards/{self.card_1}/notices")
            self.assertEqual(notices_r.status_code, 200, notices_r.text)
            card1_notices = notices_r.json()["notices"]

        path_1 = os.path.join(self.workdir, "card_1_export.json")
        path_2 = os.path.join(self.workdir, "card_2_export.json")
        pathlib.Path(path_1).write_text(json.dumps(bundle_1), encoding="utf-8")
        pathlib.Path(path_2).write_text(json.dumps(bundle_2), encoding="utf-8")

        # Run standalone verifier/verify_libration_export.py in a SEPARATE Python subprocess.
        openssl_bin = self._find_openssl3()
        for label, bpath in (("card_1", path_1), ("card_2", path_2)):
            cmd = [
                sys.executable,
                VERIFIER,
                bpath,
                "--ca",
                self.ca_path,
                "--head",
                head_arg,
                "--openssl",
                openssl_bin,
            ]
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
            self.assertEqual(
                proc.returncode,
                0,
                f"{label} export failed verification: rc={proc.returncode}\n"
                f"stdout={proc.stdout}\nstderr={proc.stderr}",
            )
            first_line = proc.stdout.splitlines()[0] if proc.stdout else ""
            self.assertTrue(first_line.startswith("GREEN"), proc.stdout)
            self.assertIn("head pinned and reached", proc.stdout)
            self.assertIn(f"anchored: card {self.card_1}", proc.stdout)
            self.assertIn(f"anchored: card {self.card_2}", proc.stdout)
            self.assertIn("anchored: tenant chain", proc.stdout)

        # Audit verified events[] in Card 1 bundle.
        all_events = bundle_1["events"]
        c1_events = [e for e in all_events if e["card_id"] == self.card_1]
        c1_literals = [e["literal"] for e in c1_events]
        self.assertIn("assign.assigned", c1_literals)
        self.assertIn("assign.reassigned", c1_literals)
        self.assertIn("restore_reach.opened", c1_literals)
        self.assertIn("restore_reach.resolved", c1_literals)

        # Exact live keys of restore_reach.opened for task_1 on 79aa0630.
        opened_t1 = [
            e for e in c1_events
            if e["literal"] == "restore_reach.opened"
            and e["payload"].get("task_id") == self.task_1
        ]
        self.assertEqual(len(opened_t1), 1)
        self.assertEqual(opened_t1[0]["actor_type"], "system_job")
        self.assertEqual(opened_t1[0]["actor_ref"], "notify.restore_reach")
        self.assertEqual(
            set(opened_t1[0]["payload"].keys()),
            {
                "task_id",
                "notice_id",
                "member_ref",
                "reason",
                "high_need",
                "holder",
                "basis",
                "ack_window_minutes",
                "ack_deadline",
            },
        )
        self.assertNotIn("holding_id", opened_t1[0]["payload"])
        self.assertEqual(opened_t1[0]["payload"]["holder"], SHIFT_A)
        self.assertEqual(opened_t1[0]["payload"]["basis"], "card_assignee")
        self.assertEqual(opened_t1[0]["payload"]["ack_window_minutes"], 120)

        # Exact live keys of restore_reach.resolved for task_1 on 79aa0630.
        resolved_t1 = [
            e for e in c1_events
            if e["literal"] == "restore_reach.resolved"
            and e["payload"].get("task_id") == self.task_1
        ]
        self.assertEqual(len(resolved_t1), 1)
        self.assertEqual(resolved_t1[0]["actor_type"], "human")
        self.assertEqual(resolved_t1[0]["actor_ref"], SHIFT_B)
        self.assertEqual(
            set(resolved_t1[0]["payload"].keys()),
            {
                "task_id",
                "notice_id",
                "member_ref",
                "opened_reason",
                "high_need",
                "resolved_by",
                "resolved_reason",
            },
        )
        # Facts NOT supported by Card 1's verified export on 79aa0630:
        # (i) restore_reach.resolved carries ZERO holding_id and ZERO holder/held_by.
        self.assertNotIn("holding_id", resolved_t1[0]["payload"])
        self.assertNotIn("holder", resolved_t1[0]["payload"])
        self.assertNotIn("held_by", resolved_t1[0]["payload"])

        # (ii) ZERO last_inch_holders shift-handover / holder_left transfer history in events[].
        #      Notice task_handover's restore_reach.opened still names initial holder shift-out,
        #      while its holder_left transfer to shift-b left ZERO events anywhere in the chain!
        opened_th = [
            e for e in c1_events
            if e["literal"] == "restore_reach.opened"
            and e["payload"].get("task_id") == self.task_handover
        ]
        self.assertEqual(len(opened_th), 1)
        self.assertEqual(opened_th[0]["payload"]["holder"], SHIFT_OUT)
        all_events_blob = json.dumps(all_events)
        self.assertNotIn("holder_left", all_events_blob)
        self.assertNotIn("from_holding", all_events_blob)
        self.assertNotIn("duty_moved", all_events_blob)
        self.assertNotIn("taken_over", all_events_blob)

        # (iii) ZERO personal follow-up acceptance record in events[].
        self.assertNotIn("acked_at", all_events_blob)
        self.assertNotIn("acked_by", all_events_blob)
        self.assertFalse(
            any(e["literal"].startswith("restore_reach.") and e["literal"] not in (
                "restore_reach.opened", "restore_reach.resolved"
            ) for e in all_events)
        )

        # (iv) ZERO proof a real person was reached or read the notice (claims_read = False).
        self.assertNotIn("confirmed_read", all_events_blob)
        self.assertFalse(any(e["literal"] == "delivery.page_fetched" for e in c1_events))
        n1_view = next(n for n in card1_notices if n["notice_id"] == self.notice_1)
        self.assertEqual(len(n1_view["deliveries"]), 1)
        self.assertEqual(n1_view["deliveries"][0]["state"], "endpoint_suppressed")
        self.assertEqual(n1_view["deliveries"][0]["honesty"], "did_not_go")
        self.assertIs(n1_view["deliveries"][0]["claims_read"], False)

        # Control export (Card 2): carries restore_reach.opened for member-handover-1 and ZERO resolved.
        c2_events = [e for e in bundle_2["events"] if e["card_id"] == self.card_2]
        c2_opened = [e for e in c2_events if e["literal"] == "restore_reach.opened"]
        c2_resolved = [e for e in c2_events if e["literal"] == "restore_reach.resolved"]
        self.assertEqual(len(c2_opened), 1)
        self.assertEqual(c2_opened[0]["payload"]["task_id"], self.task_2)
        self.assertEqual(c2_opened[0]["payload"]["member_ref"], MEMBER_1)
        self.assertEqual(c2_opened[0]["payload"]["holder"], SHIFT_A)
        self.assertEqual(c2_opened[0]["payload"]["basis"], "card_assignee")
        self.assertEqual(c2_resolved, [])


if __name__ == "__main__":
    unittest.main()
