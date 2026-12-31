"""Bounded independent UX rehearsal on main@6dae89861adb53361c05d7318eadf111f1d7f649:
"an operator who loses the answer to an appeal".

REAL LIVE STACK (ZERO MOCKS):
  * Real PostgreSQL 18 container (`db_util.start_db()`, worker 5901) queried by
    the application strictly as `spine_app` (`NOSUPERUSER NOBYPASSRLS`) with
    `FORCE ROW LEVEL SECURITY` verified active on every appeal/card/event table.
  * Real loopback `uvicorn` process (`127.0.0.1`) serving `packages.spine.api.app`
    with the Vite SPA built from this worktree into an external temp directory
    (`tempfile.mkdtemp(prefix="libration-spa-appeal-lost-")`) and mounted via
    `mount_console(app, dist)` without touching any tracked file under `web/`.
  * Real headless Chrome 159 driven over CDP (`--host-resolver-rules=MAP *
    ~NOTFOUND, EXCLUDE 127.0.0.1`), exercising the actual mounted `Appeals`
    panel with real keyboard interaction (SignIn -> outcome select -> reason
    input -> HoldToSign #961 Enter -> Confirm -> single Page.reload()).
  * External traffic, real sending, dialing, OIDC, and AI (`0` rows in
    `spine.ai_runs`) remain completely disabled.

LABELED SIMULATED BOUNDARY (THE ONLY SIMULATED COMPONENT):
  * `_LoopbackFaultProxy` on `127.0.0.1` sitting between Chrome 159 and
    `uvicorn` to deterministically inject two single-attempt lost-reply faults:
      - Case A (`drop_pre_server`): aborts the TCP socket BEFORE `uvicorn`
        receives `POST /api/console/appeals/{case_a_id}/answer` (`0` server
        requests received, DB untouched).
      - Case B (`withhold_reply_post_commit`): forwards
        `POST /api/console/appeals/{case_b_id}/answer` to `uvicorn`, verifies
        upstream `HTTP 200` commit, and withholds ONLY the HTTP reply back to
        Chrome 159 so Chrome observes the identical network failure.
      - Control C: untouched throughout (`0` submissions).

STRICT NEGATIVE BOUNDARIES ENFORCED BY ASSERTION:
  1. At most ONE `POST /api/console/appeals/{id}/answer` attempt on Case A
     (blocked pre-server), ONE on Case B (committed upstream, reply withheld),
     and ZERO on Control C. Zero retries and zero take-over requests.
  2. ONE legitimate active non-shield operator seat (`dean-rivera`) authorized
     to hold and answer all three routine challenges; zero permission or
     access-boundary probes.
  3. Fresh disconnected fictional data only (`@example.edu`, calm non-emergency
     wording verified with `tripwire_hit(...) is False`).
"""
from __future__ import annotations

import base64
import http.client
import json
import os
import pathlib
import secrets
import shutil
import socket
import socketserver
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.parse

if "SPINE_TEST_WORKER" not in os.environ and "LIBRATION_PG_WORKER" in os.environ:
    os.environ["SPINE_TEST_WORKER"] = os.environ["LIBRATION_PG_WORKER"]

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.triage.ratify import dispose_not_campus  # noqa: E402

TENANT_ID = db_util.TENANT
OPERATOR_HANDLE = "dean-rivera"
OPERATOR_DISPLAY = "Dean Rivera"
OPERATOR_PASSWORD = "meridian-sandbox"
PRIOR_DISPOSER_HANDLE = "ops-lead"
HANDLING_OUTCOME = "handling_stands"
HANDLING_OUTCOME_LABEL = "Report handling was right"

CASE_A_REPORTER = "alder-walk-a@example.edu"
CASE_B_REPORTER = "alder-walk-b@example.edu"
CONTROL_C_REPORTER = "alder-walk-c@example.edu"

CASE_A_REPORT = (
    "Routine maintenance note: the walkway lamp post timer near North Quad "
    "east bay stays unlit after dusk."
)
CASE_B_REPORT = (
    "Routine maintenance note: the walkway lamp post timer near North Quad "
    "west bay stays unlit after dusk."
)
CONTROL_C_REPORT = (
    "Routine maintenance note: the walkway lamp post timer near North Quad "
    "south bay stays unlit after dusk."
)

# Closely resembling calm challenge descriptions on the three routine reports.
CASE_A_CONTEST = (
    "North Quad walkway lamp post handling review — east bay municipal "
    "circuit check."
)
CASE_B_CONTEST = (
    "North Quad walkway lamp post handling review — west bay municipal "
    "circuit check."
)
CONTROL_C_CONTEST = (
    "North Quad walkway lamp post handling review — south bay municipal "
    "circuit check."
)

CASE_A_REASON = (
    "Fictional review A: municipal lighting map confirms North Quad east bay "
    "pole belongs to city utility."
)
CASE_B_REASON = (
    "Fictional review B: municipal lighting map confirms North Quad west bay "
    "pole belongs to city utility."
)

EXPECTED_HELD_SENTENCE = "You said this was wrong. A named human holds that."
EXPECTED_ANSWERED_SENTENCE = (
    "You said this was wrong. A named human holds that. "
    "Answered: the way your report was handled was right. "
    "The person who checked what you said found that your report had been "
    "handled correctly."
)

_BLOCKED_ENV_PREFIXES = (
    "ANTHROPIC_",
    "OPENAI_",
    "GEMINI_",
    "TWILIO_",
    "SENDGRID_",
    "POSTMARK_",
    "SPINE_OIDC_",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "ALL_PROXY",
    "http_proxy",
    "https_proxy",
    "all_proxy",
)


def _find_node_modules() -> pathlib.Path:
    direct = REPO / "web" / "node_modules"
    if (direct / ".bin" / "vite").exists():
        return direct
    common = subprocess.check_output(
        ["git", "-C", str(REPO), "rev-parse", "--git-common-dir"],
        text=True,
    ).strip()
    common_path = pathlib.Path(common)
    if not common_path.is_absolute():
        common_path = (REPO / common_path).resolve()
    shared = common_path.parent / "web" / "node_modules"
    if (shared / ".bin" / "vite").exists():
        return shared
    raise RuntimeError(f"web/node_modules/.bin/vite not found under {direct} or {shared}")


def _build_temp_spa() -> tuple[pathlib.Path, pathlib.Path]:
    """Build the worktree's Vite SPA into an external temp directory without
    writing any tracked or untracked file under `web/`."""
    worktree_web = REPO / "web"
    node_modules = _find_node_modules()
    build_root = pathlib.Path(tempfile.mkdtemp(prefix="libration-spa-src-appeal-lost-"))
    dist_dir = pathlib.Path(tempfile.mkdtemp(prefix="libration-spa-appeal-lost-"))
    try:
        for name in ("index.html", "package.json", "tsconfig.json", "vite.config.ts"):
            shutil.copy2(worktree_web / name, build_root / name)
        shutil.copytree(worktree_web / "src", build_root / "src")
        os.symlink(node_modules, build_root / "node_modules")
        res = subprocess.run(
            [str(node_modules / ".bin" / "vite"), "build", "--outDir", str(dist_dir)],
            cwd=build_root,
            capture_output=True,
            text=True,
            timeout=120,
        )
        if res.returncode != 0:
            raise RuntimeError(
                f"vite build failed (exit {res.returncode}):\n"
                f"stdout:\n{res.stdout}\nstderr:\n{res.stderr}"
            )
        if not (dist_dir / "index.html").is_file():
            raise RuntimeError(f"vite build produced no index.html in {dist_dir}")
        return build_root, dist_dir
    except BaseException:
        shutil.rmtree(build_root, ignore_errors=True)
        shutil.rmtree(dist_dir, ignore_errors=True)
        raise


