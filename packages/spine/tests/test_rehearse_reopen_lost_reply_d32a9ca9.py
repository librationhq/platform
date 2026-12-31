"""Standalone 3-case comparison witness for issue #3671
("Reopen when the response disappears"), pinned to main@d32a9ca9f3a584b1ee9c68adbe7fa5739f7caf60.

Runtime stack:
  - Isolated Docker PG18 container (`reopen-lost-reply-pg18`) on
    `pgvector/pgvector:pg18@sha256:38681dc6eaf55308e2a4c6de392d131652dcfac70e1263e35cd9b5ea3fe39782`,
    177/177 migrations, runtime role `spine_app` (`rolsuper=f`, `rolbypassrls=f`),
    FORCE RLS verified on all 82 non-global tables + unset-tenant fail-closed check.
  - Loopback `uvicorn` strictly as `spine_app` mounting the built Vite SPA
    (`/tmp/ux-review-ws/reopen-lost-reply-probes/dist`) via
    `packages.spine.api.app.mount_console`, fronted by `_LoopbackFaultProxy`.
  - Four isolated headless Chrome 159 CDP `BrowserContext`s
    (`member` zero-cookie, `r-okafor` [Op1], `dean-rivera` [Op2], `ops-lead` [Op3]).
  - Zero external calls, zero `spine.ai_runs`, fictional Meridian Ridge data only.
"""
from __future__ import annotations

import base64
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
import urllib.parse
import urllib.request

import psycopg

from db import apply_harness, bootstrap
from packages.spine.pii import non_fictional_pii
from packages.spine.store import fold

WORKTREE_ROOT = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = WORKTREE_ROOT / "db" / "migrations"
CONSOLE_SRC_DIR = WORKTREE_ROOT / "web" / "src" / "console"
SPA_DIST_DIR = pathlib.Path("/tmp/ux-review-ws/reopen-lost-reply-probes/dist")
PG_CONTAINER = "reopen-lost-reply-pg18"
PG_IMAGE = apply_harness.IMAGE
MERIDIAN_TENANT = "00000000-0000-4000-8000-000000000001"
SANDBOX_PASSWORD = "meridian-sandbox"
SPINE_APP_PASSWORD = "reopen-lost-reply-spine-app"
SESSION_SECRET = "reopen-lost-reply-session-secret-meridian"
RECEIPT_KEY = "reopen-lost-reply-receipt-key-meridian"
CHROME_MAC_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DOCKER_FALLBACK_PATH = "/Applications/Docker.app/Contents/Resources/bin/docker"

_APPLY_SCRIPT = r"""
PATH=/usr/lib/postgresql/$PG_MAJOR/bin:$PATH
limit=$1; shift
d=$(mktemp -d /var/tmp/migrations.XXXXXX) || exit
trap 'rm -rf "$d"' EXIT
i=0
for size in "$@"; do head -c "$size" >"$d/$i"; i=$((i+1)); done
cat >"$d/$i"
[ "$(cd "$d" && stat -c %s $(seq 0 $i))" = "$(printf '%s\n' "$@" 0)" ] || {
  echo "migration byte size mismatch" >&2; exit 1; }
i=0
for size in "$@"; do
  echo begun
  timeout "$limit" psql -U postgres -v ON_ERROR_STOP=1 -q <"$d/$i" >/dev/null 2>"$d/err" || {
    rc=$?
    cat "$d/err" >&2
    exit $rc; }
  i=$((i+1))
done
echo done
"""


def _docker_bin() -> str:
    found = shutil.which("docker")
    if found:
        return found
    if pathlib.Path(DOCKER_FALLBACK_PATH).is_file():
        return DOCKER_FALLBACK_PATH
    raise RuntimeError("docker binary not found")


def _chrome_bin() -> str:
    if pathlib.Path(CHROME_MAC_PATH).is_file():
        return CHROME_MAC_PATH
    for name in ("google-chrome", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("Chrome 159 binary not found")


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _run_cmd(
    args: list[str],
    *,
    stdin: bytes | None = None,
    timeout: int = 120,
    check: bool = True,
) -> subprocess.CompletedProcess[bytes]:
    proc = subprocess.run(
        args,
        input=stdin,
        capture_output=True,
        timeout=timeout,
        check=False,
    )
    if check and proc.returncode != 0:
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        out = proc.stdout.decode("utf-8", errors="replace").strip()
        raise RuntimeError(
            f"command failed (rc={proc.returncode}): {' '.join(args[:5])}: {err or out}"
        )
    return proc


def _apply_sql_batch(
    docker: str, container: str, files: list[tuple[bytes, str]]
) -> None:
    if not files:
        return
    proc = _run_cmd(
        [
            docker,
            "exec",
            "-i",
            container,
            "sh",
            "-c",
            _APPLY_SCRIPT,
            "sh",
            "120",
            *[str(len(src)) for src, _ in files],
        ],
        stdin=b"".join(src for src, _ in files),
        timeout=300,
        check=False,
    )
    words = len(proc.stdout.split())
    if proc.returncode != 0 or words <= len(files):
        labels = ["delivery: ", *[lbl for _, lbl in files], "after last: "]
        label = labels[min(words, len(labels) - 1)]
        err = proc.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"{label}{err or f'exit {proc.returncode}'}")


def _initialize_pg18_container(docker: str, container: str, pg_port: int) -> None:
    _run_cmd([docker, "rm", "-f", "-v", container], check=False, timeout=60)
    _run_cmd(
        [
            docker,
            "run",
            "-d",
            "--name",
            container,
            "-e",
            "POSTGRES_PASSWORD=test",
            "-p",
            f"127.0.0.1:{pg_port}:5432",
            PG_IMAGE,
            "-c",
            "max_connections=150",
        ],
        timeout=180,
    )
    deadline = time.monotonic() + 60.0
    while time.monotonic() < deadline:
        probe = _run_cmd(
            [docker, "exec", container, "pg_isready", "-h", "127.0.0.1", "-U", "postgres"],
            check=False,
            timeout=15,
        )
        if probe.returncode == 0:
            break
        time.sleep(0.25)
    else:
        raise RuntimeError("PG18 container did not become ready within 60s")

    migrations = sorted(MIGRATIONS_DIR.glob("[0-9]*.sql"))
    captured = bootstrap.capture(migrations, ledger_mode="placeholder")
    prior45: str | None = None
    batch: list[tuple[bytes, str]] = []
    for mig in captured.migrations:
        if mig.version == "0046" and captured.bridge is not None:
            _apply_sql_batch(docker, container, batch)
            batch = []
            bridge = captured.bridge
            br = _run_cmd(
                [
                    docker,
                    "exec",
                    "-i",
                    container,
                    "psql",
                    "-U",
                    "postgres",
                    "-v",
                    "ON_ERROR_STOP=1",
                    "-qtA",
                ],
                stdin=bridge.source,
                timeout=120,
            )
            receipt = bridge.committed_receipt(br.stdout)
            prior45 = receipt["prior45_sha"]
            bridge.checked_notice(br.stderr)
        if mig.version == "0047":
            batch.append((bootstrap.PRE47, "pre0047 check: "))
        batch.append((mig.source, f"{mig.name}: "))
        if mig.version == "0046" and prior45 is not None:
            batch.append((bootstrap.ledger_guard(prior45), "ledger_guard: "))
    _apply_sql_batch(docker, container, batch)


