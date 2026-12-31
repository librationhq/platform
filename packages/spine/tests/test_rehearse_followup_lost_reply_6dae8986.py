"""Independent Journey B rehearsal witness on main@6dae8986:
"when the reply disappears after a follow-up action".

Exercises the real mounted Vite 8 / React 19 `Escalations`, `Dispatch`,
`LateDisposition`, `CaseRoom`, and `Ledger` panels in headless Chrome 159 CDP
against real loopback `uvicorn` + real PG18 (`spine_app` + `FORCE RLS`) +
closed local fake SMS/email HTTP wires on `127.0.0.1`.

LABELED SIMULATED BOUNDARIES (the ONLY simulated layers in this rehearsal):
  1. `_LoopbackFaultProxy` on `127.0.0.1` between Chrome 159 and `uvicorn`:
     - Case A (`drop_before_server`): reads Chrome's `POST /resolve` and closes
       the TCP socket with 0 bytes BEFORE forwarding to `uvicorn`.
     - Case B (`withhold_after_commit`): forwards Chrome's `POST /resolve` to
       `uvicorn`, verifies `HTTP 200` committed in PG18, then closes Chrome's
       TCP socket with 0 response bytes.
  2. Closed local loopback fake HTTP delivery wires on `127.0.0.1`:
     - SMS: `packages.spine.tests.sms_provider_fake.FakeProvider` driven by
       real `TwilioShapedSms` (`packages.spine.notify.wires.assemble_wires`).
     - Email: `_LoopbackFakeEmailServer` + `_LoopbackFakeEmailAdapter`
       (`wire="fake"`) over `http.client.HTTPConnection("127.0.0.1", port)`.

STRICT NEGATIVE BOUNDARIES HELD AND ASSERTED:
  - NO second closure on any task (`POST /api/console/escalations/*/resolve`
    count == 2 at proxy [1 A, 1 B, 0 C], == 1 at `uvicorn` [0 A, 1 B, 0 C]).
  - Zero page acknowledgments (`0` rows in `spine.pages`, `0` `/pages/*/ack`).
  - Zero permission or access-boundary probes: ONE active non-shield operator
    seat (`r-okafor`) authorized to hold and close these ordinary follow-ups.
  - Zero external traffic (`--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE
    127.0.0.1`), zero real sends, zero dialing, `0` rows in `spine.ai_runs`.
  - Zero mocks (`unittest.mock` not imported), zero tautologies, new
    disconnected fictional synthetic data only (`@example.edu`, dialable
    fictional NANP 555-01xx numbers).
  - Automated browser + local service rehearsal only; zero physical, human,
    or assistive-technology verification credit is claimed.
"""
from __future__ import annotations

import base64
import http.client
import json
import os
import pathlib
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zoneinfo import ZoneInfo

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import wires  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendRefused  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks,
)
from packages.spine.notify.twilio_shape import (  # noqa: E402
    is_dialable_fictional_number,
)
from packages.spine.paging import sweep_pages  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sms_provider_fake import FakeProvider  # noqa: E402

TENANT = db_util.TENANT
CAMPUS_TZ = "America/Los_Angeles"
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)

# Seeded active non-shield on-call seat (0092 + 0137): the SOLE console seat.
OPERATOR_HANDLE = "r-okafor"
OPERATOR_DISPLAY = "R. Okafor"
OPERATOR_PASSWORD = "meridian-sandbox"

# Seeded campus-wide approver (0137) used strictly in DB setup, never in UI.
SEED_APPROVER = "dean-rivera"
# Graph duty seat (0032), not a console seat -> `owed.py` assigns `r-okafor`.
DUTY_SEAT = "seat-access-coordinator"

APP_LOGIN = "reh_fl_6dae8986_app"
APP_PASSWORD = "reh-fl-6dae8986-fictional"

# Disconnected fictional residents, spaces, dialable NANP 555-01xx phones,
# and `@example.edu` addresses.
CASE_A = {
    "label": "case_a",
    "space": "space-reh-fl-alpha",
    "space_label": "Rehearsal Follow-Up Hall Alpha",
    "member_ref": "reh-fl-a-resident",
    "phone": "+12015550191",
    "email": "reh-fl-a@example.edu",
    "closing_reason": (
        "Called desk extension for Case A pre-server drop rehearsal; "
        "spoke directly with resident and confirmed guidance."
    ),
}
CASE_B = {
    "label": "case_b",
    "space": "space-reh-fl-bravo",
    "space_label": "Rehearsal Follow-Up Hall Bravo",
    "member_ref": "reh-fl-b-resident",
    "phone": "+12015550192",
    "email": "reh-fl-b@example.edu",
    "closing_reason": (
        "Checked residence lobby for Case B reply-withheld rehearsal; "
        "confirmed guidance with resident in person."
    ),
}
CONTROL_C = {
    "label": "control_c",
    "space": "space-reh-fl-charlie",
    "space_label": "Rehearsal Follow-Up Hall Charlie",
    "member_ref": "reh-fl-c-resident",
    "phone": "+12015550193",
    "email": "reh-fl-c@example.edu",
    "closing_reason": "",
}
ALL_CASES = (CASE_A, CASE_B, CONTROL_C)

FLAT_MISS_CARD = (
    "no sealed record is readable for that card from this seat — "
    "it may not exist, may belong to another campus, or may have "
    "nothing sealed yet. This refusal does not say which, deliberately."
)

REQUIRED_RLS_TABLES = (
    "restore_reach_tasks",
    "last_inch_holders",
    "delivery_projections",
    "notices",
    "event_staging",
    "events",
    "operators",
    "pages",
)


def _find_free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _find_node_modules() -> pathlib.Path:
    direct = REPO / "web" / "node_modules"
    if (direct / ".bin" / "vite").exists():
        return direct
    common = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "--git-common-dir"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    common_path = pathlib.Path(common)
    if not common_path.is_absolute():
        common_path = (REPO / common_path).resolve()
    shared = common_path.parent / "web" / "node_modules"
    if (shared / ".bin" / "vite").exists():
        return shared
    raise RuntimeError(
        f"node_modules with vite not found at {direct} or {shared}"
    )


def _build_spa_to_tempdir() -> tuple[pathlib.Path, pathlib.Path]:
    """Build Vite 8 SPA strictly outside the tracked repo tree."""
    node_modules = _find_node_modules()
    tmp_root = pathlib.Path(
        tempfile.mkdtemp(prefix="libration-spa-followup-lost-")
    )
    work_web = tmp_root / "web_src"
    dist_dir = tmp_root / "dist"
    shutil.copytree(
        REPO / "web",
        work_web,
        ignore=shutil.ignore_patterns("node_modules", "dist"),
    )
    (work_web / "node_modules").symlink_to(node_modules)
    proc = subprocess.run(
        [str(work_web / "node_modules" / ".bin" / "vite"),
         "build", "--outDir", str(dist_dir)],
        cwd=work_web,
        capture_output=True,
        text=True,
        timeout=120,
    )
    if proc.returncode != 0:
        shutil.rmtree(tmp_root, ignore_errors=True)
        raise RuntimeError(
            f"Vite build failed (rc={proc.returncode}):\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    if not (dist_dir / "index.html").is_file():
        shutil.rmtree(tmp_root, ignore_errors=True)
        raise RuntimeError(f"Vite build produced no index.html in {dist_dir}")
    return tmp_root, dist_dir


def _find_chrome_binary() -> str:
    candidates = [
        os.environ.get("LIBRATION_CHROME_BIN", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
        shutil.which("chrome") or "",
    ]
    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    raise RuntimeError("No executable Chrome/Chromium binary found")


# ── Closed local fake email HTTP wire on 127.0.0.1 (LABELED SIMULATED WIRE) ──
class _LoopbackFakeEmailServer:
    """Closed local HTTP email provider on 127.0.0.1 returning clean 400
    refusals so routine notices produce `channel_failed` follow-ups over real
    loopback HTTP without external traffic."""

    def __init__(self) -> None:
        self.requests: list[dict] = []
        self._lock = threading.Lock()
        parent = self

        class _Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length) if length > 0 else b""
                parsed = json.loads(raw.decode("utf-8")) if raw else {}
                with parent._lock:
                    parent.requests.append({
                        "method": "POST",
                        "path": self.path,
                        "endpoint": parsed.get("endpoint"),
                        "subject": parsed.get("subject"),
                        "client_ref": parsed.get("client_ref"),
                        "status": 400,
                    })
                body = json.dumps({
                    "code": "refused",
                    "detail": "closed loopback fake email wire refused mailbox",
                }).encode("utf-8")
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, fmt: str, *args: object) -> None:
                return

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = int(self._server.server_address[1])
        self._thread = threading.Thread(
            target=self._server.serve_forever,
            name="loopback-fake-email",
            daemon=True,
        )
        self._thread.start()

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)


class _LoopbackFakeEmailAdapter:
    """Real loopback HTTP client speaking only to `_LoopbackFakeEmailServer`."""

    wire = "fake"

    def __init__(self, port: int) -> None:
        self._port = port

    def send(
        self, *, endpoint: str, subject: str, body: str, client_ref: str
    ) -> str:
        payload = json.dumps({
            "endpoint": endpoint,
            "subject": subject,
            "body": body,
            "client_ref": client_ref,
        }).encode("utf-8")
        conn = http.client.HTTPConnection("127.0.0.1", self._port, timeout=5)
        try:
            conn.request(
                "POST",
                "/v1/email/send",
                body=payload,
                headers={"Content-Type": "application/json"},
            )
            resp = conn.getresponse()
            raw = resp.read()
        finally:
            conn.close()
        if resp.status == 200:
            return json.loads(raw.decode("utf-8"))["message_id"]
        raise SendRefused(
            f"loopback fake email wire refused ({resp.status}): "
            f"{raw.decode('utf-8', errors='replace')}"
        )

    def lookup(self, *, client_ref: str) -> None:
        return None


