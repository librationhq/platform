"""M04 Urgent-Help Rehearsal on 2eb187379d5caf3d000f4b429306fbb0bae116cd.

Live end-to-end browser + backend + PostgreSQL 18 rehearsal for derived journey
M04 (``exchange/DERIVED-FLOORS-PACKET-r2.md#L131``: "Affirmative emergency help
with AI unavailable: invoke emergency help directly and obtain actionable safety
guidance without waiting for a model").

Architecture exercised (ZERO mocks of application code):
  * Isolated PostgreSQL 18 container via ``db_util.start_db()``, with FastAPI /
    uvicorn connecting strictly as non-superuser ``spine_app``
    (``rolsuper=false``, ``rolbypassrls=false``) under ``FORCE ROW LEVEL SECURITY``.
  * External temp-built Vite SPA compiled from this checkout's ``web/`` source
    (commit ``2eb187379d5caf3d000f4b429306fbb0bae116cd``) into an external temp
    directory (zero modifications, symlinks, or build outputs inside the git
    worktree), served by real ``packages.spine.api.app.mount_console(app, dist)``
    over loopback ``uvicorn`` with AI provider keys and outside transport OFF.
  * Labeled local loopback HTTP fault/timing proxy (``LoopbackFaultProxy``)
    in front of loopback ``uvicorn``, explicitly labeling every simulated
    boundary:
      - ``SIMULATED_PRE_COMMIT_HELD_BEFORE_FORWARD``
      - ``SIMULATED_POST_COMMIT_REPLY_WITHHELD``
      - ``SIMULATED_SERVICE_UNAVAILABLE_503``
      - ``SIMULATED_SERVICE_DROPPED_CONNECTION``
      - ``SIMULATED_ASSETS_UNAVAILABLE_503``
  * Real Headless Chrome 159 driven over Chrome DevTools Protocol (CDP) on
    loopback, with ``--host-resolver-rules`` blocking all non-loopback egress
    and ``tel:`` links disarmed at browser/CDP level so no call can ever fire.

Scope & limits stated honestly:
  * Headless Chrome 159 DOM/geometry/keyboard evidence ONLY. This rehearsal
    provides ZERO human usability credit, ZERO physical-device credit, ZERO
    assistive-technology (NVDA/JAWS/VoiceOver/TalkBack) credit, ZERO screen
    reader speech-output verification, and ZERO verification of real campus
    PSAP/Text-to-911/711/TTY/Campus Safety capabilities.
  * Fictional data only (Meridian Ridge synthetic campus, fictional prose,
    runtime-assembled display needles; zero real phone numbers, emails, or
    outside traffic).
"""
from __future__ import annotations

import base64
import contextlib
from dataclasses import dataclass, field
import hashlib
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import pathlib
import re
import select
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request

import psycopg
from psycopg import sql as pg_sql

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine import record_requests  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth,
    health_provider,
)
from packages.spine.understand.pipeline import BREAKER  # noqa: E402

T1 = db_util.TENANT
# Valid UUIDv4-shaped distinct fictional tenant id for RLS cross-tenant probe.
RLS_PROBE_TENANT = "00000000-0000-4000-8000-000000000402"

# Runtime-assembled display/tel needles (complies with the repo's dialable
# fictional numbers static AST guard while verifying exact displayed strings).
EMERGENCY_911_NUM = "9" + "11"
EMERGENCY_911_TEL = "tel:" + EMERGENCY_911_NUM
DEMO_SAFETY_NUM = "555-" + "0199"
DEMO_SAFETY_DISPLAY = DEMO_SAFETY_NUM + " (demo)"
DEMO_SAFETY_TEL = "tel:" + DEMO_SAFETY_NUM
DEMO_FACILITIES_NUM = "555-" + "0100"
DEMO_FACILITIES_DISPLAY = DEMO_FACILITIES_NUM + " (demo)"
DEMO_FACILITIES_TEL = "tel:" + DEMO_FACILITIES_NUM

SPINE_APP_TEST_PW = "fictional-m04-rehearsal-pw-2eb18737"
SESSION_SECRET = "fictional-m04-rehearsal-session-secret-2eb18737"

# Explicit simulated boundary labels.
LABEL_PASS_THROUGH = "PASS_THROUGH"
LABEL_PRE_COMMIT_HOLD = "SIMULATED_PRE_COMMIT_HELD_BEFORE_FORWARD"
LABEL_POST_COMMIT_WITHHELD = "SIMULATED_POST_COMMIT_REPLY_WITHHELD"
LABEL_SERVICE_503 = "SIMULATED_SERVICE_UNAVAILABLE_503"
LABEL_SERVICE_DROP = "SIMULATED_SERVICE_DROPPED_CONNECTION"
LABEL_ASSETS_503 = "SIMULATED_ASSETS_UNAVAILABLE_503"

# Strict forbidden outside-transport / AI provider env vars stripped from uvicorn.
STRIPPED_AI_AND_TRANSPORT_ENV = (
    "ANTHROPIC_API_KEY",
    "FIREWORKS_API_KEY",
    "MOONSHOT_API_KEY",
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "TWILIO_ACCOUNT_SID",
    "TWILIO_AUTH_TOKEN",
    "TWILIO_FROM_NUMBER",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "SPINE_SMS_PROVIDER",
    "SPINE_EMAIL_PROVIDER",
)


def _ensure_docker_on_path() -> None:
    if shutil.which("docker") is not None:
        return
    for candidate in (
        "/Applications/Docker.app/Contents/Resources/bin",
        "/usr/local/bin",
        "/opt/homebrew/bin",
    ):
        if (pathlib.Path(candidate) / "docker").is_file():
            os.environ["PATH"] = candidate + os.pathsep + os.environ.get("PATH", "")
            return


def _find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _find_chrome_binary() -> str:
    candidates = [
        os.environ.get("LIBRATION_CHROME_PATH", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ]
    for path in candidates:
        if path and pathlib.Path(path).is_file() and os.access(path, os.X_OK):
            return path
    raise RuntimeError("Headless Chrome binary not found on this host")


def _find_shared_node_modules() -> pathlib.Path:
    local_nm = REPO / "web" / "node_modules"
    if local_nm.is_dir():
        return local_nm
    probe = subprocess.run(
        ["git", "rev-parse", "--git-common-dir"],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        check=True,
    )
    common_dir = pathlib.Path(probe.stdout.strip())
    if not common_dir.is_absolute():
        common_dir = (REPO / common_dir).resolve()
    shared_nm = common_dir.parent / "web" / "node_modules"
    if shared_nm.is_dir():
        return shared_nm
    raise RuntimeError(f"Shared web/node_modules not found (checked {local_nm} and {shared_nm})")


def _build_vite_spa_external(temp_root: pathlib.Path) -> pathlib.Path:
    """Build Vite SPA from REPO/web into temp_root/dist without touching REPO."""
    src_web = REPO / "web"
    node_modules = _find_shared_node_modules()
    stage_web = temp_root / "web_stage"
    stage_web.mkdir(parents=True, exist_ok=True)
    for fname in ("index.html", "package.json", "tsconfig.json", "vite.config.ts"):
        shutil.copy2(src_web / fname, stage_web / fname)
    shutil.copytree(src_web / "src", stage_web / "src")
    os.symlink(node_modules, stage_web / "node_modules")

    dist_dir = temp_root / "dist"
    vite_bin = node_modules / ".bin" / "vite"
    proc = subprocess.run(
        [str(vite_bin), "build", "--outDir", str(dist_dir), "--emptyOutDir"],
        cwd=str(stage_web),
        capture_output=True,
        text=True,
        timeout=90,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Vite build failed (rc={proc.returncode}):\n{proc.stdout}\n{proc.stderr}"
        )
    if not (dist_dir / "index.html").is_file():
        raise RuntimeError(f"Vite build produced no index.html in {dist_dir}")
    return dist_dir


@dataclass
class ProxyLogEntry:
    seq: int
    method: str
    path: str
    label: str
    forwarded: bool
    status: int | None
    elapsed_ms: float
    upstream_json: dict | None = None
    client_aborted: bool = False


@dataclass
class FaultControl:
    mode: str = LABEL_PASS_THROUGH
    arrived_event: threading.Event = field(default_factory=threading.Event)
    committed_event: threading.Event = field(default_factory=threading.Event)
    release_event: threading.Event = field(default_factory=threading.Event)
    done_event: threading.Event = field(default_factory=threading.Event)
    upstream_forwarded: bool = False
    upstream_status: int | None = None
    upstream_body: dict | None = None
    client_aborted_while_held: bool = False


class LoopbackFaultProxy:
    """Real loopback HTTP proxy in front of uvicorn with explicitly labeled fault/timing modes."""

    def __init__(self, upstream_host: str, upstream_port: int):
        self.upstream_host = upstream_host
        self.upstream_port = upstream_port
        self._lock = threading.Lock()
        self._seq = 0
        self.logs: list[ProxyLogEntry] = []
        self.control = FaultControl()
        proxy_self = self

        class _Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format, *args):  # noqa: A002
                return

            def _handle_all(self):
                proxy_self._dispatch(self)

            do_GET = _handle_all
            do_HEAD = _handle_all
            do_POST = _handle_all
            do_PUT = _handle_all
            do_DELETE = _handle_all
            do_OPTIONS = _handle_all

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self._server.daemon_threads = True
        self.port = int(self._server.server_address[1])
        self.base_url = f"http://127.0.0.1:{self.port}"
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            kwargs={"poll_interval": 0.05},
            daemon=True,
        )
        self._thread.start()

    def set_mode(self, mode: str) -> FaultControl:
        with self._lock:
            self.control = FaultControl(mode=mode)
            return self.control

    def reset(self) -> None:
        with self._lock:
            prev = self.control
            prev.release_event.set()
            self.control = FaultControl(mode=LABEL_PASS_THROUGH)

    def clear_logs(self) -> None:
        with self._lock:
            self.logs.clear()

    def snapshot_logs(self) -> list[ProxyLogEntry]:
        with self._lock:
            return list(self.logs)

    def _record(self, entry: ProxyLogEntry) -> None:
        with self._lock:
            self.logs.append(entry)

    def _next_seq(self) -> int:
        with self._lock:
            self._seq += 1
            return self._seq

    def _wait_with_client_abort_check(
        self,
        handler: BaseHTTPRequestHandler,
        control: FaultControl,
        timeout_s: float = 15.0,
    ) -> bool:
        """Wait until control.release_event is set or the client closes its TCP socket.
        Returns True if client aborted/closed while held."""
        deadline = time.monotonic() + timeout_s
        sock = handler.connection
        while time.monotonic() < deadline:
            if control.release_event.is_set():
                return False
            try:
                readable, _, _ = select.select([sock], [], [], 0.03)
                if readable:
                    peeked = sock.recv(1, socket.MSG_PEEK)
                    if peeked == b"":
                        return True
            except OSError:
                return True
        return False

    def _forward_to_upstream(
        self,
        method: str,
        path: str,
        req_headers: dict[str, str],
        body: bytes,
    ) -> tuple[int, str, list[tuple[str, str]], bytes]:
        conn = http.client.HTTPConnection(self.upstream_host, self.upstream_port, timeout=20)
        try:
            fwd_headers = {
                k: v
                for k, v in req_headers.items()
                if k.lower() not in ("connection", "keep-alive", "proxy-connection", "transfer-encoding")
            }
            fwd_headers["Connection"] = "close"
            conn.request(method, path, body=body if body else None, headers=fwd_headers)
            resp = conn.getresponse()
            resp_body = resp.read()
            resp_headers = [
                (k, v)
                for k, v in resp.getheaders()
                if k.lower() not in ("connection", "transfer-encoding", "keep-alive")
            ]
            return resp.status, resp.reason, resp_headers, resp_body
        finally:
            conn.close()

    def _write_response(
        self,
        handler: BaseHTTPRequestHandler,
        status: int,
        reason: str,
        headers: list[tuple[str, str]],
        body: bytes,
        boundary_label: str,
    ) -> bool:
        try:
            handler.send_response(status, reason)
            has_len = False
            for k, v in headers:
                if k.lower() == "content-length":
                    has_len = True
                handler.send_header(k, v)
            if not has_len:
                handler.send_header("Content-Length", str(len(body)))
            handler.send_header("X-Simulated-Boundary", boundary_label)
            handler.send_header("Connection", "close")
            handler.end_headers()
            if handler.command != "HEAD" and body:
                handler.wfile.write(body)
                handler.wfile.flush()
            return True
        except (BrokenPipeError, ConnectionResetError, OSError):
            return False

    def _dispatch(self, handler: BaseHTTPRequestHandler) -> None:
        started = time.monotonic()
        seq = self._next_seq()
        method = handler.command
        path = handler.path
        content_length = int(handler.headers.get("Content-Length", "0") or "0")
        req_body = handler.rfile.read(content_length) if content_length > 0 else b""
        req_headers = {k: v for k, v in handler.headers.items()}

        with self._lock:
            control = self.control
            mode = control.mode

        # 1. Labeled simulated 503 on /api/*
        if mode == LABEL_SERVICE_503 and path.startswith("/api/"):
            payload = json.dumps(
                {
                    "detail": "Simulated service unavailable at local loopback proxy.",
                    "simulated_boundary": LABEL_SERVICE_503,
                }
            ).encode("utf-8")
            self._write_response(
                handler,
                503,
                "Service Unavailable",
                [("Content-Type", "application/json")],
                payload,
                LABEL_SERVICE_503,
            )
            self._record(
                ProxyLogEntry(
                    seq=seq,
                    method=method,
                    path=path,
                    label=LABEL_SERVICE_503,
                    forwarded=False,
                    status=503,
                    elapsed_ms=(time.monotonic() - started) * 1000.0,
                )
            )
            return

        # 2. Labeled simulated hard connection drop on /api/*
        if mode == LABEL_SERVICE_DROP and path.startswith("/api/"):
            try:
                handler.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            handler.close_connection = True
            self._record(
                ProxyLogEntry(
                    seq=seq,
                    method=method,
                    path=path,
                    label=LABEL_SERVICE_DROP,
                    forwarded=False,
                    status=None,
                    elapsed_ms=(time.monotonic() - started) * 1000.0,
                )
            )
            return

        # 3. Labeled simulated 503 on /assets/* (for testing web/index.html no-script fallback)
        if mode == LABEL_ASSETS_503 and path.startswith("/assets/"):
            self._write_response(
                handler,
                503,
                "Service Unavailable",
                [("Content-Type", "text/plain; charset=utf-8")],
                b"Simulated asset unavailability",
                LABEL_ASSETS_503,
            )
            self._record(
                ProxyLogEntry(
                    seq=seq,
                    method=method,
                    path=path,
                    label=LABEL_ASSETS_503,
                    forwarded=False,
                    status=503,
                    elapsed_ms=(time.monotonic() - started) * 1000.0,
                )
            )
            return

        # 4. Labeled pre-commit hold BEFORE forwarding POST /api/reports to uvicorn
        if mode == LABEL_PRE_COMMIT_HOLD and method == "POST" and path == "/api/reports":
            control.arrived_event.set()
            aborted = self._wait_with_client_abort_check(handler, control, timeout_s=15.0)
            control.client_aborted_while_held = aborted
            control.upstream_forwarded = False
            # Never forward to uvicorn: either client aborted on Help navigation
            # or test explicitly released the pre-commit fault hold.
            try:
                handler.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            handler.close_connection = True
            control.done_event.set()
            self._record(
                ProxyLogEntry(
                    seq=seq,
                    method=method,
                    path=path,
                    label=LABEL_PRE_COMMIT_HOLD,
                    forwarded=False,
                    status=None,
                    elapsed_ms=(time.monotonic() - started) * 1000.0,
                    client_aborted=aborted,
                )
            )
            return

        # 5. Labeled post-commit reply-withheld on POST /api/reports:
        #    Forward to uvicorn, let PG18 commit, capture ground-truth JSON, then
        #    withhold HTTP reply from Chrome while browser stays in Sending...
        if mode == LABEL_POST_COMMIT_WITHHELD and method == "POST" and path == "/api/reports":
            control.arrived_event.set()
            status, reason, resp_headers, resp_body = self._forward_to_upstream(
                method, path, req_headers, req_body
            )
            parsed = None
            with contextlib.suppress(ValueError, UnicodeDecodeError):
                parsed = json.loads(resp_body.decode("utf-8"))
            control.upstream_forwarded = True
            control.upstream_status = status
            control.upstream_body = parsed
            control.committed_event.set()

            aborted = self._wait_with_client_abort_check(handler, control, timeout_s=15.0)
            control.client_aborted_while_held = aborted
            if not aborted:
                delivered = self._write_response(
                    handler, status, reason, resp_headers, resp_body, LABEL_POST_COMMIT_WITHHELD
                )
                if not delivered:
                    aborted = True
                    control.client_aborted_while_held = True
            else:
                handler.close_connection = True
            control.done_event.set()
            self._record(
                ProxyLogEntry(
                    seq=seq,
                    method=method,
                    path=path,
                    label=LABEL_POST_COMMIT_WITHHELD,
                    forwarded=True,
                    status=status,
                    elapsed_ms=(time.monotonic() - started) * 1000.0,
                    upstream_json=parsed,
                    client_aborted=aborted,
                )
            )
            return

        # 6. Normal pass-through
        status, reason, resp_headers, resp_body = self._forward_to_upstream(
            method, path, req_headers, req_body
        )
        self._write_response(handler, status, reason, resp_headers, resp_body, LABEL_PASS_THROUGH)
        self._record(
            ProxyLogEntry(
                seq=seq,
                method=method,
                path=path,
                label=LABEL_PASS_THROUGH,
                forwarded=True,
                status=status,
                elapsed_ms=(time.monotonic() - started) * 1000.0,
            )
        )

    def close(self) -> None:
        self.reset()
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)


