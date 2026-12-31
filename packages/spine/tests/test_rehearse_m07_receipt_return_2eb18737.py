"""Independent M07 private-receipt reading on commit 2eb18737:
"did the person need to file again?"

Executes a live, zero-mock browser + HTTP + PostgreSQL 18 rehearsal of the
private receipt door (`GET /r/{receipt}` and `POST /r/{receipt}`) on verified
green main commit `2eb187379d5caf3d000f4b429306fbb0bae116cd` (tree
`8f9f3744014d0e532f24b2f64e2cd461330fae05`), anchored to M07 in
`exchange/DERIVED-FLOORS-PACKET-r2.md#L134`:
"Contest a disposition: inspect the disposition and reason, open its
appeal/correction path and preserve context on return".

Environment & safety boundaries:
- Isolated PG18 container (dedicated name & ephemeral loopback port; torn down
  in class cleanup) running all migrations + pre-0046 bootstrap.
- App server (`uvicorn`) connects strictly as `spine_app` (`rolsuper=false`,
  `rolbypassrls=false`, `FORCE ROW LEVEL SECURITY` verified live).
- AI/model and external transports strictly OFF (`0` `spine.ai_runs`,
  `0` `spine.delivery_projections` verified throughout).
- Headless Chrome 159 via raw CDP on loopback only (`0` non-loopback requests,
  disarmed `tel:` and external navigation with `0` call activations).
- Isolated fictional data only (Meridian Ridge synthetic campus, `@example.edu`,
  dialable fictional roster numbers `+12015550171` / `+12015550172`).
- Headless desktop browser evidence ONLY: zero human-study, physical-device,
  assistive-technology, or speech-input credit is claimed.
"""
from __future__ import annotations

import base64
import hashlib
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
import time
import unittest
import urllib.parse
import urllib.request
from typing import Any

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import httpx  # noqa: E402
import psycopg  # noqa: E402

from db import bootstrap  # noqa: E402
from packages.spine import worker  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

# ── Fictional campus & operator constants (Meridian Ridge synthetic seed) ───
TENANT_ID = db_util.TENANT  # 00000000-0000-4000-8000-000000000001
OPERATOR_PASSWORD = "meridian-sandbox"
SEAT_DEAN = "dean-rivera"
SEAT_OKAFOR = "r-okafor"
SEAT_OPS = "ops-lead"
ROSTER_PRIMARY_EP = "+12015550171"
ROSTER_BACKUP_EP = "+12015550172"
APP_ROLE_PASSWORD = "m07_fictional_app_pw"
SESSION_SECRET = "m07-fictional-session-secret-2eb18737"
RECEIPT_KEY = "m07-fictional-receipt-key-2eb18737"

# ── Exact product strings pinned for live verification ──────────────────────
SAFETY_LINE = "If this is an emergency, call 911 or campus safety now."
PAGE_TITLE = "Report status"
NOT_SEATED_MARK = "DRAFT — not seated"
SHELL_MARK = "DRAFT, not locked"
HELD_TEXT = "You said this was wrong. A named human holds that."
UNHELD_TEXT = "You said this was wrong."
NOT_CAMPUS_SEATED = "Your report is not something the campus can act on."
NOT_CAMPUS_FORM_PROMPT = (
    "If you think that is wrong, say why in the form below."
)
REOPENED_TEXT = (
    "Your report was opened again. We do not know yet what happens next."
)
NO_NEED_AGAIN = "You do not need to report it again."
REENTERED_TRIAGE_TEXT = (
    "Your report was looked at again. The campus had decided it was not "
    "something the campus can act on, and that decision was wrong. It is "
    "back with the campus, and a person will look at it next. We do not "
    "know yet who will handle it. You do not need to report it again."
)
D12_PRIVACY_TEXT = (
    "Anyone with this link can see this page and contest in your name, so "
    "keep it to yourself."
)
ANSWER_WRONG_TEXT = (
    "Answered: the way your report was handled was wrong. The person who "
    "checked what you said found that your report had been handled wrongly."
)
ANSWER_STANDS_TEXT = (
    "Answered: the way your report was handled was right. The person who "
    "checked what you said found that your report had been handled correctly."
)
CONTEST_LABEL = "What is wrong with how this was handled?"
CONTEST_BUTTON = "Say this is wrong"
STILL_CLOSED_REFUSAL = (
    "her report is still closed; reopen it for correction (the card's "
    "…/reopen) before answering that its handling was wrong"
)

# ── Fictional disposition / contest / operator reason texts ─────────────────
DISPOSITION_REASON = (
    "Fictional campus review: the reported North Hall ramp lamp lies outside "
    "campus maintenance boundaries."
)
REOPEN_REASON = (
    "Fictional correction: maintenance map confirmed North Hall ramp lamp is "
    "campus property."
)
WRONG_ANSWER_REASON = (
    "Fictional appeal review: the not-campus disposition misread the building "
    "boundary map."
)
STANDS_ANSWER_REASON = (
    "Fictional appeal review: South Perimeter curb lamp belongs to city "
    "streets per boundary log."
)
CONTEST_WORDS_A = (
    "Fictional contest A: North Hall east ramp lighting is on the campus "
    "parcel and remains dark after dusk."
)
CONTEST_WORDS_B = (
    "Fictional contest B: South Perimeter walkway lighting is used daily by "
    "campus foot traffic."
)
CONTEST_WORDS_C1 = (
    "Fictional contest C1: West Annex service walkway light is attached to "
    "a campus building wall."
)
CONTEST_WORDS_C2_NEW = (
    "Fictional contest C2 new facts: the breaker panel inside West Annex "
    "controls that walkway fixture directly."
)
CONTEST_WORDS_B2_SECOND = (
    "Fictional follow-up after stands: attaching additional campus parcel "
    "reference for South Perimeter walkway."
)
CONTEST_WORDS_A2_AFTER_WRONG = (
    "Fictional follow-up after wrong: checking whether a fresh review has "
    "started on North Hall ramp."
)

FORCE_RLS_TABLES = (
    "spine.tenants",
    "spine.reports",
    "spine.cards",
    "spine.appeals",
    "spine.appeal_clocks",
    "spine.event_staging",
    "spine.events",
    "spine.ai_runs",
    "spine.delivery_projections",
)

# Script injected on every new document to disarm tel:/mailto:/external links
# and window.open without modifying page layout or DOM structure.
DISARM_SCRIPT = r"""
(() => {
  window.__m07Disarm = {
    telActivations: 0,
    externalNavigations: 0,
    windowOpens: 0,
    events: [],
  };
  document.addEventListener('click', (ev) => {
    const a = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
    if (!a) return;
    const raw = (a.getAttribute('href') || '').trim();
    if (/^tel:/i.test(raw)) {
      ev.preventDefault();
      ev.stopImmediatePropagation();
      window.__m07Disarm.telActivations += 1;
      window.__m07Disarm.events.push({ kind: 'tel', href: raw });
      return;
    }
    try {
      const resolved = new URL(raw, window.location.href);
      const localHosts = new Set(['127.0.0.1', 'localhost', '[::1]']);
      if (resolved.protocol !== 'http:' && resolved.protocol !== 'https:') {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        window.__m07Disarm.externalNavigations += 1;
        window.__m07Disarm.events.push({ kind: 'scheme', href: raw });
      } else if (!localHosts.has(resolved.hostname)) {
        ev.preventDefault();
        ev.stopImmediatePropagation();
        window.__m07Disarm.externalNavigations += 1;
        window.__m07Disarm.events.push({ kind: 'external', href: resolved.href });
      }
    } catch (_err) {
      ev.preventDefault();
      window.__m07Disarm.externalNavigations += 1;
    }
  }, true);
  window.open = function (...args) {
    window.__m07Disarm.windowOpens += 1;
    window.__m07Disarm.events.push({ kind: 'window.open', args: args.map(String) });
    return null;
  };
})();
"""


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _docker_bin() -> str:
    found = shutil.which("docker")
    if found:
        return found
    mac_docker = "/Applications/Docker.app/Contents/Resources/bin/docker"
    if os.path.isfile(mac_docker) and os.access(mac_docker, os.X_OK):
        return mac_docker
    raise RuntimeError("docker CLI binary not found")


def _chrome_bin() -> str:
    env_bin = os.environ.get("CHROME_BIN")
    if env_bin and os.path.isfile(env_bin) and os.access(env_bin, os.X_OK):
        return env_bin
    mac_chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if os.path.isfile(mac_chrome) and os.access(mac_chrome, os.X_OK):
        return mac_chrome
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("Headless Chrome binary not found")


def _terminate_proc_group(proc: subprocess.Popen | None) -> None:
    if proc is None:
        return
    try:
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                try:
                    proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    pass
    finally:
        for pipe in (proc.stdin, proc.stdout, proc.stderr):
            if pipe is not None:
                try:
                    pipe.close()
                except OSError:
                    pass


class _IsolatedPg18:
    """Self-contained isolated PG18 container with full migrations and spine_app."""

    def __init__(self) -> None:
        self.docker = _docker_bin()
        self.port = _free_loopback_port()
        self.name = f"m07-receipt-return-pg-{os.getpid()}-{secrets.token_hex(4)}"
        self.container_id: str | None = None
        self.admin_dsn = f"postgresql://postgres:test@127.0.0.1:{self.port}/postgres"
        self.app_dsn = (
            f"postgresql://spine_app:{APP_ROLE_PASSWORD}"
            f"@127.0.0.1:{self.port}/postgres"
        )

    def _run(self, *args: str, stdin: bytes | None = None, timeout: int = 300):
        return subprocess.run(
            (self.docker, *args),
            input=stdin,
            capture_output=True,
            timeout=timeout,
            check=False,
        )

    def start(self) -> None:
        res = self._run(
            "run",
            "-d",
            "--name",
            self.name,
            "--label",
            "libration.rehearsal=m07-receipt-return",
            "-e",
            "POSTGRES_PASSWORD=test",
            "-p",
            f"127.0.0.1:{self.port}:5432",
            db_util.IMAGE,
            "-c",
            "max_connections=100",
        )
        if res.returncode != 0:
            raise RuntimeError(
                f"docker run PG18 failed: {res.stderr.decode(errors='replace')}"
            )
        self.container_id = res.stdout.decode().strip()
        try:
            self._wait_ready()
            self._apply_migrations()
            self._enable_spine_app_login()
        except BaseException:
            self.stop()
            raise

    def _wait_ready(self) -> None:
        deadline = time.monotonic() + 60.0
        while time.monotonic() < deadline:
            r = self._run(
                "exec", self.name, "pg_isready", "-h", "127.0.0.1", "-U", "postgres"
            )
            if r.returncode == 0:
                return
            time.sleep(0.25)
        raise RuntimeError(f"PG18 container {self.name} did not become ready")

    def _apply_batch(self, files: list[tuple[bytes, str]]) -> None:
        if not files:
            return
        r = self._run(
            "exec",
            "-i",
            self.name,
            "sh",
            "-c",
            db_util._APPLY,
            "sh",
            "120",
            *[str(len(src)) for src, _ in files],
            stdin=b"".join(src for src, _ in files),
            timeout=600,
        )
        words = len(r.stdout.split())
        if r.returncode != 0 or words <= len(files):
            labels = [
                "migration files not delivered: ",
                *[lbl for _, lbl in files],
                "after last file: ",
            ]
            msg = labels[min(words, len(labels) - 1)]
            raise RuntimeError(msg + r.stderr.decode(errors="replace"))

    def _apply_migrations(self) -> None:
        captured = bootstrap.capture(db_util.MIGRATIONS, ledger_mode="placeholder")
        prior45: str | None = None
        batch: list[tuple[bytes, str]] = []
        for mig in captured.migrations:
            if mig.version == "0046" and captured.bridge is not None:
                self._apply_batch(batch)
                batch = []
                r = self._run(
                    "exec",
                    "-i",
                    self.name,
                    "psql",
                    "-U",
                    "postgres",
                    "-v",
                    "ON_ERROR_STOP=1",
                    "-qtA",
                    stdin=captured.bridge.source,
                )
                if r.returncode != 0:
                    raise RuntimeError(
                        "pre0046 bridge failed: " + r.stderr.decode(errors="replace")
                    )
                receipt = captured.bridge.committed_receipt(r.stdout)
                prior45 = receipt["prior45_sha"]
            if mig.version == "0047":
                batch.append((bootstrap.PRE47, "pre0047 failed: "))
            batch.append((mig.source, f"{mig.name} failed: "))
            if mig.version == "0046" and prior45 is not None:
                batch.append(
                    (bootstrap.ledger_guard(prior45), "ledger_guard failed: ")
                )
        self._apply_batch(batch)

    def _enable_spine_app_login(self) -> None:
        with psycopg.connect(self.admin_dsn, autocommit=True) as conn:
            conn.execute(
                f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_ROLE_PASSWORD}'"
            )

    def stop(self) -> None:
        target = self.container_id or self.name
        if target:
            self._run("rm", "-f", "-v", target, timeout=60)
        self.container_id = None