class _LoopbackFaultProxy:
    """Labeled loopback TCP fault proxy sitting in front of loopback uvicorn.

    Every browser request crosses this proxy. When armed for a specific
    `(method, path)` in one of two deterministic modes:
      - `drop_before_upstream`: sends TCP RST to client before opening an
        upstream connection (0 bytes reach uvicorn; 0 DB writes).
      - `drop_after_upstream_200`: forwards full request to uvicorn, reads
        uvicorn's complete committed HTTP response (verifying 200), then sends
        TCP RST to client without returning any response bytes.
    """

    def __init__(self, upstream_port: int) -> None:
        self.upstream_port = upstream_port
        self._lock = threading.Lock()
        self._armed: dict[str, object] | None = None
        self.fault_events: list[dict[str, object]] = []
        self.traffic_log: list[dict[str, object]] = []
        self._stop_event = threading.Event()
        self._server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._server.bind(("127.0.0.1", 0))
        self.port = int(self._server.getsockname()[1])
        self._server.listen(64)
        self._server.settimeout(0.25)
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        try:
            self._server.close()
        except OSError:
            pass
        self._thread.join(timeout=5.0)

    def arm(self, *, label: str, mode: str, method: str, path: str) -> None:
        with self._lock:
            self._armed = {
                "label": label,
                "mode": mode,
                "method": method.upper(),
                "path": path,
                "consumed": False,
            }

    def disarm(self) -> None:
        with self._lock:
            self._armed = None

    def _accept_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                client_sock, _addr = self._server.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            worker = threading.Thread(
                target=self._handle_client, args=(client_sock,), daemon=True
            )
            worker.start()

    @staticmethod
    def _reset_socket(sock: socket.socket) -> None:
        try:
            sock.setsockopt(
                socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0)
            )
        except OSError:
            pass
        try:
            sock.close()
        except OSError:
            pass

    @staticmethod
    def _read_http_request(
        sock: socket.socket,
    ) -> tuple[str, str, bytes, bytes] | None:
        buf = bytearray()
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(8192)
            if not chunk:
                return None
            buf.extend(chunk)
        head_end = buf.index(b"\r\n\r\n")
        head_bytes = bytes(buf[:head_end])
        body_buf = bytearray(buf[head_end + 4 :])
        lines = head_bytes.split(b"\r\n")
        req_line = lines[0].decode("latin1")
        parts = req_line.split(" ", 2)
        if len(parts) < 2:
            return None
        method, target = parts[0].upper(), parts[1]
        content_length = 0
        chunked = False
        for hdr_line in lines[1:]:
            if b":" not in hdr_line:
                continue
            name, val = hdr_line.split(b":", 1)
            lname = name.strip().lower()
            lval = val.strip().lower()
            if lname == b"content-length":
                content_length = int(lval)
            elif lname == b"transfer-encoding" and b"chunked" in lval:
                chunked = True
        if chunked:
            decoded_body = bytearray()
            raw = body_buf
            while True:
                while b"\r\n" not in raw:
                    more = sock.recv(8192)
                    if not more:
                        break
                    raw.extend(more)
                idx = raw.index(b"\r\n")
                size_hex = bytes(raw[:idx]).split(b";", 1)[0].strip()
                size = int(size_hex, 16)
                del raw[: idx + 2]
                if size == 0:
                    while len(raw) < 2:
                        more = sock.recv(8192)
                        if not more:
                            break
                        raw.extend(more)
                    break
                while len(raw) < size + 2:
                    more = sock.recv(8192)
                    if not more:
                        break
                    raw.extend(more)
                decoded_body.extend(raw[:size])
                del raw[: size + 2]
            body_bytes = bytes(decoded_body)
            filtered = [lines[0]]
            for hdr_line in lines[1:]:
                if b":" in hdr_line:
                    lname = hdr_line.split(b":", 1)[0].strip().lower()
                    if lname in (b"transfer-encoding", b"connection", b"content-length"):
                        continue
                filtered.append(hdr_line)
            filtered.append(f"Content-Length: {len(body_bytes)}".encode("latin1"))
            filtered.append(b"Connection: close")
            return method, target, b"\r\n".join(filtered) + b"\r\n\r\n", body_bytes

        while len(body_buf) < content_length:
            chunk = sock.recv(8192)
            if not chunk:
                break
            body_buf.extend(chunk)
        body_bytes = bytes(body_buf[:content_length])
        filtered = [lines[0]]
        for hdr_line in lines[1:]:
            if b":" in hdr_line:
                lname = hdr_line.split(b":", 1)[0].strip().lower()
                if lname == b"connection":
                    continue
            filtered.append(hdr_line)
        filtered.append(b"Connection: close")
        return method, target, b"\r\n".join(filtered) + b"\r\n\r\n", body_bytes

    def _forward_to_upstream(self, raw_request: bytes) -> bytes:
        with socket.create_connection(("127.0.0.1", self.upstream_port), timeout=15.0) as up:
            up.settimeout(15.0)
            up.sendall(raw_request)
            resp = bytearray()
            while True:
                chunk = up.recv(16384)
                if not chunk:
                    break
                resp.extend(chunk)
            return bytes(resp)

    @staticmethod
    def _ensure_connection_close(resp: bytes) -> bytes:
        sep = resp.find(b"\r\n\r\n")
        if sep < 0:
            return resp
        head = resp[:sep]
        if b"\r\nconnection:" in head.lower():
            return resp
        return head + b"\r\nConnection: close" + resp[sep:]

    @staticmethod
    def _parse_response_meta(resp: bytes) -> tuple[int, str]:
        sep = resp.find(b"\r\n\r\n")
        head = resp[:sep] if sep >= 0 else resp
        body = resp[sep + 4 :] if sep >= 0 else b""
        first_line = head.split(b"\r\n", 1)[0].decode("latin1", errors="replace")
        parts = first_line.split(" ", 2)
        status = int(parts[1]) if len(parts) >= 2 and parts[1].isdigit() else 0
        return status, body.decode("utf-8", errors="replace")

    def _take_armed_rule(self, method: str, target: str) -> dict[str, object] | None:
        path_only = target.split("?", 1)[0]
        with self._lock:
            rule = self._armed
            if (
                rule is not None
                and not rule["consumed"]
                and rule["method"] == method
                and rule["path"] == path_only
            ):
                rule["consumed"] = True
                return dict(rule)
        return None

    def _handle_client(self, client_sock: socket.socket) -> None:
        client_sock.settimeout(15.0)
        try:
            parsed = self._read_http_request(client_sock)
            if parsed is None:
                client_sock.close()
                return
            method, target, head_bytes, body_bytes = parsed
            raw_req = head_bytes + body_bytes
            rule = self._take_armed_rule(method, target)
            if rule is not None and rule["mode"] == "drop_before_upstream":
                with self._lock:
                    self.fault_events.append(
                        {
                            "label": rule["label"],
                            "mode": rule["mode"],
                            "method": method,
                            "path": target,
                            "upstream_bytes_sent": 0,
                            "upstream_status": None,
                            "upstream_body": None,
                            "client_bytes_sent": 0,
                            "action": "rst_before_upstream",
                        }
                    )
                self._reset_socket(client_sock)
                return

            resp_bytes = self._forward_to_upstream(raw_req)
            status_code, body_text = self._parse_response_meta(resp_bytes)
            if rule is not None and rule["mode"] == "drop_after_upstream_200":
                with self._lock:
                    self.fault_events.append(
                        {
                            "label": rule["label"],
                            "mode": rule["mode"],
                            "method": method,
                            "path": target,
                            "upstream_bytes_sent": len(raw_req),
                            "upstream_status": status_code,
                            "upstream_body": body_text,
                            "client_bytes_sent": 0,
                            "action": "rst_after_upstream_200",
                        }
                    )
                self._reset_socket(client_sock)
                return

            out_bytes = self._ensure_connection_close(resp_bytes)
            client_sock.sendall(out_bytes)
            with self._lock:
                self.traffic_log.append(
                    {"method": method, "path": target, "status": status_code}
                )
            try:
                client_sock.shutdown(socket.SHUT_WR)
            except OSError:
                pass
            client_sock.close()
        except OSError:
            try:
                client_sock.close()
            except OSError:
                pass


class _CdpWebSocket:
    """Minimal pure-stdlib RFC 6455 loopback WebSocket client for Chrome CDP."""

    def __init__(self, ws_url: str, timeout: float = 30.0) -> None:
        parsed = urllib.parse.urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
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
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self._sock.sendall(req)
        resp = bytearray()
        while b"\r\n\r\n" not in resp:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise RuntimeError("CDP WebSocket handshake closed unexpectedly")
            resp.extend(chunk)
        sep = resp.index(b"\r\n\r\n")
        status_line = bytes(resp[:sep]).split(b"\r\n", 1)[0].decode("latin1")
        if " 101 " not in status_line:
            raise RuntimeError(f"CDP WebSocket handshake rejected: {status_line}")
        self._rx_buf = bytearray(resp[sep + 4 :])

    def close(self) -> None:
        try:
            self._sock.close()
        except OSError:
            pass

    def _recv_exact(self, n: int) -> bytes:
        while len(self._rx_buf) < n:
            chunk = self._sock.recv(65536)
            if not chunk:
                raise RuntimeError("CDP WebSocket closed while reading frame")
            self._rx_buf.extend(chunk)
        out = bytes(self._rx_buf[:n])
        del self._rx_buf[:n]
        return out

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        header = bytearray([0x80 | (opcode & 0x0F)])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        mask = secrets.token_bytes(4)
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

    def send_text(self, text: str) -> None:
        self._send_frame(0x1, text.encode("utf-8"))

    def recv_text(self) -> str:
        fragments: list[bytes] = []
        while True:
            b1, b2 = self._recv_exact(2)
            fin = bool(b1 & 0x80)
            opcode = b1 & 0x0F
            masked = bool(b2 & 0x80)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask = self._recv_exact(4) if masked else b""
            payload = self._recv_exact(length)
            if masked:
                payload = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
            if opcode == 0x9:
                self._send_frame(0xA, payload)
                continue
            if opcode == 0xA:
                continue
            if opcode == 0x8:
                raise RuntimeError("CDP WebSocket closed by browser")
            if opcode in (0x1, 0x2, 0x0):
                fragments.append(payload)
                if fin:
                    return b"".join(fragments).decode("utf-8")