def _find_chrome_binary() -> tuple[str, str]:
    candidates = [
        os.environ.get("CHROME_BIN"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ]
    for candidate in candidates:
        if not candidate:
            continue
        path = pathlib.Path(candidate)
        if not path.is_file():
            continue
        out = subprocess.check_output([str(path), "--version"], text=True, timeout=15).strip()
        if "Chrome" in out or "Chromium" in out:
            return str(path), out
    raise RuntimeError("Headless Chrome 159 binary not found")


def _reserve_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _read_exact(sock: socket.socket, n: int, initial: bytes) -> tuple[bytes, bytes]:
    buf = bytearray(initial)
    while len(buf) < n:
        chunk = sock.recv(min(65536, n - len(buf)))
        if not chunk:
            break
        buf.extend(chunk)
    return bytes(buf[:n]), bytes(buf[n:])


def _read_http_request(sock: socket.socket) -> tuple[str, str, str, list[tuple[str, str]], bytes] | None:
    """Read one HTTP/1.1 request from a loopback TCP socket."""
    raw = bytearray()
    while b"\r\n\r\n" not in raw:
        chunk = sock.recv(65536)
        if not chunk:
            return None
        raw.extend(chunk)
        if len(raw) > 2 * 1024 * 1024:
            raise ValueError("request headers too large")
    head_end = raw.index(b"\r\n\r\n")
    head_bytes = bytes(raw[:head_end])
    rest = bytes(raw[head_end + 4:])
    lines = head_bytes.split(b"\r\n")
    req_line = lines[0].decode("latin-1")
    parts = req_line.split(" ", 2)
    if len(parts) != 3:
        raise ValueError(f"malformed request line: {req_line!r}")
    method, target, version = parts
    headers: list[tuple[str, str]] = []
    content_length = 0
    chunked = False
    for raw_line in lines[1:]:
        if b":" not in raw_line:
            continue
        k_b, v_b = raw_line.split(b":", 1)
        k = k_b.decode("latin-1").strip()
        v = v_b.decode("latin-1").strip()
        headers.append((k, v))
        kl = k.lower()
        if kl == "content-length":
            content_length = int(v)
        elif kl == "transfer-encoding" and "chunked" in v.lower():
            chunked = True
    if chunked:
        body_parts: list[bytes] = []
        buf = rest
        while True:
            while b"\r\n" not in buf:
                more = sock.recv(65536)
                if not more:
                    break
                buf += more
            size_line, buf = buf.split(b"\r\n", 1)
            size = int(size_line.split(b";", 1)[0].strip(), 16)
            if size == 0:
                while b"\r\n" not in buf:
                    more = sock.recv(65536)
                    if not more:
                        break
                    buf += more
                break
            chunk_data, buf = _read_exact(sock, size + 2, buf)
            body_parts.append(chunk_data[:size])
        body = b"".join(body_parts)
    elif content_length > 0:
        body, _ = _read_exact(sock, content_length, rest)
    else:
        body = b""
    return method, target, version, headers, body


def _build_upstream_request(
    method: str,
    target: str,
    headers: list[tuple[str, str]],
    body: bytes,
) -> bytes:
    """Serialize request for upstream `uvicorn` with `Connection: close` so
    upstream terminates cleanly at EOF and no keep-alive socket is reused."""
    out_headers: list[tuple[str, str]] = []
    for k, v in headers:
        kl = k.lower()
        if kl in ("connection", "keep-alive", "transfer-encoding", "content-length"):
            continue
        out_headers.append((k, v))
    if body or method in ("POST", "PUT", "PATCH"):
        out_headers.append(("Content-Length", str(len(body))))
    out_headers.append(("Connection", "close"))
    lines = [f"{method} {target} HTTP/1.1"]
    lines.extend(f"{k}: {v}" for k, v in out_headers)
    return ("\r\n".join(lines) + "\r\n\r\n").encode("latin-1") + body


def _rewrite_response_close(raw_resp: bytes) -> tuple[int, bytes, bytes]:
    """Ensure relayed responses carry `Connection: close` so Chrome opens a
    fresh TCP socket per request and never auto-retries a dropped POST on a
    reused keep-alive connection."""
    sep = raw_resp.find(b"\r\n\r\n")
    if sep == -1:
        return 0, raw_resp, b""
    head = raw_resp[:sep]
    body = raw_resp[sep + 4:]
    lines = head.split(b"\r\n")
    status_line = lines[0].decode("latin-1")
    status_parts = status_line.split(" ", 2)
    status_code = int(status_parts[1]) if len(status_parts) >= 2 else 0
    kept = [lines[0]]
    for line in lines[1:]:
        kl = line.split(b":", 1)[0].strip().lower()
        if kl in (b"connection", b"keep-alive"):
            continue
        kept.append(line)
    kept.append(b"Connection: close")
    rebuilt = b"\r\n".join(kept) + b"\r\n\r\n" + body
    return status_code, rebuilt, body


class _LoopbackFaultProxy:
    """LABELED SIMULATED BOUNDARY: local loopback TCP/HTTP fault proxy between
    headless Chrome 159 and real `uvicorn` on `127.0.0.1`."""

    def __init__(self, upstream_port: int):
        self.upstream_port = upstream_port
        self._lock = threading.Lock()
        self._rules: dict[tuple[str, str], str] = {}
        self.events: list[dict] = []
        proxy = self

        class _Handler(socketserver.BaseRequestHandler):
            def handle(self) -> None:
                self.request.settimeout(5.0)
                try:
                    parsed = _read_http_request(self.request)
                except (TimeoutError, OSError):
                    return
                if parsed is None:
                    return
                self.request.settimeout(30.0)
                method, target, _version, headers, body = parsed
                path = urllib.parse.urlsplit(target).path
                with proxy._lock:
                    mode = proxy._rules.get((method.upper(), path), "passthrough")
                req_json = None
                if body:
                    try:
                        req_json = json.loads(body.decode("utf-8"))
                    except (UnicodeDecodeError, ValueError):
                        req_json = None
                if mode == "drop_pre_server":
                    with proxy._lock:
                        proxy.events.append({
                            "method": method.upper(),
                            "path": path,
                            "mode": mode,
                            "server_received": False,
                            "dropped_pre_server": True,
                            "reply_withheld": False,
                            "upstream_status": None,
                            "request_json": req_json,
                            "upstream_json": None,
                        })
                    # Close socket with 0 response bytes and 0 upstream traffic.
                    return

                upstream_req = _build_upstream_request(method, target, headers, body)
                resp_buf = bytearray()
                with socket.create_connection(("127.0.0.1", proxy.upstream_port), timeout=30.0) as up:
                    up.sendall(upstream_req)
                    while True:
                        chunk = up.recv(65536)
                        if not chunk:
                            break
                        resp_buf.extend(chunk)
                status_code, rebuilt, resp_body = _rewrite_response_close(bytes(resp_buf))
                resp_json = None
                if resp_body:
                    try:
                        resp_json = json.loads(resp_body.decode("utf-8"))
                    except (UnicodeDecodeError, ValueError):
                        resp_json = None
                if mode == "withhold_reply_post_commit":
                    with proxy._lock:
                        proxy.events.append({
                            "method": method.upper(),
                            "path": path,
                            "mode": mode,
                            "server_received": True,
                            "dropped_pre_server": False,
                            "reply_withheld": True,
                            "upstream_status": status_code,
                            "request_json": req_json,
                            "upstream_json": resp_json,
                        })
                    # Withhold ONLY the HTTP reply to Chrome after upstream committed.
                    return

                with proxy._lock:
                    proxy.events.append({
                        "method": method.upper(),
                        "path": path,
                        "mode": "passthrough",
                        "server_received": True,
                        "dropped_pre_server": False,
                        "reply_withheld": False,
                        "upstream_status": status_code,
                        "request_json": req_json,
                        "upstream_json": None,
                    })
                try:
                    self.request.sendall(rebuilt)
                except OSError:
                    pass

        class _Server(socketserver.ThreadingTCPServer):
            allow_reuse_address = True
            daemon_threads = True

        self._server = _Server(("127.0.0.1", 0), _Handler)
        self.port = int(self._server.server_address[1])
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self._thread.start()

    def arm_drop_pre_server(self, method: str, path: str) -> None:
        with self._lock:
            self._rules[(method.upper(), path)] = "drop_pre_server"

    def arm_withhold_reply_post_commit(self, method: str, path: str) -> None:
        with self._lock:
            self._rules[(method.upper(), path)] = "withhold_reply_post_commit"

    def set_passthrough_all(self) -> None:
        with self._lock:
            self._rules.clear()

    def events_for_prefix(self, method: str, prefix: str, suffix: str = "") -> list[dict]:
        with self._lock:
            return [
                dict(e) for e in self.events
                if e["method"] == method.upper()
                and e["path"].startswith(prefix)
                and e["path"].endswith(suffix)
            ]

    def close(self) -> None:
        self._server.shutdown()
        self._server.server_close()
        self._thread.join(timeout=5.0)


class _UvicornProcess:
    """Real loopback `uvicorn` process running `packages.spine.api.app` with
    the temp-built Vite SPA mounted and PG18 accessed strictly as `spine_app`."""

    def __init__(
        self,
        *,
        app_dsn: str,
        tenant_id: str,
        spa_dist: pathlib.Path,
        session_secret: str,
        receipt_key: str,
    ):
        self.port = _reserve_loopback_port()
        self.log_lines: list[str] = []
        self._log_lock = threading.Lock()
        env = {
            k: v for k, v in os.environ.items()
            if not any(k.startswith(p) for p in _BLOCKED_ENV_PREFIXES)
        }
        env.update({
            "PYTHONPATH": str(REPO),
            "SPINE_DATABASE_URL": app_dsn,
            "SPINE_TENANT_ID": tenant_id,
            "SPINE_SESSION_SECRET": session_secret,
            "SPINE_RECEIPT_KEY": receipt_key,
            "SPINE_TEST_SPA_DIST": str(spa_dist),
            "SPINE_TEST_API_PORT": str(self.port),
            "PYTHONUNBUFFERED": "1",
        })
        bootstrap = (
            "import os, pathlib, uvicorn; "
            "from packages.spine.api.app import app, mount_console; "
            "mount_console(app, pathlib.Path(os.environ['SPINE_TEST_SPA_DIST'])); "
            "uvicorn.run(app, host='127.0.0.1', port=int(os.environ['SPINE_TEST_API_PORT']), "
            "access_log=True, log_level='info')"
        )
        self._proc = subprocess.Popen(
            [sys.executable, "-c", bootstrap],
            cwd=str(REPO),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        self._reader = threading.Thread(target=self._drain_logs, daemon=True)
        self._reader.start()
        self._wait_ready()

    def _drain_logs(self) -> None:
        assert self._proc.stdout is not None
        for line in self._proc.stdout:
            with self._log_lock:
                self.log_lines.append(line.rstrip("\r\n"))

    def _wait_ready(self) -> None:
        deadline = time.monotonic() + 25.0
        while time.monotonic() < deadline:
            if self._proc.poll() is not None:
                raise RuntimeError(
                    f"uvicorn exited early ({self._proc.returncode}):\n"
                    + "\n".join(self.logs())
                )
            try:
                conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=2.0)
                try:
                    conn.request("GET", "/healthz")
                    resp = conn.getresponse()
                    body = resp.read()
                    if resp.status == 200 and json.loads(body).get("status") == "up":
                        return
                finally:
                    conn.close()
            except OSError:
                time.sleep(0.1)
        raise RuntimeError("uvicorn did not become ready:\n" + "\n".join(self.logs()))

    def logs(self) -> list[str]:
        with self._log_lock:
            return list(self.log_lines)

    def close(self) -> None:
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=8.0)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5.0)
        self._reader.join(timeout=3.0)