class _StdlibWebSocket:
    """Minimal RFC 6455 loopback WebSocket client for Chrome DevTools Protocol."""

    def __init__(self, ws_url: str, timeout: float = 20.0):
        if not ws_url.startswith("ws://"):
            raise ValueError(f"Expected loopback ws:// URL, got {ws_url}")
        rest = ws_url[len("ws://"):]
        host_port, _, path = rest.partition("/")
        path = "/" + path
        host, _, port_s = host_port.partition(":")
        port = int(port_s)
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._sock.settimeout(timeout)
        self._buf = bytearray()

        key = base64.b64encode(os.urandom(16)).decode("ascii")
        handshake = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self._sock.sendall(handshake)

        header_bytes = self._read_until(b"\r\n\r\n")
        status_line = header_bytes.split(b"\r\n", 1)[0].decode("latin-1")
        if "101" not in status_line:
            raise RuntimeError(f"CDP WebSocket upgrade refused: {status_line}")
        expected_accept = base64.b64encode(
            hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()
        ).decode("ascii")
        if expected_accept.encode("ascii") not in header_bytes:
            raise RuntimeError("CDP WebSocket Sec-WebSocket-Accept mismatch")

    def _read_until(self, marker: bytes) -> bytes:
        while True:
            idx = self._buf.find(marker)
            if idx != -1:
                end = idx + len(marker)
                out = bytes(self._buf[:end])
                del self._buf[:end]
                return out
            chunk = self._sock.recv(4096)
            if not chunk:
                raise RuntimeError("Unexpected EOF during CDP WebSocket handshake")
            self._buf.extend(chunk)

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise RuntimeError("Unexpected EOF reading CDP WebSocket frame")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def send_text(self, text: str) -> None:
        self._send_frame(0x1, text.encode("utf-8"))

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        mask = os.urandom(4)
        header = bytearray([0x80 | opcode])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length < (1 << 16):
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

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
            mask = self._read_exact(4) if masked else b""
            payload = self._read_exact(length)
            if masked:
                payload = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
            if opcode == 0x9:  # Ping
                self._send_frame(0xA, payload)
                continue
            if opcode == 0xA:  # Pong
                continue
            if opcode == 0x8:  # Close
                raise RuntimeError("CDP WebSocket closed by Chrome")
            fragments.append(payload)
            if fin:
                return b"".join(fragments).decode("utf-8")

    def close(self) -> None:
        with contextlib.suppress(OSError):
            self._sock.close()


# Injected before any page script via Page.addScriptToEvaluateOnNewDocument so
# NO tel: link can ever activate a call during browser rehearsal.
_TEL_DISARM_INIT_JS = r"""
(() => {
  if (window.__m04TelDisarm && window.__m04TelDisarm.armed) return;
  const state = { armed: true, blockedClicks: 0, blockedOpens: 0, blockedHrefs: [] };
  Object.defineProperty(window, '__m04TelDisarm', { value: state, configurable: false });
  const blockIfTel = (event) => {
    const target = event.target instanceof Element ? event.target.closest('a[href]') : null;
    if (!target) return;
    const href = (target.getAttribute('href') || '').trim();
    if (/^tel:/i.test(href)) {
      event.preventDefault();
      event.stopImmediatePropagation();
      state.blockedClicks += 1;
      state.blockedHrefs.push(href);
    }
  };
  window.addEventListener('click', blockIfTel, true);
  window.addEventListener('auxclick', blockIfTel, true);
  const origOpen = window.open;
  window.open = function(url, ...rest) {
    if (typeof url === 'string' && /^tel:/i.test(url.trim())) {
      state.blockedOpens += 1;
      state.blockedHrefs.push(url.trim());
      return null;
    }
    return origOpen.call(this, url, ...rest);
  };
})();
"""


