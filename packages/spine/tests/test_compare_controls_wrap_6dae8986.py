"""Private design comparison witness on main@6dae8986: "can the operator read the entire duty?"

Standalone read-only 3-arm CSS comparison in real headless Chrome 159 via CDP
against a real loopback uvicorn + FastAPI + PG18 instance serving a real Vite
production build (built into a temporary directory outside the tracked tree):

  1. `baseline`          -- unmodified `main@6dae8986` (`console-tokens.css` + `console-shell.css`)
  2. `first_rule_only`   -- `.console .room { overflow-wrap: anywhere; }` ONLY (line 2 of PR #3674 `controls.css`)
  3. `full_controls_css` -- entire verbatim 123-line PR #3674 `controls.css` (at `a556bb4f`, SHA-256 verified)

Measured on both `Escalations` and `Dispatch` at narrow `320x568` (default and
WCAG 1.4.12 text-spacing override) plus `1280x800` sanity check, covering:
  - Short-ref baseline control (high-need short ref + ordinary short ref, fresh unanswered page)
  - 64-char permitted unbroken `member_ref` matching `^[!-~]{1,64}$`
    (`db/migrations/0050_the_memberships_mirror.sql:103`, `0054:49`, `0151:125`)
    + real unanswered `restore_reach_high_need` page on `r-okafor` in `phase='manual_required'`
  - Real CDP keyboard navigation (`Tab` / `Shift+Tab`, `Enter` to open `.confirmstep`,
    `Escape` to dismiss; ZERO `.click()`, ZERO Space hold, ZERO Confirm activation)
  - One explicitly labeled private DOM-only wide-control stress probe (removed
    immediately after measuring; zero product edits, zero POSTs)

Zero functional activation: asserts `spine.pages.acked_at IS NULL`,
`spine.restore_reach_tasks.resolved_at IS NULL`,
`spine.last_inch_holders.acked_at IS NULL`, `0` rows in `spine.ai_runs`, `0`
mutating console HTTP requests during every measurement/keyboard phase, and `0`
external network requests (`--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1`).

Fictional disconnected synthetic fixtures only (`@example.edu`, dialable NANP
`201-555-01xx` numbers). Zero mocks.
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import pathlib
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from urllib.parse import urlsplit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import page_delivery, paging, worker  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendRefused  # noqa: E402
from packages.spine.notify.twilio_shape import (  # noqa: E402
    TwilioShapedSms,
    is_dialable_fictional_number,
)
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
TENANT_ID = db_util.TENANT  # Meridian Ridge synthetic campus (0001 seed)
CAMPUS_TZ = "America/Los_Angeles"
BASE_NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
SANDBOX_PW = "meridian-sandbox"  # 0092 seeded sandbox password
APPROVER_SEAT = "dean-rivera"
ONCALL_PRIMARY = "r-okafor"
DUTY_SEAT = "seat-access-coordinator"

# Dialable fictional NANP 555-01xx numbers only (no separators, geographic area codes).
FAKE_SMS_ACCOUNT = "loopback-compare-account"
FAKE_SMS_SECRET = "loopback-compare-placeholder-not-a-key"
FAKE_SMS_SENDER = "+12025550100"
PAGER_PRIMARY_PHONE = "+12015550181"
MEMBER_HN_FAIL_PHONE = "+12015550171"
MEMBER_ORD_FAIL_PHONE = "+12015550172"

# Fictional disconnected member references matching `^[!-~]{1,64}$`.
SHORT_HN_REF = "hn-resident-ref-short"
SHORT_ORD_REF = "ord-resident-ref-short"
LONG_64_HN_REF = "hn-unbroken-resident-ref-0123456789abcdefghijklmnopqrstuvwxyz012"
MEMBER_HN_EMAIL = "hn-resident-compare@example.edu"

# Verbatim 123-line PR #3674 `controls.css` at `a556bb4f0f84b85995a2177017e9da8fccfcb195`.
EXPECTED_CONTROLS_CSS_SHA256 = (
    "bb7d9ecd881e2b083abe6747ce2c35273925a1ad79919fddb4fd65e9e45fdd50"
)
CONTROLS_CSS = (
    "/* Preserve the two tracks and the 920px collapse. Let long references wrap. */\n"
    ".console .room { overflow-wrap: anywhere; }\n"
    ".console .kv { column-gap: 10px; flex-wrap: wrap; }\n"
    "\n"
    "/* DESIGN §§2.2–2.4 and 3.2. Native record and appeal choices. */\n"
    '.console [aria-label="Record requests"] label {\n'
    "  font-size: var(--fs-meta);\n"
    "  color: var(--ink-muted);\n"
    "}\n"
    '.console [aria-label="Record requests"] select,\n'
    '.console select[id^="appeal-outcome-"] {\n'
    "  display: block;\n"
    "  width: 100%;\n"
    "  max-width: 340px;\n"
    "  min-height: 44px;\n"
    "  margin-top: 6px;\n"
    "  padding: 4px 10px;\n"
    "  font: var(--fs-note) / 1.5 var(--ui);\n"
    "  color: var(--ink);\n"
    "  background-color: var(--sunk);\n"
    "  border: 1px solid var(--ink-muted);\n"
    "  border-radius: var(--r-sm);\n"
    "  text-overflow: ellipsis;\n"
    "}\n"
    "\n"
    "@supports (field-sizing: content) {\n"
    '  .console [aria-label="Record requests"] select,\n'
    '  .console select[id^="appeal-outcome-"],\n'
    "  .console select.reasonin {\n"
    "    field-sizing: content;\n"
    "    white-space: normal;\n"
    "    overflow-wrap: anywhere;\n"
    "  }\n"
    "}\n"
    "\n"
    "/* §2.4. An empty entry field must remain identifiable before focus. */\n"
    ".console .reasonin,\n"
    ".console .signin input,\n"
    ".console .ledger-cutoff input {\n"
    "  border-color: var(--ink-muted);\n"
    "}\n"
    "\n"
    "/* Keep both controls clear of the §7.5 ring, in either arrangement. */\n"
    ".console .confirmstep {\n"
    "  display: grid;\n"
    "  grid-template-columns: repeat(auto-fit, minmax(min(100%, 12em), max-content));\n"
    "  justify-content: start;\n"
    "  justify-items: start;\n"
    "  align-items: center;\n"
    "  gap: 12px;\n"
    "  width: 100%;\n"
    "  padding: 10px 14px;\n"
    "  border-radius: var(--r-md);\n"
    "}\n"
    ".console .confirmstep > small,\n"
    ".console .confirmstep > .wnote {\n"
    "  grid-column: 1 / -1;\n"
    "}\n"
    "/* §5.2 caps consequences even within the serious-event panel. */\n"
    ".console .sebox .actrow > .wnote {\n"
    "  max-width: 240px;\n"
    "}\n"
    ".console .confirmstep > button {\n"
    "  margin: 0;\n"
    "  max-width: 100%;\n"
    "  min-height: 44px;\n"
    "}\n"
    "\n"
    "/* Use the same caption across confirmations, outside the filled button. */\n"
    '.console [aria-label="Record requests"] .confirmstep small,\n'
    ".console .sebox > .seform .confirmstep > small,\n"
    '.console [aria-label="Open appeals"] .confirmstep > small {\n'
    "  font: 500 var(--fs-meta) / 1.6 var(--ui);\n"
    "  color: var(--ink-soft);\n"
    "}\n"
    "\n"
    "/* Match the existing §5.1 act and lateral move in the other confirmations. */\n"
    '.console [aria-label="Record requests"] .confirmstep button {\n'
    "  border-radius: var(--r-md);\n"
    "}\n"
    '.console [aria-label="Record requests"] .confirmstep button:first-of-type {\n'
    "  background: var(--acc);\n"
    "  color: var(--on-acc);\n"
    "  border: none;\n"
    "  font: 600 var(--fs-entry) / 1.2 var(--ui);\n"
    "  padding: 13px 22px;\n"
    "  box-shadow: inset 0 1px 0 var(--acc-hi), var(--sh1);\n"
    "}\n"
    '.console [aria-label="Record requests"] .confirmstep button:last-of-type {\n'
    "  background: none;\n"
    "  color: var(--ink-soft);\n"
    "  border: 1px solid var(--hair-strong);\n"
    "  font: 500 var(--fs-meta) / 1.2 var(--ui);\n"
    "  padding: 10px 14px;\n"
    "}\n"
    "\n"
    "/* DESIGN §8, L223 and L227. Keep the same mobile sign and refusal weight. */\n"
    "@media (max-width: 480px) {\n"
    "  .console .confirmstep { padding: 6px; }\n"
    "  .console .esccard, .console .casenote { padding: 14px 15px; }\n"
    "  .console .esccard .signhold, .console .casenote .signhold { margin-top: 12px; }\n"
    "  .console .esccard .fill, .console .casenote .fill,\n"
    '  .console [aria-label="Record requests"] .confirmstep button:first-of-type {\n'
    "    width: 100%;\n"
    "    padding: 14px 16px;\n"
    "    font-size: var(--fs-btn-m);\n"
    "  }\n"
    "}\n"
    "\n"
    "/* DESIGN §7.5. Keep the full hold times with a stationary arc. */\n"
    "@media (prefers-reduced-motion: reduce) {\n"
    "  /* !important overrides the animated clip-path from holdfill. */\n"
    "  .console .signhold.holding .holdring[data-safety-motion] {\n"
    "    clip-path: inset(0 calc(100% - 2 * var(--r-md)) 0 0) !important;\n"
    "  }\n"
    "\n"
    "  /* The 1ms transition duration can still mix themes for a frame. */\n"
    "  .console *:not([data-safety-motion]),\n"
    "  .console *:not([data-safety-motion])::before,\n"
    "  .console *:not([data-safety-motion])::after {\n"
    "    transition-property: none;\n"
    "  }\n"
    "}\n"
)
FIRST_RULE_ONLY_CSS = ".console .room { overflow-wrap: anywhere; }\n"
WCAG_1412_SPACING_CSS = (
    "* { line-height: 1.5 !important; letter-spacing: 0.12em !important; "
    "word-spacing: 0.16em !important; }\n"
    "p { margin-bottom: 2em !important; }\n"
)

CSS_ARMS = (
    ("baseline", None),
    ("first_rule_only", FIRST_RULE_ONLY_CSS),
    ("full_controls_css", CONTROLS_CSS),
)

_MUTATING_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})
_AI_ENV_KEYS = (
    "ANTHROPIC_API_KEY",
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "SPINE_ANTHROPIC_API_KEY",
    "SPINE_OPENAI_API_KEY",
    "SPINE_GEMINI_API_KEY",
)


def _daytime(_moment):
    return "business_hours"


def _find_chrome_binary() -> str:
    candidates = [
        os.environ.get("CHROME_BIN", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ]
    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    raise RuntimeError("Headless Chrome binary not found")


def _find_web_node_modules() -> pathlib.Path:
    candidates = [
        REPO / "web" / "node_modules",
        REPO.parent / "repo" / "web" / "node_modules",
        pathlib.Path("/tmp/ux-review-ws/repo/web/node_modules"),
    ]
    for path in candidates:
        if (path / ".bin" / "vite").exists():
            return path
    raise RuntimeError("Frontend node_modules/.bin/vite not found")


def _build_temp_spa() -> tuple[pathlib.Path, pathlib.Path]:
    """Build the unmodified worktree Vite SPA into a temp directory outside the repo."""
    node_modules = _find_web_node_modules()
    wt_web = REPO / "web"
    root = pathlib.Path(tempfile.mkdtemp(prefix="libration-spa-controls-wrap-"))
    stage = root / "web"
    stage.mkdir()
    for name in ("index.html", "package.json", "tsconfig.json", "vite.config.ts"):
        shutil.copy2(wt_web / name, stage / name)
    shutil.copytree(wt_web / "src", stage / "src")
    os.symlink(node_modules, stage / "node_modules")
    dist = root / "dist"
    proc = subprocess.run(
        [str(node_modules / ".bin" / "vite"), "build", "--outDir", str(dist), "--emptyOutDir"],
        cwd=str(stage),
        capture_output=True,
        text=True,
        timeout=90,
        check=False,
    )
    if proc.returncode != 0 or not (dist / "index.html").is_file():
        shutil.rmtree(root, ignore_errors=True)
        raise RuntimeError(
            f"Vite build failed (rc={proc.returncode}): {proc.stdout}\n{proc.stderr}"
        )
    return root, dist


# ── Closed local loopback fake email HTTP wire ───────────────────────────────
class _LoopbackEmailServer:
    """Closed 127.0.0.1 HTTP server recording fictional email deliveries."""

    def __init__(self, *, refused_endpoints: frozenset[str] = frozenset()):
        self.received: list[dict] = []
        self._lock = threading.Lock()
        self._refused = refused_endpoints
        outer = self

        class _Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length > 0 else b"{}"
                payload = json.loads(raw.decode("utf-8"))
                with outer._lock:
                    outer.received.append(payload)
                    idx = len(outer.received)
                if payload.get("endpoint") in outer._refused:
                    body = json.dumps({"error": "refused"}).encode("utf-8")
                    self.send_response(422)
                else:
                    body = json.dumps({"message_id": f"SES-LOCAL-{idx:06d}"}).encode("utf-8")
                    self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):
                return

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self._server.server_address[1]
        self._thread = threading.Thread(
            target=self._server.serve_forever, daemon=True, name="fake-email-http"
        )
        self._thread.start()

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)


class _LoopbackFakeEmailWire:
    """EmailAdapter seam speaking strictly to 127.0.0.1 fake HTTP server."""

    wire = "fake"

    def __init__(self, port: int):
        self._port = port

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        conn = http.client.HTTPConnection("127.0.0.1", self._port, timeout=5)
        try:
            payload = json.dumps(
                {
                    "endpoint": endpoint,
                    "subject": subject,
                    "body": body,
                    "client_ref": str(client_ref),
                }
            ).encode("utf-8")
            conn.request(
                "POST",
                "/send",
                body=payload,
                headers={"Content-Type": "application/json"},
            )
            resp = conn.getresponse()
            data = json.loads(resp.read().decode("utf-8"))
            if resp.status != 200:
                raise SendRefused("closed loopback email fake refused endpoint")
            return str(data["message_id"])
        finally:
            conn.close()

    def lookup(self, *, client_ref: str):
        return None


# ── Loopback uvicorn server with ASGI request ledger ─────────────────────────
class _RequestLedgerASGI:
    """ASGI wrapper recording every HTTP request hitting the loopback server."""

    def __init__(self, inner):
        self._inner = inner
        self._lock = threading.Lock()
        self.all_requests: list[tuple[str, str]] = []
        self.compare_requests: list[tuple[str, str]] = []
        self._recording_compare = False

    def start_compare_window(self) -> None:
        with self._lock:
            self.compare_requests.clear()
            self._recording_compare = True

    def stop_compare_window(self) -> None:
        with self._lock:
            self._recording_compare = False

    def mutating_during_compare(self) -> list[tuple[str, str]]:
        with self._lock:
            return [
                (m, p) for m, p in self.compare_requests if m in _MUTATING_METHODS
            ]

    def forbidden_console_mutations_ever(self) -> list[tuple[str, str]]:
        with self._lock:
            return [
                (m, p)
                for m, p in self.all_requests
                if m in _MUTATING_METHODS
                and (
                    p.startswith("/api/console/pages/")
                    or p.startswith("/api/console/escalations/")
                )
            ]

    async def __call__(self, scope, receive, send):
        if scope.get("type") == "http":
            entry = (scope.get("method", "").upper(), scope.get("path", ""))
            with self._lock:
                self.all_requests.append(entry)
                if self._recording_compare:
                    self.compare_requests.append(entry)
        await self._inner(scope, receive, send)


class _LoopbackUvicornServer:
    def __init__(self, asgi_app):
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(128)
        self.port = self._sock.getsockname()[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        config = uvicorn.Config(
            asgi_app,
            host="127.0.0.1",
            port=self.port,
            log_level="warning",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._thread = threading.Thread(
            target=self._server.run,
            kwargs={"sockets": [self._sock]},
            daemon=True,
            name="loopback-uvicorn",
        )
        self._thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            try:
                r = httpx.get(f"{self.base_url}/healthz", timeout=1.0)
                if r.status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.05)
        self.stop()
        raise RuntimeError("Loopback uvicorn server did not become ready")

    def stop(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10)
        try:
            self._sock.close()
        except OSError:
            pass


# ── Minimal stdlib RFC 6455 WebSocket + CDP client for headless Chrome ───────
class _RawWebSocket:
    def __init__(self, ws_url: str, timeout: float = 20.0):
        parsed = urlsplit(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path + (f"?{parsed.query}" if parsed.query else "")
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self._sock.sendall(req)
        self._buf = bytearray()
        while b"\r\n\r\n" not in self._buf:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise RuntimeError("WebSocket handshake closed unexpectedly")
            self._buf.extend(chunk)
        header_end = self._buf.index(b"\r\n\r\n") + 4
        headers_raw = bytes(self._buf[:header_end]).decode("latin-1")
        del self._buf[:header_end]
        if " 101 " not in headers_raw.splitlines()[0]:
            raise RuntimeError(f"WebSocket handshake failed: {headers_raw}")
        expected_accept = base64.b64encode(
            hashlib.sha1(
                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")
            ).digest()
        ).decode("ascii")
        if expected_accept not in headers_raw:
            raise RuntimeError("WebSocket Sec-WebSocket-Accept mismatch")

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise RuntimeError("WebSocket closed mid-frame")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def send_text(self, text: str) -> None:
        self._send_frame(0x1, text.encode("utf-8"))

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        first = 0x80 | (opcode & 0x0F)
        length = len(payload)
        mask_key = os.urandom(4)
        if length < 126:
            header = struct.pack("!BB", first, 0x80 | length)
        elif length < 65536:
            header = struct.pack("!BBH", first, 0x80 | 126, length)
        else:
            header = struct.pack("!BBQ", first, 0x80 | 127, length)
        masked = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
        self._sock.sendall(header + mask_key + masked)

    def recv_text(self) -> str:
        fragments: list[bytes] = []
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
            mask = self._read_exact(4) if masked else None
            data = self._read_exact(length) if length else b""
            if mask is not None:
                data = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
            if opcode == 0x9:  # ping -> pong
                self._send_frame(0xA, data)
                continue
            if opcode == 0xA:  # pong
                continue
            if opcode == 0x8:  # close
                raise RuntimeError("WebSocket closed by browser")
            fragments.append(data)
            if fin:
                return b"".join(fragments).decode("utf-8")

    def close(self) -> None:
        try:
            self._send_frame(0x8, b"")
        except OSError:
            pass
        try:
            self._sock.close()
        except OSError:
            pass


class _ChromeCDP:
    """Headless Chrome 159 driver restricted strictly to loopback 127.0.0.1."""

    def __init__(self):
        self._profile = pathlib.Path(
            tempfile.mkdtemp(prefix="libration-chrome-controls-wrap-")
        )
        chrome = _find_chrome_binary()
        args = [
            chrome,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-extensions",
            "--metrics-recording-only",
            "--remote-debugging-address=127.0.0.1",
            "--remote-debugging-port=0",
            f"--user-data-dir={self._profile}",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            "about:blank",
        ]
        self._proc = subprocess.Popen(
            args,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
        )
        self._debug_port = self._wait_for_debug_port()
        self.version_info = httpx.get(
            f"http://127.0.0.1:{self._debug_port}/json/version", timeout=5.0
        ).json()
        targets = httpx.get(
            f"http://127.0.0.1:{self._debug_port}/json/list", timeout=5.0
        ).json()
        page_target = next(
            (t for t in targets if t.get("type") == "page" and t.get("webSocketDebuggerUrl")),
            None,
        )
        if page_target is None:
            self.close()
            raise RuntimeError(f"No Chrome page target found: {targets}")
        self._ws = _RawWebSocket(page_target["webSocketDebuggerUrl"])
        self._msg_id = 0
        self.network_requests: list[dict] = []
        self.console_errors: list[str] = []
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Network.enable")

    def _wait_for_debug_port(self) -> int:
        deadline = time.monotonic() + 20.0
        port_file = self._profile / "DevToolsActivePort"
        while time.monotonic() < deadline:
            if self._proc.poll() is not None:
                err = self._proc.stderr.read() if self._proc.stderr else ""
                raise RuntimeError(f"Chrome exited early ({self._proc.returncode}): {err}")
            if port_file.is_file():
                lines = port_file.read_text(encoding="utf-8").splitlines()
                if lines and lines[0].strip().isdigit():
                    port = int(lines[0].strip())
                    try:
                        r = httpx.get(f"http://127.0.0.1:{port}/json/version", timeout=1.0)
                        if r.status_code == 200:
                            return port
                    except httpx.HTTPError:
                        pass
            time.sleep(0.05)
        self.close()
        raise RuntimeError("Chrome DevToolsActivePort never became ready")

    def send(self, method: str, params: dict | None = None) -> dict:
        self._msg_id += 1
        req_id = self._msg_id
        payload = {"id": req_id, "method": method}
        if params is not None:
            payload["params"] = params
        self._ws.send_text(json.dumps(payload))
        while True:
            msg = json.loads(self._ws.recv_text())
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})
            self._handle_event(msg)

    def _handle_event(self, msg: dict) -> None:
        method = msg.get("method")
        params = msg.get("params", {})
        if method == "Network.requestWillBeSent":
            req = params.get("request", {})
            self.network_requests.append(
                {"url": req.get("url", ""), "method": req.get("method", "")}
            )
        elif method == "Runtime.exceptionThrown":
            self.console_errors.append(json.dumps(params))

    def eval_js(self, expression: str):
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": True,
            },
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS evaluation error: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def set_viewport(self, width: int, height: int) -> None:
        self.send(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": width <= 480,
            },
        )
        self.wait_frames(2)

    def wait_frames(self, count: int = 2) -> None:
        self.eval_js(
            f"new Promise(resolve => {{"
            f"  let n = {int(count)};"
            f"  const step = () => (--n <= 0 ? resolve(true) : requestAnimationFrame(step));"
            f"  requestAnimationFrame(step);"
            f"}})"
        )

    def navigate_and_wait(self, url: str, ready_js: str, timeout: float = 15.0) -> None:
        self.send("Page.navigate", {"url": url})
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.eval_js(ready_js):
                self.wait_frames(2)
                return
            time.sleep(0.05)
        diag = self.eval_js("document.body ? document.body.innerText.slice(0, 600) : ''")
        raise RuntimeError(f"Page did not become ready for {url}; body={diag!r}")

    def press_key(self, key: str, code: str, key_code: int, *, shift: bool = False) -> None:
        modifiers = 8 if shift else 0
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyDown",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": key_code,
                "nativeVirtualKeyCode": key_code,
                "modifiers": modifiers,
            },
        )
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": key_code,
                "nativeVirtualKeyCode": key_code,
                "modifiers": modifiers,
            },
        )
        self.wait_frames(2)

    def press_tab(self, *, shift: bool = False) -> None:
        self.press_key("Tab", "Tab", 9, shift=shift)

    def press_enter(self) -> None:
        self.press_key("Enter", "Enter", 13)

    def press_escape(self) -> None:
        self.press_key("Escape", "Escape", 27)

    def insert_text(self, text: str) -> None:
        self.send("Input.insertText", {"text": text})
        self.wait_frames(2)

    def close(self) -> None:
        if hasattr(self, "_ws"):
            self._ws.close()
        if hasattr(self, "_proc") and self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5)
        if hasattr(self, "_proc") and self._proc.stderr:
            try:
                self._proc.stderr.close()
            except OSError:
                pass
        shutil.rmtree(self._profile, ignore_errors=True)


# ── Browser-side DOM measurement JS ──────────────────────────────────────────
_MEASURE_JS = r"""
(() => {
  const round2 = (v) => Math.round(v * 100) / 100;
  const vpW = window.innerWidth;
  const vpH = window.innerHeight;
  const docEl = document.documentElement;
  const docOverflowPx = round2(Math.max(0, docEl.scrollWidth - docEl.clientWidth));
  const surface = document.querySelector('.console .surface');
  const room = document.querySelector('.console .room');
  const surfRect = surface.getBoundingClientRect();
  const surfCs = getComputedStyle(surface);
  const surfBL = parseFloat(surfCs.borderLeftWidth) || 0;
  const surfBR = parseFloat(surfCs.borderRightWidth) || 0;
  const surfBT = parseFloat(surfCs.borderTopWidth) || 0;
  const surfBB = parseFloat(surfCs.borderBottomWidth) || 0;
  const surfPL = parseFloat(surfCs.paddingLeft) || 0;
  const surfPR = parseFloat(surfCs.paddingRight) || 0;
  const surfClip = {
    left: round2(surfRect.left + surfBL),
    right: round2(surfRect.right - surfBR),
    top: round2(surfRect.top + surfBT),
    bottom: round2(surfRect.bottom - surfBB),
  };
  const surfContentRight = round2(surfClip.right - surfPR);
  const surfInnerWidth = round2(surface.clientWidth - surfPL - surfPR);
  const surfaceOverflowPx = round2(Math.max(0, surface.scrollWidth - surface.clientWidth));

  function visibleTextRects(el) {
    const rects = [];
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    let node = walker.nextNode();
    while (node) {
      if (node.nodeValue && /\S/.test(node.nodeValue)) {
        const parent = node.parentElement;
        const hidden = parent && (
          parent.closest('[aria-hidden="true"]') ||
          parent.closest('.holdring') ||
          parent.closest('.sr-only') ||
          parent.tagName === 'OPTION'
        );
        if (!hidden) {
          range.selectNodeContents(node);
          for (const r of range.getClientRects()) {
            if (r.width > 0 && r.height > 0) {
              rects.push({ left: r.left, top: r.top, right: r.right, bottom: r.bottom, width: r.width, height: r.height });
            }
          }
        }
      }
      node = walker.nextNode();
    }
    return rects;
  }

  function groupVisualLines(rects) {
    const sorted = [...rects].sort((a, b) => a.top - b.top || a.left - b.left);
    const lines = [];
    for (const r of sorted) {
      const last = lines[lines.length - 1];
      if (last && Math.abs(r.top - last.top) < Math.min(r.height, last.height) * 0.55) {
        last.left = Math.min(last.left, r.left);
        last.top = Math.min(last.top, r.top);
        last.right = Math.max(last.right, r.right);
        last.bottom = Math.max(last.bottom, r.bottom);
        last.height = last.bottom - last.top;
      } else {
        lines.push({ left: r.left, top: r.top, right: r.right, bottom: r.bottom, height: r.height });
      }
    }
    let lineOverlaps = 0;
    for (let i = 1; i < lines.length; i++) {
      const prev = lines[i - 1];
      const cur = lines[i];
      const horiz = Math.min(prev.right, cur.right) - Math.max(prev.left, cur.left);
      if (horiz > 1.0 && (prev.bottom - cur.top) > 1.5) {
        lineOverlaps += 1;
      }
    }
    return { lineCount: lines.length, lineOverlaps, lines };
  }

  function measureEl(el) {
    if (!el) return null;
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    const tRects = visibleTextRects(el);
    const grouped = groupVisualLines(tRects);
    let tLeft = r.left, tRight = r.right, tTop = r.top, tBottom = r.bottom;
    if (tRects.length > 0) {
      tLeft = Math.min(...tRects.map(x => x.left));
      tRight = Math.max(...tRects.map(x => x.right));
      tTop = Math.min(...tRects.map(x => x.top));
      tBottom = Math.max(...tRects.map(x => x.bottom));
    }
    const effRight = Math.max(r.right, tRight);
    const effLeft = Math.min(r.left, tLeft);
    const selfClipXPx = round2(Math.max(0, el.scrollWidth - el.clientWidth));
    const selfClipYPx = round2(Math.max(0, el.scrollHeight - el.clientHeight));
    const rightOverflowSurfacePx = round2(Math.max(0, effRight - surfClip.right));
    const rightOverflowContentPx = round2(Math.max(0, effRight - surfContentRight));
    const rightOverflowVpPx = round2(Math.max(0, effRight - vpW));
    const leftUnderflowSurfacePx = round2(Math.max(0, surfClip.left - effLeft));
    return {
      tag: el.tagName.toLowerCase(),
      id: el.id || null,
      cls: typeof el.className === 'string' ? el.className : '',
      text: (el.innerText || el.value || '').trim().slice(0, 120),
      rect: {
        left: round2(r.left), top: round2(r.top),
        right: round2(r.right), bottom: round2(r.bottom),
        width: round2(r.width), height: round2(r.height),
      },
      textBounds: tRects.length > 0 ? {
        left: round2(tLeft), top: round2(tTop),
        right: round2(tRight), bottom: round2(tBottom),
      } : null,
      lineCount: grouped.lineCount,
      lineOverlaps: grouped.lineOverlaps,
      selfClipX: selfClipXPx > 1,
      selfClipXPx,
      selfClipY: selfClipYPx > 1,
      selfClipYPx,
      rightOverflowSurfacePx,
      rightOverflowContentPx,
      rightOverflowVpPx,
      leftUnderflowSurfacePx,
      clippedBySurface: rightOverflowSurfacePx > 0.5 || leftUnderflowSurfacePx > 0.5,
      computed: {
        overflowWrap: cs.overflowWrap,
        whiteSpace: cs.whiteSpace,
        padding: cs.padding,
        fontSize: cs.fontSize,
        width: cs.width,
        display: cs.display,
        gridTemplateColumns: cs.gridTemplateColumns,
        fieldSizing: cs.fieldSizing || null,
      },
    };
  }

  function siblingOverlaps(container) {
    if (!container) return [];
    const kids = [...container.children].filter(el => {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      return r.width > 0 && r.height > 0 && cs.display !== 'none' && cs.visibility !== 'hidden' && !el.classList.contains('holdring');
    });
    const hits = [];
    for (let i = 0; i < kids.length; i++) {
      const a = kids[i].getBoundingClientRect();
      for (let j = i + 1; j < kids.length; j++) {
        const b = kids[j].getBoundingClientRect();
        const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left);
        const oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
        if (ox > 1.0 && oy > 1.0) {
          hits.push({
            a: kids[i].id || kids[i].className || kids[i].tagName,
            b: kids[j].id || kids[j].className || kids[j].tagName,
            ox: round2(ox),
            oy: round2(oy),
          });
        }
      }
    }
    return hits;
  }

  function collectSectionOverlaps(section) {
    if (!section) return { siblingCount: 0, lineCount: 0, controlCount: 0, details: [] };
    const details = [];
    const containers = [
      ...section.querySelectorAll('.esccard, .esc, .escact, .actrow, .confirmstep'),
    ];
    let siblingCount = 0;
    for (const c of containers) {
      const hits = siblingOverlaps(c);
      siblingCount += hits.length;
      for (const h of hits) details.push({ kind: 'sibling', parent: c.className, ...h });
    }
    let lineCount = 0;
    for (const el of section.querySelectorAll('.esckick, .escwho, .escwhy, .escmeta, .wnote, .confirmstep small, button.fill, button.quiet')) {
      const m = measureEl(el);
      if (m && m.lineOverlaps > 0) {
        lineCount += m.lineOverlaps;
        details.push({ kind: 'line', target: el.id || el.className, overlaps: m.lineOverlaps });
      }
    }
    let controlCount = 0;
    for (const act of section.querySelectorAll('.escact')) {
      const ctrls = [...act.querySelectorAll('button, input, select')].filter(el => {
        const r = el.getBoundingClientRect();
        return r.width > 0 && r.height > 0;
      });
      for (let i = 0; i < ctrls.length; i++) {
        const a = ctrls[i].getBoundingClientRect();
        for (let j = i + 1; j < ctrls.length; j++) {
          const b = ctrls[j].getBoundingClientRect();
          const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left);
          const oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
          if (ox > 1.0 && oy > 1.0) {
            controlCount += 1;
            details.push({
              kind: 'control',
              a: ctrls[i].id || ctrls[i].className,
              b: ctrls[j].id || ctrls[j].className,
              ox: round2(ox),
              oy: round2(oy),
            });
          }
        }
      }
    }
    return {
      total: siblingCount + lineCount + controlCount,
      siblingCount,
      lineCount,
      controlCount,
      details,
    };
  }

  function scanSurfaceClipped(rootEl) {
    if (!rootEl) return { clipped: [], gutterSpill: [] };
    const clipped = [];
    const gutterSpill = [];
    for (const el of rootEl.querySelectorAll('*')) {
      if (el.classList.contains('holdring') || el.classList.contains('sr-only') || el.tagName === 'OPTION') continue;
      const r = el.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) continue;
      const tRects = visibleTextRects(el);
      const tRight = tRects.length > 0 ? Math.max(...tRects.map(x => x.right)) : r.right;
      const effRight = Math.max(r.right, tRight);
      const overClip = round2(Math.max(0, effRight - surfClip.right));
      const overContent = round2(Math.max(0, effRight - surfContentRight));
      const label = `${el.tagName.toLowerCase()}${el.id ? '#' + el.id : ''}${typeof el.className === 'string' && el.className ? '.' + el.className.trim().replace(/\s+/g, '.') : ''}`;
      if (overClip > 0.5) {
        clipped.push({ label, overClipPx: overClip, width: round2(r.width), right: round2(effRight) });
      } else if (overContent > 0.5) {
        gutterSpill.push({ label, overContentPx: overContent, width: round2(r.width), right: round2(effRight) });
      }
    }
    return { clipped, gutterSpill };
  }

  const escSection = document.querySelector('section.escalations');
  const dispSection = document.querySelector('section.dispatch');
  const escCard = escSection ? escSection.querySelector('.card.esccard') : null;
  const dispCards = dispSection ? [...dispSection.querySelectorAll('.card.esccard')] : [];
  const dispPageCard = dispCards[0] || null;
  const dispFollowCard = dispCards.find(c => (c.querySelector('.escwhat')?.textContent || '').includes('follow-up')) || null;

  const escRows = escSection ? [...escSection.querySelectorAll('.esc')].map(row => {
    const who = row.querySelector('.escwho');
    const kick = row.querySelector('.esckick');
    const why = row.querySelector('.escwhy');
    const metas = [...row.querySelectorAll('.escmeta')];
    const meta = metas.find(m => !m.classList.contains('escholder')) || null;
    const holder = row.querySelector('.escholder');
    const timeSpans = [...row.querySelectorAll('.escmeta .mono')];
    const input = row.querySelector('input.reasonin');
    const btn = row.querySelector('button.signhold');
    const cstep = row.querySelector('.confirmstep');
    return {
      isHighNeed: row.classList.contains('high'),
      row: measureEl(row),
      dutyKicker: measureEl(kick),
      referenceWho: measureEl(who),
      dutyWhy: measureEl(why),
      noticeMeta: measureEl(meta),
      holderMeta: measureEl(holder),
      timeSpans: timeSpans.map(s => measureEl(s)),
      walkInput: measureEl(input),
      closeButton: measureEl(btn),
      confirmStep: measureEl(cstep),
    };
  }) : [];

  const pageRows = dispPageCard ? [...dispPageCard.querySelectorAll('.esc')].map(row => {
    const kick = row.querySelector('.esckick');
    const who = row.querySelector('.escwho');
    const meta = row.querySelector('.escmeta:not([data-page-attempts])');
    const attempts = row.querySelector('[data-page-attempts]');
    const subjectSpan = row.querySelector('[id^="page-subject-"]');
    const ackBtn = row.querySelector('[id^="ack-page-"]');
    const manualSelect = row.querySelector('select[id^="manual-outcome-"]');
    const manualBtn = row.querySelector('[id^="manual-hold-"]');
    const cstep = row.querySelector('.confirmstep');
    return {
      isStale: row.classList.contains('high'),
      row: measureEl(row),
      dutyKicker: measureEl(kick),
      dutyWho: measureEl(who),
      referenceSubject: measureEl(subjectSpan),
      meta: measureEl(meta),
      attempts: measureEl(attempts),
      ackButton: measureEl(ackBtn),
      manualSelect: measureEl(manualSelect),
      manualButton: measureEl(manualBtn),
      confirmStep: measureEl(cstep),
    };
  }) : [];

  const followRows = dispFollowCard ? [...dispFollowCard.querySelectorAll('.esc')].map(row => ({
    row: measureEl(row),
    kicker: measureEl(row.querySelector('.esckick')),
    who: measureEl(row.querySelector('.escwho')),
    meta: measureEl(row.querySelector('.escmeta')),
  })) : [];

  const headLinks = [...document.head.querySelectorAll('link[rel="stylesheet"], style')].map(el => ({
    tag: el.tagName.toLowerCase(),
    id: el.id || null,
    href: el.getAttribute('href') || null,
  }));

  return {
    viewport: { width: vpW, height: vpH },
    fieldSizingSupported: CSS.supports('field-sizing', 'content'),
    headStyles: headLinks,
    docOverflowPx,
    surfaceOverflowPx,
    surfaceScrollLeft: round2(surface.scrollLeft),
    surfaceInnerWidth: surfInnerWidth,
    surfaceClientWidth: surface.clientWidth,
    surfaceClip: surfClip,
    surfaceContentRight: surfContentRight,
    surfaceOverflowStyle: surfCs.overflow,
    roomOverflowWrap: room ? getComputedStyle(room).overflowWrap : null,
    roomGridTemplateColumns: room ? getComputedStyle(room).gridTemplateColumns : null,
    escalationsCard: measureEl(escCard),
    dispatchPageCard: measureEl(dispPageCard),
    dispatchFollowCard: measureEl(dispFollowCard),
    escRows,
    pageRows,
    followRows,
    overlaps: {
      escalations: collectSectionOverlaps(escSection),
      dispatch: collectSectionOverlaps(dispSection),
    },
    surfaceClipping: {
      escalations: scanSurfaceClipped(escSection),
      dispatch: scanSurfaceClipped(dispSection),
      room: scanSurfaceClipped(room),
    },
  };
})()
"""

_MEASURE_FOCUS_JS = r"""
(() => {
  const round2 = (v) => Math.round(v * 100) / 100;
  const el = document.activeElement;
  if (!el || el === document.body) {
    return { active: false, tag: el ? el.tagName.toLowerCase() : null, id: null };
  }
  const vpW = window.innerWidth;
  const vpH = window.innerHeight;
  const r = el.getBoundingClientRect();
  const cs = getComputedStyle(el);
  const ow = parseFloat(cs.outlineWidth) || 0;
  const off = parseFloat(cs.outlineOffset) || 0;
  const ext = cs.outlineStyle === 'none' ? 0 : (ow + off);
  const extW = cs.outlineStyle === 'none' ? 0 : ow;

  const surface = document.querySelector('.console .surface');
  const sr = surface.getBoundingClientRect();
  const scs = getComputedStyle(surface);
  const surfClip = {
    left: sr.left + (parseFloat(scs.borderLeftWidth) || 0),
    right: sr.right - (parseFloat(scs.borderRightWidth) || 0),
    top: sr.top + (parseFloat(scs.borderTopWidth) || 0),
    bottom: sr.bottom - (parseFloat(scs.borderBottomWidth) || 0),
  };

  // Full painted outer outline rect [left - (w+off), top - (w+off), right + (w+off), bottom + (w+off)]
  const outer = {
    left: round2(r.left - ext),
    top: round2(r.top - ext),
    right: round2(r.right + ext),
    bottom: round2(r.bottom + ext),
  };
  const outerWidthOnly = {
    left: round2(r.left - extW),
    top: round2(r.top - extW),
    right: round2(r.right + extW),
    bottom: round2(r.bottom + extW),
  };

  const clipSurface = {
    left: round2(Math.max(0, surfClip.left - outer.left)),
    top: round2(Math.max(0, surfClip.top - outer.top)),
    right: round2(Math.max(0, outer.right - surfClip.right)),
    bottom: round2(Math.max(0, outer.bottom - surfClip.bottom)),
  };
  const clipVp = {
    left: round2(Math.max(0, 0 - outer.left)),
    top: round2(Math.max(0, 0 - outer.top)),
    right: round2(Math.max(0, outer.right - vpW)),
    bottom: round2(Math.max(0, outer.bottom - vpH)),
  };

  const cx = (r.left + r.right) / 2;
  const cy = (r.top + r.bottom) / 2;
  const hitEl = (cx >= 0 && cx <= vpW && cy >= 0 && cy <= vpH)
    ? document.elementFromPoint(cx, cy)
    : null;
  const hitOk = Boolean(hitEl && (hitEl === el || el.contains(hitEl)));
  const elInVp = r.left >= -0.5 && r.top >= -0.5 && r.right <= vpW + 0.5 && r.bottom <= vpH + 0.5;
  const outlineInVp = clipVp.left <= 0.5 && clipVp.top <= 0.5 && clipVp.right <= 0.5 && clipVp.bottom <= 0.5;
  const outlineClippedBySurface = clipSurface.left > 0.5 || clipSurface.top > 0.5 || clipSurface.right > 0.5 || clipSurface.bottom > 0.5;

  return {
    active: true,
    tag: el.tagName.toLowerCase(),
    id: el.id || null,
    cls: typeof el.className === 'string' ? el.className : '',
    text: (el.innerText || el.value || '').trim().slice(0, 80),
    focusVisible: el.matches(':focus-visible'),
    outlineStyle: cs.outlineStyle,
    outlineWidth: ow,
    outlineOffset: off,
    outlineColor: cs.outlineColor,
    rect: { left: round2(r.left), top: round2(r.top), right: round2(r.right), bottom: round2(r.bottom), width: round2(r.width), height: round2(r.height) },
    outerOutlineRect: outer,
    outerWidthOnlyRect: outerWidthOnly,
    surfaceClipRect: { left: round2(surfClip.left), top: round2(surfClip.top), right: round2(surfClip.right), bottom: round2(surfClip.bottom) },
    surfaceScrollLeft: round2(surface.scrollLeft),
    clipSurface,
    clipVp,
    outlineClippedBySurface,
    outlineInVp,
    elInVp,
    hitOk,
  };
})()
"""


def _set_style_js(style_id: str, css_text: str | None) -> str:
    if css_text is None:
        return f"(() => {{ const s = document.getElementById({style_id!r}); if (s) s.remove(); return true; }})()"
    return (
        f"(() => {{"
        f"  let s = document.getElementById({style_id!r});"
        f"  if (!s) {{ s = document.createElement('style'); s.id = {style_id!r}; document.head.appendChild(s); }}"
        f"  else {{ document.head.appendChild(s); }}"
        f"  s.textContent = {json.dumps(css_text)};"
        f"  return true;"
        f"}})()"
    )


class ControlsCssInputIntegrityTest(unittest.TestCase):
    """Offline verification of the embedded PR #3674 `controls.css` input."""

    def test_embedded_controls_css_sha256_and_first_rule_match_pr3674(self):
        lines = CONTROLS_CSS.splitlines()
        self.assertEqual(len(lines), 123)
        self.assertEqual(lines[1], ".console .room { overflow-wrap: anywhere; }")
        self.assertEqual(FIRST_RULE_ONLY_CSS.strip(), lines[1])
        digest = hashlib.sha256(CONTROLS_CSS.encode("utf-8")).hexdigest()
        self.assertEqual(digest, EXPECTED_CONTROLS_CSS_SHA256)
        # Verify synthetic fixtures satisfy the schema regex and dialable rule.
        self.assertEqual(len(LONG_64_HN_REF), 64)
        self.assertRegex(LONG_64_HN_REF, r"^[!-~]{1,64}$")
        self.assertRegex(SHORT_HN_REF, r"^[!-~]{1,64}$")
        self.assertRegex(SHORT_ORD_REF, r"^[!-~]{1,64}$")
        for phone in (
            FAKE_SMS_SENDER,
            PAGER_PRIMARY_PHONE,
            MEMBER_HN_FAIL_PHONE,
            MEMBER_ORD_FAIL_PHONE,
        ):
            self.assertTrue(is_dialable_fictional_number(phone), phone)