class _CdpWebSocket:
    """Minimal stdlib RFC 6455 loopback WebSocket client for Chrome 159 CDP."""

    def __init__(self, port: int, ws_path: str):
        self._sock = socket.create_connection(("127.0.0.1", port), timeout=30.0)
        self._buf = bytearray()
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        handshake = (
            f"GET {ws_path} HTTP/1.1\r\n"
            f"Host: 127.0.0.1:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self._sock.sendall(handshake.encode("ascii"))
        while b"\r\n\r\n" not in self._buf:
            chunk = self._sock.recv(65536)
            if not chunk:
                raise RuntimeError("CDP WebSocket closed during handshake")
            self._buf.extend(chunk)
        sep = self._buf.index(b"\r\n\r\n")
        head = bytes(self._buf[:sep]).decode("latin-1")
        del self._buf[:sep + 4]
        if "101 " not in head.splitlines()[0]:
            raise RuntimeError(f"CDP WebSocket handshake refused: {head.splitlines()[0]}")

    def send_text(self, text: str) -> None:
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        length = len(payload)
        header = bytearray([0x81])
        if length < 126:
            header.append(0x80 | length)
        elif length < (1 << 16):
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(65536)
            if not chunk:
                raise EOFError("CDP WebSocket EOF")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def recv_text(self, timeout: float = 30.0) -> str:
        self._sock.settimeout(timeout)
        fragments: list[bytes] = []
        while True:
            b0, b1 = self._recv_exact(2)
            fin = bool(b0 & 0x80)
            opcode = b0 & 0x0F
            masked = bool(b1 & 0x80)
            length = b1 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask_key = self._recv_exact(4) if masked else b""
            data = self._recv_exact(length)
            if masked:
                data = bytes(b ^ mask_key[i % 4] for i, b in enumerate(data))
            if opcode == 0x8:
                raise EOFError("CDP WebSocket closed by peer")
            if opcode == 0x9:  # ping -> pong
                pong_mask = os.urandom(4)
                hdr = bytearray([0x8A, 0x80 | len(data)]) + pong_mask
                self._sock.sendall(
                    bytes(hdr) + bytes(b ^ pong_mask[i % 4] for i, b in enumerate(data))
                )
                continue
            if opcode == 0xA:  # pong
                continue
            fragments.append(data)
            if fin:
                return b"".join(fragments).decode("utf-8")

    def close(self) -> None:
        try:
            self._sock.close()
        except OSError:
            pass


class _ChromeCdpSession:
    """Real headless Chrome 159 CDP driver locked to loopback 127.0.0.1."""

    def __init__(self):
        chrome_bin, self.version = _find_chrome_binary()
        self._tmp_dir = pathlib.Path(tempfile.mkdtemp(prefix="libration-chrome159-appeal-"))
        profile_dir = self._tmp_dir / "profile"
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": str(self._tmp_dir),
            "TMPDIR": str(self._tmp_dir),
        }
        self._proc = subprocess.Popen(
            [
                chrome_bin,
                "--headless=new",
                "--use-mock-keychain",
                "--password-store=basic",
                "--disable-gpu",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-background-networking",
                "--disable-component-update",
                "--disable-sync",
                "--disable-background-timer-throttling",
                "--window-size=1280,1024",
                "--remote-debugging-port=0",
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                f"--user-data-dir={profile_dir}",
                "about:blank",
            ],
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        port_file = profile_dir / "DevToolsActivePort"
        deadline = time.monotonic() + 20.0
        while not port_file.exists() and time.monotonic() < deadline:
            if self._proc.poll() is not None:
                err = self._proc.stderr.read().decode(errors="replace") if self._proc.stderr else ""
                raise RuntimeError(f"Chrome exited early ({self._proc.returncode}): {err}")
            time.sleep(0.05)
        if not port_file.exists():
            raise RuntimeError("Chrome did not write DevToolsActivePort")
        lines = port_file.read_text(encoding="utf-8").splitlines()
        self._ws = _CdpWebSocket(int(lines[0]), lines[1])
        self._next_id = 1
        self.network_failures: list[dict] = []
        self.load_events = 0

        targets = self._send_browser("Target.getTargets").get("targetInfos", [])
        page = next((t for t in targets if t.get("type") == "page"), None)
        if page is None:
            created = self._send_browser("Target.createTarget", {"url": "about:blank"})
            target_id = created["targetId"]
        else:
            target_id = page["targetId"]
        attached = self._send_browser(
            "Target.attachToTarget", {"targetId": target_id, "flatten": True}
        )
        self._session_id = attached["sessionId"]
        self.call("Page.enable")
        self.call("Runtime.enable")
        self.call("Network.enable")

    def _send_browser(self, method: str, params: dict | None = None, session_id: str | None = None) -> dict:
        req_id = self._next_id
        self._next_id += 1
        msg: dict = {"id": req_id, "method": method}
        if params:
            msg["params"] = params
        if session_id:
            msg["sessionId"] = session_id
        self._ws.send_text(json.dumps(msg))
        deadline = time.monotonic() + 30.0
        while True:
            rem = max(0.1, deadline - time.monotonic())
            raw = self._ws.recv_text(timeout=rem)
            reply = json.loads(raw)
            if "method" in reply:
                self._record_event(reply)
                continue
            if reply.get("id") == req_id:
                if "error" in reply:
                    raise RuntimeError(f"CDP {method} failed: {reply['error']}")
                return reply.get("result", {})

    def _record_event(self, event: dict) -> None:
        m = event.get("method")
        p = event.get("params") or {}
        if m == "Page.loadEventFired":
            self.load_events += 1
        elif m == "Network.loadingFailed":
            self.network_failures.append({
                "requestId": p.get("requestId"),
                "errorText": p.get("errorText"),
                "type": p.get("type"),
                "canceled": p.get("canceled"),
            })

    def call(self, method: str, params: dict | None = None) -> dict:
        return self._send_browser(method, params, session_id=self._session_id)

    def _wait_load_event(self, before: int, timeout: float = 20.0) -> None:
        deadline = time.monotonic() + timeout
        while self.load_events <= before and time.monotonic() < deadline:
            rem = min(0.25, max(0.05, deadline - time.monotonic()))
            try:
                raw = self._ws.recv_text(timeout=rem)
            except TimeoutError:
                continue
            msg = json.loads(raw)
            if "method" in msg:
                self._record_event(msg)
        if self.load_events <= before:
            raise AssertionError("Timed out waiting for Page.loadEventFired")

    def navigate(self, url: str) -> None:
        before = self.load_events
        self.call("Page.navigate", {"url": url})
        self._wait_load_event(before)

    def reload(self) -> None:
        before = self.load_events
        self.call("Page.reload")
        self._wait_load_event(before)

    def eval_js(self, expression: str, *, await_promise: bool = False):
        res = self.call(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def poll(self, predicate_js: str, *, timeout: float = 15.0, label: str = "condition") -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.eval_js(f"Boolean({predicate_js})"):
                return
            time.sleep(0.05)
        raise AssertionError(f"Timed out waiting for {label}: {predicate_js}")

    def press_key(self, key: str, code: str, key_code: int) -> None:
        self.call(
            "Input.dispatchKeyEvent",
            {
                "type": "rawKeyDown",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": key_code,
                "nativeVirtualKeyCode": key_code,
            },
        )
        if key == "Enter":
            self.call(
                "Input.dispatchKeyEvent",
                {
                    "type": "char",
                    "text": "\r",
                    "unmodifiedText": "\r",
                    "key": key,
                    "code": code,
                    "windowsVirtualKeyCode": key_code,
                },
            )
        self.call(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": key_code,
                "nativeVirtualKeyCode": key_code,
            },
        )

    def insert_text(self, text: str) -> None:
        self.call("Input.insertText", {"text": text})

    def type_keys(self, text: str) -> None:
        for ch in text:
            vk = ord(ch.upper()) if "a" <= ch.lower() <= "z" else ord(ch)
            code = f"Key{ch.upper()}" if "a" <= ch.lower() <= "z" else ("Space" if ch == " " else "")
            self.call(
                "Input.dispatchKeyEvent",
                {
                    "type": "keyDown",
                    "key": ch,
                    "code": code,
                    "text": ch,
                    "unmodifiedText": ch,
                    "windowsVirtualKeyCode": vk,
                    "nativeVirtualKeyCode": vk,
                },
            )
            self.call(
                "Input.dispatchKeyEvent",
                {
                    "type": "keyUp",
                    "key": ch,
                    "code": code,
                    "windowsVirtualKeyCode": vk,
                    "nativeVirtualKeyCode": vk,
                },
            )

    def close(self) -> None:
        try:
            self._send_browser("Browser.close")
        except Exception:
            pass
        self._ws.close()
        if self._proc.poll() is None:
            self._proc.terminate()
            try:
                self._proc.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                self._proc.kill()
                self._proc.wait(timeout=5.0)
        if self._proc.stderr is not None:
            self._proc.stderr.close()
        shutil.rmtree(self._tmp_dir, ignore_errors=True)


def _http_request(
    port: int,
    method: str,
    path: str,
    *,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict[str, str], bytes]:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=20.0)
    try:
        conn.request(method, path, body=body, headers=headers or {})
        resp = conn.getresponse()
        data = resp.read()
        hdrs = {k.lower(): v for k, v in resp.getheaders()}
        return resp.status, hdrs, data
    finally:
        conn.close()