# ── Independent server-side ASGI request observer (ZERO mocks) ───────────────
class _ObservingASGI:
    """Thin ASGI wrapper recording every HTTP request that actually reaches
    `uvicorn` and the HTTP status returned, independent of `_LoopbackFaultProxy`."""

    def __init__(self, inner_app) -> None:
        self._app = inner_app
        self._lock = threading.Lock()
        self.records: list[dict] = []

    async def __call__(self, scope, receive, send) -> None:
        if scope["type"] != "http":
            await self._app(scope, receive, send)
            return
        method = scope.get("method", "")
        path = scope.get("path", "")
        query = scope.get("query_string", b"").decode("latin-1")
        status_holder: list[int | None] = [None]

        async def _send(message) -> None:
            if message["type"] == "http.response.start":
                status_holder[0] = int(message["status"])
            await send(message)

        try:
            await self._app(scope, receive, _send)
        finally:
            with self._lock:
                self.records.append({
                    "method": method,
                    "path": path,
                    "query": query,
                    "status": status_holder[0],
                })

    def snapshot(self) -> list[dict]:
        with self._lock:
            return list(self.records)


class _UvicornLoopbackServer:
    """Real loopback `uvicorn` server on `127.0.0.1`."""

    def __init__(self, asgi_app) -> None:
        self.port = _find_free_loopback_port()
        config = uvicorn.Config(
            app=asgi_app,
            host="127.0.0.1",
            port=self.port,
            log_level="warning",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(
            target=self._server.run,
            name="uvicorn-loopback",
            daemon=True,
        )
        self._thread.start()
        self._wait_ready()

    def _wait_ready(self) -> None:
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if self._server.started:
                try:
                    conn = http.client.HTTPConnection(
                        "127.0.0.1", self.port, timeout=2
                    )
                    conn.request("GET", "/healthz")
                    resp = conn.getresponse()
                    resp.read()
                    conn.close()
                    if resp.status == 200:
                        return
                except OSError:
                    pass
            time.sleep(0.05)
        raise RuntimeError(f"uvicorn did not become ready on 127.0.0.1:{self.port}")

    def close(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10)


# ── LABELED SIMULATED FAULT BOUNDARY: _LoopbackFaultProxy ────────────────────
class _LoopbackFaultProxy:
    """Clearly labeled simulated network fault boundary on `127.0.0.1` sitting
    between Chrome 159 and loopback `uvicorn`.

    Only two scripted paths are faulted (at most once each):
      - `drop_before_server_paths`: reads the full HTTP request from Chrome and
        closes the TCP socket with 0 response bytes without connecting to
        `uvicorn`.
      - `withhold_reply_paths`: forwards the full HTTP request to `uvicorn`,
        reads the full HTTP response from `uvicorn`, records the upstream
        status/body, and closes Chrome's TCP socket with 0 response bytes.
    All other HTTP requests are proxied faithfully with `Connection: close`.
    """

    def __init__(self, upstream_port: int) -> None:
        self._upstream_port = upstream_port
        self._drop_before_server: set[tuple[str, str]] = set()
        self._withhold_after_commit: set[tuple[str, str]] = set()
        self._lock = threading.Lock()
        self.events: list[dict] = []
        self._stop = threading.Event()
        self._listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._listener.bind(("127.0.0.1", 0))
        self._listener.listen(64)
        self._listener.settimeout(0.2)
        self.port = int(self._listener.getsockname()[1])
        self._workers: list[threading.Thread] = []
        self._accept_thread = threading.Thread(
            target=self._accept_loop,
            name="loopback-fault-proxy",
            daemon=True,
        )
        self._accept_thread.start()

    def arm_drop_before_server(self, method: str, path: str) -> None:
        with self._lock:
            self._drop_before_server.add((method.upper(), path))

    def arm_withhold_after_commit(self, method: str, path: str) -> None:
        with self._lock:
            self._withhold_after_commit.add((method.upper(), path))

    def snapshot(self) -> list[dict]:
        with self._lock:
            return list(self.events)

    def _accept_loop(self) -> None:
        while not self._stop.is_set():
            try:
                client_sock, _ = self._listener.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            t = threading.Thread(
                target=self._handle_client,
                args=(client_sock,),
                daemon=True,
            )
            self._workers.append(t)
            t.start()

    @staticmethod
    def _read_http_request(
        sock: socket.socket,
    ) -> tuple[str, str, str, list[tuple[str, str]], bytes] | None:
        sock.settimeout(10.0)
        buf = bytearray()
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(65536)
            if not chunk:
                return None
            buf.extend(chunk)
        sep = buf.index(b"\r\n\r\n")
        head_bytes = bytes(buf[:sep])
        body_buf = bytearray(buf[sep + 4:])
        lines = head_bytes.decode("latin-1").split("\r\n")
        req_parts = lines[0].split(" ", 2)
        if len(req_parts) != 3:
            return None
        method, target, version = req_parts
        headers: list[tuple[str, str]] = []
        content_length = 0
        is_chunked = False
        for line in lines[1:]:
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            k_s, v_s = k.strip(), v.strip()
            headers.append((k_s, v_s))
            if k_s.lower() == "content-length":
                content_length = int(v_s)
            elif k_s.lower() == "transfer-encoding" and "chunked" in v_s.lower():
                is_chunked = True
        if is_chunked:
            decoded = bytearray()
            while True:
                while b"\r\n" not in body_buf:
                    chunk = sock.recv(65536)
                    if not chunk:
                        break
                    body_buf.extend(chunk)
                idx = body_buf.index(b"\r\n")
                size = int(bytes(body_buf[:idx]).split(b";", 1)[0], 16)
                del body_buf[:idx + 2]
                if size == 0:
                    while len(body_buf) < 2:
                        chunk = sock.recv(65536)
                        if not chunk:
                            break
                        body_buf.extend(chunk)
                    break
                while len(body_buf) < size + 2:
                    chunk = sock.recv(65536)
                    if not chunk:
                        break
                    body_buf.extend(chunk)
                decoded.extend(body_buf[:size])
                del body_buf[:size + 2]
            body = bytes(decoded)
        else:
            while len(body_buf) < content_length:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                body_buf.extend(chunk)
            body = bytes(body_buf[:content_length])
        return method, target, version, headers, body

    @staticmethod
    def _build_upstream_bytes(
        method: str,
        target: str,
        headers: list[tuple[str, str]],
        body: bytes,
    ) -> bytes:
        out_headers: list[str] = [f"{method} {target} HTTP/1.1"]
        for k, v in headers:
            lk = k.lower()
            if lk in ("connection", "proxy-connection", "keep-alive",
                      "transfer-encoding", "content-length"):
                continue
            out_headers.append(f"{k}: {v}")
        if body or method.upper() in ("POST", "PUT", "PATCH"):
            out_headers.append(f"Content-Length: {len(body)}")
        out_headers.append("Connection: close")
        return ("\r\n".join(out_headers) + "\r\n\r\n").encode("latin-1") + body

    @staticmethod
    def _parse_response_status(raw_resp: bytes) -> tuple[int, bytes]:
        sep = raw_resp.find(b"\r\n\r\n")
        if sep < 0:
            return 0, b""
        first_line = raw_resp[:sep].split(b"\r\n", 1)[0].decode("latin-1")
        parts = first_line.split(" ", 2)
        status = int(parts[1]) if len(parts) >= 2 and parts[1].isdigit() else 0
        return status, raw_resp[sep + 4:]

    @staticmethod
    def _ensure_connection_close(raw_resp: bytes) -> bytes:
        sep = raw_resp.find(b"\r\n\r\n")
        if sep < 0:
            return raw_resp
        lines = raw_resp[:sep].decode("latin-1").split("\r\n")
        filtered = [lines[0]]
        for line in lines[1:]:
            if line.lower().startswith("connection:"):
                continue
            filtered.append(line)
        filtered.append("Connection: close")
        return ("\r\n".join(filtered) + "\r\n\r\n").encode("latin-1") + raw_resp[sep + 4:]

    def _forward_to_upstream(self, req_bytes: bytes) -> bytes:
        with socket.create_connection(
            ("127.0.0.1", self._upstream_port), timeout=15.0
        ) as up:
            up.sendall(req_bytes)
            chunks = bytearray()
            while True:
                data = up.recv(65536)
                if not data:
                    break
                chunks.extend(data)
            return bytes(chunks)

    def _handle_client(self, client_sock: socket.socket) -> None:
        try:
            parsed = self._read_http_request(client_sock)
            if parsed is None:
                return
            method, target, _version, headers, body = parsed
            path = target.split("?", 1)[0]
            key = (method.upper(), path)
            with self._lock:
                drop_pre = key in self._drop_before_server
                withhold_post = key in self._withhold_after_commit

            if drop_pre:
                with self._lock:
                    self.events.append({
                        "method": method.upper(),
                        "path": path,
                        "target": target,
                        "action": "dropped_before_server",
                        "upstream_status": None,
                        "request_body": body.decode("utf-8", errors="replace"),
                        "response_bytes_to_client": 0,
                    })
                # Drop TCP connection with 0 response bytes before uvicorn sees it.
                return

            upstream_req = self._build_upstream_bytes(
                method, target, headers, body
            )
            raw_resp = self._forward_to_upstream(upstream_req)
            status, resp_body = self._parse_response_status(raw_resp)

            if withhold_post:
                with self._lock:
                    self.events.append({
                        "method": method.upper(),
                        "path": path,
                        "target": target,
                        "action": "forwarded_reply_withheld",
                        "upstream_status": status,
                        "request_body": body.decode("utf-8", errors="replace"),
                        "upstream_body": resp_body.decode("utf-8", errors="replace"),
                        "response_bytes_to_client": 0,
                    })
                # Server committed HTTP 200; withhold 100% of reply bytes from Chrome.
                return

            out_resp = self._ensure_connection_close(raw_resp)
            with self._lock:
                self.events.append({
                    "method": method.upper(),
                    "path": path,
                    "target": target,
                    "action": "forwarded",
                    "upstream_status": status,
                    "response_bytes_to_client": len(out_resp),
                })
            client_sock.sendall(out_resp)
        except OSError:
            return
        finally:
            try:
                client_sock.close()
            except OSError:
                pass

    def close(self) -> None:
        self._stop.set()
        try:
            self._listener.close()
        except OSError:
            pass
        self._accept_thread.join(timeout=5)
        for t in self._workers:
            t.join(timeout=2)


# ── Headless Chrome 159 stdlib-only CDP driver (127.0.0.1 loopback only) ─────
class _Chrome159CDP:
    """Minimal stdlib-only Chrome 159 CDP client using RFC 6455 over 127.0.0.1."""

    def __init__(self) -> None:
        chrome = _find_chrome_binary()
        self._profile = pathlib.Path(
            tempfile.mkdtemp(prefix="libration-chrome159-fl-")
        )
        self._proc = subprocess.Popen(
            [
                chrome,
                "--headless=new",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-gpu",
                "--disable-background-networking",
                "--disable-sync",
                "--disable-extensions",
                "--disable-component-update",
                "--metrics-recording-only",
                "--mute-audio",
                "--window-size=1280,960",
                f"--user-data-dir={self._profile}",
                "--remote-debugging-port=0",
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                "about:blank",
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self._sock: socket.socket | None = None
        self._buf = bytearray()
        self._next_id = 0
        self.session_id: str | None = None
        self.browser_version: dict = {}
        self.console_errors: list[str] = []
        self.page_errors: list[str] = []
        self._pending_events: list[dict] = []
        self._connect()

    def _connect(self) -> None:
        port_file = self._profile / "DevToolsActivePort"
        deadline = time.monotonic() + 20.0
        lines: list[str] = []
        while time.monotonic() < deadline:
            if self._proc.poll() is not None:
                err = self._proc.stderr.read().decode("utf-8", errors="replace")
                raise RuntimeError(
                    f"Chrome exited early (rc={self._proc.returncode}): {err[:600]}"
                )
            if port_file.exists():
                lines = port_file.read_text(encoding="utf-8").strip().splitlines()
                if len(lines) >= 2 and lines[0].isdigit():
                    break
            time.sleep(0.05)
        if len(lines) < 2:
            raise RuntimeError("Timed out waiting for Chrome DevToolsActivePort")
        port, ws_path = int(lines[0]), lines[1]
        sock = socket.create_connection(("127.0.0.1", port), timeout=20.0)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        handshake = (
            f"GET {ws_path} HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        sock.sendall(handshake)
        raw = bytearray()
        while b"\r\n\r\n" not in raw:
            chunk = sock.recv(4096)
            if not chunk:
                raise RuntimeError("EOF during Chrome CDP WebSocket handshake")
            raw.extend(chunk)
        sep = raw.index(b"\r\n\r\n")
        head = bytes(raw[:sep])
        if not head.startswith(b"HTTP/1.1 101"):
            raise RuntimeError(f"Unexpected CDP WS handshake: {head!r}")
        self._sock = sock
        self._buf = bytearray(raw[sep + 4:])
        self.browser_version = self.send_browser("Browser.getVersion")
        targets = self.send_browser("Target.getTargets")["targetInfos"]
        page_target = next(
            (t for t in targets if t.get("type") == "page"), None
        )
        if page_target is None:
            created = self.send_browser(
                "Target.createTarget", {"url": "about:blank"}
            )
            target_id = created["targetId"]
        else:
            target_id = page_target["targetId"]
        attached = self.send_browser(
            "Target.attachToTarget", {"targetId": target_id, "flatten": True}
        )
        self.session_id = attached["sessionId"]
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Page.bringToFront")

    def _ws_send_frame(self, opcode: int, data: bytes) -> None:
        if self._sock is None:
            raise RuntimeError("Chrome CDP WebSocket is not connected")
        mask = os.urandom(4)
        n = len(data)
        header = bytearray([0x80 | opcode])
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
        self._sock.sendall(bytes(header) + masked)

    def _ws_recv_text(self, timeout: float = 20.0) -> str:
        if self._sock is None:
            raise RuntimeError("Chrome CDP WebSocket is not connected")
        self._sock.settimeout(timeout)

        def need(k: int) -> None:
            while len(self._buf) < k:
                chunk = self._sock.recv(65536)
                if not chunk:
                    raise RuntimeError("Chrome CDP WebSocket EOF")
                self._buf.extend(chunk)

        assembled = bytearray()
        while True:
            need(2)
            b0, b1 = self._buf[0], self._buf[1]
            fin = bool(b0 & 0x80)
            opcode = b0 & 0x0F
            masked = bool(b1 & 0x80)
            n = b1 & 0x7F
            off = 2
            if n == 126:
                need(4)
                n = struct.unpack("!H", self._buf[2:4])[0]
                off = 4
            elif n == 127:
                need(10)
                n = struct.unpack("!Q", self._buf[2:10])[0]
                off = 10
            mask_key = b""
            if masked:
                need(off + 4)
                mask_key = bytes(self._buf[off:off + 4])
                off += 4
            need(off + n)
            payload = bytes(self._buf[off:off + n])
            del self._buf[:off + n]
            if masked:
                payload = bytes(
                    b ^ mask_key[i & 3] for i, b in enumerate(payload)
                )
            if opcode == 0x8:
                raise RuntimeError("Chrome CDP WebSocket closed by peer")
            if opcode == 0x9:
                self._ws_send_frame(0xA, payload)
                continue
            if opcode == 0xA:
                continue
            if opcode in (0x1, 0x0):
                assembled.extend(payload)
                if fin:
                    return assembled.decode("utf-8")

    def _dispatch_rpc(
        self, method: str, params: dict | None, session_id: str | None
    ) -> dict:
        self._next_id += 1
        call_id = self._next_id
        msg: dict = {"id": call_id, "method": method}
        if params is not None:
            msg["params"] = params
        if session_id is not None:
            msg["sessionId"] = session_id
        self._ws_send_frame(0x1, json.dumps(msg).encode("utf-8"))
        while True:
            raw = self._ws_recv_text()
            pkt = json.loads(raw)
            if pkt.get("id") == call_id:
                if "error" in pkt:
                    raise RuntimeError(f"CDP {method} error: {pkt['error']}")
                return pkt.get("result", {})
            evt = pkt.get("method")
            if evt:
                self._pending_events.append(pkt)
            if evt == "Runtime.exceptionThrown":
                self.page_errors.append(json.dumps(pkt.get("params", {})))
            elif evt == "Runtime.consoleAPICalled":
                p = pkt.get("params", {})
                if p.get("type") == "error":
                    self.console_errors.append(json.dumps(p))

    def send_browser(self, method: str, params: dict | None = None) -> dict:
        return self._dispatch_rpc(method, params, None)

    def send(self, method: str, params: dict | None = None) -> dict:
        return self._dispatch_rpc(method, params, self.session_id)

    def _wait_for_event(self, event_name: str, *, timeout: float = 20.0) -> dict:
        deadline = time.monotonic() + timeout
        while True:
            for idx, pkt in enumerate(self._pending_events):
                if (
                    pkt.get("method") == event_name
                    and pkt.get("sessionId") == self.session_id
                ):
                    self._pending_events.pop(idx)
                    return pkt.get("params", {})
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise AssertionError(
                    f"Timed out waiting for CDP event {event_name!r}"
                )
            raw = self._ws_recv_text(timeout=remaining)
            pkt = json.loads(raw)
            evt = pkt.get("method")
            if evt == "Runtime.exceptionThrown":
                self.page_errors.append(json.dumps(pkt.get("params", {})))
            elif evt == "Runtime.consoleAPICalled":
                p = pkt.get("params", {})
                if p.get("type") == "error":
                    self.console_errors.append(json.dumps(p))
            if evt == event_name and pkt.get("sessionId") == self.session_id:
                return pkt.get("params", {})

    def navigate(self, url: str) -> None:
        self._pending_events.clear()
        self.send("Page.navigate", {"url": url})
        self._wait_for_event("Page.loadEventFired", timeout=20.0)
        self.wait_for_js("document.readyState === 'complete'", timeout=15.0)

    def reload(self) -> None:
        self._pending_events.clear()
        self.send("Page.reload", {"ignoreCache": True})
        self._wait_for_event("Page.loadEventFired", timeout=20.0)
        self.wait_for_js("document.readyState === 'complete'", timeout=15.0)

    def eval_js(self, expr: str, *, await_promise: bool = False):
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": expr,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
        )
        if "exceptionDetails" in res:
            raise RuntimeError(
                f"JS evaluation failed: {res['exceptionDetails']}"
            )
        return res.get("result", {}).get("value")

    def wait_for_js(
        self, predicate_expr: str, *, timeout: float = 15.0
    ):
        deadline = time.monotonic() + timeout
        last_val = None
        while time.monotonic() < deadline:
            last_val = self.eval_js(predicate_expr)
            if last_val:
                return last_val
            time.sleep(0.05)
        raise AssertionError(
            f"Timed out after {timeout:.1f}s waiting for JS: {predicate_expr} "
            f"(last={last_val!r})"
        )

    def press_key(self, key: str, code: str, key_code: int) -> None:
        base = {
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": key_code,
            "nativeVirtualKeyCode": key_code,
        }
        self.send("Input.dispatchKeyEvent", {"type": "rawKeyDown", **base})
        if key == "Enter":
            self.send(
                "Input.dispatchKeyEvent",
                {"type": "char", "text": "\r", "unmodifiedText": "\r", **base},
            )
        self.send("Input.dispatchKeyEvent", {"type": "keyUp", **base})

    def press_tab(self) -> None:
        self.press_key("Tab", "Tab", 9)

    def press_enter(self) -> None:
        self.press_key("Enter", "Enter", 13)

    def insert_text(self, text: str) -> None:
        self.send("Input.insertText", {"text": text})

    def tab_to_element_id(self, element_id: str, max_tabs: int = 40) -> int:
        for step in range(1, max_tabs + 1):
            self.press_tab()
            active_id = self.eval_js(
                "document.activeElement ? document.activeElement.id : ''"
            )
            if active_id == element_id:
                return step
        cur = self.eval_js(
            "(() => { const a = document.activeElement; "
            "return a ? {tag: a.tagName, id: a.id, cls: a.className} : null; })()"
        )
        raise AssertionError(
            f"Could not reach #{element_id} via {max_tabs} real CDP Tab presses "
            f"(ended at {cur!r})"
        )

    def fetch_json(self, path: str) -> dict:
        expr = (
            "(async () => {"
            f"  const r = await fetch({json.dumps(path)});"
            "  const text = await r.text();"
            "  let body = null;"
            "  try { body = JSON.parse(text); } catch {}"
            "  return {status: r.status, ok: r.ok, text, body};"
            "})()"
        )
        return self.eval_js(expr, await_promise=True)

    def close(self) -> None:
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
            self._sock = None
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5)
        for stream in (self._proc.stdout, self._proc.stderr):
            if stream is not None:
                stream.close()
        shutil.rmtree(self._profile, ignore_errors=True)


class FollowUpLostReplyRehearsal6dae8986(unittest.TestCase):
    """Independent Journey B rehearsal on main@6dae8986:
    pre-server TCP drop (Case A) vs post-commit HTTP reply withheld (Case B)
    vs untouched open duty (Control C)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._saved_env = {
            k: os.environ.get(k)
            for k in (
                "SPINE_DATABASE_URL",
                "SPINE_TENANT_ID",
                "SPINE_SESSION_SECRET",
                "SPINE_SMS_FAKE_PORT",
                "SPINE_TEST_WORKER",
                "LIBRATION_PG_WORKER",
            )
        }
        cls.addClassCleanup(cls._restore_env)

        # Build Vite SPA strictly outside the tracked repository tree.
        cls._spa_tmp, cls._spa_dist = _build_spa_to_tempdir()
        cls.addClassCleanup(shutil.rmtree, cls._spa_tmp, True)

        # Real PG18 worker container (torn down cleanly on class cleanup).
        cls.addClassCleanup(db_util.remove_container)
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        cls.owner_conn = psycopg.connect(
            db_util.DSN, autocommit=True, application_name="reh-fl-owner"
        )
        cls.addClassCleanup(cls.owner_conn.close)

        with cls.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (TENANT,),
            )
            cls.release, cls.ontology = cur.fetchone()
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, TENANT),
            )
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_app_login)

        cls.app_dsn = make_conninfo(
            db_util.DSN,
            user=APP_LOGIN,
            password=APP_PASSWORD,
            options="-c role=spine_app",
        )
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "reh-followup-lost-6dae8986-secret"

        cls.app_conn = psycopg.connect(
            cls.app_dsn, autocommit=True, application_name="reh-fl-spine-app"
        )
        cls.addClassCleanup(cls.app_conn.close)
        with cls.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))

        # Closed local fake SMS HTTP wire (`FakeProvider` subprocess) and
        # closed local fake email HTTP wire (`_LoopbackFakeEmailServer`).
        cls.sms_fake = FakeProvider(
            account=wires.FAKE_ACCOUNT,
            secret=wires.FAKE_CREDENTIAL,
            sender=wires.FAKE_SENDER,
            fates={
                case["phone"]: {"fate": "refuse"} for case in ALL_CASES
            },
        )
        cls.addClassCleanup(cls.sms_fake.stop)
        cls.sms_adapter, cls.sms_boot_line = wires.assemble_wires(
            {wires.PORT_VARIABLE: str(cls.sms_fake.port)}
        )

        cls.email_fake = _LoopbackFakeEmailServer()
        cls.addClassCleanup(cls.email_fake.close)
        cls.email_adapter = _LoopbackFakeEmailAdapter(cls.email_fake.port)

        # Mount the temp Vite SPA onto the real FastAPI app and serve via
        # loopback `uvicorn` behind `_LoopbackFaultProxy`.
        from packages.spine.api.app import app as real_app, mount_console

        cls._real_app = real_app
        cls._orig_route_count = len(real_app.routes)
        cls._orig_exc_handlers = dict(real_app.exception_handlers)
        mount_console(real_app, cls._spa_dist)
        cls.addClassCleanup(cls._unmount_spa)

        cls.observer = _ObservingASGI(real_app)
        cls.api_server = _UvicornLoopbackServer(cls.observer)
        cls.addClassCleanup(cls.api_server.close)

        cls.proxy = _LoopbackFaultProxy(cls.api_server.port)
        cls.addClassCleanup(cls.proxy.close)

        cls.browser = _Chrome159CDP()
        cls.addClassCleanup(cls.browser.close)

    @classmethod
    def _unmount_spa(cls) -> None:
        cls._real_app.routes[:] = cls._real_app.routes[:cls._orig_route_count]
        cls._real_app.exception_handlers.clear()
        cls._real_app.exception_handlers.update(cls._orig_exc_handlers)
        cls._real_app.middleware_stack = None

    @classmethod
    def _drop_app_login(cls) -> None:
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as c:
                c.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE usename = %s",
                    (APP_LOGIN,),
                )
                c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
        except psycopg.Error:
            pass

    @classmethod
    def _restore_env(cls) -> None:
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def _q(self, conn, sql: str, args=()):
        with conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    def _seed_three_ordinary_follow_ups(self) -> dict[str, dict]:
        """Seed 3 clean routine cards/notices (Case A, Case B, Control C),
        drive real loopback SMS + email wires to `failed`, open 3 ordinary
        follow-ups (`high_need=False`, `reason='channel_failed'`, held by
        `r-okafor`, `0` `spine.pages`), leaving `spine.events` pre-fold."""
        seeded: dict[str, dict] = {}
        for case in ALL_CASES:
            self.assertTrue(
                is_dialable_fictional_number(case["phone"]),
                case["phone"],
            )
            self.assertTrue(case["email"].endswith("@example.edu"))
            self._q(
                self.owner_conn,
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
                "'{\"source_document\":\"rehearsal-plan.pdf\"}')",
                (TENANT, self.release, self.ontology, case["space"],
                 case["space_label"]),
            )
            self._q(
                self.owner_conn,
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                (TENANT, case["member_ref"], case["space"],
                 NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            for channel, endpoint in (
                ("sms", case["phone"]),
                ("email", case["email"]),
            ):
                self._q(
                    self.owner_conn,
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s,false)",
                    (TENANT, case["member_ref"], channel, endpoint,
                     NOW - timedelta(hours=1), NOW),
                )
            [(card_id,)] = self._q(
                self.app_conn,
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s,'triaged','none','none') RETURNING card_id::text",
                (TENANT,),
            )
            drafted = assess_and_draft(
                self.app_conn,
                tenant_id=TENANT,
                card_id=card_id,
                entities=[case["space"]],
                owner_ref=DUTY_SEAT,
                now=NOW,
                urgency="routine",
            )
            notice_id = str(drafted["notice_id"])
            record_approval(
                self.app_conn,
                tenant_id=TENANT,
                notice_id=notice_id,
                approver_ref=SEED_APPROVER,
                reason=f"Routine guidance for {case['space_label']}",
            )
            seeded[case["label"]] = {
                **case,
                "card_id": card_id,
                "notice_id": notice_id,
            }

        # Pick a daytime send_clock in America/Los_Angeles strictly before expiry.
        [(db_now,)] = self._q(self.app_conn, "SELECT now()")
        la = ZoneInfo(CAMPUS_TZ)
        local_now = db_now.astimezone(la)
        if 8 <= local_now.hour <= 17:
            send_clock_1 = db_now
        else:
            noon = local_now.replace(hour=12, minute=0, second=0, microsecond=0)
            if noon < local_now:
                noon += timedelta(days=1)
            send_clock_1 = noon.astimezone(timezone.utc)
        send_clock_2 = send_clock_1 + timedelta(hours=2)

        # Beat 1: SMS over real loopback `FakeProvider` -> refused (`failed`);
        # email deferred by routine cascade.
        worker._dispatch(
            self.app_conn,
            tenant_id=TENANT,
            adapter=self.sms_adapter,
            email_adapter=self.email_adapter,
            claimant="reh-fl-worker",
            send_clock=send_clock_1,
        )
        # Beat 2: deferred email over real loopback `_LoopbackFakeEmailServer`
        # -> refused (`failed`).
        worker._dispatch(
            self.app_conn,
            tenant_id=TENANT,
            adapter=self.sms_adapter,
            email_adapter=self.email_adapter,
            claimant="reh-fl-worker",
            send_clock=send_clock_2,
        )

        # Open restore-reach tasks in deterministic A -> B -> C order.
        for label in ("case_a", "case_b", "control_c"):
            opened = open_restore_reach_tasks(
                self.app_conn,
                tenant_id=TENANT,
                notice_id=seeded[label]["notice_id"],
            )
            self.assertEqual(len(opened), 1, opened)
            self.assertEqual(opened[0]["reason"], "channel_failed")
            self.assertFalse(opened[0]["high_need"])
            seeded[label]["task_id"] = str(opened[0]["task_id"])

        # Run page lane sweep and confirm ZERO pages opened (ordinary tasks).
        page_out = sweep_pages(
            self.app_conn,
            tenant_id=TENANT,
            window_at=lambda _m: "business_hours",
            now=NOW,
        )
        self.assertEqual(page_out.get("high_need_pages", 0), 0, page_out)
        return seeded

    def _db_delivery_rows(self, notice_id: str) -> list[tuple]:
        return self._q(
            self.app_conn,
            "SELECT delivery_id::text, recipient_ref, channel, state, "
            "receipt_ref, detail, accepted_at, updated_at "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s "
            "ORDER BY channel, recipient_ref",
            (TENANT, notice_id),
        )

    def _db_task_row(self, task_id: str) -> dict:
        cols = (
            "task_id", "notice_id", "member_ref", "reason", "high_need",
            "opened_at", "resolved_at", "resolved_by", "resolved_reason",
        )
        [row] = self._q(
            self.app_conn,
            "SELECT task_id::text, notice_id::text, member_ref, reason, "
            "high_need, opened_at, resolved_at, resolved_by, resolved_reason "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (TENANT, task_id),
        )
        return dict(zip(cols, row))

    def _db_holder_row(self, task_id: str) -> dict:
        cols = (
            "holding_id", "holder_ref", "basis", "assigned_at",
            "ack_deadline", "acked_at", "ended_at", "ended_reason",
        )
        [row] = self._q(
            self.app_conn,
            "SELECT holding_id::text, holder_ref, basis, assigned_at, "
            "ack_deadline, acked_at, ended_at, ended_reason "
            "FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s AND ended_at IS NULL",
            (TENANT, task_id),
        )
        return dict(zip(cols, row))

    def _sign_in_operator(self) -> None:
        base_url = f"http://127.0.0.1:{self.proxy.port}/console"
        self.browser.navigate(base_url)
        self.browser.wait_for_js(
            "Boolean(document.querySelector('#op-handle') && "
            "document.querySelector('#op-password'))"
        )
        self.browser.eval_js("document.querySelector('#op-handle').focus()")
        self.browser.insert_text(OPERATOR_HANDLE)
        self.browser.press_tab()
        self.browser.insert_text(OPERATOR_PASSWORD)
        self.browser.press_enter()
        self.browser.wait_for_js(
            "Boolean(document.querySelector('section.escalations .esccard') "
            "&& document.querySelector('section.dispatch .esccard'))"
        )

    def _read_escalations_dom(self) -> dict:
        return self.browser.eval_js(
            """(() => {
              const sec = document.querySelector('section.escalations');
              if (!sec) return null;
              const rows = [...sec.querySelectorAll('.esc')].map((row) => {
                const input = row.querySelector('input.reasonin');
                const btn = row.querySelector('button.signhold');
                const confirmBtn = row.querySelector('.confirmstep button.fill');
                const refused = [...row.querySelectorAll('.refused')].map((n) => ({
                  role: n.getAttribute('role'),
                  text: n.textContent || '',
                }));
                const alerts = [...row.querySelectorAll('[role="alert"]')].map((n) => n.textContent || '');
                const statuses = [...row.querySelectorAll('[role="status"]')].map((n) => ({
                  cls: n.className,
                  text: n.textContent || '',
                }));
                return {
                  cls: row.className,
                  kick: (row.querySelector('.esckick')?.textContent || '').trim(),
                  who: (row.querySelector('.escwho')?.textContent || '').trim(),
                  why: (row.querySelector('.escwhy')?.textContent || '').trim(),
                  meta: [...row.querySelectorAll('.escmeta')].map((m) => (m.textContent || '').trim()),
                  inputId: input ? input.id : null,
                  draft: input ? input.value : null,
                  inputDisabled: input ? input.disabled : null,
                  closeId: btn ? btn.id : null,
                  closeDisabled: btn ? btn.disabled : null,
                  confirmOpen: Boolean(row.querySelector('.confirmstep')),
                  confirmId: confirmBtn ? confirmBtn.id : null,
                  refused,
                  statuses,
                  alerts,
                };
              });
              const buttons = [...sec.querySelectorAll('button')].map((b) => ({
                id: b.id,
                text: (b.textContent || '').trim(),
              }));
              const links = [...sec.querySelectorAll('a')].map((a) => ({
                href: a.getAttribute('href'),
                text: (a.textContent || '').trim(),
              }));
              const topStatuses = [...sec.querySelectorAll('[role="status"], [role="alert"]')]
                .map((n) => ({role: n.getAttribute('role'), cls: n.className, text: n.textContent || ''}));
              return {
                heading: (sec.querySelector('.escwhat')?.textContent || '').trim(),
                calm: (sec.querySelector('.esccalm')?.textContent || '').trim(),
                text: sec.textContent || '',
                rows,
                links,
                refreshButtons: buttons.filter((b) => /refresh|reload/i.test(b.text)),
                topStatuses,
              };
            })()"""
        )

    def _read_dispatch_dom(self) -> dict:
        return self.browser.eval_js(
            """(() => {
              const sec = document.querySelector('section.dispatch');
              if (!sec) return null;
              const buttons = [...sec.querySelectorAll('button')].map((b) => ({
                id: b.id,
                text: (b.textContent || '').trim(),
              }));
              const links = [...sec.querySelectorAll('a')].map((a) => ({
                href: a.getAttribute('href'),
                text: (a.textContent || '').trim(),
              }));
              const headers = [...sec.querySelectorAll('.escwhat')].map((h) => (h.textContent || '').trim());
              const rows = [...sec.querySelectorAll('.esc')].map((r) => ({
                kick: (r.querySelector('.esckick')?.textContent || '').trim(),
                who: (r.querySelector('.escwho')?.textContent || '').trim(),
                meta: (r.querySelector('.escmeta')?.textContent || '').trim(),
              }));
              return {
                headers,
                rows,
                links,
                refreshButtons: buttons.filter((b) => /refresh|reload/i.test(b.text)),
                text: sec.textContent || '',
              };
            })()"""
        )

    def _read_active_element(self) -> dict:
        return self.browser.eval_js(
            """(() => {
              const el = document.activeElement;
              if (!el) return null;
              return {
                tag: el.tagName,
                id: el.id || '',
                className: el.className || '',
                role: el.getAttribute('role') || '',
                text: (el.textContent || '').trim(),
                disabled: 'disabled' in el ? Boolean(el.disabled) : null,
              };
            })()"""
        )

    def _resolve_via_keyboard_confirm(
        self, *, task_id: str, reason: str, expected_proxy_count: int
    ) -> dict:
        """Deterministic keyboard ceremony on real mounted `Escalations`:
        Tab -> `#walk-{task_id}` -> insertText(reason) -> Tab -> `#close-{task_id}`
        -> Enter (opens `.confirmstep`, focuses group) -> Tab -> `#close-{task_id}-confirm`
        -> Enter (fires single POST /resolve)."""
        tabs_to_input = self.browser.tab_to_element_id(f"walk-{task_id}")
        self.browser.insert_text(reason)
        self.browser.wait_for_js(
            f"document.getElementById('close-{task_id}')?.disabled === false"
        )
        self.browser.press_tab()
        at_close = self._read_active_element()
        self.assertEqual(at_close["id"], f"close-{task_id}", at_close)
        self.assertFalse(at_close["disabled"], at_close)

        # Enter opens inline confirm group focused on div.confirmstep (never Confirm).
        self.browser.press_enter()
        self.browser.wait_for_js(
            f"Boolean(document.getElementById('close-{task_id}-confirm'))"
        )
        at_group = self._read_active_element()
        self.assertEqual(at_group["tag"], "DIV", at_group)
        self.assertEqual(at_group["role"], "group", at_group)
        self.assertIn("confirmstep", at_group["className"])

        # Tab onto Confirm button, Enter submits ONCE.
        self.browser.press_tab()
        at_confirm = self._read_active_element()
        self.assertEqual(at_confirm["id"], f"close-{task_id}-confirm", at_confirm)
        self.browser.press_enter()

        # Wait until proxy saw the request AND UI rendered `.refused` AND focus returned.
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            proxy_resolves = [
                e for e in self.proxy.snapshot()
                if e["method"] == "POST"
                and e["path"].startswith("/api/console/escalations/")
                and e["path"].endswith("/resolve")
            ]
            settled = self.browser.eval_js(
                f"(() => {{"
                f"  const btn = document.getElementById('close-{task_id}');"
                f"  const row = btn ? btn.closest('.esc') : null;"
                f"  const ref = row ? row.querySelector('.refused') : null;"
                f"  const step = row ? row.querySelector('.confirmstep') : null;"
                f"  return Boolean(ref && !step && btn && !btn.disabled);"
                f"}})()"
            )
            if len(proxy_resolves) == expected_proxy_count and settled:
                break
            time.sleep(0.05)
        else:
            raise AssertionError(
                f"Lost-reply closure for {task_id} did not settle cleanly"
            )
        return {
            "tabs_to_input": tabs_to_input,
            "at_group": at_group,
            "at_confirm": at_confirm,
            "after_active_element": self._read_active_element(),
        }

    def test_rehearse_followup_lost_reply_case_a_case_b_control_c(self) -> None:
        # ── 0. Verify PG18 `spine_app` + FORCE RLS & zero AI/pages ──────────
        [(current_role, is_super, bypass_rls)] = self._q(
            self.app_conn,
            "SELECT current_user, rolsuper, rolbypassrls "
            "FROM pg_roles WHERE rolname = current_user",
        )
        self.assertEqual((current_role, is_super, bypass_rls), ("spine_app", False, False))

        rls_rows = self._q(
            self.owner_conn,
            "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
            "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = 'spine' AND c.relname = ANY(%s) "
            "ORDER BY c.relname",
            (list(REQUIRED_RLS_TABLES),),
        )
        self.assertEqual(len(rls_rows), len(REQUIRED_RLS_TABLES))
        for table_name, rls_on, force_rls in rls_rows:
            self.assertTrue(rls_on, f"spine.{table_name} missing RLS")
            self.assertTrue(force_rls, f"spine.{table_name} missing FORCE RLS")

        seeded = self._seed_three_ordinary_follow_ups()
        task_a = seeded["case_a"]["task_id"]
        task_b = seeded["case_b"]["task_id"]
        task_c = seeded["control_c"]["task_id"]
        card_a = seeded["case_a"]["card_id"]
        card_b = seeded["case_b"]["card_id"]
        card_c = seeded["control_c"]["card_id"]

        # Verify both closed loopback fake wires actually served real HTTP traffic.
        sms_rows = self.sms_fake.rows()
        self.assertEqual(len(sms_rows), 3, sms_rows)
        self.assertEqual(
            {r["to_number"] for r in sms_rows},
            {c["phone"] for c in ALL_CASES},
        )
        self.assertTrue(all(r["status"] == 400 and r["decision"] == "refused" for r in sms_rows))
        self.assertEqual(len(self.email_fake.requests), 3, self.email_fake.requests)
        self.assertEqual(
            {r["endpoint"] for r in self.email_fake.requests},
            {c["email"] for c in ALL_CASES},
        )

        # Verify 0 pages, 0 ai_runs, 0 folded events pre-rehearsal, and
        # `acked_at IS NULL` + `holder_ref == r-okafor` across all 3 duties.
        self.assertEqual(self._q(self.app_conn, "SELECT count(*) FROM spine.pages")[0][0], 0)
        self.assertEqual(self._q(self.app_conn, "SELECT count(*) FROM spine.ai_runs")[0][0], 0)
        self.assertEqual(self._q(self.app_conn, "SELECT count(*) FROM spine.events")[0][0], 0)
        for label in ("case_a", "case_b", "control_c"):
            holder = self._db_holder_row(seeded[label]["task_id"])
            self.assertEqual(holder["holder_ref"], OPERATOR_HANDLE)
            self.assertEqual(holder["basis"], "campus_on_call")
            self.assertIsNone(holder["acked_at"])

        # Snapshot baseline delivery rows in DB before any closure.
        baseline_db_deliveries = {
            label: self._db_delivery_rows(seeded[label]["notice_id"])
            for label in ("case_a", "case_b", "control_c")
        }

        # Arm the ONLY simulated fault boundary on `_LoopbackFaultProxy`:
        # Case A drops BEFORE uvicorn; Case B forwards, commits 200, withholds reply.
        self.proxy.arm_drop_before_server(
            "POST", f"/api/console/escalations/{task_a}/resolve"
        )
        self.proxy.arm_withhold_after_commit(
            "POST", f"/api/console/escalations/{task_b}/resolve"
        )

        # ── 1. Sign in as single active non-shield operator seat `r-okafor` ──
        self._sign_in_operator()
        masthead = self.browser.eval_js(
            "document.querySelector('header.mast .meta')?.textContent || ''"
        )
        self.assertIn(OPERATOR_DISPLAY, masthead)

        # Snapshot baseline `/notices` JSON before any closure (using same seat session).
        baseline_notices_json = {
            label: self.browser.fetch_json(
                f"/api/console/cards/{seeded[label]['card_id']}/notices"
            )
            for label in ("case_a", "case_b", "control_c")
        }
        for label, resp in baseline_notices_json.items():
            self.assertEqual(resp["status"], 200, resp)
            deliveries = resp["body"]["notices"][0]["deliveries"]
            self.assertEqual(len(deliveries), 2, deliveries)
            self.assertTrue(all(d["claims_read"] is False for d in deliveries))

        # Measurement 1: Initial mounted `Escalations` and `Dispatch` DOM.
        esc_before = self._read_escalations_dom()
        disp_before = self._read_dispatch_dom()
        self.assertEqual(
            esc_before["heading"], "3 unreached · a named human is owed"
        )
        self.assertEqual(
            [r["who"] for r in esc_before["rows"]],
            [CASE_A["member_ref"], CASE_B["member_ref"], CONTROL_C["member_ref"]],
        )
        for row in esc_before["rows"]:
            self.assertEqual(row["cls"], "esc")
            self.assertEqual(row["kick"], "unreached")
            self.assertTrue(row["closeDisabled"])
            self.assertEqual(row["draft"], "")
            self.assertTrue(
                any("follow-up held by you · r-okafor · basis campus_on_call" in m
                    for m in row["meta"]),
                row["meta"],
            )
        # No on-panel Refresh button on Escalations or Dispatch; no visible
        # card_id / task_id / notice_id or card link on Escalations.
        self.assertEqual(esc_before["refreshButtons"], [])
        self.assertEqual(disp_before["refreshButtons"], [])
        self.assertEqual(esc_before["links"], [])
        for label in ("case_a", "case_b", "control_c"):
            self.assertNotIn(seeded[label]["card_id"], esc_before["text"])
            self.assertNotIn(seeded[label]["task_id"], esc_before["text"])
            self.assertNotIn(seeded[label]["notice_id"], esc_before["text"])
            # By contrast, Dispatch displays card_id, notice_id, task_id while open.
            self.assertIn(seeded[label]["card_id"], disp_before["text"])
            self.assertIn(seeded[label]["task_id"], disp_before["text"])
            self.assertIn(seeded[label]["notice_id"], disp_before["text"])
        self.assertEqual(disp_before["links"], [])

        # ── 2a. Case A (pre-server TCP drop via real CDP keyboard path) ──────
        step_a = self._resolve_via_keyboard_confirm(
            task_id=task_a,
            reason=CASE_A["closing_reason"],
            expected_proxy_count=1,
        )
        esc_after_a = self._read_escalations_dom()
        rows_after_a = {r["who"]: r for r in esc_after_a["rows"]}
        row_a_1 = rows_after_a[CASE_A["member_ref"]]
        row_b_1 = rows_after_a[CASE_B["member_ref"]]
        row_c_1 = rows_after_a[CONTROL_C["member_ref"]]

        # Exact Case A on-screen refusal & focus landed back on enabled `#close-{task_a}`.
        self.assertEqual(len(row_a_1["refused"]), 1, row_a_1)
        self.assertEqual(row_a_1["refused"][0]["role"], "status")
        msg_a = row_a_1["refused"][0]["text"]
        self.assertEqual(msg_a, "Failed to fetch")
        self.assertEqual(row_a_1["alerts"], [])
        self.assertEqual(
            esc_after_a["topStatuses"],
            [{"role": "status", "cls": "refused", "text": "Failed to fetch"}],
        )
        self.assertEqual(step_a["after_active_element"]["tag"], "BUTTON")
        self.assertEqual(step_a["after_active_element"]["id"], f"close-{task_a}")
        self.assertFalse(step_a["after_active_element"]["disabled"])
        self.assertIn("signhold", step_a["after_active_element"]["className"])
        # Draft isolation: A preserved, zero leak to B or C.
        self.assertEqual(row_a_1["draft"], CASE_A["closing_reason"])
        self.assertFalse(row_a_1["closeDisabled"])
        self.assertEqual(row_b_1["draft"], "")
        self.assertEqual(row_b_1["refused"], [])
        self.assertTrue(row_b_1["closeDisabled"])
        self.assertEqual(row_c_1["draft"], "")
        self.assertEqual(row_c_1["refused"], [])
        self.assertTrue(row_c_1["closeDisabled"])

        # Proxy vs uvicorn vs DB after Case A: 1 proxy drop, 0 uvicorn hits, DB open.
        proxy_resolves_a = [
            e for e in self.proxy.snapshot()
            if e["method"] == "POST" and e["path"].endswith("/resolve")
        ]
        uvicorn_resolves_a = [
            r for r in self.observer.snapshot()
            if r["method"] == "POST" and r["path"].endswith("/resolve")
        ]
        self.assertEqual(len(proxy_resolves_a), 1)
        self.assertEqual(proxy_resolves_a[0]["action"], "dropped_before_server")
        self.assertEqual(proxy_resolves_a[0]["response_bytes_to_client"], 0)
        self.assertEqual(len(uvicorn_resolves_a), 0)
        db_a_after_a = self._db_task_row(task_a)
        self.assertIsNone(db_a_after_a["resolved_at"])
        self.assertIsNone(db_a_after_a["resolved_by"])
        self.assertIsNone(db_a_after_a["resolved_reason"])
        self.assertEqual(
            self._q(
                self.app_conn,
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'restore_reach.resolved'",
                (TENANT,),
            )[0][0],
            0,
        )

        # ── 2b. Case B (post-commit HTTP 200 withheld via real CDP keyboard) ─
        step_b = self._resolve_via_keyboard_confirm(
            task_id=task_b,
            reason=CASE_B["closing_reason"],
            expected_proxy_count=2,
        )
        # Single Tab from enabled `#close-{task_a}` moved directly onto `#walk-{task_b}`.
        self.assertEqual(step_b["tabs_to_input"], 1)

        esc_after_b = self._read_escalations_dom()
        rows_after_b = {r["who"]: r for r in esc_after_b["rows"]}
        row_a_2 = rows_after_b[CASE_A["member_ref"]]
        row_b_2 = rows_after_b[CASE_B["member_ref"]]
        row_c_2 = rows_after_b[CONTROL_C["member_ref"]]

        # Byte-for-byte identical on-screen message on Case A vs already-committed Case B!
        self.assertEqual(len(row_b_2["refused"]), 1, row_b_2)
        self.assertEqual(row_b_2["refused"][0]["role"], "status")
        msg_b = row_b_2["refused"][0]["text"]
        self.assertEqual(msg_b, "Failed to fetch")
        self.assertEqual(msg_b, msg_a)
        self.assertEqual(row_b_2["alerts"], [])
        self.assertEqual(
            esc_after_b["topStatuses"],
            [
                {"role": "status", "cls": "refused", "text": "Failed to fetch"},
                {"role": "status", "cls": "refused", "text": "Failed to fetch"},
            ],
        )

        # Focus snaps back onto enabled, armed `#close-{task_b}` on ALREADY-COMMITTED Case B!
        self.assertEqual(step_b["after_active_element"]["tag"], "BUTTON")
        self.assertEqual(step_b["after_active_element"]["id"], f"close-{task_b}")
        self.assertFalse(step_b["after_active_element"]["disabled"])
        self.assertIn("signhold", step_b["after_active_element"]["className"])
        self.assertFalse(row_b_2["closeDisabled"])

        # Draft & refusal isolation across A, B, Control C.
        self.assertEqual(row_a_2["draft"], CASE_A["closing_reason"])
        self.assertEqual(row_a_2["refused"], [{"role": "status", "text": msg_a}])
        self.assertEqual(row_b_2["draft"], CASE_B["closing_reason"])
        self.assertEqual(row_b_2["refused"], [{"role": "status", "text": msg_b}])
        self.assertEqual(row_c_2["draft"], "")
        self.assertEqual(row_c_2["refused"], [])
        self.assertTrue(row_c_2["closeDisabled"])

        # Exact proxy vs uvicorn vs DB divergence.
        proxy_resolves_b = [
            e for e in self.proxy.snapshot()
            if e["method"] == "POST" and e["path"].endswith("/resolve")
        ]
        uvicorn_resolves_b = [
            r for r in self.observer.snapshot()
            if r["method"] == "POST" and r["path"].endswith("/resolve")
        ]
        self.assertEqual(len(proxy_resolves_b), 2)
        self.assertEqual(proxy_resolves_b[0]["path"], f"/api/console/escalations/{task_a}/resolve")
        self.assertEqual(proxy_resolves_b[0]["action"], "dropped_before_server")
        self.assertEqual(proxy_resolves_b[1]["path"], f"/api/console/escalations/{task_b}/resolve")
        self.assertEqual(proxy_resolves_b[1]["action"], "forwarded_reply_withheld")
        self.assertEqual(proxy_resolves_b[1]["upstream_status"], 200)
        self.assertEqual(proxy_resolves_b[1]["response_bytes_to_client"], 0)
        self.assertEqual(len(uvicorn_resolves_b), 1)
        self.assertEqual(uvicorn_resolves_b[0]["path"], f"/api/console/escalations/{task_b}/resolve")
        self.assertEqual(uvicorn_resolves_b[0]["status"], 200)

        db_a = self._db_task_row(task_a)
        db_b = self._db_task_row(task_b)
        db_c = self._db_task_row(task_c)
        self.assertIsNone(db_a["resolved_at"])
        self.assertIsNotNone(db_b["resolved_at"])
        self.assertEqual(db_b["resolved_by"], OPERATOR_HANDLE)
        self.assertEqual(db_b["resolved_reason"], CASE_B["closing_reason"])
        self.assertIsNone(db_c["resolved_at"])

        staged_resolved = self._q(
            self.app_conn,
            "SELECT card_id::text, payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'restore_reach.resolved'",
            (TENANT,),
        )
        self.assertEqual(len(staged_resolved), 1)
        self.assertEqual(staged_resolved[0][0], card_b)
        staged_payload = staged_resolved[0][1]
        self.assertEqual(staged_payload["task_id"], task_b)
        self.assertEqual(staged_payload["member_ref"], CASE_B["member_ref"])
        self.assertEqual(staged_payload["resolved_by"], OPERATOR_HANDLE)
        self.assertEqual(staged_payload["resolved_reason"], CASE_B["closing_reason"])
        self.assertEqual(staged_payload["_actor"], {"type": "human", "ref": OPERATOR_HANDLE})

        # ── 3. One fresh read (`Page.reload()`, strictly ZERO second closures)
        self.browser.reload()
        self.browser.wait_for_js(
            "Boolean(document.querySelector('section.escalations .esccard') "
            "&& document.querySelector('section.dispatch .esccard'))"
        )

        # Confirm NO second closure occurred during or after reload.
        proxy_resolves_reload = [
            e for e in self.proxy.snapshot()
            if e["method"] == "POST" and e["path"].endswith("/resolve")
        ]
        uvicorn_resolves_reload = [
            r for r in self.observer.snapshot()
            if r["method"] == "POST" and r["path"].endswith("/resolve")
        ]
        self.assertEqual(len(proxy_resolves_reload), 2)
        self.assertEqual(len(uvicorn_resolves_reload), 1)

        esc_after_reload = self._read_escalations_dom()
        disp_after_reload = self._read_dispatch_dom()
        self.assertEqual(esc_after_reload["refreshButtons"], [])
        self.assertEqual(disp_after_reload["refreshButtons"], [])
        self.assertEqual(
            esc_after_reload["heading"], "2 unreached · a named human is owed"
        )
        self.assertEqual(
            [r["who"] for r in esc_after_reload["rows"]],
            [CASE_A["member_ref"], CONTROL_C["member_ref"]],
        )
        # Case A's typed closing reason was WIPED on reload (`<SeatMemoryScope>` is in-memory only).
        reloaded_a = esc_after_reload["rows"][0]
        reloaded_c = esc_after_reload["rows"][1]
        self.assertEqual(reloaded_a["draft"], "")
        self.assertTrue(reloaded_a["closeDisabled"])
        self.assertEqual(reloaded_a["refused"], [])
        self.assertEqual(reloaded_c["draft"], "")
        self.assertTrue(reloaded_c["closeDisabled"])
        self.assertEqual(reloaded_c["refused"], [])

        # Case B disappeared silently from `Escalations` with ZERO confirmation banner.
        self.assertNotIn(CASE_B["member_ref"], esc_after_reload["text"])
        self.assertEqual(esc_after_reload["topStatuses"], [])
        page_banners = self.browser.eval_js(
            "[...document.querySelectorAll('[role=\"status\"], [role=\"alert\"]')]"
            ".map((n) => ({role: n.getAttribute('role'), cls: n.className, text: (n.textContent || '').trim()}))"
        )
        self.assertFalse(
            any(
                CASE_B["member_ref"] in b["text"]
                or task_b in b["text"]
                or "closed" in b["text"].lower()
                for b in page_banners
            ),
            page_banners,
        )

        # Sibling `Dispatch` JSON + DOM: A & C still listed, B removed.
        dispatch_json = self.browser.fetch_json("/api/console/dispatch")
        self.assertEqual(dispatch_json["status"], 200)
        follow_up_task_ids = [
            f["task_id"] for f in dispatch_json["body"]["follow_ups"]
        ]
        self.assertEqual(sorted(follow_up_task_ids), sorted([task_a, task_c]))
        self.assertNotIn(task_b, follow_up_task_ids)
        self.assertEqual(dispatch_json["body"]["pages"], [])
        self.assertIn("2 follow-ups open", disp_after_reload["headers"])
        self.assertNotIn(card_b, disp_after_reload["text"])
        self.assertNotIn(task_b, disp_after_reload["text"])
        self.assertIn(card_a, disp_after_reload["text"])
        self.assertIn(card_c, disp_after_reload["text"])

        # Also check `GET /api/console/queue` (Storm) to verify whether cards
        # without `spine.reports` rows appear on Storm.
        queue_json = self.browser.fetch_json("/api/console/queue")
        self.assertEqual(queue_json["status"], 200)
        queue_card_ids = [r["card_id"] for r in queue_json["body"]["rows"]]
        self.assertNotIn(card_b, queue_card_ids)

        # ── 4. Closure attribution, service record & delivery/contact split ──
        # Exercise `/late-disposition`, `/notices`, `/ledger` (pre-fold),
        # `/export` (pre-fold) + mounted `LateDisposition`, `CaseRoom`, `Ledger`
        # for Case A, Case B, and Control C.
        card_views_prefold: dict[str, dict] = {}
        for label in ("case_a", "case_b", "control_c"):
            cid = seeded[label]["card_id"]
            tid = seeded[label]["task_id"]
            nid = seeded[label]["notice_id"]
            self.browser.navigate(
                f"http://127.0.0.1:{self.proxy.port}/console?card={cid}"
            )
            self.browser.wait_for_js(
                "Boolean(document.querySelector('section[aria-label=\"Late disposition facts\"] details') "
                "&& document.querySelector('.deliverypanel') "
                "&& document.querySelector('section.ledgrid'))"
            )

            late_json = self.browser.fetch_json(
                f"/api/console/cards/{cid}/late-disposition"
            )
            notices_json = self.browser.fetch_json(
                f"/api/console/cards/{cid}/notices"
            )
            ledger_pre = self.browser.fetch_json(
                f"/api/console/cards/{cid}/ledger"
            )
            export_pre = self.browser.fetch_json(
                f"/api/console/cards/{cid}/export"
            )

            self.assertEqual(late_json["status"], 200)
            self.assertEqual(notices_json["status"], 200)
            # Pre-fold stopping points: `/ledger` 404 and `/export` 404.
            self.assertEqual(ledger_pre["status"], 404)
            self.assertEqual(ledger_pre["body"]["detail"], FLAT_MISS_CARD)
            self.assertEqual(export_pre["status"], 404)
            self.assertEqual(export_pre["body"]["detail"], FLAT_MISS_CARD)

            # Inspect collapsed `<details>` before expanding, then expand via DOM/keyboard.
            late_collapsed = self.browser.eval_js(
                """(() => {
                  const sec = document.querySelector('section[aria-label="Late disposition facts"]');
                  const det = sec.querySelector('details');
                  const sum = det.querySelector('summary');
                  return {open: det.open, summary: (sum?.textContent || '').trim()};
                })()"""
            )
            self.assertFalse(late_collapsed["open"])
            self.assertEqual(
                late_collapsed["summary"], "Late completion is not available."
            )

            # Expand `<details>` by clicking `<summary>` via keyboard Enter.
            self.browser.eval_js(
                "document.querySelector('section[aria-label=\"Late disposition facts\"] summary').focus()"
            )
            self.browser.press_enter()
            self.browser.wait_for_js(
                "document.querySelector('section[aria-label=\"Late disposition facts\"] details').open === true"
            )
            late_expanded = self.browser.eval_js(
                """(() => {
                  const sec = document.querySelector('section[aria-label="Late disposition facts"]');
                  const headings = [...sec.querySelectorAll('h3')];
                  const liHeading = headings.find((h) => h.textContent === 'Last-inch work');
                  const ul = liHeading ? liHeading.nextElementSibling?.nextElementSibling : null;
                  const items = ul ? [...ul.querySelectorAll('li')].map((li) => (li.textContent || '').trim()) : [];
                  return {text: sec.textContent || '', lastInchItems: items};
                })()"""
            )

            # Inspect mounted `CaseRoom` delivery honesty panel.
            caseroom_dom = self.browser.eval_js(
                """(() => {
                  const panel = document.querySelector('.deliverypanel');
                  return {
                    kicker: (panel.querySelector('.kicker')?.textContent || '').trim(),
                    confirmedCount: panel.querySelectorAll('.entry.confirmed').length,
                    presumedCount: panel.querySelectorAll('.entry.presumed').length,
                    withheldText: (panel.querySelector('.entry.withheld')?.textContent || '').trim(),
                    fates: [...panel.querySelectorAll('.fate')].map((f) => (f.textContent || '').trim()),
                    text: panel.textContent || '',
                  };
                })()"""
            )

            # Inspect mounted pre-fold `Ledger` panel.
            ledger_pre_dom = self.browser.eval_js(
                "(document.querySelector('section.ledgrid')?.textContent || '').trim()"
            )
            self.assertIn("no ledger", ledger_pre_dom)
            self.assertIn(FLAT_MISS_CARD, ledger_pre_dom)

            # Verify exact `LastInchFact` JSON schema (NO `resolved_reason`, NO `member_ref`).
            self.assertEqual(len(late_json["body"]["last_inch"]), 1)
            li_fact = late_json["body"]["last_inch"][0]
            self.assertEqual(
                set(li_fact.keys()),
                {
                    "task_id", "notice_id", "high_need", "opened_at",
                    "resolved_at", "resolved_by", "evidence",
                },
            )
            self.assertNotIn("resolved_reason", li_fact)
            self.assertNotIn("member_ref", li_fact)
            self.assertEqual(li_fact["task_id"], tid)
            self.assertEqual(li_fact["notice_id"], nid)
            self.assertFalse(li_fact["high_need"])

            if label == "case_b":
                self.assertEqual(li_fact["evidence"], "human_claim")
                self.assertEqual(li_fact["resolved_by"], OPERATOR_HANDLE)
                self.assertIsNotNone(li_fact["resolved_at"])
                self.assertEqual(len(late_expanded["lastInchItems"]), 1)
                rendered_li = late_expanded["lastInchItems"][0]
                self.assertIn(tid, rendered_li)
                self.assertIn(nid, rendered_li)
                self.assertIn(
                    f"Human resolution claim by {OPERATOR_HANDLE} at {li_fact['resolved_at']} — not a delivery receipt",
                    rendered_li,
                )
                # Neither typed closing reason nor member_ref is exposed in JSON or UI.
                self.assertNotIn(CASE_B["closing_reason"], late_json["text"])
                self.assertNotIn(CASE_B["closing_reason"], late_expanded["text"])
                self.assertNotIn(CASE_B["member_ref"], late_json["text"])
                self.assertNotIn(CASE_B["member_ref"], late_expanded["text"])
            else:
                self.assertEqual(li_fact["evidence"], "open")
                self.assertIsNone(li_fact["resolved_by"])
                self.assertIsNone(li_fact["resolved_at"])
                self.assertEqual(len(late_expanded["lastInchItems"]), 1)
                self.assertIn("open task", late_expanded["lastInchItems"][0])

            # Delivery/contact honesty strictly preserved byte-identical before vs after closure.
            self.assertEqual(
                notices_json["body"]["notices"][0]["deliveries"],
                baseline_notices_json[label]["body"]["notices"][0]["deliveries"],
            )
            self.assertTrue(
                all(
                    d["claims_read"] is False and d["honesty"] != "confirmed"
                    for d in notices_json["body"]["notices"][0]["deliveries"]
                )
            )
            self.assertEqual(caseroom_dom["kicker"], "Delivery honesty")
            self.assertEqual(caseroom_dom["confirmedCount"], 0)
            self.assertIn("Recipient identities are withheld", caseroom_dom["withheldText"])
            self.assertEqual(len(caseroom_dom["fates"]), 2)
            self.assertEqual(
                self._db_delivery_rows(nid), baseline_db_deliveries[label]
            )

            card_views_prefold[label] = {
                "late_last_inch_json": li_fact,
                "late_collapsed": late_collapsed,
                "late_last_inch_ui": late_expanded["lastInchItems"],
                "caseroom": caseroom_dom,
                "ledger_pre_status": ledger_pre["status"],
                "export_pre_status": export_pre["status"],
            }

        # ── 4c. Fold staged events -> verify post-fold `/ledger` 200 & `/export` 404
        fold_out = fold_staging(self.app_conn, tenant_id=TENANT)
        self.assertEqual(fold_out["quarantined"], 0, fold_out)
        self.assertGreater(fold_out["sealed"], 0, fold_out)

        postfold_summary: dict[str, dict] = {}
        for label in ("case_a", "case_b", "control_c"):
            cid = seeded[label]["card_id"]
            ledger_post = self.browser.fetch_json(
                f"/api/console/cards/{cid}/ledger"
            )
            export_post = self.browser.fetch_json(
                f"/api/console/cards/{cid}/export"
            )
            self.assertEqual(ledger_post["status"], 200, ledger_post)
            self.assertEqual(ledger_post["body"]["chain"]["breaks"], 0)
            # Without a TSA checkpoint, `/export` still stops at flat HTTP 404.
            self.assertEqual(export_post["status"], 404)
            self.assertEqual(export_post["body"]["detail"], FLAT_MISS_CARD)
            resolved_entries = [
                e for e in ledger_post["body"]["entries"]
                if e["literal"] == "restore_reach.resolved"
            ]
            opened_entries = [
                e for e in ledger_post["body"]["entries"]
                if e["literal"] == "restore_reach.opened"
            ]
            self.assertEqual(len(opened_entries), 1)
            if label == "case_b":
                self.assertEqual(len(resolved_entries), 1)
                entry = resolved_entries[0]
                self.assertEqual(entry["actor_type"], "human")
                self.assertEqual(entry["actor_ref"], OPERATOR_HANDLE)
                self.assertEqual(entry["actor_kind"], "seat")
                self.assertEqual(
                    entry["payload_keys"],
                    [
                        "high_need",
                        "member_ref",
                        "notice_id",
                        "opened_reason",
                        "resolved_by",
                        "resolved_reason",
                        "task_id",
                    ],
                )
                # Payload values stripped from `/ledger`: reason, member_ref, task_id absent!
                self.assertNotIn(CASE_B["closing_reason"], ledger_post["text"])
                self.assertNotIn(CASE_B["member_ref"], ledger_post["text"])
                self.assertNotIn(task_b, ledger_post["text"])
            else:
                self.assertEqual(resolved_entries, [])

            postfold_summary[label] = {
                "ledger_post_status": ledger_post["status"],
                "literals": [e["literal"] for e in ledger_post["body"]["entries"]],
                "resolved_entry": resolved_entries[0] if resolved_entries else None,
                "export_post_status": export_post["status"],
                "export_post_detail": export_post["body"]["detail"],
            }

        # Reload mounted `/console?card={card_b}` post-fold to verify `Ledger` UI
        # renders `restore_reach.resolved` without payload values AND shows the
        # `Export sealed proof` download link even while `/export` returns 404.
        self.browser.navigate(
            f"http://127.0.0.1:{self.proxy.port}/console?card={card_b}"
        )
        self.browser.wait_for_js(
            "Boolean(document.querySelector('section.ledgrid .lentry') "
            "&& document.querySelector('section.ledgrid a.sealbtn'))"
        )
        ledger_b_ui = self.browser.eval_js(
            """(() => {
              const sec = document.querySelector('section.ledgrid');
              const entries = [...sec.querySelectorAll('.lentry')].map((el) => ({
                headline: (el.querySelector('h4')?.textContent || '').trim(),
                who: (el.querySelector('.who')?.textContent || '').trim(),
              }));
              const exp = sec.querySelector('a.sealbtn');
              return {
                entries,
                exportHref: exp ? exp.getAttribute('href') : null,
                exportDownload: exp ? exp.getAttribute('download') : null,
                text: sec.textContent || '',
              };
            })()"""
        )
        self.assertTrue(
            any(
                e["headline"] == "A human says they reached them"
                and e["who"] == f"act of {OPERATOR_HANDLE}"
                for e in ledger_b_ui["entries"]
            ),
            ledger_b_ui,
        )
        self.assertTrue(
            any(
                e["headline"] == "restore_reach.opened"
                and e["who"] == "by notify.restore_reach · a system job"
                for e in ledger_b_ui["entries"]
            ),
            ledger_b_ui,
        )
        self.assertNotIn(CASE_B["closing_reason"], ledger_b_ui["text"])
        self.assertNotIn(CASE_B["member_ref"], ledger_b_ui["text"])
        self.assertNotIn(task_b, ledger_b_ui["text"])
        self.assertEqual(
            ledger_b_ui["exportHref"], f"/api/console/cards/{card_b}/export"
        )

        # ── 5. Final DB service record & strict negative-boundary checks ─────
        # `spine.last_inch_holders.acked_at IS NULL` across ALL 3 duties.
        for label in ("case_a", "case_b", "control_c"):
            holder = self._db_holder_row(seeded[label]["task_id"])
            self.assertEqual(holder["holder_ref"], OPERATOR_HANDLE)
            self.assertIsNone(holder["acked_at"])
            self.assertIsNone(holder["ended_at"])

        # Final DB `spine.events` carries exact `resolved_reason` + `member_ref`
        # ONLY in the sealed event payload (not exposed by `/late-disposition` or `/ledger`).
        [(sealed_actor_type, sealed_actor_ref, sealed_payload)] = self._q(
            self.app_conn,
            "SELECT actor_type, actor_ref, payload FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'restore_reach.resolved'",
            (TENANT, card_b),
        )
        self.assertEqual(sealed_actor_type, "human")
        self.assertEqual(sealed_actor_ref, OPERATOR_HANDLE)
        self.assertEqual(sealed_payload["task_id"], task_b)
        self.assertEqual(sealed_payload["member_ref"], CASE_B["member_ref"])
        self.assertEqual(sealed_payload["resolved_by"], OPERATOR_HANDLE)
        self.assertEqual(sealed_payload["resolved_reason"], CASE_B["closing_reason"])

        # Strict negative boundaries at end of run.
        final_proxy = self.proxy.snapshot()
        final_uvicorn = self.observer.snapshot()
        proxy_resolves = [
            e for e in final_proxy
            if e["method"] == "POST"
            and e["path"].startswith("/api/console/escalations/")
            and e["path"].endswith("/resolve")
        ]
        uvicorn_resolves = [
            r for r in final_uvicorn
            if r["method"] == "POST"
            and r["path"].startswith("/api/console/escalations/")
            and r["path"].endswith("/resolve")
        ]
        proxy_page_acks = [
            e for e in final_proxy
            if e["method"] == "POST" and "/pages/" in e["path"]
        ]
        uvicorn_page_acks = [
            r for r in final_uvicorn
            if r["method"] == "POST" and "/pages/" in r["path"]
        ]
        self.assertEqual(len(proxy_resolves), 2)
        self.assertEqual(len(uvicorn_resolves), 1)
        self.assertEqual(proxy_page_acks, [])
        self.assertEqual(uvicorn_page_acks, [])
        self.assertEqual(self._q(self.app_conn, "SELECT count(*) FROM spine.pages")[0][0], 0)
        self.assertEqual(self._q(self.app_conn, "SELECT count(*) FROM spine.ai_runs")[0][0], 0)
        self.assertEqual(self.browser.page_errors, [])

        # Print structured rehearsal receipt for auditability under `-v`.
        receipt = {
            "chrome_version": self.browser.browser_version.get("product"),
            "pg_role": {"current_user": current_role, "rolsuper": is_super, "rolbypassrls": bypass_rls},
            "operator_seat": OPERATOR_HANDLE,
            "keyboard_path": "Tab -> #walk-{task_id} -> insertText -> Tab -> #close-{task_id} -> Enter (opens .confirmstep) -> Tab -> #close-{task_id}-confirm -> Enter",
            "case_a_message": msg_a,
            "case_b_message": msg_b,
            "messages_byte_identical": msg_a == msg_b,
            "focus_after_a": step_a["after_active_element"],
            "focus_after_b": step_b["after_active_element"],
            "proxy_resolve_counts": {
                "total": len(proxy_resolves),
                "case_a": sum(1 for e in proxy_resolves if task_a in e["path"]),
                "case_b": sum(1 for e in proxy_resolves if task_b in e["path"]),
                "control_c": sum(1 for e in proxy_resolves if task_c in e["path"]),
            },
            "uvicorn_resolve_counts": {
                "total": len(uvicorn_resolves),
                "case_a": sum(1 for r in uvicorn_resolves if task_a in r["path"]),
                "case_b": sum(1 for r in uvicorn_resolves if task_b in r["path"]),
                "control_c": sum(1 for r in uvicorn_resolves if task_c in r["path"]),
            },
            "post_reload": {
                "escalations_heading": esc_after_reload["heading"],
                "case_a_draft_after_reload": reloaded_a["draft"],
                "case_b_present_in_escalations": CASE_B["member_ref"] in esc_after_reload["text"],
                "case_b_confirmation_banner_present": False,
                "dispatch_follow_up_count": len(follow_up_task_ids),
                "storm_contains_case_b": card_b in queue_card_ids,
            },
            "card_views_prefold": card_views_prefold,
            "postfold_summary": postfold_summary,
            "ledger_b_ui_entries": ledger_b_ui["entries"],
            "ledger_b_ui_export_href": ledger_b_ui["exportHref"],
            "ledger_b_ui_export_download": ledger_b_ui["exportDownload"],
        }
        print(
            "\nREHEARSAL_RECEIPT_6DAE8986=" + json.dumps(receipt, sort_keys=True),
            flush=True,
        )


if __name__ == "__main__":
    unittest.main()