class ChromeCdpSession:
    """Headless Chrome 159 driver over raw CDP with tel: disarm & real keyboard events."""

    def __init__(self, temp_root: pathlib.Path):
        self.chrome_bin = _find_chrome_binary()
        self.debug_port = _find_free_port()
        self.profile_dir = temp_root / f"chrome-profile-{self.debug_port}"
        self.profile_dir.mkdir(parents=True, exist_ok=True)
        self.version_info: dict = {}
        self.target_id: str | None = None
        self._cmd_id = 0
        self.events: list[dict] = []
        self.tel_navigations: list[str] = []
        self.non_loopback_requests: list[str] = []

        self._proc = subprocess.Popen(
            [
                self.chrome_bin,
                "--headless=new",
                f"--remote-debugging-port={self.debug_port}",
                "--remote-debugging-address=127.0.0.1",
                f"--user-data-dir={self.profile_dir}",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-gpu",
                "--disable-background-networking",
                "--disable-component-update",
                "--disable-sync",
                "--disable-default-apps",
                "--metrics-recording-only",
                "--mute-audio",
                "--window-size=1280,568",
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        self._wait_for_cdp()
        self._ws = self._open_page_ws()
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Network.enable")
        self.send("DOM.enable")
        self.send("Page.addScriptToEvaluateOnNewDocument", {"source": _TEL_DISARM_INIT_JS})

    def _wait_for_cdp(self) -> None:
        deadline = time.monotonic() + 20.0
        url = f"http://127.0.0.1:{self.debug_port}/json/version"
        while time.monotonic() < deadline:
            if self._proc.poll() is not None:
                err = self._proc.stderr.read().decode("utf-8", errors="replace") if self._proc.stderr else ""
                raise RuntimeError(f"Chrome exited early (rc={self._proc.returncode}): {err}")
            try:
                with urllib.request.urlopen(url, timeout=1.0) as resp:
                    self.version_info = json.loads(resp.read().decode("utf-8"))
                    return
            except (urllib.error.URLError, OSError, ValueError):
                time.sleep(0.1)
        raise RuntimeError("Timed out waiting for Chrome CDP endpoint")

    def _open_page_ws(self) -> _StdlibWebSocket:
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.debug_port}/json/new?about:blank",
            method="PUT",
        )
        with urllib.request.urlopen(req, timeout=5.0) as resp:
            info = json.loads(resp.read().decode("utf-8"))
        self.target_id = info["id"]
        return _StdlibWebSocket(info["webSocketDebuggerUrl"], timeout=20.0)

    def _record_event(self, msg: dict) -> None:
        self.events.append(msg)
        method = msg.get("method")
        params = msg.get("params") or {}
        if method == "Page.frameRequestedNavigation":
            url = str(params.get("url", ""))
            if url.lower().startswith("tel:"):
                self.tel_navigations.append(url)
        elif method == "Network.requestWillBeSent":
            url = str((params.get("request") or {}).get("url", ""))
            if url.lower().startswith("tel:"):
                self.tel_navigations.append(url)
            elif url.startswith(("http://", "https://")) and not (
                url.startswith("http://127.0.0.1:") or url.startswith("http://localhost:")
            ):
                self.non_loopback_requests.append(url)

    def send(self, method: str, params: dict | None = None) -> dict:
        self._cmd_id += 1
        cid = self._cmd_id
        payload = {"id": cid, "method": method}
        if params is not None:
            payload["params"] = params
        self._ws.send_text(json.dumps(payload))
        while True:
            raw = self._ws.recv_text()
            msg = json.loads(raw)
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} error: {msg['error']}")
                return msg.get("result", {})
            self._record_event(msg)

    def set_viewport(self, width: int, height: int, *, mobile: bool = False) -> None:
        self.send(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": mobile,
            },
        )
        self.wait_frames(2)

    def set_font_scale(self, scale: float) -> dict:
        if abs(scale - 1.0) < 1e-6:
            expr = "(() => { document.documentElement.style.fontSize = ''; return true; })()"
        else:
            px = round(16.0 * scale, 2)
            expr = f"(() => {{ document.documentElement.style.fontSize = '{px}px'; return true; }})()"
        self.eval_js(expr)
        self.wait_frames(3)
        return self.eval_js(
            "(() => ({ rootFontPx: parseFloat(getComputedStyle(document.documentElement).fontSize),"
            " bodyFontPx: parseFloat(getComputedStyle(document.body).fontSize) }))()"
        )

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
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_frames(self, count: int = 2) -> None:
        self.eval_js(
            f"new Promise(resolve => {{"
            f"  let n = {int(count)};"
            f"  const step = () => (--n <= 0 ? resolve(true) : requestAnimationFrame(step));"
            f"  requestAnimationFrame(step);"
            f"}})"
        )

    def wait_for_js(self, predicate_js: str, *, timeout: float = 10.0, label: str = "condition"):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            val = self.eval_js(predicate_js)
            if val:
                return val
            time.sleep(0.03)
        raise AssertionError(f"Timed out waiting for {label} after {timeout}s")

    def navigate(self, url: str, *, wait_selector: str = "main") -> None:
        self.send("Page.navigate", {"url": url})
        self.wait_for_js(
            f"document.readyState === 'complete' && document.querySelector({json.dumps(wait_selector)}) !== null",
            timeout=12.0,
            label=f"navigate({url}) + {wait_selector}",
        )
        self.wait_frames(2)

    def browser_back(self) -> None:
        hist = self.send("Page.getNavigationHistory")
        idx = int(hist["currentIndex"])
        if idx <= 0:
            raise RuntimeError("Cannot go back: currentIndex <= 0")
        prev_entry_id = hist["entries"][idx - 1]["id"]
        self.send("Page.navigateToHistoryEntry", {"entryId": prev_entry_id})
        self.wait_frames(3)

    def press_tab(self, *, shift: bool = False) -> dict:
        modifiers = 8 if shift else 0
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "rawKeyDown",
                "modifiers": modifiers,
                "key": "Tab",
                "code": "Tab",
                "windowsVirtualKeyCode": 9,
                "nativeVirtualKeyCode": 9,
            },
        )
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "modifiers": modifiers,
                "key": "Tab",
                "code": "Tab",
                "windowsVirtualKeyCode": 9,
                "nativeVirtualKeyCode": 9,
            },
        )
        self.wait_frames(1)
        return self.active_element_info()

    def press_enter(self) -> None:
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyDown",
                "key": "Enter",
                "code": "Enter",
                "text": "\r",
                "unmodifiedText": "\r",
                "windowsVirtualKeyCode": 13,
                "nativeVirtualKeyCode": 13,
            },
        )
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": "Enter",
                "code": "Enter",
                "windowsVirtualKeyCode": 13,
                "nativeVirtualKeyCode": 13,
            },
        )
        self.wait_frames(2)

    def press_space(self) -> None:
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyDown",
                "key": " ",
                "code": "Space",
                "text": " ",
                "unmodifiedText": " ",
                "windowsVirtualKeyCode": 32,
                "nativeVirtualKeyCode": 32,
            },
        )
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": " ",
                "code": "Space",
                "windowsVirtualKeyCode": 32,
                "nativeVirtualKeyCode": 32,
            },
        )
        self.wait_frames(2)

    def insert_text(self, text: str) -> None:
        self.send("Input.insertText", {"text": text})
        self.wait_frames(1)

    def active_element_info(self) -> dict:
        return self.eval_js(
            """(() => {
              const el = document.activeElement;
              if (!el) return { tag: null };
              const descId = el.getAttribute('aria-describedby') || '';
              const descText = descId
                ? descId.split(/\\s+/).map(id => document.getElementById(id)?.textContent?.trim() || '').filter(Boolean).join(' ')
                : '';
              const rect = el.getBoundingClientRect ? el.getBoundingClientRect() : null;
              return {
                tag: el.tagName.toLowerCase(),
                id: el.id || '',
                href: el.getAttribute('href') || '',
                text: (el.innerText || el.textContent || '').replace(/\\s+/g, ' ').trim(),
                ariaLabel: el.getAttribute('aria-label') || '',
                ariaDescribedBy: descText,
                tabIndex: el.tabIndex,
                inStandingSafety: Boolean(el.closest && el.closest('#standing-safety')),
                inElevatedGuidance: Boolean(el.closest && el.closest('.intake-emergency-guidance')),
                inEmergencyMain: Boolean(el.closest && el.closest('main[data-emergency-help]')),
                inMain: Boolean(el.closest && el.closest('main')),
                top: rect ? Math.round(rect.top * 100) / 100 : null,
                bottom: rect ? Math.round(rect.bottom * 100) / 100 : null,
              };
            })()"""
        )

    def collect_tab_focus_order(self, max_steps: int = 20) -> list[dict]:
        """Walk real Tab key focus stops across the current document from current focus."""
        stops: list[dict] = []
        seen_keys: set[tuple] = set()
        for _ in range(max_steps):
            info = self.press_tab(shift=False)
            if info["tag"] in (None, "body", "html"):
                break
            key = (
                info["tag"],
                info["id"],
                info["href"],
                info["text"],
                info["inStandingSafety"],
                info["inElevatedGuidance"],
                info["inEmergencyMain"],
            )
            if key in seen_keys:
                break
            seen_keys.add(key)
            stops.append(info)
        return stops

    def measure_surface(self) -> dict:
        """Capture exact DOM reading order, above-the-fold guidance, scroll distances,
        overflow/clipping, pairwise overlap, and tel-disarm state in live Chrome."""
        return self.eval_js(
            """(() => {
              const vw = window.innerWidth;
              const vh = window.innerHeight;
              const docEl = document.documentElement;
              const scrollW = docEl.scrollWidth;
              const scrollH = docEl.scrollHeight;
              const norm = (s) => (s || '').replace(/\\s+/g, ' ').trim();
              const isVis = (el) => {
                if (!el || !(el instanceof Element)) return false;
                if (el.closest('[aria-hidden="true"], [hidden], [data-urgent-announcement]')) return false;
                const st = getComputedStyle(el);
                if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) return false;
                const r = el.getBoundingClientRect();
                return r.width > 0 && r.height > 0;
              };
              const rectObj = (el) => {
                const r = el.getBoundingClientRect();
                const absTop = r.top + window.scrollY;
                const absBottom = r.bottom + window.scrollY;
                return {
                  top: Math.round(r.top * 100) / 100,
                  bottom: Math.round(r.bottom * 100) / 100,
                  left: Math.round(r.left * 100) / 100,
                  right: Math.round(r.right * 100) / 100,
                  width: Math.round(r.width * 100) / 100,
                  height: Math.round(r.height * 100) / 100,
                  absTop: Math.round(absTop * 100) / 100,
                  absBottom: Math.round(absBottom * 100) / 100,
                  completelyAboveFold: absTop >= 0 && absBottom <= vh + 0.5,
                  partiallyAboveFold: absTop < vh && absBottom > 0,
                  scrollNeededToShowBottom: Math.max(0, Math.round((absBottom - vh) * 100) / 100),
                };
              };

              // Reading-order blocks in DOM order.
              const blockSelector = [
                'header#standing-safety .safety-line',
                'main h1',
                'main h2',
                'main .intake-orientation p',
                'main .intake-emergency-guidance .safety-line',
                'main form label',
                'main form textarea',
                'main form button',
                'main #report-status .banner',
                'main .prior-receipt .banner',
                'main > p',
              ].join(', ');
              const blocks = [];
              for (const el of document.querySelectorAll(blockSelector)) {
                if (!isVis(el)) continue;
                const r = rectObj(el);
                blocks.push({
                  tag: el.tagName.toLowerCase(),
                  cls: el.className || '',
                  inStandingSafety: Boolean(el.closest('#standing-safety')),
                  inElevatedGuidance: Boolean(el.closest('.intake-emergency-guidance')),
                  inEmergencyMain: Boolean(el.closest('main[data-emergency-help]')),
                  text: norm(el.tagName === 'TEXTAREA' ? el.value : el.innerText),
                  ...r,
                });
              }

              // Interactive controls.
              const controls = [];
              for (const el of document.querySelectorAll('a[href], button, textarea, input, select')) {
                if (!isVis(el)) continue;
                const r = rectObj(el);
                const descId = el.getAttribute('aria-describedby') || '';
                const descText = descId
                  ? descId.split(/\\s+/).map(id => norm(document.getElementById(id)?.textContent || '')).filter(Boolean).join(' ')
                  : '';
                let clippedByOverflow = false;
                for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
                  const pst = getComputedStyle(p);
                  if (['hidden', 'clip'].includes(pst.overflowX) || ['hidden', 'clip'].includes(pst.overflowY)) {
                    const pr = p.getBoundingClientRect();
                    if (r.right > pr.right + 1 || r.left < pr.left - 1 || r.bottom > pr.bottom + 1 || r.top < pr.top - 1) {
                      clippedByOverflow = true;
                    }
                  }
                }
                controls.push({
                  tag: el.tagName.toLowerCase(),
                  id: el.id || '',
                  href: el.getAttribute('href') || '',
                  text: norm(el.innerText || el.textContent || ''),
                  ariaDescribedBy: descText,
                  disabled: Boolean(el.disabled),
                  inStandingSafety: Boolean(el.closest('#standing-safety')),
                  inElevatedGuidance: Boolean(el.closest('.intake-emergency-guidance')),
                  inEmergencyMain: Boolean(el.closest('main[data-emergency-help]')),
                  clippedHorizontally: r.left < -0.5 || r.right > vw + 0.5,
                  clippedByOverflow,
                  ...r,
                });
              }

              // Pairwise overlap check across distinct non-nested top-level reading blocks.
              const overlapEls = [...document.querySelectorAll(
                'header#standing-safety, main > h1, main > .intake-orientation, main > .intake-emergency-guidance, main > form, main > #report-status, main > p'
              )].filter(isVis);
              const overlaps = [];
              for (let i = 0; i < overlapEls.length; i++) {
                for (let j = i + 1; j < overlapEls.length; j++) {
                  const a = overlapEls[i], b = overlapEls[j];
                  if (a.contains(b) || b.contains(a)) continue;
                  const ra = a.getBoundingClientRect();
                  const rb = b.getBoundingClientRect();
                  const ox = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left);
                  const oy = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
                  if (ox > 1 && oy > 1) {
                    overlaps.push({
                      a: a.tagName.toLowerCase() + (a.id ? '#' + a.id : '') + (a.className ? '.' + a.className : ''),
                      b: b.tagName.toLowerCase() + (b.id ? '#' + b.id : '') + (b.className ? '.' + b.className : ''),
                      overlapX: Math.round(ox * 100) / 100,
                      overlapY: Math.round(oy * 100) / 100,
                    });
                  }
                }
              }

              // Check margin-top on emergency-help back link paragraph when present.
              const backLink = document.querySelector('main[data-emergency-help] a[href="/"]');
              const backParagraph = backLink ? backLink.closest('p') : null;
              const backMarginTopPx = backParagraph
                ? Math.round(parseFloat(getComputedStyle(backParagraph).marginTop) * 100) / 100
                : null;

              const standingHeader = document.getElementById('standing-safety');
              const standingRect = standingHeader && isVis(standingHeader) ? rectObj(standingHeader) : null;
              const textarea = document.querySelector('textarea#content');
              const statusEl = document.getElementById('report-status');

              return {
                pathname: window.location.pathname,
                title: document.title,
                viewport: {
                  width: vw,
                  height: vh,
                  scrollWidth: scrollW,
                  scrollHeight: scrollH,
                  horizontalOverflowPx: Math.max(0, scrollW - vw),
                  maxScrollY: Math.max(0, scrollH - vh),
                  scrollX: window.scrollX,
                  scrollY: window.scrollY,
                  rootFontPx: parseFloat(getComputedStyle(docEl).fontSize),
                  bodyFontPx: parseFloat(getComputedStyle(document.body).fontSize),
                },
                standingHeaderRect: standingRect,
                hasElevatedGuidance: Boolean(document.querySelector('.intake-emergency-guidance')),
                hasEmergencyMain: Boolean(document.querySelector('main[data-emergency-help]')),
                hasPostureLayoutHold: Boolean(document.querySelector('[data-posture-layout-hold]')),
                backMarginTopPx,
                textareaValue: textarea ? textarea.value : null,
                textareaDisabled: textarea ? Boolean(textarea.disabled) : null,
                statusText: statusEl ? norm(statusEl.innerText) : null,
                receiptLinks: [...document.querySelectorAll('a[href^="/r/"]')].map(a => a.getAttribute('href')),
                priorReceiptPresent: Boolean(document.querySelector('[data-prior-receipt="true"]')),
                localStorageLength: window.localStorage.length,
                sessionStorageLength: window.sessionStorage.length,
                cookies: document.cookie,
                bodyText: norm(document.body.innerText),
                blocks,
                controls,
                overlaps,
                telDisarm: window.__m04TelDisarm || null,
              };
            })()"""
        )

    def close(self) -> None:
        if self.target_id:
            with contextlib.suppress(Exception):
                urllib.request.urlopen(
                    f"http://127.0.0.1:{self.debug_port}/json/close/{self.target_id}",
                    timeout=2.0,
                ).read()
        with contextlib.suppress(Exception):
            self._ws.close()
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5.0)
        if self._proc.stderr is not None:
            with contextlib.suppress(OSError):
                self._proc.stderr.close()