class _MinimalWebSocket:
    """Pure-stdlib RFC 6455 text WebSocket client for loopback CDP."""

    def __init__(self, ws_url: str, timeout: float = 30.0) -> None:
        parsed = urllib.parse.urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        handshake = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self.sock.sendall(handshake)
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("WebSocket handshake closed unexpectedly")
            buf += chunk
        header_bytes, rest = buf.split(b"\r\n\r\n", 1)
        header_text = header_bytes.decode("iso-8859-1")
        if " 101 " not in header_text.splitlines()[0]:
            raise RuntimeError(f"WebSocket upgrade refused: {header_text}")
        expected_accept = base64.b64encode(
            hashlib.sha1(
                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")
            ).digest()
        ).decode("ascii")
        if expected_accept not in header_text:
            raise RuntimeError("WebSocket Sec-WebSocket-Accept mismatch")
        self._buf = bytearray(rest)

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise EOFError("WebSocket closed")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def send_text(self, text: str) -> None:
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])  # FIN + text frame
        length = len(payload)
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

    def _send_pong(self, payload: bytes) -> None:
        mask = os.urandom(4)
        header = bytearray([0x8A, 0x80 | len(payload)])
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def recv_text(self, timeout: float | None = None) -> str:
        prev = self.sock.gettimeout()
        if timeout is not None:
            self.sock.settimeout(timeout)
        try:
            fragments: list[bytes] = []
            while True:
                b1, b2 = self._recv_exact(2)
                fin = bool(b1 & 0x80)
                opcode = b1 & 0x0F
                masked = bool(b2 & 0x80)
                length = b2 & 0x7F
                if length == 126:
                    (length,) = struct.unpack("!H", self._recv_exact(2))
                elif length == 127:
                    (length,) = struct.unpack("!Q", self._recv_exact(8))
                mask_key = self._recv_exact(4) if masked else None
                payload = self._recv_exact(length)
                if mask_key is not None:
                    payload = bytes(
                        b ^ mask_key[i & 3] for i, b in enumerate(payload)
                    )
                if opcode == 0x9:  # ping
                    self._send_pong(payload)
                    continue
                if opcode == 0xA:  # pong
                    continue
                if opcode == 0x8:  # close
                    raise EOFError("WebSocket closed by peer")
                fragments.append(payload)
                if fin:
                    return b"".join(fragments).decode("utf-8")
        finally:
            self.sock.settimeout(prev)

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


class _CdpSession:
    """Headless Chrome 159 CDP controller with strict loopback enforcement."""

    def __init__(self, allowed_host: str, allowed_port: int) -> None:
        self.chrome_bin = _chrome_bin()
        self.allowed_host = allowed_host
        self.allowed_port = allowed_port
        self.profile_dir = tempfile.mkdtemp(prefix="m07-chrome-profile-")
        self.proc: subprocess.Popen | None = None
        self.ws: _MinimalWebSocket | None = None
        self.seq = 0
        self.version_info: dict[str, Any] = {}
        self.network_requests: dict[str, dict[str, Any]] = {}
        self.completed_exchanges: list[dict[str, Any]] = []
        self.non_loopback_requests: list[dict[str, Any]] = []
        self.javascript_dialogs: list[dict[str, Any]] = []
        self._load_event_count = 0

    def start(self) -> None:
        cmd = [
            self.chrome_bin,
            "--headless=new",
            "--remote-debugging-port=0",
            f"--user-data-dir={self.profile_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--disable-background-networking",
            "--disable-extensions",
            "--disable-sync",
            "--disable-component-update",
            "--disable-default-apps",
            "--metrics-recording-only",
            "--mute-audio",
            "--window-size=1280,568",
            "about:blank",
        ]
        self.proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        port_file = pathlib.Path(self.profile_dir) / "DevToolsActivePort"
        deadline = time.monotonic() + 20.0
        debug_port: int | None = None
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                stderr = self.proc.stderr.read().decode(errors="replace")
                raise RuntimeError(f"Chrome exited early: {stderr}")
            if port_file.is_file():
                lines = port_file.read_text(encoding="utf-8").splitlines()
                if lines and lines[0].isdigit():
                    debug_port = int(lines[0])
                    break
            time.sleep(0.05)
        if debug_port is None:
            raise RuntimeError("Chrome did not publish DevToolsActivePort")

        # Query browser version and page target over loopback HTTP.
        base = f"http://127.0.0.1:{debug_port}"
        with urllib.request.urlopen(f"{base}/json/version", timeout=10) as resp:
            self.version_info = json.loads(resp.read().decode("utf-8"))
        ws_url: str | None = None
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            with urllib.request.urlopen(f"{base}/json/list", timeout=10) as resp:
                targets = json.loads(resp.read().decode("utf-8"))
            for t in targets:
                if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                    ws_url = t["webSocketDebuggerUrl"]
                    break
            if ws_url:
                break
            time.sleep(0.05)
        if not ws_url:
            raise RuntimeError("Chrome did not expose a page DevTools target")

        self.ws = _MinimalWebSocket(ws_url, timeout=30.0)
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Network.enable")
        self.send("DOM.enable")
        self.send(
            "Page.addScriptToEvaluateOnNewDocument",
            {"source": DISARM_SCRIPT},
        )
        self.send(
            "Fetch.enable",
            {"patterns": [{"urlPattern": "*", "requestStage": "Request"}]},
        )

    def _is_loopback_allowed(self, url: str) -> bool:
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme in ("about", "data", "blob", "chrome-error"):
            return True
        if parsed.scheme not in ("http", "https"):
            return False
        return parsed.hostname in ("127.0.0.1", "localhost", "::1")

    def _handle_event(self, msg: dict[str, Any]) -> None:
        method = msg.get("method", "")
        params = msg.get("params", {})
        if method == "Fetch.requestPaused":
            req_id = params["requestId"]
            req = params.get("request", {})
            url = req.get("url", "")
            if not self._is_loopback_allowed(url):
                self.non_loopback_requests.append(
                    {"url": url, "method": req.get("method", "")}
                )
                self._send_async(
                    "Fetch.failRequest",
                    {"requestId": req_id, "errorReason": "BlockedByClient"},
                )
            else:
                self._send_async("Fetch.continueRequest", {"requestId": req_id})
        elif method == "Network.requestWillBeSent":
            rid = params.get("requestId", "")
            req = params.get("request", {})
            self.network_requests[rid] = {
                "requestId": rid,
                "url": req.get("url", ""),
                "method": req.get("method", ""),
                "postData": req.get("postData"),
                "headers": {
                    k.lower(): v for k, v in (req.get("headers") or {}).items()
                },
                "type": params.get("type", ""),
            }
        elif method == "Network.responseReceived":
            rid = params.get("requestId", "")
            resp = params.get("response", {})
            entry = dict(self.network_requests.get(rid, {"requestId": rid}))
            entry.update(
                {
                    "status": resp.get("status"),
                    "statusText": resp.get("statusText"),
                    "responseHeaders": {
                        k.lower(): v
                        for k, v in (resp.get("headers") or {}).items()
                    },
                    "mimeType": resp.get("mimeType"),
                    "url": resp.get("url", entry.get("url", "")),
                }
            )
            self.completed_exchanges.append(entry)
        elif method == "Page.loadEventFired":
            self._load_event_count += 1
        elif method == "Page.javascriptDialogOpening":
            self.javascript_dialogs.append(dict(params))
            self._send_async("Page.handleJavaScriptDialog", {"accept": True})

    def _send_async(self, method: str, params: dict[str, Any] | None = None) -> int:
        if self.ws is None:
            raise RuntimeError("CDP WebSocket is not connected")
        self.seq += 1
        msg_id = self.seq
        payload: dict[str, Any] = {"id": msg_id, "method": method}
        if params is not None:
            payload["params"] = params
        self.ws.send_text(json.dumps(payload))
        return msg_id

    def send(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        *,
        timeout: float = 20.0,
    ) -> dict[str, Any]:
        if self.ws is None:
            raise RuntimeError("CDP WebSocket is not connected")
        target_id = self._send_async(method, params)
        deadline = time.monotonic() + timeout
        while True:
            remaining = max(0.1, deadline - time.monotonic())
            raw = self.ws.recv_text(timeout=remaining)
            msg = json.loads(raw)
            if "id" not in msg:
                self._handle_event(msg)
                continue
            if msg["id"] == target_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} error: {msg['error']}")
                return msg.get("result", {})

    def drain_events(self, wait_seconds: float = 0.25) -> None:
        if self.ws is None:
            raise RuntimeError("CDP WebSocket is not connected")
        deadline = time.monotonic() + wait_seconds
        while time.monotonic() < deadline:
            remaining = max(0.02, deadline - time.monotonic())
            try:
                raw = self.ws.recv_text(timeout=remaining)
            except (TimeoutError, socket.timeout):
                break
            msg = json.loads(raw)
            if "id" not in msg:
                self._handle_event(msg)

    def wait_for_load(self, start_count: int, timeout: float = 15.0) -> None:
        if self.ws is None:
            raise RuntimeError("CDP WebSocket is not connected")
        deadline = time.monotonic() + timeout
        while self._load_event_count <= start_count:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Timed out waiting for Page.loadEventFired")
            try:
                raw = self.ws.recv_text(timeout=min(0.5, remaining))
            except (TimeoutError, socket.timeout):
                continue
            msg = json.loads(raw)
            if "id" not in msg:
                self._handle_event(msg)
        self.drain_events(0.15)

    def navigate(self, url: str) -> dict[str, Any]:
        before_load = self._load_event_count
        before_ex = len(self.completed_exchanges)
        self.send("Page.navigate", {"url": url})
        self.wait_for_load(before_load)
        doc_exchanges = [
            ex
            for ex in self.completed_exchanges[before_ex:]
            if ex.get("type") == "Document" or ex.get("url") == url
        ]
        return doc_exchanges[-1] if doc_exchanges else {}

    def reload(self) -> list[dict[str, Any]]:
        before_load = self._load_event_count
        before_ex = len(self.completed_exchanges)
        self.send("Page.reload", {"ignoreCache": False})
        self.wait_for_load(before_load)
        return self.completed_exchanges[before_ex:]

    def eval_js(self, expression: str) -> Any:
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

    def set_viewport(self, width: int, height: int) -> None:
        self.send(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": False,
            },
        )

    def press_key(
        self,
        key: str,
        code: str,
        *,
        key_code: int = 0,
        modifiers: int = 0,
    ) -> None:
        base: dict[str, Any] = {
            "key": key,
            "code": code,
            "modifiers": modifiers,
        }
        if key_code:
            base["windowsVirtualKeyCode"] = key_code
            base["nativeVirtualKeyCode"] = key_code
        self.send("Input.dispatchKeyEvent", {"type": "rawKeyDown", **base})
        if key == "Enter":
            self.send(
                "Input.dispatchKeyEvent",
                {"type": "char", "text": "\r", "unmodifiedText": "\r", **base},
            )
        self.send("Input.dispatchKeyEvent", {"type": "keyUp", **base})
        self.drain_events(0.08)

    def type_text(self, text: str) -> None:
        self.send("Input.insertText", {"text": text})
        self.drain_events(0.05)

    def submit_via_keyboard_and_wait(self, words: str) -> list[dict[str, Any]]:
        """Tab to textarea, enter words, Tab to submit button, press Enter."""
        # Reset focus to top of document so Tab lands deterministically.
        self.eval_js(
            "if (document.activeElement && document.activeElement !== document.body) "
            "{ document.activeElement.blur(); } document.body.focus();"
        )
        self.press_key("Tab", "Tab", key_code=9)
        active_id = self.eval_js("document.activeElement ? document.activeElement.id : null")
        if active_id != "why":
            raise AssertionError(
                f"Expected first Tab stop to be textarea#why, got {active_id!r}"
            )
        self.eval_js("document.getElementById('why').value = ''")
        self.type_text(words)
        self.press_key("Tab", "Tab", key_code=9)
        active_tag = self.eval_js(
            "document.activeElement ? document.activeElement.tagName : null"
        )
        if active_tag != "BUTTON":
            raise AssertionError(
                f"Expected second Tab stop to be BUTTON, got {active_tag!r}"
            )
        before_load = self._load_event_count
        before_ex = len(self.completed_exchanges)
        self.press_key("Enter", "Enter", key_code=13)
        self.wait_for_load(before_load)
        return self.completed_exchanges[before_ex:]

    def stop(self) -> None:
        if self.ws is not None:
            try:
                self.send("Browser.close", timeout=3.0)
            except Exception:
                pass
            self.ws.close()
            self.ws = None
        _terminate_proc_group(self.proc)
        self.proc = None
        shutil.rmtree(self.profile_dir, ignore_errors=True)


