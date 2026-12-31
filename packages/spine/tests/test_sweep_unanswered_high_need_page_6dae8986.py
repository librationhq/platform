"""Independent UX baseline witness on main@6dae8986:
"the operator returning to an unanswered high-need page" alongside a separate
ordinary duty.

Exercises the real product stack end-to-end on verified green
`main@6dae89861adb53361c05d7318eadf111f1d7f649` with ZERO product/code/test
edits, ZERO mocks, and ZERO external network traffic:
  - Live PostgreSQL 18 via `packages.spine.tests.db_util` (`SPINE_TEST_WORKER=5893`),
    connected as unprivileged `spine_app` (`NOSUPERUSER`, `NOBYPASSRLS`) under
    `FORCE ROW LEVEL SECURITY`, plus a local synthetic RFC-3161 TSA so
    `worker.beat` folds and anchors real sealed chain entries (`0` breaks).
  - Closed local loopback HTTP fake SMS server (`127.0.0.1`) driven by the real
    product adapter `TwilioShapedSms` (`wire="fake"`), plus closed local
    loopback HTTP fake email server (`127.0.0.1`) driven by a loopback HTTP
    `EmailAdapter` (`wire="fake"`).
  - Loopback FastAPI + uvicorn server (`127.0.0.1`) serving a fresh temp-dir
    Vite SPA built from worktree `web/` using read-only
    `/tmp/ux-review-ws/repo/web/node_modules` (zero tracked edits under `web/`),
    with `SPINE_WEBHOOK_REQUIRE_SIGNATURE=1` (`X-Libration-Signature` HMAC-SHA256)
    on `POST /webhooks/email/events`, AI disabled (`0` rows in `spine.ai_runs`),
    and real identity services disabled (`SPINE_OIDC_*` unset).
  - Two simultaneous isolated headless Chrome 159 CDP browser sessions (Desk A:
    `r-okafor`, Desk B: `ops-lead`) with
    `--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1` and hardened PGID
    teardown (`start_new_session=True`, `os.killpg` SIGTERM -> SIGKILL).

Covers the 4 focused baseline proofs (building on — without duplicating —
settled M05 `72ed0c4f` and O08 `719e056c`):
  1. `test_1_unanswered_high_need_page_handover_two_desk_return_and_keyboard_ack`
  2. `test_2_post_expiry_email_webhooks_and_two_desk_fresh_read_accountability`
  3. `test_3_keyboard_hold_to_close_and_privacy_authority_limits`
  4. `test_4_wcag_1_4_12_repo_check_and_live_chrome_text_spacing_geometry`

Fictional synthetic fixtures only (`@example.edu`, dialable fictional NANP
555-01xx E.164 numbers). Headless Chrome measurements earn zero physical
device, human perception, or assistive-technology credit.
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
import secrets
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
from urllib.parse import parse_qsl, urlsplit
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import httpx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import webhook_auth  # noqa: E402
from packages.spine.notify import restore_reach, wires  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendRefused  # noqa: E402
from packages.spine.notify.twilio_shape import TwilioShapedSms  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

SHARED_NODE_MODULES = pathlib.Path("/tmp/ux-review-ws/repo/web/node_modules")
CHROME_CANDIDATES = (
    os.environ.get("CHROME_BIN", ""),
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
)

T1 = db_util.TENANT
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"
PW = "meridian-sandbox"

APPROVER = "dean-rivera"
DESK_A = "r-okafor"
DESK_A_NAME = "R. Okafor"
DESK_B = "ops-lead"
DESK_B_NAME = "Operations Lead"
SHIELD_SEAT = "shield-officer"
DUTY_SEAT = "seat-access-coordinator"

APP_PW = "unanswered-page-fictional-app-pw"
SESSION_SECRET = "unanswered-page-session-secret-6dae8986"
SMS_WEBHOOK_SECRET = "unanswered-page-sms-webhook-secret-6dae8986"
EMAIL_WEBHOOK_SECRET = "unanswered-page-email-webhook-secret-6dae8986"

# Dialable fictional NANP 555-01xx numbers (no separators).
PAGER_PRIMARY = "+12015550181"
PAGER_BACKUP = "+12015550182"

PHONE_T1_HN = "+12015550171"
PHONE_T1_ORD = "+12015550172"
PHONE_T2_HN = "+12015550173"
PHONE_T2_ORD = "+12015550174"
PHONE_T3_HN = "+12015550175"
PHONE_T3_ORD = "+12015550176"
PHONE_T4_HN = "+12015550177"
PHONE_T4_ORD = "+12015550178"

ALL_RESIDENT_PHONES = (
    PHONE_T1_HN,
    PHONE_T1_ORD,
    PHONE_T2_HN,
    PHONE_T2_ORD,
    PHONE_T3_HN,
    PHONE_T3_ORD,
    PHONE_T4_HN,
    PHONE_T4_ORD,
)
ALL_PAGER_PHONES = (PAGER_PRIMARY, PAGER_BACKUP)

HTTP_TIMEOUT = 15.0


def _daytime(_moment: datetime) -> str:
    """Campus window seam held at business hours so high-need any-hour paging
    is proven without consulting the host wall clock."""
    return "business_hours"


def _find_chrome() -> str:
    for candidate in CHROME_CANDIDATES:
        if candidate and pathlib.Path(candidate).is_file():
            return candidate
    raise RuntimeError("Headless Chrome 159 binary not found")


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _build_spa_into_tempdir() -> tuple[pathlib.Path, pathlib.Path]:
    """Build Vite SPA from worktree `web/` into fresh `tempfile.mkdtemp()` dirs
    using read-only `/tmp/ux-review-ws/repo/web/node_modules`, leaving worktree
    `web/` completely unmodified."""
    web_src = REPO / "web"
    node_modules = SHARED_NODE_MODULES
    if not node_modules.is_dir():
        raise RuntimeError(f"Read-only node_modules missing: {node_modules}")
    vite_bin = node_modules / ".bin" / "vite"
    if not vite_bin.exists():
        raise RuntimeError(f"Vite binary missing: {vite_bin}")

    build_root = pathlib.Path(tempfile.mkdtemp(prefix="libration-spa-work-"))
    out_dir = pathlib.Path(tempfile.mkdtemp(prefix="libration-spa-unanswered-"))
    try:
        for fname in ("index.html", "package.json", "tsconfig.json", "vite.config.ts"):
            shutil.copy2(web_src / fname, build_root / fname)
        shutil.copytree(web_src / "src", build_root / "src")
        os.symlink(str(node_modules), str(build_root / "node_modules"))
        env = dict(os.environ)
        env["NODE_PATH"] = str(node_modules)
        run = subprocess.run(
            [str(vite_bin), "build", "--outDir", str(out_dir), "--emptyOutDir"],
            cwd=str(build_root),
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if run.returncode != 0:
            raise RuntimeError(
                f"Vite build failed (rc={run.returncode}):\n"
                f"STDOUT:\n{run.stdout}\nSTDERR:\n{run.stderr}"
            )
        if not (out_dir / "index.html").is_file():
            raise RuntimeError(f"Vite build did not emit index.html in {out_dir}")
        return build_root, out_dir
    except Exception:
        shutil.rmtree(build_root, ignore_errors=True)
        shutil.rmtree(out_dir, ignore_errors=True)
        raise


class _LoopbackSmsHttpServer:
    """Closed local loopback HTTP Twilio-compatible SMS fake server on
    `127.0.0.1` spoken to by the real product adapter `TwilioShapedSms`."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.received: list[dict] = []
        self.fates: dict[str, object] = {}
        self.expected_path = (
            f"/2010-04-01/Accounts/{wires.FAKE_ACCOUNT}/Messages.json"
        )
        token = base64.b64encode(
            f"{wires.FAKE_ACCOUNT}:{wires.FAKE_CREDENTIAL}".encode("ascii")
        ).decode("ascii")
        self.expected_auth = f"Basic {token}"
        parent = self

        class _Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format, *args):  # noqa: A002
                return

            def do_POST(self):  # noqa: N802
                length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(length).decode("utf-8", errors="replace")
                params = dict(parse_qsl(raw, keep_blank_values=True))
                to_num = params.get("To", "")
                from_num = params.get("From", "")
                body_text = params.get("Body", "")
                auth_ok = self.headers.get("Authorization") == parent.expected_auth
                path_ok = self.path == parent.expected_path

                if not auth_ok or not path_ok:
                    payload = json.dumps(
                        {"code": 20003, "message": "auth or path mismatch", "status": 401}
                    ).encode("utf-8")
                    self.send_response(401)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.wfile.write(payload)
                    return

                with parent.lock:
                    fate = parent.fates.get(to_num, "accept")

                if callable(fate):
                    fate(to_num, body_text)
                    fate = "accept"

                if fate == "refuse":
                    rec = {
                        "to": to_num,
                        "from": from_num,
                        "body": body_text,
                        "decision": "refuse",
                        "sid": None,
                    }
                    with parent.lock:
                        parent.received.append(rec)
                    payload = json.dumps(
                        {"code": 21211, "message": "fictional refusal", "status": 400}
                    ).encode("utf-8")
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.wfile.write(payload)
                    return

                sid = "SM" + secrets.token_hex(16)
                rec = {
                    "to": to_num,
                    "from": from_num,
                    "body": body_text,
                    "decision": "accept",
                    "sid": sid,
                }
                with parent.lock:
                    parent.received.append(rec)
                payload = json.dumps(
                    {
                        "sid": sid,
                        "status": "queued",
                        "to": to_num,
                        "from": from_num,
                        "body": body_text,
                        "error_code": None,
                        "error_message": None,
                    }
                ).encode("utf-8")
                self.send_response(201)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(payload)

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = int(self._server.server_address[1])
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def set_fates(self, fates: dict[str, object]) -> None:
        with self.lock:
            self.fates = dict(fates)

    def clear_received(self) -> None:
        with self.lock:
            self.received.clear()

    def snapshot_received(self) -> list[dict]:
        with self.lock:
            return list(self.received)

    def adapter(self) -> TwilioShapedSms:
        return TwilioShapedSms(
            port=self.port,
            account=wires.FAKE_ACCOUNT,
            secret=wires.FAKE_CREDENTIAL,
            sender=wires.FAKE_SENDER,
            connect_seconds=5.0,
            total_seconds=20.0,
        )

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5.0)


class _LoopbackEmailHttpServer:
    """Closed local loopback HTTP fake email provider on `127.0.0.1`."""

    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.received: list[dict] = []
        self.fates: dict[str, object] = {}
        parent = self

        class _Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format, *args):  # noqa: A002
                return

            def do_POST(self):  # noqa: N802
                if self.path != "/v1/fake-email/send":
                    self.send_response(404)
                    self.send_header("Content-Length", "0")
                    self.send_header("Connection", "close")
                    self.end_headers()
                    return
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
                endpoint = str(body.get("endpoint", ""))
                subject = str(body.get("subject", ""))
                text_body = str(body.get("body", ""))
                client_ref = str(body.get("client_ref", ""))

                with parent.lock:
                    fate = parent.fates.get(endpoint, "accept")

                if callable(fate):
                    fate(endpoint, client_ref)
                    fate = "accept"

                if fate == "refuse":
                    with parent.lock:
                        parent.received.append(
                            {
                                "endpoint": endpoint,
                                "subject": subject,
                                "body": text_body,
                                "client_ref": client_ref,
                                "decision": "refuse",
                                "provider_ref": None,
                            }
                        )
                    payload = json.dumps({"error": "fictional email refusal"}).encode("utf-8")
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.wfile.write(payload)
                    return

                provider_ref = f"SES-{secrets.token_hex(12)}"
                with parent.lock:
                    parent.received.append(
                        {
                            "endpoint": endpoint,
                            "subject": subject,
                            "body": text_body,
                            "client_ref": client_ref,
                            "decision": "accept",
                            "provider_ref": provider_ref,
                        }
                    )
                payload = json.dumps({"provider_ref": provider_ref}).encode("utf-8")
                self.send_response(201)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(payload)

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = int(self._server.server_address[1])
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def set_fates(self, fates: dict[str, object]) -> None:
        with self.lock:
            self.fates = dict(fates)

    def clear_received(self) -> None:
        with self.lock:
            self.received.clear()

    def snapshot_received(self) -> list[dict]:
        with self.lock:
            return list(self.received)

    def adapter(self) -> "_LoopbackHttpEmailAdapter":
        return _LoopbackHttpEmailAdapter(self.port)

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5.0)