class _CdpBrowser:
    """Headless Chrome 159 launcher and multi-context CDP session driver."""

    def __init__(self) -> None:
        self.debug_port = _free_loopback_port()
        self.user_data_dir = tempfile.mkdtemp(prefix="reopen-lost-reply-chrome-")
        self.chrome_bin = _chrome_bin()
        self.proc = subprocess.Popen(
            [
                self.chrome_bin,
                "--headless=new",
                f"--remote-debugging-port={self.debug_port}",
                "--remote-debugging-address=127.0.0.1",
                f"--user-data-dir={self.user_data_dir}",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-gpu",
                "--use-mock-keychain",
                "--password-store=basic",
                "--disable-background-networking",
                "--disable-component-update",
                "--disable-sync",
                "--metrics-recording-only",
                "--no-pings",
                "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        version_info = self._wait_for_devtools()
        self.browser_version = str(version_info.get("Browser", ""))
        self.ws = _CdpWebSocket(str(version_info["webSocketDebuggerUrl"]))
        self._next_id = 0
        self._events: list[dict[str, object]] = []
        self._contexts: list[str] = []

    def _wait_for_devtools(self) -> dict[str, object]:
        url = f"http://127.0.0.1:{self.debug_port}/json/version"
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(url, timeout=2.0) as resp:
                    if resp.status == 200:
                        return json.loads(resp.read().decode("utf-8"))
            except OSError:
                time.sleep(0.15)
        raise RuntimeError("Headless Chrome DevTools endpoint did not start in time")

    def send(
        self,
        method: str,
        params: dict[str, object] | None = None,
        *,
        session_id: str | None = None,
    ) -> dict[str, object]:
        self._next_id += 1
        cmd_id = self._next_id
        payload: dict[str, object] = {"id": cmd_id, "method": method}
        if params is not None:
            payload["params"] = params
        if session_id is not None:
            payload["sessionId"] = session_id
        self.ws.send_text(json.dumps(payload))
        while True:
            msg = json.loads(self.ws.recv_text())
            if msg.get("id") == cmd_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})
            self._events.append(msg)

    def _pop_event(self, session_id: str, method: str) -> dict[str, object] | None:
        for idx, ev in enumerate(self._events):
            if ev.get("sessionId") == session_id and ev.get("method") == method:
                return self._events.pop(idx)
        return None

    def clear_events(self, session_id: str, method: str) -> None:
        self._events = [
            ev
            for ev in self._events
            if not (ev.get("sessionId") == session_id and ev.get("method") == method)
        ]

    def wait_for_event(
        self, session_id: str, method: str, timeout: float = 20.0
    ) -> dict[str, object]:
        hit = self._pop_event(session_id, method)
        if hit is not None:
            return hit
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            msg = json.loads(self.ws.recv_text())
            if msg.get("sessionId") == session_id and msg.get("method") == method:
                return msg
            self._events.append(msg)
        raise RuntimeError(f"Timed out waiting for CDP event {method}")

    def create_actor_context(self) -> tuple[str, str]:
        ctx = self.send("Target.createBrowserContext", {"disposeOnDetach": True})
        ctx_id = str(ctx["browserContextId"])
        self._contexts.append(ctx_id)
        tgt = self.send(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": ctx_id},
        )
        att = self.send(
            "Target.attachToTarget",
            {"targetId": str(tgt["targetId"]), "flatten": True},
        )
        sid = str(att["sessionId"])
        self.send("Page.enable", {}, session_id=sid)
        self.send("Runtime.enable", {}, session_id=sid)
        self.send("Network.enable", {}, session_id=sid)
        return ctx_id, sid

    def navigate(self, session_id: str, url: str) -> None:
        self.clear_events(session_id, "Page.loadEventFired")
        self.send("Page.navigate", {"url": url}, session_id=session_id)
        self.wait_for_event(session_id, "Page.loadEventFired")

    def reload(self, session_id: str) -> None:
        self.clear_events(session_id, "Page.loadEventFired")
        self.send("Page.reload", {"ignoreCache": True}, session_id=session_id)
        self.wait_for_event(session_id, "Page.loadEventFired")

    def eval_js(self, session_id: str, expression: str):
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": expression,
                "awaitPromise": True,
                "returnByValue": True,
            },
            session_id=session_id,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_until(
        self, session_id: str, predicate_js: str, timeout: float = 15.0
    ) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            val = self.eval_js(session_id, predicate_js)
            if val:
                return
            time.sleep(0.05)
        raise RuntimeError(f"Timed out waiting for DOM predicate: {predicate_js[:120]}")

    def context_cookies(self, ctx_id: str, session_id: str) -> list[dict[str, object]]:
        res = self.send(
            "Storage.getCookies",
            {"browserContextId": ctx_id},
        )
        storage_cookies = list(res.get("cookies", []))
        net_res = self.send("Network.getCookies", {}, session_id=session_id)
        net_cookies = list(net_res.get("cookies", []))
        return storage_cookies or net_cookies

    def close(self) -> None:
        for ctx_id in reversed(self._contexts):
            try:
                self.send("Target.disposeBrowserContext", {"browserContextId": ctx_id})
            except Exception:
                pass
        try:
            self.ws.close()
        except Exception:
            pass
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=8)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=5)
        shutil.rmtree(self.user_data_dir, ignore_errors=True)