_SNAPSHOT_APPEALS_JS = r"""(() => {
  const sec = document.querySelector('section[aria-label="Open appeals"]');
  const active = document.activeElement;
  const activeInfo = active ? {
    tag: active.tagName,
    id: active.id || '',
    className: typeof active.className === 'string' ? active.className : '',
    text: (active.textContent || '').trim().slice(0, 120),
    disabled: Boolean(active.disabled),
  } : null;
  if (!sec) {
    return { mounted: false, activeElement: activeInfo };
  }
  const topStatus = sec.querySelector(':scope > p[role="status"]');
  const heading = sec.querySelector('.escwhat');
  const calm = sec.querySelector('.esccalm');
  const failed = sec.querySelector('.escrefused');
  const refreshButtons = [...sec.querySelectorAll('button')]
    .filter((b) => (b.textContent || '').trim().toLowerCase() === 'refresh')
    .map((b) => (b.textContent || '').trim());
  const alerts = [...sec.querySelectorAll('[role="alert"]')]
    .map((el) => (el.textContent || '').trim());
  const rows = [...sec.querySelectorAll('article.esc')].map((art) => {
    const id = (art.querySelector('.escwho')?.textContent || '').trim();
    const kicker = (art.querySelector('.esckick')?.textContent || '').trim();
    const meta = (art.querySelector('.escmeta')?.textContent || '').trim();
    const words = (art.querySelector('.askwords')?.textContent || '').trim();
    const cardLinks = [...art.querySelectorAll('a')].map((a) => a.getAttribute('href') || '');
    const sel = art.querySelector(`#appeal-outcome-${CSS.escape(id)}`);
    const reasonIn = art.querySelector(`#appeal-answer-reason-${CSS.escape(id)}`);
    const policyIn = art.querySelector(`#appeal-policy-${CSS.escape(id)}`);
    const holdBtn = art.querySelector(`#appeal-answer-act-${CSS.escape(id)}`);
    const confirmStep = art.querySelector('.confirmstep');
    const refusedEl = art.querySelector('p.refused');
    return {
      appeal_id: id,
      kicker,
      meta,
      words,
      cardLinks,
      outcome: sel ? sel.value : null,
      reason: reasonIn ? reasonIn.value : null,
      policySlotPresent: Boolean(policyIn),
      holdDisabled: holdBtn ? Boolean(holdBtn.disabled) : null,
      confirmStepOpen: Boolean(confirmStep),
      refusedText: refusedEl ? (refusedEl.textContent || '').trim() : null,
      refusedRole: refusedEl ? refusedEl.getAttribute('role') : null,
      refusedTabIndex: refusedEl ? refusedEl.getAttribute('tabindex') : null,
      refusedAppealId: refusedEl ? refusedEl.getAttribute('data-refusal-appeal-id') : null,
    };
  });
  return {
    mounted: true,
    heading: heading ? (heading.textContent || '').trim() : null,
    calm: calm ? (calm.textContent || '').trim() : null,
    failed: failed ? (failed.textContent || '').trim() : null,
    shownSaid: topStatus ? (topStatus.textContent || '').trim() : null,
    refreshButtons,
    alerts,
    rows,
    activeElement: activeInfo,
  };
})()"""