class ControlsWrapPrivateComparisonTest(unittest.TestCase):
    """Isolated 3-arm private CSS comparison on main@6dae8986 in headless Chrome 159."""

    @classmethod
    def setUpClass(cls):
        cls._saved_env = dict(os.environ)
        for key in _AI_ENV_KEYS:
            os.environ.pop(key, None)

        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = TENANT_ID
        os.environ["SPINE_SESSION_SECRET"] = "controls-wrap-compare-6dae8986-secret"

        cls._spa_tmp, cls._spa_dist = _build_temp_spa()
        from packages.spine.api import app as app_mod

        cls._app_mod = app_mod
        cls._app = app_mod.app
        cls._saved_routes = list(cls._app.router.routes)
        cls._app.router.routes[:] = [
            r
            for r in cls._saved_routes
            if getattr(r, "path", None) != "/{spa_path:path}"
            and getattr(r, "name", None) != "console-assets"
        ]
        app_mod.mount_console(cls._app, cls._spa_dist)

        cls._ledger = _RequestLedgerASGI(cls._app)
        cls._server = _LoopbackUvicornServer(cls._ledger)
        cls._chrome = _ChromeCDP()
        browser_ver = cls._chrome.version_info.get("Browser", "")
        if "Chrome/159." not in browser_ver:
            raise RuntimeError(f"Expected headless Chrome 159, got {browser_ver!r}")

    @classmethod
    def tearDownClass(cls):
        try:
            if hasattr(cls, "_chrome"):
                cls._chrome.close()
        finally:
            try:
                if hasattr(cls, "_server"):
                    cls._server.stop()
            finally:
                try:
                    if hasattr(cls, "_app") and hasattr(cls, "_saved_routes"):
                        cls._app.router.routes[:] = cls._saved_routes
                finally:
                    if hasattr(cls, "_spa_tmp"):
                        shutil.rmtree(cls._spa_tmp, ignore_errors=True)
                    try:
                        db_util.stop_db()
                    finally:
                        db_util.remove_container()
                    os.environ.clear()
                    os.environ.update(cls._saved_env)

    # ── Fixture seeding helpers (real product pipeline, zero mocks) ──────────
    def _seed_fresh_campus_scenario(
        self,
        *,
        hn_member_ref: str,
        ord_member_ref: str,
        advance_to_manual_required: bool,
    ) -> dict:
        """Clone fresh PG18 DB, seed fictional duties, run real worker beats over
        closed loopback fake SMS + email HTTP wires, and verify pre-comparison state."""
        db_util.start_db()
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)

        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,))
            cur.execute("SELECT now()")
            db_now = cur.fetchone()[0]
            seed_now = db_now - timedelta(minutes=5)
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (TENANT_ID,),
            )
            release_id, ontology_release = cur.fetchone()
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, TENANT_ID),
            )
            space_node = "space-compare-controls-wrap-001"
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,%s,'space','Compare Wing A',"
                "'asserted_fact','{\"source_document\":\"fictional.pdf\"}')",
                (TENANT_ID, release_id, ontology_release, space_node),
            )
            # High-need resident (declared dependency -> high_need=True)
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, "
                "target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on power access',%s)",
                (TENANT_ID, hn_member_ref, space_node, seed_now - timedelta(days=5)),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s,false)",
                (
                    TENANT_ID,
                    hn_member_ref,
                    MEMBER_HN_FAIL_PHONE,
                    seed_now - timedelta(hours=1),
                    seed_now,
                ),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'email',%s,'sis.contacts',%s,%s,false)",
                (
                    TENANT_ID,
                    hn_member_ref,
                    MEMBER_HN_EMAIL,
                    seed_now - timedelta(hours=1),
                    seed_now,
                ),
            )
            # Ordinary resident (membership only -> high_need=False, 0 page)
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (
                    TENANT_ID,
                    ord_member_ref,
                    space_node,
                    seed_now - timedelta(days=30),
                    seed_now - timedelta(hours=1),
                    seed_now,
                ),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s,%s,'sms',%s,'sis.contacts',%s,%s,false)",
                (
                    TENANT_ID,
                    ord_member_ref,
                    MEMBER_ORD_FAIL_PHONE,
                    seed_now - timedelta(hours=1),
                    seed_now,
                ),
            )
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s,'triaged','none','none') RETURNING card_id::text",
                (TENANT_ID,),
            )
            card_id = cur.fetchone()[0]

        # Set primary on-call roster (`r-okafor`, no backup so manual_required transitions cleanly)
        # and approve the notice through real HTTP API routes on loopback uvicorn.
        with httpx.Client(base_url=self._server.base_url, timeout=10.0) as approver_http:
            r_login = approver_http.post(
                "/api/console/session/login",
                json={"handle": APPROVER_SEAT, "password": SANDBOX_PW},
            )
            self.assertEqual(r_login.status_code, 200, r_login.text)
            r_roster = approver_http.put(
                "/api/console/oncall/roster",
                json={
                    "primary_ref": ONCALL_PRIMARY,
                    "primary_endpoint": PAGER_PRIMARY_PHONE,
                },
            )
            self.assertEqual(r_roster.status_code, 200, r_roster.text)

            drafted = assess_and_draft(
                conn,
                tenant_id=TENANT_ID,
                card_id=card_id,
                entities=[space_node],
                owner_ref=DUTY_SEAT,
                now=seed_now,
                urgency="urgent",
            )
            notice_id = str(drafted["notice_id"])
            notices = approver_http.get(
                f"/api/console/cards/{card_id}/notices"
            ).json()["notices"]
            rendering_hash = next(
                n["rendering_hash"] for n in notices if n["notice_id"] == notice_id
            )
            r_approve = approver_http.post(
                f"/api/console/notices/{notice_id}/approve",
                json={
                    "reason": "fictional wing power outage notice for comparison",
                    "rendering_hash": rendering_hash,
                },
            )
            self.assertEqual(r_approve.status_code, 200, r_approve.text)

        # Closed local loopback fake SMS + email HTTP wires.
        sms_fake = FakeProvider(
            account=FAKE_SMS_ACCOUNT,
            secret=FAKE_SMS_SECRET,
            sender=FAKE_SMS_SENDER,
            fates={
                MEMBER_HN_FAIL_PHONE: {"fate": "refuse"},
                MEMBER_ORD_FAIL_PHONE: {"fate": "refuse"},
                PAGER_PRIMARY_PHONE: {"fate": "accept"},
            },
        )
        self.addCleanup(sms_fake.stop)
        email_server = _LoopbackEmailServer()
        self.addCleanup(email_server.stop)
        sms_adapter = TwilioShapedSms(
            port=sms_fake.port,
            account=FAKE_SMS_ACCOUNT,
            secret=FAKE_SMS_SECRET,
            sender=FAKE_SMS_SENDER,
            connect_seconds=0.5,
            total_seconds=2.0,
        )
        email_adapter = _LoopbackFakeEmailWire(email_server.port)

        beat_clock = conn.execute("SELECT now()").fetchone()[0]
        beat1 = worker.beat(
            conn,
            tenant_id=TENANT_ID,
            adapter=sms_adapter,
            email_adapter=email_adapter,
            window_at=_daytime,
            now=beat_clock,
            send_clock=beat_clock,
        )
        for organ in ("lifecycle", "dispatch", "last_inch", "page", "page_delivery"):
            self.assertNotIn(organ, beat1["errors"], beat1["errors"])
        self.assertEqual(beat1["page"].get("high_need_pages"), 1, beat1)
        self.assertEqual(beat1["page_delivery"].get("accepted"), 1, beat1["page_delivery"])

        if advance_to_manual_required:
            db_util.step_clock(35 * 60, conn)
            self.addCleanup(db_util.reset_clock, conn)
            beat_clock_2 = conn.execute("SELECT now()").fetchone()[0]
            sw = paging.sweep_pages(
                conn, tenant_id=TENANT_ID, window_at=_daytime, now=beat_clock_2
            )
            self.assertEqual(sw["stale_pages"], 1, sw)
            esc = page_delivery.escalate_due(conn, tenant_id=TENANT_ID)
            self.assertEqual(esc.get("manual"), 1, esc)

        # Confirm exact seeded DB rows + wire traffic strictly on loopback.
        tasks = conn.execute(
            "SELECT task_id::text, member_ref, high_need, reason, resolved_at "
            "FROM spine.restore_reach_tasks WHERE tenant_id = %s "
            "ORDER BY high_need DESC, opened_at ASC",
            (TENANT_ID,),
        ).fetchall()
        self.assertEqual(len(tasks), 2, tasks)
        hn_task_id, hn_ref_db, hn_flag, _, hn_res = tasks[0]
        ord_task_id, ord_ref_db, ord_flag, _, ord_res = tasks[1]
        self.assertEqual((hn_ref_db, hn_flag, hn_res), (hn_member_ref, True, None))
        self.assertEqual((ord_ref_db, ord_flag, ord_res), (ord_member_ref, False, None))

        pages = conn.execute(
            "SELECT p.page_id::text, p.subject_kind, p.subject_id::text, p.contact_ref, "
            "p.acked_at, p.stale_sealed_at, d.phase, d.manual_required_at "
            "FROM spine.pages p "
            "LEFT JOIN spine.page_deliveries d "
            "  ON d.tenant_id = p.tenant_id AND d.page_id = p.page_id "
            "WHERE p.tenant_id = %s",
            (TENANT_ID,),
        ).fetchall()
        self.assertEqual(len(pages), 1, pages)
        page_id, skind, sid, contact_ref, acked_at, stale_at, phase, manual_at = pages[0]
        self.assertEqual(skind, "restore_reach_high_need")
        self.assertEqual(sid, hn_task_id)
        self.assertEqual(contact_ref, ONCALL_PRIMARY)
        self.assertIsNone(acked_at)
        if advance_to_manual_required:
            self.assertIsNotNone(stale_at)
            self.assertEqual(phase, "manual_required")
            self.assertIsNotNone(manual_at)
        else:
            self.assertIsNone(stale_at)
            self.assertIsNone(manual_at)

        # Authenticate Chrome as `r-okafor` via real session login cookie BEFORE opening compare window.
        with httpx.Client(base_url=self._server.base_url, timeout=10.0) as op_http:
            r_op = op_http.post(
                "/api/console/session/login",
                json={"handle": ONCALL_PRIMARY, "password": SANDBOX_PW},
            )
            self.assertEqual(r_op.status_code, 200, r_op.text)
            self.assertGreater(len(op_http.cookies), 0)
            self._chrome.send("Network.clearBrowserCookies")
            for name, value in op_http.cookies.items():
                self._chrome.send(
                    "Network.setCookie",
                    {
                        "name": name,
                        "value": value,
                        "url": self._server.base_url,
                        "httpOnly": True,
                        "sameSite": "Lax",
                    },
                )

        return {
            "conn": conn,
            "card_id": card_id,
            "notice_id": notice_id,
            "hn_task_id": hn_task_id,
            "ord_task_id": ord_task_id,
            "page_id": page_id,
            "sms_received": len(sms_fake.rows()),
            "email_received": len(email_server.received),
        }

    def _open_console_and_start_zero_activation_window(self, seeded: dict) -> None:
        self._chrome.network_requests.clear()
        self._chrome.console_errors.clear()
        self._ledger.start_compare_window()
        self.addCleanup(self._ledger.stop_compare_window)
        hn_task = seeded["hn_task_id"]
        page_id = seeded["page_id"]
        ready_js = (
            f"Boolean(document.getElementById('esc-who-{hn_task}') "
            f"&& document.getElementById('ack-page-{page_id}') "
            f"&& document.querySelector('section.escalations .esccard') "
            f"&& document.querySelector('section.dispatch .esccard'))"
        )
        self._chrome.navigate_and_wait(f"{self._server.base_url}/console", ready_js)

    def _apply_css_arm(self, arm_css: str | None, *, spaced: bool) -> None:
        self._chrome.eval_js(_set_style_js("private-compare-css", arm_css))
        self._chrome.eval_js(
            _set_style_js("private-wcag-spacing", WCAG_1412_SPACING_CSS if spaced else None)
        )
        self._reset_focus_to_top()

    def _reset_focus_to_top(self) -> None:
        self._chrome.eval_js(
            "(() => {"
            "  const surface = document.querySelector('.console .surface');"
            "  if (surface) { surface.scrollLeft = 0; surface.scrollTop = 0; }"
            "  window.scrollTo(0, 0);"
            "  const main = document.querySelector('main.console') || document.body;"
            "  const hadTab = main.hasAttribute('tabindex');"
            "  const prevTab = main.getAttribute('tabindex');"
            "  main.setAttribute('tabindex', '-1');"
            "  main.focus({ preventScroll: true });"
            "  if (hadTab) main.setAttribute('tabindex', prevTab);"
            "  else main.removeAttribute('tabindex');"
            "  const sel = window.getSelection(); if (sel) sel.removeAllRanges();"
            "  return true;"
            "})()"
        )
        self._chrome.wait_frames(2)

    def _assert_zero_activation_and_isolation(self, conn) -> None:
        self.assertEqual(
            self._ledger.mutating_during_compare(),
            [],
            "mutating HTTP request occurred during read-only comparison",
        )
        self.assertEqual(
            self._ledger.forbidden_console_mutations_ever(),
            [],
            "mutating request hit /api/console/pages/* or /api/console/escalations/*",
        )
        [(acked_pages,)] = conn.execute(
            "SELECT count(*) FROM spine.pages WHERE acked_at IS NOT NULL"
        ).fetchall()
        [(resolved_tasks,)] = conn.execute(
            "SELECT count(*) FROM spine.restore_reach_tasks WHERE resolved_at IS NOT NULL"
        ).fetchall()
        [(acked_holders,)] = conn.execute(
            "SELECT count(*) FROM spine.last_inch_holders WHERE acked_at IS NOT NULL"
        ).fetchall()
        [(ai_runs,)] = conn.execute("SELECT count(*) FROM spine.ai_runs").fetchall()
        self.assertEqual(acked_pages, 0, "spine.pages.acked_at must stay NULL")
        self.assertEqual(
            resolved_tasks, 0, "spine.restore_reach_tasks.resolved_at must stay NULL"
        )
        self.assertEqual(
            acked_holders, 0, "spine.last_inch_holders.acked_at must stay NULL"
        )
        self.assertEqual(ai_runs, 0, "spine.ai_runs must have 0 rows")

        external = [
            req
            for req in self._chrome.network_requests
            if not (
                req["url"].startswith(f"http://127.0.0.1:{self._server.port}/")
                or req["url"].startswith("data:")
                or req["url"] == "about:blank"
            )
        ]
        self.assertEqual(external, [], f"unexpected non-loopback requests: {external}")
        self.assertEqual(
            self._chrome.console_errors,
            [],
            f"unexpected JS exceptions: {self._chrome.console_errors}",
        )

    def _tab_until_id(self, target_id: str, max_steps: int = 80) -> tuple[int, dict]:
        for step in range(1, max_steps + 1):
            self._chrome.press_tab()
            info = self._chrome.eval_js(_MEASURE_FOCUS_JS)
            if info.get("id") == target_id:
                return step, info
        active = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.fail(
            f"Could not reach #{target_id} via Tab within {max_steps} steps; landed on {active}"
        )

    def _measure_private_wide_control_probe(self) -> dict:
        """Explicitly labeled private DOM-only wide-control stress probes.
        Each control shape is injected ALONE inside `.console .room`, measured
        at `surface.scrollLeft = 0`, and removed immediately so controls never
        cross-contaminate each other's track width."""
        cases = (
            (
                "appealSelect",
                "appeal-outcome-wide-probe",
                '<label class="reasonlabel" for="appeal-outcome-wide-probe">Outcome probe</label>'
                '<select id="appeal-outcome-wide-probe">'
                '<option value="long">UnbrokenAppealOutcomeChoice-0123456789abcdefghijklmnopqrstuvwxyz0123456789</option>'
                "</select>",
            ),
            (
                "reasoninSelect",
                "manual-outcome-wide-probe",
                '<label class="reasonlabel" for="manual-outcome-wide-probe">Manual select probe</label>'
                '<select class="reasonin" id="manual-outcome-wide-probe">'
                '<option value="long">UnbrokenManualFallbackOption-0123456789abcdefghijklmnopqrstuvwxyz0123456789</option>'
                "</select>",
            ),
            (
                "wideFillButton",
                "wide-fill-probe",
                '<div class="actrow">'
                '<button type="button" class="fill" id="wide-fill-probe">'
                "AcknowledgeUnbrokenLongActionLabelWithoutSpaces0123456789"
                "</button></div>",
            ),
            (
                "wideQuietButton",
                "wide-quiet-probe",
                '<div class="actrow">'
                '<button type="button" class="quiet" id="wide-quiet-probe">'
                "CancelUnbrokenLongLateralActionLabelWithoutSpaces0123456789"
                "</button></div>",
            ),
            (
                "untargetedSelect",
                "untargeted-wide-select",
                '<label class="reasonlabel" for="untargeted-wide-select">Untargeted select probe</label>'
                '<select id="untargeted-wide-select">'
                '<option value="long">UnbrokenUntargetedSelectOption-0123456789abcdefghijklmnopqrstuvwxyz0123456789</option>'
                "</select>",
            ),
        )
        results: dict[str, dict] = {}
        for key, ctrl_id, inner_html in cases:
            self._reset_focus_to_top()
            probe_js = f"""
            (() => {{
              const round2 = (v) => Math.round(v * 100) / 100;
              const room = document.querySelector('.console .room');
              const surface = document.querySelector('.console .surface');
              surface.scrollLeft = 0;
              const host = document.createElement('section');
              host.id = 'private-dom-wide-probe-host';
              host.setAttribute('data-private-dom-probe', 'wide-control');
              host.className = 'dispatch';
              host.innerHTML =
                '<div class="card esccard" id="private-probe-card">' +
                '<div class="escwhat">private synthetic dom probe · wide control</div>' +
                '<div class="esc"><div class="escact">' +
                {json.dumps(inner_html)} +
                '</div></div></div>';
              room.appendChild(host);
              void host.offsetWidth;

              const vpW = window.innerWidth;
              const sr = surface.getBoundingClientRect();
              const scs = getComputedStyle(surface);
              const surfClipRight = sr.right - (parseFloat(scs.borderRightWidth) || 0);
              const surfContentRight = surfClipRight - (parseFloat(scs.paddingRight) || 0);

              const m = (id) => {{
                const el = document.getElementById(id);
                const r = el.getBoundingClientRect();
                const cs = getComputedStyle(el);
                return {{
                  width: round2(r.width),
                  height: round2(r.height),
                  left: round2(r.left),
                  right: round2(r.right),
                  scrollWidth: el.scrollWidth,
                  clientWidth: el.clientWidth,
                  selfClipXPx: round2(Math.max(0, el.scrollWidth - el.clientWidth)),
                  rightOverflowSurfacePx: round2(Math.max(0, r.right - surfClipRight)),
                  rightOverflowContentPx: round2(Math.max(0, r.right - surfContentRight)),
                  rightOverflowVpPx: round2(Math.max(0, r.right - vpW)),
                  clippedBySurface: r.right > surfClipRight + 0.5,
                  computed: {{
                    width: cs.width,
                    maxWidth: cs.maxWidth,
                    minHeight: cs.minHeight,
                    whiteSpace: cs.whiteSpace,
                    overflowWrap: cs.overflowWrap,
                    fieldSizing: cs.fieldSizing || null,
                    padding: cs.padding,
                    fontSize: cs.fontSize,
                  }},
                }};
              }};

              const out = {{
                docOverflowPx: round2(Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)),
                surfaceOverflowPx: round2(Math.max(0, surface.scrollWidth - surface.clientWidth)),
                card: m('private-probe-card'),
                control: m({json.dumps(ctrl_id)}),
              }};
              host.remove();
              return out;
            }})()
            """
            results[key] = self._chrome.eval_js(probe_js)
            self.assertIsNone(
                self._chrome.eval_js("document.getElementById('private-dom-wide-probe-host')")
            )
        return results

    def _measure_keyboard_confirmsteps(self, seeded: dict) -> dict:
        """Real CDP Tab/Shift+Tab/Enter/Escape traversal on Escalations and Dispatch.
        Zero .click(), zero Space hold, zero Confirm activation."""
        hn_task = seeded["hn_task_id"]
        page_id = seeded["page_id"]
        walk_id = f"walk-{hn_task}"
        close_id = f"close-{hn_task}"
        close_confirm_id = f"close-{hn_task}-confirm"
        ack_id = f"ack-page-{page_id}"
        ack_confirm_id = f"ack-page-{page_id}-confirm"
        manual_select_id = f"manual-outcome-{page_id}"

        self._reset_focus_to_top()
        walk_steps, walk_focus = self._tab_until_id(walk_id)
        # Shift+Tab back and Tab forward to verify zero keyboard trap on input.
        self._chrome.press_tab(shift=True)
        prev_focus = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertNotEqual(prev_focus.get("id"), walk_id, "keyboard trap on walk input")
        self._chrome.press_tab()
        self.assertEqual(self._chrome.eval_js("document.activeElement.id"), walk_id)

        # Enter fictional non-submitted draft reason via real CDP keyboard input.
        self._chrome.insert_text("fictional draft walk note")
        self._chrome.press_tab()
        close_focus = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertEqual(close_focus.get("id"), close_id)

        # Shift+Tab back to input, Tab back to close button (zero keyboard trap).
        self._chrome.press_tab(shift=True)
        self.assertEqual(self._chrome.eval_js("document.activeElement.id"), walk_id)
        self._chrome.press_tab()
        self.assertEqual(self._chrome.eval_js("document.activeElement.id"), close_id)

        # Enter opens Escalations .confirmstep (0 POSTs).
        self._chrome.press_enter()
        close_cstep_focus = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertIn("confirmstep", close_cstep_focus.get("cls", ""))
        close_cstep_dom = self._chrome.eval_js(_MEASURE_JS)

        self._chrome.press_tab()
        close_confirm_focus = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertEqual(close_confirm_focus.get("id"), close_confirm_id)

        self._chrome.press_tab()
        close_cancel_focus = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertEqual(close_cancel_focus.get("text"), "Cancel")

        # Shift+Tab back to Confirm (zero trap), then Escape dismisses (0 POSTs).
        self._chrome.press_tab(shift=True)
        self.assertEqual(self._chrome.eval_js("document.activeElement.id"), close_confirm_id)
        self._chrome.press_escape()
        close_after_esc = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertEqual(close_after_esc.get("id"), close_id)
        self.assertIsNone(
            self._chrome.eval_js("document.querySelector('section.escalations .confirmstep')")
        )

        # Clear draft text via keyboard Backspace so Escalations returns to resting state.
        self._chrome.press_tab(shift=True)
        self.assertEqual(self._chrome.eval_js("document.activeElement.id"), walk_id)
        self._chrome.eval_js(
            f"document.getElementById({walk_id!r}).select()"
        )
        self._chrome.press_key("Backspace", "Backspace", 8)
        self.assertTrue(
            self._chrome.eval_js(f"document.getElementById({close_id!r}).disabled")
        )

        # Continue Tabbing from walk input down to Dispatch #ack-page-{page_id}.
        ack_steps_from_walk, ack_focus = self._tab_until_id(ack_id)
        self._chrome.press_tab(shift=True)
        before_ack = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertNotEqual(before_ack.get("id"), ack_id, "keyboard trap on ack-page")
        self._chrome.press_tab()
        self.assertEqual(self._chrome.eval_js("document.activeElement.id"), ack_id)

        # Enter opens Dispatch .confirmstep (0 POSTs).
        self._chrome.press_enter()
        ack_cstep_focus = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertIn("confirmstep", ack_cstep_focus.get("cls", ""))
        ack_cstep_dom = self._chrome.eval_js(_MEASURE_JS)

        self._chrome.press_tab()
        ack_confirm_focus = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertEqual(ack_confirm_focus.get("id"), ack_confirm_id)

        self._chrome.press_tab()
        ack_cancel_focus = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertEqual(ack_cancel_focus.get("text"), "Cancel")

        self._chrome.press_tab(shift=True)
        self.assertEqual(self._chrome.eval_js("document.activeElement.id"), ack_confirm_id)
        self._chrome.press_escape()
        ack_after_esc = self._chrome.eval_js(_MEASURE_FOCUS_JS)
        self.assertEqual(ack_after_esc.get("id"), ack_id)
        self.assertIsNone(
            self._chrome.eval_js("document.querySelector('section.dispatch .confirmstep')")
        )

        manual_focus = None
        if self._chrome.eval_js(f"Boolean(document.getElementById({manual_select_id!r}))"):
            self._chrome.press_tab()
            manual_focus = self._chrome.eval_js(_MEASURE_FOCUS_JS)
            self.assertEqual(manual_focus.get("id"), manual_select_id)
            self._chrome.press_tab(shift=True)
            self.assertEqual(self._chrome.eval_js("document.activeElement.id"), ack_id)

        return {
            "walk_steps": walk_steps,
            "walk_focus": walk_focus,
            "close_focus": close_focus,
            "close_cstep_focus": close_cstep_focus,
            "close_cstep_confirm_focus": close_confirm_focus,
            "close_cstep_cancel_focus": close_cancel_focus,
            "close_cstep_overlaps": close_cstep_dom["overlaps"]["escalations"],
            "close_cstep_box": close_cstep_dom["escRows"][0]["confirmStep"],
            "close_cstep_surface_clip": close_cstep_dom["surfaceClipping"]["escalations"],
            "ack_steps_from_walk": ack_steps_from_walk,
            "ack_focus": ack_focus,
            "ack_cstep_focus": ack_cstep_focus,
            "ack_cstep_confirm_focus": ack_confirm_focus,
            "ack_cstep_cancel_focus": ack_cancel_focus,
            "ack_cstep_overlaps": ack_cstep_dom["overlaps"]["dispatch"],
            "ack_cstep_box": ack_cstep_dom["pageRows"][0]["confirmStep"],
            "ack_cstep_surface_clip": ack_cstep_dom["surfaceClipping"]["dispatch"],
            "manual_select_focus": manual_focus,
        }

    # ── Tests ────────────────────────────────────────────────────────────────
    def test_short_ref_control_three_arm_css_comparison(self):
        """Short-ref control (comparable to baseline 67485f7f): high-need short
        ref + ordinary short ref + 1 unanswered restore_reach_high_need page."""
        seeded = self._seed_fresh_campus_scenario(
            hn_member_ref=SHORT_HN_REF,
            ord_member_ref=SHORT_ORD_REF,
            advance_to_manual_required=False,
        )
        self.assertGreaterEqual(seeded["sms_received"], 3)
        self.assertEqual(seeded["email_received"], 1)
        self._open_console_and_start_zero_activation_window(seeded)

        matrix: dict[str, dict] = {}
        for vp_name, (vw, vh), spaced in (
            ("320x568_default", (320, 568), False),
            ("320x568_spaced", (320, 568), True),
            ("1280x800_default", (1280, 800), False),
        ):
            self._chrome.set_viewport(vw, vh)
            matrix[vp_name] = {}
            for arm_name, arm_css in CSS_ARMS:
                self._apply_css_arm(arm_css, spaced=spaced)
                snap = self._chrome.eval_js(_MEASURE_JS)
                self.assertTrue(snap["fieldSizingSupported"])
                self.assertEqual(len(snap["escRows"]), 2)
                self.assertEqual(len(snap["pageRows"]), 1)
                self.assertEqual(snap["escRows"][0]["referenceWho"]["text"], SHORT_HN_REF)
                self.assertEqual(snap["escRows"][1]["referenceWho"]["text"], SHORT_ORD_REF)
                self.assertEqual(snap["pageRows"][0]["dutyWho"]["text"], "restore_reach_high_need")
                matrix[vp_name][arm_name] = snap

        # Assert short-ref control behavior (separating length from spacing effects).
        for arm_name, _ in CSS_ARMS:
            s_def = matrix["320x568_default"][arm_name]
            self.assertEqual(s_def["docOverflowPx"], 0.0)
            self.assertEqual(s_def["surfaceOverflowPx"], 0.0)
            self.assertEqual(s_def["surfaceInnerWidth"], 254.0)
            self.assertEqual(s_def["escalationsCard"]["rect"]["width"], 254.0)
            self.assertEqual(s_def["dispatchPageCard"]["rect"]["width"], 254.0)
            self.assertEqual(s_def["overlaps"]["escalations"]["total"], 0)
            self.assertEqual(s_def["overlaps"]["dispatch"]["total"], 0)
            self.assertEqual(s_def["surfaceClipping"]["room"]["clipped"], [])
            self.assertEqual(s_def["surfaceClipping"]["room"]["gutterSpill"], [])

        # Under WCAG 1.4.12 spacing at 320px, even short refs + `restore_reach_high_need`
        # spill into `.surface`'s 32px right padding gutter in baseline; both CSS arms cure it.
        base_sp = matrix["320x568_spaced"]["baseline"]
        self.assertEqual(base_sp["docOverflowPx"], 0.0)
        self.assertEqual(base_sp["surfaceOverflowPx"], 0.0)
        self.assertGreater(base_sp["escalationsCard"]["rect"]["width"], 254.0)
        self.assertGreater(base_sp["dispatchPageCard"]["rect"]["width"], 254.0)
        self.assertGreater(len(base_sp["surfaceClipping"]["escalations"]["gutterSpill"]), 0)
        self.assertGreater(len(base_sp["surfaceClipping"]["dispatch"]["gutterSpill"]), 0)
        for arm_name in ("first_rule_only", "full_controls_css"):
            arm_sp = matrix["320x568_spaced"][arm_name]
            self.assertEqual(arm_sp["docOverflowPx"], 0.0)
            self.assertEqual(arm_sp["surfaceOverflowPx"], 0.0)
            self.assertEqual(arm_sp["escalationsCard"]["rect"]["width"], 254.0)
            self.assertEqual(arm_sp["dispatchPageCard"]["rect"]["width"], 254.0)
            self.assertEqual(arm_sp["surfaceClipping"]["room"]["clipped"], [])
            self.assertEqual(arm_sp["surfaceClipping"]["room"]["gutterSpill"], [])
            self.assertGreaterEqual(arm_sp["escRows"][0]["referenceWho"]["lineCount"], 2)
            self.assertGreaterEqual(arm_sp["pageRows"][0]["dutyWho"]["lineCount"], 2)
            self.assertEqual(arm_sp["overlaps"]["escalations"]["total"], 0)
            self.assertEqual(arm_sp["overlaps"]["dispatch"]["total"], 0)

        for arm_name, _ in CSS_ARMS:
            desk = matrix["1280x800_default"][arm_name]
            self.assertEqual(desk["docOverflowPx"], 0.0)
            self.assertEqual(desk["surfaceOverflowPx"], 0.0)
            self.assertEqual(desk["surfaceClipping"]["room"]["clipped"], [])
            self.assertEqual(desk["overlaps"]["escalations"]["total"], 0)
            self.assertEqual(desk["overlaps"]["dispatch"]["total"], 0)

        if os.environ.get("COMPARE_DUMP_JSON") == "1":
            print("\n=== SHORT_REF_CONTROL_JSON ===", flush=True)
            print(json.dumps(matrix), flush=True)

        self._assert_zero_activation_and_isolation(seeded["conn"])

    def test_long_64char_ref_keyboard_confirmstep_and_wide_control_three_arm_comparison(self):
        """Primary 3-arm comparison: 64-char unbroken member_ref + manual_required
        unanswered page + real CDP keyboard .confirmstep + wide-control probe."""
        seeded = self._seed_fresh_campus_scenario(
            hn_member_ref=LONG_64_HN_REF,
            ord_member_ref=SHORT_ORD_REF,
            advance_to_manual_required=True,
        )
        self.assertGreaterEqual(seeded["sms_received"], 3)
        self.assertEqual(seeded["email_received"], 1)
        self._open_console_and_start_zero_activation_window(seeded)

        report: dict[str, dict] = {"layout": {}, "keyboard": {}, "wide_probe": {}}

        for vp_name, (vw, vh), spaced in (
            ("320x568_default", (320, 568), False),
            ("320x568_spaced", (320, 568), True),
            ("1280x800_default", (1280, 800), False),
        ):
            self._chrome.set_viewport(vw, vh)
            report["layout"][vp_name] = {}
            report["keyboard"][vp_name] = {}
            report["wide_probe"][vp_name] = {}
            for arm_name, arm_css in CSS_ARMS:
                self._apply_css_arm(arm_css, spaced=spaced)
                snap = self._chrome.eval_js(_MEASURE_JS)
                # Confirm injected <style id="private-compare-css"> follows Vite stylesheet.
                if arm_css is not None:
                    styles = snap["headStyles"]
                    vite_idx = next(
                        i for i, s in enumerate(styles) if s["tag"] == "link" and s["href"]
                    )
                    cmp_idx = next(
                        i for i, s in enumerate(styles) if s["id"] == "private-compare-css"
                    )
                    self.assertGreater(cmp_idx, vite_idx)

                self.assertEqual(len(snap["escRows"]), 2)
                self.assertEqual(len(snap["pageRows"]), 1)
                self.assertEqual(snap["escRows"][0]["referenceWho"]["text"], LONG_64_HN_REF)
                self.assertEqual(snap["escRows"][1]["referenceWho"]["text"], SHORT_ORD_REF)
                self.assertTrue(snap["pageRows"][0]["isStale"])
                self.assertIsNotNone(snap["pageRows"][0]["manualSelect"])
                report["layout"][vp_name][arm_name] = snap

                # Real CDP keyboard navigation + .confirmstep measurement (0 POSTs).
                report["keyboard"][vp_name][arm_name] = self._measure_keyboard_confirmsteps(
                    seeded
                )

                # Explicitly labeled private DOM-only wide-control stress probe (removed immediately).
                report["wide_probe"][vp_name][arm_name] = (
                    self._measure_private_wide_control_probe()
                )

        # ── Assert narrow 320x568 findings (default & WCAG 1.4.12 spaced) ────
        for vp_name in ("320x568_default", "320x568_spaced"):
            base_l = report["layout"][vp_name]["baseline"]
            base_k = report["keyboard"][vp_name]["baseline"]
            # Baseline masks severe inner `.surface` clipping behind `docOverflowPx == 0`.
            self.assertEqual(base_l["surfaceOverflowStyle"], "hidden")
            self.assertEqual(base_l["docOverflowPx"], 0.0)
            self.assertGreater(base_l["surfaceOverflowPx"], 100.0)
            self.assertGreater(base_l["escalationsCard"]["rect"]["width"], 380.0)
            self.assertGreater(base_l["dispatchPageCard"]["rect"]["width"], 380.0)
            self.assertTrue(base_l["escRows"][0]["referenceWho"]["clippedBySurface"])
            self.assertGreater(base_l["escRows"][0]["referenceWho"]["rightOverflowSurfacePx"], 90.0)
            self.assertTrue(base_l["pageRows"][0]["referenceSubject"]["clippedBySurface"])
            self.assertTrue(base_l["pageRows"][0]["ackButton"]["clippedBySurface"])
            self.assertTrue(base_l["pageRows"][0]["manualSelect"]["clippedBySurface"])
            self.assertGreater(len(base_l["surfaceClipping"]["escalations"]["clipped"]), 0)
            self.assertGreater(len(base_l["surfaceClipping"]["dispatch"]["clipped"]), 0)
            # Baseline keyboard focus triggers hidden horizontal scroll inside `.surface` and clips outlines.
            self.assertGreater(base_k["walk_focus"]["surfaceScrollLeft"], 0.0)
            self.assertTrue(base_k["walk_focus"]["outlineClippedBySurface"])
            self.assertTrue(base_k["close_focus"]["outlineClippedBySurface"])
            self.assertTrue(base_k["ack_focus"]["outlineClippedBySurface"])
            self.assertTrue(base_k["manual_select_focus"]["outlineClippedBySurface"])

            # Both `first_rule_only` and `full_controls_css` cure all real Escalations/Dispatch clipping.
            for arm_name in ("first_rule_only", "full_controls_css"):
                lay = report["layout"][vp_name][arm_name]
                kb = report["keyboard"][vp_name][arm_name]
                self.assertEqual(lay["docOverflowPx"], 0.0)
                self.assertEqual(lay["surfaceOverflowPx"], 0.0)
                self.assertEqual(lay["surfaceScrollLeft"], 0.0)
                self.assertEqual(lay["roomOverflowWrap"], "anywhere")
                self.assertEqual(lay["escalationsCard"]["rect"]["width"], 254.0)
                self.assertEqual(lay["dispatchPageCard"]["rect"]["width"], 254.0)
                self.assertEqual(lay["surfaceClipping"]["escalations"]["clipped"], [])
                self.assertEqual(lay["surfaceClipping"]["dispatch"]["clipped"], [])
                self.assertEqual(lay["surfaceClipping"]["room"]["clipped"], [])
                self.assertEqual(lay["surfaceClipping"]["room"]["gutterSpill"], [])
                self.assertEqual(lay["overlaps"]["escalations"]["total"], 0)
                self.assertEqual(lay["overlaps"]["dispatch"]["total"], 0)
                self.assertEqual(kb["close_cstep_overlaps"]["total"], 0)
                self.assertEqual(kb["ack_cstep_overlaps"]["total"], 0)
                self.assertEqual(kb["close_cstep_surface_clip"]["clipped"], [])
                self.assertEqual(kb["ack_cstep_surface_clip"]["clipped"], [])
                # Reference, Time, Duty, Action readability checks.
                hn_row = lay["escRows"][0]
                ord_row = lay["escRows"][1]
                pg_row = lay["pageRows"][0]
                self.assertGreaterEqual(hn_row["referenceWho"]["lineCount"], 4)
                for item in (
                    hn_row["dutyKicker"],
                    hn_row["referenceWho"],
                    hn_row["dutyWhy"],
                    hn_row["noticeMeta"],
                    hn_row["holderMeta"],
                    hn_row["walkInput"],
                    hn_row["closeButton"],
                    ord_row["dutyKicker"],
                    ord_row["referenceWho"],
                    pg_row["dutyKicker"],
                    pg_row["dutyWho"],
                    pg_row["referenceSubject"],
                    pg_row["meta"],
                    pg_row["attempts"],
                    pg_row["ackButton"],
                    pg_row["manualSelect"],
                ):
                    self.assertFalse(item["clippedBySurface"], (vp_name, arm_name, item["cls"]))
                    self.assertEqual(item["rightOverflowSurfacePx"], 0.0)
                    self.assertEqual(item["rightOverflowVpPx"], 0.0)
                    self.assertFalse(item["selfClipX"])
                    self.assertEqual(item["lineOverlaps"], 0)
                # Every real CDP keyboard focus target has full 4-side outline inside `.surface` and viewport.
                self.assertEqual(kb["walk_steps"], 1)
                self.assertEqual(kb["ack_steps_from_walk"], 2)
                for fkey in (
                    "walk_focus",
                    "close_focus",
                    "close_cstep_focus",
                    "close_cstep_confirm_focus",
                    "close_cstep_cancel_focus",
                    "ack_focus",
                    "ack_cstep_focus",
                    "ack_cstep_confirm_focus",
                    "ack_cstep_cancel_focus",
                    "manual_select_focus",
                ):
                    f = kb[fkey]
                    self.assertTrue(f["focusVisible"], (vp_name, arm_name, fkey))
                    self.assertEqual(f["outlineStyle"], "solid")
                    self.assertEqual(f["outlineWidth"], 2.0)
                    self.assertEqual(f["outlineOffset"], 2.0)
                    self.assertEqual(f["surfaceScrollLeft"], 0.0)
                    self.assertFalse(f["outlineClippedBySurface"], (vp_name, arm_name, fkey, f["clipSurface"]))
                    self.assertTrue(f["outlineInVp"], (vp_name, arm_name, fkey, f["clipVp"]))
                    self.assertTrue(f["elInVp"], (vp_name, arm_name, fkey))
                    self.assertTrue(f["hitOk"], (vp_name, arm_name, fkey))

            # Measurable deltas between `first_rule_only` and `full_controls_css` on real controls.
            fr_l = report["layout"][vp_name]["first_rule_only"]
            fc_l = report["layout"][vp_name]["full_controls_css"]
            fr_k = report["keyboard"][vp_name]["first_rule_only"]
            fc_k = report["keyboard"][vp_name]["full_controls_css"]
            self.assertEqual(fr_l["escalationsCard"]["computed"]["padding"], "16px 18px")
            self.assertEqual(fc_l["escalationsCard"]["computed"]["padding"], "14px 15px")
            self.assertEqual(fr_k["ack_cstep_box"]["computed"]["display"], "block")
            self.assertEqual(fc_k["ack_cstep_box"]["computed"]["display"], "grid")
            self.assertEqual(fc_k["ack_cstep_box"]["computed"]["padding"], "6px")
            self.assertLess(fr_k["ack_cstep_cancel_focus"]["rect"]["height"], 44.0)
            self.assertGreaterEqual(fc_k["ack_cstep_cancel_focus"]["rect"]["height"], 44.0)
            self.assertLess(fr_k["close_cstep_cancel_focus"]["rect"]["height"], 44.0)
            self.assertGreaterEqual(fc_k["close_cstep_cancel_focus"]["rect"]["height"], 44.0)
            self.assertEqual(fr_l["pageRows"][0]["manualSelect"]["computed"]["fieldSizing"], "fixed")
            self.assertEqual(fc_l["pageRows"][0]["manualSelect"]["computed"]["fieldSizing"], "content")
            self.assertEqual(fc_l["pageRows"][0]["manualSelect"]["computed"]["whiteSpace"], "normal")
            # `controls.css` omits `min-height: 44px` on `select.reasonin` (stays 40px).
            self.assertEqual(fc_l["pageRows"][0]["manualSelect"]["rect"]["height"], 40.0)

            # Isolated private wide-control stress probes at 320x568.
            wp_base = report["wide_probe"][vp_name]["baseline"]
            wp_fr = report["wide_probe"][vp_name]["first_rule_only"]
            wp_fc = report["wide_probe"][vp_name]["full_controls_css"]

            # 1) `select[id^="appeal-outcome-"]`: baseline & first_rule_only BOTH clip; full_controls_css cures.
            for failing in (wp_base["appealSelect"], wp_fr["appealSelect"]):
                self.assertEqual(failing["docOverflowPx"], 0.0)
                self.assertGreaterEqual(failing["surfaceOverflowPx"], 340.0)
                self.assertTrue(failing["control"]["clippedBySurface"])
                self.assertGreaterEqual(failing["control"]["rightOverflowSurfacePx"], 320.0)
                self.assertEqual(failing["control"]["computed"]["fieldSizing"], "fixed")
                self.assertEqual(failing["control"]["computed"]["whiteSpace"], "pre")
            self.assertEqual(wp_fc["appealSelect"]["surfaceOverflowPx"], 0.0)
            self.assertFalse(wp_fc["appealSelect"]["control"]["clippedBySurface"])
            self.assertEqual(wp_fc["appealSelect"]["control"]["width"], 224.0)
            self.assertGreaterEqual(wp_fc["appealSelect"]["control"]["height"], 70.0)
            self.assertEqual(wp_fc["appealSelect"]["control"]["computed"]["minHeight"], "44px")
            self.assertEqual(wp_fc["appealSelect"]["control"]["computed"]["fieldSizing"], "content")
            self.assertEqual(wp_fc["appealSelect"]["control"]["computed"]["whiteSpace"], "normal")

            # 2) `select.reasonin`: baseline clips; first_rule_only fits box at 1 truncated line (40px);
            #    full_controls_css wraps multi-line (>= 80px) via `field-sizing: content; white-space: normal`.
            self.assertTrue(wp_base["reasoninSelect"]["control"]["clippedBySurface"])
            self.assertFalse(wp_fr["reasoninSelect"]["control"]["clippedBySurface"])
            self.assertEqual(wp_fr["reasoninSelect"]["control"]["height"], 40.0)
            self.assertEqual(wp_fr["reasoninSelect"]["control"]["computed"]["whiteSpace"], "pre")
            self.assertFalse(wp_fc["reasoninSelect"]["control"]["clippedBySurface"])
            self.assertGreaterEqual(wp_fc["reasoninSelect"]["control"]["height"], 80.0)
            self.assertEqual(wp_fc["reasoninSelect"]["control"]["computed"]["whiteSpace"], "normal")

            # 3) Wide `.fill` and `.quiet` buttons: baseline clips; BOTH first_rule_only & full_controls_css cure.
            for btn_key in ("wideFillButton", "wideQuietButton"):
                self.assertTrue(wp_base[btn_key]["control"]["clippedBySurface"])
                self.assertFalse(wp_fr[btn_key]["control"]["clippedBySurface"])
                self.assertFalse(wp_fc[btn_key]["control"]["clippedBySurface"])

            # 4) Untargeted bare `<select>`: ALL THREE arms (including full_controls_css) STILL clip
            #    behind `.console .surface { overflow: hidden; }` because `.room > *` lacks `min-width: 0`
            #    and `controls.css` omits generic `.console select`.
            for arm_wp in (wp_base, wp_fr, wp_fc):
                u = arm_wp["untargetedSelect"]
                self.assertEqual(u["docOverflowPx"], 0.0)
                self.assertGreaterEqual(u["surfaceOverflowPx"], 340.0)
                self.assertTrue(u["control"]["clippedBySurface"])

        # Default 320x568: baseline Cancel button on Dispatch is unhittable; spaced: Escalations Cancel unhittable.
        self.assertFalse(report["keyboard"]["320x568_default"]["baseline"]["ack_cstep_cancel_focus"]["hitOk"])
        self.assertFalse(report["keyboard"]["320x568_spaced"]["baseline"]["close_cstep_cancel_focus"]["hitOk"])
        # Default 320x568: full_controls_css's +6px mobile card width keeps `restore_reach_high_need` on 1 line vs 2.
        self.assertEqual(
            report["layout"]["320x568_default"]["first_rule_only"]["pageRows"][0]["dutyWho"]["lineCount"],
            2,
        )
        self.assertEqual(
            report["layout"]["320x568_default"]["full_controls_css"]["pageRows"][0]["dutyWho"]["lineCount"],
            1,
        )

        # ── Desktop 1280x800 sanity check ────────────────────────────────────
        for arm_name, _ in CSS_ARMS:
            desk = report["layout"]["1280x800_default"][arm_name]
            desk_kb = report["keyboard"]["1280x800_default"][arm_name]
            self.assertEqual(desk["docOverflowPx"], 0.0)
            self.assertEqual(desk["surfaceOverflowPx"], 0.0)
            self.assertEqual(desk["surfaceClipping"]["room"]["clipped"], [])
            self.assertEqual(desk["overlaps"]["escalations"]["total"], 0)
            self.assertEqual(desk["overlaps"]["dispatch"]["total"], 0)
            self.assertFalse(desk_kb["ack_focus"]["outlineClippedBySurface"])
            self.assertFalse(desk_kb["close_focus"]["outlineClippedBySurface"])
            self.assertTrue(desk_kb["ack_cstep_cancel_focus"]["hitOk"])
            self.assertTrue(desk_kb["close_cstep_cancel_focus"]["hitOk"])
        self.assertEqual(
            report["wide_probe"]["1280x800_default"]["full_controls_css"]["appealSelect"]["control"]["width"],
            340.0,
        )
        self.assertGreater(
            report["wide_probe"]["1280x800_default"]["first_rule_only"]["appealSelect"]["control"]["width"],
            500.0,
        )

        if os.environ.get("COMPARE_DUMP_JSON") == "1":
            print("\n=== LONG_64CHAR_REPORT_JSON ===", flush=True)
            print(json.dumps(report), flush=True)

        self._assert_zero_activation_and_isolation(seeded["conn"])


if __name__ == "__main__":
    unittest.main()