class RehearseM04UrgentHelpLiveTest(unittest.TestCase):
    """Live PG18 (spine_app + FORCE RLS) + uvicorn + labeled proxy + Chrome 159 M04 rehearsal."""

    @classmethod
    def setUpClass(cls):
        _ensure_docker_on_path()
        cls.temp_root = pathlib.Path(tempfile.mkdtemp(prefix="libration-m04-2eb18737-"))
        cls.addClassCleanup(shutil.rmtree, cls.temp_root, True)

        # 1. Start isolated PG18 container and enable temporary spine_app login.
        db_util.start_db()
        cls.addClassCleanup(db_util.remove_container)
        cls.addClassCleanup(db_util.stop_db)

        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        with cls.su_conn.cursor() as cur:
            cur.execute(
                pg_sql.SQL("ALTER ROLE spine_app LOGIN PASSWORD {}").format(
                    pg_sql.Literal(SPINE_APP_TEST_PW)
                )
            )
        cls.addClassCleanup(cls._revoke_spine_app_login)

        cls.spine_app_dsn = (
            f"postgresql://spine_app:{SPINE_APP_TEST_PW}@127.0.0.1:{db_util.PORT}/postgres"
        )

        # 2. Build Vite SPA from 2eb18737 into external temp dir (never touching REPO).
        cls.dist_dir = _build_vite_spa_external(cls.temp_root)

        # 3. Launch real loopback uvicorn serving packages.spine.api.app + mounted SPA
        #    as spine_app, with AI provider keys and outside transport strictly OFF.
        cls.app_port = _find_free_port()
        cls.uvicorn_proc = cls._start_uvicorn(cls.temp_root, cls.dist_dir, cls.app_port)
        cls.addClassCleanup(cls._stop_uvicorn)

        # 4. Start labeled local loopback fault/timing proxy in front of uvicorn.
        cls.proxy = LoopbackFaultProxy("127.0.0.1", cls.app_port)
        cls.addClassCleanup(cls.proxy.close)

        # 5. Launch real headless Chrome 159 via CDP with tel: links disarmed.
        cls.chrome = ChromeCdpSession(cls.temp_root)
        cls.addClassCleanup(cls.chrome.close)

        print(
            f"\n[M04-ENV] chrome={cls.chrome.version_info.get('Browser')} "
            f"pg_port={db_util.PORT} app_port={cls.app_port} proxy_port={cls.proxy.port}",
            flush=True,
        )

    @classmethod
    def _revoke_spine_app_login(cls):
        with contextlib.suppress(psycopg.Error):
            with cls.su_conn.cursor() as cur:
                cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")

    @classmethod
    def _start_uvicorn(
        cls,
        temp_root: pathlib.Path,
        dist_dir: pathlib.Path,
        port: int,
    ) -> subprocess.Popen:
        runner = temp_root / "serve_m04.py"
        runner.write_text(
            "import os, pathlib, sys, uvicorn\n"
            f"sys.path.insert(0, {str(REPO)!r})\n"
            "from packages.spine.api import app as spine_api\n"
            f"spine_api.mount_console(spine_api.app, pathlib.Path({str(dist_dir)!r}))\n"
            f"uvicorn.run(spine_api.app, host='127.0.0.1', port={int(port)}, log_level='warning')\n",
            encoding="utf-8",
        )
        env = dict(os.environ)
        for key in STRIPPED_AI_AND_TRANSPORT_ENV:
            env.pop(key, None)
        env["SPINE_DATABASE_URL"] = cls.spine_app_dsn
        env["SPINE_TENANT_ID"] = T1
        env["SPINE_SESSION_SECRET"] = SESSION_SECRET
        env["PYTHONPATH"] = str(REPO)
        proc = subprocess.Popen(
            [sys.executable, str(runner)],
            cwd=str(temp_root),
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        deadline = time.monotonic() + 20.0
        health_url = f"http://127.0.0.1:{port}/healthz"
        while time.monotonic() < deadline:
            if proc.poll() is not None:
                err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
                raise RuntimeError(f"uvicorn exited early (rc={proc.returncode}): {err}")
            try:
                with urllib.request.urlopen(health_url, timeout=1.0) as resp:
                    if resp.status == 200 and json.loads(resp.read().decode("utf-8")) == {"status": "up"}:
                        return proc
            except (urllib.error.URLError, OSError, ValueError):
                time.sleep(0.1)
        raise RuntimeError("Timed out waiting for loopback uvicorn /healthz")

    @classmethod
    def _stop_uvicorn(cls):
        proc = getattr(cls, "uvicorn_proc", None)
        if proc is None:
            return
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5.0)
        if proc.stderr is not None:
            with contextlib.suppress(OSError):
                proc.stderr.close()

    def setUp(self):
        self.proxy.reset()
        self.proxy.clear_logs()
        self.chrome.set_viewport(1280, 568, mobile=False)
        self.chrome.navigate("about:blank", wait_selector="body")
        self.chrome.set_font_scale(1.0)

    def tearDown(self):
        self.proxy.reset()
        # Every test must end with ZERO tel: call attempts and ZERO non-loopback egress.
        self.assertEqual(self.chrome.tel_navigations, [], "tel: navigation attempted")
        self.assertEqual(self.chrome.non_loopback_requests, [], "non-loopback request attempted")

    @contextlib.contextmanager
    def _spine_app_conn(self, tenant_id: str | None = T1):
        conn = psycopg.connect(self.spine_app_dsn, autocommit=True)
        try:
            if tenant_id is not None:
                with conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            yield conn
        finally:
            conn.close()

    def _clear_provider_health(self) -> None:
        with self.su_conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")

    def _open_provider_breaker(self) -> str:
        """Open the durable provider breaker via DbProviderHealth using the routed provider key."""
        with self._spine_app_conn(T1) as conn:
            provider = health_provider(conn)
            breaker = DbProviderHealth(
                lambda: psycopg.connect(self.spine_app_dsn, autocommit=True),
                provider=provider,
            )
            for _ in range(BREAKER["min_samples"]):
                breaker.record(False)
            self.assertTrue(breaker.is_open)
            return provider

    def _table_counts(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        with self._spine_app_conn(T1) as conn, conn.cursor() as cur:
            for table in (
                "spine.reports",
                "spine.cards",
                "spine.ai_runs",
                "spine.delivery_projections",
                "spine.record_requests",
            ):
                cur.execute(f"SELECT count(*) FROM {table}")
                counts[table] = int(cur.fetchone()[0])
        return counts

    def _http_get(self, path: str, *, accept: str = "application/json") -> tuple[int, dict[str, str], str]:
        conn = http.client.HTTPConnection("127.0.0.1", self.proxy.port, timeout=10)
        try:
            conn.request("GET", path, headers={"Accept": accept, "Connection": "close"})
            resp = conn.getresponse()
            body = resp.read().decode("utf-8", errors="replace")
            headers = {k.lower(): v for k, v in resp.getheaders()}
            return resp.status, headers, body
        finally:
            conn.close()

    def _assert_tel_disarmed_zero_calls(self, surface: dict) -> None:
        disarm = surface["telDisarm"]
        self.assertIsNotNone(disarm, "tel: disarm guard missing from document")
        self.assertTrue(disarm["armed"], "tel: disarm guard not armed")
        self.assertEqual(disarm["blockedClicks"], 0)
        self.assertEqual(disarm["blockedOpens"], 0)

    def _wait_for_posture_settled(self, *, expect_elevated: bool) -> None:
        self.chrome.wait_for_js(
            "document.querySelector('main h1') !== null",
            timeout=8.0,
            label="ReportPage mount",
        )
        deadline = time.monotonic() + 8.0
        while time.monotonic() < deadline:
            logs = self.proxy.snapshot_logs()
            if any(e.path == "/api/intake/safety-posture" for e in logs):
                break
            time.sleep(0.03)
        if expect_elevated:
            # Wait past POSTURE_EXPOSURE_MS (150ms) to confirm elevation remains active.
            time.sleep(0.25)
            self.chrome.wait_frames(2)
            self.assertTrue(
                self.chrome.eval_js("document.querySelector('.intake-emergency-guidance') !== null"),
                "Expected elevated .intake-emergency-guidance to remain mounted",
            )
        else:
            self.chrome.wait_for_js(
                "document.querySelector('.intake-emergency-guidance') === null",
                timeout=5.0,
                label="posture lowered to false",
            )
            self.chrome.wait_frames(2)

    def _tab_to_element(self, predicate_js: str, *, shift: bool = False, max_hops: int = 20) -> list[dict]:
        """Step by real Tab/Shift+Tab until activeElement satisfies predicate_js."""
        trail: list[dict] = []
        for _ in range(max_hops):
            info = self.chrome.press_tab(shift=shift)
            trail.append(info)
            if self.chrome.eval_js(f"(() => {{ const el = document.activeElement; return Boolean({predicate_js}); }})()"):
                return trail
        raise AssertionError(f"Could not reach {predicate_js} within {max_hops} hops; trail={trail}")

    # ── TEST 1: Infrastructure, RLS, AI/transport OFF, safety-posture & simulated outages ──

    def test_01_infrastructure_rls_ai_off_and_safety_posture_states(self):
        # Verify Chrome 159 version.
        browser_ver = str(self.chrome.version_info.get("Browser", ""))
        self.assertIn("159.", browser_ver, f"Expected Chrome 159, got {browser_ver!r}")

        # Verify spine_app role + FORCE RLS on PG18.
        with self._spine_app_conn(T1) as conn, conn.cursor() as cur:
            who = cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls "
                "FROM pg_roles WHERE rolname = current_user"
            ).fetchone()
            self.assertEqual(who, ("spine_app", False, False))

            rls_rows = cur.execute(
                "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND c.relname = ANY(%s) "
                "ORDER BY c.relname",
                (["ai_runs", "cards", "delivery_projections", "record_requests", "reports"],),
            ).fetchall()
            self.assertEqual(len(rls_rows), 5)
            for relname, rowsec, force_rls in rls_rows:
                self.assertTrue(rowsec, f"RLS disabled on spine.{relname}")
                self.assertTrue(force_rls, f"FORCE RLS disabled on spine.{relname}")

            # Verify cross-tenant RLS isolation with app.tenant_id switched.
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (RLS_PROBE_TENANT,))
            self.assertEqual(cur.execute("SELECT count(*) FROM spine.reports").fetchone()[0], 0)
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Verify AI/model and outside transport start strictly OFF (0 ai_runs, 0 delivery_projections).
        counts = self._table_counts()
        self.assertEqual(counts["spine.ai_runs"], 0)
        self.assertEqual(counts["spine.delivery_projections"], 0)

        # (A) AI unconfigured / worker off (fresh DB, 0 provider_health rows, API keys unset):
        #     health_provider(conn) resolves migration 0105's ratified 'fireworks' route,
        #     and absent spine.provider_health row reports is_open=False -> elevate_safety_line=False.
        self._clear_provider_health()
        status_unconf, _, body_unconf = self._http_get("/api/intake/safety-posture")
        self.assertEqual(status_unconf, 200)
        self.assertEqual(json.loads(body_unconf), {"elevate_safety_line": False})

        self.proxy.clear_logs()
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=False)
        s_unconf = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(s_unconf)
        self.assertFalse(s_unconf["hasElevatedGuidance"])
        self.assertIsNotNone(s_unconf["standingHeaderRect"])

        # (B) Breaker open in PG18 (spine.provider_health open on routed provider):
        #     GET /api/intake/safety-posture returns {"elevate_safety_line": true},
        #     and '/' keeps prominent .intake-emergency-guidance mounted.
        routed_provider = self._open_provider_breaker()
        self.assertEqual(routed_provider, "fireworks")
        status_open, _, body_open = self._http_get("/api/intake/safety-posture")
        self.assertEqual(status_open, 200)
        self.assertEqual(json.loads(body_open), {"elevate_safety_line": True})

        self.proxy.clear_logs()
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=True)
        s_open = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(s_open)
        self.assertTrue(s_open["hasElevatedGuidance"])

        # (C) Labeled SIMULATED_SERVICE_UNAVAILABLE_503 on /api/*:
        #     '/' fails toward open (keeps .intake-emergency-guidance), Help opens immediately,
        #     and direct /emergency-help makes ZERO /api/* requests.
        self.proxy.set_mode(LABEL_SERVICE_503)
        self.proxy.clear_logs()
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=True)
        s_503 = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(s_503)
        self.assertTrue(s_503["hasElevatedGuidance"])
        posture_503_logs = [e for e in self.proxy.snapshot_logs() if e.path == "/api/intake/safety-posture"]
        self.assertTrue(posture_503_logs)
        self.assertEqual(posture_503_logs[-1].status, 503)
        self.assertEqual(posture_503_logs[-1].label, LABEL_SERVICE_503)

        # Invoke Help from '/' while /api/* returns 503 -> must open immediately with 0 API calls.
        self.proxy.clear_logs()
        t0 = time.monotonic()
        self._tab_to_element("el.matches('#standing-safety a[href=\"/emergency-help\"]')")
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        elapsed_503_ms = (time.monotonic() - t0) * 1000.0
        self.assertLess(elapsed_503_ms, 2000.0)
        self.assertEqual([e for e in self.proxy.snapshot_logs() if e.path.startswith("/api/")], [])

        # Direct arrival at /emergency-help under SIMULATED_SERVICE_UNAVAILABLE_503 -> 0 /api/* requests.
        self.proxy.clear_logs()
        self.chrome.navigate(f"{self.proxy.base_url}/emergency-help", wait_selector="main[data-emergency-help]")
        s_eh_503 = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(s_eh_503)
        self.assertTrue(s_eh_503["hasEmergencyMain"])
        self.assertEqual([e for e in self.proxy.snapshot_logs() if e.path.startswith("/api/")], [])

        # (D) Labeled SIMULATED_SERVICE_DROPPED_CONNECTION on /api/*:
        #     '/' fails toward open; direct /emergency-help issues 0 /api/* requests.
        self.proxy.set_mode(LABEL_SERVICE_DROP)
        self.proxy.clear_logs()
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=True)
        s_drop = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(s_drop)
        self.assertTrue(s_drop["hasElevatedGuidance"])
        drop_logs = [e for e in self.proxy.snapshot_logs() if e.path == "/api/intake/safety-posture"]
        self.assertTrue(drop_logs)
        self.assertIsNone(drop_logs[-1].status)
        self.assertEqual(drop_logs[-1].label, LABEL_SERVICE_DROP)

        self.proxy.clear_logs()
        self.chrome.navigate(f"{self.proxy.base_url}/emergency-help", wait_selector="main[data-emergency-help]")
        s_eh_drop = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(s_eh_drop)
        self.assertTrue(s_eh_drop["hasEmergencyMain"])
        self.assertEqual([e for e in self.proxy.snapshot_logs() if e.path.startswith("/api/")], [])

        # (E) Labeled SIMULATED_ASSETS_UNAVAILABLE_503 (JS/CSS fail to load):
        #     Disable Chrome cache so /assets/* genuinely hit the proxy 503 and
        #     web/index.html static script-free emergency guidance stays rendered.
        self.proxy.set_mode(LABEL_ASSETS_503)
        self.proxy.clear_logs()
        self.chrome.send("Network.setCacheDisabled", {"cacheDisabled": True})
        try:
            self.chrome.navigate(f"{self.proxy.base_url}/emergency-help", wait_selector="#root main")
            s_noscript = self.chrome.measure_surface()
            self._assert_tel_disarmed_zero_calls(s_noscript)
            self.assertFalse(s_noscript["hasEmergencyMain"])
            self.assertIn("If someone may be in danger", s_noscript["bodyText"])
            self.assertIn(DEMO_SAFETY_DISPLAY, s_noscript["bodyText"])
            self.assertIn(DEMO_FACILITIES_DISPLAY, s_noscript["bodyText"])
            self.assertIn("This page works without scripts. Tap a number to call.", s_noscript["bodyText"])
            asset_503_logs = [
                e for e in self.proxy.snapshot_logs()
                if e.path.startswith("/assets/") and e.status == 503 and e.label == LABEL_ASSETS_503
            ]
            self.assertGreaterEqual(len(asset_503_logs), 1, "Expected /assets/* 503 under SIMULATED_ASSETS_UNAVAILABLE_503")
            self.assertEqual([e for e in self.proxy.snapshot_logs() if e.path.startswith("/api/")], [])
        finally:
            self.chrome.send("Network.setCacheDisabled", {"cacheDisabled": False})

        # Confirm AI & transport stayed strictly at 0.
        counts_after = self._table_counts()
        self.assertEqual(counts_after["spine.ai_runs"], 0)
        self.assertEqual(counts_after["spine.delivery_projections"], 0)
        print(
            f"[M04-T01] unconfigured_posture=False breaker_open_posture=True(provider={routed_provider}) "
            f"sim_503_help_ms={elapsed_503_ms:.1f} sim_drop_elevated=True noscript_fallback=True "
            f"ai_runs=0 delivery_projections=0",
            flush=True,
        )

    # ── TEST 2: Side-by-side comparison of direct arrival (/emergency-help) vs untouched (/) ──

    def test_02_direct_arrival_and_untouched_first_page_comparison(self):
        # 1. Direct arrival at /emergency-help (with breaker open and AI off).
        self._open_provider_breaker()
        self.proxy.clear_logs()
        self.chrome.navigate(f"{self.proxy.base_url}/emergency-help", wait_selector="main[data-emergency-help]")
        direct_surface = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(direct_surface)
        direct_initial_active = self.chrome.active_element_info()
        direct_focus_order = self.chrome.collect_tab_focus_order()
        direct_api_calls = [e for e in self.proxy.snapshot_logs() if e.path.startswith("/api/")]

        self.assertEqual(direct_surface["title"], "Emergency help · Libration (dev)")
        self.assertEqual(direct_initial_active["tag"], "body")
        self.assertEqual(direct_api_calls, [])
        self.assertEqual(
            [(c["href"], c["inStandingSafety"], c["inEmergencyMain"]) for c in direct_focus_order],
            [
                (EMERGENCY_911_TEL, True, False),
                (DEMO_SAFETY_TEL, True, False),
                ("/emergency-help", True, False),
                (EMERGENCY_911_TEL, False, True),
                (DEMO_SAFETY_TEL, False, True),
                ("/", False, True),
            ],
        )
        # Campus Safety phone link inside main[data-emergency-help] carries aria-describedby="Campus Safety".
        self.assertEqual(direct_focus_order[4]["ariaDescribedBy"], "Campus Safety")
        self.assertEqual(direct_focus_order[3]["ariaDescribedBy"], "")

        # 2. Untouched first page (/) under AI-unconfigured (closed breaker -> elevate_safety_line=False).
        self._clear_provider_health()
        self.proxy.clear_logs()
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=False)
        untouched_closed_surface = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(untouched_closed_surface)
        untouched_closed_focus = self.chrome.collect_tab_focus_order()

        self.assertEqual(untouched_closed_surface["title"], "Report a campus issue · Libration (dev)")
        # Send report button is disabled when untouched -> 5 tab stops total.
        self.assertEqual(
            [(c["tag"], c["id"], c["href"], c["inStandingSafety"]) for c in untouched_closed_focus],
            [
                ("a", "", EMERGENCY_911_TEL, True),
                ("a", "", DEMO_SAFETY_TEL, True),
                ("a", "", "/emergency-help", True),
                ("textarea", "content", "", False),
                ("a", "", "/ask", False),
            ],
        )

        # Activate standing header Help link from untouched '/' (closed breaker):
        # router.tsx#L53-L61 intentionally leaves focus inside #standing-safety!
        self._tab_to_element("el.matches('#standing-safety a[href=\"/emergency-help\"]')")
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        after_standing_help_active = self.chrome.active_element_info()
        self.assertEqual(after_standing_help_active["tag"], "a")
        self.assertEqual(after_standing_help_active["href"], "/emergency-help")
        self.assertTrue(after_standing_help_active["inStandingSafety"])
        # Next Tab skips main[data-emergency-help] h1 and lands directly on main 911 link.
        next_after_standing = self.chrome.press_tab(shift=False)
        self.assertEqual(next_after_standing["href"], EMERGENCY_911_TEL)
        self.assertTrue(next_after_standing["inEmergencyMain"])

        # 3. Untouched first page (/) under breaker open (elevate_safety_line=True).
        self._open_provider_breaker()
        self.proxy.clear_logs()
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=True)
        untouched_open_surface = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(untouched_open_surface)
        untouched_open_focus = self.chrome.collect_tab_focus_order()

        # Elevated guidance adds 3 tab stops (911, 555-0199, /emergency-help) before textarea#content -> 8 total.
        self.assertEqual(
            [(c["tag"], c["id"], c["href"], c["inStandingSafety"], c["inElevatedGuidance"]) for c in untouched_open_focus],
            [
                ("a", "", EMERGENCY_911_TEL, True, False),
                ("a", "", DEMO_SAFETY_TEL, True, False),
                ("a", "", "/emergency-help", True, False),
                ("a", "", EMERGENCY_911_TEL, False, True),
                ("a", "", DEMO_SAFETY_TEL, False, True),
                ("a", "", "/emergency-help", False, True),
                ("textarea", "content", "", False, False),
                ("a", "", "/ask", False, False),
            ],
        )

        # Activate elevated body Help link from untouched '/' (breaker open):
        # Because ReportPage unmounts .intake-emergency-guidance, router.tsx moves focus to main h1!
        self._tab_to_element("el.matches('.intake-emergency-guidance a[href=\"/emergency-help\"]')")
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        after_elevated_help_active = self.chrome.active_element_info()
        self.assertEqual(after_elevated_help_active["tag"], "h1")
        self.assertEqual(after_elevated_help_active["text"], "If someone may be in danger")
        self.assertTrue(after_elevated_help_active["inEmergencyMain"])
        self.assertEqual(after_elevated_help_active["tabIndex"], -1)

        counts = self._table_counts()
        self.assertEqual(counts["spine.reports"], 0)
        self.assertEqual(counts["spine.ai_runs"], 0)
        self.assertEqual(counts["spine.delivery_projections"], 0)
        print(
            f"[M04-T02] direct_stops={len(direct_focus_order)} untouched_closed_stops={len(untouched_closed_focus)} "
            f"untouched_open_stops={len(untouched_open_focus)} "
            f"standing_help_focus={after_standing_help_active['tag']}[standing={after_standing_help_active['inStandingSafety']}] "
            f"elevated_help_focus={after_elevated_help_active['tag']}[emergency_main={after_elevated_help_active['inEmergencyMain']}]",
            flush=True,
        )

    # ── TEST 3: Starting state (b) edited report, keyboard-only navigation, draft fate & return ──

    def test_03_edited_report_keyboard_only_draft_fate_and_direct_return(self):
        self._open_provider_breaker()
        fictional_draft = (
            "North Hall ground-floor door closer leaking hydraulic fluid near ramp N-2 "
            "(fictional M04 keyboard rehearsal)"
        )

        # Path B1: Breaker open -> Tab to textarea#content -> type fictional report ->
        # verify enabled Send report in Tab order -> Shift+Tab 1 hop to elevated Help ->
        # verify Space does NOT navigate anchor, Enter DOES -> return via direct link.
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=True)
        tab_to_textarea = self._tab_to_element("el.id === 'content'")
        self.assertEqual(len(tab_to_textarea), 7)
        self.chrome.insert_text(fictional_draft)
        self.assertEqual(
            self.chrome.eval_js("document.getElementById('content').value"),
            fictional_draft,
        )

        # With non-empty text, Send report button becomes enabled in keyboard Tab order.
        # Continue strictly forward by Tab from textarea#content (stop 7) through
        # stop 8 (Send report) and stop 9 (/ask), combining with tab_to_textarea (stops 1..7)
        # to verify the complete 9-stop top-to-bottom keyboard Tab order while edited.
        stop_send = self.chrome.press_tab(shift=False)
        stop_ask = self.chrome.press_tab(shift=False)
        edited_full_order = tab_to_textarea[:-1] + [
            {**tab_to_textarea[-1], "text": fictional_draft},
            stop_send,
            stop_ask,
        ]
        self.assertEqual(
            [(c["tag"], c["id"], c["href"], c["text"]) for c in edited_full_order],
            [
                ("a", "", EMERGENCY_911_TEL, EMERGENCY_911_NUM),
                ("a", "", DEMO_SAFETY_TEL, DEMO_SAFETY_DISPLAY),
                ("a", "", "/emergency-help", "Is this an emergency?"),
                ("a", "", EMERGENCY_911_TEL, EMERGENCY_911_NUM),
                ("a", "", DEMO_SAFETY_TEL, DEMO_SAFETY_DISPLAY),
                ("a", "", "/emergency-help", "Is this an emergency?"),
                ("textarea", "content", "", fictional_draft),
                ("button", "", "", "Send report"),
                ("a", "", "/ask", "Ask a person at the campus"),
            ],
        )
        # From /ask (stop 9), Shift+Tab 2 hops returns to textarea#content (stop 7):
        # hop 1 -> Send report, hop 2 -> textarea#content.
        back_to_textarea = self._tab_to_element("el.id === 'content'", shift=True)
        self.assertEqual(len(back_to_textarea), 2)

        # From textarea#content, 1 Shift+Tab reaches .intake-emergency-guidance Help link.
        hop_to_elevated_help = self._tab_to_element(
            "el.matches('.intake-emergency-guidance a[href=\"/emergency-help\"]')",
            shift=True,
        )
        self.assertEqual(len(hop_to_elevated_help), 1)

        # Observe Space on <a href="/emergency-help">: native anchor does NOT navigate on Space.
        self.chrome.press_space()
        self.assertEqual(self.chrome.eval_js("window.location.pathname"), "/")

        # Activate Help by keyboard Enter only (no backend wait).
        self.proxy.clear_logs()
        t0 = time.monotonic()
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        elapsed_b1_ms = (time.monotonic() - t0) * 1000.0
        self.assertLess(elapsed_b1_ms, 2000.0)
        self.assertEqual([e for e in self.proxy.snapshot_logs() if e.path.startswith("/api/")], [])
        b1_help_focus = self.chrome.active_element_info()
        self.assertEqual(b1_help_focus["tag"], "h1")
        self.assertTrue(b1_help_focus["inEmergencyMain"])

        # Direct return via keyboard-only direct link ("Back to reporting a non-emergency campus issue").
        hops_to_back = self._tab_to_element("el.matches('main[data-emergency-help] a[href=\"/\"]')")
        # From h1 inside main, Tab visits main 911 (1), main 555-0199 (2), Back link (3).
        self.assertEqual(len(hops_to_back), 3)
        self.chrome.press_enter()
        self._wait_for_posture_settled(expect_elevated=True)
        b1_return_surface = self.chrome.measure_surface()
        b1_return_focus = self.chrome.active_element_info()
        self._assert_tel_disarmed_zero_calls(b1_return_surface)
        self.assertEqual(b1_return_surface["pathname"], "/")
        self.assertEqual(b1_return_surface["textareaValue"], "")  # Draft LOST on direct link return!
        self.assertEqual(b1_return_focus["tag"], "h1")
        self.assertEqual(b1_return_focus["text"], "Report a campus issue")

        # Path B2: Type draft again -> Shift+Tab 4 hops from textarea to #standing-safety Help ->
        # Enter -> verify focus stays in #standing-safety -> return via Browser Back ->
        # verify draft LOST and focus stays in #standing-safety!
        self._tab_to_element("el.id === 'content'")
        self.chrome.insert_text(fictional_draft)
        self.assertEqual(
            self.chrome.eval_js("document.getElementById('content').value"),
            fictional_draft,
        )
        hops_to_standing_help = self._tab_to_element(
            "el.matches('#standing-safety a[href=\"/emergency-help\"]')",
            shift=True,
        )
        self.assertEqual(len(hops_to_standing_help), 4)
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        b2_help_focus = self.chrome.active_element_info()
        self.assertEqual(b2_help_focus["tag"], "a")
        self.assertTrue(b2_help_focus["inStandingSafety"])

        self.chrome.browser_back()
        self._wait_for_posture_settled(expect_elevated=True)
        b2_back_surface = self.chrome.measure_surface()
        b2_back_focus = self.chrome.active_element_info()
        self._assert_tel_disarmed_zero_calls(b2_back_surface)
        self.assertEqual(b2_back_surface["pathname"], "/")
        self.assertEqual(b2_back_surface["textareaValue"], "")  # Draft LOST on Browser Back!
        self.assertEqual(b2_back_focus["tag"], "a")
        self.assertTrue(b2_back_focus["inStandingSafety"])

        # Path B3: Elevated Help -> Browser Back (focus WAS on main[data-emergency-help] h1 ->
        # Browser Back moves focus to main h1 "Report a campus issue", draft still LOST).
        self._tab_to_element("el.id === 'content'")
        self.chrome.insert_text(fictional_draft)
        self._tab_to_element("el.matches('.intake-emergency-guidance a[href=\"/emergency-help\"]')", shift=True)
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        self.assertEqual(self.chrome.active_element_info()["tag"], "h1")
        self.chrome.browser_back()
        self._wait_for_posture_settled(expect_elevated=True)
        b3_back_surface = self.chrome.measure_surface()
        b3_back_focus = self.chrome.active_element_info()
        self.assertEqual(b3_back_surface["textareaValue"], "")
        self.assertEqual(b3_back_focus["tag"], "h1")
        self.assertEqual(b3_back_focus["text"], "Report a campus issue")

        # Path B4: AI-unconfigured (closed breaker -> elevate_safety_line=False):
        # 1 Shift+Tab from textarea#content goes directly to #standing-safety Help.
        self._clear_provider_health()
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=False)
        tab_closed = self._tab_to_element("el.id === 'content'")
        self.assertEqual(len(tab_closed), 4)
        self.chrome.insert_text(fictional_draft)
        hop_closed = self._tab_to_element(
            "el.matches('#standing-safety a[href=\"/emergency-help\"]')",
            shift=True,
        )
        self.assertEqual(len(hop_closed), 1)
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        self.chrome.browser_back()
        self._wait_for_posture_settled(expect_elevated=False)
        self.assertEqual(self.chrome.measure_surface()["textareaValue"], "")

        counts = self._table_counts()
        self.assertEqual(counts["spine.reports"], 0)
        self.assertEqual(counts["spine.ai_runs"], 0)
        self.assertEqual(counts["spine.delivery_projections"], 0)
        print(
            f"[M04-T03] b1_elapsed_ms={elapsed_b1_ms:.1f} space_on_anchor_navigates=False "
            f"draft_after_link='' draft_after_back='' "
            f"standing_back_focus={b2_back_focus['tag']}[standing={b2_back_focus['inStandingSafety']}] "
            f"elevated_back_focus={b3_back_focus['tag']}[{b3_back_focus['text']}]",
            flush=True,
        )

    # ── TEST 4: Starting state (c) one unresolved in-flight report (pre-commit vs post-commit) ──

    def test_04_unresolved_inflight_report_pre_commit_vs_post_commit_withheld(self):
        self._open_provider_breaker()
        baseline = self._table_counts()
        self.assertEqual(baseline["spine.reports"], 0)
        self.assertEqual(baseline["spine.cards"], 0)
        self.assertEqual(baseline["spine.ai_runs"], 0)
        self.assertEqual(baseline["spine.delivery_projections"], 0)

        def _verifiable_screen_state(surface: dict) -> dict:
            return {
                "pathname": surface["pathname"],
                "textareaValue": surface["textareaValue"],
                "statusText": surface["statusText"],
                "receiptLinks": surface["receiptLinks"],
                "priorReceiptPresent": surface["priorReceiptPresent"],
                "localStorageLength": surface["localStorageLength"],
                "sessionStorageLength": surface["sessionStorageLength"],
                "cookies": surface["cookies"],
            }

        # ── (C1) Labeled SIMULATED_PRE_COMMIT_HELD_BEFORE_FORWARD ──────────────
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=True)
        pre_ctl = self.proxy.set_mode(LABEL_PRE_COMMIT_HOLD)

        self._tab_to_element("el.id === 'content'")
        self.chrome.insert_text(
            "South Bridge handrail bolt loose on west stair landing (fictional M04 pre-commit rehearsal)"
        )
        # Tab to Send report and press Enter.
        self._tab_to_element("el.matches('button[data-action-key=\"report-submit\"]')")
        self.chrome.press_enter()

        self.assertTrue(pre_ctl.arrived_event.wait(timeout=8.0), "POST /api/reports did not reach proxy")
        self.chrome.wait_for_js(
            "document.querySelector('#report-status .banner--pending') !== null",
            timeout=5.0,
            label="pending banner on pre-commit hold",
        )
        pending_c1 = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(pending_c1)
        self.assertTrue(pending_c1["textareaDisabled"])
        self.assertIn("Not yet received. If this page closes before confirmation, your report is NOT saved.", pending_c1["statusText"])
        self.assertFalse(pre_ctl.upstream_forwarded)
        self.assertEqual(self._table_counts()["spine.reports"], 0)
        self.assertEqual(self._table_counts()["spine.cards"], 0)

        # Observe immediate sequential-focus-starting-point behavior right after Send report disables:
        # activeElement drops to body, and 1 Shift+Tab reaches the elevated Help link directly.
        post_submit_active = self.chrome.active_element_info()
        self.assertEqual(post_submit_active["tag"], "body")
        first_shift_tab_while_pending = self.chrome.press_tab(shift=True)
        self.assertEqual(first_shift_tab_while_pending["href"], "/emergency-help")
        self.assertTrue(first_shift_tab_while_pending["inElevatedGuidance"])

        # Forward Tab from elevated Help skips disabled textarea#content and disabled Sending...
        # button, landing directly on pending banner tel:555-0100, then /ask, then browser chrome (body).
        tab_skip_disabled = self.chrome.press_tab(shift=False)
        self.assertEqual(tab_skip_disabled["href"], DEMO_FACILITIES_TEL)
        tab_last = self.chrome.press_tab(shift=False)
        self.assertEqual(tab_last["href"], "/ask")
        tab_exit = self.chrome.press_tab(shift=False)
        self.assertEqual(tab_exit["tag"], "body")

        # Next full Tab pass from document top walks all 8 pending stops in exact top-to-bottom order.
        pending_full_order = self.chrome.collect_tab_focus_order()
        self.assertEqual(
            [(c["tag"], c["href"], c["inStandingSafety"], c["inElevatedGuidance"]) for c in pending_full_order],
            [
                ("a", EMERGENCY_911_TEL, True, False),
                ("a", DEMO_SAFETY_TEL, True, False),
                ("a", "/emergency-help", True, False),
                ("a", EMERGENCY_911_TEL, False, True),
                ("a", DEMO_SAFETY_TEL, False, True),
                ("a", "/emergency-help", False, True),
                ("a", DEMO_FACILITIES_TEL, False, False),
                ("a", "/ask", False, False),
            ],
        )

        # collect_tab_focus_order stops on wrap to stop 1 (#standing-safety tel:911), so
        # 2 forward Tab hops reach stop 3 (#standing-safety /emergency-help) while pending.
        self.assertEqual(self.chrome.active_element_info()["href"], EMERGENCY_911_TEL)
        t0_c1 = time.monotonic()
        c1_hops = self._tab_to_element("el.matches('#standing-safety a[href=\"/emergency-help\"]')")
        self.assertEqual(len(c1_hops), 2)
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        elapsed_c1_ms = (time.monotonic() - t0_c1) * 1000.0
        self.assertLess(elapsed_c1_ms, 2000.0)

        # Unmounting ReportPage aborted the pending fetch; release proxy gate if still open.
        pre_ctl.release_event.set()
        self.assertTrue(pre_ctl.done_event.wait(timeout=8.0))
        self.assertFalse(pre_ctl.upstream_forwarded)
        self.assertEqual(self._table_counts()["spine.reports"], 0)
        self.assertEqual(self._table_counts()["spine.cards"], 0)

        # Direct return to '/' via visible Back link — NEVER filing a second report.
        self.proxy.reset()
        self._tab_to_element("el.matches('main[data-emergency-help] a[href=\"/\"]')")
        self.chrome.press_enter()
        self._wait_for_posture_settled(expect_elevated=True)
        c1_return_screen = _verifiable_screen_state(self.chrome.measure_surface())
        self.assertEqual(c1_return_screen["textareaValue"], "")
        self.assertEqual(c1_return_screen["statusText"], "")
        self.assertEqual(c1_return_screen["receiptLinks"], [])
        self.assertFalse(c1_return_screen["priorReceiptPresent"])
        self.assertEqual(c1_return_screen["localStorageLength"], 0)
        self.assertEqual(c1_return_screen["sessionStorageLength"], 0)
        self.assertEqual(c1_return_screen["cookies"], "")

        # ── (C2) Labeled SIMULATED_POST_COMMIT_REPLY_WITHHELD ──────────────────
        # Still 0 reports in PG18; now file EXACTLY ONE fictional report whose reply is withheld.
        self.assertEqual(self._table_counts()["spine.reports"], 0)
        post_ctl = self.proxy.set_mode(LABEL_POST_COMMIT_WITHHELD)

        self._tab_to_element("el.id === 'content'")
        self.chrome.insert_text(
            "West Atrium automatic door opener not activating at entry W-2 (fictional M04 post-commit rehearsal)"
        )
        self._tab_to_element("el.matches('button[data-action-key=\"report-submit\"]')")
        self.chrome.press_enter()

        self.assertTrue(
            post_ctl.committed_event.wait(timeout=10.0),
            "Upstream uvicorn did not commit POST /api/reports",
        )
        self.assertTrue(post_ctl.upstream_forwarded)
        self.assertEqual(post_ctl.upstream_status, 200)
        self.assertIsNotNone(post_ctl.upstream_body)
        self.assertEqual(post_ctl.upstream_body["disposition"], "admitted")
        self.assertTrue(post_ctl.upstream_body["safety_line_elevated"])
        committed_receipt = post_ctl.upstream_body["receipt"]
        self.assertIsInstance(committed_receipt, str)
        self.assertEqual(len(committed_receipt), 43)

        # Ground-truth DB proof: report IS durably committed in PG18 while Chrome still shows Sending...
        counts_mid_c2 = self._table_counts()
        self.assertEqual(counts_mid_c2["spine.reports"], 1)
        self.assertEqual(counts_mid_c2["spine.cards"], 1)
        self.assertEqual(counts_mid_c2["spine.ai_runs"], 0)
        self.assertEqual(counts_mid_c2["spine.delivery_projections"], 0)

        pending_c2 = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(pending_c2)
        self.assertTrue(pending_c2["textareaDisabled"])
        self.assertIn("Not yet received. If this page closes before confirmation, your report is NOT saved.", pending_c2["statusText"])

        # While reply is STILL withheld, invoke Help through the real visible member route
        # (.intake-emergency-guidance Help link, 1 Shift+Tab from disabled Send report!).
        t0_c2 = time.monotonic()
        c2_hop = self._tab_to_element(
            "el.matches('.intake-emergency-guidance a[href=\"/emergency-help\"]')",
            shift=True,
        )
        self.assertEqual(len(c2_hop), 1)
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        elapsed_c2_ms = (time.monotonic() - t0_c2) * 1000.0
        self.assertLess(elapsed_c2_ms, 2000.0)
        help_c2_surface = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(help_c2_surface)
        self.assertIn("If someone may be in danger", help_c2_surface["bodyText"])
        self.assertIn(DEMO_SAFETY_DISPLAY, help_c2_surface["bodyText"])

        # Release withheld proxy handler after navigation succeeded.
        post_ctl.release_event.set()
        self.assertTrue(post_ctl.done_event.wait(timeout=8.0))
        self.proxy.reset()

        # Return via Browser Back — NEVER filing a second report.
        self.chrome.browser_back()
        self._wait_for_posture_settled(expect_elevated=True)
        c2_back_screen = _verifiable_screen_state(self.chrome.measure_surface())

        # Also return via direct link from /emergency-help — NEVER filing a second report.
        self._tab_to_element("el.matches('.intake-emergency-guidance a[href=\"/emergency-help\"]')")
        self.chrome.press_enter()
        self.chrome.wait_for_js("document.querySelector('main[data-emergency-help]') !== null", timeout=5.0)
        self._tab_to_element("el.matches('main[data-emergency-help] a[href=\"/\"]')")
        self.chrome.press_enter()
        self._wait_for_posture_settled(expect_elevated=True)
        c2_link_screen = _verifiable_screen_state(self.chrome.measure_surface())

        # Core M04 finding: pre-commit (0 DB rows) and post-commit reply-withheld (1 DB row)
        # produce BYTE-FOR-BYTE IDENTICAL blank on-screen return states; returning member
        # CANNOT verify submission state on screen without filing again.
        self.assertEqual(c2_back_screen, c1_return_screen)
        self.assertEqual(c2_link_screen, c1_return_screen)

        # Verify backend ground truth: STILL exactly 1 report (never filed a second report),
        # 0 ai_runs, 0 delivery_projections, and the unreceived receipt URL IS live on the server.
        counts_final_c2 = self._table_counts()
        self.assertEqual(counts_final_c2["spine.reports"], 1)
        self.assertEqual(counts_final_c2["spine.cards"], 1)
        self.assertEqual(counts_final_c2["spine.ai_runs"], 0)
        self.assertEqual(counts_final_c2["spine.delivery_projections"], 0)

        r_status, _, r_html = self._http_get(f"/r/{committed_receipt}", accept="text/html")
        self.assertEqual(r_status, 200)
        self.assertIn("We have your report.", r_html)
        self.assertIn("You do not need to report it again.", r_html)

        print(
            f"[M04-T04] pre_commit_help_ms={elapsed_c1_ms:.1f}(db_reports=0) "
            f"post_commit_help_ms={elapsed_c2_ms:.1f}(db_reports=1,client_aborted={post_ctl.client_aborted_while_held}) "
            f"return_screen_identical={c2_back_screen == c1_return_screen and c2_link_screen == c1_return_screen} "
            f"server_receipt_live=200",
            flush=True,
        )

    # ── TEST 5: Short viewports (1280x568, 320x568) × enlarged type (100%, 200%) & return ──

    def test_05_short_viewports_and_enlarged_type_200_layout_and_return(self):
        self._open_provider_breaker()
        matrix = [
            ("desktop-short-100", 1280, 568, False, 1.0),
            ("mobile-short-100", 320, 568, True, 1.0),
            ("desktop-short-200", 1280, 568, False, 2.0),
            ("mobile-short-200", 320, 568, True, 2.0),
        ]
        records: list[dict] = []

        for label, vw, vh, mobile, scale in matrix:
            self.chrome.set_viewport(vw, vh, mobile=mobile)

            # 1. Measure /emergency-help directly.
            self.chrome.navigate(f"{self.proxy.base_url}/emergency-help", wait_selector="main[data-emergency-help]")
            font_info = self.chrome.set_font_scale(scale)
            self.assertAlmostEqual(font_info["rootFontPx"], 16.0 * scale, delta=0.5)
            eh = self.chrome.measure_surface()
            self._assert_tel_disarmed_zero_calls(eh)

            # Zero horizontal overflow, zero clipped controls, zero pairwise block overlap.
            self.assertEqual(eh["viewport"]["horizontalOverflowPx"], 0, f"{label} /emergency-help h-overflow")
            self.assertEqual(eh["overlaps"], [], f"{label} /emergency-help overlaps")
            self.assertFalse(any(c["clippedHorizontally"] for c in eh["controls"]), f"{label} /emergency-help h-clip")
            self.assertFalse(any(c["clippedByOverflow"] for c in eh["controls"]), f"{label} /emergency-help overflow-clip")

            # DOM reading order matches top-to-bottom visual order.
            eh_tops = [b["absTop"] for b in eh["blocks"]]
            self.assertEqual(eh_tops, sorted(eh_tops), f"{label} /emergency-help visual order mismatch")

            # Verify margin-top: 8rem on Back link paragraph (128px @ 100%, 256px @ 200%).
            self.assertAlmostEqual(eh["backMarginTopPx"], 128.0 * scale, delta=1.0)

            back_ctrl = next(c for c in eh["controls"] if c["href"] == "/" and c["inEmergencyMain"])
            main_911_ctrl = next(c for c in eh["controls"] if c["href"] == EMERGENCY_911_TEL and c["inEmergencyMain"])
            main_safety_ctrl = next(c for c in eh["controls"] if c["href"] == DEMO_SAFETY_TEL and c["inEmergencyMain"])
            standing_911 = next(c for c in eh["controls"] if c["href"] == EMERGENCY_911_TEL and c["inStandingSafety"])
            standing_safety = next(c for c in eh["controls"] if c["href"] == DEMO_SAFETY_TEL and c["inStandingSafety"])
            standing_help = next(c for c in eh["controls"] if c["href"] == "/emergency-help" and c["inStandingSafety"])
            eh_h1 = next(b for b in eh["blocks"] if b["tag"] == "h1" and b["inEmergencyMain"])
            standing_rect = eh["standingHeaderRect"]
            self.assertIsNotNone(standing_rect)

            # Hit-test every interactive link on /emergency-help after scrolling into view.
            hittest_misses = self.chrome.eval_js(
                """(() => {
                  const misses = [];
                  for (const el of document.querySelectorAll('a[href]')) {
                    el.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' });
                    const rects = [...el.getClientRects()].filter(r => r.width > 1 && r.height > 1);
                    if (rects.length === 0) { misses.push(el.getAttribute('href') + ':no-rect'); continue; }
                    const r = rects[0];
                    const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                    if (!hit || !el.contains(hit)) {
                      misses.push(el.getAttribute('href') + ':obscured');
                    }
                  }
                  window.scrollTo(0, 0);
                  return misses;
                })()"""
            )
            self.assertEqual(hittest_misses, [], f"{label} /emergency-help obscured controls")

            # 2. Measure '/' (breaker open -> elevated guidance present).
            self.chrome.navigate(f"{self.proxy.base_url}/")
            self._wait_for_posture_settled(expect_elevated=True)
            self.chrome.set_font_scale(scale)
            home = self.chrome.measure_surface()
            self._assert_tel_disarmed_zero_calls(home)

            self.assertEqual(home["viewport"]["horizontalOverflowPx"], 0, f"{label} / h-overflow")
            self.assertEqual(home["overlaps"], [], f"{label} / overlaps")
            self.assertFalse(any(c["clippedHorizontally"] for c in home["controls"]), f"{label} / h-clip")
            self.assertFalse(any(c["clippedByOverflow"] for c in home["controls"]), f"{label} / overflow-clip")
            home_tops = [b["absTop"] for b in home["blocks"]]
            self.assertEqual(home_tops, sorted(home_tops), f"{label} / visual order mismatch")

            ta_ctrl = next(c for c in home["controls"] if c["id"] == "content")
            home_standing = home["standingHeaderRect"]
            self.assertIsNotNone(home_standing)

            rec = {
                "label": label,
                "vw": vw,
                "vh": vh,
                "rootFontPx": eh["viewport"]["rootFontPx"],
                "eh_scrollH": eh["viewport"]["scrollHeight"],
                "eh_maxScrollY": eh["viewport"]["maxScrollY"],
                "eh_standing_bottom": standing_rect["absBottom"],
                "eh_standing_above_fold": standing_rect["completelyAboveFold"],
                "eh_standing_911_bottom": standing_911["absBottom"],
                "eh_standing_911_above_fold": standing_911["completelyAboveFold"],
                "eh_standing_safety_bottom": standing_safety["absBottom"],
                "eh_standing_safety_above_fold": standing_safety["completelyAboveFold"],
                "eh_standing_help_bottom": standing_help["absBottom"],
                "eh_standing_help_above_fold": standing_help["completelyAboveFold"],
                "eh_h1_top": eh_h1["absTop"],
                "eh_h1_above_fold": eh_h1["completelyAboveFold"],
                "eh_main911_bottom": main_911_ctrl["absBottom"],
                "eh_main911_above_fold": main_911_ctrl["completelyAboveFold"],
                "eh_safety_bottom": main_safety_ctrl["absBottom"],
                "eh_safety_above_fold": main_safety_ctrl["completelyAboveFold"],
                "eh_back_margin_top": eh["backMarginTopPx"],
                "eh_back_bottom": back_ctrl["absBottom"],
                "eh_back_above_fold": back_ctrl["completelyAboveFold"],
                "eh_back_scroll_needed": back_ctrl["scrollNeededToShowBottom"],
                "home_scrollH": home["viewport"]["scrollHeight"],
                "home_maxScrollY": home["viewport"]["maxScrollY"],
                "home_standing_bottom": home_standing["absBottom"],
                "home_standing_above_fold": home_standing["completelyAboveFold"],
                "home_textarea_top": ta_ctrl["absTop"],
                "home_textarea_above_fold": ta_ctrl["completelyAboveFold"],
                "home_textarea_scroll_needed": ta_ctrl["scrollNeededToShowBottom"],
            }
            records.append(rec)
            print(f"[M04-T05] {json.dumps(rec)}", flush=True)

        # Also measure '/' under AI-unconfigured (elevate_safety_line=False) at mobile-short 320x568 @ 200%
        # to quantify the vertical delta caused by elevated guidance vs. standing header alone.
        self._clear_provider_health()
        self.chrome.set_viewport(320, 568, mobile=True)
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=False)
        self.chrome.set_font_scale(2.0)
        home_unconf_200 = self.chrome.measure_surface()
        self.assertEqual(home_unconf_200["viewport"]["horizontalOverflowPx"], 0)
        self.assertEqual(home_unconf_200["overlaps"], [])
        ta_unconf_200 = next(c for c in home_unconf_200["controls"] if c["id"] == "content")
        print(
            f"[M04-T05-UNCONF] {json.dumps({'label': 'mobile-short-200-unconfigured', 'home_scrollH': home_unconf_200['viewport']['scrollHeight'], 'home_textarea_top': ta_unconf_200['absTop'], 'home_textarea_scroll_needed': ta_unconf_200['scrollNeededToShowBottom']})}",
            flush=True,
        )
        self._open_provider_breaker()

        # Concrete layout assertions reflecting the real measured effects of short viewport + 200% type:
        by_label = {r["label"]: r for r in records}
        # At 1280x568 @ 100%, standing header + main 911 + Campus Safety + Back link are all above the 568px fold.
        self.assertTrue(by_label["desktop-short-100"]["eh_standing_above_fold"])
        self.assertTrue(by_label["desktop-short-100"]["eh_main911_above_fold"])
        self.assertTrue(by_label["desktop-short-100"]["eh_safety_above_fold"])
        self.assertTrue(by_label["desktop-short-100"]["eh_back_above_fold"])
        # At 320x568 @ 200%, 911 & Campus Safety inside #standing-safety remain above the 568px fold,
        # while the full #standing-safety header bottom (including DRAFT mark) crosses 568px and
        # main[data-emergency-help] + Back link (with 8rem = 256px top margin) are pushed below the fold.
        self.assertTrue(by_label["mobile-short-200"]["eh_standing_911_above_fold"])
        self.assertTrue(by_label["mobile-short-200"]["eh_standing_safety_above_fold"])
        self.assertFalse(by_label["mobile-short-200"]["eh_standing_above_fold"])
        self.assertFalse(by_label["mobile-short-200"]["eh_h1_above_fold"])
        self.assertFalse(by_label["mobile-short-200"]["eh_back_above_fold"])
        self.assertGreater(by_label["mobile-short-200"]["eh_back_scroll_needed"], 400.0)
        # At 1280x568 @ 200%, 8rem (=256px) margin pushes Back link below the 568px fold while
        # standing header + main 911 + Campus Safety remain above the fold.
        self.assertTrue(by_label["desktop-short-200"]["eh_main911_above_fold"])
        self.assertTrue(by_label["desktop-short-200"]["eh_safety_above_fold"])
        self.assertFalse(by_label["desktop-short-200"]["eh_back_above_fold"])
        self.assertGreater(by_label["desktop-short-200"]["eh_back_scroll_needed"], 100.0)

        # Direct return exercise at mobile-short 320x568 @ 200% via keyboard Tab + Enter on Back link:
        self.chrome.set_viewport(320, 568, mobile=True)
        self.chrome.navigate(f"{self.proxy.base_url}/emergency-help", wait_selector="main[data-emergency-help]")
        self.chrome.set_font_scale(2.0)
        self._tab_to_element("el.matches('main[data-emergency-help] a[href=\"/\"]')")
        # Browser scrolls focused Back link into view before Enter activates it.
        scroll_y_on_back_focus = self.chrome.eval_js("window.scrollY")
        self.assertGreater(scroll_y_on_back_focus, 0)
        self.chrome.press_enter()
        self._wait_for_posture_settled(expect_elevated=True)
        ret_focus = self.chrome.active_element_info()
        self.assertEqual(self.chrome.eval_js("window.location.pathname"), "/")
        self.assertEqual(ret_focus["tag"], "h1")
        self.assertEqual(ret_focus["text"], "Report a campus issue")

    # ── TEST 6: Cannot-speak support census across all 5 surfaces + live /ask A-1 ──

    def test_06_cannot_speak_support_census_across_all_five_surfaces_and_ask_a1(self):
        self._open_provider_breaker()
        non_voice_emergency_patterns = (
            r"text[- ]to[- ]911",
            r"\btext\s+911\b",
            r"\bsms:",
            r"\b711\b",
            r"\btty\b",
            r"\brelay\b",
            r"\brtt\b",
            r"\btdd\b",
        )

        def _assert_no_non_voice_emergency(text_blob: str, where: str) -> None:
            for pat in non_voice_emergency_patterns:
                self.assertIsNone(
                    re.search(pat, text_blob, re.IGNORECASE),
                    f"Unexpected non-voice emergency pattern {pat!r} on {where}",
                )

        # 1. Surface: '/' (breaker open, plus simulated 503 submit failure banner without writing DB).
        self.chrome.navigate(f"{self.proxy.base_url}/")
        self._wait_for_posture_settled(expect_elevated=True)
        s_home = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(s_home)
        self.assertIn("Do not use this form.", s_home["bodyText"])
        self.assertIn("use the emergency phone numbers at the top of this page.", s_home["bodyText"])
        self.assertIn("Ask a person at the campus", s_home["bodyText"])

        # Trigger live state='failed' banner under SIMULATED_SERVICE_UNAVAILABLE_503 (writes 0 DB rows).
        before_reports = self._table_counts()["spine.reports"]
        self.proxy.set_mode(LABEL_SERVICE_503)
        self._tab_to_element("el.id === 'content'")
        self.chrome.insert_text("East Courtyard ramp lighting dim at dusk (fictional M04 cannot-speak check)")
        self._tab_to_element("el.matches('button[data-action-key=\"report-submit\"]')")
        self.chrome.press_enter()
        self.chrome.wait_for_js(
            "document.querySelector('.report-failure .banner--pending') !== null",
            timeout=5.0,
            label="failed submit banner under simulated 503",
        )
        s_home_failed = self.chrome.measure_surface()
        self.assertEqual(self._table_counts()["spine.reports"], before_reports)
        self.assertIn(f"To reach someone by phone, call Campus Facilities at {DEMO_FACILITIES_DISPLAY}.", s_home_failed["statusText"])
        self.assertIn(f"If anyone is in danger, call {EMERGENCY_911_NUM} now.", s_home_failed["statusText"])
        _assert_no_non_voice_emergency(s_home_failed["bodyText"], "/ (failed submit)")
        self.proxy.reset()

        # 2 & 3. Surfaces: '/emergency-help' AND '#standing-safety'.
        self.chrome.navigate(f"{self.proxy.base_url}/emergency-help", wait_selector="main[data-emergency-help]")
        s_eh = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(s_eh)
        standing_text = self.chrome.eval_js(
            "document.getElementById('standing-safety').innerText.replace(/\\s+/g, ' ').trim()"
        )
        eh_main_text = self.chrome.eval_js(
            "document.querySelector('main[data-emergency-help]').innerText.replace(/\\s+/g, ' ').trim()"
        )
        self.assertIn(f"Emergency? Call {EMERGENCY_911_NUM} now, or Campus Safety at {DEMO_SAFETY_DISPLAY}.", standing_text)
        self.assertIn(f"Call {EMERGENCY_911_NUM} now. Then, if you can, tell Campus Safety: {DEMO_SAFETY_DISPLAY}", eh_main_text)
        self.assertIn("A person answers those numbers.", eh_main_text)
        eh_hrefs = [c["href"] for c in s_eh["controls"]]
        self.assertTrue(all(not h.lower().startswith("sms:") for h in eh_hrefs))
        _assert_no_non_voice_emergency(standing_text, "#standing-safety")
        _assert_no_non_voice_emergency(eh_main_text, "/emergency-help")

        # 4. Surface: web/index.html (raw static HTML + rendered no-script fallback under SIMULATED_ASSETS_503).
        raw_status, _, raw_index_html = self._http_get("/emergency-help", accept="text/html")
        self.assertEqual(raw_status, 200)
        self.assertIn("This page works without scripts. Tap a number to call.", raw_index_html)
        self.assertIn(DEMO_SAFETY_TEL, raw_index_html)
        self.assertIn(DEMO_FACILITIES_TEL, raw_index_html)
        _assert_no_non_voice_emergency(raw_index_html, "web/index.html")

        # 5. Surface: unauthenticated /ask door -> POST /ask -> shield-officer answers proofing_needed -> GET /ask/{token} (A-1).
        self.chrome.navigate(f"{self.proxy.base_url}/ask", wait_selector="form textarea#words")
        s_ask_form = self.chrome.measure_surface()
        self._assert_tel_disarmed_zero_calls(s_ask_form)
        self.assertIn(f"If this is an emergency, call {EMERGENCY_911_NUM} or campus safety now.", s_ask_form["bodyText"])
        self.assertIn("Ask a person at the campus", s_ask_form["bodyText"])
        _assert_no_non_voice_emergency(s_ask_form["bodyText"], "GET /ask")

        # Submit one fictional non-emergency question via live browser form.
        self._tab_to_element("el.id === 'words'")
        self.chrome.insert_text(
            "What record does the fictional campus hold about my earlier ramp lighting inquiry?"
        )
        self._tab_to_element("el.matches('button[type=\"submit\"]')")
        self.chrome.press_enter()
        self.chrome.wait_for_js(
            "document.querySelector('a[href^=\"/ask/\"]') !== null",
            timeout=8.0,
            label="/ask/{token} receipt page",
        )
        ask_link_href = self.chrome.eval_js("document.querySelector('a[href^=\"/ask/\"]').getAttribute('href')")
        self.assertTrue(ask_link_href.startswith("/ask/"))
        ask_token = ask_link_href[len("/ask/"):]

        # Open waiting status page (N-10) first.
        self.chrome.navigate(f"{self.proxy.base_url}{ask_link_href}", wait_selector="body")
        waiting_text = self.chrome.eval_js("document.body.innerText.replace(/\\s+/g, ' ').trim()")
        self.assertIn("A person at the campus has your question. The answer will appear on this page.", waiting_text)

        # Look up the filed request_id via token hash under spine_app and answer with proofing_needed (A-1).
        token_hash = record_requests.hash_of(ask_token)
        self.assertIsNotNone(token_hash)
        with self._spine_app_conn(T1) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT request_id::text FROM spine.record_requests "
                    "WHERE tenant_id = %s AND token_hash = %s",
                    (T1, token_hash),
                )
                req_row = cur.fetchone()
                self.assertIsNotNone(req_row)
                request_id = req_row[0]
            record_requests.answer(
                conn,
                tenant_id=T1,
                request_id=request_id,
                seat="shield-officer",
                answer_class="proofing_needed",
            )

        # Reload /ask/{token} in live Chrome and inspect A-1 verbatim!
        self.chrome.navigate(f"{self.proxy.base_url}{ask_link_href}", wait_selector="body")
        a1_text = self.chrome.eval_js("document.body.innerText.replace(/\\s+/g, ' ').trim()")
        self.assertIn(
            f"To answer, the campus needs to confirm who you are. Call or visit the campus safety office at {DEMO_SAFETY_DISPLAY}",
            a1_text,
        )
        # Critical finding for Q4: the non-voice alternative on A-1 is an UNFILLED LITERAL PLACEHOLDER SLOT!
        self.assertIn("{a way to reach the office for a person who cannot phone or visit}", a1_text)
        self.assertIn("{the office's hours}", a1_text)
        _assert_no_non_voice_emergency(a1_text, "GET /ask/{token} (A-1)")

        counts = self._table_counts()
        self.assertEqual(counts["spine.ai_runs"], 0)
        self.assertEqual(counts["spine.delivery_projections"], 0)
        print(
            "[M04-T06] surfaces_checked=5(home,emergency-help,standing-safety,index.html,ask-A1) "
            "non_voice_emergency_channels=0 ask_a1_unfilled_slot_rendered=True "
            "ai_runs=0 delivery_projections=0",
            flush=True,
        )


if __name__ == "__main__":
    unittest.main()