class RehearseAppealLostReplyTest(unittest.TestCase):
    """Independent live rehearsal of an operator losing the reply when
    answering an ordinary anchored appeal on `main@6dae8986`."""

    @classmethod
    def setUpClass(cls) -> None:
        # `test_suite_integrity.py` requires DB-touching TestCases to call start_db().
        db_util.start_db()
        cls.addClassCleanup(db_util.remove_container)
        cls.addClassCleanup(db_util.stop_db)

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        cls.admin.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,))

        # Enable real `spine_app` LOGIN + FORCE RLS for the live `uvicorn` process.
        app_password = secrets.token_urlsafe(24)
        cls.admin.execute(
            sql.SQL("ALTER ROLE spine_app LOGIN PASSWORD {}").format(sql.Literal(app_password))
        )
        cls.addClassCleanup(
            cls.admin.execute,
            "ALTER ROLE spine_app NOLOGIN PASSWORD NULL",
        )
        cls.app_dsn = make_conninfo(db_util.DSN, user="spine_app", password=app_password)

        cls._spa_build_root, cls._spa_dist = _build_temp_spa()
        cls.addClassCleanup(shutil.rmtree, cls._spa_dist, True)
        cls.addClassCleanup(shutil.rmtree, cls._spa_build_root, True)

        cls.uvicorn = _UvicornProcess(
            app_dsn=cls.app_dsn,
            tenant_id=TENANT_ID,
            spa_dist=cls._spa_dist,
            session_secret=secrets.token_urlsafe(32),
            receipt_key=secrets.token_urlsafe(32),
        )
        cls.addClassCleanup(cls.uvicorn.close)

        cls.proxy = _LoopbackFaultProxy(cls.uvicorn.port)
        cls.addClassCleanup(cls.proxy.close)

        cls.chrome = _ChromeCdpSession()
        cls.addClassCleanup(cls.chrome.close)

    def _seed_routine_disposed_report_and_contest(
        self,
        *,
        reporter_ref: str,
        report_text: str,
        contest_text: str,
    ) -> dict:
        self.assertFalse(tripwire_hit(report_text), f"report tripped wire: {report_text!r}")
        self.assertFalse(tripwire_hit(contest_text), f"contest tripped wire: {contest_text!r}")
        status, _hdrs, raw = _http_request(
            self.uvicorn.port,
            "POST",
            "/api/reports",
            body=json.dumps({
                "reporter_ref": reporter_ref,
                "content_text": report_text,
            }).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status, 200, raw.decode(errors="replace"))
        admitted = json.loads(raw.decode("utf-8"))
        self.assertEqual(admitted["disposition"], "admitted")
        self.assertFalse(admitted["emergency_redirect"])
        receipt_token = admitted["receipt"]
        self.assertIsInstance(receipt_token, str)
        self.assertEqual(len(receipt_token), 43)

        # Dispose cleanly as prior triage operator (`ops-lead`) so `dean-rivera`
        # is uncontested and `handling_stands` is lawfully answerable without reopen.
        with psycopg.connect(self.app_dsn, autocommit=True) as app_conn:
            app_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,))
            dispose_not_campus(
                app_conn,
                tenant_id=TENANT_ID,
                card_id=admitted["card_id"],
                actor_ref=PRIOR_DISPOSER_HANDLE,
                reason="Routine fixture: municipal utility owns that walkway lamp circuit.",
            )

        # File the anchored challenge through the member receipt page (`POST /r/{receipt}`).
        form_body = urllib.parse.urlencode({"why": contest_text}).encode("utf-8")
        c_status, _c_hdrs, c_raw = _http_request(
            self.uvicorn.port,
            "POST",
            f"/r/{receipt_token}",
            body=form_body,
            headers={"Content-Type": "application/x-www-form-urlencoded; charset=utf-8"},
        )
        self.assertEqual(c_status, 200, c_raw.decode(errors="replace"))
        c_html = c_raw.decode("utf-8")
        self.assertIn(EXPECTED_HELD_SENTENCE, c_html)
        self.assertNotIn(receipt_token, c_html)
        self.assertNotIn(OPERATOR_HANDLE, c_html)

        row = self.admin.execute(
            "SELECT appeal_id::text, state, routed_to, answer_class, answered_by "
            "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s",
            (TENANT_ID, admitted["card_id"]),
        ).fetchone()
        self.assertIsNotNone(row)
        appeal_id, state, routed_to, answer_class, answered_by = row
        self.assertEqual(state, "routed")
        self.assertEqual(routed_to, OPERATOR_HANDLE)
        self.assertIsNone(answer_class)
        self.assertIsNone(answered_by)

        return {
            "report_id": admitted["report_id"],
            "card_id": admitted["card_id"],
            "receipt": receipt_token,
            "appeal_id": appeal_id,
            "contest_text": contest_text,
        }

    def _fetch_receipt_html(self, receipt_token: str) -> str:
        status, _hdrs, raw = _http_request(self.uvicorn.port, "GET", f"/r/{receipt_token}")
        self.assertEqual(status, 200, raw.decode(errors="replace"))
        html_text = raw.decode("utf-8")
        self.assertNotIn(receipt_token, html_text)
        return html_text

    def _db_appeal_state(self, appeal_id: str) -> dict:
        row = self.admin.execute(
            "SELECT state, routed_to, answer_class, answered_by "
            "FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
            (TENANT_ID, appeal_id),
        ).fetchone()
        self.assertIsNotNone(row)
        staged = self.admin.execute(
            "SELECT payload, folded FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'appeal.answered' "
            "AND payload->>'appeal_id' = %s ORDER BY staging_seq",
            (TENANT_ID, appeal_id),
        ).fetchall()
        sealed = self.admin.execute(
            "SELECT actor_type, actor_ref, payload FROM spine.events "
            "WHERE tenant_id = %s AND literal = 'appeal.answered' "
            "AND payload->>'appeal_id' = %s ORDER BY seq",
            (TENANT_ID, appeal_id),
        ).fetchall()
        return {
            "state": row[0],
            "routed_to": row[1],
            "answer_class": row[2],
            "answered_by": row[3],
            "staged_answered": [{"payload": p, "folded": f} for p, f in staged],
            "sealed_answered": [
                {"actor_type": at, "actor_ref": ar, "payload": p} for at, ar, p in sealed
            ],
        }

    def _submit_appeal_once_via_chrome_ui(self, appeal_id: str, reason: str) -> None:
        """Select `handling_stands`, type `reason`, and submit ONCE via the real
        `Appeals` #961 accessible confirmation flow (`Enter` -> `Tab` -> `Enter`)."""
        outcome_id = f"appeal-outcome-{appeal_id}"
        reason_id = f"appeal-answer-reason-{appeal_id}"
        hold_id = f"appeal-answer-act-{appeal_id}"
        confirm_id = f"appeal-answer-act-{appeal_id}-confirm"

        # 1. Focus the outcome <select> and type-ahead "rep" via real keyboard
        # events to select "Report handling was right" (`handling_stands`)
        # directly without ever touching `record_expired`.
        focused_sel = self.chrome.eval_js(
            f"(() => {{ const el = document.getElementById({json.dumps(outcome_id)}); "
            "if (!el) return false; el.scrollIntoView({block:'center'}); el.focus(); "
            "return document.activeElement === el; })()"
        )
        self.assertTrue(focused_sel, f"could not focus {outcome_id}")
        self.chrome.type_keys("rep")
        self.chrome.poll(
            f"document.getElementById({json.dumps(outcome_id)})?.value === {json.dumps(HANDLING_OUTCOME)}",
            timeout=5.0,
            label=f"outcome {HANDLING_OUTCOME} selected on {outcome_id}",
        )
        selected_val = self.chrome.eval_js(
            f"document.getElementById({json.dumps(outcome_id)})?.value"
        )
        self.assertEqual(selected_val, HANDLING_OUTCOME)

        # 2. Focus the reason <input> and insert the distinct fictional reason.
        focused_reason = self.chrome.eval_js(
            f"(() => {{ const el = document.getElementById({json.dumps(reason_id)}); "
            "if (!el) return false; el.scrollIntoView({block:'center'}); el.focus(); "
            "return document.activeElement === el; })()"
        )
        self.assertTrue(focused_reason, f"could not focus {reason_id}")
        self.chrome.insert_text(reason)
        typed_val = self.chrome.eval_js(
            f"document.getElementById({json.dumps(reason_id)})?.value"
        )
        self.assertEqual(typed_val, reason)

        # 3. Focus the HoldToSign button, open the #961 confirmation step with Enter,
        # Tab to the Confirm button, and press Enter ONCE.
        self.chrome.poll(
            f"document.getElementById({json.dumps(hold_id)})?.disabled === false",
            label=f"armed hold button {hold_id}",
        )
        focused_hold = self.chrome.eval_js(
            f"(() => {{ const el = document.getElementById({json.dumps(hold_id)}); "
            "if (!el) return false; el.scrollIntoView({block:'center'}); el.focus(); "
            "return document.activeElement === el; })()"
        )
        self.assertTrue(focused_hold, f"could not focus {hold_id}")
        self.chrome.press_key("Enter", "Enter", 13)
        self.chrome.poll(
            f"document.getElementById({json.dumps(confirm_id)}) !== null",
            label=f"confirm step {confirm_id}",
        )
        self.chrome.press_key("Tab", "Tab", 9)
        self.chrome.poll(
            f"document.activeElement?.id === {json.dumps(confirm_id)}",
            label=f"focused confirm button {confirm_id}",
        )
        # Single deliberate commit press — NEVER repeated.
        self.chrome.press_key("Enter", "Enter", 13)

        # Wait for the network failure to surface, the confirm step to unmount,
        # the hold button to re-arm, and post-commit focus effects to flush.
        self.chrome.poll(
            f"(() => {{ "
            f"const r = document.querySelector('p.refused[data-refusal-appeal-id=\"' + CSS.escape({json.dumps(appeal_id)}) + '\"]'); "
            f"const b = document.getElementById({json.dumps(hold_id)}); "
            f"const c = document.getElementById({json.dumps(confirm_id)}); "
            f"return Boolean(r && r.textContent && r.textContent.trim().length > 0 && b && !b.disabled && c === null); "
            f"}})()",
            timeout=15.0,
            label=f"lost-reply refusal settled for {appeal_id}",
        )
        self.chrome.eval_js(
            "new Promise((resolve) => setTimeout(resolve, 80))",
            await_promise=True,
        )

    def _console_get_in_browser(self, path: str) -> dict:
        """Issue one read-only GET through Chrome's authenticated operator
        session (same cookie, zero writes, zero extra sign-ins)."""
        return self.chrome.eval_js(
            f"(async () => {{ "
            f"const r = await fetch({json.dumps(path)}); "
            f"const text = await r.text(); "
            f"let body = null; try {{ body = JSON.parse(text); }} catch {{ body = text; }} "
            f"return {{ status: r.status, body, raw: text }}; "
            f"}})()",
            await_promise=True,
        )

    def test_rehearse_operator_loses_appeal_answer_reply_live_chrome_159(self) -> None:
        # ── 0. Verify PG18 `spine_app` + FORCE RLS posture ───────────────────
        with psycopg.connect(self.app_dsn, autocommit=True) as app_conn:
            role_row = app_conn.execute(
                "SELECT session_user::text, current_user::text, "
                "current_setting('row_security'), r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = session_user"
            ).fetchone()
            self.assertEqual(role_row, ("spine_app", "spine_app", "on", False, False))

        rls_rows = self.admin.execute(
            "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
            "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
            "WHERE n.nspname = 'spine' AND c.relname = ANY(%s) ORDER BY c.relname",
            (["appeals", "cards", "events", "event_staging", "operators", "reports"],),
        ).fetchall()
        self.assertEqual(
            rls_rows,
            [
                ("appeals", True, True),
                ("cards", True, True),
                ("event_staging", True, True),
                ("events", True, True),
                ("operators", True, True),
                ("reports", True, True),
            ],
        )

        # Route routine appeals on this campus to the one legitimate active
        # non-shield operator seat (`dean-rivera`).
        self.admin.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref, channel) "
            "VALUES (%s, %s, 'seam') "
            "ON CONFLICT (tenant_id) DO UPDATE SET contact_ref = EXCLUDED.contact_ref",
            (TENANT_ID, OPERATOR_HANDLE),
        )

        # Seed 3 separate ordinary routine reports -> cleanly disposed -> 3 anchored challenges.
        case_a = self._seed_routine_disposed_report_and_contest(
            reporter_ref=CASE_A_REPORTER,
            report_text=CASE_A_REPORT,
            contest_text=CASE_A_CONTEST,
        )
        case_b = self._seed_routine_disposed_report_and_contest(
            reporter_ref=CASE_B_REPORTER,
            report_text=CASE_B_REPORT,
            contest_text=CASE_B_CONTEST,
        )
        control_c = self._seed_routine_disposed_report_and_contest(
            reporter_ref=CONTROL_C_REPORTER,
            report_text=CONTROL_C_REPORT,
            contest_text=CONTROL_C_CONTEST,
        )
        self.assertEqual(len({case_a["appeal_id"], case_b["appeal_id"], control_c["appeal_id"]}), 3)

        # ── 1. Sign in ONCE as `dean-rivera` in headless Chrome 159 & inspect initial DOM ──
        console_url = f"http://127.0.0.1:{self.proxy.port}/console"
        self.chrome.navigate(console_url)
        self.chrome.poll(
            "document.getElementById('op-handle') !== null && document.getElementById('op-password') !== null",
            label="operator sign-in form",
        )
        self.assertTrue(
            self.chrome.eval_js(
                "(() => { const el = document.getElementById('op-handle'); el.focus(); return document.activeElement === el; })()"
            )
        )
        self.chrome.insert_text(OPERATOR_HANDLE)
        self.assertTrue(
            self.chrome.eval_js(
                "(() => { const el = document.getElementById('op-password'); el.focus(); return document.activeElement === el; })()"
            )
        )
        self.chrome.insert_text(OPERATOR_PASSWORD)
        self.chrome.poll(
            "document.querySelector('section.signin button[type=\"submit\"]')?.disabled === false",
            timeout=5.0,
            label="sign-in button enabled after typing credentials",
        )
        self.chrome.press_key("Enter", "Enter", 13)

        self.chrome.poll(
            "document.querySelector('section[aria-label=\"Open appeals\"] .escwhat')?.textContent === '3 open appeals'",
            timeout=15.0,
            label="Open appeals loaded with 3 open appeals",
        )
        seat_label = self.chrome.eval_js(
            "(document.querySelector('.mast .meta')?.textContent || '').trim()"
        )
        self.assertIn(OPERATOR_DISPLAY, seat_label)

        initial_dom = self.chrome.eval_js(_SNAPSHOT_APPEALS_JS)
        self.assertTrue(initial_dom["mounted"])
        self.assertEqual(initial_dom["heading"], "3 open appeals")
        self.assertEqual(initial_dom["shownSaid"], "")
        self.assertEqual(initial_dom["alerts"], [])
        self.assertEqual(initial_dom["refreshButtons"], [])
        self.assertEqual(
            [r["appeal_id"] for r in initial_dom["rows"]],
            [case_a["appeal_id"], case_b["appeal_id"], control_c["appeal_id"]],
        )
        for row, expected_words in zip(
            initial_dom["rows"],
            (CASE_A_CONTEST, CASE_B_CONTEST, CONTROL_C_CONTEST),
        ):
            self.assertEqual(row["kicker"], "open appeal · held by you")
            self.assertEqual(row["words"], expected_words)
            self.assertEqual(row["cardLinks"], [])
            self.assertEqual(row["outcome"], "")
            self.assertEqual(row["reason"], "")
            self.assertTrue(row["holdDisabled"])
            self.assertIsNone(row["refusedText"])

        # ── 2. Case A: submit ONCE — dropped pre-server by local loopback proxy ──
        case_a_path = f"/api/console/appeals/{case_a['appeal_id']}/answer"
        self.proxy.arm_drop_pre_server("POST", case_a_path)
        self._submit_appeal_once_via_chrome_ui(case_a["appeal_id"], CASE_A_REASON)
        after_a_dom = self.chrome.eval_js(_SNAPSHOT_APPEALS_JS)

        rows_after_a = {r["appeal_id"]: r for r in after_a_dom["rows"]}
        row_a_1 = rows_after_a[case_a["appeal_id"]]
        row_b_1 = rows_after_a[case_b["appeal_id"]]
        row_c_1 = rows_after_a[control_c["appeal_id"]]

        # Exact Case A on-screen refusal, focus, and draft isolation.
        self.assertEqual(row_a_1["refusedText"], "Failed to fetch")
        self.assertEqual(row_a_1["refusedRole"], "status")
        self.assertEqual(row_a_1["refusedTabIndex"], "-1")
        self.assertEqual(row_a_1["refusedAppealId"], case_a["appeal_id"])
        self.assertEqual(after_a_dom["shownSaid"], "")
        self.assertEqual(after_a_dom["alerts"], [])
        self.assertEqual(after_a_dom["activeElement"]["tag"], "BUTTON")
        self.assertEqual(after_a_dom["activeElement"]["id"], f"appeal-answer-act-{case_a['appeal_id']}")
        self.assertFalse(after_a_dom["activeElement"]["disabled"])
        self.assertEqual(row_a_1["outcome"], HANDLING_OUTCOME)
        self.assertEqual(row_a_1["reason"], CASE_A_REASON)
        self.assertFalse(row_a_1["holdDisabled"])
        self.assertFalse(row_a_1["confirmStepOpen"])

        # Zero leakage of Case A's draft or error to Case B or Control C.
        self.assertEqual(row_b_1["outcome"], "")
        self.assertEqual(row_b_1["reason"], "")
        self.assertIsNone(row_b_1["refusedText"])
        self.assertTrue(row_b_1["holdDisabled"])
        self.assertEqual(row_c_1["outcome"], "")
        self.assertEqual(row_c_1["reason"], "")
        self.assertIsNone(row_c_1["refusedText"])
        self.assertTrue(row_c_1["holdDisabled"])

        # Verify proxy + uvicorn log + DB for Case A: 0 server hits, untouched in DB.
        a_proxy_posts = self.proxy.events_for_prefix("POST", case_a_path)
        self.assertEqual(len(a_proxy_posts), 1)
        self.assertFalse(a_proxy_posts[0]["server_received"])
        self.assertTrue(a_proxy_posts[0]["dropped_pre_server"])
        self.assertIsNone(a_proxy_posts[0]["upstream_status"])
        self.assertEqual(
            [ln for ln in self.uvicorn.logs() if case_a_path in ln],
            [],
        )
        db_a_after_a = self._db_appeal_state(case_a["appeal_id"])
        self.assertEqual(db_a_after_a["state"], "routed")
        self.assertIsNone(db_a_after_a["answer_class"])
        self.assertIsNone(db_a_after_a["answered_by"])
        self.assertEqual(db_a_after_a["staged_answered"], [])
        self.assertEqual(db_a_after_a["sealed_answered"], [])

        # ── 3. Case B: submit ONCE — committed on server (HTTP 200), reply withheld ──
        case_b_path = f"/api/console/appeals/{case_b['appeal_id']}/answer"
        self.proxy.arm_withhold_reply_post_commit("POST", case_b_path)
        self._submit_appeal_once_via_chrome_ui(case_b["appeal_id"], CASE_B_REASON)
        after_b_dom = self.chrome.eval_js(_SNAPSHOT_APPEALS_JS)

        rows_after_b = {r["appeal_id"]: r for r in after_b_dom["rows"]}
        row_a_2 = rows_after_b[case_a["appeal_id"]]
        row_b_2 = rows_after_b[case_b["appeal_id"]]
        row_c_2 = rows_after_b[control_c["appeal_id"]]

        # Byte-for-byte identical on-screen error message on Case B vs Case A!
        self.assertEqual(row_b_2["refusedText"], row_a_1["refusedText"])
        self.assertEqual(row_b_2["refusedText"], "Failed to fetch")
        self.assertEqual(row_b_2["refusedRole"], "status")
        self.assertEqual(row_b_2["refusedTabIndex"], "-1")
        self.assertEqual(row_b_2["refusedAppealId"], case_b["appeal_id"])
        self.assertEqual(after_b_dom["shownSaid"], "")
        self.assertEqual(after_b_dom["alerts"], [])

        # Focus on Case B matches Case A's pattern: armed HoldToSign button on its own row.
        self.assertEqual(after_b_dom["activeElement"]["tag"], "BUTTON")
        self.assertEqual(after_b_dom["activeElement"]["id"], f"appeal-answer-act-{case_b['appeal_id']}")
        self.assertFalse(after_b_dom["activeElement"]["disabled"])

        # Case B's draft stays intact and armed; Case A stays undisturbed; Control C untouched.
        self.assertEqual(row_b_2["outcome"], HANDLING_OUTCOME)
        self.assertEqual(row_b_2["reason"], CASE_B_REASON)
        self.assertFalse(row_b_2["holdDisabled"])
        self.assertFalse(row_b_2["confirmStepOpen"])
        self.assertEqual(row_a_2["outcome"], HANDLING_OUTCOME)
        self.assertEqual(row_a_2["reason"], CASE_A_REASON)
        self.assertEqual(row_a_2["refusedText"], "Failed to fetch")
        self.assertEqual(row_c_2["outcome"], "")
        self.assertEqual(row_c_2["reason"], "")
        self.assertIsNone(row_c_2["refusedText"])
        self.assertTrue(row_c_2["holdDisabled"])

        # Verify proxy + uvicorn log + DB for Case B: committed 200 upstream, reply withheld.
        b_proxy_posts = self.proxy.events_for_prefix("POST", case_b_path)
        self.assertEqual(len(b_proxy_posts), 1)
        self.assertTrue(b_proxy_posts[0]["server_received"])
        self.assertEqual(b_proxy_posts[0]["upstream_status"], 200)
        self.assertTrue(b_proxy_posts[0]["reply_withheld"])
        self.assertEqual(
            b_proxy_posts[0]["upstream_json"],
            {
                "appeal_id": case_b["appeal_id"],
                "outcome": HANDLING_OUTCOME,
                "answered_by": OPERATOR_HANDLE,
            },
        )
        b_server_logs = [ln for ln in self.uvicorn.logs() if case_b_path in ln]
        self.assertEqual(len(b_server_logs), 1)
        self.assertIn(" 200 ", b_server_logs[0])

        db_b_after_b = self._db_appeal_state(case_b["appeal_id"])
        self.assertEqual(db_b_after_b["state"], "answered")
        self.assertEqual(db_b_after_b["answer_class"], HANDLING_OUTCOME)
        self.assertEqual(db_b_after_b["answered_by"], OPERATOR_HANDLE)
        self.assertEqual(len(db_b_after_b["staged_answered"]), 1)
        self.assertEqual(
            db_b_after_b["staged_answered"][0]["payload"],
            {
                "appeal_id": case_b["appeal_id"],
                "outcome": HANDLING_OUTCOME,
                "reason": CASE_B_REASON,
                "_actor": {"type": "human", "ref": OPERATOR_HANDLE},
            },
        )
        self.assertFalse(db_b_after_b["staged_answered"][0]["folded"])

        # ── 4. Single deliberate refresh (`Page.reload()`) — ZERO retries ────
        # Confirm loaded Appeals panel renders NO on-panel Refresh button.
        self.assertEqual(after_b_dom["refreshButtons"], [])
        self.proxy.set_passthrough_all()
        self.chrome.reload()
        self.chrome.poll(
            "document.querySelector('section[aria-label=\"Open appeals\"] .escwhat')?.textContent === '2 open appeals'",
            timeout=15.0,
            label="Open appeals reloaded with 2 open appeals",
        )
        after_reload_dom = self.chrome.eval_js(_SNAPSHOT_APPEALS_JS)

        self.assertEqual(after_reload_dom["heading"], "2 open appeals")
        self.assertEqual(after_reload_dom["shownSaid"], "")
        self.assertEqual(after_reload_dom["alerts"], [])
        self.assertEqual(after_reload_dom["refreshButtons"], [])
        self.assertEqual(
            [r["appeal_id"] for r in after_reload_dom["rows"]],
            [case_a["appeal_id"], control_c["appeal_id"]],
        )
        rows_after_reload = {r["appeal_id"]: r for r in after_reload_dom["rows"]}

        # Case A still open, BUT in-memory `useDraft` + `useRefusal` wiped on reload!
        self.assertEqual(rows_after_reload[case_a["appeal_id"]]["outcome"], "")
        self.assertEqual(rows_after_reload[case_a["appeal_id"]]["reason"], "")
        self.assertIsNone(rows_after_reload[case_a["appeal_id"]]["refusedText"])
        self.assertTrue(rows_after_reload[case_a["appeal_id"]]["holdDisabled"])

        # Case B disappeared silently from Open appeals; no banner survived reload.
        self.assertNotIn(case_b["appeal_id"], rows_after_reload)

        # Control C still open and completely untouched.
        self.assertEqual(rows_after_reload[control_c["appeal_id"]]["outcome"], "")
        self.assertEqual(rows_after_reload[control_c["appeal_id"]]["reason"], "")
        self.assertIsNone(rows_after_reload[control_c["appeal_id"]]["refusedText"])
        self.assertTrue(rows_after_reload[control_c["appeal_id"]]["holdDisabled"])

        # ── 5. Inspect normal operator GET routes (pre-fold AND post-fold) ──
        pre_fold_appeals = self._console_get_in_browser("/api/console/appeals")
        self.assertEqual(pre_fold_appeals["status"], 200)
        self.assertEqual(
            [a["appeal_id"] for a in pre_fold_appeals["body"]["appeals"]],
            [case_a["appeal_id"], control_c["appeal_id"]],
        )

        pre_fold_reads: dict[str, dict[str, dict]] = {}
        for label, rec in (("A", case_a), ("B", case_b), ("C", control_c)):
            cid = rec["card_id"]
            pre_fold_reads[label] = {
                "ledger": self._console_get_in_browser(f"/api/console/cards/{cid}/ledger"),
                "notices": self._console_get_in_browser(f"/api/console/cards/{cid}/notices"),
                "holds": self._console_get_in_browser(f"/api/console/cards/{cid}/holds"),
                "late_disposition": self._console_get_in_browser(
                    f"/api/console/cards/{cid}/late-disposition"
                ),
                "export": self._console_get_in_browser(f"/api/console/cards/{cid}/export"),
            }
            # Routine disposed no-notice card before fold: ledger=404, notices=404, export=404.
            self.assertEqual(pre_fold_reads[label]["ledger"]["status"], 404)
            self.assertEqual(pre_fold_reads[label]["notices"]["status"], 404)
            self.assertEqual(pre_fold_reads[label]["export"]["status"], 404)
            self.assertEqual(pre_fold_reads[label]["holds"]["status"], 200)
            self.assertEqual(pre_fold_reads[label]["holds"]["body"]["overlay"], "none")
            self.assertEqual(pre_fold_reads[label]["holds"]["body"]["unserved"], [])
            self.assertEqual(pre_fold_reads[label]["holds"]["body"]["in_flight"], [])
            self.assertEqual(pre_fold_reads[label]["holds"]["body"]["open_tasks"], [])
            self.assertNotIn("appeal", pre_fold_reads[label]["holds"]["raw"].lower())
            self.assertEqual(pre_fold_reads[label]["late_disposition"]["status"], 200)
            self.assertEqual(
                pre_fold_reads[label]["late_disposition"]["body"]["base"],
                "closed_not_campus",
            )
            self.assertFalse(pre_fold_reads[label]["late_disposition"]["body"]["applicable"])
            self.assertEqual(
                pre_fold_reads[label]["late_disposition"]["body"]["capabilities"]["appeal"],
                "report_door",
            )
            self.assertNotIn(rec["appeal_id"], pre_fold_reads[label]["late_disposition"]["raw"])
            self.assertNotIn(HANDLING_OUTCOME, pre_fold_reads[label]["late_disposition"]["raw"])
            self.assertNotIn(CASE_B_REASON, pre_fold_reads[label]["late_disposition"]["raw"])

        queue_read = self._console_get_in_browser("/api/console/queue")
        self.assertEqual(queue_read["status"], 200)
        self.assertNotIn(CASE_B_REASON, queue_read["raw"])
        self.assertNotIn(HANDLING_OUTCOME, queue_read["raw"])

        stale_read = self._console_get_in_browser("/api/console/stale")
        self.assertEqual(stale_read["status"], 200)
        self.assertEqual(stale_read["body"]["tasks"], [])

        # Run `fold_staging` once (no appeal action!) to measure what `/ledger`
        # reveals EVEN AFTER the heartbeat worker folds staged events into `spine.events`.
        fold_result = fold_staging(self.admin, tenant_id=TENANT_ID)
        self.assertGreater(fold_result["sealed"], 0)

        post_fold_ledgers: dict[str, dict] = {}
        for label, rec in (("A", case_a), ("B", case_b), ("C", control_c)):
            cid = rec["card_id"]
            led = self._console_get_in_browser(f"/api/console/cards/{cid}/ledger")
            self.assertEqual(led["status"], 200)
            post_fold_ledgers[label] = led

        a_literals = [e["literal"] for e in post_fold_ledgers["A"]["body"]["entries"]]
        b_entries = post_fold_ledgers["B"]["body"]["entries"]
        b_literals = [e["literal"] for e in b_entries]
        c_literals = [e["literal"] for e in post_fold_ledgers["C"]["body"]["entries"]]

        self.assertNotIn("appeal.answered", a_literals)
        self.assertNotIn("appeal.answered", c_literals)
        self.assertIn("appeal.answered", b_literals)

        b_ans_entry = next(e for e in b_entries if e["literal"] == "appeal.answered")
        self.assertEqual(b_ans_entry["actor_type"], "human")
        self.assertEqual(b_ans_entry["actor_ref"], OPERATOR_HANDLE)
        self.assertEqual(b_ans_entry["actor_kind"], "seat")
        self.assertEqual(b_ans_entry["payload_keys"], ["appeal_id", "outcome", "reason"])
        # Payload VALUES are stripped by `console/ledger.py`: outcome, reason, and appeal_id are absent!
        self.assertNotIn(HANDLING_OUTCOME, post_fold_ledgers["B"]["raw"])
        self.assertNotIn(CASE_B_REASON, post_fold_ledgers["B"]["raw"])
        self.assertNotIn(case_b["appeal_id"], post_fold_ledgers["B"]["raw"])

        # Export remains 404 without a tenant checkpoint.
        post_fold_export_b = self._console_get_in_browser(
            f"/api/console/cards/{case_b['card_id']}/export"
        )
        self.assertEqual(post_fold_export_b["status"], 404)

        # Open Case B's card page in Chrome post-fold to verify what the mounted `Ledger` UI shows.
        self.chrome.navigate(f"http://127.0.0.1:{self.proxy.port}/console?card={case_b['card_id']}")
        self.chrome.poll(
            "document.querySelector('section.ledgrid .lentry') !== null",
            timeout=15.0,
            label="post-fold Ledger UI rendered for Case B card",
        )
        ledger_ui_text = self.chrome.eval_js(
            "(document.querySelector('section.ledgrid')?.textContent || '').trim()"
        )
        self.assertIn("appeal.answered", ledger_ui_text)
        self.assertIn(f"act of {OPERATOR_HANDLE}", ledger_ui_text)
        self.assertNotIn(HANDLING_OUTCOME, ledger_ui_text)
        self.assertNotIn(HANDLING_OUTCOME_LABEL, ledger_ui_text)
        self.assertNotIn(CASE_B_REASON, ledger_ui_text)
        self.assertNotIn(case_b["appeal_id"], ledger_ui_text)
        caseroom_text = self.chrome.eval_js(
            "(document.querySelector('section[aria-label=\"Notices\"]')?.textContent || "
            "document.querySelector('.caseroom')?.textContent || '').trim()"
        )

        # ── 6. Compare zero-cookie private receipts against saved DB records ─
        receipt_a_html = self._fetch_receipt_html(case_a["receipt"])
        receipt_b_html = self._fetch_receipt_html(case_b["receipt"])
        receipt_c_html = self._fetch_receipt_html(control_c["receipt"])

        self.assertIn(EXPECTED_HELD_SENTENCE, receipt_a_html)
        self.assertNotIn("Answered:", receipt_a_html)
        self.assertNotIn(OPERATOR_HANDLE, receipt_a_html)
        self.assertNotIn(CASE_A_REASON, receipt_a_html)

        self.assertIn(EXPECTED_ANSWERED_SENTENCE, receipt_b_html)
        self.assertNotIn(OPERATOR_HANDLE, receipt_b_html)
        self.assertNotIn(CASE_B_REASON, receipt_b_html)

        self.assertIn(EXPECTED_HELD_SENTENCE, receipt_c_html)
        self.assertNotIn("Answered:", receipt_c_html)
        self.assertNotIn(OPERATOR_HANDLE, receipt_c_html)

        db_a_final = self._db_appeal_state(case_a["appeal_id"])
        db_b_final = self._db_appeal_state(case_b["appeal_id"])
        db_c_final = self._db_appeal_state(control_c["appeal_id"])

        self.assertEqual(db_a_final["state"], "routed")
        self.assertIsNone(db_a_final["answer_class"])
        self.assertIsNone(db_a_final["answered_by"])
        self.assertEqual(db_a_final["staged_answered"], [])
        self.assertEqual(db_a_final["sealed_answered"], [])

        self.assertEqual(db_b_final["state"], "answered")
        self.assertEqual(db_b_final["answer_class"], HANDLING_OUTCOME)
        self.assertEqual(db_b_final["answered_by"], OPERATOR_HANDLE)
        self.assertEqual(len(db_b_final["staged_answered"]), 1)
        self.assertTrue(db_b_final["staged_answered"][0]["folded"])
        self.assertEqual(len(db_b_final["sealed_answered"]), 1)
        self.assertEqual(
            db_b_final["sealed_answered"][0],
            {
                "actor_type": "human",
                "actor_ref": OPERATOR_HANDLE,
                "payload": {
                    "appeal_id": case_b["appeal_id"],
                    "outcome": HANDLING_OUTCOME,
                    "reason": CASE_B_REASON,
                },
            },
        )

        self.assertEqual(db_c_final["state"], "routed")
        self.assertIsNone(db_c_final["answer_class"])
        self.assertIsNone(db_c_final["answered_by"])
        self.assertEqual(db_c_final["staged_answered"], [])
        self.assertEqual(db_c_final["sealed_answered"], [])

        # ── 7. Strict negative-boundary & zero-side-effect assertions ────────
        all_answer_posts = self.proxy.events_for_prefix("POST", "/api/console/appeals/", "/answer")
        self.assertEqual(len(all_answer_posts), 2)
        self.assertEqual(
            [(e["path"], e["mode"], e["server_received"], e["upstream_status"], e["reply_withheld"]) for e in all_answer_posts],
            [
                (case_a_path, "drop_pre_server", False, None, False),
                (case_b_path, "withhold_reply_post_commit", True, 200, True),
            ],
        )
        all_takeover_posts = self.proxy.events_for_prefix("POST", "/api/console/appeals/", "/take-over")
        self.assertEqual(all_takeover_posts, [])
        all_logins = self.proxy.events_for_prefix("POST", "/api/console/session/login")
        self.assertEqual(len(all_logins), 1)
        self.assertEqual(all_logins[0]["upstream_status"], 200)
        # Zero permission/access-boundary probes: the only 403s anywhere in the
        # session are ConsoleShell's own passive `<RecordRequests />` mount
        # (`GET /api/console/record-requests` for a non-shield seat, ConsoleShell.tsx:1925).
        unexpected_403 = [
            e for e in self.proxy.events
            if e["upstream_status"] == 403
            and not (e["method"] == "GET" and e["path"] == "/api/console/record-requests")
        ]
        self.assertEqual(unexpected_403, [])

        ai_runs_count = self.admin.execute("SELECT count(*) FROM spine.ai_runs").fetchone()[0]
        pages_count = self.admin.execute("SELECT count(*) FROM spine.pages").fetchone()[0]
        notices_count = self.admin.execute("SELECT count(*) FROM spine.notices").fetchone()[0]
        self.assertEqual(ai_runs_count, 0)
        self.assertEqual(pages_count, 0)
        self.assertEqual(notices_count, 0)

        # Print sanitized observation summary (zero raw receipt tokens / `/r/` paths).
        summary = {
            "chrome_version": self.chrome.version,
            "operator": OPERATOR_HANDLE,
            "outcome": HANDLING_OUTCOME,
            "initial_refresh_buttons": initial_dom["refreshButtons"],
            "initial_card_links": [r["cardLinks"] for r in initial_dom["rows"]],
            "case_a_after_drop": {
                "refused": row_a_1["refusedText"],
                "role": row_a_1["refusedRole"],
                "shownSaid": after_a_dom["shownSaid"],
                "activeElement": after_a_dom["activeElement"],
                "draft_intact": (row_a_1["outcome"], row_a_1["reason"]),
                "sibling_b_draft": (row_b_1["outcome"], row_b_1["reason"]),
                "sibling_c_draft": (row_c_1["outcome"], row_c_1["reason"]),
                "proxy": {k: a_proxy_posts[0][k] for k in ("mode", "server_received", "upstream_status", "reply_withheld")},
                "db": {k: db_a_after_a[k] for k in ("state", "answer_class", "answered_by")},
            },
            "case_b_after_withhold": {
                "refused": row_b_2["refusedText"],
                "matches_case_a_bytes": row_b_2["refusedText"] == row_a_1["refusedText"],
                "role": row_b_2["refusedRole"],
                "shownSaid": after_b_dom["shownSaid"],
                "activeElement": after_b_dom["activeElement"],
                "draft_intact": (row_b_2["outcome"], row_b_2["reason"]),
                "case_a_undisturbed": (row_a_2["outcome"], row_a_2["reason"], row_a_2["refusedText"]),
                "control_c_untouched": (row_c_2["outcome"], row_c_2["reason"], row_c_2["refusedText"]),
                "proxy": {k: b_proxy_posts[0][k] for k in ("mode", "server_received", "upstream_status", "reply_withheld")},
                "db": {k: db_b_after_b[k] for k in ("state", "answer_class", "answered_by")},
            },
            "after_single_reload": {
                "heading": after_reload_dom["heading"],
                "shownSaid": after_reload_dom["shownSaid"],
                "visible_order": [
                    "Case A" if r["appeal_id"] == case_a["appeal_id"]
                    else "Control C" if r["appeal_id"] == control_c["appeal_id"]
                    else r["appeal_id"]
                    for r in after_reload_dom["rows"]
                ],
                "case_a_draft_post_reload": (
                    rows_after_reload[case_a["appeal_id"]]["outcome"],
                    rows_after_reload[case_a["appeal_id"]]["reason"],
                ),
                "case_b_present": case_b["appeal_id"] in rows_after_reload,
                "control_c_draft_post_reload": (
                    rows_after_reload[control_c["appeal_id"]]["outcome"],
                    rows_after_reload[control_c["appeal_id"]]["reason"],
                ),
            },
            "console_reads_pre_fold": {
                label: {k: v["status"] for k, v in reads.items()}
                for label, reads in pre_fold_reads.items()
            },
            "console_queue_rows": len(queue_read["body"]["rows"]),
            "console_queue_total": queue_read["body"]["total"],
            "console_ledger_post_fold": {
                "A_literals": a_literals,
                "B_literals": b_literals,
                "C_literals": c_literals,
                "B_answered_entry_keys": sorted(b_ans_entry.keys()),
                "B_answered_payload_keys": b_ans_entry["payload_keys"],
                "B_export_status": post_fold_export_b["status"],
                "B_caseroom_text": caseroom_text[:160],
            },
            "counts": {
                "proxy_answer_posts": len(all_answer_posts),
                "server_answer_posts": sum(1 for e in all_answer_posts if e["server_received"]),
                "takeover_posts": len(all_takeover_posts),
                "logins": len(all_logins),
                "ai_runs": ai_runs_count,
                "pages": pages_count,
                "notices": notices_count,
                "chrome_network_failures": self.chrome.network_failures,
            },
        }
        print("\nREHEARSAL_SUMMARY=" + json.dumps(summary, sort_keys=True), flush=True)


if __name__ == "__main__":
    unittest.main()