class RehearseM07ReceiptReturn(unittest.TestCase):
    """Live browser + HTTP + PG18 rehearsal of M07 private-receipt return."""

    pg: _IsolatedPg18
    uvicorn_proc: subprocess.Popen
    base_url: str
    http_port: int
    cdp: _CdpSession
    app_conn: psycopg.Connection
    tsa_dir: str
    findings: dict[str, Any]

    @classmethod
    def setUpClass(cls) -> None:
        cls.findings = {
            "commit": "2eb187379d5caf3d000f4b429306fbb0bae116cd",
            "tree": "8f9f3744014d0e532f24b2f64e2cd461330fae05",
            "constructed_states": [],
            "states": {},
            "check_vs_second_challenge": {},
            "focus_and_leave": {},
            "short_enlarged_reading": {},
        }
        cls.pg = _IsolatedPg18()
        cls.addClassCleanup(cls.pg.stop)
        cls.pg.start()

        cls.app_conn = psycopg.connect(cls.pg.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)
        cls.app_conn.execute(
            "SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,)
        )

        cls.tsa_dir = tempfile.mkdtemp(prefix="m07-local-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir)

        cls.http_port = _free_loopback_port()
        cls.base_url = f"http://127.0.0.1:{cls.http_port}"
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": os.environ.get("HOME", "/tmp"),
            "PYTHONPATH": str(REPO),
            "SPINE_DATABASE_URL": cls.pg.app_dsn,
            "SPINE_TENANT_ID": TENANT_ID,
            "SPINE_SESSION_SECRET": SESSION_SECRET,
            "SPINE_RECEIPT_KEY": RECEIPT_KEY,
        }
        cls.uvicorn_proc = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "packages.spine.api.app:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(cls.http_port),
                "--log-level",
                "warning",
            ],
            cwd=str(REPO),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        cls.addClassCleanup(_terminate_proc_group, cls.uvicorn_proc)
        cls._wait_uvicorn_ready()

        cls.cdp = _CdpSession("127.0.0.1", cls.http_port)
        cls.addClassCleanup(cls.cdp.stop)
        cls.cdp.start()

        # Configure Meridian Ridge on-call roster via the real console route:
        # primary = dean-rivera, backup = r-okafor. When dean-rivera disposes
        # a report as closed_not_campus, dean-rivera becomes contested, so
        # the person's first anchored contest routes to active non-shield
        # uncontested backup seat r-okafor.
        cls._console_post(
            SEAT_DEAN,
            "PUT",
            "/api/console/oncall/roster",
            {
                "primary_ref": SEAT_DEAN,
                "primary_endpoint": ROSTER_PRIMARY_EP,
                "backup_ref": SEAT_OKAFOR,
                "backup_endpoint": ROSTER_BACKUP_EP,
            },
        )
        cls.findings["constructed_states"].append(
            {
                "label": "campus-roster-setup",
                "route": "PUT /api/console/oncall/roster",
                "actor": SEAT_DEAN,
                "details": (
                    f"primary={SEAT_DEAN} ({ROSTER_PRIMARY_EP}), "
                    f"backup={SEAT_OKAFOR} ({ROSTER_BACKUP_EP}) on synthetic "
                    f"campus {TENANT_ID}"
                ),
            }
        )

    @classmethod
    def _wait_uvicorn_ready(cls) -> None:
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            if cls.uvicorn_proc.poll() is not None:
                err = cls.uvicorn_proc.stderr.read().decode(errors="replace")
                raise RuntimeError(f"uvicorn exited early: {err}")
            try:
                r = httpx.get(f"{cls.base_url}/healthz", timeout=2.0)
                if r.status_code == 200 and r.json() == {"status": "up"}:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.1)
        raise RuntimeError("uvicorn did not become healthy on /healthz")

    @classmethod
    def _console_request(
        cls,
        seat: str,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
    ) -> httpx.Response:
        with httpx.Client(base_url=cls.base_url, timeout=15.0) as client:
            login = client.post(
                "/api/console/session/login",
                json={"handle": seat, "password": OPERATOR_PASSWORD},
            )
            if login.status_code != 200:
                raise AssertionError(
                    f"login failed for {seat}: {login.status_code} {login.text}"
                )
            return client.request(method, path, json=body)

    @classmethod
    def _console_post(
        cls,
        seat: str,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        resp = cls._console_request(seat, method, path, body)
        if resp.status_code != 200:
            raise AssertionError(
                f"{method} {path} as {seat} failed: {resp.status_code} {resp.text}"
            )
        return resp.json()

    @classmethod
    def _file_report(cls, reporter_ref: str, content_text: str) -> dict[str, Any]:
        r = httpx.post(
            f"{cls.base_url}/api/reports",
            json={"reporter_ref": reporter_ref, "content_text": content_text},
            timeout=15.0,
        )
        if r.status_code != 200:
            raise AssertionError(
                f"POST /api/reports failed: {r.status_code} {r.text}"
            )
        data = r.json()
        if data.get("disposition") != "admitted" or not data.get("receipt"):
            raise AssertionError(f"Unexpected report admission payload: {data}")
        return data

    def _query(self, sql: str, params: tuple[Any, ...] = ()) -> list[tuple]:
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,)
            )
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _assert_ai_and_delivery_strictly_off(self, context: str) -> None:
        ai_count = self._query("SELECT count(*) FROM spine.ai_runs")[0][0]
        del_count = self._query(
            "SELECT count(*) FROM spine.delivery_projections"
        )[0][0]
        self.assertEqual(ai_count, 0, f"spine.ai_runs must stay 0 ({context})")
        self.assertEqual(
            del_count, 0, f"spine.delivery_projections must stay 0 ({context})"
        )

    def _assert_browser_safety(self, context: str) -> None:
        self.assertEqual(
            self.cdp.non_loopback_requests,
            [],
            f"Non-loopback requests observed ({context})",
        )
        disarm = self.cdp.eval_js("window.__m07Disarm || null")
        if disarm is not None:
            self.assertEqual(
                disarm["telActivations"],
                0,
                f"tel: activation observed ({context})",
            )
            self.assertEqual(
                disarm["externalNavigations"],
                0,
                f"external navigation observed ({context})",
            )
            self.assertEqual(
                disarm["windowOpens"],
                0,
                f"window.open observed ({context})",
            )

    def _db_snapshot(self, card_id: str, report_id: str) -> dict[str, Any]:
        appeals = self._query(
            "SELECT appeal_id::text, state, routed_to, answer_class, "
            "answered_by, concerns->>'description' "
            "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY created_at, appeal_id",
            (TENANT_ID, card_id),
        )
        clocks = self._query(
            "SELECT k.appeal_id::text, k.started_at IS NOT NULL, "
            "k.escalated_at IS NOT NULL "
            "FROM spine.appeal_clocks k "
            "JOIN spine.appeals a ON a.tenant_id = k.tenant_id "
            "AND a.appeal_id = k.appeal_id "
            "WHERE k.tenant_id = %s AND a.card_id = %s "
            "ORDER BY k.started_at, k.appeal_id",
            (TENANT_ID, card_id),
        )
        card_staging = self._query(
            "SELECT literal, payload->'_actor'->>'ref' "
            "FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY created_at, staging_seq",
            (TENANT_ID, card_id),
        )
        access_staging = self._query(
            "SELECT literal, payload->>'route' "
            "FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id IS NULL "
            "AND literal = 'access.member_view' "
            "AND payload->'subjects'->'report' ? %s "
            "ORDER BY created_at, staging_seq",
            (TENANT_ID, report_id),
        )
        card_events = self._query(
            "SELECT literal, actor_ref FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
            (TENANT_ID, card_id),
        )
        access_events = self._query(
            "SELECT literal, payload->>'route' FROM spine.events "
            "WHERE tenant_id = %s AND card_id IS NULL "
            "AND literal = 'access.member_view' "
            "AND payload->'subjects'->'report' ? %s ORDER BY seq",
            (TENANT_ID, report_id),
        )
        reports_count = self._query(
            "SELECT count(*) FROM spine.reports "
            "WHERE tenant_id = %s AND card_id = %s",
            (TENANT_ID, card_id),
        )[0][0]
        cards_row = self._query(
            "SELECT base, resolve, protect, overlay, prior_terminal "
            "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (TENANT_ID, card_id),
        )[0]
        return {
            "appeals": [
                {
                    "appeal_id": r[0],
                    "state": r[1],
                    "routed_to": r[2],
                    "answer_class": r[3],
                    "answered_by": r[4],
                    "description": r[5],
                }
                for r in appeals
            ],
            "appeal_clocks": [
                {"appeal_id": r[0], "started": r[1], "escalated": r[2]}
                for r in clocks
            ],
            "card_event_staging": [
                {"literal": r[0], "actor_ref": r[1]} for r in card_staging
            ],
            "access_event_staging": [
                {"literal": r[0], "route": r[1]} for r in access_staging
            ],
            "card_events_folded": [
                {"literal": r[0], "actor_ref": r[1]} for r in card_events
            ],
            "access_events_folded": [
                {"literal": r[0], "route": r[1]} for r in access_events
            ],
            "reports_count": reports_count,
            "card": {
                "base": cards_row[0],
                "resolve": cards_row[1],
                "protect": cards_row[2],
                "overlay": cards_row[3],
                "prior_terminal": cards_row[4],
            },
        }

    def _inspect_receipt_page(self) -> dict[str, Any]:
        """Collect exact visible text, controls, links, and form metadata."""
        return self.cdp.eval_js(
            r"""(() => {
              const title = document.title;
              const html = document.documentElement.outerHTML;
              const bodyText = document.body.innerText;
              const headings = Array.from(document.querySelectorAll('h1,h2,h3'))
                .map(el => ({ tag: el.tagName, text: el.innerText.trim() }));
              const paragraphs = Array.from(document.querySelectorAll('body > p'))
                .map(el => el.innerText.trim());
              const listItems = Array.from(document.querySelectorAll('ul li'))
                .map(el => el.innerText.trim());
              const links = Array.from(document.querySelectorAll('a'))
                .map(el => ({ href: el.getAttribute('href'), text: el.innerText.trim() }));
              const forms = Array.from(document.querySelectorAll('form')).map(f => ({
                method: (f.getAttribute('method') || 'get').toLowerCase(),
                hasActionAttr: f.hasAttribute('action'),
                rawActionAttr: f.getAttribute('action'),
                resolvedAction: f.action,
                label: f.querySelector('label') ? f.querySelector('label').innerText.trim() : null,
                controls: Array.from(f.querySelectorAll('input,textarea,select,button')).map(c => ({
                  tag: c.tagName,
                  type: c.getAttribute('type'),
                  id: c.id || null,
                  name: c.getAttribute('name'),
                  required: c.hasAttribute('required'),
                  disabled: Boolean(c.disabled),
                  maxLength: c.getAttribute('maxlength'),
                  rows: c.getAttribute('rows'),
                  value: c.value,
                  text: c.innerText ? c.innerText.trim() : '',
                })),
              }));
              return {
                title,
                htmlLength: html.length,
                bodyText,
                headings,
                paragraphs,
                listItems,
                links,
                forms,
              };
            })()"""
        )

    def _run_worker_beat_no_ai(self) -> dict[str, Any]:
        """Run one real worker.beat with AI and external transports strictly OFF."""
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": self.tsa_dir})
        ca_pem = (pathlib.Path(self.tsa_dir) / "ca.crt").read_bytes()
        with psycopg.connect(self.pg.app_dsn, autocommit=True) as conn:
            conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,)
            )
            out = worker.beat(
                conn,
                tenant_id=TENANT_ID,
                adapter=None,
                email_adapter=None,
                understanding=None,
                sign=sign,
                window_at=lambda _now: "after_hours",
                trusted_ca_pem=ca_pem,
            )
        self.assertEqual(out["errors"], {}, f"worker.beat reported errors: {out}")
        return out

    # ── Test 1: Environment, spine_app RLS, Chrome 159, AI/delivery OFF ────
    def test_01_rls_role_chrome159_and_off_posture(self) -> None:
        role_row = self._query(
            "SELECT current_user, rolsuper, rolbypassrls "
            "FROM pg_roles WHERE rolname = current_user"
        )[0]
        self.assertEqual(role_row, ("spine_app", False, False))

        # Verify FORCE ROW LEVEL SECURITY on every core spine table.
        for qualified in FORCE_RLS_TABLES:
            schema, table = qualified.split(".")
            rls_row = self._query(
                "SELECT c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = %s AND c.relname = %s",
                (schema, table),
            )[0]
            self.assertEqual(
                rls_row,
                (True, True),
                f"{qualified} must have ENABLE + FORCE ROW LEVEL SECURITY",
            )

        # Negative RLS proof: foreign tenant context sees 0 Meridian Ridge rows.
        foreign_tenant = "00000000-0000-4000-8000-000000009999"
        with psycopg.connect(self.pg.app_dsn, autocommit=True) as probe:
            probe.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (foreign_tenant,),
            )
            visible_tenants = probe.execute(
                "SELECT count(*) FROM spine.tenants"
            ).fetchone()[0]
        self.assertEqual(visible_tenants, 0)

        # Verify live Chrome 159 over CDP and loopback /healthz.
        browser_http = self.cdp.version_info.get("Browser", "")
        cdp_ver = self.cdp.send("Browser.getVersion")
        product = cdp_ver.get("product", "")
        self.assertIn("Chrome/159.", browser_http, f"Unexpected /json/version: {self.cdp.version_info}")
        self.assertIn("Chrome/159.", product, f"Unexpected Browser.getVersion: {cdp_ver}")
        self.findings["browser_version"] = product
        health = httpx.get(f"{self.base_url}/healthz", timeout=5.0)
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json(), {"status": "up"})
        self._assert_ai_and_delivery_strictly_off("initial")
        self._assert_browser_safety("test_01")

    # ── Test 2: Four states side by side + full ordinary state machine ─────
    def test_02_four_states_side_by_side_and_state_machine(self) -> None:
        self.cdp.set_viewport(1280, 568)

        # Construct Report A (for states a -> b -> 409 check -> c0 -> c1 -> c2).
        rep_a = self._file_report(
            "m07-north-reader@example.edu",
            "Fictional North Hall east ramp light is dark at night.",
        )
        self._console_post(
            SEAT_DEAN,
            "POST",
            f"/api/console/cards/{rep_a['card_id']}/not-campus",
            {"reason": DISPOSITION_REASON},
        )
        self.findings["constructed_states"].append(
            {
                "label": "report-a-closed-not-campus",
                "routes": [
                    "POST /api/reports",
                    f"POST /api/console/cards/{rep_a['card_id']}/not-campus",
                ],
                "actor": SEAT_DEAN,
                "card_base": "closed_not_campus",
            }
        )

        # Construct Report B (for state d: handling_stands).
        rep_b = self._file_report(
            "m07-south-reader@example.edu",
            "Fictional South Perimeter walkway lamp is unlit near curb.",
        )
        self._console_post(
            SEAT_DEAN,
            "POST",
            f"/api/console/cards/{rep_b['card_id']}/not-campus",
            {"reason": DISPOSITION_REASON},
        )
        self.findings["constructed_states"].append(
            {
                "label": "report-b-closed-not-campus",
                "routes": [
                    "POST /api/reports",
                    f"POST /api/console/cards/{rep_b['card_id']}/not-campus",
                ],
                "actor": SEAT_DEAN,
                "card_base": "closed_not_campus",
            }
        )

        url_a = f"{self.base_url}/r/{rep_a['receipt']}"
        url_b = f"{self.base_url}/r/{rep_b['receipt']}"

        # ── State (a): initial ordinary disposition (0 challenges) ─────────
        ex_a = self.cdp.navigate(url_a)
        dom_a = self._inspect_receipt_page()
        self.assertEqual(ex_a["status"], 200)
        hdrs_a = ex_a["responseHeaders"]
        self.assertEqual(hdrs_a.get("cache-control"), "no-store")
        self.assertEqual(hdrs_a.get("referrer-policy"), "no-referrer")
        self.assertEqual(hdrs_a.get("x-content-type-options"), "nosniff")
        # Direct observation: /r/{receipt} omits CSP, X-Frame-Options, X-Robots-Tag
        # (unlike /n/{token}'s _NOTICE_PAGE_HEADERS in packages/spine/api/app.py:3337).
        self.assertNotIn("content-security-policy", hdrs_a)
        self.assertNotIn("x-frame-options", hdrs_a)
        self.assertNotIn("x-robots-tag", hdrs_a)

        self.assertEqual(dom_a["title"], PAGE_TITLE)
        self.assertEqual(dom_a["links"], [])
        self.assertEqual(len(dom_a["forms"]), 1)
        self.assertEqual(
            dom_a["paragraphs"],
            [
                SAFETY_LINE,
                NOT_CAMPUS_SEATED,
                f"{NOT_CAMPUS_FORM_PROMPT} {NOT_SEATED_MARK}",
                f"{D12_PRIVACY_TEXT} {NOT_SEATED_MARK}",
                SHELL_MARK,
            ],
        )
        # Campus disposition reason, seat handle, ids, and receipt never leak.
        self.assertNotIn(DISPOSITION_REASON, dom_a["bodyText"])
        self.assertNotIn(SEAT_DEAN, dom_a["bodyText"])
        self.assertNotIn(rep_a["receipt"], dom_a["bodyText"])
        self.assertNotIn(rep_a["card_id"], dom_a["bodyText"])
        self.findings["states"]["a_initial_closed_not_campus"] = {
            "http_status": ex_a["status"],
            "headers": hdrs_a,
            "paragraphs": dom_a["paragraphs"],
            "links_count": len(dom_a["links"]),
            "form": dom_a["forms"][0],
        }

        # ── State (b): open challenge (submitted via real form in Chrome) ──
        post_ex_a = self.cdp.submit_via_keyboard_and_wait(CONTEST_WORDS_A)
        doc_post_a = [
            e for e in post_ex_a if e.get("method") == "POST"
        ][-1]
        self.assertEqual(doc_post_a["status"], 200)
        self.assertNotIn("location", doc_post_a["responseHeaders"])
        dom_b = self._inspect_receipt_page()
        snap_b = self._db_snapshot(rep_a["card_id"], rep_a["report_id"])
        self.assertEqual(len(snap_b["appeals"]), 1)
        aid_a = snap_b["appeals"][0]["appeal_id"]
        self.assertEqual(snap_b["appeals"][0]["state"], "routed")
        self.assertEqual(snap_b["appeals"][0]["routed_to"], SEAT_OKAFOR)
        self.assertEqual(len(snap_b["appeal_clocks"]), 1)
        self.assertTrue(snap_b["appeal_clocks"][0]["started"])

        # Notice: NOT_CAMPUS_FORM_PROMPT is hidden (Status.folds == True),
        # yet the live <form method=post> remains rendered and enabled below D12.
        self.assertEqual(
            dom_b["paragraphs"],
            [
                SAFETY_LINE,
                f"{HELD_TEXT} {NOT_SEATED_MARK}",
                NOT_CAMPUS_SEATED,
                f"{D12_PRIVACY_TEXT} {NOT_SEATED_MARK}",
                SHELL_MARK,
            ],
        )
        self.assertEqual(dom_b["links"], [])
        self.assertEqual(len(dom_b["forms"]), 1)
        self.assertFalse(dom_b["forms"][0]["controls"][0]["disabled"])
        self.assertFalse(dom_b["forms"][0]["controls"][1]["disabled"])
        self.assertNotIn(SEAT_OKAFOR, dom_b["bodyText"])
        self.assertNotIn(CONTEST_WORDS_A, dom_b["bodyText"])
        self.findings["states"]["b_open_challenge"] = {
            "post_http_status": doc_post_a["status"],
            "headers": doc_post_a["responseHeaders"],
            "paragraphs": dom_b["paragraphs"],
            "links_count": len(dom_b["links"]),
            "form_still_enabled": True,
            "db_appeal_routed_to": snap_b["appeals"][0]["routed_to"],
            "db_clock_running": snap_b["appeal_clocks"][0]["started"],
        }

        # ── Ordinary state machine guard: handling_was_wrong BEFORE reopen ──
        # Refused with HTTP 409; nothing written.
        refused_409 = self._console_request(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/appeals/{aid_a}/answer",
            {"outcome": "handling_was_wrong", "reason": WRONG_ANSWER_REASON},
        )
        self.assertEqual(refused_409.status_code, 409)
        self.assertEqual(refused_409.json()["detail"], STILL_CLOSED_REFUSAL)
        snap_after_409 = self._db_snapshot(rep_a["card_id"], rep_a["report_id"])
        self.assertEqual(snap_after_409["appeals"][0]["state"], "routed")
        self.assertIsNone(snap_after_409["appeals"][0]["answer_class"])

        # ── State (c0): card reopened_for_correction before handling answer ─
        reopened_res = self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/cards/{rep_a['card_id']}/reopen",
            {"reason": REOPEN_REASON},
        )
        self.assertEqual(reopened_res["base"], "reopened_for_correction")
        self.assertEqual(reopened_res["prior_terminal"], "closed_not_campus")
        self.findings["constructed_states"].append(
            {
                "label": "report-a-reopened-for-correction",
                "route": f"POST /api/console/cards/{rep_a['card_id']}/reopen",
                "actor": SEAT_OKAFOR,
                "card_base": "reopened_for_correction",
            }
        )
        ex_c0 = self.cdp.navigate(url_a)
        dom_c0 = self._inspect_receipt_page()
        self.assertEqual(ex_c0["status"], 200)
        self.assertEqual(
            dom_c0["paragraphs"],
            [
                SAFETY_LINE,
                f"{HELD_TEXT} {NOT_SEATED_MARK}",
                f"{REOPENED_TEXT} {NOT_SEATED_MARK}",
                f"{NO_NEED_AGAIN} {NOT_SEATED_MARK}",
                f"{D12_PRIVACY_TEXT} {NOT_SEATED_MARK}",
                SHELL_MARK,
            ],
        )
        self.findings["states"]["c0_reopened_before_answer"] = {
            "http_status": ex_c0["status"],
            "paragraphs": dom_c0["paragraphs"],
            "links_count": len(dom_c0["links"]),
            "form_still_enabled": len(dom_c0["forms"]) == 1,
        }

        # ── State (c1): right after handling_was_wrong (reopened_for_correction)
        ans_wrong = self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/appeals/{aid_a}/answer",
            {"outcome": "handling_was_wrong", "reason": WRONG_ANSWER_REASON},
        )
        self.assertEqual(
            ans_wrong,
            {
                "appeal_id": aid_a,
                "outcome": "handling_was_wrong",
                "answered_by": SEAT_OKAFOR,
            },
        )
        self.findings["constructed_states"].append(
            {
                "label": "report-a-answered-handling-was-wrong",
                "route": f"POST /api/console/appeals/{aid_a}/answer",
                "actor": SEAT_OKAFOR,
                "outcome": "handling_was_wrong",
                "card_base": "reopened_for_correction",
            }
        )
        ex_c1 = self.cdp.navigate(url_a)
        dom_c1 = self._inspect_receipt_page()
        self.assertEqual(ex_c1["status"], 200)
        self.assertEqual(
            dom_c1["paragraphs"],
            [
                SAFETY_LINE,
                f"{HELD_TEXT} {ANSWER_WRONG_TEXT} {NOT_SEATED_MARK}",
                f"{REOPENED_TEXT} {NOT_SEATED_MARK}",
                f"{NO_NEED_AGAIN} {NOT_SEATED_MARK}",
                f"{D12_PRIVACY_TEXT} {NOT_SEATED_MARK}",
                SHELL_MARK,
            ],
        )
        self.assertNotIn(WRONG_ANSWER_REASON, dom_c1["bodyText"])
        self.assertNotIn(REOPEN_REASON, dom_c1["bodyText"])
        self.assertEqual(dom_c1["links"], [])
        self.assertEqual(len(dom_c1["forms"]), 1)
        self.findings["states"]["c1_handling_was_wrong_reopened"] = {
            "http_status": ex_c1["status"],
            "headers": ex_c1["responseHeaders"],
            "paragraphs": dom_c1["paragraphs"],
            "links_count": len(dom_c1["links"]),
            "form_still_enabled": True,
            "card_base": "reopened_for_correction",
        }

        # ── State (c2): after real worker.beat returns card to triage ──────
        beat_out = self._run_worker_beat_no_ai()
        self.assertGreaterEqual(beat_out.get("terminal", {}).get("returned", 0), 1)
        snap_c2 = self._db_snapshot(rep_a["card_id"], rep_a["report_id"])
        self.assertEqual(snap_c2["card"]["base"], "triaged")
        self.findings["constructed_states"].append(
            {
                "label": "report-a-returned-to-triage-by-worker-beat",
                "route": "packages.spine.worker.beat (AI=None, SMS=None, Email=None)",
                "card_base": "triaged",
                "verdict_error_sealed": True,
            }
        )
        ex_c2 = self.cdp.navigate(url_a)
        dom_c2 = self._inspect_receipt_page()
        self.assertEqual(ex_c2["status"], 200)
        self.assertEqual(
            dom_c2["paragraphs"],
            [
                SAFETY_LINE,
                f"{HELD_TEXT} {ANSWER_WRONG_TEXT} {NOT_SEATED_MARK}",
                REENTERED_TRIAGE_TEXT,
                f"{D12_PRIVACY_TEXT} {NOT_SEATED_MARK}",
                SHELL_MARK,
            ],
        )
        self.assertEqual(dom_c2["links"], [])
        self.assertEqual(len(dom_c2["forms"]), 1)
        self.findings["states"]["c2_handling_was_wrong_returned_to_triage"] = {
            "http_status": ex_c2["status"],
            "headers": ex_c2["responseHeaders"],
            "paragraphs": dom_c2["paragraphs"],
            "links_count": len(dom_c2["links"]),
            "form_still_enabled": True,
            "card_base": "triaged",
        }

        # ── State (d): outcome needing no further action (handling_stands) ──
        ex_b0 = self.cdp.navigate(url_b)
        self.assertEqual(ex_b0["status"], 200)
        self.cdp.submit_via_keyboard_and_wait(CONTEST_WORDS_B)
        snap_b_open = self._db_snapshot(rep_b["card_id"], rep_b["report_id"])
        aid_b = snap_b_open["appeals"][0]["appeal_id"]
        self.assertEqual(snap_b_open["appeals"][0]["routed_to"], SEAT_OKAFOR)
        ans_stands = self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/appeals/{aid_b}/answer",
            {"outcome": "handling_stands", "reason": STANDS_ANSWER_REASON},
        )
        self.assertEqual(
            ans_stands,
            {
                "appeal_id": aid_b,
                "outcome": "handling_stands",
                "answered_by": SEAT_OKAFOR,
            },
        )
        self.findings["constructed_states"].append(
            {
                "label": "report-b-answered-handling-stands",
                "route": f"POST /api/console/appeals/{aid_b}/answer",
                "actor": SEAT_OKAFOR,
                "outcome": "handling_stands",
                "card_base": "closed_not_campus",
            }
        )
        ex_d = self.cdp.navigate(url_b)
        dom_d = self._inspect_receipt_page()
        self.assertEqual(ex_d["status"], 200)
        # Key observation: once Contest 1 is answered, Status.folds becomes False,
        # so NOT_CAMPUS_FORM_PROMPT ("If you think that is wrong, say why in the
        # form below.") REAPPEARS right below the "handled correctly" answer,
        # with no "no further action" / "do not need to report again" message.
        self.assertEqual(
            dom_d["paragraphs"],
            [
                SAFETY_LINE,
                f"{HELD_TEXT} {ANSWER_STANDS_TEXT} {NOT_SEATED_MARK}",
                NOT_CAMPUS_SEATED,
                f"{NOT_CAMPUS_FORM_PROMPT} {NOT_SEATED_MARK}",
                f"{D12_PRIVACY_TEXT} {NOT_SEATED_MARK}",
                SHELL_MARK,
            ],
        )
        self.assertNotIn(STANDS_ANSWER_REASON, dom_d["bodyText"])
        self.assertNotIn(NO_NEED_AGAIN, dom_d["bodyText"])
        self.assertEqual(dom_d["links"], [])
        self.assertEqual(len(dom_d["forms"]), 1)
        self.findings["states"]["d_handling_stands"] = {
            "http_status": ex_d["status"],
            "headers": ex_d["responseHeaders"],
            "paragraphs": dom_d["paragraphs"],
            "links_count": len(dom_d["links"]),
            "form_still_enabled": True,
            "prompt_reappears_under_stands": True,
            "card_base": "closed_not_campus",
        }

        self._assert_ai_and_delivery_strictly_off("after test_02")
        self._assert_browser_safety("test_02")

    # ── Test 3: Checking for an answer vs second challenge & exact DB rows ─
    def test_03_checking_vs_second_challenge_prg_reload_and_db_rows(self) -> None:
        self.cdp.set_viewport(1280, 568)

        # Fresh Report C for clean delta accounting across GET, POST, reload,
        # repeat POST, new-word POST, empty/whitespace POST, and post-answer POST.
        rep_c = self._file_report(
            "m07-west-reader@example.edu",
            "Fictional West Annex service walkway light is dark.",
        )
        self._console_post(
            SEAT_DEAN,
            "POST",
            f"/api/console/cards/{rep_c['card_id']}/not-campus",
            {"reason": DISPOSITION_REASON},
        )
        url_c = f"{self.base_url}/r/{rep_c['receipt']}"
        cid_c, rid_c = rep_c["card_id"], rep_c["report_id"]

        snap_0 = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(len(snap_0["appeals"]), 0)
        self.assertEqual(len(snap_0["appeal_clocks"]), 0)
        self.assertEqual(snap_0["reports_count"], 1)
        self.assertEqual(
            [e["literal"] for e in snap_0["card_event_staging"]],
            ["report.received", "report.dispositioned"],
        )

        # 1. GET revisit in state (a) + browser reload -> GET 200, 0 appeals,
        #    +1 access.member_view staged row per GET.
        ex_get1 = self.cdp.navigate(url_c)
        self.assertEqual(ex_get1["method"], "GET")
        self.assertEqual(ex_get1["status"], 200)
        snap_get1 = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(len(snap_get1["appeals"]), 0)
        self.assertEqual(len(snap_get1["access_event_staging"]), 1)
        self.assertEqual(
            snap_get1["access_event_staging"][-1]["route"], "GET /r/{receipt}"
        )

        reload_get_ex = self.cdp.reload()
        self.assertEqual(reload_get_ex[-1]["method"], "GET")
        self.assertEqual(reload_get_ex[-1]["status"], 200)
        snap_get2 = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(len(snap_get2["appeals"]), 0)
        self.assertEqual(len(snap_get2["appeal_clocks"]), 0)
        self.assertEqual(len(snap_get2["access_event_staging"]), 2)

        # 2. First challenge via real form POST -> direct HTTP 200 (NO PRG!).
        post1_ex = self.cdp.submit_via_keyboard_and_wait(CONTEST_WORDS_C1)
        post1_doc = [e for e in post1_ex if e.get("url") == url_c][-1]
        self.assertEqual(post1_doc["method"], "POST")
        self.assertEqual(post1_doc["status"], 200)
        self.assertNotIn("location", post1_doc["responseHeaders"])
        html_after_post1 = self.cdp.eval_js("document.documentElement.outerHTML")

        snap_post1 = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(len(snap_post1["appeals"]), 1)
        self.assertEqual(snap_post1["appeals"][0]["description"], CONTEST_WORDS_C1)
        self.assertEqual(snap_post1["appeals"][0]["routed_to"], SEAT_OKAFOR)
        self.assertEqual(len(snap_post1["appeal_clocks"]), 1)
        self.assertEqual(
            [e["literal"] for e in snap_post1["card_event_staging"]],
            [
                "report.received",
                "report.dispositioned",
                "appeal.opened",
                "appeal.routed",
            ],
        )
        self.assertEqual(len(snap_post1["access_event_staging"]), 3)
        self.assertEqual(
            snap_post1["access_event_staging"][-1]["route"], "POST /r/{receipt}"
        )
        self.assertEqual(snap_post1["reports_count"], 1)

        # 3. Post-POST browser reload (Page.reload immediately after 200 POST):
        #    Direct browser observation: because POST returned 200 (no PRG 303),
        #    reloading the tab re-issues POST /r/{receipt} instead of GET!
        reload_post_ex = self.cdp.reload()
        reload_post_doc = [e for e in reload_post_ex if e.get("url") == url_c][-1]
        self.assertEqual(reload_post_doc["method"], "POST")
        self.assertEqual(reload_post_doc["status"], 200)
        html_after_reload_post = self.cdp.eval_js(
            "document.documentElement.outerHTML"
        )
        self.assertEqual(html_after_reload_post, html_after_post1)
        snap_reload_post = self._db_snapshot(cid_c, rid_c)
        # Identity-leg collapse prevented duplicate appeal/clock rows, while
        # staging another POST access.member_view.
        self.assertEqual(len(snap_reload_post["appeals"]), 1)
        self.assertEqual(len(snap_reload_post["appeal_clocks"]), 1)
        self.assertEqual(len(snap_reload_post["card_event_staging"]), 4)
        self.assertEqual(len(snap_reload_post["access_event_staging"]), 4)
        self.assertEqual(
            snap_reload_post["access_event_staging"][-1]["route"],
            "POST /r/{receipt}",
        )

        # 4. Explicit GET revisit while open (state b): identical HTML to POST!
        ex_get_b = self.cdp.navigate(url_c)
        self.assertEqual(ex_get_b["method"], "GET")
        self.assertEqual(ex_get_b["status"], 200)
        html_get_b = self.cdp.eval_js("document.documentElement.outerHTML")
        self.assertEqual(html_get_b, html_after_post1)
        snap_get_b = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(len(snap_get_b["appeals"]), 1)
        self.assertEqual(len(snap_get_b["access_event_staging"]), 5)
        self.assertEqual(
            snap_get_b["access_event_staging"][-1]["route"], "GET /r/{receipt}"
        )

        # 5. Repeat-word POST while open (state b): collapses, 200, identical HTML.
        rep_post_ex = self.cdp.submit_via_keyboard_and_wait(CONTEST_WORDS_C1)
        rep_post_doc = [e for e in rep_post_ex if e.get("url") == url_c][-1]
        self.assertEqual(rep_post_doc["method"], "POST")
        self.assertEqual(rep_post_doc["status"], 200)
        self.assertEqual(
            self.cdp.eval_js("document.documentElement.outerHTML"),
            html_after_post1,
        )
        snap_rep_post = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(len(snap_rep_post["appeals"]), 1)
        self.assertEqual(len(snap_rep_post["appeal_clocks"]), 1)
        self.assertEqual(len(snap_rep_post["card_event_staging"]), 4)
        self.assertEqual(len(snap_rep_post["access_event_staging"]), 6)

        # 6. NEW-WORD calm POST while open (state b): identity-leg collapse
        #    SILENTLY DROPS the new words, returns 200, clears textarea, and
        #    serves byte-for-byte identical HTML with zero notice!
        newword_ex = self.cdp.submit_via_keyboard_and_wait(CONTEST_WORDS_C2_NEW)
        newword_doc = [e for e in newword_ex if e.get("url") == url_c][-1]
        self.assertEqual(newword_doc["method"], "POST")
        self.assertEqual(newword_doc["status"], 200)
        self.assertEqual(
            self.cdp.eval_js("document.documentElement.outerHTML"),
            html_after_post1,
        )
        self.assertEqual(
            self.cdp.eval_js("document.getElementById('why').value"), ""
        )
        snap_newword = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(len(snap_newword["appeals"]), 1)
        self.assertEqual(len(snap_newword["appeal_clocks"]), 1)
        self.assertEqual(
            snap_newword["appeals"][0]["description"],
            CONTEST_WORDS_C1,
            "New calm words were silently discarded by identity-leg collapse",
        )
        self.assertEqual(len(snap_newword["card_event_staging"]), 4)
        self.assertEqual(len(snap_newword["access_event_staging"]), 7)

        # 7. Empty submission vs whitespace-only submission via Chrome form:
        #    (7a) Empty textarea is blocked client-side by HTML5 `required`
        #         (0 network requests, 0 DB rows).
        ex_count_before_empty = len(self.cdp.completed_exchanges)
        empty_valid = self.cdp.eval_js(
            "(() => { const ta = document.getElementById('why'); ta.value = ''; "
            "return { valid: ta.checkValidity(), msg: ta.validationMessage }; })()"
        )
        self.assertFalse(empty_valid["valid"])
        self.assertTrue(bool(empty_valid["msg"]))
        self.cdp.eval_js("document.querySelector('button[type=submit]').click()")
        self.cdp.drain_events(0.2)
        self.assertEqual(len(self.cdp.completed_exchanges), ex_count_before_empty)

        #    (7b) Whitespace-only "   " passes HTML5 `required`, submits POST,
        #         receives HTTP 422 with ZERO visible error message (byte-for-
        #         byte identical HTML to 200 GET/POST!). Reload via clean GET
        #         first so the browser's sequential focus pointer resets cleanly
        #         after step 7a's native validation popup on #why.
        self.cdp.navigate(url_c)
        ws_ex = self.cdp.submit_via_keyboard_and_wait("   ")
        ws_doc = [e for e in ws_ex if e.get("url") == url_c][-1]
        self.assertEqual(ws_doc["method"], "POST")
        self.assertEqual(ws_doc["status"], 422)
        self.assertEqual(
            self.cdp.eval_js("document.documentElement.outerHTML"),
            html_after_post1,
        )
        snap_ws = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(len(snap_ws["appeals"]), 1)
        self.assertEqual(len(snap_ws["access_event_staging"]), 9)

        # 8. Answer Report C's Contest 1 with handling_stands, then submit
        #    another contest via the still-visible form -> OPENS Contest 2!
        aid_c1 = snap_ws["appeals"][0]["appeal_id"]
        self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/appeals/{aid_c1}/answer",
            {"outcome": "handling_stands", "reason": STANDS_ANSWER_REASON},
        )
        self.cdp.navigate(url_c)
        post2_after_stands_ex = self.cdp.submit_via_keyboard_and_wait(
            CONTEST_WORDS_B2_SECOND
        )
        post2_doc = [e for e in post2_after_stands_ex if e.get("url") == url_c][-1]
        self.assertEqual(post2_doc["method"], "POST")
        self.assertEqual(post2_doc["status"], 200)
        dom_two = self._inspect_receipt_page()
        snap_two = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(len(snap_two["appeals"]), 2)
        self.assertEqual(len(snap_two["appeal_clocks"]), 2)
        self.assertEqual(snap_two["appeals"][1]["description"], CONTEST_WORDS_B2_SECOND)
        # Both dean-rivera (disposed) and r-okafor (answered Contest 1) are now
        # contested on this card, and Meridian Ridge has no other campus-wide
        # non-shield seat, so Contest 2 lands unheld (state='opened', routed_to=None).
        self.assertEqual(snap_two["appeals"][1]["state"], "opened")
        self.assertIsNone(snap_two["appeals"][1]["routed_to"])
        self.assertEqual(
            [e["literal"] for e in snap_two["card_event_staging"]],
            [
                "report.received",
                "report.dispositioned",
                "appeal.opened",
                "appeal.routed",
                "appeal.answered",
                "appeal.opened",
            ],
        )
        self.assertEqual(
            dom_two["listItems"],
            [
                f"Contest 1: {HELD_TEXT} {ANSWER_STANDS_TEXT} {NOT_SEATED_MARK}",
                f"Contest 2: {UNHELD_TEXT} {NOT_SEATED_MARK}",
            ],
        )

        # 9. Also verify post-handling_was_wrong second contest opens a second
        #    appeal row even though the report is ALREADY reopened_for_correction!
        rep_d = self._file_report(
            "m07-east-reader@example.edu",
            "Fictional East Hall stair handrail is loose.",
        )
        self._console_post(
            SEAT_DEAN,
            "POST",
            f"/api/console/cards/{rep_d['card_id']}/not-campus",
            {"reason": DISPOSITION_REASON},
        )
        url_d = f"{self.base_url}/r/{rep_d['receipt']}"
        self.cdp.navigate(url_d)
        self.cdp.submit_via_keyboard_and_wait(CONTEST_WORDS_A)
        snap_d1 = self._db_snapshot(rep_d["card_id"], rep_d["report_id"])
        aid_d1 = snap_d1["appeals"][0]["appeal_id"]
        self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/cards/{rep_d['card_id']}/reopen",
            {"reason": REOPEN_REASON},
        )
        self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/appeals/{aid_d1}/answer",
            {"outcome": "handling_was_wrong", "reason": WRONG_ANSWER_REASON},
        )
        self.cdp.navigate(url_d)
        self.cdp.submit_via_keyboard_and_wait(CONTEST_WORDS_A2_AFTER_WRONG)
        snap_d2 = self._db_snapshot(rep_d["card_id"], rep_d["report_id"])
        self.assertEqual(snap_d2["card"]["base"], "reopened_for_correction")
        self.assertEqual(len(snap_d2["appeals"]), 2)
        self.assertEqual(len(snap_d2["appeal_clocks"]), 2)

        # 10. Fold staging into spine.events (without AI) and verify exact
        #     sealed chain parity on Report C.
        with psycopg.connect(self.pg.app_dsn, autocommit=True) as conn:
            conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,)
            )
            folded = fold_staging(conn, tenant_id=TENANT_ID)
        self.assertGreater(folded["sealed"], 0)
        self.assertEqual(folded["quarantined"], 0)
        snap_c_folded = self._db_snapshot(cid_c, rid_c)
        self.assertEqual(
            [e["literal"] for e in snap_c_folded["card_events_folded"]],
            [
                "report.received",
                "report.dispositioned",
                "appeal.opened",
                "appeal.routed",
                "appeal.answered",
                "appeal.opened",
            ],
        )
        self.assertEqual(
            len(snap_c_folded["access_events_folded"]),
            len(snap_c_folded["access_event_staging"]),
        )
        self.assertEqual(snap_c_folded["reports_count"], 1)

        self.findings["check_vs_second_challenge"] = {
            "post_is_prg_redirect": False,
            "post_status": 200,
            "post_reload_method": reload_post_doc["method"],
            "post_reload_status": reload_post_doc["status"],
            "post_reload_html_identical_to_get": html_after_reload_post == html_get_b,
            "open_repeat_post_new_appeals": 0,
            "open_newword_post_new_appeals": 0,
            "open_newword_silently_dropped": True,
            "empty_blocked_client_side": True,
            "whitespace_post_status": 422,
            "whitespace_post_shows_error_text": False,
            "post_stands_second_contest_new_appeals": 1,
            "post_stands_second_contest_state": snap_two["appeals"][1]["state"],
            "post_stands_second_contest_routed_to": snap_two["appeals"][1]["routed_to"],
            "post_wrong_second_contest_new_appeals": 1,
            "folded_card_events_c": [
                e["literal"] for e in snap_c_folded["card_events_folded"]
            ],
            "folded_access_views_c": len(snap_c_folded["access_events_folded"]),
        }
        self._assert_ai_and_delivery_strictly_off("after test_03")
        self._assert_browser_safety("test_03")

    # ── Test 4: Keyboard focus order, destinations, leaving without filing ─
    def test_04_keyboard_focus_order_destinations_and_leave_without_filing(
        self,
    ) -> None:
        self.cdp.set_viewport(1280, 568)
        rep = self._file_report(
            "m07-focus-reader@example.edu",
            "Fictional Library North door automatic opener is stuck closed.",
        )
        self._console_post(
            SEAT_DEAN,
            "POST",
            f"/api/console/cards/{rep['card_id']}/not-campus",
            {"reason": DISPOSITION_REASON},
        )
        url = f"{self.base_url}/r/{rep['receipt']}"

        # Navigate from a known prior page so browser Back is testable.
        self.cdp.navigate(f"{self.base_url}/healthz")
        self.cdp.navigate(url)

        # Enumerate all focusable elements and verify exact keyboard Tab order.
        self.cdp.eval_js(
            "if (document.activeElement && document.activeElement !== document.body) "
            "{ document.activeElement.blur(); } document.body.focus();"
        )
        stops: list[dict[str, Any]] = []
        for _ in range(3):
            self.cdp.press_key("Tab", "Tab", key_code=9)
            stops.append(
                self.cdp.eval_js(
                    "(() => { const el = document.activeElement; return el ? {"
                    "tag: el.tagName, id: el.id || null, type: el.getAttribute('type'),"
                    "text: (el.innerText || '').trim(),"
                    "label: el.labels && el.labels[0] ? el.labels[0].innerText.trim() : null,"
                    "formAction: el.form ? el.form.action : null,"
                    "formMethod: el.form ? el.form.method : null"
                    "} : null; })()"
                )
            )
        self.assertEqual(stops[0]["tag"], "TEXTAREA")
        self.assertEqual(stops[0]["id"], "why")
        self.assertEqual(stops[0]["label"], CONTEST_LABEL)
        self.assertEqual(stops[0]["formAction"], url)
        self.assertEqual(stops[0]["formMethod"], "post")
        self.assertEqual(stops[1]["tag"], "BUTTON")
        self.assertEqual(stops[1]["type"], "submit")
        self.assertEqual(stops[1]["text"], CONTEST_BUTTON)
        self.assertEqual(stops[1]["formAction"], url)
        self.assertEqual(stops[1]["formMethod"], "post")
        # Third Tab exits the page's two-control cycle (no keyboard trap).
        self.assertNotIn(stops[2]["tag"], ("TEXTAREA", "BUTTON"))

        # Shift+Tab back into button -> textarea.
        self.cdp.press_key("Tab", "Tab", key_code=9, modifiers=8)
        rev1 = self.cdp.eval_js("document.activeElement.tagName")
        self.cdp.press_key("Tab", "Tab", key_code=9, modifiers=8)
        rev2 = self.cdp.eval_js("document.activeElement.tagName")
        self.assertEqual((rev1, rev2), ("BUTTON", "TEXTAREA"))

        # Escape does not dismiss or navigate, and fires 0 POSTs.
        ex_before_esc = len(self.cdp.completed_exchanges)
        self.cdp.press_key("Escape", "Escape", key_code=27)
        self.assertEqual(self.cdp.eval_js("window.location.href"), url)
        self.assertEqual(len(self.cdp.completed_exchanges), ex_before_esc)

        # Verify ZERO in-page links or non-submit buttons exist.
        dom = self._inspect_receipt_page()
        self.assertEqual(dom["links"], [])
        all_buttons = self.cdp.eval_js(
            "Array.from(document.querySelectorAll('button')).map(b => "
            "({type: b.type, text: b.innerText.trim()}))"
        )
        self.assertEqual(
            all_buttons, [{"type": "submit", "text": CONTEST_BUTTON}]
        )

        # Leave without filing via browser Back (history.back) -> 0 POSTs, 0 appeals.
        ex_before_back = len(self.cdp.completed_exchanges)
        self.cdp.eval_js("window.history.back()")
        back_deadline = time.monotonic() + 10.0
        after_back_url = ""
        while time.monotonic() < back_deadline:
            self.cdp.drain_events(0.1)
            after_back_url = self.cdp.eval_js("window.location.href")
            if after_back_url == f"{self.base_url}/healthz":
                break
        self.assertEqual(after_back_url, f"{self.base_url}/healthz")
        back_posts = [
            e
            for e in self.cdp.completed_exchanges[ex_before_back:]
            if e.get("method") == "POST"
        ]
        self.assertEqual(back_posts, [])
        snap = self._db_snapshot(rep["card_id"], rep["report_id"])
        self.assertEqual(len(snap["appeals"]), 0)
        self.assertEqual(len(snap["appeal_clocks"]), 0)

        # Verify direct bookmark/link entry in a fresh browser tab has
        # history.length == 1 (so browser Back cannot leave the receipt page;
        # only closing the tab/window or editing the address bar leaves).
        fresh_target = self.cdp.send("Target.createTarget", {"url": url})
        fresh_tid = fresh_target["targetId"]
        try:
            fresh_session = self.cdp.send(
                "Target.attachToTarget",
                {"targetId": fresh_tid, "flatten": False},
            )
            self.assertTrue(bool(fresh_session.get("sessionId")))
            # Query history.length on the fresh target via HTTP /json/list + WS.
            port_file = pathlib.Path(self.cdp.profile_dir) / "DevToolsActivePort"
            debug_port = int(port_file.read_text(encoding="utf-8").splitlines()[0])
            with urllib.request.urlopen(
                f"http://127.0.0.1:{debug_port}/json/list", timeout=10
            ) as resp:
                targets = json.loads(resp.read().decode("utf-8"))
            fresh_ws_url = next(
                t["webSocketDebuggerUrl"]
                for t in targets
                if t.get("id") == fresh_tid
            )
            fresh_ws = _MinimalWebSocket(fresh_ws_url, timeout=15.0)
            try:
                deadline = time.monotonic() + 10.0
                fresh_info = None
                while time.monotonic() < deadline:
                    fresh_ws.send_text(
                        json.dumps(
                            {
                                "id": 1,
                                "method": "Runtime.evaluate",
                                "params": {
                                    "expression": (
                                        "({readyState: document.readyState, "
                                        "href: window.location.href, "
                                        "historyLength: window.history.length, "
                                        "linksCount: document.querySelectorAll('a').length})"
                                    ),
                                    "returnByValue": True,
                                },
                            }
                        )
                    )
                    reply = json.loads(fresh_ws.recv_text(timeout=5.0))
                    val = reply.get("result", {}).get("result", {}).get("value")
                    if (
                        isinstance(val, dict)
                        and val.get("readyState") == "complete"
                        and val.get("href") == url
                    ):
                        fresh_info = val
                        break
                    time.sleep(0.05)
                self.assertIsNotNone(fresh_info)
                self.assertEqual(fresh_info["historyLength"], 1)
                self.assertEqual(fresh_info["linksCount"], 0)
            finally:
                fresh_ws.close()
        finally:
            self.cdp.send("Target.closeTarget", {"targetId": fresh_tid})

        snap_after_fresh_close = self._db_snapshot(
            rep["card_id"], rep["report_id"]
        )
        self.assertEqual(len(snap_after_fresh_close["appeals"]), 0)
        self.assertEqual(len(snap_after_fresh_close["appeal_clocks"]), 0)

        self.findings["focus_and_leave"] = {
            "tab_stops": stops[:2],
            "third_tab_target": stops[2]["tag"],
            "reverse_shift_tab_order": [rev1, rev2],
            "in_page_links_count": 0,
            "in_page_leave_control_present": False,
            "escape_leaves_page": False,
            "history_back_leaves_without_post": True,
            "history_back_new_appeals": 0,
            "direct_tab_history_length": fresh_info["historyLength"],
            "direct_tab_close_new_appeals": 0,
            "direct_bookmark_tab_leave_mechanism": (
                "close tab/window or edit address bar (history.length==1; "
                "no in-page leave/back/done link or button)"
            ),
        }
        self._assert_ai_and_delivery_strictly_off("after test_04")
        self._assert_browser_safety("test_04")

    # ── Test 5: Short & enlarged reading + first arrival at form after scroll
    def test_05_short_and_enlarged_reading_with_first_arrival_after_scroll(
        self,
    ) -> None:
        # Prepare all four states cleanly so every state is measured across
        # (1280x568, 320x568) x (100% / 16px root, 200% / 32px root).
        def make_closed(tag: str) -> dict[str, Any]:
            r = self._file_report(
                f"m07-layout-{tag}@example.edu",
                f"Fictional {tag} Hall outdoor walkway lamp is out.",
            )
            self._console_post(
                SEAT_DEAN,
                "POST",
                f"/api/console/cards/{r['card_id']}/not-campus",
                {"reason": DISPOSITION_REASON},
            )
            return r

        rep_a = make_closed("state-a")
        rep_b = make_closed("state-b")
        rep_c1 = make_closed("state-c1")
        rep_c2 = make_closed("state-c2")
        rep_d = make_closed("state-d")

        # Drive b, c1 (reopened_for_correction + handling_was_wrong), c2
        # (+ worker beat -> returned to triage), and d (handling_stands).
        self.cdp.set_viewport(1280, 568)
        for rep, words in (
            (rep_b, CONTEST_WORDS_A),
            (rep_c1, CONTEST_WORDS_A),
            (rep_c2, CONTEST_WORDS_A),
            (rep_d, CONTEST_WORDS_B),
        ):
            self.cdp.navigate(f"{self.base_url}/r/{rep['receipt']}")
            self.cdp.submit_via_keyboard_and_wait(words)

        # First advance c2 through reopen + handling_was_wrong + worker.beat
        # -> returned to triage; THEN reopen + handling_was_wrong on c1 so c1
        # stays at reopened_for_correction!
        aid_c2 = self._db_snapshot(rep_c2["card_id"], rep_c2["report_id"])[
            "appeals"
        ][0]["appeal_id"]
        self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/cards/{rep_c2['card_id']}/reopen",
            {"reason": REOPEN_REASON},
        )
        self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/appeals/{aid_c2}/answer",
            {"outcome": "handling_was_wrong", "reason": WRONG_ANSWER_REASON},
        )
        self._run_worker_beat_no_ai()

        aid_c1 = self._db_snapshot(rep_c1["card_id"], rep_c1["report_id"])[
            "appeals"
        ][0]["appeal_id"]
        self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/cards/{rep_c1['card_id']}/reopen",
            {"reason": REOPEN_REASON},
        )
        self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/appeals/{aid_c1}/answer",
            {"outcome": "handling_was_wrong", "reason": WRONG_ANSWER_REASON},
        )

        aid_d = self._db_snapshot(rep_d["card_id"], rep_d["report_id"])[
            "appeals"
        ][0]["appeal_id"]
        self._console_post(
            SEAT_OKAFOR,
            "POST",
            f"/api/console/appeals/{aid_d}/answer",
            {"outcome": "handling_stands", "reason": STANDS_ANSWER_REASON},
        )

        state_urls = {
            "a_initial": (f"{self.base_url}/r/{rep_a['receipt']}", rep_a),
            "b_open": (f"{self.base_url}/r/{rep_b['receipt']}", rep_b),
            "c1_wrong_reopened": (f"{self.base_url}/r/{rep_c1['receipt']}", rep_c1),
            "c2_wrong_returned": (f"{self.base_url}/r/{rep_c2['receipt']}", rep_c2),
            "d_stands": (f"{self.base_url}/r/{rep_d['receipt']}", rep_d),
        }

        probe_js = r"""(() => {
          const vw = window.innerWidth;
          const vh = window.innerHeight;
          const docEl = document.documentElement;
          const body = document.body;
          const rectOf = (el) => {
            if (!el) return null;
            const r = el.getBoundingClientRect();
            return {
              top: Math.round(r.top * 10) / 10,
              bottom: Math.round(r.bottom * 10) / 10,
              left: Math.round(r.left * 10) / 10,
              right: Math.round(r.right * 10) / 10,
              width: Math.round(r.width * 10) / 10,
              height: Math.round(r.height * 10) / 10,
              fullyInFold: r.top >= 0 && r.bottom <= vh && r.left >= 0 && r.right <= vw,
              partiallyInFold: r.bottom > 0 && r.top < vh,
              belowFold: r.top >= vh,
              aboveFoldScrolledOut: r.bottom <= 0,
              partiallyCutAtTop: r.top < 0 && r.bottom > 0,
              clippedHorizontally: r.left < -0.5 || r.right > vw + 0.5,
            };
          };
          const hitTest = (el) => {
            if (!el) return null;
            const r = el.getBoundingClientRect();
            const cx = r.left + r.width / 2;
            const cy = r.top + r.height / 2;
            if (cx < 0 || cx > vw || cy < 0 || cy > vh) {
              return { inViewport: false, hitSelfOrChild: false, hitTag: null };
            }
            const hit = document.elementFromPoint(cx, cy);
            return {
              inViewport: true,
              hitSelfOrChild: Boolean(hit && (hit === el || el.contains(hit) || hit.contains(el))),
              hitTag: hit ? hit.tagName + (hit.id ? '#' + hit.id : '') : null,
            };
          };
          const ps = Array.from(document.querySelectorAll('body > p'));
          const safety = ps[0] || null;
          const h1 = document.querySelector('h1');
          const form = document.querySelector('form');
          const label = form ? form.querySelector('label') : null;
          const textarea = document.getElementById('why');
          const button = document.querySelector('button[type=submit]');
          const small = document.querySelector('small');
          const linksCount = document.querySelectorAll('a').length;

          // Identify semantic paragraphs by text content.
          const findP = (pred) => ps.find(p => pred(p.innerText)) || null;
          const contestEl = findP(t => t.startsWith('You said this was wrong.'));
          const dispositionEl = findP(t =>
            t.startsWith('Your report is not something') ||
            t.startsWith('Your report was opened again.') ||
            t.startsWith('Your report was looked at again.')
          );
          const whoOwesEl = findP(t =>
            t.includes('A named human holds that.') ||
            t.includes('a person will look at it next') ||
            t.includes('We do not know yet what happens next.')
          );

          // Check clipping and pairwise overlap among leaf visible blocks/controls.
          const items = Array.from(
            document.querySelectorAll('h1, body > p, ul li, form label, textarea, button')
          );
          let clippedCount = 0;
          const rects = items.map(el => {
            const r = el.getBoundingClientRect();
            if (r.left < -0.5 || r.right > vw + 0.5) clippedCount += 1;
            return { el, r };
          });
          let overlapCount = 0;
          for (let i = 0; i < rects.length; i++) {
            for (let j = i + 1; j < rects.length; j++) {
              const a = rects[i], b = rects[j];
              if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
              const ox = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
              const oy = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
              if (ox > 1 && oy > 1) overlapCount += 1;
            }
          }

          return {
            innerWidth: vw,
            innerHeight: vh,
            scrollWidth: docEl.scrollWidth,
            scrollHeight: docEl.scrollHeight,
            scrollY: Math.round(window.scrollY),
            horizontalOverflowPx: Math.max(0, docEl.scrollWidth - vw),
            computedFonts: {
              html: getComputedStyle(docEl).fontSize,
              body: getComputedStyle(body).fontSize,
              h1: h1 ? getComputedStyle(h1).fontSize : null,
              p: safety ? getComputedStyle(safety).fontSize : null,
              label: label ? getComputedStyle(label).fontSize : null,
              textarea: textarea ? getComputedStyle(textarea).fontSize : null,
              button: button ? getComputedStyle(button).fontSize : null,
              small: small ? getComputedStyle(small).fontSize : null,
              bodyMarginTop: getComputedStyle(body).marginTop,
              bodyMaxWidth: getComputedStyle(body).maxWidth,
            },
            clippedCount,
            overlapCount,
            linksCount,
            elements: {
              safety: rectOf(safety),
              heading: rectOf(h1),
              contestHistory: rectOf(contestEl),
              disposition: rectOf(dispositionEl),
              whoOwesWhat: rectOf(whoOwesEl),
              form: rectOf(form),
              label: rectOf(label),
              textarea: rectOf(textarea),
              submit: rectOf(button),
            },
            hitTests: {
              label: hitTest(label),
              textarea: hitTest(textarea),
              submit: hitTest(button),
            },
          };
        })()"""

        matrix: dict[str, Any] = {}
        for state_key, (url, rep_meta) in state_urls.items():
            for vw, vh in ((1280, 568), (320, 568)):
                self.cdp.set_viewport(vw, vh)
                for root_px, type_label in ((16, "100pct_16px"), (32, "200pct_32px")):
                    cell_key = f"{state_key}__{vw}x{vh}__{type_label}"
                    self.cdp.navigate(url)
                    if root_px != 16:
                        self.cdp.eval_js(
                            f"document.documentElement.style.fontSize = '{root_px}px';"
                        )
                    self.cdp.eval_js("window.scrollTo(0, 0);")
                    top_metrics = self.cdp.eval_js(probe_js)

                    # Universal layout invariants across every viewport/type cell.
                    self.assertEqual(
                        top_metrics["horizontalOverflowPx"],
                        0,
                        f"Horizontal overflow at {cell_key}: {top_metrics}",
                    )
                    self.assertEqual(
                        top_metrics["clippedCount"],
                        0,
                        f"Clipped elements at {cell_key}: {top_metrics}",
                    )
                    self.assertEqual(
                        top_metrics["overlapCount"],
                        0,
                        f"Overlapping elements at {cell_key}: {top_metrics}",
                    )
                    self.assertEqual(top_metrics["linksCount"], 0)

                    # CRITICAL DIRECT FINDING ON 200% ENLARGED ROOT TYPE (32px):
                    # ride_back._html sets `<body style='font:16px/1.5 system-ui;
                    # margin:2rem auto;max-width:34rem'>`: hardcoded `16px`
                    # overrides the 32px root font so body/p/label stay 16px,
                    # while `margin: 2rem` DOUBLES to 64px top/bottom!
                    if root_px == 32:
                        self.assertEqual(
                            top_metrics["computedFonts"]["html"], "32px"
                        )
                        self.assertEqual(
                            top_metrics["computedFonts"]["body"], "16px"
                        )
                        self.assertEqual(
                            top_metrics["computedFonts"]["p"], "16px"
                        )
                        self.assertEqual(
                            top_metrics["computedFonts"]["bodyMarginTop"],
                            "64px",
                        )
                        self.assertEqual(
                            top_metrics["computedFonts"]["bodyMaxWidth"],
                            "1088px",
                        )
                    else:
                        self.assertEqual(
                            top_metrics["computedFonts"]["html"], "16px"
                        )
                        self.assertEqual(
                            top_metrics["computedFonts"]["body"], "16px"
                        )
                        self.assertEqual(
                            top_metrics["computedFonts"]["bodyMarginTop"],
                            "32px",
                        )

                    # ── FIRST ARRIVAL AT THE FORM AFTER SCROLLING ──────────
                    # Scroll down to the form (revealing label, textarea, submit),
                    # inspect elementFromPoint + which context scrolled out.
                    self.cdp.eval_js(
                        "document.querySelector('form').scrollIntoView("
                        "{block: 'end', behavior: 'instant'});"
                    )
                    after_scroll = self.cdp.eval_js(probe_js)
                    self.assertTrue(
                        after_scroll["hitTests"]["label"]["hitSelfOrChild"],
                        f"label obscured after scroll at {cell_key}",
                    )
                    self.assertTrue(
                        after_scroll["hitTests"]["textarea"]["hitSelfOrChild"],
                        f"textarea obscured after scroll at {cell_key}",
                    )
                    self.assertTrue(
                        after_scroll["hitTests"]["submit"]["hitSelfOrChild"],
                        f"submit obscured after scroll at {cell_key}",
                    )

                    # Now test keyboard-only FIRST ARRIVAL from scrollY=0 via Tab,
                    # then Tab to submit, then leave without submitting!
                    self.cdp.eval_js(
                        "if (document.activeElement && document.activeElement !== document.body) "
                        "{ document.activeElement.blur(); } "
                        "window.scrollTo(0, 0);"
                    )
                    ex_before_kbd = len(self.cdp.completed_exchanges)
                    appeals_before_kbd = len(
                        self._db_snapshot(
                            rep_meta["card_id"], rep_meta["report_id"]
                        )["appeals"]
                    )

                    self.cdp.press_key("Tab", "Tab", key_code=9)
                    tab1_state = self.cdp.eval_js(
                        "(() => { const el = document.activeElement; return {"
                        "activeTag: el ? el.tagName : null, activeId: el ? el.id : null,"
                        "scrollY: Math.round(window.scrollY)}; })()"
                    )
                    tab1_metrics = self.cdp.eval_js(probe_js)
                    self.assertEqual(tab1_state["activeTag"], "TEXTAREA")
                    self.assertEqual(tab1_state["activeId"], "why")
                    self.assertTrue(
                        tab1_metrics["hitTests"]["textarea"]["hitSelfOrChild"],
                        f"textarea obscured on first Tab arrival at {cell_key}",
                    )

                    self.cdp.press_key("Tab", "Tab", key_code=9)
                    tab2_state = self.cdp.eval_js(
                        "(() => { const el = document.activeElement; return {"
                        "activeTag: el ? el.tagName : null, "
                        "activeText: el ? (el.innerText || '').trim() : null,"
                        "scrollY: Math.round(window.scrollY)}; })()"
                    )
                    tab2_metrics = self.cdp.eval_js(probe_js)
                    self.assertEqual(tab2_state["activeTag"], "BUTTON")
                    self.assertEqual(tab2_state["activeText"], CONTEST_BUTTON)
                    self.assertTrue(
                        tab2_metrics["hitTests"]["submit"]["hitSelfOrChild"],
                        f"submit obscured on second Tab arrival at {cell_key}",
                    )

                    # Leave without submitting: Tab past submit, navigate to /healthz.
                    self.cdp.press_key("Tab", "Tab", key_code=9)
                    tab3_tag = self.cdp.eval_js(
                        "document.activeElement ? document.activeElement.tagName : null"
                    )
                    self.assertNotIn(tab3_tag, ("TEXTAREA", "BUTTON"))
                    self.cdp.navigate(f"{self.base_url}/healthz")

                    posts_during_kbd = [
                        e
                        for e in self.cdp.completed_exchanges[ex_before_kbd:]
                        if e.get("method") == "POST"
                    ]
                    self.assertEqual(posts_during_kbd, [])
                    appeals_after_kbd = len(
                        self._db_snapshot(
                            rep_meta["card_id"], rep_meta["report_id"]
                        )["appeals"]
                    )
                    self.assertEqual(appeals_after_kbd, appeals_before_kbd)

                    matrix[cell_key] = {
                        "scrollHeight": top_metrics["scrollHeight"],
                        "scrollWidth": top_metrics["scrollWidth"],
                        "horizontalOverflowPx": top_metrics["horizontalOverflowPx"],
                        "clippedCount": top_metrics["clippedCount"],
                        "overlapCount": top_metrics["overlapCount"],
                        "computedFonts": top_metrics["computedFonts"],
                        "initial_fold": {
                            k: (
                                {
                                    "top": v["top"],
                                    "bottom": v["bottom"],
                                    "fullyInFold": v["fullyInFold"],
                                    "belowFold": v["belowFold"],
                                }
                                if v
                                else None
                            )
                            for k, v in top_metrics["elements"].items()
                        },
                        "after_scroll_to_form": {
                            "scrollY": after_scroll["scrollY"],
                            "safetyScrolledOut": (
                                after_scroll["elements"]["safety"][
                                    "aboveFoldScrolledOut"
                                ]
                                if after_scroll["elements"]["safety"]
                                else None
                            ),
                            "contestScrolledOut": (
                                after_scroll["elements"]["contestHistory"][
                                    "aboveFoldScrolledOut"
                                ]
                                if after_scroll["elements"]["contestHistory"]
                                else None
                            ),
                            "dispositionScrolledOut": (
                                after_scroll["elements"]["disposition"][
                                    "aboveFoldScrolledOut"
                                ]
                                if after_scroll["elements"]["disposition"]
                                else None
                            ),
                            "hitTests": after_scroll["hitTests"],
                        },
                        "first_tab_from_top": {
                            "tab1_scrollY": tab1_state["scrollY"],
                            "tab1_safetyScrolledOut": (
                                tab1_metrics["elements"]["safety"][
                                    "aboveFoldScrolledOut"
                                ]
                                if tab1_metrics["elements"]["safety"]
                                else None
                            ),
                            "tab1_headingScrolledOut": (
                                tab1_metrics["elements"]["heading"][
                                    "aboveFoldScrolledOut"
                                ]
                                if tab1_metrics["elements"]["heading"]
                                else None
                            ),
                            "tab1_contestScrolledOut": (
                                tab1_metrics["elements"]["contestHistory"][
                                    "aboveFoldScrolledOut"
                                ]
                                if tab1_metrics["elements"]["contestHistory"]
                                else None
                            ),
                            "tab1_contestPartiallyCutAtTop": (
                                tab1_metrics["elements"]["contestHistory"][
                                    "partiallyCutAtTop"
                                ]
                                if tab1_metrics["elements"]["contestHistory"]
                                else None
                            ),
                            "tab1_dispositionScrolledOut": (
                                tab1_metrics["elements"]["disposition"][
                                    "aboveFoldScrolledOut"
                                ]
                                if tab1_metrics["elements"]["disposition"]
                                else None
                            ),
                            "tab1_textareaRect": tab1_metrics["elements"]["textarea"],
                            "tab2_scrollY": tab2_state["scrollY"],
                            "tab2_submitRect": tab2_metrics["elements"]["submit"],
                            "tab3_exited_form_tag": tab3_tag,
                            "left_without_post": True,
                        },
                    }

        # Explicitly verify that on narrow short viewport (320x568), longer
        # states genuinely exceed 568px and put the form/submit below the fold,
        # requiring scroll to arrive at the form.
        for key in (
            "c1_wrong_reopened__320x568__100pct_16px",
            "c1_wrong_reopened__320x568__200pct_32px",
            "c2_wrong_returned__320x568__100pct_16px",
            "c2_wrong_returned__320x568__200pct_32px",
            "d_stands__320x568__100pct_16px",
            "d_stands__320x568__200pct_32px",
        ):
            self.assertGreater(
                matrix[key]["scrollHeight"],
                568,
                f"Expected vertical scroll on 320x568 for {key}",
            )
            self.assertFalse(
                matrix[key]["initial_fold"]["submit"]["fullyInFold"],
                f"Expected submit below/outside initial 568px fold for {key}",
            )
            self.assertGreater(
                matrix[key]["after_scroll_to_form"]["scrollY"],
                0,
                f"Expected non-zero scrollY arriving at form for {key}",
            )
            self.assertGreater(
                matrix[key]["first_tab_from_top"]["tab1_scrollY"],
                0,
                f"Expected first Tab from top to auto-scroll down at {key}",
            )

        self.findings["short_enlarged_reading"] = matrix
        if os.environ.get("M07_DUMP_FINDINGS") == "1":
            print("\n=== M07_FINDINGS_JSON_START ===")
            print(json.dumps(self.findings, indent=2, sort_keys=True))
            print("=== M07_FINDINGS_JSON_END ===", flush=True)

        self._assert_ai_and_delivery_strictly_off("after test_05")
        self._assert_browser_safety("test_05")


if __name__ == "__main__":
    unittest.main()