class _LoopbackHttpEmailAdapter:
    """`EmailAdapter` (`wire='fake'`) speaking HTTP strictly to `127.0.0.1`."""

    wire = "fake"

    def __init__(self, port: int) -> None:
        self._port = port

    def send(
        self, *, endpoint: str, subject: str, body: str, client_ref: str
    ) -> str:
        payload = json.dumps(
            {
                "endpoint": endpoint,
                "subject": subject,
                "body": body,
                "client_ref": str(client_ref),
            }
        ).encode("utf-8")
        conn = http.client.HTTPConnection("127.0.0.1", self._port, timeout=10.0)
        try:
            conn.request(
                "POST",
                "/v1/fake-email/send",
                body=payload,
                headers={
                    "Content-Type": "application/json",
                    "Content-Length": str(len(payload)),
                    "Connection": "close",
                },
            )
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8", errors="replace")
        finally:
            conn.close()
        if resp.status == 400:
            raise SendRefused("fictional loopback email server refused recipient")
        if resp.status != 201:
            raise RuntimeError(f"unexpected fake email HTTP {resp.status}: {raw}")
        data = json.loads(raw)
        return str(data["provider_ref"])

    def lookup(self, *, client_ref: str):
        return None


class _LoopbackUvicornServer:
    """Real FastAPI + uvicorn server running on `127.0.0.1:<port>`."""

    def __init__(self, app, port: int) -> None:
        self.port = port
        self._config = uvicorn.Config(
            app,
            host="127.0.0.1",
            port=port,
            log_level="warning",
            access_log=False,
        )
        self._server = uvicorn.Server(self._config)
        self._server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(target=self._server.run, daemon=True)

    def start(self) -> None:
        self._thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if not self._thread.is_alive():
                raise RuntimeError("Loopback uvicorn server exited before ready")
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=0.5):
                    return
            except OSError:
                time.sleep(0.05)
        raise TimeoutError(f"Loopback uvicorn server not ready on 127.0.0.1:{self.port}")

    def stop(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10.0)


class _StdlibWebSocket:
    """Minimal RFC-6455 loopback WebSocket client for Chrome CDP."""

    def __init__(self, ws_url: str, timeout: float = 20.0) -> None:
        parsed = urlsplit(ws_url)
        host = parsed.hostname or "127.0.0.1"
        if host not in ("127.0.0.1", "localhost"):
            raise ValueError(f"Refusing non-loopback CDP host: {host!r}")
        port = parsed.port or 80
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._sock.settimeout(timeout)
        key = base64.b64encode(secrets.token_bytes(16)).decode("ascii")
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
                raise RuntimeError("CDP WebSocket handshake closed early")
            self._buf.extend(chunk)
        head_end = self._buf.index(b"\r\n\r\n")
        head = bytes(self._buf[:head_end]).decode("latin-1")
        del self._buf[: head_end + 4]
        if " 101 " not in head.splitlines()[0]:
            raise RuntimeError(f"CDP WebSocket handshake failed: {head.splitlines()[0]}")
        expected = base64.b64encode(
            hashlib.sha1(
                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")
            ).digest()
        ).decode("ascii")
        if expected not in head:
            raise RuntimeError("CDP WebSocket handshake Sec-WebSocket-Accept mismatch")

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise EOFError("CDP WebSocket closed")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def send_text(self, text: str) -> None:
        data = text.encode("utf-8")
        mask = secrets.token_bytes(4)
        header = bytearray([0x81])
        length = len(data)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self._sock.sendall(bytes(header) + masked)

    def _send_pong(self, payload: bytes) -> None:
        mask = secrets.token_bytes(4)
        header = bytearray([0x8A, 0x80 | len(payload)])
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

    def recv_text(self, timeout: float = 20.0) -> str:
        self._sock.settimeout(timeout)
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
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if opcode == 0x9:
                self._send_pong(payload)
                continue
            if opcode == 0xA:
                continue
            if opcode == 0x8:
                raise EOFError("CDP WebSocket closed by Chrome")
            if opcode in (0x1, 0x0):
                fragments.append(payload)
                if fin:
                    return b"".join(fragments).decode("utf-8")

    def close(self) -> None:
        try:
            self._sock.close()
        except OSError:
            pass


