"""Journey B shift-change rehearsal witness on main@6dae89861adb53361c05d7318eadf111f1d7f649:
"can both desks recover the same duty after a change of shift?"

Exercises two isolated real-browser + live-PG18 scenarios against a loopback
`uvicorn` server serving the real FastAPI app and a temporary Vite SPA build,
with closed local fake SMS and email HTTP wires on `127.0.0.1` and two isolated
headless Chrome 159 CDP browser contexts (`--host-resolver-rules=MAP * ~NOTFOUND,
EXCLUDE 127.0.0.1`).

Strict negative boundaries upheld throughout both scenarios:
  1. Zero closes or acknowledgements: zero `POST /api/console/escalations/{id}/resolve`,
     zero `POST /api/console/pages/{id}/acknowledge`, zero `last_inch_holders.acked_at`
     writes (`restore_reach_tasks.resolved_at IS NULL` and `last_inch_holders.acked_at
     IS NULL` throughout).
  2. Zero access-boundary or shield-officer probes: authorized operators only; when
     normal service behavior returns HTTP 401 / signs out deactivated `ASSIGNEE_A` on
     normal return, the exact step/URL/status/UI message is recorded and that path
     stops cleanly without reactivating `ASSIGNEE_A`.
  3. Strictly ONE single open ordinary `dispatch_expired` follow-up obligation per
     scenario (`COUNT(*) == 1` in `spine.restore_reach_tasks`).
  4. Assignment is never treated as acknowledgement or contact (`acked_at IS NULL`,
     `resolved_at IS NULL`, `delivery_projections` unchanged, `claims_read=False`).
  5. Zero external traffic, zero real dialing/delivery, zero AI calls (`0` rows in
     `spine.ai_runs`), zero mocks, zero tautologies, and disconnected synthetic
     fictional data only (`@example.edu` + dialable NANP 555-01xx numbers).
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import http.client
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
import pathlib
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from urllib.parse import parse_qsl, urlsplit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous, SendRefused  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.notify.twilio_shape import (  # noqa: E402
    TwilioShapedSms,
    is_dialable_fictional_number,
)
from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
T = db_util.TENANT
NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"
SEAT_PASSWORD = "shift-rehearsal-sandbox-pass"
APP_LOGIN = "jb_shift_reh_app_role"
APP_PASSWORD = "jb-shift-reh-fictional-pass"

#: Routed graph duty seat (migration 0032), not a sign-in-capable console seat.
DUTY = "seat-access-coordinator"
REASON = "dispatch_expired"

#: Disconnected fictional operator seats for this rehearsal only.
APPROVER = "shift-reh-approver"
DISPATCHER = "shift-reh-dispatcher"
ASSIGNEE_A = "shift-reh-desk-a"
ASSIGNEE_B = "shift-reh-desk-b"
ONCALL_PRIMARY = "shift-reh-oncall-p"
ONCALL_BACKUP = "shift-reh-oncall-b"

#: Dialable fictional NANP 555-01xx numbers (area code 206, verified below).
FAKE_SMS_SENDER = "+12065550130"
PHONE_S1_REACHED = "+12065550131"
PHONE_S1_UNREACHED = "+12065550132"
PHONE_S2_REACHED = "+12065550133"
PHONE_S2_UNREACHED = "+12065550134"
PAGER_PRIMARY = "+12065550135"
PAGER_BACKUP = "+12065550136"

EMAIL_S1_UNREACHED = "shift-s1-unreached@example.edu"
EMAIL_S2_UNREACHED = "shift-s2-unreached@example.edu"

ALL_REHEARSAL_PHONES = (
    FAKE_SMS_SENDER,
    PHONE_S1_REACHED,
    PHONE_S1_UNREACHED,
    PHONE_S2_REACHED,
    PHONE_S2_UNREACHED,
    PAGER_PRIMARY,
    PAGER_BACKUP,
)

FAKE_SMS_ACCOUNT = "shift-rehearsal-sms-acct"
FAKE_SMS_SECRET = "shift-rehearsal-sms-placeholder"

_UVICORN_BOOT = (
    "import os, pathlib, socket, uvicorn; "
    "from packages.spine.api import app as app_mod; "
    "app_mod.mount_console(app_mod.app, pathlib.Path(os.environ['REHEARSAL_SPA_DIST'])); "
    "sock = socket.fromfd(int(os.environ['REHEARSAL_LISTEN_FD']), "
    "socket.AF_INET, socket.SOCK_STREAM); "
    "cfg = uvicorn.Config(app_mod.app, access_log=False, log_level='warning'); "
    "uvicorn.Server(cfg).run(sockets=[sock])"
)


def _daytime(_moment):
    """Hold campus quiet-hours window in business hours without reading wall clock."""
    return "business_hours"


def _at(value):
    return datetime.fromisoformat(value) if isinstance(value, str) else value


def _find_chrome() -> str:
    candidates = [
        os.environ.get("CHROME_BIN"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for candidate in candidates:
        if candidate and pathlib.Path(candidate).is_file():
            return candidate
    raise RuntimeError("Headless Chrome binary not found for CDP rehearsal")


def _find_node_modules() -> pathlib.Path:
    candidates = [
        os.environ.get("LIBRATION_WEB_NODE_MODULES"),
        str(REPO / "web" / "node_modules"),
        "/tmp/ux-review-ws/repo/web/node_modules",
    ]
    for candidate in candidates:
        if candidate:
            path = pathlib.Path(candidate)
            if (path / ".bin" / "vite").exists():
                return path
    raise RuntimeError("Frontend node_modules with vite binary not found")


def _build_temp_spa() -> pathlib.Path:
    """Build the worktree's Vite SPA into an external temp directory without
    modifying any file under `web/`."""
    node_modules = _find_node_modules()
    tmp_root = pathlib.Path(tempfile.mkdtemp(prefix="libration-spa-jb-shift-"))
    stage = tmp_root / "stage"
    dist = tmp_root / "dist"
    try:
        stage.mkdir()
        web_dir = REPO / "web"
        for name in ("index.html", "package.json", "tsconfig.json", "vite.config.ts"):
            shutil.copy2(web_dir / name, stage / name)
        shutil.copytree(web_dir / "src", stage / "src")
        os.symlink(node_modules, stage / "node_modules")
        built = subprocess.run(
            [str(node_modules / ".bin" / "vite"), "build", "--outDir", str(dist)],
            cwd=stage,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if built.returncode != 0:
            raise RuntimeError(
                f"Vite build failed (exit {built.returncode}): "
                f"{built.stderr or built.stdout}"
            )
        if not (dist / "index.html").is_file():
            raise RuntimeError("Vite build produced no index.html")
        return tmp_root
    except BaseException:
        shutil.rmtree(tmp_root, ignore_errors=True)
        raise


class _LoopbackSmsHttpServer:
    """Closed local Twilio-shaped HTTP server on 127.0.0.1 with an optional
    per-recipient in-flight hook for mid-dispatch expiry."""

    def __init__(self, account: str, secret: str, sender: str):
        self.account = account
        self.secret = secret
        self.sender = sender
        self._lock = threading.Lock()
        self.requests: list[dict] = []
        self._hooks: dict[str, object] = {}
        parent = self
        expected_path = f"/2010-04-01/Accounts/{account}/Messages.json"
        expected_auth = "Basic " + base64.b64encode(
            f"{account}:{secret}".encode("ascii")
        ).decode("ascii")

        class _Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, _fmt, *_args):
                return

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(length)
                auth_ok = self.headers.get("Authorization") == expected_auth
                path_ok = self.path == expected_path
                params = dict(parse_qsl(raw.decode("utf-8"), keep_blank_values=True))
                to_num = params.get("To", "")
                from_num = params.get("From", "")
                body_text = params.get("Body", "")
                if not (auth_ok and path_ok and from_num == parent.sender):
                    payload = json.dumps({
                        "code": 20003 if not auth_ok else 20404,
                        "message": "refused by loopback fake SMS wire",
                        "status": 401 if not auth_ok else 400,
                    }).encode("utf-8")
                    self.send_response(401 if not auth_ok else 400)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.wfile.write(payload)
                    return

                with parent._lock:
                    hook = parent._hooks.get(to_num)
                if callable(hook):
                    hook()

                sid = "SM" + secrets.token_hex(16)
                with parent._lock:
                    parent.requests.append({
                        "path": self.path,
                        "to": to_num,
                        "from": from_num,
                        "body_len": len(body_text),
                        "sid": sid,
                    })
                payload = json.dumps({
                    "sid": sid,
                    "status": "queued",
                    "to": to_num,
                    "from": from_num,
                    "body": body_text,
                    "error_code": None,
                    "error_message": None,
                }).encode("utf-8")
                self.send_response(201)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(payload)

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self._server.server_address[1]
        self._thread = threading.Thread(
            target=self._server.serve_forever, daemon=True
        )
        self._thread.start()

    def reset(self, hooks: dict | None = None) -> None:
        with self._lock:
            self.requests.clear()
            self._hooks = dict(hooks or {})

    def set_hooks(self, hooks: dict | None = None) -> None:
        with self._lock:
            self._hooks = dict(hooks or {})

    def snapshot(self) -> list[dict]:
        with self._lock:
            return list(self.requests)

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)


class _LoopbackEmailHttpServer:
    """Closed local email HTTP wire on 127.0.0.1 (synthetic @example.edu only)."""

    def __init__(self):
        self._lock = threading.Lock()
        self.requests: list[dict] = []
        parent = self

        class _Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, _fmt, *_args):
                return

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(length)
                data = json.loads(raw.decode("utf-8"))
                endpoint = str(data.get("endpoint", ""))
                if not endpoint.endswith("@example.edu"):
                    payload = json.dumps({"error": "non-example.edu refused"}).encode()
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(payload)))
                    self.send_header("Connection", "close")
                    self.end_headers()
                    self.wfile.write(payload)
                    return
                msg_id = "SES-" + secrets.token_hex(12)
                with parent._lock:
                    parent.requests.append({
                        "path": self.path,
                        "endpoint": endpoint,
                        "subject": data.get("subject", ""),
                        "client_ref": data.get("client_ref", ""),
                        "message_id": msg_id,
                    })
                payload = json.dumps({"message_id": msg_id}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(payload)

        self._server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self._server.server_address[1]
        self._thread = threading.Thread(
            target=self._server.serve_forever, daemon=True
        )
        self._thread.start()

    def reset(self) -> None:
        with self._lock:
            self.requests.clear()

    def snapshot(self) -> list[dict]:
        with self._lock:
            return list(self.requests)

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5)


class _LoopbackHttpEmailAdapter:
    """Real loopback HTTP EmailAdapter (`wire='fake'`, `fictional_only=True`)."""

    wire = "fake"
    fictional_only = True

    def __init__(self, port: int):
        self._port = port

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        if not endpoint.endswith("@example.edu"):
            raise SendRefused("loopback email wire admits @example.edu only")
        conn = http.client.HTTPConnection("127.0.0.1", self._port, timeout=10)
        try:
            payload = json.dumps({
                "endpoint": endpoint,
                "subject": subject,
                "body": body,
                "client_ref": str(client_ref),
            }).encode("utf-8")
            conn.request(
                "POST",
                "/v2/email/outbound-emails",
                body=payload,
                headers={"Content-Type": "application/json", "Connection": "close"},
            )
            resp = conn.getresponse()
            raw = resp.read()
        except OSError as exc:
            raise SendAmbiguous(f"loopback email transport failed: {exc}") from None
        finally:
            conn.close()
        if resp.status != 200:
            raise SendRefused(f"loopback email wire refused ({resp.status})")
        return json.loads(raw.decode("utf-8"))["message_id"]

    def lookup(self, *, client_ref: str):
        return None


class _CdpBrowser:
    """Stdlib-only Chrome 159 CDP browser client with isolated BrowserContexts
    and per-session Network traffic capture."""

    def __init__(self, chrome_bin: str):
        self._tmp = pathlib.Path(tempfile.mkdtemp(prefix="libration-cdp-jb-shift-"))
        profile = self._tmp / "profile"
        env = {
            "PATH": os.environ["PATH"],
            "HOME": str(self._tmp),
            "TMPDIR": str(self._tmp),
            "MAC_CHROMIUM_TMPDIR": str(self._tmp),
        }
        self._proc = subprocess.Popen(
            [
                chrome_bin,
                "--headless",
                "--disable-gpu",
                "--no-first-run",
                "--disable-background-networking",
                "--disable-component-update",
                "--disable-sync",
                "--disable-background-timer-throttling",
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                "--remote-debugging-port=0",
                f"--user-data-dir={profile}",
                "about:blank",
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            env=env,
        )
        port_file = profile / "DevToolsActivePort"
        deadline = time.monotonic() + 20
        while time.monotonic() < deadline and not port_file.exists():
            if self._proc.poll() is not None:
                err = self._proc.stderr.read().decode(errors="replace")
                raise RuntimeError(f"Chrome exited early ({self._proc.returncode}): {err}")
            time.sleep(0.05)
        if not port_file.exists():
            self.close()
            raise RuntimeError("Chrome never wrote DevToolsActivePort")
        lines = port_file.read_text(encoding="utf-8").strip().splitlines()
        self._port = int(lines[0])
        self._ws_path = lines[1]
        self._sock, self._buf = self._ws_handshake(self._port, self._ws_path)
        self._seq = 0
        self._events_by_session: dict[str, list[dict]] = {}
        self._requests_by_session: dict[str, dict[str, dict]] = {}
        self._request_order_by_session: dict[str, list[str]] = {}
        self._contexts: list[str] = []

    @staticmethod
    def _ws_handshake(port: int, path: str) -> tuple[socket.socket, bytes]:
        sock = socket.create_connection(("127.0.0.1", port), timeout=15)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        sock.sendall(req.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(4096)
            if not chunk:
                raise RuntimeError("CDP WebSocket handshake closed")
            buf += chunk
        head, _, rest = buf.partition(b"\r\n\r\n")
        if b"101" not in head.split(b"\r\n", 1)[0]:
            raise RuntimeError(f"CDP WebSocket handshake failed: {head!r}")
        return sock, rest

    def _ws_send(self, payload: bytes, opcode: int = 0x1) -> None:
        mask = os.urandom(4)
        header = bytearray([0x80 | opcode])
        n = len(payload)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

    def _need(self, count: int) -> bytes:
        while len(self._buf) < count:
            chunk = self._sock.recv(65536)
            if not chunk:
                raise EOFError("CDP WebSocket closed")
            self._buf += chunk
        out = self._buf[:count]
        self._buf = self._buf[count:]
        return out

    def _ws_recv_text(self) -> str:
        chunks: list[bytes] = []
        while True:
            b1, b2 = self._need(2)
            fin = bool(b1 & 0x80)
            opcode = b1 & 0x0F
            masked = bool(b2 & 0x80)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._need(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._need(8))[0]
            mask = self._need(4) if masked else None
            data = self._need(length)
            if mask is not None:
                data = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
            if opcode == 0x9:  # ping -> pong
                self._ws_send(data, opcode=0xA)
                continue
            if opcode == 0xA:  # pong
                continue
            if opcode == 0x8:  # close
                raise EOFError("CDP WebSocket received close frame")
            if opcode in (0x1, 0x0):
                chunks.append(data)
                if fin:
                    return b"".join(chunks).decode("utf-8")

    def _record_event(self, msg: dict) -> None:
        sid = msg.get("sessionId")
        if not sid:
            return
        self._events_by_session.setdefault(sid, []).append(msg)
        method = msg.get("method")
        params = msg.get("params") or {}
        reqs = self._requests_by_session.setdefault(sid, {})
        order = self._request_order_by_session.setdefault(sid, [])
        if method == "Network.requestWillBeSent":
            req_id = params.get("requestId")
            req = params.get("request") or {}
            if req_id:
                if req_id not in reqs:
                    order.append(req_id)
                    reqs[req_id] = {
                        "request_id": req_id,
                        "url": req.get("url", ""),
                        "method": req.get("method", ""),
                        "status": None,
                        "headers": {},
                        "raw_headers": {},
                        "finished": False,
                        "failed": False,
                        "error_text": None,
                    }
                else:
                    reqs[req_id]["url"] = req.get("url", reqs[req_id]["url"])
                    reqs[req_id]["method"] = req.get("method", reqs[req_id]["method"])
        elif method == "Network.responseReceived":
            req_id = params.get("requestId")
            resp = params.get("response") or {}
            if req_id:
                entry = reqs.setdefault(req_id, {
                    "request_id": req_id,
                    "url": resp.get("url", ""),
                    "method": "",
                    "status": None,
                    "headers": {},
                    "raw_headers": {},
                    "finished": False,
                    "failed": False,
                    "error_text": None,
                })
                if req_id not in order:
                    order.append(req_id)
                raw_hdrs = dict(resp.get("headers") or {})
                entry["url"] = resp.get("url", entry["url"])
                entry["status"] = resp.get("status")
                entry["raw_headers"] = raw_hdrs
                entry["headers"] = {k.lower(): v for k, v in raw_hdrs.items()}
        elif method == "Network.loadingFinished":
            req_id = params.get("requestId")
            if req_id and req_id in reqs:
                reqs[req_id]["finished"] = True
        elif method == "Network.loadingFailed":
            req_id = params.get("requestId")
            if req_id and req_id in reqs:
                reqs[req_id]["failed"] = True
                reqs[req_id]["error_text"] = params.get("errorText")

    def call(self, method: str, params: dict | None = None,
             session_id: str | None = None, timeout: float = 15.0) -> dict:
        self._seq += 1
        cid = self._seq
        msg: dict = {"id": cid, "method": method}
        if params:
            msg["params"] = params
        if session_id:
            msg["sessionId"] = session_id
        self._ws_send(json.dumps(msg).encode("utf-8"))
        self._sock.settimeout(timeout)
        while True:
            raw = self._ws_recv_text()
            parsed = json.loads(raw)
            if parsed.get("id") == cid:
                if "error" in parsed:
                    raise RuntimeError(f"CDP {method} failed: {parsed['error']}")
                return parsed.get("result") or {}
            self._record_event(parsed)

    def pump(self, seconds: float) -> None:
        """Drain CDP events for `seconds` wall time without polling the app."""
        deadline = time.monotonic() + seconds
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            self._sock.settimeout(min(0.1, remaining))
            try:
                raw = self._ws_recv_text()
            except socket.timeout:
                continue
            self._record_event(json.loads(raw))
        self._sock.settimeout(15.0)

    def open_isolated_desk(self) -> "_DeskPage":
        ctx = self.call("Target.createBrowserContext")["browserContextId"]
        self._contexts.append(ctx)
        target_id = self.call(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": ctx, "newWindow": True},
        )["targetId"]
        session_id = self.call(
            "Target.attachToTarget",
            {"targetId": target_id, "flatten": True},
        )["sessionId"]
        self.call("Page.enable", session_id=session_id)
        self.call("Runtime.enable", session_id=session_id)
        self.call("Network.enable", session_id=session_id)
        window_id = self.call(
            "Browser.getWindowForTarget", {"targetId": target_id}
        )["windowId"]
        return _DeskPage(self, ctx, target_id, session_id, window_id)

    def requests_for(self, session_id: str) -> list[dict]:
        reqs = self._requests_by_session.get(session_id, {})
        order = self._request_order_by_session.get(session_id, [])
        return [dict(reqs[rid]) for rid in order]

    def get_response_body(self, session_id: str, request_id: str) -> str:
        res = self.call(
            "Network.getResponseBody",
            {"requestId": request_id},
            session_id=session_id,
        )
        body = res.get("body", "")
        if res.get("base64Encoded"):
            return base64.b64decode(body).decode("utf-8", errors="replace")
        return body

    def dispose_context(self, context_id: str) -> None:
        if context_id in self._contexts:
            self._contexts.remove(context_id)
            try:
                self.call("Target.disposeBrowserContext", {"browserContextId": context_id})
            except Exception:  # noqa: BLE001 — cleanup best effort
                pass

    def close(self) -> None:
        for ctx in list(self._contexts):
            self.dispose_context(ctx)
        try:
            self.call("Browser.close", timeout=3.0)
        except Exception:  # noqa: BLE001
            pass
        try:
            self._sock.close()
        except Exception:  # noqa: BLE001
            pass
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5)
        if self._proc.stderr is not None:
            self._proc.stderr.close()
        shutil.rmtree(self._tmp, ignore_errors=True)


class _DeskPage:
    """One isolated Chrome 159 operator desk tab in its own BrowserContext/window."""

    def __init__(self, browser: _CdpBrowser, context_id: str, target_id: str,
                 session_id: str, window_id: int):
        self.browser = browser
        self.context_id = context_id
        self.target_id = target_id
        self.session_id = session_id
        self.window_id = window_id

    def eval(self, expression: str):
        res = self.browser.call(
            "Runtime.evaluate",
            {"expression": expression, "returnByValue": True, "awaitPromise": True},
            session_id=self.session_id,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"Page JS exception: {res['exceptionDetails']}")
        return (res.get("result") or {}).get("value")

    def navigate(self, url: str) -> None:
        self.browser.call("Page.navigate", {"url": url}, session_id=self.session_id)

    def reload(self) -> None:
        self.browser.call("Page.reload", session_id=self.session_id)

    def wait_for(self, predicate_js: str, *, timeout: float = 15.0,
                 desc: str = "condition") -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.eval(predicate_js):
                return
            self.browser.pump(0.05)
        raise AssertionError(
            f"Timed out waiting for {desc}; body={self.eval('document.body.innerText')!r}"
        )

    def sign_in(self, handle: str, password: str) -> None:
        self.wait_for(
            "Boolean(document.querySelector('#op-handle') && "
            "document.querySelector('#op-password'))",
            desc="sign-in form",
        )
        for selector, value in (("#op-handle", handle), ("#op-password", password)):
            self.eval(
                f"(() => {{ const el = document.querySelector({selector!r}); "
                "el.focus(); el.select(); return true; })()"
            )
            self.browser.call(
                "Input.insertText", {"text": value}, session_id=self.session_id
            )
        self.eval(
            "(() => { const btn = document.querySelector('section.signin button[type=\"submit\"]'); "
            "btn.click(); return true; })()"
        )

    def trigger_visibility_hidden_then_visible(self) -> list[list]:
        """Drive a real native Chrome window minimize -> restore transition and
        return the observed `visibilitychange` transitions."""
        self.eval(
            "(() => { window.__rehearsalVis = []; "
            "if (!window.__rehearsalVisHooked) { "
            "window.__rehearsalVisHooked = true; "
            "document.addEventListener('visibilitychange', () => "
            "window.__rehearsalVis.push([document.visibilityState, document.hidden])); "
            "} return document.visibilityState; })()"
        )
        self.browser.call(
            "Browser.setWindowBounds",
            {"windowId": self.window_id, "bounds": {"windowState": "minimized"}},
        )
        self.wait_for(
            "document.visibilityState === 'hidden'",
            timeout=5.0,
            desc="visibilityState hidden after minimize",
        )
        self.browser.call(
            "Browser.setWindowBounds",
            {"windowId": self.window_id, "bounds": {"windowState": "normal"}},
        )
        self.wait_for(
            "document.visibilityState === 'visible'",
            timeout=5.0,
            desc="visibilityState visible after restore",
        )
        return self.eval("window.__rehearsalVis")

    def requests(self) -> list[dict]:
        return self.browser.requests_for(self.session_id)

    def api_requests(self, path_prefix: str = "/api/console/") -> list[dict]:
        out = []
        for req in self.requests():
            parsed = urlsplit(req["url"])
            if parsed.path.startswith(path_prefix):
                out.append({
                    **req,
                    "path": parsed.path,
                })
        return out

    def response_json(self, request_entry: dict) -> dict:
        raw = self.browser.get_response_body(
            self.session_id, request_entry["request_id"]
        )
        return json.loads(raw)

    def capture_console_dom(self) -> dict:
        """Capture exact rendered DOM text and structural cues for Masthead,
        Escalations, Dispatch, Rail, Sign-In, refresh controls, and staleness cues."""
        return self.eval(r"""(() => {
          const text = (el) => el ? el.textContent.replace(/\s+/g, ' ').trim() : null;
          const escSec = document.querySelector('section.escalations');
          const dispSec = document.querySelector('section.dispatch');
          const signinSec = document.querySelector('section.signin');
          const mast = document.querySelector('header.mast');
          const rail = document.querySelector('aside.rail');
          const escRows = escSec ? Array.from(escSec.querySelectorAll('.esc')).map((row) => ({
            text: text(row),
            rendered_text: row.innerText.trim(),
            kicker: text(row.querySelector('.esckick')),
            who: text(row.querySelector('.escwho')),
            who_id: row.querySelector('.escwho')?.id || null,
            why: text(row.querySelector('.escwhy')),
            metas: Array.from(row.querySelectorAll('.escmeta')).map((m) => ({
              cls: m.className,
              id: m.id || null,
              text: text(m),
            })),
            holder_line: text(row.querySelector('.escholder')),
            buttons: Array.from(row.querySelectorAll('button')).map((b) => text(b)),
          })) : [];
          const dispCards = dispSec ? Array.from(dispSec.querySelectorAll('.card.esccard')).map((card) => ({
            heading: text(card.querySelector('.escwhat')),
            rows: Array.from(card.querySelectorAll('.esc')).map((row) => ({
              text: text(row),
              rendered_text: row.innerText.trim(),
              kicker: text(row.querySelector('.esckick')),
              who: text(row.querySelector('.escwho')),
              metas: Array.from(row.querySelectorAll('.escmeta')).map((m) => text(m)),
              buttons: Array.from(row.querySelectorAll('button')).map((b) => text(b)),
            })),
          })) : [];
          const buttonLabelsIn = (root) => root
            ? Array.from(root.querySelectorAll('button')).map((b) => text(b))
            : [];
          const refreshMatcher = /\b(refresh|reload|re-?read|sync|stale|outdated|fetched|as of|updated at)\b/i;
          const findCues = (root) => {
            if (!root) return [];
            const found = [];
            for (const btn of root.querySelectorAll('button')) {
              const t = text(btn) || '';
              if (refreshMatcher.test(t)) found.push('button:' + t);
            }
            const raw = root.innerText || '';
            for (const line of raw.split('\n').map((s) => s.trim()).filter(Boolean)) {
              if (refreshMatcher.test(line)) found.push('text:' + line);
            }
            return found;
          };
          const allRefreshButtons = Array.from(document.querySelectorAll('main.console button'))
            .filter((b) => /\b(refresh|reload)\b/i.test(text(b) || ''))
            .map((b) => ({
              label: text(b),
              section: b.closest('section, aside, header')?.className || 'unknown',
            }));
          return {
            visibilityState: document.visibilityState,
            masthead_meta: text(mast?.querySelector('.meta')),
            masthead_meta_rendered: mast?.querySelector('.meta')?.innerText.trim() || null,
            rail_text: text(rail),
            escalations_present: Boolean(escSec),
            escalations_count_banner: text(escSec?.querySelector('.escwhat')),
            escalations_refused: text(escSec?.querySelector('.escrefused')),
            escalations_text: text(escSec),
            escalations_rows: escRows,
            escalations_buttons: buttonLabelsIn(escSec),
            escalations_refresh_or_staleness_cues: findCues(escSec),
            dispatch_present: Boolean(dispSec),
            dispatch_refused: text(dispSec?.querySelector('.escrefused')),
            dispatch_text: text(dispSec),
            dispatch_cards: dispCards,
            dispatch_buttons: buttonLabelsIn(dispSec),
            dispatch_refresh_or_staleness_cues: findCues(dispSec),
            masthead_refresh_or_staleness_cues: findCues(mast),
            all_console_refresh_buttons: allRefreshButtons,
            signin_present: Boolean(signinSec),
            signin_heading: text(signinSec?.querySelector('h3')),
            signin_alerts: signinSec
              ? Array.from(signinSec.querySelectorAll('[role="alert"]')).map((n) => text(n))
              : [],
            signin_statuses: signinSec
              ? Array.from(signinSec.querySelectorAll('[role="status"]')).map((n) => text(n))
              : [],
          };
        })()""")


class JourneyBShiftChangeRehearsalTest(unittest.TestCase):
    """Two-desk shift-change rehearsal on Journey B's single open ordinary
    `dispatch_expired` follow-up obligation."""

    @classmethod
    def setUpClass(cls):
        for phone in ALL_REHEARSAL_PHONES:
            if not is_dialable_fictional_number(phone):
                raise AssertionError(f"Non-dialable fictional test phone: {phone}")

        cls._saved_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T
        os.environ["SPINE_SESSION_SECRET"] = "journey-b-shift-change-rehearsal-secret"
        cls.addClassCleanup(cls._restore_env)

        cls.spa_tmp = _build_temp_spa()
        cls.addClassCleanup(shutil.rmtree, cls.spa_tmp, True)

        cls.sms_server = _LoopbackSmsHttpServer(
            FAKE_SMS_ACCOUNT, FAKE_SMS_SECRET, FAKE_SMS_SENDER
        )
        cls.addClassCleanup(cls.sms_server.close)
        cls.email_server = _LoopbackEmailHttpServer()
        cls.addClassCleanup(cls.email_server.close)

        cls.artifacts = pathlib.Path(
            tempfile.mkdtemp(prefix="libration-uvicorn-jb-shift-")
        )
        cls.addClassCleanup(shutil.rmtree, cls.artifacts, True)

        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(128)
        cls.port = listener.getsockname()[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        uvicorn_env = {
            "PATH": os.environ["PATH"],
            "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONUNBUFFERED": "1",
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": T,
            "SPINE_SESSION_SECRET": os.environ["SPINE_SESSION_SECRET"],
            "REHEARSAL_SPA_DIST": str(cls.spa_tmp / "dist"),
            "REHEARSAL_LISTEN_FD": str(listener.fileno()),
        }
        out_f = (cls.artifacts / "uvicorn.stdout").open("wb")
        err_f = (cls.artifacts / "uvicorn.stderr").open("wb")
        try:
            cls.uvicorn_proc = subprocess.Popen(
                [sys.executable, "-c", _UVICORN_BOOT],
                cwd=REPO,
                env=uvicorn_env,
                stdin=subprocess.DEVNULL,
                stdout=out_f,
                stderr=err_f,
                pass_fds=(listener.fileno(),),
            )
        finally:
            out_f.close()
            err_f.close()
            listener.close()
        cls.addClassCleanup(cls._stop_uvicorn)

        probe = httpx.Client(base_url=cls.base_url, timeout=10, trust_env=False)
        try:
            deadline = time.monotonic() + 30
            while True:
                if cls.uvicorn_proc.poll() is not None:
                    raise RuntimeError(
                        "uvicorn exited early: " + cls._uvicorn_logs()
                    )
                try:
                    r = probe.get("/healthz")
                    if r.status_code == 200 and r.json() == {"status": "up"}:
                        break
                except (httpx.TransportError, ValueError):
                    pass
                if time.monotonic() > deadline:
                    raise RuntimeError(
                        "uvicorn never became ready: " + cls._uvicorn_logs()
                    )
                time.sleep(0.05)
            spa_check = probe.get("/console")
            if spa_check.status_code != 200 or "<!doctype html>" not in spa_check.text.lower():
                raise RuntimeError(
                    f"SPA /console failed to serve: {spa_check.status_code}"
                )
        finally:
            probe.close()

        cls.chrome = _CdpBrowser(_find_chrome())
        cls.addClassCleanup(cls.chrome.close)
        cls.addClassCleanup(db_util.remove_container)

    @classmethod
    def _restore_env(cls) -> None:
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @classmethod
    def _uvicorn_logs(cls) -> str:
        parts = []
        for suffix in ("stdout", "stderr"):
            p = cls.artifacts / f"uvicorn.{suffix}"
            if p.exists():
                parts.append(p.read_text(errors="replace"))
        return "\n".join(parts)

    @classmethod
    def _stop_uvicorn(cls) -> None:
        if cls.uvicorn_proc.poll() is None:
            cls.uvicorn_proc.terminate()
            try:
                cls.uvicorn_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                cls.uvicorn_proc.kill()
                cls.uvicorn_proc.wait(timeout=10)

    def setUp(self) -> None:
        db_util.start_db()
        self.addCleanup(db_util.stop_db)
        self.conn = psycopg.connect(
            db_util.DSN, autocommit=True, application_name="jb-shift-reh-owner"
        )
        self.addCleanup(self.conn.close)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT release_id, ontology_release FROM graph.releases "
                "WHERE tenant_id = %s "
                "ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
                (T,),
            )
            self.release, self.ontology = cur.fetchone()
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, T),
            )
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        self.addCleanup(self._drop_app_login)

        for handle, display in (
            (APPROVER, "Shift Rehearsal Approver"),
            (DISPATCHER, "Shift Rehearsal Dispatcher"),
            (ASSIGNEE_A, "Shift Rehearsal Desk A"),
            (ASSIGNEE_B, "Shift Rehearsal Desk B"),
            (ONCALL_PRIMARY, "Shift Rehearsal On-Call Primary"),
            (ONCALL_BACKUP, "Shift Rehearsal On-Call Backup"),
        ):
            self._q(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, %s, %s, "
                "crypt(%s, gen_salt('bf')))",
                (T, handle, display, SEAT_PASSWORD),
            )
        self._q(
            "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
            "zone, granted_by) VALUES (%s, %s, 'approver', NULL, %s)",
            (T, APPROVER, "rehearsal:journey-b-shift"),
        )
        self.sms_server.reset()
        self.email_server.reset()
        self._http_clients: dict[str, httpx.Client] = {}
        self.addCleanup(self._close_http_clients)

    def _close_http_clients(self) -> None:
        for client in self._http_clients.values():
            client.close()
        self._http_clients.clear()

    def _drop_app_login(self) -> None:
        with psycopg.connect(db_util.DSN, autocommit=True) as c:
            c.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE usename = %s",
                (APP_LOGIN,),
            )
            c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")

    def _q(self, sql: str, args=()):
        with self.conn.cursor() as cur:
            cur.execute(sql, args)
            return cur.fetchall() if cur.description else None

    def _db_now(self) -> datetime:
        return self._q("SELECT now()")[0][0]

    def _app_conn(self, name: str):
        dsn = db_util.DSN.replace("postgres:test@", f"{APP_LOGIN}:{APP_PASSWORD}@")
        conn = psycopg.connect(dsn, autocommit=True, application_name=name)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SET ROLE spine_app")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
            cur.execute(
                "SELECT current_user, "
                "(SELECT rolsuper OR rolbypassrls FROM pg_roles "
                " WHERE rolname = current_user)"
            )
            who, privileged = cur.fetchone()
        self.assertEqual((who, privileged), ("spine_app", False))
        return conn

    def _http_client(self, handle: str) -> httpx.Client:
        if handle not in self._http_clients:
            client = httpx.Client(
                base_url=self.base_url, timeout=15, trust_env=False
            )
            r = client.post(
                "/api/console/session/login",
                json={"handle": handle, "password": SEAT_PASSWORD},
            )
            self.assertEqual(r.status_code, 200, r.text)
            self._http_clients[handle] = client
        return self._http_clients[handle]

    def _sms_adapter(self) -> TwilioShapedSms:
        return TwilioShapedSms(
            port=self.sms_server.port,
            account=FAKE_SMS_ACCOUNT,
            secret=FAKE_SMS_SECRET,
            sender=FAKE_SMS_SENDER,
        )

    def _email_adapter(self) -> _LoopbackHttpEmailAdapter:
        return _LoopbackHttpEmailAdapter(self.email_server.port)

    def _beat(self, app_conn) -> dict:
        out = worker.beat(
            app_conn,
            tenant_id=T,
            adapter=self._sms_adapter(),
            email_adapter=self._email_adapter(),
            window_at=_daytime,
            now=NOW,
            send_clock=self._db_now(),
        )
        for organ in ("lifecycle", "last_inch", "page", "page_delivery"):
            self.assertNotIn(organ, out["errors"], out["errors"])
        return out

    def _leave(self, handle: str) -> None:
        self._q(
            "UPDATE spine.operators SET active = false "
            "WHERE tenant_id = %s AND handle = %s",
            (T, handle),
        )

    def _carrier_delivered(self, notice_id: str, member_ref: str) -> None:
        [(receipt,)] = self._q(
            "SELECT receipt_ref FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s "
            "AND recipient_ref = %s AND channel = 'sms'",
            (T, notice_id, member_ref),
        )
        record_dlr(
            self.conn,
            tenant_id=T,
            provider_ref=receipt,
            status="delivered",
            channel="sms",
        )

    def _holdings(self, task_id: str) -> list[dict]:
        cols = (
            "holding_id",
            "holder_ref",
            "basis",
            "assigned_at",
            "ack_deadline",
            "acked_at",
            "acked_by",
            "ended_at",
            "ended_reason",
            "from_holding",
        )
        return [
            dict(zip(cols, row))
            for row in self._q(
                "SELECT holding_id::text, holder_ref, basis, assigned_at, "
                "ack_deadline, acked_at, acked_by, ended_at, ended_reason, "
                "from_holding::text "
                "FROM spine.last_inch_holders "
                "WHERE tenant_id = %s AND task_id = %s "
                "ORDER BY assigned_at, ended_at NULLS LAST",
                (T, task_id),
            )
        ]

    def _delivery_snapshot(self, notice_id: str) -> list[tuple]:
        return self._q(
            "SELECT delivery_id::text, recipient_ref, channel, state, "
            "receipt_ref, updated_at "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s "
            "ORDER BY recipient_ref, channel, delivery_id",
            (T, notice_id),
        )

    def _assert_negative_boundaries(
        self,
        *,
        task_id: str,
        notice_id: str,
        card_id: str,
        initial_deliveries: list[tuple],
        desks: list[_DeskPage],
    ) -> None:
        # 1. Strictly ONE single open ordinary dispatch_expired follow-up.
        [(task_count,)] = self._q(
            "SELECT count(*) FROM spine.restore_reach_tasks WHERE tenant_id = %s",
            (T,),
        )
        self.assertEqual(task_count, 1)
        [(resolved_at, resolved_by, high_need, reason)] = self._q(
            "SELECT resolved_at, resolved_by, high_need, reason "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            (T, task_id),
        )
        self.assertIsNone(resolved_at)
        self.assertIsNone(resolved_by)
        self.assertFalse(high_need)
        self.assertEqual(reason, REASON)

        # 2. Zero acks on last_inch_holders and zero high-need pages.
        holdings = self._holdings(task_id)
        self.assertGreaterEqual(len(holdings), 1)
        for h in holdings:
            self.assertIsNone(h["acked_at"])
            self.assertIsNone(h["acked_by"])
        [(page_count,)] = self._q(
            "SELECT count(*) FROM spine.pages WHERE tenant_id = %s", (T,)
        )
        self.assertEqual(page_count, 0)

        # 3. Delivery projections untouched and claims_read=False across all rungs.
        self.assertEqual(self._delivery_snapshot(notice_id), initial_deliveries)
        notices_resp = self._http_client(DISPATCHER).get(
            f"/api/console/cards/{card_id}/notices"
        )
        self.assertEqual(notices_resp.status_code, 200, notices_resp.text)
        [notice_view] = [
            n for n in notices_resp.json()["notices"] if n["notice_id"] == notice_id
        ]
        self.assertEqual(notice_view["state"], "dispatch_expired")
        self.assertGreater(len(notice_view["deliveries"]), 0)
        for rung in notice_view["deliveries"]:
            self.assertFalse(rung["claims_read"])
            self.assertNotEqual(rung["honesty"], "confirmed")

        # 4. Zero AI runs and zero forbidden close/ack API calls.
        [(ai_count,)] = self._q(
            "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s", (T,)
        )
        self.assertEqual(ai_count, 0)
        [(forbidden_events,)] = self._q(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND literal IN ('restore_reach.resolved', 'page.acknowledged', "
            "'assign.acknowledged', 'assign.acknowledged_on_behalf')",
            (T,),
        )
        self.assertEqual(forbidden_events, 0)

        # 5. Every Chrome request stayed strictly on 127.0.0.1 and made zero
        # resolve/ack POSTs.
        for desk in desks:
            for req in desk.requests():
                url = req["url"]
                if url.startswith(("http://", "https://")):
                    parsed = urlsplit(url)
                    self.assertEqual(parsed.hostname, "127.0.0.1", url)
                    self.assertNotIn("/resolve", parsed.path)
                    self.assertNotIn("/acknowledge", parsed.path)

    def _seed_single_open_follow_up(
        self,
        *,
        tag: str,
        hall_id: str,
        hall_label: str,
        phone_reached: str,
        phone_unreached: str,
        email_unreached: str,
    ) -> dict:
        """Mirror `test_journey_b_expiry_reach_holder.py:814-857` using real
        loopback HTTP wires + `uvicorn` API to produce strictly ONE open
        ordinary `dispatch_expired` follow-up held by `ASSIGNEE_A`."""
        r_roster = self._http_client(APPROVER).put(
            "/api/console/oncall/roster",
            json={
                "primary_ref": ONCALL_PRIMARY,
                "primary_endpoint": PAGER_PRIMARY,
                "backup_ref": ONCALL_BACKUP,
                "backup_endpoint": PAGER_BACKUP,
            },
        )
        self.assertEqual(r_roster.status_code, 200, r_roster.text)

        self._q(
            "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
            "ontology_release, node_id, node_type, label, epistemic_class, "
            "provenance) VALUES (%s,%s,%s,%s,'space',%s,'asserted_fact',"
            "'{\"source_document\":\"shift-rehearsal-plan.pdf\"}')",
            (T, self.release, self.ontology, hall_id, hall_label),
        )

        reached = f"{tag}-a-reached"
        unreached = f"{tag}-b-dispatched"
        for member_ref, sms, email in (
            (reached, phone_reached, None),
            (unreached, phone_unreached, email_unreached),
        ):
            self._q(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)",
                (
                    T,
                    member_ref,
                    hall_id,
                    NOW - timedelta(days=30),
                    NOW - timedelta(hours=1),
                    NOW,
                ),
            )
            for channel, endpoint in (("sms", sms), ("email", email)):
                if endpoint:
                    self._q(
                        "INSERT INTO spine.member_contacts (tenant_id, "
                        "member_ref, channel, endpoint, source, as_of, "
                        "mirrored_at, opted_out) VALUES (%s,%s,%s,%s,"
                        "'sis.contacts',%s,%s,false)",
                        (
                            T,
                            member_ref,
                            channel,
                            endpoint,
                            NOW - timedelta(hours=1),
                            NOW,
                        ),
                    )

        card_id = self._q(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id::text",
            (T,),
        )[0][0]

        r_assign = self._http_client(DISPATCHER).post(
            f"/api/console/cards/{card_id}/assign",
            json={"assignee_ref": ASSIGNEE_A, "ack_minutes": 30},
        )
        self.assertEqual(r_assign.status_code, 200, r_assign.text)
        assignment_id = r_assign.json()["assignment_id"]

        drafted = assess_and_draft(
            self.conn,
            tenant_id=T,
            card_id=card_id,
            entities=[hall_id],
            owner_ref=DUTY,
            now=NOW,
            urgency="urgent",
        )
        notice_id = str(drafted["notice_id"])
        notices = self._http_client(APPROVER).get(
            f"/api/console/cards/{card_id}/notices"
        ).json()["notices"]
        digest = next(
            n["rendering_hash"] for n in notices if n["notice_id"] == notice_id
        )
        r_approve = self._http_client(APPROVER).post(
            f"/api/console/notices/{notice_id}/approve",
            json={
                "reason": "shift rehearsal outage affects the fictional hall",
                "rendering_hash": digest,
            },
        )
        self.assertEqual(r_approve.status_code, 200, r_approve.text)

        ender_conn = self._app_conn(f"jb-shift-ender-{tag}")
        app_conn = self._app_conn(f"jb-shift-worker-{tag}")

        def expire_mid_flight():
            self._carrier_delivered(notice_id, reached)
            self._q(
                "UPDATE spine.notices SET expiry = clock_timestamp() "
                "WHERE tenant_id = %s AND notice_id = %s",
                (T, notice_id),
            )
            ended = worker._expire(ender_conn, tenant_id=T)
            self.assertEqual(ended.get("dispatch_expired"), 1, ended)

        self.sms_server.set_hooks({phone_unreached: expire_mid_flight})
        self._beat(app_conn)
        self.sms_server.set_hooks({})

        sms_sent = [req["to"] for req in self.sms_server.snapshot()]
        self.assertEqual(set(sms_sent), {phone_reached, phone_unreached})
        for mail_req in self.email_server.snapshot():
            self.assertTrue(mail_req["endpoint"].endswith("@example.edu"))

        esc_body = self._http_client(DISPATCHER).get(
            "/api/console/escalations"
        ).json()
        self.assertEqual(len(esc_body["escalations"]), 1)
        esc = esc_body["escalations"][0]
        self.assertEqual(esc["member_ref"], unreached)
        self.assertEqual(esc["reason"], REASON)
        self.assertFalse(esc["high_need"])
        self.assertEqual(esc["notice_state"], "dispatch_expired")
        self.assertEqual(esc["notice_owner_ref"], DUTY)
        self.assertEqual(esc["held_by"], ASSIGNEE_A)
        self.assertEqual(esc["holder_basis"], "card_assignee")

        disp_body = self._http_client(DISPATCHER).get(
            "/api/console/dispatch"
        ).json()
        self.assertEqual(len(disp_body["follow_ups"]), 1)
        self.assertEqual(len(disp_body["assignments"]), 1)
        self.assertEqual(disp_body["pages"], [])
        fu = disp_body["follow_ups"][0]
        self.assertEqual(fu["task_id"], esc["task_id"])
        self.assertEqual(fu["holding_id"], esc["holding_id"])
        self.assertEqual(fu["held_by"], ASSIGNEE_A)

        return {
            "app_conn": app_conn,
            "card_id": card_id,
            "assignment_id": assignment_id,
            "notice_id": notice_id,
            "task_id": esc["task_id"],
            "reached": reached,
            "unreached": unreached,
            "old_holding": esc["holding_id"],
            "old_due": _at(esc["ack_due"]),
            "initial_deliveries": self._delivery_snapshot(notice_id),
        }

    def _open_signed_in_desk(self, handle: str) -> _DeskPage:
        desk = self.chrome.open_isolated_desk()
        self.addCleanup(self.chrome.dispose_context, desk.context_id)
        desk.navigate(f"{self.base_url}/console")
        desk.wait_for(
            "Boolean(document.querySelector('section.signin'))",
            desc=f"{handle} sign-in page",
        )
        # Verify clean isolated browser context starts signed out.
        self.assertEqual(
            desk.eval("document.querySelector('header.mast .meta')?.textContent.trim()"),
            "no operator signed in",
        )
        desk.sign_in(handle, SEAT_PASSWORD)
        desk.wait_for(
            "Boolean(document.querySelector('section.escalations .esccard') "
            "&& document.querySelector('section.dispatch .esccard'))",
            desc=f"{handle} loaded Dispatch and Escalations",
        )
        # Allow any remaining initial mount fetches to settle.
        desk.browser.pump(0.2)
        return desk

    # ── Scenario 1 ────────────────────────────────────────────────────────
    def test_scenario_1_assignee_a_deactivated_after_shift_change_and_normal_return(
        self,
    ):
        fx = self._seed_single_open_follow_up(
            tag="shift-s1",
            hall_id="space-shift-s1-hall",
            hall_label="Alder Annex Shift Hall",
            phone_reached=PHONE_S1_REACHED,
            phone_unreached=PHONE_S1_UNREACHED,
            email_unreached=EMAIL_S1_UNREACHED,
        )
        task_id = fx["task_id"]
        card_id = fx["card_id"]
        notice_id = fx["notice_id"]
        old_holding = fx["old_holding"]
        old_due = fx["old_due"]

        # 1. Desk 1 (ASSIGNEE_A) signs into isolated Chrome 159 Context 1.
        desk1 = self._open_signed_in_desk(ASSIGNEE_A)
        d1_before = desk1.capture_console_dom()
        self.assertIn("Shift Rehearsal Desk A", d1_before["masthead_meta"])
        self.assertEqual(len(d1_before["escalations_rows"]), 1)
        esc_row_1 = d1_before["escalations_rows"][0]
        self.assertEqual(esc_row_1["kicker"], "unreached")
        self.assertEqual(esc_row_1["who"], fx["unreached"])
        self.assertEqual(esc_row_1["who_id"], f"esc-who-{task_id}")
        self.assertEqual(
            esc_row_1["why"],
            "The notice expired before dispatch finished. The record does not "
            "confirm reach for this person. A human must check the last inch.",
        )
        self.assertIn(f"notice owned by {DUTY} · urgent · waiting ", esc_row_1["metas"][0]["text"])
        self.assertIn(f"follow-up held by you · {ASSIGNEE_A}", esc_row_1["holder_line"])
        self.assertIn("basis card_assignee", esc_row_1["holder_line"])
        self.assertIn("ack due in", esc_row_1["holder_line"])
        self.assertTrue(any("Hold to close the last inch" in b for b in esc_row_1["buttons"]))
        self.assertEqual(d1_before["escalations_refresh_or_staleness_cues"], [])
        self.assertEqual(d1_before["dispatch_refresh_or_staleness_cues"], [])
        self.assertEqual(d1_before["masthead_refresh_or_staleness_cues"], [])
        self.assertFalse(
            any(
                b["section"] in ("escalations", "dispatch", "mast")
                for b in d1_before["all_console_refresh_buttons"]
            )
        )

        disp_fu_card_1 = next(
            c for c in d1_before["dispatch_cards"] if "follow-up" in (c["heading"] or "")
        )
        self.assertEqual(len(disp_fu_card_1["rows"]), 1)
        fu_row_1 = disp_fu_card_1["rows"][0]
        self.assertEqual(fu_row_1["kicker"], "follow-up · held by you")
        self.assertEqual(fu_row_1["who"], card_id)
        self.assertIn(f"notice {notice_id} · task {task_id} → {ASSIGNEE_A}", fu_row_1["metas"][0])
        self.assertIn("closed from the escalations list", fu_row_1["metas"][0])
        self.assertEqual(fu_row_1["buttons"], [])

        # 2. While Desk 1 stays untouched/away: reassign -> _leave(ASSIGNEE_A) -> worker.beat.
        d1_req_count_before_shift = len(desk1.api_requests())
        r_reassign = self._http_client(DISPATCHER).post(
            f"/api/console/assignments/{fx['assignment_id']}/reassign",
            json={
                "assignee_ref": ASSIGNEE_B,
                "ack_minutes": 30,
                "reason": "first assignee went off shift",
            },
        )
        self.assertEqual(r_reassign.status_code, 200, r_reassign.text)
        self._leave(ASSIGNEE_A)
        self._beat(fx["app_conn"])

        old_h, new_h = self._holdings(task_id)
        self.assertEqual(old_h["holding_id"], old_holding)
        self.assertEqual(old_h["holder_ref"], ASSIGNEE_A)
        self.assertEqual(old_h["ended_reason"], "holder_left")
        self.assertIsNotNone(old_h["ended_at"])
        self.assertIsNone(old_h["acked_at"])
        self.assertNotEqual(new_h["holding_id"], old_holding)
        self.assertEqual(new_h["holder_ref"], ASSIGNEE_B)
        self.assertEqual(new_h["basis"], "card_assignee")
        self.assertEqual(new_h["from_holding"], old_holding)
        self.assertLessEqual(new_h["ack_deadline"], old_due)
        self.assertIsNone(new_h["ended_at"])
        self.assertIsNone(new_h["acked_at"])

        # 3. Before Desk 1 refreshes: observe Desk 1 DOM untouched against DB ASSIGNEE_B.
        desk1.browser.pump(0.5)
        self.assertEqual(len(desk1.api_requests()), d1_req_count_before_shift)
        d1_stale = desk1.capture_console_dom()
        self.assertIn(
            f"follow-up held by you · {ASSIGNEE_A}",
            d1_stale["escalations_rows"][0]["holder_line"],
        )
        self.assertNotIn(ASSIGNEE_B, d1_stale["escalations_text"])
        self.assertIn(f"→ {ASSIGNEE_A}", d1_stale["dispatch_text"])
        self.assertNotIn(ASSIGNEE_B, d1_stale["dispatch_text"])
        self.assertEqual(d1_stale["escalations_refresh_or_staleness_cues"], [])
        self.assertEqual(d1_stale["dispatch_refresh_or_staleness_cues"], [])
        self.assertEqual(d1_stale["masthead_refresh_or_staleness_cues"], [])

        # 4. Desk 2 (ASSIGNEE_B) signs into isolated Chrome 159 Context 2.
        desk2 = self._open_signed_in_desk(ASSIGNEE_B)
        self.assertNotEqual(desk1.context_id, desk2.context_id)
        self.assertNotEqual(desk1.window_id, desk2.window_id)
        d2 = desk2.capture_console_dom()
        self.assertIn("Shift Rehearsal Desk B", d2["masthead_meta"])
        self.assertEqual(len(d2["escalations_rows"]), 1)
        d2_esc = d2["escalations_rows"][0]
        self.assertEqual(d2_esc["who"], fx["unreached"])
        self.assertEqual(d2_esc["who_id"], f"esc-who-{task_id}")
        self.assertIn(f"follow-up held by you · {ASSIGNEE_B}", d2_esc["holder_line"])
        self.assertIn("basis card_assignee", d2_esc["holder_line"])
        self.assertIn("ack due in", d2_esc["holder_line"])
        # Stored DB chain metadata absent from rendered Escalations DOM text.
        self.assertNotIn(new_h["holding_id"], d2["escalations_text"])
        self.assertNotIn(old_holding, d2["escalations_text"])
        self.assertNotIn("holder_left", d2["escalations_text"])
        self.assertNotIn(notice_id, d2["escalations_text"])
        self.assertNotIn(task_id, d2["escalations_text"])

        d2_assign_card = next(
            c for c in d2["dispatch_cards"] if "awaiting acknowledgment" in (c["heading"] or "")
        )
        self.assertIn(f"→ {ASSIGNEE_B}", d2_assign_card["rows"][0]["metas"][0])
        d2_fu_card = next(
            c for c in d2["dispatch_cards"] if "follow-up" in (c["heading"] or "")
        )
        d2_fu = d2_fu_card["rows"][0]
        self.assertEqual(d2_fu["kicker"], "follow-up · held by you")
        self.assertEqual(d2_fu["who"], card_id)
        self.assertIn(f"notice {notice_id} · task {task_id} → {ASSIGNEE_B}", d2_fu["metas"][0])
        # FollowUpRow omits ack_due, holder_basis, holding_id, from_holding, ended_reason.
        self.assertNotIn("ack due", d2_fu["text"])
        self.assertNotIn("card_assignee", d2_fu["text"])
        self.assertNotIn(new_h["holding_id"], d2_fu["text"])
        self.assertNotIn(old_holding, d2_fu["text"])
        self.assertNotIn("holder_left", d2_fu["text"])
        self.assertNotIn(fx["unreached"], d2["dispatch_text"])

        # 5. Desk 1 (deactivated ASSIGNEE_A) attempts return via ONLY normal routes.
        # 5a. Confirm zero on-screen refresh button exists on Dispatch or Escalations.
        self.assertEqual(d1_stale["escalations_refresh_or_staleness_cues"], [])
        self.assertEqual(d1_stale["dispatch_refresh_or_staleness_cues"], [])

        # 5b. Normal passive tab return (visibilitychange hidden -> visible)
        # triggers ConsoleShell's whoami recheck -> 401 -> ended sign-in seam.
        before_vis_idx = len(desk1.api_requests())
        vis_log = desk1.trigger_visibility_hidden_then_visible()
        self.assertEqual(vis_log, [["hidden", True], ["visible", False]])
        desk1.wait_for(
            "Boolean(document.querySelector('section.signin')) "
            "&& !document.querySelector('section.escalations') "
            "&& !document.querySelector('section.dispatch')",
            desc="Desk 1 signed out after visibilitychange whoami 401",
        )
        desk1.browser.pump(0.1)
        vis_reqs = desk1.api_requests()[before_vis_idx:]
        vis_summary = [(r["method"], r["path"], r["status"]) for r in vis_reqs]
        self.assertGreaterEqual(len(vis_summary), 1, vis_summary)
        self.assertLessEqual(len(vis_summary), 2, vis_summary)
        self.assertEqual(
            set(vis_summary), {("GET", "/api/console/session/whoami", 401)}
        )
        vis_401_body = desk1.response_json(vis_reqs[0])
        self.assertEqual(
            vis_401_body["detail"],
            "this seat has no witnessed session — an operator must sign in. "
            "This refusal does not say whether a session was absent, expired, "
            "or forged, deliberately.",
        )
        d1_after_vis = desk1.capture_console_dom()
        self.assertEqual(d1_after_vis["masthead_meta"], "no operator signed in")
        self.assertTrue(d1_after_vis["signin_present"])
        self.assertEqual(d1_after_vis["signin_heading"], "Sign in to the console")
        self.assertEqual(d1_after_vis["signin_alerts"], ["no operator signed in"])
        self.assertFalse(d1_after_vis["escalations_present"])
        self.assertFalse(d1_after_vis["dispatch_present"])

        # 5c. Normal Page.reload() on Desk 1 -> GET /api/console/session/whoami 401
        # -> clean sign-in seam without ended alert; zero /dispatch or /escalations fetches.
        before_reload_idx = len(desk1.api_requests())
        desk1.reload()
        desk1.wait_for(
            "Boolean(document.querySelector('section.signin #op-handle'))",
            desc="Desk 1 sign-in seam after Page.reload()",
        )
        desk1.browser.pump(0.1)
        reload_reqs = desk1.api_requests()[before_reload_idx:]
        self.assertEqual(
            [(r["method"], r["path"], r["status"]) for r in reload_reqs],
            [("GET", "/api/console/session/whoami", 401)],
        )
        reload_401_body = desk1.response_json(reload_reqs[0])
        self.assertEqual(reload_401_body["detail"], vis_401_body["detail"])
        d1_after_reload = desk1.capture_console_dom()
        self.assertEqual(d1_after_reload["masthead_meta"], "no operator signed in")
        self.assertEqual(d1_after_reload["signin_alerts"], [])
        self.assertFalse(d1_after_reload["escalations_present"])
        self.assertFalse(d1_after_reload["dispatch_present"])

        # 5d. Attempt the sign-in seam once as ASSIGNEE_A -> POST /api/console/session/login 401
        # -> STOP cleanly (do NOT reactivate ASSIGNEE_A).
        before_login_idx = len(desk1.api_requests())
        desk1.sign_in(ASSIGNEE_A, SEAT_PASSWORD)
        desk1.wait_for(
            "Boolean(document.querySelector('section.signin p[role=\"status\"]'))",
            desc="Desk 1 login 401 refusal status",
        )
        desk1.browser.pump(0.1)
        login_reqs = desk1.api_requests()[before_login_idx:]
        self.assertEqual(
            [(r["method"], r["path"], r["status"]) for r in login_reqs],
            [("POST", "/api/console/session/login", 401)],
        )
        login_401_body = desk1.response_json(login_reqs[0])
        self.assertEqual(
            login_401_body["detail"],
            "sign-in refused — the handle and password did not match an active "
            "seat. This refusal does not say which was wrong, deliberately.",
        )
        d1_after_login = desk1.capture_console_dom()
        self.assertEqual(
            d1_after_login["signin_statuses"],
            ["The handle and password did not match an active seat."],
        )
        [(still_active,)] = self._q(
            "SELECT active FROM spine.operators WHERE tenant_id = %s AND handle = %s",
            (T, ASSIGNEE_A),
        )
        self.assertFalse(still_active)

        self._assert_negative_boundaries(
            task_id=task_id,
            notice_id=notice_id,
            card_id=card_id,
            initial_deliveries=fx["initial_deliveries"],
            desks=[desk1, desk2],
        )

    # ── Scenario 2 ────────────────────────────────────────────────────────
    def test_scenario_2_active_viewer_pre_leave_beat_passive_return_and_two_desk_recovery(
        self,
    ):
        fx = self._seed_single_open_follow_up(
            tag="shift-s2",
            hall_id="space-shift-s2-hall",
            hall_label="Birch Court Shift Hall",
            phone_reached=PHONE_S2_REACHED,
            phone_unreached=PHONE_S2_UNREACHED,
            email_unreached=EMAIL_S2_UNREACHED,
        )
        task_id = fx["task_id"]
        card_id = fx["card_id"]
        notice_id = fx["notice_id"]
        old_holding = fx["old_holding"]
        old_due = fx["old_due"]

        # 1. Active Desk 1 (DISPATCHER) signs into Chrome 159 Context 1.
        desk1 = self._open_signed_in_desk(DISPATCHER)
        d1_initial = desk1.capture_console_dom()
        self.assertIn("Shift Rehearsal Dispatcher", d1_initial["masthead_meta"])
        self.assertIn(
            f"follow-up held by {ASSIGNEE_A} · basis card_assignee",
            d1_initial["escalations_rows"][0]["holder_line"],
        )
        d1_init_fu_card = next(
            c for c in d1_initial["dispatch_cards"] if "follow-up" in (c["heading"] or "")
        )
        self.assertEqual(d1_init_fu_card["rows"][0]["kicker"], "follow-up")
        self.assertIn(f"→ {ASSIGNEE_A}", d1_init_fu_card["rows"][0]["metas"][0])

        # Capture HTTP response headers & request counts on initial load.
        init_reqs = desk1.api_requests()
        disp_init_reqs = [r for r in init_reqs if r["path"] == "/api/console/dispatch"]
        esc_init_reqs = [r for r in init_reqs if r["path"] == "/api/console/escalations"]
        whoami_init_reqs = [r for r in init_reqs if r["path"] == "/api/console/session/whoami"]
        self.assertEqual(len(disp_init_reqs), 1)
        self.assertEqual(len(esc_init_reqs), 1)
        self.assertEqual(disp_init_reqs[0]["status"], 200)
        self.assertEqual(esc_init_reqs[0]["status"], 200)
        for req in (disp_init_reqs[0], esc_init_reqs[0]):
            hdrs = req["headers"]
            self.assertNotIn("etag", hdrs)
            self.assertNotIn("last-modified", hdrs)
            self.assertNotIn("cache-control", hdrs)
            self.assertIn("date", hdrs)
            self.assertEqual(hdrs.get("content-type"), "application/json")
            self.assertEqual(hdrs.get("server"), "uvicorn")
            self.assertIn("content-length", hdrs)

        # Capture API payload keys directly: no fetched_at/as_of/version/etag field.
        disp_init_json = self._http_client(DISPATCHER).get("/api/console/dispatch").json()
        esc_init_json = self._http_client(DISPATCHER).get("/api/console/escalations").json()
        self.assertEqual(set(disp_init_json), {"pages", "assignments", "follow_ups"})
        self.assertEqual(set(esc_init_json), {"escalations"})
        for banned_meta in ("fetched_at", "as_of", "server_time", "version", "etag"):
            self.assertNotIn(banned_meta, disp_init_json)
            self.assertNotIn(banned_meta, esc_init_json)

        # 2. Reassign to ASSIGNEE_B while ASSIGNEE_A is STILL active, then run
        # ONE intermediate worker.beat and verify card_assignments vs last_inch_holders.
        r_reassign = self._http_client(DISPATCHER).post(
            f"/api/console/assignments/{fx['assignment_id']}/reassign",
            json={
                "assignee_ref": ASSIGNEE_B,
                "ack_minutes": 30,
                "reason": "first assignee went off shift",
            },
        )
        self.assertEqual(r_reassign.status_code, 200, r_reassign.text)
        self._beat(fx["app_conn"])

        # Read-only DB & API check while ASSIGNEE_A is STILL active:
        # assignment_states moved to ASSIGNEE_B, but last_inch_holders did NOT move!
        live_assign_rows = self._q(
            "SELECT assignee_ref, state FROM spine.assignment_states "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY assigned_at",
            (T, card_id),
        )
        self.assertEqual(
            live_assign_rows,
            [(ASSIGNEE_A, "reassigned"), (ASSIGNEE_B, "assigned")],
        )
        mid_holdings = self._holdings(task_id)
        self.assertEqual(len(mid_holdings), 1)
        self.assertEqual(mid_holdings[0]["holding_id"], old_holding)
        self.assertEqual(mid_holdings[0]["holder_ref"], ASSIGNEE_A)
        self.assertEqual(mid_holdings[0]["basis"], "card_assignee")
        self.assertIsNone(mid_holdings[0]["ended_at"])
        self.assertIsNone(mid_holdings[0]["acked_at"])

        mid_disp = self._http_client(DISPATCHER).get("/api/console/dispatch").json()
        mid_esc = self._http_client(DISPATCHER).get("/api/console/escalations").json()
        # Active divergence exposed on the very same GET /api/console/dispatch payload:
        self.assertEqual(mid_disp["assignments"][0]["assignee_ref"], ASSIGNEE_B)
        self.assertEqual(mid_disp["follow_ups"][0]["held_by"], ASSIGNEE_A)
        self.assertEqual(mid_esc["escalations"][0]["held_by"], ASSIGNEE_A)
        self.assertEqual(mid_esc["escalations"][0]["holder_basis"], "card_assignee")

        # 3. Now deactivate ASSIGNEE_A and run worker.beat -> held_by transfers to ASSIGNEE_B.
        self._leave(ASSIGNEE_A)
        self._beat(fx["app_conn"])

        old_h, new_h = self._holdings(task_id)
        self.assertEqual(old_h["holding_id"], old_holding)
        self.assertEqual(old_h["holder_ref"], ASSIGNEE_A)
        self.assertEqual(old_h["ended_reason"], "holder_left")
        self.assertIsNotNone(old_h["ended_at"])
        self.assertIsNone(old_h["acked_at"])
        self.assertNotEqual(new_h["holding_id"], old_holding)
        self.assertEqual(new_h["holder_ref"], ASSIGNEE_B)
        self.assertEqual(new_h["basis"], "card_assignee")
        self.assertEqual(new_h["from_holding"], old_holding)
        self.assertLessEqual(new_h["ack_deadline"], old_due)
        self.assertIsNone(new_h["ended_at"])
        self.assertIsNone(new_h["acked_at"])

        # 4. Desk 2 (ASSIGNEE_B) signs into isolated Chrome 159 Context 2.
        desk2 = self._open_signed_in_desk(ASSIGNEE_B)
        d2 = desk2.capture_console_dom()

        # 5. Desk 1 (active DISPATCHER) passive return: real visibilitychange
        # hidden -> visible + 2.0s observation window.
        before_passive_idx = len(desk1.api_requests())
        vis_log = desk1.trigger_visibility_hidden_then_visible()
        self.assertEqual(vis_log, [["hidden", True], ["visible", False]])
        desk1.browser.pump(2.0)
        passive_reqs = desk1.api_requests()[before_passive_idx:]
        passive_summary = [(r["method"], r["path"], r["status"]) for r in passive_reqs]
        # Non-vacuity: ConsoleShell's visibilitychange/focus listener DID fire whoami (200 OK),
        # and ZERO other console API requests fired during passive return or the 2s wait.
        self.assertGreaterEqual(len(passive_summary), 1, passive_summary)
        self.assertEqual(
            set(passive_summary), {("GET", "/api/console/session/whoami", 200)}
        )
        # Zero re-reads of Dispatch, Escalations, or Send-Posture on passive return or during 2s idle.
        passive_paths = [r["path"] for r in passive_reqs]
        self.assertNotIn("/api/console/dispatch", passive_paths)
        self.assertNotIn("/api/console/escalations", passive_paths)
        self.assertNotIn("/api/console/send-posture", passive_paths)

        d1_passive = desk1.capture_console_dom()
        # Desk 1 still displays stale ASSIGNEE_A against DB ASSIGNEE_B and Desk 2 ASSIGNEE_B,
        # with zero indication that its view is older.
        self.assertIn(f"follow-up held by {ASSIGNEE_A}", d1_passive["escalations_rows"][0]["holder_line"])
        self.assertNotIn(ASSIGNEE_B, d1_passive["escalations_text"])
        self.assertIn(f"→ {ASSIGNEE_A}", d1_passive["dispatch_text"])
        self.assertNotIn(ASSIGNEE_B, d1_passive["dispatch_text"])
        self.assertEqual(d1_passive["escalations_refresh_or_staleness_cues"], [])
        self.assertEqual(d1_passive["dispatch_refresh_or_staleness_cues"], [])
        self.assertEqual(d1_passive["masthead_refresh_or_staleness_cues"], [])

        # 6. Desk 1 returns using ONLY normal refresh routes:
        # Confirm zero on-screen refresh button exists on Dispatch or Escalations,
        # then execute normal Page.reload().
        before_reload_idx = len(desk1.api_requests())
        desk1.reload()
        desk1.wait_for(
            "Boolean(document.querySelector('section.escalations .esccard') "
            "&& document.querySelector('section.dispatch .esccard'))",
            desc="Desk 1 reloaded Dispatch and Escalations",
        )
        desk1.browser.pump(0.2)
        reload_reqs = desk1.api_requests()[before_reload_idx:]
        reload_paths = [r["path"] for r in reload_reqs]
        self.assertEqual(reload_paths.count("/api/console/dispatch"), 1)
        self.assertEqual(reload_paths.count("/api/console/escalations"), 1)
        self.assertGreaterEqual(len(whoami_init_reqs), 1)

        d1_after = desk1.capture_console_dom()

        # 7. Side-by-side comparison of Desk 1 (DISPATCHER after reload),
        # Desk 2 (ASSIGNEE_B), and stored DB truth for the same single duty.
        post_disp_api = self._http_client(DISPATCHER).get("/api/console/dispatch").json()
        post_esc_api = self._http_client(DISPATCHER).get("/api/console/escalations").json()
        self.assertEqual(len(post_disp_api["follow_ups"]), 1)
        self.assertEqual(len(post_esc_api["escalations"]), 1)
        api_fu = post_disp_api["follow_ups"][0]
        api_esc = post_esc_api["escalations"][0]
        self.assertEqual(api_fu["task_id"], task_id)
        self.assertEqual(api_esc["task_id"], task_id)
        self.assertEqual(api_fu["holding_id"], new_h["holding_id"])
        self.assertEqual(api_esc["holding_id"], new_h["holding_id"])
        self.assertEqual(api_fu["held_by"], ASSIGNEE_B)
        self.assertEqual(api_esc["held_by"], ASSIGNEE_B)
        self.assertEqual(api_esc["holder_basis"], "card_assignee")
        self.assertEqual(_at(api_fu["ack_due"]), new_h["ack_deadline"])
        self.assertEqual(_at(api_esc["ack_due"]), new_h["ack_deadline"])

        # Both desks' Escalations agree on member_ref, task_id (DOM id only),
        # holder_ref (ASSIGNEE_B), holder_basis (card_assignee), and ack_due cue,
        # differing only in the seat-relative "you · " label.
        d1_esc_row = d1_after["escalations_rows"][0]
        d2_esc_row = d2["escalations_rows"][0]
        self.assertEqual(d1_esc_row["who"], fx["unreached"])
        self.assertEqual(d2_esc_row["who"], fx["unreached"])
        self.assertEqual(d1_esc_row["who_id"], f"esc-who-{task_id}")
        self.assertEqual(d2_esc_row["who_id"], f"esc-who-{task_id}")
        self.assertIn(f"follow-up held by {ASSIGNEE_B} · basis card_assignee", d1_esc_row["holder_line"])
        self.assertNotIn("held by you", d1_esc_row["holder_line"])
        self.assertIn(f"follow-up held by you · {ASSIGNEE_B} · basis card_assignee", d2_esc_row["holder_line"])
        self.assertIn("ack due in", d1_esc_row["holder_line"])
        self.assertIn("ack due in", d2_esc_row["holder_line"])

        # Both desks' Dispatch agree on card_id, notice_id, task_id, and holder_ref
        # (ASSIGNEE_B) on BOTH the assignment row and the follow-up row, differing
        # only in the seat-relative follow-up kicker and assignment act controls.
        d1_assign = next(
            c for c in d1_after["dispatch_cards"] if "awaiting acknowledgment" in (c["heading"] or "")
        )["rows"][0]
        d2_assign = next(
            c for c in d2["dispatch_cards"] if "awaiting acknowledgment" in (c["heading"] or "")
        )["rows"][0]
        self.assertEqual(d1_assign["who"], card_id)
        self.assertEqual(d2_assign["who"], card_id)
        self.assertIn(f"→ {ASSIGNEE_B}", d1_assign["metas"][0])
        self.assertIn(f"→ {ASSIGNEE_B}", d2_assign["metas"][0])
        self.assertTrue(any("Hold to close on their behalf" in b for b in d1_assign["buttons"]))
        self.assertTrue(any("Hold to reassign" in b for b in d1_assign["buttons"]))
        self.assertTrue(any("Hold to acknowledge the assignment" in b for b in d2_assign["buttons"]))
        self.assertTrue(any("Hold to reassign" in b for b in d2_assign["buttons"]))

        d1_fu = next(
            c for c in d1_after["dispatch_cards"] if "follow-up" in (c["heading"] or "")
        )["rows"][0]
        d2_fu = next(
            c for c in d2["dispatch_cards"] if "follow-up" in (c["heading"] or "")
        )["rows"][0]
        self.assertEqual(d1_fu["kicker"], "follow-up")
        self.assertEqual(d2_fu["kicker"], "follow-up · held by you")
        self.assertEqual(d1_fu["who"], card_id)
        self.assertEqual(d2_fu["who"], card_id)
        expected_fu_prefix = f"notice {notice_id} · task {task_id} → {ASSIGNEE_B}"
        self.assertIn(expected_fu_prefix, d1_fu["metas"][0])
        self.assertIn(expected_fu_prefix, d2_fu["metas"][0])

        # Neither desk's rendered DOM surfaces holding_id, from_holding, or ended_reason;
        # Dispatch FollowUpRow omits ack_due (despite API payload) and holder_basis.
        for label, dom, fu_row in (("desk1", d1_after, d1_fu), ("desk2", d2, d2_fu)):
            with self.subTest(desk=label):
                self.assertNotIn(new_h["holding_id"], dom["escalations_text"])
                self.assertNotIn(new_h["holding_id"], dom["dispatch_text"])
                self.assertNotIn(old_holding, dom["escalations_text"])
                self.assertNotIn(old_holding, dom["dispatch_text"])
                self.assertNotIn("holder_left", dom["escalations_text"])
                self.assertNotIn("holder_left", dom["dispatch_text"])
                self.assertNotIn("ack due", fu_row["text"])
                self.assertNotIn("card_assignee", fu_row["text"])
                self.assertNotIn(fx["unreached"], dom["dispatch_text"])
                self.assertNotIn(task_id, dom["escalations_text"])
                self.assertNotIn(notice_id, dom["escalations_text"])
                self.assertNotIn(card_id, dom["escalations_text"])

        self._assert_negative_boundaries(
            task_id=task_id,
            notice_id=notice_id,
            card_id=card_id,
            initial_deliveries=fx["initial_deliveries"],
            desks=[desk1, desk2],
        )


if __name__ == "__main__":
    unittest.main()