class TestRehearseReopenLostReplyD32a9ca9(unittest.TestCase):
    """Short decisive 3-case comparison for reopen when the response disappears."""

    docker: str
    pg_port: int
    uvicorn_port: int
    admin_dsn: str
    app_dsn: str
    uvicorn_proc: subprocess.Popen[bytes] | None = None
    uvicorn_log: pathlib.Path | None = None
    proxy: _LoopbackFaultProxy | None = None
    browser: _CdpBrowser | None = None
    base_url: str
    actors: dict[str, tuple[str, str]]

    @classmethod
    def setUpClass(cls) -> None:
        if not (SPA_DIST_DIR / "index.html").is_file():
            raise RuntimeError(
                f"Built Vite SPA missing at {SPA_DIST_DIR}; build before running."
            )
        cls.docker = _docker_bin()
        cls.pg_port = _free_loopback_port()
        cls.uvicorn_port = _free_loopback_port()
        cls.admin_dsn = f"postgresql://postgres:test@127.0.0.1:{cls.pg_port}/postgres"
        cls.app_dsn = (
            f"postgresql://spine_app:{SPINE_APP_PASSWORD}"
            f"@127.0.0.1:{cls.pg_port}/postgres"
        )
        cls.actors = {}
        try:
            _initialize_pg18_container(cls.docker, PG_CONTAINER, cls.pg_port)
            with psycopg.connect(cls.admin_dsn, autocommit=True) as conn:
                conn.execute(
                    f"ALTER ROLE spine_app LOGIN PASSWORD '{SPINE_APP_PASSWORD}'"
                )

            cls.proxy = _LoopbackFaultProxy(cls.uvicorn_port)
            cls.proxy.start()
            cls.base_url = f"http://127.0.0.1:{cls.proxy.port}"

            uvicorn_env = os.environ.copy()
            uvicorn_env["SPINE_DATABASE_URL"] = cls.app_dsn
            uvicorn_env["SPINE_TENANT_ID"] = MERIDIAN_TENANT
            uvicorn_env["SPINE_SESSION_SECRET"] = SESSION_SECRET
            uvicorn_env["SPINE_RECEIPT_KEY"] = RECEIPT_KEY
            uvicorn_env["PYTHONPATH"] = str(WORKTREE_ROOT)
            uvicorn_code = (
                "import pathlib, uvicorn; "
                "from packages.spine.api import app as m; "
                f"m.mount_console(m.app, pathlib.Path({str(SPA_DIST_DIR)!r})); "
                f"uvicorn.run(m.app, host='127.0.0.1', port={cls.uvicorn_port}, "
                "log_level='warning')"
            )
            fd, log_path = tempfile.mkstemp(prefix="reopen-lost-reply-uvicorn-", suffix=".log")
            os.close(fd)
            cls.uvicorn_log = pathlib.Path(log_path)
            log_fh = cls.uvicorn_log.open("wb")
            try:
                cls.uvicorn_proc = subprocess.Popen(
                    [sys.executable, "-B", "-c", uvicorn_code],
                    cwd=str(WORKTREE_ROOT),
                    env=uvicorn_env,
                    stdout=log_fh,
                    stderr=subprocess.STDOUT,
                )
            finally:
                log_fh.close()

            deadline = time.monotonic() + 20.0
            while time.monotonic() < deadline:
                if cls.uvicorn_proc.poll() is not None:
                    detail = cls.uvicorn_log.read_text(encoding="utf-8", errors="replace")
                    raise RuntimeError(f"uvicorn exited early: {detail}")
                try:
                    with urllib.request.urlopen(
                        f"{cls.base_url}/healthz", timeout=2.0
                    ) as resp:
                        if resp.status == 200:
                            break
                except OSError:
                    time.sleep(0.15)
            else:
                raise RuntimeError("uvicorn did not answer /healthz through proxy")

            cls.browser = _CdpBrowser()
            for actor_name in ("member", "op1", "op2", "op3"):
                cls.actors[actor_name] = cls.browser.create_actor_context()
        except BaseException:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls) -> None:
        if cls.browser is not None:
            cls.browser.close()
            cls.browser = None
        if cls.proxy is not None:
            cls.proxy.stop()
            cls.proxy = None
        if cls.uvicorn_proc is not None:
            if cls.uvicorn_proc.poll() is None:
                cls.uvicorn_proc.terminate()
                try:
                    cls.uvicorn_proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    cls.uvicorn_proc.kill()
                    cls.uvicorn_proc.wait(timeout=5)
            cls.uvicorn_proc = None
        if cls.uvicorn_log is not None:
            try:
                cls.uvicorn_log.unlink(missing_ok=True)
            except OSError:
                pass
            cls.uvicorn_log = None
        if hasattr(cls, "docker"):
            _run_cmd(
                [cls.docker, "rm", "-f", "-v", PG_CONTAINER],
                check=False,
                timeout=60,
            )

    def _app_conn(self, *, tenant: str | None = MERIDIAN_TENANT) -> psycopg.Connection:
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        if tenant is not None:
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant,))
        else:
            conn.execute("RESET app.tenant_id")
        return conn

    def _sign_in_operator(self, actor_key: str, handle: str, expected_name: str) -> None:
        _ctx_id, sid = self.actors[actor_key]
        self.browser.navigate(sid, f"{self.base_url}/console")
        self.browser.wait_until(
            sid, "Boolean(document.querySelector('#op-handle') && document.querySelector('#op-password'))"
        )
        self.browser.eval_js(
            sid,
            f"""(() => {{
              const setVal = (sel, val) => {{
                const el = document.querySelector(sel);
                const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
                setter.call(el, val);
                el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                el.dispatchEvent(new Event('change', {{ bubbles: true }}));
              }};
              setVal('#op-handle', {json.dumps(handle)});
              setVal('#op-password', {json.dumps(SANDBOX_PASSWORD)});
              document.querySelector('section.signin button[type="submit"]').click();
              return true;
            }})()""",
        )
        self.browser.wait_until(
            sid,
            f"""(() => {{
              const meta = document.querySelector('.mast .meta');
              const appeals = document.querySelector('section[aria-label="Open appeals"]');
              return Boolean(meta && meta.textContent.includes({json.dumps(expected_name)}) && appeals);
            }})()""",
        )
        whoami = self._browser_fetch(actor_key, "/api/console/session/whoami")
        self.assertEqual(whoami["status"], 200)
        self.assertEqual(whoami["json"]["handle"], handle)

    def _browser_fetch(
        self,
        actor_key: str,
        path: str,
        *,
        method: str = "GET",
        body: dict[str, object] | None = None,
    ) -> dict[str, object]:
        _ctx_id, sid = self.actors[actor_key]
        opts: dict[str, object] = {"method": method, "credentials": "same-origin"}
        if body is not None:
            opts["headers"] = {"Content-Type": "application/json"}
            opts["body"] = json.dumps(body)
        return self.browser.eval_js(
            sid,
            f"""(async () => {{
              try {{
                const r = await fetch({json.dumps(path)}, {json.dumps(opts)});
                const text = await r.text();
                let parsed = null;
                try {{ parsed = JSON.parse(text); }} catch {{ parsed = null; }}
                const headers = {{}};
                for (const [k, v] of r.headers.entries()) {{
                  headers[k.toLowerCase()] = v;
                }}
                return {{ ok: r.ok, status: r.status, text, json: parsed, headers, error: null }};
              }} catch (err) {{
                return {{
                  ok: false,
                  status: null,
                  text: null,
                  json: null,
                  headers: null,
                  error: {{
                    name: err && err.name ? String(err.name) : typeof err,
                    message: err && err.message ? String(err.message) : String(err),
                  }},
                }};
              }}
            }})()""",
        )

    def _wait_console_home_settled(self, sid: str) -> None:
        self.browser.wait_until(
            sid,
            """(() => {
              const appeals = document.querySelector('section[aria-label="Open appeals"]');
              const storm = document.querySelector('section[aria-label="The queue — Screen 2, storm"]');
              return Boolean(
                appeals && appeals.textContent.trim().length > 0
                && storm && storm.textContent.trim().length > 0
              );
            })()""",
        )

    def _wait_console_card_settled(self, sid: str, card_id: str) -> None:
        self.browser.wait_until(
            sid,
            f"""(() => {{
              const cr = document.querySelector('section.caseroom[data-card-id={json.dumps(card_id)}]');
              const holds = document.querySelector('section[aria-label="What holds this card open"]');
              const late = document.querySelector('section[aria-label="Late disposition facts"] details');
              const led = document.querySelector('section.ledgrid');
              return Boolean(
                cr && cr.textContent.trim().length > 0
                && holds && holds.textContent.trim().length > 0
                && late
                && led && led.textContent.trim().length > 0
              );
            }})()""",
        )

    def _read_console_home_dom(self, sid: str) -> dict[str, object]:
        return self.browser.eval_js(
            sid,
            """(async () => {
              const raf = () => new Promise((resolve) => requestAnimationFrame(() => resolve()));
              const appealsSec = document.querySelector('section[aria-label="Open appeals"]');
              const stormSec = document.querySelector('section[aria-label="The queue — Screen 2, storm"]');
              const appealRows = [];
              for (const el of (appealsSec ? appealsSec.querySelectorAll('article.esc') : [])) {
                const appealId = (el.querySelector('.escwho')?.textContent || '').trim();
                const sel = el.querySelector('select');
                let caveatAfterWrong = null;
                if (sel) {
                  const prev = sel.value;
                  const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set;
                  setter.call(sel, 'handling_was_wrong');
                  sel.dispatchEvent(new Event('change', { bubbles: true }));
                  await raf();
                  await raf();
                  caveatAfterWrong = (el.querySelector(`#appeal-caveat-${appealId}`)?.textContent || '').trim() || null;
                  setter.call(sel, prev);
                  sel.dispatchEvent(new Event('change', { bubbles: true }));
                  await raf();
                }
                const links = [...el.querySelectorAll('a')].map((a) => ({
                  text: (a.textContent || '').trim(),
                  href: a.getAttribute('href'),
                }));
                appealRows.push({
                  appeal_id: appealId,
                  kicker: (el.querySelector('.esckick')?.textContent || '').trim(),
                  meta: (el.querySelector('.escmeta')?.textContent || '').trim(),
                  text: (el.innerText || '').trim(),
                  links,
                  has_answer_select: Boolean(sel),
                  caveat_when_handling_was_wrong: caveatAfterWrong,
                });
              }
              const stormRows = [...(stormSec ? stormSec.querySelectorAll('.card.esccard') : [])].map((el) => ({
                kicker: (el.querySelector('.esckick')?.textContent || '').trim(),
                who: (el.querySelector('.escwho')?.textContent || '').trim(),
                why: (el.querySelector('.escwhy')?.textContent || '').trim(),
                meta: (el.querySelector('.escmeta')?.textContent || '').trim(),
                links: [...el.querySelectorAll('a')].map((a) => ({
                  text: (a.textContent || '').trim(),
                  href: a.getAttribute('href'),
                })),
              }));
              return {
                appeals_text: appealsSec ? appealsSec.innerText.trim() : '',
                appeal_rows: appealRows,
                storm_text: stormSec ? stormSec.innerText.trim() : '',
                storm_rows: stormRows,
              };
            })()""",
        )

    def _read_console_card_dom(self, sid: str) -> dict[str, object]:
        return self.browser.eval_js(
            sid,
            """(async () => {
              const raf = () => new Promise((resolve) => requestAnimationFrame(() => resolve()));
              const cr = document.querySelector('section.caseroom');
              const holds = document.querySelector('section[aria-label="What holds this card open"]');
              const lateSec = document.querySelector('section[aria-label="Late disposition facts"]');
              const lateDetails = lateSec ? lateSec.querySelector('details') : null;
              const lateInitiallyOpen = lateDetails ? Boolean(lateDetails.open) : null;
              const lateSummary = lateDetails ? (lateDetails.querySelector('summary')?.textContent || '').trim() : '';
              if (lateDetails && !lateDetails.open) {
                lateDetails.querySelector('summary')?.click();
                await raf();
              }
              const lateExpandedText = lateDetails ? lateDetails.innerText.trim() : '';
              const noticeActSec = document.querySelector('section[aria-label="Card and notice actions"]');
              const workActSec = document.querySelector('section[aria-label="Card work actions"]');
              const ledSec = document.querySelector('section.ledgrid');
              const ledEntries = [...(ledSec ? ledSec.querySelectorAll('article.lentry') : [])].map((el) => ({
                headline: (el.querySelector('h4')?.textContent || '').trim(),
                who: (el.querySelector('.who')?.textContent || '').trim(),
                time: el.querySelector('time')?.getAttribute('datetime') || '',
                sealchip: (el.querySelector('.sealchip')?.textContent || '').trim(),
              }));
              const exportLink = ledSec ? ledSec.querySelector('a.sealbtn') : null;
              return {
                caseroom_text: cr ? cr.innerText.trim() : '',
                holds_text: holds ? holds.innerText.trim() : '',
                late_initially_open: lateInitiallyOpen,
                late_summary: lateSummary,
                late_expanded_text: lateExpandedText,
                notice_actions_text: noticeActSec ? noticeActSec.innerText.trim() : '',
                work_actions_has_reopen: Boolean(workActSec && /reopen/i.test(workActSec.innerText || '')),
                ledger_head: (ledSec?.querySelector('.lhead')?.innerText || '').trim(),
                ledger_entries: ledEntries,
                ledger_export_href: exportLink ? exportLink.getAttribute('href') : null,
              };
            })()""",
        )

    def _inspect_member_receipt(self, receipt: str) -> dict[str, object]:
        ctx_id, sid = self.actors["member"]
        url = f"{self.base_url}/r/{receipt}"
        self.browser.navigate(sid, url)
        self.browser.wait_until(sid, "Boolean(document.querySelector('h1'))")
        dom = self.browser.eval_js(
            sid,
            """(() => ({
              title: document.title,
              heading: (document.querySelector('h1')?.textContent || '').trim(),
              paragraphs: [...document.querySelectorAll('p')].map((p) => p.innerText.trim()),
              text: document.body.innerText.trim(),
              html: document.documentElement.outerHTML,
              has_contest_form: Boolean(document.querySelector('form textarea#why')),
              document_cookie: document.cookie,
            }))()""",
        )
        fetched = self._browser_fetch("member", f"/r/{receipt}")
        cookies = self.browser.context_cookies(ctx_id, sid)
        return {
            "status": fetched["status"],
            "headers": fetched["headers"],
            "raw_html": fetched["text"],
            "dom": dom,
            "cookies": cookies,
        }

    def test_01_runtime_stack_rls_and_no_ui_reopen_boundary(self) -> None:
        self.assertIn("159.", self.browser.browser_version)

        # Verify 0 UI controls in web/src/console/ invoke /api/console/cards/{id}/reopen
        reopen_ui_callers: list[str] = []
        for path in sorted(CONSOLE_SRC_DIR.glob("*.ts*")):
            if ".test." in path.name:
                continue
            text = path.read_text(encoding="utf-8")
            if "/reopen" in text:
                reopen_ui_callers.append(path.name)
        self.assertEqual(reopen_ui_callers, [])

        # Verify 177/177 migrations, spine_app non-superuser/non-bypassrls, and
        # FORCE RLS across all 82 non-global tables + unset-tenant fail-closed.
        with psycopg.connect(self.admin_dsn, autocommit=True) as admin_conn:
            mig_count = admin_conn.execute(
                "SELECT count(*) FROM spine.schema_migrations"
            ).fetchone()[0]
            self.assertEqual(mig_count, 177)

            role_row = admin_conn.execute(
                "SELECT rolsuper, rolbypassrls, rolcanlogin "
                "FROM pg_roles WHERE rolname = 'spine_app'"
            ).fetchone()
            self.assertEqual(role_row, (False, False, True))

            rls_rows = admin_conn.execute(
                "SELECT n.nspname || '.' || c.relname, c.relrowsecurity, "
                "c.relforcerowsecurity, "
                "(SELECT count(*) FROM pg_policies p "
                "  WHERE p.schemaname = n.nspname AND p.tablename = c.relname) "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname NOT LIKE 'pg\\_%' "
                "  AND n.nspname <> 'information_schema' "
                "  AND c.relkind IN ('r', 'p')"
            ).fetchall()
            non_global = [r for r in rls_rows if r[0] not in apply_harness.GLOBALS]
            self.assertEqual(len(non_global), 82)
            violations = [
                r for r in non_global if not (r[1] and r[2] and r[3] >= 1)
            ]
            self.assertEqual(violations, [])

        # Verify unset-tenant fail-closed strictly as spine_app
        with self._app_conn(tenant=None) as unset_conn:
            self.assertEqual(
                unset_conn.execute("SELECT current_user").fetchone()[0],
                "spine_app",
            )
            self.assertEqual(
                unset_conn.execute("SELECT count(*) FROM spine.operators").fetchone()[0],
                0,
            )
            self.assertEqual(
                unset_conn.execute("SELECT count(*) FROM spine.cards").fetchone()[0],
                0,
            )
            self.assertEqual(
                unset_conn.execute("SELECT count(*) FROM spine.reports").fetchone()[0],
                0,
            )
            self.assertEqual(
                unset_conn.execute("SELECT count(*) FROM spine.appeals").fetchone()[0],
                0,
            )

        with self._app_conn(tenant=MERIDIAN_TENANT) as tenant_conn:
            self.assertEqual(
                tenant_conn.execute("SELECT count(*) FROM spine.operators").fetchone()[0],
                5,
            )

    def test_02_three_case_reopen_lost_reply_comparison(self) -> None:
        # Sign in Op1 (r-okafor), Op2 (dean-rivera), Op3 (ops-lead) in separate
        # isolated Chrome BrowserContexts; keep member zero-cookie.
        self._sign_in_operator("op1", "r-okafor", "R. Okafor")
        self._sign_in_operator("op2", "dean-rivera", "Dean Rivera")
        self._sign_in_operator("op3", "ops-lead", "Operations Lead")

        member_ctx, member_sid = self.actors["member"]
        self.browser.navigate(member_sid, f"{self.base_url}/")
        self.assertEqual(self.browser.context_cookies(member_ctx, member_sid), [])

        case_specs = {
            "A": {
                "reporter_ref": "member-a@example.edu",
                "report_text": (
                    "Case A: Loose handrail bracket on Aspen Hall second-floor "
                    "stairwell landing near room 204."
                ),
                "not_campus_reason": "Case A initial review: marked outside campus scope.",
                "contest_text": (
                    "Case A contest: Aspen Hall is a Meridian Ridge building and "
                    "campus facilities maintains that stairwell."
                ),
                "reopen_reason": "Case A reopen: Aspen Hall confirmed on Meridian Ridge campus.",
            },
            "B": {
                "reporter_ref": "member-b@example.edu",
                "report_text": (
                    "Case B: Flickering corridor fixture on Cedar Hall first-floor "
                    "east hallway near room 112."
                ),
                "not_campus_reason": "Case B initial review: marked outside campus scope.",
                "contest_text": (
                    "Case B contest: Cedar Hall is a Meridian Ridge building and "
                    "campus facilities maintains that corridor."
                ),
                "reopen_reason": "Case B reopen: Cedar Hall confirmed on Meridian Ridge campus.",
            },
            "C": {
                "reporter_ref": "member-c@example.edu",
                "report_text": (
                    "Case C: Sticking interior door latch at Birch Commons study "
                    "lounge north entrance."
                ),
                "not_campus_reason": "Case C initial review: marked outside campus scope.",
                "contest_text": (
                    "Case C contest: Birch Commons is a Meridian Ridge building and "
                    "campus facilities maintains that door."
                ),
                "reopen_reason": "Case C reopen: Birch Commons confirmed on Meridian Ridge campus.",
            },
        }
        for spec in case_specs.values():
            for field_val in spec.values():
                self.assertEqual(non_fictional_pii(field_val), [])

        cases: dict[str, dict[str, str]] = {}
        for label, spec in case_specs.items():
            # 1. Member submits calm web report (zero-cookie)
            rep = self._browser_fetch(
                "member",
                "/api/reports",
                method="POST",
                body={
                    "reporter_ref": spec["reporter_ref"],
                    "content_text": spec["report_text"],
                },
            )
            self.assertEqual(rep["status"], 200)
            self.assertEqual(rep["json"]["disposition"], "admitted")
            self.assertFalse(rep["json"]["emergency_redirect"])
            card_id = str(rep["json"]["card_id"])
            report_id = str(rep["json"]["report_id"])
            receipt = str(rep["json"]["receipt"])
            self.assertEqual(len(receipt), 43)

            # 2. Op1 (r-okafor) closes card as closed_not_campus
            disp = self._browser_fetch(
                "op1",
                f"/api/console/cards/{card_id}/not-campus",
                method="POST",
                body={"reason": spec["not_campus_reason"]},
            )
            self.assertEqual(disp["status"], 200)
            self.assertEqual(disp["json"]["disposed"], "not_campus")

            # 3. Member opens private receipt & submits Challenge 1 via HTML form
            self.browser.navigate(member_sid, f"{self.base_url}/r/{receipt}")
            self.browser.wait_until(
                member_sid, "Boolean(document.querySelector('form textarea#why'))"
            )
            pre_contest_text = self.browser.eval_js(
                member_sid, "document.body.innerText.trim()"
            )
            self.assertIn(
                "Your report is not something the campus can act on.",
                pre_contest_text,
            )
            self.assertIn(
                "If you think that is wrong, say why in the form below.",
                pre_contest_text,
            )
            self.browser.clear_events(member_sid, "Page.loadEventFired")
            self.browser.eval_js(
                member_sid,
                f"""(() => {{
                  const ta = document.querySelector('textarea#why');
                  ta.value = {json.dumps(spec["contest_text"])};
                  document.querySelector('form button[type="submit"]').click();
                  return true;
                }})()""",
            )
            self.browser.wait_for_event(member_sid, "Page.loadEventFired")
            post_contest_text = self.browser.eval_js(
                member_sid, "document.body.innerText.trim()"
            )
            self.assertIn(
                "You said this was wrong. A named human holds that.",
                post_contest_text,
            )
            self.assertEqual(self.browser.context_cookies(member_ctx, member_sid), [])

            cases[label] = {
                "card_id": card_id,
                "report_id": report_id,
                "receipt": receipt,
            }

        # Fold setup events so every case starts at the realistic steady state
        # with a verified 4-entry sealed ledger before the reopen trigger.
        with self._app_conn() as app_conn:
            setup_fold = fold.fold_staging(app_conn, tenant_id=MERIDIAN_TENANT)
            self.assertEqual(setup_fold["quarantined"], 0)
            self.assertGreaterEqual(setup_fold["sealed"], 12)

        # Op2 loads /console and verifies all 3 Challenge 1 rows auto-routed to dean-rivera
        _op2_ctx, op2_sid = self.actors["op2"]
        self.browser.navigate(op2_sid, f"{self.base_url}/console")
        self._wait_console_home_settled(op2_sid)
        baseline_appeals = self._browser_fetch("op2", "/api/console/appeals")
        self.assertEqual(baseline_appeals["status"], 200)
        appeals_by_card = {
            row["card_id"]: row for row in baseline_appeals["json"]["appeals"]
        }
        for label, info in cases.items():
            row = appeals_by_card[info["card_id"]]
            info["appeal_id"] = row["appeal_id"]
            self.assertEqual(row["state"], "routed")
            self.assertEqual(row["held_by"], "dean-rivera")
            self.assertTrue(row["this_seat"]["may_answer"])
            self.assertFalse(row["this_seat"]["may_take_over"])

        baseline_home_dom = self._read_console_home_dom(op2_sid)
        self.assertEqual(baseline_home_dom["storm_text"], "no cards waiting")
        self.assertEqual(len(baseline_home_dom["appeal_rows"]), 3)

        # ── CONSTRUCTED BOUNDARY REOPEN TRIGGERS (NEVER REPEATED) ────────────
        # Because web/src/console/ has 0 UI buttons invoking POST .../reopen,
        # the authenticated in-browser fetch through _LoopbackFaultProxy is the
        # explicit constructed trigger step at that boundary.

        # Case A: Lost after commitment (proxy forwards -> uvicorn 200 -> RST to browser)
        self.proxy.arm(
            label="Case A",
            mode="drop_after_upstream_200",
            method="POST",
            path=f"/api/console/cards/{cases['A']['card_id']}/reopen",
        )
        res_a = self._browser_fetch(
            "op2",
            f"/api/console/cards/{cases['A']['card_id']}/reopen",
            method="POST",
            body={"reason": case_specs["A"]["reopen_reason"]},
        )
        self.proxy.disarm()
        self.assertIsNone(res_a["status"])
        self.assertIsNotNone(res_a["error"])
        self.assertEqual(res_a["error"]["name"], "TypeError")
        self.assertIn("Failed to fetch", res_a["error"]["message"])

        # Case B: Lost before reaching service (proxy RSTs before opening upstream)
        self.proxy.arm(
            label="Case B",
            mode="drop_before_upstream",
            method="POST",
            path=f"/api/console/cards/{cases['B']['card_id']}/reopen",
        )
        res_b = self._browser_fetch(
            "op2",
            f"/api/console/cards/{cases['B']['card_id']}/reopen",
            method="POST",
            body={"reason": case_specs["B"]["reopen_reason"]},
        )
        self.proxy.disarm()
        self.assertIsNone(res_b["status"])
        self.assertIsNotNone(res_b["error"])
        self.assertEqual(res_b["error"]["name"], "TypeError")
        self.assertIn("Failed to fetch", res_b["error"]["message"])
        # Browser sees the exact same network error class & message in A and B
        self.assertEqual(res_a["error"], res_b["error"])

        # Case C: Eligible colleague Op3 (ops-lead) reopens cleanly (200 OK)
        res_c = self._browser_fetch(
            "op3",
            f"/api/console/cards/{cases['C']['card_id']}/reopen",
            method="POST",
            body={"reason": case_specs["C"]["reopen_reason"]},
        )
        self.assertEqual(res_c["status"], 200)
        self.assertEqual(res_c["json"]["base"], "reopened_for_correction")
        self.assertEqual(res_c["json"]["prior_terminal"], "closed_not_campus")
        self.assertEqual(res_c["json"]["reopened_by"], "ops-lead")

        # Verify fault proxy telemetry for Case A and Case B
        self.assertEqual(len(self.proxy.fault_events), 2)
        fault_a, fault_b = self.proxy.fault_events
        self.assertEqual(fault_a["label"], "Case A")
        self.assertEqual(fault_a["upstream_status"], 200)
        self.assertGreater(fault_a["upstream_bytes_sent"], 0)
        self.assertEqual(fault_a["client_bytes_sent"], 0)
        fault_a_json = json.loads(str(fault_a["upstream_body"]))
        self.assertEqual(fault_a_json["base"], "reopened_for_correction")
        self.assertEqual(fault_a_json["reopened_by"], "dean-rivera")
        self.assertEqual(fault_b["label"], "Case B")
        self.assertEqual(fault_b["upstream_bytes_sent"], 0)
        self.assertIsNone(fault_b["upstream_status"])
        self.assertEqual(fault_b["client_bytes_sent"], 0)

        # Verify PG18 DB state pre-fold
        with self._app_conn() as app_conn:
            db_cards = {}
            for label, info in cases.items():
                row = app_conn.execute(
                    "SELECT base, prior_terminal FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (MERIDIAN_TENANT, info["card_id"]),
                ).fetchone()
                db_cards[label] = {"base": row[0], "prior_terminal": row[1]}
            self.assertEqual(
                db_cards["A"],
                {"base": "reopened_for_correction", "prior_terminal": "closed_not_campus"},
            )
            self.assertEqual(
                db_cards["B"],
                {"base": "closed_not_campus", "prior_terminal": None},
            )
            self.assertEqual(
                db_cards["C"],
                {"base": "reopened_for_correction", "prior_terminal": "closed_not_campus"},
            )
            staged_reopens = app_conn.execute(
                "SELECT card_id::text, folded, payload->'_actor'->>'ref', payload->>'reason' "
                "FROM spine.event_staging WHERE tenant_id = %s AND literal = 'card.reopened'",
                (MERIDIAN_TENANT,),
            ).fetchall()
            staged_map = {
                cid: {"folded": fl, "actor": act, "reason": rsn}
                for cid, fl, act, rsn in staged_reopens
            }
            self.assertEqual(len(staged_map), 2)
            self.assertEqual(
                staged_map[cases["A"]["card_id"]],
                {
                    "folded": False,
                    "actor": "dean-rivera",
                    "reason": case_specs["A"]["reopen_reason"],
                },
            )
            self.assertNotIn(cases["B"]["card_id"], staged_map)
            self.assertEqual(
                staged_map[cases["C"]["card_id"]],
                {
                    "folded": False,
                    "actor": "ops-lead",
                    "reason": case_specs["C"]["reopen_reason"],
                },
            )

        # ── OBSERVATION 1: IMMEDIATE (PRE-RELOAD, PRE-FOLD) ON Op2's /console ─
        immediate_home_dom = self._read_console_home_dom(op2_sid)
        self.assertEqual(immediate_home_dom["storm_text"], "no cards waiting")
        self.assertEqual(len(immediate_home_dom["appeal_rows"]), 3)

        # ── OBSERVATION 2: FRESH VISIT (Page.reload) + /console?card= PRE-FOLD ─
        self.browser.reload(op2_sid)
        self._wait_console_home_settled(op2_sid)
        prefold_home_dom = self._read_console_home_dom(op2_sid)
        prefold_appeals_api = self._browser_fetch("op2", "/api/console/appeals")
        prefold_queue_api = self._browser_fetch("op2", "/api/console/queue")
        self.assertEqual(prefold_appeals_api["status"], 200)
        self.assertEqual(prefold_queue_api["status"], 200)

        # Storm (queue) shows A & C as reopened_for_correction with Open card link; B absent
        prefold_queue_by_card = {
            r["card_id"]: r for r in prefold_queue_api["json"]["rows"]
        }
        self.assertIn(cases["A"]["card_id"], prefold_queue_by_card)
        self.assertNotIn(cases["B"]["card_id"], prefold_queue_by_card)
        self.assertIn(cases["C"]["card_id"], prefold_queue_by_card)
        self.assertEqual(
            prefold_queue_by_card[cases["A"]["card_id"]]["base"],
            "reopened_for_correction",
        )
        self.assertEqual(
            prefold_queue_by_card[cases["C"]["card_id"]]["base"],
            "reopened_for_correction",
        )
        self.assertEqual(len(prefold_home_dom["storm_rows"]), 2)
        for srow in prefold_home_dom["storm_rows"]:
            self.assertEqual(srow["who"], "reopened_for_correction · not_run")
            self.assertNotIn("dean-rivera", srow["who"] + srow["meta"] + srow["kicker"])
            self.assertNotIn("ops-lead", srow["who"] + srow["meta"] + srow["kicker"])
            self.assertEqual(len(srow["links"]), 1)

        # Appeals DOM & JSON are indistinguishable across A, B, C; no Open card link on calm rows;
        # handling_was_wrong caveat still claims reopen is required first on A, B, and C.
        prefold_appeal_dom_by_id = {
            r["appeal_id"]: r for r in prefold_home_dom["appeal_rows"]
        }
        prefold_appeal_api_by_id = {
            r["appeal_id"]: r for r in prefold_appeals_api["json"]["appeals"]
        }
        for label in ("A", "B", "C"):
            aid = cases[label]["appeal_id"]
            arow = prefold_appeal_dom_by_id[aid]
            aapi = prefold_appeal_api_by_id[aid]
            self.assertEqual(arow["kicker"], "open appeal · held by you")
            self.assertEqual(arow["links"], [])
            self.assertTrue(arow["has_answer_select"])
            self.assertEqual(
                arow["caveat_when_handling_was_wrong"],
                "Recording that handling was wrong requires the report to be "
                "reopened for correction first from the card.",
            )
            self.assertEqual(aapi["state"], "routed")
            self.assertEqual(aapi["held_by"], "dean-rivera")
            self.assertTrue(aapi["this_seat"]["may_answer"])
            self.assertNotIn("base", aapi)
            self.assertNotIn("reopened_by", aapi)
            self.assertNotIn("prior_terminal", aapi)

        prefold_cards: dict[str, dict[str, object]] = {}
        prefold_receipts: dict[str, dict[str, object]] = {}
        for label in ("A", "B", "C"):
            cid = cases[label]["card_id"]
            self.browser.navigate(op2_sid, f"{self.base_url}/console?card={cid}")
            self._wait_console_card_settled(op2_sid, cid)
            dom = self._read_console_card_dom(op2_sid)

            bare_card = self._browser_fetch("op2", f"/api/console/cards/{cid}")
            notices = self._browser_fetch("op2", f"/api/console/cards/{cid}/notices")
            holds = self._browser_fetch("op2", f"/api/console/cards/{cid}/holds")
            late = self._browser_fetch("op2", f"/api/console/cards/{cid}/late-disposition")
            ledger = self._browser_fetch("op2", f"/api/console/cards/{cid}/ledger")
            evidence = self._browser_fetch("op2", f"/api/console/cards/{cid}/evidence")
            export_res = self._browser_fetch("op2", f"/api/console/cards/{cid}/export")

            self.assertEqual(bare_card["status"], 404)
            self.assertEqual(notices["status"], 404)
            self.assertEqual(holds["status"], 200)
            self.assertEqual(late["status"], 200)
            self.assertEqual(ledger["status"], 200)
            self.assertEqual(evidence["status"], 200)
            self.assertEqual(evidence["json"], [])
            self.assertEqual(export_res["status"], 404)

            # CaseRoom shows flat 404 refusal identically on all 3 (no notice drafted)
            self.assertIn("✕ no case", dom["caseroom_text"])
            self.assertIn("no notice record is readable", dom["caseroom_text"])
            # LateDisposition starts collapsed
            self.assertFalse(dom["late_initially_open"])
            self.assertEqual(dom["late_summary"], "Late completion is not available.")
            self.assertFalse(dom["work_actions_has_reopen"])

            # PRE-FOLD Ledger has ONLY the 4 prior sealed events (ZERO card.reopened!)
            led_literals = [e["literal"] for e in ledger["json"]["entries"]]
            self.assertEqual(
                led_literals,
                [
                    "report.received",
                    "report.dispositioned",
                    "appeal.opened",
                    "appeal.routed",
                ],
            )
            self.assertEqual(
                [e["headline"] for e in dom["ledger_entries"]],
                [
                    "Case opened",
                    "report.dispositioned",
                    "appeal.opened",
                    "appeal.routed",
                ],
            )
            self.assertEqual(
                [e["who"] for e in dom["ledger_entries"]],
                [
                    "act of member",
                    "act of r-okafor",
                    "act of member",
                    "by appeal.route · a system job",
                ],
            )
            # Zero reopen actor or reason appears anywhere in card surfaces/APIs pre-fold
            combined_prefold = json.dumps(
                {
                    "dom": dom,
                    "holds": holds["json"],
                    "late": late["json"],
                    "ledger": ledger["json"],
                }
            )
            self.assertNotIn("dean-rivera", combined_prefold)
            self.assertNotIn("ops-lead", combined_prefold)
            self.assertNotIn(case_specs[label]["reopen_reason"], combined_prefold)

            if label in ("A", "C"):
                self.assertEqual(
                    holds["json"]["correction_holds"],
                    [
                        {
                            "correction_event_id": None,
                            "notice_id": None,
                            "reason": "returns_to_triage",
                            "people": 0,
                        }
                    ],
                )
                self.assertIn("returns_to_triage", dom["holds_text"])
                self.assertEqual(late["json"]["base"], "reopened_for_correction")
                self.assertIn("reopened_for_correction", dom["late_expanded_text"])
            else:
                self.assertEqual(holds["json"]["correction_holds"], [])
                self.assertIn("Nothing holds this card open", dom["holds_text"])
                self.assertEqual(late["json"]["base"], "closed_not_campus")
                self.assertIn("closed_not_campus", dom["late_expanded_text"])

            prefold_cards[label] = {
                "dom": dom,
                "bare_card_status": bare_card["status"],
                "notices_status": notices["status"],
                "holds": holds["json"],
                "late_base": late["json"]["base"],
                "ledger_literals": led_literals,
                "export_status": export_res["status"],
            }
            prefold_receipts[label] = self._inspect_member_receipt(cases[label]["receipt"])

        # Pre-fold: Case A and Case C are structurally identical on every Op2 card screen
        self.assertEqual(
            prefold_cards["A"]["holds"]["correction_holds"],
            prefold_cards["C"]["holds"]["correction_holds"],
        )
        self.assertEqual(prefold_cards["A"]["late_base"], prefold_cards["C"]["late_base"])
        self.assertEqual(
            prefold_cards["A"]["ledger_literals"],
            prefold_cards["C"]["ledger_literals"],
        )
        self.assertEqual(
            prefold_cards["A"]["dom"]["holds_text"],
            prefold_cards["C"]["dom"]["holds_text"],
        )
        self.assertEqual(
            prefold_cards["A"]["dom"]["late_expanded_text"],
            prefold_cards["C"]["dom"]["late_expanded_text"],
        )
        # Pre-fold member receipts: A and C are byte-for-byte identical; B stays closed_not_campus
        self.assertEqual(
            prefold_receipts["A"]["raw_html"],
            prefold_receipts["C"]["raw_html"],
        )
        self.assertNotEqual(
            prefold_receipts["A"]["raw_html"],
            prefold_receipts["B"]["raw_html"],
        )

        # ── RUN fold.fold_staging (POST-FOLD PHASE) ──────────────────────────
        with self._app_conn() as app_conn:
            post_fold = fold.fold_staging(app_conn, tenant_id=MERIDIAN_TENANT)
            self.assertEqual(post_fold["quarantined"], 0)
            self.assertGreaterEqual(post_fold["sealed"], 2)
            sealed_reopens = app_conn.execute(
                "SELECT card_id::text, actor_type, actor_ref, payload "
                "FROM spine.events WHERE tenant_id = %s AND literal = 'card.reopened'",
                (MERIDIAN_TENANT,),
            ).fetchall()
            sealed_map = {
                cid: {"actor_type": at, "actor_ref": ar, "payload": pl}
                for cid, at, ar, pl in sealed_reopens
            }
            self.assertEqual(len(sealed_map), 2)
            self.assertEqual(sealed_map[cases["A"]["card_id"]]["actor_ref"], "dean-rivera")
            self.assertEqual(
                sealed_map[cases["A"]["card_id"]]["payload"],
                {
                    "prior_terminal": "closed_not_campus",
                    "reason": case_specs["A"]["reopen_reason"],
                },
            )
            self.assertNotIn(cases["B"]["card_id"], sealed_map)
            self.assertEqual(sealed_map[cases["C"]["card_id"]]["actor_ref"], "ops-lead")
            self.assertEqual(
                sealed_map[cases["C"]["card_id"]]["payload"],
                {
                    "prior_terminal": "closed_not_campus",
                    "reason": case_specs["C"]["reopen_reason"],
                },
            )

        # ── OBSERVATION 3: FRESH VISIT (POST-FOLD) ON /console AND /console?card=
        self.browser.navigate(op2_sid, f"{self.base_url}/console")
        self._wait_console_home_settled(op2_sid)
        postfold_home_dom = self._read_console_home_dom(op2_sid)
        postfold_appeals_api = self._browser_fetch("op2", "/api/console/appeals")
        self.assertEqual(postfold_appeals_api["status"], 200)
        # Appeals STILL unchanged across A, B, C post-fold
        postfold_appeal_dom_by_id = {
            r["appeal_id"]: r for r in postfold_home_dom["appeal_rows"]
        }
        for label in ("A", "B", "C"):
            arow = postfold_appeal_dom_by_id[cases[label]["appeal_id"]]
            self.assertEqual(arow["kicker"], "open appeal · held by you")
            self.assertEqual(arow["links"], [])
            self.assertEqual(
                arow["caveat_when_handling_was_wrong"],
                "Recording that handling was wrong requires the report to be "
                "reopened for correction first from the card.",
            )

        postfold_cards: dict[str, dict[str, object]] = {}
        postfold_receipts: dict[str, dict[str, object]] = {}
        for label in ("A", "B", "C"):
            cid = cases[label]["card_id"]
            self.browser.navigate(op2_sid, f"{self.base_url}/console?card={cid}")
            self._wait_console_card_settled(op2_sid, cid)
            dom = self._read_console_card_dom(op2_sid)
            ledger = self._browser_fetch("op2", f"/api/console/cards/{cid}/ledger")
            export_res = self._browser_fetch("op2", f"/api/console/cards/{cid}/export")
            self.assertEqual(ledger["status"], 200)
            self.assertEqual(export_res["status"], 404)

            self.assertIn("✕ no case", dom["caseroom_text"])
            self.assertFalse(dom["late_initially_open"])
            if label in ("A", "C"):
                self.assertIn("returns_to_triage", dom["holds_text"])
                self.assertIn("reopened_for_correction", dom["late_expanded_text"])
            else:
                self.assertIn("Nothing holds this card open", dom["holds_text"])
                self.assertIn("closed_not_campus", dom["late_expanded_text"])

            entries = ledger["json"]["entries"]
            reopen_entries = [e for e in entries if e["literal"] == "card.reopened"]
            if label == "A":
                self.assertEqual(len(entries), 5)
                self.assertEqual(len(reopen_entries), 1)
                re_entry = reopen_entries[0]
                self.assertEqual(re_entry["actor_type"], "human")
                self.assertEqual(re_entry["actor_kind"], "seat")
                self.assertEqual(re_entry["actor_ref"], "dean-rivera")
                self.assertEqual(
                    re_entry["payload_keys"], ["prior_terminal", "reason"]
                )
                self.assertNotIn("payload", re_entry)
                self.assertEqual(dom["ledger_entries"][-1]["headline"], "card.reopened")
                self.assertEqual(dom["ledger_entries"][-1]["who"], "act of dean-rivera")
                self.assertNotIn(
                    case_specs["A"]["reopen_reason"], json.dumps(dom) + json.dumps(ledger["json"])
                )
            elif label == "B":
                self.assertEqual(len(entries), 4)
                self.assertEqual(reopen_entries, [])
                self.assertEqual(
                    [e["headline"] for e in dom["ledger_entries"]],
                    [
                        "Case opened",
                        "report.dispositioned",
                        "appeal.opened",
                        "appeal.routed",
                    ],
                )
            else:
                self.assertEqual(len(entries), 5)
                self.assertEqual(len(reopen_entries), 1)
                re_entry = reopen_entries[0]
                self.assertEqual(re_entry["actor_type"], "human")
                self.assertEqual(re_entry["actor_kind"], "seat")
                self.assertEqual(re_entry["actor_ref"], "ops-lead")
                self.assertEqual(
                    re_entry["payload_keys"], ["prior_terminal", "reason"]
                )
                self.assertNotIn("payload", re_entry)
                self.assertEqual(dom["ledger_entries"][-1]["headline"], "card.reopened")
                self.assertEqual(dom["ledger_entries"][-1]["who"], "act of ops-lead")
                self.assertNotIn(
                    case_specs["C"]["reopen_reason"], json.dumps(dom) + json.dumps(ledger["json"])
                )

            postfold_cards[label] = {
                "ledger_head": dom["ledger_head"],
                "ledger_entries_dom": dom["ledger_entries"],
                "ledger_entries_api": entries,
                "ledger_export_href": dom["ledger_export_href"],
                "export_status": export_res["status"],
                "export_detail": export_res["json"]["detail"],
            }
            postfold_receipts[label] = self._inspect_member_receipt(cases[label]["receipt"])

        # ── VERIFY MEMBER PRIVATE RECEIPT ACROSS A, B, C ─────────────────────
        for label in ("A", "B", "C"):
            rcpt = postfold_receipts[label]
            self.assertEqual(rcpt["status"], 200)
            self.assertEqual(rcpt["cookies"], [])
            self.assertEqual(rcpt["dom"]["document_cookie"], "")
            self.assertEqual(rcpt["headers"].get("referrer-policy"), "no-referrer")
            self.assertEqual(rcpt["headers"].get("x-content-type-options"), "nosniff")
            self.assertEqual(rcpt["headers"].get("cache-control"), "no-store")
            self.assertEqual(rcpt["raw_html"], prefold_receipts[label]["raw_html"])
            text = rcpt["dom"]["text"]
            self.assertIn("You said this was wrong. A named human holds that.", text)
            self.assertNotIn("dean-rivera", text)
            self.assertNotIn("ops-lead", text)
            self.assertNotIn("r-okafor", text)
            self.assertNotIn(case_specs[label]["reopen_reason"], text)
            if label in ("A", "C"):
                self.assertIn(
                    "Your report was opened again. We do not know yet what happens next.",
                    text,
                )
                self.assertIn("You do not need to report it again.", text)
                self.assertNotIn(
                    "Your report is not something the campus can act on.", text
                )
            else:
                self.assertIn(
                    "Your report is not something the campus can act on.", text
                )
                self.assertNotIn("Your report was opened again.", text)
                self.assertNotIn("You do not need to report it again.", text)
                self.assertNotIn(
                    "If you think that is wrong, say why in the form below.", text
                )

        # Member sees byte-for-byte identical HTML & visible text for Case A and Case C
        self.assertEqual(
            postfold_receipts["A"]["raw_html"], postfold_receipts["C"]["raw_html"]
        )
        self.assertEqual(
            postfold_receipts["A"]["dom"]["text"], postfold_receipts["C"]["dom"]["text"]
        )

        # Verify 0 ai_runs and exactly 2 total reopen writes (never repeated)
        with self._app_conn() as app_conn:
            self.assertEqual(
                app_conn.execute("SELECT count(*) FROM spine.ai_runs").fetchone()[0],
                0,
            )
            self.assertEqual(
                app_conn.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND literal = 'card.reopened'",
                    (MERIDIAN_TENANT,),
                ).fetchone()[0],
                2,
            )

        summary = {
            "chrome_version": self.browser.browser_version,
            "cases": cases,
            "fault_events": self.proxy.fault_events,
            "browser_errors": {"A": res_a["error"], "B": res_b["error"]},
            "prefold_home_storm_rows": prefold_home_dom["storm_rows"],
            "prefold_cards": {
                k: {
                    "bare_card_status": v["bare_card_status"],
                    "notices_status": v["notices_status"],
                    "holds_correction_holds": v["holds"]["correction_holds"],
                    "holds_text": v["dom"]["holds_text"],
                    "late_initially_open": v["dom"]["late_initially_open"],
                    "late_summary": v["dom"]["late_summary"],
                    "late_base": v["late_base"],
                    "late_expanded_text": v["dom"]["late_expanded_text"],
                    "caseroom_text": v["dom"]["caseroom_text"],
                    "ledger_literals": v["ledger_literals"],
                    "export_status": v["export_status"],
                }
                for k, v in prefold_cards.items()
            },
            "postfold_cards": {
                k: {
                    "ledger_head": v["ledger_head"],
                    "ledger_entries_dom": v["ledger_entries_dom"],
                    "export_status": v["export_status"],
                    "export_detail": v["export_detail"],
                }
                for k, v in postfold_cards.items()
            },
            "member_receipts": {
                k: {
                    "status": v["status"],
                    "headers": v["headers"],
                    "paragraphs": v["dom"]["paragraphs"],
                    "cookies": v["cookies"],
                }
                for k, v in postfold_receipts.items()
            },
        }
        print("\n=== REOPEN_LOST_REPLY_3CASE_SUMMARY ===")
        print(json.dumps(summary, indent=2, default=str))
        print("=== END_REOPEN_LOST_REPLY_3CASE_SUMMARY ===", flush=True)


if __name__ == "__main__":
    unittest.main()