class ChromeCdpSession:
    """Isolated headless Chrome 159 CDP browser session with offline loopback
    host-resolver rules, real `Input.dispatchKeyEvent` keyboard synthesis, and
    hardened PGID teardown."""

    def __init__(self, base_url: str, label: str = "desk") -> None:
        self.base_url = base_url
        self.label = label
        self.profile_dir = pathlib.Path(
            tempfile.mkdtemp(prefix=f"libration-chrome-{label}-")
        )
        self._proc: subprocess.Popen | None = None
        self._ws: _StdlibWebSocket | None = None
        self._msg_id = 0
        self._closed = False
        self.version_str = ""
        try:
            self._launch()
        except Exception:
            self.close()
            raise

    def _launch(self) -> None:
        chrome_bin = _find_chrome()
        ver = subprocess.run(
            [chrome_bin, "--version"], capture_output=True, text=True, timeout=15
        )
        self.version_str = ver.stdout.strip()
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-extensions",
            "--disable-background-timer-throttling",
            "--disable-renderer-backgrounding",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            "--window-size=1280,800",
            "--remote-debugging-port=0",
            f"--user-data-dir={self.profile_dir}",
            "about:blank",
        ]
        self._proc = subprocess.Popen(
            cmd,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        port_file = self.profile_dir / "DevToolsActivePort"
        deadline = time.monotonic() + 20.0
        debug_port: int | None = None
        while time.monotonic() < deadline:
            if self._proc.poll() is not None:
                err_out = ""
                if self._proc.stderr is not None:
                    err_out = self._proc.stderr.read().decode("utf-8", errors="replace")
                raise RuntimeError(
                    f"Chrome exited early (rc={self._proc.returncode}): {err_out}"
                )
            if port_file.is_file():
                lines = port_file.read_text(encoding="utf-8").splitlines()
                if lines and lines[0].strip().isdigit():
                    debug_port = int(lines[0].strip())
                    break
            time.sleep(0.05)
        if debug_port is None:
            raise TimeoutError("Chrome DevToolsActivePort did not appear")

        ws_url: str | None = None
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(
                    f"http://127.0.0.1:{debug_port}/json/list", timeout=2.0
                ) as resp:
                    targets = json.loads(resp.read().decode("utf-8"))
                for t in targets:
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        ws_url = t["webSocketDebuggerUrl"]
                        break
                if ws_url:
                    break
            except Exception:
                pass
            time.sleep(0.05)
        if not ws_url:
            raise TimeoutError("Chrome CDP page WebSocket URL not found")

        self._ws = _StdlibWebSocket(ws_url, timeout=20.0)
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Network.enable")

    def send(
        self, method: str, params: dict | None = None, timeout: float = 20.0
    ) -> dict:
        assert self._ws is not None
        self._msg_id += 1
        target_id = self._msg_id
        payload: dict = {"id": target_id, "method": method}
        if params is not None:
            payload["params"] = params
        self._ws.send_text(json.dumps(payload))
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"CDP timeout waiting for {method}")
            raw = self._ws.recv_text(timeout=remaining)
            msg = json.loads(raw)
            if msg.get("id") == target_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP error for {method}: {msg['error']}")
                return msg.get("result") or {}

    def eval_js(self, expr: str, *, await_promise: bool = True):
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": expr,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return (res.get("result") or {}).get("value")

    def wait_for(self, js_expr: str, timeout: float = 15.0, desc: str = ""):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            val = self.eval_js(js_expr)
            if val:
                return val
            time.sleep(0.05)
        preview = ""
        try:
            preview = str(self.eval_js("document.body ? document.body.innerText.slice(0, 600) : ''"))
        except Exception:
            pass
        raise TimeoutError(f"Timed out waiting for {desc or js_expr}; body={preview!r}")

    def navigate(self, path: str) -> None:
        url = self.base_url + path if path.startswith("/") else path
        self.send("Page.navigate", {"url": url})
        self.wait_for(
            "document.readyState === 'complete' && Boolean(document.querySelector('main.console'))",
            timeout=15.0,
            desc=f"navigation to {path}",
        )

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

    def dispatch_key(
        self,
        *,
        event_type: str,
        key: str,
        code: str,
        vk: int,
        modifiers: int = 0,
        text: str = "",
    ) -> None:
        params: dict = {
            "type": event_type,
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": vk,
            "nativeVirtualKeyCode": vk,
            "modifiers": modifiers,
        }
        if text:
            params["text"] = text
            params["unmodifiedText"] = text
        self.send("Input.dispatchKeyEvent", params)

    def press_tab(self, *, shift: bool = False) -> None:
        mods = 8 if shift else 0
        self.dispatch_key(event_type="rawKeyDown", key="Tab", code="Tab", vk=9, modifiers=mods)
        self.dispatch_key(event_type="keyUp", key="Tab", code="Tab", vk=9, modifiers=mods)

    def press_enter(self) -> None:
        self.dispatch_key(
            event_type="keyDown",
            key="Enter",
            code="Enter",
            vk=13,
            text="\r",
        )
        self.dispatch_key(event_type="keyUp", key="Enter", code="Enter", vk=13)

    def press_escape(self) -> None:
        self.dispatch_key(event_type="rawKeyDown", key="Escape", code="Escape", vk=27)
        self.dispatch_key(event_type="keyUp", key="Escape", code="Escape", vk=27)

    def hold_space(self, duration_ms: int) -> None:
        self.dispatch_key(
            event_type="rawKeyDown",
            key=" ",
            code="Space",
            vk=32,
            text=" ",
        )
        time.sleep(duration_ms / 1000.0)
        self.dispatch_key(event_type="keyUp", key=" ", code="Space", vk=32)

    def insert_text(self, text: str) -> None:
        self.send("Input.insertText", {"text": text})

    def active_element_info(self) -> dict:
        return self.eval_js(
            """(() => {
              const el = document.activeElement;
              if (!el) return { tag: null, id: '', cls: '', text: '' };
              const r = el.getBoundingClientRect();
              const cs = window.getComputedStyle(el);
              const cx = r.left + r.width / 2;
              const cy = r.top + r.height / 2;
              const inVp = cx >= 0 && cy >= 0 && cx <= window.innerWidth && cy <= window.innerHeight;
              const hit = inVp ? document.elementFromPoint(cx, cy) : null;
              const hitOk = Boolean(hit && (hit === el || el.contains(hit) || hit.contains(el)));
              return {
                tag: el.tagName,
                id: el.id || '',
                cls: typeof el.className === 'string' ? el.className : '',
                role: el.getAttribute('role') || '',
                text: (el.innerText || el.value || '').trim().slice(0, 120),
                rect: {
                  left: Math.round(r.left * 10) / 10,
                  top: Math.round(r.top * 10) / 10,
                  width: Math.round(r.width * 10) / 10,
                  height: Math.round(r.height * 10) / 10,
                },
                outlineStyle: cs.outlineStyle,
                outlineWidth: parseFloat(cs.outlineWidth || '0') || 0,
                outlineColor: cs.outlineColor,
                boxShadow: cs.boxShadow,
                hitOk,
                inVp,
              };
            })()"""
        )

    def reset_focus_to_document_start(self) -> None:
        """Blur any focused control without moving focus to a target control,
        so subsequent real CDP `Tab` events start from document start."""
        self.eval_js(
            "(() => { if (document.activeElement && document.activeElement.blur) "
            "document.activeElement.blur(); window.scrollTo(0, 0); return true; })()"
        )

    def tab_to_id(self, target_id: str, max_tabs: int = 160) -> tuple[int, dict]:
        """Reach `#target_id` strictly via real CDP `Tab` traversal (never JS
        `.focus()` or `.click()`). Returns `(tab_steps, active_info)`."""
        for step in range(1, max_tabs + 1):
            self.press_tab(shift=False)
            info = self.active_element_info()
            if info.get("id") == target_id:
                return step, info
        raise AssertionError(
            f"Real CDP Tab traversal did not reach #{target_id!r} within {max_tabs} tabs"
        )

    def sign_in_via_keyboard(self, handle: str, password: str, expected_name: str) -> None:
        """Sign into `/console` through the real UI sign-in form using ONLY real
        CDP `Tab`, `Input.insertText`, and `Enter` key events."""
        self.navigate("/console")
        self.wait_for(
            "Boolean(document.getElementById('op-handle'))",
            timeout=15.0,
            desc="operator sign-in form",
        )
        self.reset_focus_to_document_start()
        self.tab_to_id("op-handle", max_tabs=40)
        self.insert_text(handle)
        self.press_tab(shift=False)
        pw_info = self.active_element_info()
        if pw_info.get("id") != "op-password":
            raise AssertionError(f"Expected Tab from #op-handle to reach #op-password, got {pw_info}")
        self.insert_text(password)
        self.press_tab(shift=False)
        btn_info = self.active_element_info()
        if btn_info.get("tag") != "BUTTON":
            raise AssertionError(f"Expected Tab from #op-password to reach submit button, got {btn_info}")
        self.press_enter()
        self.wait_for(
            f"Boolean(document.querySelector('header.mast .meta') && "
            f"(document.querySelector('header.mast .meta').textContent || '')"
            f".toLowerCase().includes({json.dumps(expected_name.lower())}))",
            timeout=15.0,
            desc=f"masthead seat {expected_name}",
        )
        self.wait_for(
            "Boolean(document.querySelector('section.dispatch') && "
            "document.querySelector('section.escalations'))",
            timeout=15.0,
            desc="signed-in Dispatch and Escalations panels",
        )

    def reload_card_console(self, card_id: str) -> None:
        """Fresh full navigation to `/console?card={card_id}` waiting for
        Dispatch, Escalations, CaseRoom, and Ledger to settle."""
        self.navigate(f"/console?card={card_id}")
        self.wait_for(
            "Boolean(document.querySelector('section.dispatch') && "
            "document.querySelector('section.escalations') && "
            "document.querySelector('section.caseroom') && "
            "document.querySelector('section.ledgrid'))",
            timeout=15.0,
            desc=f"fresh reload of /console?card={card_id}",
        )

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._ws is not None:
            self._ws.close()
            self._ws = None
        if self._proc is not None:
            if self._proc.poll() is None:
                try:
                    os.killpg(self._proc.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                try:
                    self._proc.wait(timeout=5.0)
                except subprocess.TimeoutExpired:
                    try:
                        os.killpg(self._proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    self._proc.wait(timeout=5.0)
            if self._proc.stderr is not None:
                self._proc.stderr.close()
            self._proc = None
        shutil.rmtree(self.profile_dir, ignore_errors=True)


class UnansweredHighNeedPageBaselineTest(unittest.TestCase):
    """Real end-to-end UX baseline suite on `main@6dae8986` for the operator
    returning to an unanswered high-need page alongside an ordinary duty."""

    _saved_env: dict[str, str | None] = {}
    _hall_seq: int = 0

    @classmethod
    def setUpClass(cls) -> None:
        # 1. Start isolated PG18 container on SPINE_TEST_WORKER (5893).
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (T1,),
            )
            cls.release_id, cls.ontology = cur.fetchone()
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, T1),
            )
            cur.execute(
                f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PW}'"
            )
        cls.addClassCleanup(cls._revoke_app_login)

        cls.app_dsn = db_util.DSN.replace("postgres:test@", f"spine_app:{APP_PW}@")

        # 2. Local synthetic RFC-3161 TSA so worker.beat folds & anchors events.
        cls.tsa_dir = pathlib.Path(tempfile.mkdtemp(prefix="libration-tsa-unanswered-"))
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(str(cls.tsa_dir), name="Unanswered Page Baseline TSA")
        _tsa_sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": str(cls.tsa_dir)})
        cls.tsa_sign = staticmethod(_tsa_sign)
        cls.tsa_ca_pem = (cls.tsa_dir / "ca.crt").read_bytes()

        # 3. Closed local loopback HTTP fake SMS and email wires (127.0.0.1).
        cls.sms_server = _LoopbackSmsHttpServer()
        cls.addClassCleanup(cls.sms_server.stop)
        cls.email_server = _LoopbackEmailHttpServer()
        cls.addClassCleanup(cls.email_server.stop)

        # 4. Build Vite SPA into a temp directory outside the tracked tree.
        cls.vite_work_dir, cls.vite_dist_dir = _build_spa_into_tempdir()
        cls.addClassCleanup(shutil.rmtree, cls.vite_work_dir, True)
        cls.addClassCleanup(shutil.rmtree, cls.vite_dist_dir, True)

        # 5. Configure env (saving & restoring without unittest.mock) and start
        # loopback uvicorn serving API + temp-built SPA.
        port = _free_loopback_port()
        cls.base_url = f"http://127.0.0.1:{port}"
        overrides: dict[str, str | None] = {
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": SESSION_SECRET,
            "SPINE_PAGE_BASE_URL": cls.base_url,
            "SPINE_WEBHOOK_REQUIRE_SIGNATURE": "1",
            "SPINE_SMS_WEBHOOK_SECRET": SMS_WEBHOOK_SECRET,
            "SPINE_EMAIL_WEBHOOK_SECRET": EMAIL_WEBHOOK_SECRET,
            "SPINE_OIDC_REQUIRED": None,
            "SPINE_OIDC_ISSUER": None,
            "SPINE_OIDC_CLIENT_ID": None,
            "SPINE_OIDC_CLIENT_SECRET": None,
        }
        cls._saved_env = {k: os.environ.get(k) for k in overrides}
        for k, v in overrides.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        cls.addClassCleanup(cls._restore_env)

        cls._prior_routes = list(app_mod.app.router.routes)
        app_mod.mount_console(app_mod.app, cls.vite_dist_dir)
        cls.addClassCleanup(cls._restore_routes)

        cls.server = _LoopbackUvicornServer(app_mod.app, port)
        cls.server.start()
        cls.addClassCleanup(cls.server.stop)

        # 6. Configure campus on-call roster via real HTTP route:
        #    Primary = Desk A (`r-okafor`), Backup = Desk B (`ops-lead`).
        with httpx.Client(base_url=cls.base_url, timeout=HTTP_TIMEOUT) as c:
            lr = c.post(
                "/api/console/session/login",
                json={"handle": APPROVER, "password": PW},
            )
            assert lr.status_code == 200, lr.text
            rr = c.put(
                "/api/console/oncall/roster",
                json={
                    "primary_ref": DESK_A,
                    "primary_endpoint": PAGER_PRIMARY,
                    "backup_ref": DESK_B,
                    "backup_endpoint": PAGER_BACKUP,
                },
            )
            assert rr.status_code == 200, rr.text

        # 7. Launch BOTH isolated headless Chrome 159 desks and sign in via real
        #    keyboard entry on `/console`.
        cls.desk_a = ChromeCdpSession(cls.base_url, label="desk-a")
        cls.addClassCleanup(cls.desk_a.close)
        cls.desk_b = ChromeCdpSession(cls.base_url, label="desk-b")
        cls.addClassCleanup(cls.desk_b.close)
        assert "Chrome 159" in cls.desk_a.version_str, cls.desk_a.version_str
        assert "Chrome 159" in cls.desk_b.version_str, cls.desk_b.version_str
        cls.desk_a.sign_in_via_keyboard(DESK_A, PW, DESK_A_NAME)
        cls.desk_b.sign_in_via_keyboard(DESK_B, PW, DESK_B_NAME)

    @classmethod
    def _restore_routes(cls) -> None:
        app_mod.app.router.routes[:] = cls._prior_routes

    @classmethod
    def _restore_env(cls) -> None:
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @classmethod
    def _revoke_app_login(cls) -> None:
        try:
            with cls.admin.cursor() as cur:
                cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        except psycopg.Error:
            pass

    # ── Helpers ────────────────────────────────────────────────────────────

    def _app_conn(self) -> psycopg.Connection:
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            who = cur.fetchone()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _q(self, sql: str, *params):
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _db_now(self) -> datetime:
        return self._q("SELECT now()")[0][0]

    def _new_hall(self, label_prefix: str) -> str:
        type(self)._hall_seq += 1
        node = f"space-unans-{self._hall_seq:03d}"
        self._q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
            "'{\"source_document\":\"floorplan.pdf\"}')",
            T1,
            self.release_id,
            self.ontology,
            node,
            f"{label_prefix} {self._hall_seq}",
        )
        return node

    def _seed_member(
        self,
        node: str,
        member_ref: str,
        *,
        sms: str | None = None,
        email: str | None = None,
        declared_high_need: bool = False,
    ) -> None:
        if declared_high_need:
            self._q(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                T1,
                member_ref,
                node,
                NOW - timedelta(days=5),
            )
        else:
            self._q(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s)",
                T1,
                member_ref,
                node,
                NOW - timedelta(days=30),
                NOW - timedelta(hours=1),
                NOW,
            )
        for ch, ep in (("sms", sms), ("email", email)):
            if ep is not None:
                self._q(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s,%s,%s,%s,'sis.contacts',%s,%s,false)",
                    T1,
                    member_ref,
                    ch,
                    ep,
                    NOW - timedelta(hours=1),
                    NOW,
                )

    def _new_card_and_approved_notice(
        self, node: str, *, urgency: str = "urgent", reason: str = "Fictional outage notice"
    ) -> tuple[str, str]:
        [(card_id,)] = self._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s,'triaged','none','none') RETURNING card_id::text",
            T1,
        )
        drafted = assess_and_draft(
            self.admin,
            tenant_id=T1,
            card_id=card_id,
            entities=[node],
            owner_ref=DUTY_SEAT,
            now=NOW,
            urgency=urgency,
        )
        notice_id = str(drafted["notice_id"])
        notices_resp = self._as_operator(
            APPROVER, "GET", f"/api/console/cards/{card_id}/notices"
        )
        self.assertEqual(notices_resp.status_code, 200, notices_resp.text)
        digest = next(
            n["rendering_hash"]
            for n in notices_resp.json()["notices"]
            if n["notice_id"] == notice_id
        )
        approve_resp = self._as_operator(
            APPROVER,
            "POST",
            f"/api/console/notices/{notice_id}/approve",
            json_body={"reason": reason, "rendering_hash": digest},
        )
        self.assertEqual(approve_resp.status_code, 200, approve_resp.text)
        return card_id, notice_id

    def _beat(self, conn: psycopg.Connection) -> dict:
        """One real worker beat with AI disabled (`understanding=None`),
        closed loopback HTTP SMS + email wires, and local synthetic TSA."""
        out = worker.beat(
            conn,
            tenant_id=T1,
            adapter=self.sms_server.adapter(),
            email_adapter=self.email_server.adapter(),
            understanding=None,
            sign=self.tsa_sign,
            trusted_ca_pem=self.tsa_ca_pem,
            window_at=_daytime,
            now=NOW,
            send_clock=self._db_now(),
        )
        for organ in ("lifecycle", "dispatch", "last_inch", "chain", "page", "page_delivery"):
            self.assertNotIn(organ, out["errors"], f"worker organ {organ} errored: {out['errors']}")
        return out

    def _as_operator(
        self,
        handle: str,
        method: str,
        path: str,
        *,
        json_body: dict | None = None,
    ) -> httpx.Response:
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            lr = c.post(
                "/api/console/session/login",
                json={"handle": handle, "password": PW},
            )
            self.assertEqual(lr.status_code, 200, lr.text)
            return c.request(method, path, json=json_body)

    def _signed_email_webhook(
        self, provider_ref: str, event_name: str, *, signed: bool = True
    ) -> httpx.Response:
        raw = json.dumps(
            {"provider_ref": provider_ref, "event": event_name},
            separators=(",", ":"),
        ).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if signed:
            headers["X-Libration-Signature"] = webhook_auth.sign_hmac_sha256(
                EMAIL_WEBHOOK_SECRET.encode("utf-8"), raw
            )
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            return c.post("/webhooks/email/events", content=raw, headers=headers)

    def _dom_snapshot(self, desk: ChromeCdpSession) -> dict:
        return desk.eval_js(
            """(() => {
              const grab = (sel) => {
                const el = document.querySelector(sel);
                return el ? el.innerText : '';
              };
              const mast = (document.querySelector('header.mast .meta')?.textContent || '').trim();
              const escRows = Array.from(document.querySelectorAll('section.escalations .esc')).map((row) => ({
                high: row.classList.contains('high'),
                kicker: (row.querySelector('.esckick')?.textContent || '').trim(),
                who: (row.querySelector('.escwho')?.textContent || '').trim(),
                why: (row.querySelector('.escwhy')?.textContent || '').trim(),
                meta: Array.from(row.querySelectorAll('.escmeta')).map((m) => (m.textContent || '').trim()),
                holder: (row.querySelector('.escholder')?.textContent || '').trim(),
                hasCloseBtn: Boolean(row.querySelector('button.signhold')),
                closeBtnId: row.querySelector('button.signhold')?.id || '',
              }));
              const pageRows = Array.from(document.querySelectorAll('section.dispatch .esccard')).flatMap((card) => {
                const head = (card.querySelector('.escwhat')?.textContent || '').trim().toLowerCase();
                if (!head.includes('page')) return [];
                return Array.from(card.querySelectorAll('.esc')).map((row) => ({
                  high: row.classList.contains('high'),
                  kicker: (row.querySelector('.esckick')?.textContent || '').trim(),
                  who: (row.querySelector('.escwho')?.textContent || '').trim(),
                  metas: Array.from(row.querySelectorAll('.escmeta')).map((m) => (m.textContent || '').trim()),
                  ackBtnId: row.querySelector('button[id^="ack-page-"]')?.id || '',
                  hasManualSelect: Boolean(row.querySelector('select[id^="manual-outcome-"]')),
                }));
              });
              const followUpRows = Array.from(document.querySelectorAll('section.dispatch .esccard')).flatMap((card) => {
                const head = (card.querySelector('.escwhat')?.textContent || '').trim().toLowerCase();
                if (!head.includes('follow-up')) return [];
                return Array.from(card.querySelectorAll('.esc')).map((row) => ({
                  high: row.classList.contains('high'),
                  kicker: (row.querySelector('.esckick')?.textContent || '').trim(),
                  who: (row.querySelector('.escwho')?.textContent || '').trim(),
                  meta: (row.querySelector('.escmeta')?.textContent || '').trim(),
                  hasAnyButton: Boolean(row.querySelector('button')),
                }));
              });
              return {
                mast,
                dispatchText: grab('section.dispatch'),
                escalationsText: grab('section.escalations'),
                caseroomText: grab('section.caseroom'),
                ledgerText: grab('section.ledgrid'),
                fullText: document.body ? document.body.innerText : '',
                escRows,
                pageRows,
                followUpRows,
              };
            })()"""
        )

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 1: Unanswered high-need page vs separate ordinary duty, handover /
    # escalation, two-desk return, and real keyboard acknowledgement.
    # ═══════════════════════════════════════════════════════════════════════
    def test_1_unanswered_high_need_page_handover_two_desk_return_and_keyboard_ack(
        self,
    ) -> None:
        conn = self._app_conn()
        self.sms_server.clear_received()
        self.email_server.clear_received()

        # Seed one high-need duty (SMS fails -> immediate high-need task + page)
        # AND one separate ordinary duty (both SMS & email fail -> ordinary task, 0 page).
        hall_hn = self._new_hall("T1 High-Need Hall")
        hall_ord = self._new_hall("T1 Ordinary Hall")
        member_hn = "t1-hn-resident"
        member_ord = "t1-ord-resident"
        email_hn = "t1-hn@example.edu"
        email_ord = "t1-ord@example.edu"

        self._seed_member(
            hall_hn,
            member_hn,
            sms=PHONE_T1_HN,
            email=email_hn,
            declared_high_need=True,
        )
        self._seed_member(
            hall_ord,
            member_ord,
            sms=PHONE_T1_ORD,
            email=email_ord,
            declared_high_need=False,
        )

        self.sms_server.set_fates(
            {
                PHONE_T1_HN: "refuse",
                PHONE_T1_ORD: "refuse",
                PAGER_PRIMARY: "accept",
                PAGER_BACKUP: "accept",
            }
        )
        self.email_server.set_fates(
            {
                email_hn: "accept",
                email_ord: "refuse",
            }
        )

        card_hn, notice_hn = self._new_card_and_approved_notice(
            hall_hn, urgency="urgent", reason="Fictional urgent high-need outage T1"
        )
        card_ord, notice_ord = self._new_card_and_approved_notice(
            hall_ord, urgency="urgent", reason="Fictional ordinary control notice T1"
        )

        # Beat 1: dispatches notices, opens BOTH tasks, fires ONLY high-need page,
        # delivers primary page attempt over loopback SMS HTTP wire, folds chain.
        b1 = self._beat(conn)
        self.assertEqual(b1["last_inch"]["opened"], 2, b1["last_inch"])
        self.assertEqual(b1["page"]["high_need_pages"], 1, b1["page"])
        self.assertEqual(b1["page_delivery"]["sent"], 1, b1["page_delivery"])
        self.assertEqual(b1["page_delivery"]["accepted"], 1, b1["page_delivery"])

        [(task_hn, hn_reason, hn_flag, hn_res)] = self._q(
            "SELECT task_id::text, reason, high_need, resolved_at "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            T1,
            notice_hn,
            member_hn,
        )
        [(task_ord, ord_reason, ord_flag, ord_res)] = self._q(
            "SELECT task_id::text, reason, high_need, resolved_at "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            T1,
            notice_ord,
            member_ord,
        )
        self.assertEqual((hn_reason, hn_flag, hn_res), ("channel_failed", True, None))
        self.assertEqual((ord_reason, ord_flag, ord_res), ("channel_failed", False, None))

        # High-need task fired 1 page; ordinary task fired 0 pages.
        [(page_hn, p_kind, p_contact, p_acked, p_stale)] = self._q(
            "SELECT page_id::text, subject_kind, contact_ref, acked_at, stale_sealed_at "
            "FROM spine.pages WHERE tenant_id = %s AND subject_id = %s",
            T1,
            task_hn,
        )
        self.assertEqual((p_kind, p_contact, p_acked, p_stale), ("restore_reach_high_need", DESK_A, None, None))
        [(ord_page_cnt,)] = self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND subject_id = %s",
            T1,
            task_ord,
        )
        self.assertEqual(ord_page_cnt, 0)

        # Verify loopback SMS fake received primary pager HTTP request with zero member PII.
        primary_sms_reqs = [
            r for r in self.sms_server.snapshot_received() if r["to"] == PAGER_PRIMARY
        ]
        self.assertEqual(len(primary_sms_reqs), 1, primary_sms_reqs)
        self.assertIn(page_hn, primary_sms_reqs[0]["body"])
        self.assertNotIn(member_hn, primary_sms_reqs[0]["body"])
        self.assertNotIn(PHONE_T1_HN, primary_sms_reqs[0]["body"])
        self.assertNotIn(email_hn, primary_sms_reqs[0]["body"])

        # Before escalation to backup: Desk B (`ops-lead`) and `dean-rivera` are
        # NOT addressed and receive 403 on page acknowledge, mutating 0 DB rows.
        for unaddressed in (DESK_B, APPROVER):
            refused = self._as_operator(
                unaddressed,
                "POST",
                f"/api/console/pages/{page_hn}/acknowledge",
                json_body={},
            )
            self.assertEqual(refused.status_code, 403, f"{unaddressed}: {refused.text}")
            self.assertIn("not sent to this seat", refused.text)

        # ── Advance unanswered high-need page through real handover/escalation ──
        # Stage 1: Primary ack deadline passes unanswered -> stale_sealed_at +
        # cascade='backup' -> backup delivery attempt to Desk B (`ops-lead`).
        self._q(
            "UPDATE spine.pages SET ack_deadline = now() - interval '5 minutes' "
            "WHERE tenant_id = %s AND page_id = %s",
            T1,
            page_hn,
        )
        b2 = self._beat(conn)
        self.assertEqual(b2["page"]["stale_pages"], 1, b2["page"])
        self.assertEqual(b2["page_delivery"]["escalated"], 1, b2["page_delivery"])
        self.assertEqual(b2["page_delivery"]["sent"], 1, b2["page_delivery"])
        self.assertEqual(b2["page_delivery"]["accepted"], 1, b2["page_delivery"])

        [(phase_1, cascade_1, b_slot_1)] = self._q(
            "SELECT phase, sealed_cascade, backup_slot FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s",
            T1,
            page_hn,
        )
        self.assertEqual((phase_1, cascade_1, b_slot_1), ("backup", "backup", "backup"))
        backup_sms_reqs = [
            r for r in self.sms_server.snapshot_received() if r["to"] == PAGER_BACKUP
        ]
        self.assertEqual(len(backup_sms_reqs), 1, backup_sms_reqs)
        self.assertIn(page_hn, backup_sms_reqs[0]["body"])
        self.assertNotIn(member_hn, backup_sms_reqs[0]["body"])

        # GAP PROOF (page escalation vs. follow-up holding divergence):
        # Even after the page escalated to Backup (Desk B), `spine.last_inch_holders`
        # stays pinned to Desk A (`r-okafor`), because `owed.hold_unheld` only moves
        # holdings when the holder is deactivated or becomes a shield seat, and no
        # HTTP route or UI control transfers a single follow-up.
        holdings_after_esc = self._q(
            "SELECT holding_id::text, holder_ref, basis, acked_at, acked_by, ended_at, ended_reason "
            "FROM spine.last_inch_holders WHERE tenant_id = %s AND task_id = %s",
            T1,
            task_hn,
        )
        self.assertEqual(len(holdings_after_esc), 1)
        self.assertEqual(
            (holdings_after_esc[0][1], holdings_after_esc[0][2], holdings_after_esc[0][3],
             holdings_after_esc[0][4], holdings_after_esc[0][5], holdings_after_esc[0][6]),
            (DESK_A, "on_call_contact", None, None, None, None),
        )

        # Stage 2: Backup deadline ALSO passes unanswered -> phase='manual_required'.
        # Also confirm `last_inch_holders.ack_deadline` is kept immutable by 0152 trigger.
        self._q(
            "UPDATE spine.page_deliveries "
            "SET backup_deadline = escalated_at + interval '1 millisecond', "
            "    ack_minutes = 1.0 / 60000.0 "
            "WHERE tenant_id = %s AND page_id = %s",
            T1,
            page_hn,
        )
        time.sleep(0.02)
        b3 = self._beat(conn)
        self.assertEqual(b3["page_delivery"]["manual"], 1, b3["page_delivery"])

        [(phase_2, manual_at)] = self._q(
            "SELECT phase, manual_required_at FROM spine.page_deliveries "
            "WHERE tenant_id = %s AND page_id = %s",
            T1,
            page_hn,
        )
        self.assertEqual(phase_2, "manual_required")
        self.assertIsNotNone(manual_at)

        man_resp = self._as_operator(DESK_A, "GET", "/api/console/pages/manual-required")
        self.assertEqual(man_resp.status_code, 200, man_resp.text)
        self.assertIn(page_hn, [p["page_id"] for p in man_resp.json()["pages"]])

        # Snapshot pre-answer delivery projections & CaseRoom notices for `card_hn`.
        deliv_before = self._q(
            "SELECT delivery_id::text, channel, state, detail "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s ORDER BY channel, delivery_id",
            T1,
            notice_hn,
        )
        notices_before = self._as_operator(
            DESK_A, "GET", f"/api/console/cards/{card_hn}/notices"
        ).json()
        for rung in notices_before["notices"][0]["deliveries"]:
            self.assertFalse(rung["claims_read"])

        # ── Inspect BOTH Desk A and Desk B in Chrome 159 BEFORE answering ──
        self.desk_a.reload_card_console(card_hn)
        self.desk_b.reload_card_console(card_hn)
        snap_a_pre = self._dom_snapshot(self.desk_a)
        snap_b_pre = self._dom_snapshot(self.desk_b)

        for label, snap, expected_mine in (
            ("Desk A", snap_a_pre, True),
            ("Desk B", snap_b_pre, False),
        ):
            # Dispatch shows the stale unanswered page with BOTH primary + backup attempts
            # AND the manual fallback prompt.
            [p_row] = [r for r in snap["pageRows"] if r["ackBtnId"] == f"ack-page-{page_hn}"]
            self.assertTrue(p_row["high"], f"{label}: stale page must carry .high")
            self.assertIn("stale", p_row["kicker"].lower())
            self.assertEqual(p_row["who"], "restore_reach_high_need")
            joined_meta = " ".join(p_row["metas"])
            self.assertIn(task_hn, joined_meta)
            self.assertIn(f"primary try 1 → {DESK_A}", joined_meta)
            self.assertIn(f"backup try 1 → {DESK_B}", joined_meta)
            self.assertTrue(p_row["hasManualSelect"], f"{label}: manual-required select must render")

            # Dispatch follow-ups show BOTH tasks, NEITHER marked .high and NEITHER offering buttons.
            [fu_hn] = [r for r in snap["followUpRows"] if task_hn in r["meta"]]
            [fu_ord] = [r for r in snap["followUpRows"] if task_ord in r["meta"]]
            self.assertFalse(fu_hn["high"], "Dispatch FollowUpRow omits high_need styling")
            self.assertFalse(fu_ord["high"])
            self.assertFalse(fu_hn["hasAnyButton"], "Dispatch FollowUpRow offers zero accept/transfer controls")
            if expected_mine:
                self.assertEqual(fu_hn["kicker"], "follow-up · held by you")
            else:
                self.assertEqual(fu_hn["kicker"], "follow-up")
            self.assertIn(DESK_A, fu_hn["meta"])

            # Escalations shows high-need (.high) and ordinary (non-.high) clearly,
            # WITH holder/basis/ack_due, and ZERO page status or page_id.
            [e_hn] = [r for r in snap["escRows"] if r["who"] == member_hn]
            [e_ord] = [r for r in snap["escRows"] if r["who"] == member_ord]
            self.assertTrue(e_hn["high"])
            self.assertEqual(e_hn["kicker"], "high need · unreached")
            self.assertFalse(e_ord["high"])
            self.assertEqual(e_ord["kicker"], "unreached")
            self.assertIn(DESK_A, e_hn["holder"])
            self.assertIn("on_call_contact", e_hn["holder"])
            self.assertIn("ack ", e_hn["holder"])
            self.assertNotIn(page_hn, snap["escalationsText"])

            # CaseRoom & Ledger on `card_hn`
            self.assertIn("DISPATCHED", snap["caseroomText"].upper())
            self.assertIn("NEVER A READ", snap["caseroomText"].upper())
            self.assertIn("the carrier failed it", snap["caseroomText"])
            self.assertNotIn(member_hn, snap["caseroomText"])
            self.assertIn("page.sent", snap["ledgerText"])
            self.assertIn("page.stale_escalated", snap["ledgerText"])
            self.assertIn("restore_reach.opened", snap["ledgerText"])
            self.assertIn("0 breaks", snap["ledgerText"].lower())

        # ── Execute ACTUAL KEYBOARD ROUTE on Desk A (`r-okafor`) ──────────
        ack_btn_id = f"ack-page-{page_hn}"
        self.desk_a.reset_focus_to_document_start()
        tab_steps, focused = self.desk_a.tab_to_id(ack_btn_id, max_tabs=160)
        self.assertGreater(tab_steps, 0)
        self.assertEqual(focused["id"], ack_btn_id)
        self.assertTrue(
            focused["outlineWidth"] > 0 and focused["outlineStyle"] != "none",
            f"Expected visible focus outline on #{ack_btn_id}, got {focused}",
        )
        # Verify reverse Shift+Tab then forward Tab returns cleanly (no trap).
        self.desk_a.press_tab(shift=True)
        prev_info = self.desk_a.active_element_info()
        self.assertNotEqual(prev_info["id"], ack_btn_id)
        self.desk_a.press_tab(shift=False)
        self.assertEqual(self.desk_a.active_element_info()["id"], ack_btn_id)

        # Single Enter opens inline .confirmstep WITHOUT acknowledging; Escape cancels
        # and restores focus to #ack-page-{page_hn}.
        self.desk_a.press_enter()
        self.desk_a.wait_for(
            f"Boolean(document.getElementById('{ack_btn_id}-confirm'))",
            timeout=5.0,
            desc="inline confirmstep on Enter",
        )
        [(acked_after_enter,)] = self._q(
            "SELECT acked_at FROM spine.pages WHERE tenant_id = %s AND page_id = %s",
            T1,
            page_hn,
        )
        self.assertIsNone(acked_after_enter, "Single Enter must never acknowledge a page")
        self.desk_a.press_escape()
        self.desk_a.wait_for(
            f"!document.getElementById('{ack_btn_id}-confirm')",
            timeout=5.0,
            desc="confirmstep closed on Escape",
        )
        self.assertEqual(self.desk_a.active_element_info()["id"], ack_btn_id)

        # Early Space release (250ms < 900ms HOLD_MS) commits NOTHING.
        # Wait past `Dispatch.tsx:355` `CANCEL_DRAIN_MS = 450` before re-holding.
        self.desk_a.hold_space(250)
        time.sleep(0.55)
        [(acked_after_early,)] = self._q(
            "SELECT acked_at FROM spine.pages WHERE tenant_id = %s AND page_id = %s",
            T1,
            page_hn,
        )
        self.assertIsNone(acked_after_early, "Early Space release must commit nothing")

        # Full keyboard Space hold (1150ms > 900ms HOLD_MS) commits real
        # POST /api/console/pages/{page_hn}/acknowledge!
        self.desk_a.hold_space(1150)
        self.desk_a.wait_for(
            f"!document.getElementById({json.dumps(ack_btn_id)})",
            timeout=15.0,
            desc="acknowledged page disappearing from Dispatch",
        )

        # Fold `page.acknowledged` into `spine.events` via real worker beat.
        self._beat(conn)

        # ── Reload BOTH desks fresh and assert exact DB + API + UI state ──
        self.desk_a.reload_card_console(card_hn)
        self.desk_b.reload_card_console(card_hn)
        snap_a_post = self._dom_snapshot(self.desk_a)
        snap_b_post = self._dom_snapshot(self.desk_b)

        # WHAT CHANGED: `spine.pages` acked_at/acked_by set; page gone from Dispatch
        # and manual-required on BOTH desks; `page.acknowledged` sealed in Ledger.
        [(acked_at_db, acked_by_db)] = self._q(
            "SELECT acked_at, acked_by FROM spine.pages "
            "WHERE tenant_id = %s AND page_id = %s",
            T1,
            page_hn,
        )
        self.assertIsNotNone(acked_at_db)
        self.assertEqual(acked_by_db, DESK_A)

        man_after = self._as_operator(DESK_A, "GET", "/api/console/pages/manual-required").json()
        self.assertNotIn(page_hn, [p["page_id"] for p in man_after["pages"]])

        # Retrying ack from Desk A or Desk B both return 409.
        retry_a = self._as_operator(
            DESK_A, "POST", f"/api/console/pages/{page_hn}/acknowledge", json_body={}
        )
        self.assertEqual(retry_a.status_code, 409, retry_a.text)
        self.assertIn("already acknowledged", retry_a.text)
        retry_b = self._as_operator(
            DESK_B, "POST", f"/api/console/pages/{page_hn}/acknowledge", json_body={}
        )
        self.assertEqual(retry_b.status_code, 409, retry_b.text)

        for label, snap in (("Desk A", snap_a_post), ("Desk B", snap_b_post)):
            self.assertEqual(
                [r for r in snap["pageRows"] if r["ackBtnId"] == ack_btn_id],
                [],
                f"{label}: acknowledged page must disappear after reload",
            )
            self.assertIn("page.acknowledged", snap["ledgerText"])
            self.assertIn(DESK_A, snap["ledgerText"])

        # WHAT STAYED COMPLETELY UNTOUCHED (3-way distinction):
        # (a) Accepting the task: `spine.last_inch_holders.acked_at`/`acked_by` STILL NULL.
        [(h_holder, h_acked_at, h_acked_by, h_ended_at)] = self._q(
            "SELECT holder_ref, acked_at, acked_by, ended_at "
            "FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s",
            T1,
            task_hn,
        )
        self.assertEqual((h_holder, h_acked_at, h_acked_by, h_ended_at), (DESK_A, None, None, None))
        # Structural proof against live repo source: zero writer exists in `packages/spine/`
        # for `last_inch_holders.acked_at` / `acked_by` or `ended_reason` in (`taken_over`, `duty_moved`).
        owed_src = (REPO / "packages" / "spine" / "notify" / "owed.py").read_text(encoding="utf-8")
        self.assertNotIn("SET acked_at", owed_src)
        self.assertNotIn("taken_over", owed_src)
        self.assertNotIn("duty_moved", owed_src)

        # (b) Reaching the person: `spine.delivery_projections` unchanged, `claims_read=False`.
        deliv_after = self._q(
            "SELECT delivery_id::text, channel, state, detail "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s ORDER BY channel, delivery_id",
            T1,
            notice_hn,
        )
        self.assertEqual(deliv_after, deliv_before)
        notices_after = self._as_operator(
            DESK_A, "GET", f"/api/console/cards/{card_hn}/notices"
        ).json()
        self.assertEqual(notices_after["notices"][0]["deliveries"], notices_before["notices"][0]["deliveries"])
        for rung in notices_after["notices"][0]["deliveries"]:
            self.assertFalse(rung["claims_read"])

        # (c) Closing the follow-up: `restore_reach_tasks.resolved_at` STILL NULL,
        # follow-up STILL open on BOTH Dispatch and Escalations on BOTH desks,
        # and ordinary duty STILL untouched!
        [(res_hn_after,)] = self._q(
            "SELECT resolved_at FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            T1,
            task_hn,
        )
        [(res_ord_after,)] = self._q(
            "SELECT resolved_at FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            T1,
            task_ord,
        )
        self.assertIsNone(res_hn_after)
        self.assertIsNone(res_ord_after)
        for label, snap in (("Desk A", snap_a_post), ("Desk B", snap_b_post)):
            self.assertEqual(len([r for r in snap["followUpRows"] if task_hn in r["meta"]]), 1, label)
            self.assertEqual(len([r for r in snap["followUpRows"] if task_ord in r["meta"]]), 1, label)
            self.assertEqual(len([r for r in snap["escRows"] if r["who"] == member_hn and r["high"]]), 1, label)
            self.assertEqual(len([r for r in snap["escRows"] if r["who"] == member_ord and not r["high"]]), 1, label)

        print(
            json.dumps(
                {
                    "test": "test_1",
                    "tab_steps_to_ack_page": tab_steps,
                    "page_hn": page_hn,
                    "task_hn": task_hn,
                    "task_ord": task_ord,
                    "primary_sms_count": len(primary_sms_reqs),
                    "backup_sms_count": len(backup_sms_reqs),
                    "last_inch_holder_after_page_escalation_and_ack": {
                        "holder_ref": h_holder,
                        "acked_at": h_acked_at,
                        "acked_by": h_acked_by,
                        "ended_at": h_ended_at,
                    },
                }
            ),
            flush=True,
        )

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 2: Post-expiry carrier result via signed loopback
    # `POST /webhooks/email/events` (`Delivery` and delayed `Bounce`) +
    # fresh-read accountability on BOTH desks.
    # ═══════════════════════════════════════════════════════════════════════
    def test_2_post_expiry_email_webhooks_and_two_desk_fresh_read_accountability(
        self,
    ) -> None:
        conn = self._app_conn()
        ender_conn = self._app_conn()
        self.sms_server.clear_received()
        self.email_server.clear_received()

        hall_exp = self._new_hall("T2 Post-Expiry Hall")
        # Sorted so `t2-a-hn` sends email BEFORE `t2-b-ord`; mid-flight hook on
        # `t2-b-ord`'s email promotes `t2-a-hn` to pre-expiry `gateway_accepted`
        # via signed `Delivery` webhook, then expires the notice mid-dispatch!
        member_hn = "t2-a-hn"
        member_ord = "t2-b-ord"
        email_hn = "t2-a-hn@example.edu"
        email_ord = "t2-b-ord@example.edu"

        self._seed_member(
            hall_exp,
            member_hn,
            sms=PHONE_T2_HN,
            email=email_hn,
            declared_high_need=True,
        )
        self._seed_member(
            hall_exp,
            member_ord,
            sms=PHONE_T2_ORD,
            email=email_ord,
            declared_high_need=False,
        )

        card_exp, notice_exp = self._new_card_and_approved_notice(
            hall_exp, urgency="urgent", reason="Fictional urgent notice T2 expiry"
        )

        mid_flight_state: dict[str, object] = {}

        def _expire_while_ord_email_in_flight(_endpoint: str, _client_ref: str) -> None:
            # 1. Promote `member_hn` email (`dispatched` -> `gateway_accepted`) PRE-EXPIRY
            #    using a real signed loopback POST /webhooks/email/events `Delivery`.
            [(hn_ref, hn_deliv_id)] = self._q(
                "SELECT receipt_ref, delivery_id::text FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
                "AND channel = 'email'",
                T1,
                notice_exp,
                member_hn,
            )
            self.assertIsNotNone(hn_ref)
            pre_dlr = self._signed_email_webhook(hn_ref, "Delivery", signed=True)
            self.assertEqual(pre_dlr.status_code, 200, pre_dlr.text)
            [(hn_state_now,)] = self._q(
                "SELECT state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND delivery_id = %s",
                T1,
                hn_deliv_id,
            )
            self.assertEqual(hn_state_now, "gateway_accepted")
            mid_flight_state["hn_email_ref"] = hn_ref
            mid_flight_state["hn_email_delivery_id"] = hn_deliv_id

            # 2. Expire `notice_exp` while `member_ord`'s email send is still in flight.
            self._q(
                "UPDATE spine.notices SET expiry = clock_timestamp() "
                "WHERE tenant_id = %s AND notice_id = %s",
                T1,
                notice_exp,
            )
            ended = worker._expire(ender_conn, tenant_id=T1)
            self.assertEqual(ended.get("dispatch_expired"), 1, ended)

        self.sms_server.set_fates(
            {
                PHONE_T2_HN: "accept",
                PHONE_T2_ORD: "accept",
                PAGER_PRIMARY: "accept",
                PAGER_BACKUP: "accept",
            }
        )
        self.email_server.set_fates(
            {
                email_hn: "accept",
                email_ord: _expire_while_ord_email_in_flight,
            }
        )

        # Beat 1: `notice_exp` ends `dispatch_expired` with ONLY `member_hn`'s email
        # in `reached_at_end`. Therefore immediately post-expiry:
        #   - `member_hn` (high-need, pre-expiry gateway_accepted) -> 0 task, 0 page!
        #   - `member_ord` (ordinary control, in-flight at expiry) -> 1 ordinary task, 0 page!
        b1 = self._beat(conn)
        self.assertEqual(b1["page"]["high_need_pages"], 0, b1["page"])

        [(n_state,)] = self._q(
            "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
            T1,
            notice_exp,
        )
        self.assertEqual(n_state, "dispatch_expired")

        [(exp_seal,)] = self._q(
            "SELECT payload FROM spine.events WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'notice.expired' AND payload->>'notice_id' = %s",
            T1,
            card_exp,
            notice_exp,
        )
        self.assertEqual(exp_seal["to_state"], "dispatch_expired")
        self.assertEqual(exp_seal["reached_at_end"], [mid_flight_state["hn_email_delivery_id"]])

        self.assertEqual(
            self._q(
                "SELECT task_id FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
                T1,
                notice_exp,
                member_hn,
            ),
            [],
            "Pre-expiry gateway_accepted high-need person must have 0 task before Bounce",
        )
        [(task_exp_ord, ord_reason_0, ord_hn_0)] = self._q(
            "SELECT task_id::text, reason, high_need FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            T1,
            notice_exp,
            member_ord,
        )
        self.assertEqual((ord_reason_0, ord_hn_0), ("dispatch_expired", False))

        # Retrieve `member_ord`'s email provider_ref (landed at `dispatched` post-expiry).
        [(ord_email_ref, ord_email_state_0)] = self._q(
            "SELECT receipt_ref, state FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
            "AND channel = 'email'",
            T1,
            notice_exp,
            member_ord,
        )
        self.assertIsNotNone(ord_email_ref)
        self.assertEqual(ord_email_state_0, "dispatched")

        # Fail-closed signature check on `POST /webhooks/email/events` -> 403.
        unsigned_resp = self._signed_email_webhook(ord_email_ref, "Delivery", signed=False)
        self.assertEqual(unsigned_resp.status_code, 403, unsigned_resp.text)
        self.assertEqual(unsigned_resp.json(), {"detail": "Invalid webhook signature."})

        # ── Post-expiry Webhook 1: signed `Delivery` for ordinary control `member_ord` ──
        post_dlv = self._signed_email_webhook(ord_email_ref, "Delivery", signed=True)
        self.assertEqual(post_dlv.status_code, 200, post_dlv.text)
        [(ord_email_state_1,)] = self._q(
            "SELECT state FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
            "AND channel = 'email'",
            T1,
            notice_exp,
            member_ord,
        )
        self.assertEqual(ord_email_state_1, "gateway_accepted")
        # `_REACH_PROVEN` records `member_ord` as reached ONLY after expiry!
        self.assertEqual(
            restore_reach.reached_only_after_end(conn, tenant_id=T1, notice_id=notice_exp),
            {member_ord},
        )

        # ── Post-expiry Webhook 2: signed delayed `Bounce` for pre-expiry
        # `gateway_accepted` high-need `member_hn` ──
        hn_email_ref = str(mid_flight_state["hn_email_ref"])
        post_bounce = self._signed_email_webhook(hn_email_ref, "Bounce", signed=True)
        self.assertEqual(post_bounce.status_code, 200, post_bounce.text)
        [(hn_email_state_1, hn_email_detail_1)] = self._q(
            "SELECT state, detail FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
            "AND channel = 'email'",
            T1,
            notice_exp,
            member_hn,
        )
        self.assertEqual((hn_email_state_1, hn_email_detail_1), ("failed", "dlr:failed"))

        # Run real worker beat after post-expiry webhooks:
        # PROVE: A NEW `high_need=True` task AND a NEW `restore_reach_high_need` page
        # FIRE POST-EXPIRY for `member_hn`, while `member_ord` stays open with 0 page!
        b2 = self._beat(conn)
        self.assertEqual(b2["last_inch"]["opened"], 1, b2["last_inch"])
        self.assertEqual(b2["page"]["high_need_pages"], 1, b2["page"])
        self.assertEqual(b2["page_delivery"]["sent"], 1, b2["page_delivery"])
        self.assertEqual(b2["page_delivery"]["accepted"], 1, b2["page_delivery"])

        [(task_exp_hn, hn_reason_1, hn_flag_1, hn_res_1)] = self._q(
            "SELECT task_id::text, reason, high_need, resolved_at "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            T1,
            notice_exp,
            member_hn,
        )
        # KEY FINDING: Even though `member_hn` was pre-expiry `gateway_accepted` and
        # demoted by a delayed email `Bounce`, `restore_reach.py:1609-1610` stamps
        # `reason = 'dispatch_expired'` (identical to `member_ord` who was never reached
        # before expiry and later got a post-expiry `Delivery`)!
        self.assertEqual((hn_reason_1, hn_flag_1, hn_res_1), ("dispatch_expired", True, None))

        [(page_exp_hn, p_kind, p_contact, p_acked)] = self._q(
            "SELECT page_id::text, subject_kind, contact_ref, acked_at "
            "FROM spine.pages WHERE tenant_id = %s AND subject_id = %s",
            T1,
            task_exp_hn,
        )
        self.assertEqual((p_kind, p_contact, p_acked), ("restore_reach_high_need", DESK_A, None))
        [(ord_exp_pages,)] = self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND subject_id = %s",
            T1,
            task_exp_ord,
        )
        self.assertEqual(ord_exp_pages, 0)

        # ── Reload BOTH desks fresh in Chrome 159 on `/console?card={card_exp}` ──
        self.desk_a.reload_card_console(card_exp)
        self.desk_b.reload_card_console(card_exp)
        snap_a = self._dom_snapshot(self.desk_a)
        snap_b = self._dom_snapshot(self.desk_b)

        # Inspect API contracts directly alongside DOM on both desks.
        esc_api = self._as_operator(DESK_A, "GET", "/api/console/escalations").json()["escalations"]
        disp_api = self._as_operator(DESK_A, "GET", "/api/console/dispatch").json()
        not_api = self._as_operator(DESK_A, "GET", f"/api/console/cards/{card_exp}/notices").json()

        [api_e_hn] = [e for e in esc_api if e["task_id"] == task_exp_hn]
        [api_e_ord] = [e for e in esc_api if e["task_id"] == task_exp_ord]
        self.assertEqual(api_e_hn["held_by"], DESK_A)
        self.assertEqual(api_e_hn["holder_basis"], "on_call_contact")
        self.assertTrue(api_e_hn["high_need"])
        self.assertIsNotNone(api_e_hn["ack_due"])
        self.assertEqual(api_e_hn["reason"], "dispatch_expired")
        self.assertEqual(api_e_ord["reason"], "dispatch_expired")
        self.assertEqual(api_e_ord["held_by"], DESK_A)
        self.assertFalse(api_e_ord["high_need"])

        # Prove missing channel / pre-vs-post-expiry timing fields on BOTH APIs:
        for forbidden_key in ("channel", "bounced_at", "post_expiry", "reached_only_after_end", "page_id"):
            self.assertNotIn(forbidden_key, api_e_hn)
        [api_fu_hn] = [f for f in disp_api["follow_ups"] if f["task_id"] == task_exp_hn]
        for missing_on_dispatch in ("high_need", "holder_basis", "reason", "channel", "page_id"):
            self.assertNotIn(missing_on_dispatch, api_fu_hn)

        # CaseRoom aggregate rungs show post-expiry email `gateway_accepted` (1),
        # post-expiry bounced email `failed` (1), `sms / dispatched` (1, for `member_hn`),
        # and `sms / endpoint_suppressed` (1, `member_ord`'s queued SMS withdrawn when
        # `notice_exp` expired mid-dispatch) — all `claims_read=False`, with ZERO
        # pre-vs-post-expiry split or per-person link.
        rungs = {
            (d["channel"], d["state"]): (d["count"], d["honesty"], d["claims_read"], d["why"])
            for d in not_api["notices"][0]["deliveries"]
        }
        self.assertEqual(rungs[("sms", "dispatched")], (1, "presumed", False, None))
        self.assertEqual(
            rungs[("sms", "endpoint_suppressed")],
            (1, "did_not_go", False, "notice_dispatch_expired"),
        )
        self.assertEqual(rungs[("email", "gateway_accepted")], (1, "presumed", False, None))
        self.assertEqual(rungs[("email", "failed")], (1, "did_not_go", False, None))

        # Verify fresh-read two-desk DOM accountability on Desk A & Desk B.
        for label, snap, is_desk_a in (("Desk A", snap_a, True), ("Desk B", snap_b, False)):
            [row_hn] = [r for r in snap["escRows"] if r["who"] == member_hn]
            [row_ord] = [r for r in snap["escRows"] if r["who"] == member_ord]
            self.assertTrue(row_hn["high"], label)
            self.assertFalse(row_ord["high"], label)
            # BOTH rows render the EXACT SAME reason sentence, hiding that `member_hn`
            # suffered a delayed post-expiry email Bounce while `member_ord` received a
            # post-expiry email Delivery!
            self.assertEqual(row_hn["why"], row_ord["why"], label)
            self.assertIn("The notice expired before dispatch finished.", row_hn["why"])
            self.assertIn(DESK_A, row_hn["holder"])
            self.assertIn("on_call_contact", row_hn["holder"])
            self.assertIn("ack ", row_hn["holder"])
            if is_desk_a:
                self.assertIn("follow-up held by you", row_hn["holder"])
            else:
                self.assertNotIn("held by you", row_hn["holder"])

            # Dispatch shows the newly fired unanswered page on BOTH desks (and Desk B
            # even sees the active Hold button despite being unaddressed -> 403!).
            [p_row] = [r for r in snap["pageRows"] if r["ackBtnId"] == f"ack-page-{page_exp_hn}"]
            self.assertEqual(p_row["who"], "restore_reach_high_need")
            self.assertEqual(p_row["kicker"], "unanswered")
            self.assertIn(f"primary try 1 → {DESK_A}", " ".join(p_row["metas"]))

            # Dispatch follow-up rows hide `high_need`, `basis`, `reason`, and `ack_due`.
            [fu_hn] = [r for r in snap["followUpRows"] if task_exp_hn in r["meta"]]
            self.assertFalse(fu_hn["high"])
            self.assertNotIn("on_call_contact", fu_hn["meta"])
            self.assertNotIn("ack ", fu_hn["meta"])
            self.assertNotIn("dispatch_expired", fu_hn["meta"])

            # CaseRoom shows `dispatch_expired` raw (lexicon `null`) and aggregate rungs.
            self.assertIn("dispatch_expired", snap["caseroomText"].lower())
            self.assertIn("gateway_accepted", snap["caseroomText"].lower())

        # Desk B trying to acknowledge the newly fired post-expiry page (not yet escalated
        # to backup) receives 403 despite Dispatch.tsx rendering the button!
        desk_b_refused = self._as_operator(
            DESK_B, "POST", f"/api/console/pages/{page_exp_hn}/acknowledge", json_body={}
        )
        self.assertEqual(desk_b_refused.status_code, 403, desk_b_refused.text)

        print(
            json.dumps(
                {
                    "test": "test_2",
                    "notice_exp": notice_exp,
                    "post_expiry_new_high_need_task": task_exp_hn,
                    "post_expiry_new_high_need_page": page_exp_hn,
                    "high_need_reason": api_e_hn["reason"],
                    "ordinary_reason": api_e_ord["reason"],
                    "caseroom_rungs": {f"{k[0]}:{k[1]}": v for k, v in rungs.items()},
                    "desk_b_ack_unaddressed_status": desk_b_refused.status_code,
                }
            ),
            flush=True,
        )

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 3: Ordinary keyboard hold-to-close + privacy & authority limits.
    # ═══════════════════════════════════════════════════════════════════════
    def test_3_keyboard_hold_to_close_and_privacy_authority_limits(self) -> None:
        conn = self._app_conn()
        self.sms_server.clear_received()
        self.email_server.clear_received()

        hall_hn = self._new_hall("T3 Close High-Need Hall")
        hall_ord = self._new_hall("T3 Close Ordinary Control Hall")
        member_hn = "t3-hn-close-resident"
        member_ord = "t3-ord-control-resident"
        email_hn = "t3-hn@example.edu"
        email_ord = "t3-ord@example.edu"

        self._seed_member(
            hall_hn,
            member_hn,
            sms=PHONE_T3_HN,
            email=email_hn,
            declared_high_need=True,
        )
        self._seed_member(
            hall_ord,
            member_ord,
            sms=PHONE_T3_ORD,
            email=email_ord,
            declared_high_need=False,
        )
        self.sms_server.set_fates(
            {
                PHONE_T3_HN: "refuse",
                PHONE_T3_ORD: "refuse",
                PAGER_PRIMARY: "accept",
                PAGER_BACKUP: "accept",
            }
        )
        self.email_server.set_fates(
            {
                email_hn: "accept",
                email_ord: "refuse",
            }
        )

        card_hn, notice_hn = self._new_card_and_approved_notice(
            hall_hn, urgency="urgent", reason="Fictional urgent notice T3 close"
        )
        card_ord, notice_ord = self._new_card_and_approved_notice(
            hall_ord, urgency="urgent", reason="Fictional ordinary notice T3 control"
        )

        self._beat(conn)

        [(task_hn,)] = self._q(
            "SELECT task_id::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            T1,
            notice_hn,
            member_hn,
        )
        [(task_ord,)] = self._q(
            "SELECT task_id::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            T1,
            notice_ord,
            member_ord,
        )
        [(page_hn,)] = self._q(
            "SELECT page_id::text FROM spine.pages "
            "WHERE tenant_id = %s AND subject_id = %s",
            T1,
            task_hn,
        )

        notices_before = self._as_operator(
            DESK_A, "GET", f"/api/console/cards/{card_hn}/notices"
        ).json()
        deliv_before = self._q(
            "SELECT delivery_id::text, channel, state, detail "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s ORDER BY channel, delivery_id",
            T1,
            notice_hn,
        )

        # ── Execute real keyboard hold-to-close on Desk A (`r-okafor`) ──
        self.desk_a.reload_card_console(card_hn)
        walk_id = f"walk-{task_hn}"
        close_id = f"close-{task_hn}"
        close_reason = "Spoke directly with fictional resident at front reception."

        self.desk_a.reset_focus_to_document_start()
        tab_steps_walk, walk_focus = self.desk_a.tab_to_id(walk_id, max_tabs=180)
        self.assertEqual(walk_focus["id"], walk_id)
        self.desk_a.insert_text(close_reason)

        # Tab from reason input to #close-{task_hn}
        self.desk_a.press_tab(shift=False)
        close_focus = self.desk_a.active_element_info()
        self.assertEqual(close_focus["id"], close_id)

        # Enter opens inline confirmstep without closing; Escape returns focus.
        self.desk_a.press_enter()
        self.desk_a.wait_for(
            f"Boolean(document.getElementById('{close_id}-confirm'))",
            timeout=5.0,
            desc="Escalations confirmstep on Enter",
        )
        self.assertEqual(
            self._q(
                "SELECT resolved_at FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                T1,
                task_hn,
            ),
            [(None,)],
        )
        self.desk_a.press_escape()
        self.desk_a.wait_for(
            f"!document.getElementById('{close_id}-confirm')",
            timeout=5.0,
            desc="Escalations confirmstep closed on Escape",
        )
        self.assertEqual(self.desk_a.active_element_info()["id"], close_id)

        # Early Space release (250ms < 900ms) commits NOTHING.
        self.desk_a.hold_space(250)
        time.sleep(0.15)
        self.assertEqual(
            self._q(
                "SELECT resolved_at FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                T1,
                task_hn,
            ),
            [(None,)],
        )

        # Full Space hold (1150ms > 900ms) commits real POST /escalations/{task_id}/resolve!
        self.desk_a.hold_space(1150)
        self.desk_a.wait_for(
            f"!document.getElementById({json.dumps(close_id)})",
            timeout=15.0,
            desc="closed follow-up disappearing from Escalations",
        )

        # Fold `restore_reach.resolved` into `spine.events` and verify re-sweep does NOT reopen.
        self._beat(conn)

        # ── Reload BOTH desks fresh in Chrome 159 and verify DB + API + UI ──
        self.desk_a.reload_card_console(card_hn)
        self.desk_b.reload_card_console(card_hn)
        snap_a = self._dom_snapshot(self.desk_a)
        snap_b = self._dom_snapshot(self.desk_b)

        [(res_at, res_by, res_reason)] = self._q(
            "SELECT resolved_at, resolved_by, resolved_reason "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            T1,
            task_hn,
        )
        self.assertIsNotNone(res_at)
        self.assertEqual(res_by, DESK_A)
        self.assertEqual(res_reason, close_reason)

        # Ordinary control duty untouched!
        [(ord_res_at, ord_res_by, ord_res_reason)] = self._q(
            "SELECT resolved_at, resolved_by, resolved_reason "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            T1,
            task_ord,
        )
        self.assertEqual((ord_res_at, ord_res_by, ord_res_reason), (None, None, None))

        # CaseRoom totals and `claims_read=False` unchanged!
        deliv_after = self._q(
            "SELECT delivery_id::text, channel, state, detail "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s ORDER BY channel, delivery_id",
            T1,
            notice_hn,
        )
        self.assertEqual(deliv_after, deliv_before)
        notices_after = self._as_operator(
            DESK_A, "GET", f"/api/console/cards/{card_hn}/notices"
        ).json()
        self.assertEqual(
            notices_after["notices"][0]["deliveries"],
            notices_before["notices"][0]["deliveries"],
        )
        for rung in notices_after["notices"][0]["deliveries"]:
            self.assertFalse(rung["claims_read"])

        # Ledger shows `restore_reach.resolved` ("A human says they reached them")
        # AND strips all payload values!
        ledger_resp = self._as_operator(
            DESK_A, "GET", f"/api/console/cards/{card_hn}/ledger"
        )
        self.assertEqual(ledger_resp.status_code, 200, ledger_resp.text)
        ledger_json = ledger_resp.json()
        self.assertEqual(ledger_json["chain"]["breaks"], 0)
        resolved_entries = [
            e for e in ledger_json["entries"] if e["literal"] == "restore_reach.resolved"
        ]
        self.assertEqual(len(resolved_entries), 1)
        self.assertEqual(resolved_entries[0]["actor_type"], "human")
        self.assertEqual(resolved_entries[0]["actor_ref"], DESK_A)
        self.assertIn("payload_keys", resolved_entries[0])
        self.assertNotIn("payload", resolved_entries[0])
        self.assertNotIn(member_hn, ledger_resp.text)
        self.assertNotIn(close_reason, ledger_resp.text)

        # Second resolve attempt returns 409 naming resolver, never resident.
        dup_close = self._as_operator(
            DESK_B,
            "POST",
            f"/api/console/escalations/{task_hn}/resolve",
            json_body={"reason": "Second attempt by colleague"},
        )
        self.assertEqual(dup_close.status_code, 409, dup_close.text)
        self.assertIn(DESK_A, dup_close.text)
        self.assertNotIn(member_hn, dup_close.text)

        for label, snap in (("Desk A", snap_a), ("Desk B", snap_b)):
            self.assertEqual(
                [r for r in snap["escRows"] if r["who"] == member_hn],
                [],
                f"{label}: closed high-need follow-up must vanish from Escalations",
            )
            self.assertEqual(
                [r for r in snap["followUpRows"] if task_hn in r["meta"]],
                [],
                f"{label}: closed high-need follow-up must vanish from Dispatch",
            )
            self.assertEqual(
                len([r for r in snap["escRows"] if r["who"] == member_ord]),
                1,
                f"{label}: ordinary control duty must stay open",
            )
            self.assertIn("A human says they reached them", snap["ledgerText"])
            self.assertNotIn(member_hn, snap["ledgerText"])
            self.assertNotIn(close_reason, snap["ledgerText"])

        # ── Privacy & authority limits ────────────────────────────────────
        protected_routes = (
            ("GET", "/api/console/dispatch", None),
            ("GET", "/api/console/escalations", None),
            ("GET", "/api/console/pages/manual-required", None),
            ("GET", f"/api/console/cards/{card_hn}/notices", None),
            ("GET", f"/api/console/cards/{card_hn}/ledger", None),
            ("POST", f"/api/console/pages/{page_hn}/acknowledge", {}),
            (
                "POST",
                f"/api/console/escalations/{task_ord}/resolve",
                {"reason": "Authority boundary check"},
            ),
        )
        # (1) Unauthenticated -> 401 on every operator route.
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as anon:
            for method, path, body in protected_routes:
                resp = anon.request(method, path, json=body)
                self.assertEqual(
                    resp.status_code,
                    401,
                    f"Unauthenticated {method} {path} returned {resp.status_code}: {resp.text}",
                )

        # (2) `shield-officer` -> 403 on every operator route.
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as shield:
            sl = shield.post(
                "/api/console/session/login",
                json={"handle": SHIELD_SEAT, "password": PW},
            )
            self.assertEqual(sl.status_code, 200, sl.text)
            for method, path, body in protected_routes:
                resp = shield.request(method, path, json=body)
                self.assertEqual(
                    resp.status_code,
                    403,
                    f"shield-officer {method} {path} returned {resp.status_code}: {resp.text}",
                )

        # Confirm refused calls mutated zero DB rows.
        self.assertEqual(
            self._q(
                "SELECT resolved_at FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                T1,
                task_ord,
            ),
            [(None,)],
        )
        self.assertEqual(
            self._q(
                "SELECT acked_at FROM spine.pages "
                "WHERE tenant_id = %s AND page_id = %s",
                T1,
                page_hn,
            ),
            [(None,)],
        )

        # (3) Zero member phone/email/PII leak in operator APIs & Chrome DOM.
        api_texts = [
            self._as_operator(DESK_A, "GET", p).text
            for p in (
                "/api/console/dispatch",
                "/api/console/escalations",
                "/api/console/pages/manual-required",
                f"/api/console/cards/{card_hn}/notices",
                f"/api/console/cards/{card_hn}/ledger",
            )
        ]
        all_operator_surfaces = api_texts + [snap_a["fullText"], snap_b["fullText"]]
        forbidden_pii = (
            *ALL_RESIDENT_PHONES,
            *ALL_PAGER_PHONES,
            email_hn,
            email_ord,
            "t1-hn@example.edu",
            "t1-ord@example.edu",
            "t2-a-hn@example.edu",
            "t2-b-ord@example.edu",
        )
        for surface_idx, blob in enumerate(all_operator_surfaces):
            for secret_pii in forbidden_pii:
                self.assertNotIn(
                    secret_pii,
                    blob,
                    f"PII {secret_pii!r} leaked on operator surface #{surface_idx}",
                )
        # `member_ref` must never leak onto Dispatch, CaseRoom, Ledger, or manual-required.
        non_esc_surfaces = [
            api_texts[0],
            api_texts[2],
            api_texts[3],
            api_texts[4],
            snap_a["dispatchText"],
            snap_a["caseroomText"],
            snap_a["ledgerText"],
            snap_b["dispatchText"],
            snap_b["caseroomText"],
            snap_b["ledgerText"],
        ]
        for blob in non_esc_surfaces:
            for mref in (member_hn, member_ord):
                self.assertNotIn(mref, blob, f"member_ref {mref!r} leaked outside Escalations")

        # (4) Zero rows in `spine.ai_runs`.
        [(ai_runs_cnt,)] = self._q("SELECT count(*) FROM spine.ai_runs")
        self.assertEqual(ai_runs_cnt, 0)

        print(
            json.dumps(
                {
                    "test": "test_3",
                    "tab_steps_to_reason_input": tab_steps_walk,
                    "closed_task": task_hn,
                    "untouched_ordinary_task": task_ord,
                    "unauth_routes_401": len(protected_routes),
                    "shield_routes_403": len(protected_routes),
                    "ai_runs_count": ai_runs_cnt,
                }
            ),
            flush=True,
        )

    # ═══════════════════════════════════════════════════════════════════════
    # TEST 4: Repo WCAG 1.4.12 rehearsal check + live Chrome 159 text-spacing
    # override geometry check at 1280x800 and 320x568.
    # ═══════════════════════════════════════════════════════════════════════
    def test_4_wcag_1_4_12_repo_check_and_live_chrome_text_spacing_geometry(
        self,
    ) -> None:
        # 1. Programmatic check of repo WCAG 1.4.12 coverage on `6dae8986`.
        matrix_path = REPO / "design" / "ACCESSIBILITY_MATRIX.md"
        matrix_text = matrix_path.read_text(encoding="utf-8")
        line_1412 = [
            ln for ln in matrix_text.splitlines() if "1.4.12 Text Spacing" in ln
        ]
        self.assertEqual(len(line_1412), 1)
        self.assertIn("NOT VERIFIED", line_1412[0])
        self.assertIn("None identified for user-applied spacing with layout", line_1412[0])

        # Verify zero existing WCAG 1.4.12 browser text-spacing rehearsals in `web/src/`
        # or other tests under `packages/spine/tests/`.
        this_file = pathlib.Path(__file__).resolve()
        rehearsal_hits: list[str] = []
        for root_dir in (REPO / "web" / "src", REPO / "packages" / "spine" / "tests"):
            for path in sorted(root_dir.rglob("*")):
                if not path.is_file() or path.resolve() == this_file:
                    continue
                if path.suffix not in (".py", ".ts", ".tsx", ".mjs", ".js"):
                    continue
                text = path.read_text(encoding="utf-8", errors="ignore")
                if "1.4.12" in text or (
                    "0.12em" in text and "0.16em" in text
                ):
                    rehearsal_hits.append(str(path.relative_to(REPO)))
        self.assertEqual(
            rehearsal_hits,
            [],
            f"Unexpected existing WCAG 1.4.12 rehearsal found on 6dae8986: {rehearsal_hits}",
        )

        # 2. Ensure live rendered console has an open high-need duty, an open
        #    ordinary duty, AND an unanswered high-need page on Dispatch & Escalations.
        conn = self._app_conn()
        hall_hn = self._new_hall("T4 Spacing High-Need Hall")
        hall_ord = self._new_hall("T4 Spacing Ordinary Hall")
        member_hn = "t4-hn-spacing-resident"
        member_ord = "t4-ord-spacing-resident"
        email_hn = "t4-hn@example.edu"
        email_ord = "t4-ord@example.edu"

        self._seed_member(
            hall_hn, member_hn, sms=PHONE_T4_HN, email=email_hn, declared_high_need=True
        )
        self._seed_member(
            hall_ord, member_ord, sms=PHONE_T4_ORD, email=email_ord, declared_high_need=False
        )
        self.sms_server.set_fates(
            {
                PHONE_T4_HN: "refuse",
                PHONE_T4_ORD: "refuse",
                PAGER_PRIMARY: "accept",
                PAGER_BACKUP: "accept",
            }
        )
        self.email_server.set_fates({email_hn: "accept", email_ord: "refuse"})

        card_hn, notice_hn = self._new_card_and_approved_notice(
            hall_hn, urgency="urgent", reason="Fictional urgent notice T4 spacing"
        )
        _, notice_ord = self._new_card_and_approved_notice(
            hall_ord, urgency="urgent", reason="Fictional ordinary notice T4 spacing"
        )
        self._beat(conn)

        [(task_hn,)] = self._q(
            "SELECT task_id::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            T1,
            notice_hn,
            member_hn,
        )
        [(page_hn,)] = self._q(
            "SELECT page_id::text FROM spine.pages "
            "WHERE tenant_id = %s AND subject_id = %s",
            T1,
            task_hn,
        )
        [(task_ord,)] = self._q(
            "SELECT task_id::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s",
            T1,
            notice_ord,
            member_ord,
        )
        self.assertIsNotNone(task_ord)

        # 3. Run real Chrome 159 geometry measurement at 1280x800 and 320x568 with
        #    the exact non-mutating WCAG 1.4.12 runtime CSS override injected.
        spacing_css = (
            "* { line-height: 1.5 !important; letter-spacing: 0.12em !important; "
            "word-spacing: 0.16em !important; } "
            "p { margin-bottom: 2em !important; }"
        )

        measure_js = r"""(() => {
          const surface = document.querySelector('.console .surface');
          const surfRect = surface ? surface.getBoundingClientRect() : null;
          const docOverflowPx = Math.max(
            0,
            Math.round(document.documentElement.scrollWidth - document.documentElement.clientWidth)
          );
          const surfaceOverflowPx = surface
            ? Math.max(0, Math.round(surface.scrollWidth - surface.clientWidth))
            : 0;

          function auditSection(selector) {
            const sec = document.querySelector(selector);
            if (!sec) return { present: false };
            const secRect = sec.getBoundingClientRect();
            const secOverflowPx = Math.max(0, Math.round(sec.scrollWidth - sec.clientWidth));

            // Check text/element clipping against both self overflow-hidden and
            // `.console .surface` (`overflow: hidden` in console-shell.css:67).
            const clipped = [];
            for (const el of sec.querySelectorAll('*')) {
              const cs = window.getComputedStyle(el);
              if (cs.display === 'none' || cs.visibility === 'hidden') continue;
              const r = el.getBoundingClientRect();
              if (r.width === 0 && r.height === 0) continue;
              const hasText = (el.innerText || '').trim().length > 0;
              if (!hasText) continue;
              const hiddenX = cs.overflowX === 'hidden' || cs.overflowX === 'clip';
              const hiddenY = cs.overflowY === 'hidden' || cs.overflowY === 'clip';
              const selfClipX = hiddenX && (el.scrollWidth - el.clientWidth > 1);
              const selfClipY = hiddenY && (el.scrollHeight - el.clientHeight > 1);
              const surfClipX = surfRect ? (r.right - surfRect.right > 1) : false;
              const vpClipX = r.right - window.innerWidth > 1;
              if (selfClipX || selfClipY || surfClipX || vpClipX) {
                clipped.push({
                  tag: el.tagName,
                  cls: typeof el.className === 'string' ? el.className : '',
                  id: el.id || '',
                  scrollW: Math.round(el.scrollWidth),
                  clientW: Math.round(el.clientWidth),
                  rightOverflowSurfacePx: surfRect ? Math.max(0, Math.round(r.right - surfRect.right)) : 0,
                  rightOverflowVpPx: Math.max(0, Math.round(r.right - window.innerWidth)),
                  selfClipX,
                  selfClipY,
                  textSample: (el.innerText || '').trim().slice(0, 50),
                });
              }
            }

            // Check overlapping visible interactive controls inside section.
            const ctrls = Array.from(
              sec.querySelectorAll('button, input:not([type="hidden"]), select, textarea, a[href]')
            ).filter((el) => {
              const cs = window.getComputedStyle(el);
              const r = el.getBoundingClientRect();
              return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0;
            });
            const overlaps = [];
            for (let i = 0; i < ctrls.length; i++) {
              const ri = ctrls[i].getBoundingClientRect();
              for (let j = i + 1; j < ctrls.length; j++) {
                if (ctrls[i].contains(ctrls[j]) || ctrls[j].contains(ctrls[i])) continue;
                const rj = ctrls[j].getBoundingClientRect();
                const ox = Math.min(ri.right, rj.right) - Math.max(ri.left, rj.left);
                const oy = Math.min(ri.bottom, rj.bottom) - Math.max(ri.top, rj.top);
                if (ox > 1 && oy > 1) {
                  overlaps.push({
                    a: ctrls[i].id || ctrls[i].tagName,
                    b: ctrls[j].id || ctrls[j].tagName,
                    ox: Math.round(ox),
                    oy: Math.round(oy),
                  });
                }
              }
            }

            // Sample computed spacing on first paragraph and first text node container.
            const sampleP = sec.querySelector('p');
            const pCs = sampleP ? window.getComputedStyle(sampleP) : null;
            const sampleEl = sec.querySelector('.escmeta') || sec;
            const elCs = window.getComputedStyle(sampleEl);

            // Identify widest intrinsic leaf/text element driving horizontal expansion.
            let widest = { tag: '', cls: '', id: '', scrollW: 0, rightOverflowSurfacePx: 0, textSample: '' };
            for (const c of clipped) {
              if (c.rightOverflowSurfacePx > widest.rightOverflowSurfacePx ||
                  (c.rightOverflowSurfacePx === widest.rightOverflowSurfacePx && c.scrollW > widest.scrollW)) {
                widest = {
                  tag: c.tag,
                  cls: c.cls,
                  id: c.id,
                  scrollW: c.scrollW,
                  rightOverflowSurfacePx: c.rightOverflowSurfacePx,
                  textSample: c.textSample,
                };
              }
            }
            const leafClipped = clipped.filter(
              (c) => !['DIV', 'SECTION'].includes(c.tag) || ['escwho', 'esckick', 'escwhy', 'escmeta', 'escwhat'].some((k) => c.cls.includes(k))
            );

            return {
              present: true,
              secOverflowPx,
              secRightOverflowVpPx: Math.max(0, Math.round(secRect.right - window.innerWidth)),
              clippedCount: clipped.length,
              leafClippedCount: leafClipped.length,
              widestClipped: widest,
              clippedSample: leafClipped.slice(0, 6),
              controlCount: ctrls.length,
              overlapCount: overlaps.length,
              overlaps: overlaps.slice(0, 6),
              computed: {
                fontSizePx: parseFloat(elCs.fontSize || '0'),
                lineHeightPx: parseFloat(elCs.lineHeight || '0'),
                letterSpacingPx: parseFloat(elCs.letterSpacing || '0'),
                wordSpacingPx: parseFloat(elCs.wordSpacing || '0'),
                pFontSizePx: pCs ? parseFloat(pCs.fontSize || '0') : null,
                pMarginBottomPx: pCs ? parseFloat(pCs.marginBottom || '0') : null,
              },
            };
          }

          return {
            viewport: { width: window.innerWidth, height: window.innerHeight },
            docOverflowPx,
            surfaceOverflowPx,
            escalations: auditSection('section.escalations'),
            dispatch: auditSection('section.dispatch'),
          };
        })()"""

        results: dict[str, dict] = {}
        try:
            for vp_name, vp_w, vp_h in (("1280x800", 1280, 800), ("320x568", 320, 568)):
                self.desk_a.set_viewport(vp_w, vp_h)
                self.desk_a.reload_card_console(card_hn)
                baseline = self.desk_a.eval_js(measure_js)

                # Apply non-mutating runtime WCAG 1.4.12 CSS override.
                self.desk_a.eval_js(
                    f"""(() => {{
                      let st = document.getElementById('wcag-1-4-12-probe');
                      if (!st) {{
                        st = document.createElement('style');
                        st.id = 'wcag-1-4-12-probe';
                        document.head.appendChild(st);
                      }}
                      st.textContent = {json.dumps(spacing_css)};
                      void document.body.offsetHeight;
                      return true;
                    }})()"""
                )
                spaced = self.desk_a.eval_js(measure_js)

                # Non-vacuity: verify the WCAG 1.4.12 CSS override actually took effect!
                for sec_key in ("escalations", "dispatch"):
                    comp = spaced[sec_key]["computed"]
                    self.assertGreaterEqual(
                        comp["lineHeightPx"],
                        comp["fontSizePx"] * 1.45,
                        f"{vp_name} {sec_key}: line-height override did not apply: {comp}",
                    )
                    self.assertGreater(
                        comp["letterSpacingPx"],
                        0.0,
                        f"{vp_name} {sec_key}: letter-spacing override did not apply: {comp}",
                    )
                    self.assertGreater(
                        comp["wordSpacingPx"],
                        0.0,
                        f"{vp_name} {sec_key}: word-spacing override did not apply: {comp}",
                    )
                    if comp["pFontSizePx"] is not None:
                        self.assertGreaterEqual(
                            comp["pMarginBottomPx"],
                            comp["pFontSizePx"] * 1.9,
                            f"{vp_name} {sec_key}: p margin-bottom override did not apply: {comp}",
                        )

                # Keyboard reachability & focus visibility under active 1.4.12 override!
                self.desk_a.reset_focus_to_document_start()
                steps_walk, info_walk = self.desk_a.tab_to_id(f"walk-{task_hn}", max_tabs=200)
                steps_ack, info_ack = self.desk_a.tab_to_id(f"ack-page-{page_hn}", max_tabs=200)
                for ctrl_name, info in (("walk_input", info_walk), ("ack_page_btn", info_ack)):
                    self.assertGreater(info["rect"]["width"], 0, f"{vp_name} {ctrl_name}: {info}")
                    self.assertGreater(info["rect"]["height"], 0, f"{vp_name} {ctrl_name}: {info}")
                    self.assertTrue(
                        info["outlineWidth"] > 0 and info["outlineStyle"] != "none",
                        f"{vp_name} {ctrl_name}: missing visible focus outline under 1.4.12: {info}",
                    )
                    self.assertTrue(
                        info["hitOk"],
                        f"{vp_name} {ctrl_name}: focused control obscured under 1.4.12: {info}",
                    )

                # Zero overlapping interactive controls on either Dispatch or Escalations.
                self.assertEqual(spaced["escalations"]["overlapCount"], 0, spaced["escalations"])
                self.assertEqual(spaced["dispatch"]["overlapCount"], 0, spaced["dispatch"])

                # Pin the measured baseline geometry at both viewports:
                # - 1280x800: clean zero overflow & zero clipping under WCAG 1.4.12 override.
                # - 320x568: `.console .surface { overflow: hidden; }` (console-shell.css:67)
                #   hides horizontal overflow from `documentElement.scrollWidth` (0px) while
                #   silently right-clipping both Escalations & Dispatch cards/text when
                #   unbroken mono tokens + WCAG 1.4.12 spacing widen the `1fr` grid track.
                if vp_name == "1280x800":
                    self.assertEqual(spaced["docOverflowPx"], 0)
                    self.assertEqual(spaced["surfaceOverflowPx"], 0)
                    self.assertEqual(spaced["escalations"]["clippedCount"], 0)
                    self.assertEqual(spaced["dispatch"]["clippedCount"], 0)
                else:
                    self.assertEqual(spaced["docOverflowPx"], 0)
                    self.assertGreater(
                        spaced["surfaceOverflowPx"],
                        baseline["surfaceOverflowPx"],
                        f"320x568 surface overflow did not widen under 1.4.12: {baseline} vs {spaced}",
                    )
                    self.assertGreater(spaced["escalations"]["clippedCount"], 0)
                    self.assertGreater(spaced["dispatch"]["clippedCount"], 0)

                results[vp_name] = {
                    "baseline": baseline,
                    "spaced": spaced,
                    "keyboard_under_spacing": {
                        "tab_steps_to_walk_input": steps_walk,
                        "walk_focus": info_walk,
                        "tab_steps_to_ack_page_from_walk": steps_ack,
                        "ack_focus": info_ack,
                    },
                }
        finally:
            self.desk_a.set_viewport(1280, 800)

        # Confirm zero AI runs across the entire suite.
        [(ai_runs_cnt,)] = self._q("SELECT count(*) FROM spine.ai_runs")
        self.assertEqual(ai_runs_cnt, 0)

        print(
            json.dumps({"test": "test_4", "repo_wcag_1_4_12_rehearsals": 0, "geometry": results}),
            flush=True,
        )


if __name__ == "__main__":
    unittest.main()
