"""Live baseline investigation witness: M12 repair-return on main@60b7c032.

Exercises the real product stack end-to-end on `main@60b7c032` (short tree
`99b828b09831`) with ZERO tracked edits:
  - real PostgreSQL 18 (`SPINE_TEST_WORKER=5873`, non-superuser `spine_app`
    with `FORCE RLS`, real migrations, real `worker.beat` with local synthetic
    RFC-3161 TSA),
  - real loopback FastAPI (`packages/spine/api/app.py`) serving a temp-built
    Vite SPA (using read-only `/tmp/ux-review-ws/repo/web/node_modules`, never
    touching worktree `web/` or any tracked file),
  - webhook signature enforcement ON (`SPINE_WEBHOOK_REQUIRE_SIGNATURE=1`,
    `X-Libration-Signature` HMAC-SHA256 on `POST /webhooks/sms/inbound`),
  - closed local fake SMS/email wires (`wire="fake"`), zero external traffic,
  - live headless Chrome 159 via raw stdlib RFC-6455 CDP with CDP `Fetch`
    post-commit response drops (`requestStage="Response"`) and hardened PGID
    teardown (`start_new_session=True`, `os.killpg` SIGTERM -> SIGKILL,
    `shutil.rmtree(..., ignore_errors=True)`).

Covers the five live M12 baseline witnesses:
  1. `test_1_written_sms_path_first_unsupported_step_and_side_effects`:
     SMS intake reply (no receipt link), operator `Ask 1` approval in Chrome 159
     `CardWorkActions.tsx` + `worker.beat` dispatch, first unsupported step on
     written SMS path (`"YES"` -> TCPA consent, `"NO"` / `"No, the door is still
     jammed"` -> brand-new disconnected report/card), contrasted with supported
     browser path `/n/{tok_1}`.
  2. `test_2_multi_cycle_no_resume_ask2_no2_member_missing_ack_and_operator_console`:
     Multi-cycle `Ask 1 No` (with post-commit response drop) -> work resumes
     (`worker.beat` auto-drafts `wo_2`, Chrome `Close work order` cause `done`)
     -> `Ask 2` approved & dispatched -> earlier vs. current SMS & HTML
     comparison -> `Ask 2 No #2` (with post-commit response drop) -> both links
     indistinguishable raw JSON `404` -> full authorized operator console audit
     (`Storm`, `StaleTasks`, `Holds`, `CardWorkActions` refusals, `Ledger`
     before and after `worker.beat` fold) -> live Chrome 159 `StaleTasks`
     resolution recovery -> `Ask 3` approval succeeds.
  3. `test_3_yes_comparison_cycle2_no_then_yes_and_cycle1_direct_yes`:
     Sub-case 3A (`Ask 1 No -> resume -> Ask 2 Yes`) and Sub-case 3B (direct
     Cycle-1 `Yes` with post-commit response drop): identical `thanks()`,
     identical raw JSON `404` revisit, pre-beat vs. post-beat `Storm`, `Holds`,
     `StaleTasks`, `CardWorkActions`, `Ledger`, and `worker.beat` terminal
     transition to `('resolved', 'verified_resolved', 'protect_complete')`.
  4. `test_4_unsure_return_and_spent_ask1_isolation`:
     Cycle-2 `"I can't tell from here"` (`/n/{tok_2}/unsure`): identical
     `thanks()`, `unsure_at` set while `state='sent'`, link remains live `200`
     with all 3 buttons, `unsure_at` absent from `Holds`, spent `Ask 1`
     (`POST /n/{tok_1}/yes`) returns raw JSON `404` without mutating `Ask 2`,
     and subsequent `Yes` on `/n/{tok_2}` succeeds cleanly.
  5. `test_5_authority_shield_separation_and_person_b_isolation`:
     `shield-officer` `403` (`ShieldSeatRefused`, `code='shield_seat'`) on
     ride-back approval, stale-task read/resolve, and attestation; `401` for
     unauthenticated callers; `422` for non-UUID/uppercase tokens; byte-exact
     `404` anti-oracle parity between unknown UUID and spent `tok_1`/`tok_2`;
     and untouched Person B (`+12015550169`) isolation across all actions.

Fictional local fixtures ONLY (`@example.edu`, `+12015550161`..`+12015550169`).
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import re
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
from unittest import mock
import urllib.request
import uuid
from zoneinfo import ZoneInfo

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import httpx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import ride_back, roles, worker  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import webhook_auth  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.notify.sms import SendRefused  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402

# ── Fictional local fixtures (strictly reserved test addresses/numbers) ─────
PW = "meridian-sandbox"
APP_PW = "spine-app-m12-repair-return-local"
SESSION_SECRET = "baseline-m12-repair-return-session-secret-60b7c032"
SMS_WEBHOOK_SECRET = "baseline-m12-sms-webhook-secret-60b7c032"
CAMPUS_TZ = "America/Los_Angeles"
POLICY_REF = "retention/v0:notice-delivery (fictional-m12)"
HTTP_TIMEOUT = 25.0

DEAN = "dean-rivera"
OPS = "ops-lead"
SHIELD = "shield-officer"

DISPLAY_NAMES = {
    DEAN: "Dean Rivera (fictional)",
    OPS: "Ops Lead (fictional)",
    SHIELD: "Shield Officer (fictional)",
}

# Strictly fictional reserved NANP 555-0161..0169 endpoints.
EP_ONCALL_PRIMARY = "+12015550161"
EP_ONCALL_BACKUP = "+12015550162"
EP_MEMBER_A = "+12015550163"
EP_MEMBER_B = "+12015550164"
EP_MEMBER_C = "+12015550165"
EP_MEMBER_D = "+12015550166"
EP_MEMBER_E = "+12015550167"
EP_MEMBER_F = "+12015550168"
EP_PERSON_B = "+12015550169"

DESK_NODE = "seat-m12-facilities"
ENTRANCES = {
    "a": ("ent-m12-north", "North Courtyard Entrance", "m12-member-a", EP_MEMBER_A),
    "b": ("ent-m12-south", "South Courtyard Entrance", "m12-member-b", EP_MEMBER_B),
    "c": ("ent-m12-east", "East Ramp Entrance", "m12-member-c", EP_MEMBER_C),
    "d": ("ent-m12-west", "West Ramp Entrance", "m12-member-d", EP_MEMBER_D),
    "e": ("ent-m12-atrium", "Atrium Glass Entrance", "m12-member-e", EP_MEMBER_E),
    "f": ("ent-m12-garden", "Garden Gate Entrance", "m12-member-f", EP_MEMBER_F),
    "person_b": ("ent-m12-personb", "Library Arcade Entrance", "m12-person-b", EP_PERSON_B),
}

WINDOW_BUSINESS = lambda _now: "business_hours"  # noqa: E731

SHARED_NODE_MODULES = pathlib.Path("/tmp/ux-review-ws/repo/web/node_modules")
CHROME_CANDIDATES = (
    os.environ.get("CHROME_BIN") or "",
    os.environ.get("LIBRATION_BROWSER_SHELL") or "",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
)

# ── Verbatim expected strings on main@60b7c032 ──────────────────────────────
EXPECTED_INTAKE_ADMITTED_REPLY = (
    "Your report was received. " + app_mod.SMS_SAFETY_LINE
)
EXPECTED_SMS_START_REPLY = app_mod.SMS_START_REPLY
EXPECTED_RAW_404_JSON = '{"detail":"no such notice page"}'
EXPECTED_RIDE_BACK_THANKS_TEXT = ride_back.THANKS
EXPECTED_RIDE_BACK_SAFETY = ride_back.SAFETY
EXPECTED_RIDE_BACK_QUESTION = ride_back.QUESTIONS["access.entrance"]
EXPECTED_RIDE_BACK_BUTTONS = list(ride_back.BUTTONS.values())
EXPECTED_DRAFT_MARK = ride_back.DRAFT_MARK
EXPECTED_THANKS_HTML = ride_back.thanks()


def _find_chrome() -> str:
    for candidate in CHROME_CANDIDATES:
        if candidate and pathlib.Path(candidate).is_file():
            return candidate
    raise RuntimeError("Headless Chrome binary not found for CDP tests")


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _build_spa_into_tempdir() -> tuple[pathlib.Path, pathlib.Path]:
    """Build Vite SPA from worktree `web/` into fresh `tempfile.mkdtemp()` dirs
    using read-only `/tmp/ux-review-ws/repo/web/node_modules`, never writing
    to worktree `web/dist` or any tracked file."""
    web_src = REPO / "web"
    node_modules = SHARED_NODE_MODULES
    if not node_modules.is_dir():
        raise RuntimeError(f"Read-only node_modules missing: {node_modules}")
    vite_bin = node_modules / ".bin" / "vite"
    if not vite_bin.exists():
        raise RuntimeError(f"Vite binary missing: {vite_bin}")

    build_root = pathlib.Path(tempfile.mkdtemp(prefix="m12-rb-vite-work-"))
    out_dir = pathlib.Path(tempfile.mkdtemp(prefix="m12-rb-vite-dist-"))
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


class _RecordingSmsWire:
    """Closed local SMS wire matching `notify/provider.opened` (`wire='fake'`)."""

    wire = "fake"

    def __init__(self, refuse: set[str] | None = None) -> None:
        self.refuse = set(refuse or ())
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if endpoint in self.refuse:
            raise SendRefused("carrier refused fictional test number")
        self.sent.append({"endpoint": endpoint, "body": body, "client_ref": client_ref})
        return f"SM-m12-{len(self.sent)}-{client_ref[:8]}"


class _RecordingMailWire:
    """Closed local email wire (`wire='fake'`)."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        self.sent.append(
            {"endpoint": endpoint, "subject": subject, "body": body, "client_ref": client_ref}
        )
        return f"EM-m12-{len(self.sent)}-{client_ref[:8]}"


class _LoopbackServer:
    """Real loopback uvicorn FastAPI server in a daemon thread."""

    def __init__(self, app_obj, port: int) -> None:
        self.port = port
        self.base_url = f"http://127.0.0.1:{port}"
        config = uvicorn.Config(
            app_obj,
            host="127.0.0.1",
            port=port,
            log_level="error",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(target=self._server.run, daemon=True)

    def start(self) -> None:
        self._thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if self._server.started:
                try:
                    with socket.create_connection(("127.0.0.1", self.port), timeout=0.5):
                        return
                except OSError:
                    pass
            time.sleep(0.05)
        raise RuntimeError(f"Loopback FastAPI server did not listen on {self.base_url}")

    def stop(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10.0)


class _StdlibWebSocket:
    """Minimal stdlib RFC-6455 loopback WebSocket client for Chrome CDP."""

    def __init__(self, ws_url: str, timeout: float = 20.0) -> None:
        if not ws_url.startswith("ws://"):
            raise ValueError(f"Expected ws:// URL, got {ws_url!r}")
        rest = ws_url[len("ws://"):]
        hostport, path = rest.split("/", 1)
        host, port_s = hostport.split(":", 1)
        self._sock = socket.create_connection((host, int(port_s)), timeout=timeout)
        self._sock.settimeout(timeout)
        self._buf = bytearray()

        key = base64.b64encode(secrets.token_bytes(16)).decode("ascii")
        req = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {hostport}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self._sock.sendall(req.encode("ascii"))
        while b"\r\n\r\n" not in self._buf:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise RuntimeError("WebSocket handshake closed before header end")
            self._buf.extend(chunk)
        header_end = self._buf.index(b"\r\n\r\n")
        header = bytes(self._buf[:header_end]).decode("iso-8859-1")
        del self._buf[:header_end + 4]
        status_line = header.splitlines()[0]
        if " 101 " not in status_line:
            raise RuntimeError(f"WebSocket handshake failed: {status_line}")
        expected = base64.b64encode(
            hashlib.sha1(
                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")
            ).digest()
        ).decode("ascii")
        if expected not in header:
            raise RuntimeError("WebSocket Sec-WebSocket-Accept mismatch")

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise EOFError("WebSocket closed mid-frame")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def send_frame(self, payload: bytes, opcode: int = 0x1) -> None:
        mask = secrets.token_bytes(4)
        length = len(payload)
        head = bytearray([0x80 | opcode])
        if length < 126:
            head.append(0x80 | length)
        elif length < 65536:
            head.append(0x80 | 126)
            head.extend(struct.pack("!H", length))
        else:
            head.append(0x80 | 127)
            head.extend(struct.pack("!Q", length))
        head.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
        self._sock.sendall(bytes(head) + masked)

    def send_text(self, text: str) -> None:
        self.send_frame(text.encode("utf-8"), opcode=0x1)

    def recv_text(self, timeout: float = 20.0) -> str:
        self._sock.settimeout(timeout)
        fragments = bytearray()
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
                raise EOFError("WebSocket received CLOSE frame")
            if opcode == 0x9:
                self.send_frame(data, opcode=0xA)
                continue
            if opcode == 0xA:
                continue
            fragments.extend(data)
            if fin:
                return fragments.decode("utf-8")

    def close(self) -> None:
        try:
            self.send_frame(b"", opcode=0x8)
        except OSError:
            pass
        try:
            self._sock.close()
        except OSError:
            pass


class ChromeCdpSession:
    """Isolated headless Chrome 159 CDP browser session with hardened PGID
    teardown (`start_new_session=True`, `os.killpg` SIGTERM -> SIGKILL,
    `shutil.rmtree(..., ignore_errors=True)`)."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url
        self.profile_dir = pathlib.Path(tempfile.mkdtemp(prefix="m12-rb-chrome-"))
        self._proc: subprocess.Popen | None = None
        self._ws: _StdlibWebSocket | None = None
        self._msg_id = 0
        self._pending_requests: dict[str, dict] = {}
        self.network_responses: list[dict] = []
        self._events: list[dict] = []
        self._closed = False
        try:
            self._launch()
        except Exception:
            self.close()
            raise

    def _launch(self) -> None:
        chrome_bin = _find_chrome()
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
            "--window-size=1280,1800",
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
                lines = port_file.read_text(encoding="utf-8", errors="replace").splitlines()
                if lines and lines[0].strip().isdigit():
                    debug_port = int(lines[0].strip())
                    break
            time.sleep(0.05)
        if debug_port is None:
            raise RuntimeError("Timed out waiting for Chrome DevToolsActivePort")

        ws_url: str | None = None
        list_url = f"http://127.0.0.1:{debug_port}/json/list"
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(list_url, timeout=2.0) as resp:
                    targets = json.loads(resp.read().decode("utf-8"))
                for t in targets:
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        ws_url = t["webSocketDebuggerUrl"]
                        break
                if ws_url:
                    break
            except OSError:
                pass
            time.sleep(0.05)
        if not ws_url:
            raise RuntimeError("Could not find Chrome page WebSocket debugger URL")

        self._ws = _StdlibWebSocket(ws_url, timeout=20.0)
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Network.enable")

    def _record_event(self, msg: dict) -> None:
        method = msg.get("method")
        params = msg.get("params") or {}
        self._events.append(msg)
        if method == "Network.requestWillBeSent":
            req_id = params.get("requestId")
            req = params.get("request") or {}
            if req_id:
                self._pending_requests[req_id] = {
                    "method": req.get("method", ""),
                    "url": req.get("url", ""),
                }
        elif method == "Network.responseReceived":
            req_id = params.get("requestId")
            resp = params.get("response") or {}
            url = resp.get("url", "")
            req_info = self._pending_requests.get(req_id, {})
            if "/api/" in url or "/n/" in url:
                self.network_responses.append({
                    "method": req_info.get("method", ""),
                    "url": url,
                    "status": int(resp.get("status", 0)),
                    "type": params.get("type", ""),
                    "headers": {
                        k.lower(): v for k, v in (resp.get("headers") or {}).items()
                    },
                })

    def send(self, method: str, params: dict | None = None, timeout: float = 20.0) -> dict:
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
            self._record_event(msg)

    def _pop_or_wait_event(self, methods: tuple[str, ...], timeout: float = 15.0) -> dict:
        assert self._ws is not None
        for idx, ev in enumerate(self._events):
            if ev.get("method") in methods:
                return self._events.pop(idx)
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"Timed out waiting for CDP event in {methods}")
            raw = self._ws.recv_text(timeout=remaining)
            msg = json.loads(raw)
            self._record_event(msg)
            if msg.get("method") in methods:
                self._events.pop()
                return msg

    def clear_events(self) -> None:
        self._events.clear()

    def clear_network_log(self) -> None:
        self.network_responses.clear()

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
        last_val = None
        while time.monotonic() < deadline:
            last_val = self.eval_js(js_expr)
            if last_val:
                return last_val
            time.sleep(0.05)
        body_preview = ""
        try:
            body_preview = str(
                self.eval_js("document.body ? document.body.innerText.slice(0, 1500) : ''")
            )
        except Exception:
            pass
        raise AssertionError(
            f"Timed out waiting for {desc or js_expr} (last={last_val!r}).\n"
            f"DOM preview:\n{body_preview}"
        )

    def _wait_doc_load(
        self, *, expected_loader_id: str | None = None, timeout: float = 15.0
    ) -> dict:
        deadline = time.monotonic() + timeout
        doc_resp: dict | None = None
        loaded = False
        failed_err: str | None = None
        while time.monotonic() < deadline:
            remaining = max(0.05, deadline - time.monotonic())
            ev = self._pop_or_wait_event(
                (
                    "Network.responseReceived",
                    "Network.loadingFailed",
                    "Page.loadEventFired",
                    "Page.frameStoppedLoading",
                ),
                timeout=remaining,
            )
            method = ev.get("method")
            params = ev.get("params") or {}
            if method == "Network.responseReceived" and params.get("type") == "Document":
                if expected_loader_id and params.get("loaderId") != expected_loader_id:
                    continue
                resp = params.get("response") or {}
                doc_resp = {
                    "status": int(resp.get("status", 0)),
                    "url": resp.get("url", ""),
                    "mime_type": resp.get("mimeType", ""),
                    "headers": {
                        k.lower(): v for k, v in (resp.get("headers") or {}).items()
                    },
                }
            elif method == "Network.loadingFailed" and params.get("type") == "Document":
                if expected_loader_id and params.get("loaderId") != expected_loader_id:
                    continue
                failed_err = params.get("errorText") or "loadingFailed"
                break
            elif method == "Page.loadEventFired":
                if expected_loader_id and doc_resp is None:
                    continue
                loaded = True
                break
            elif method == "Page.frameStoppedLoading" and doc_resp is not None:
                loaded = True
                break
        if failed_err is not None:
            return {"failed": True, "error": failed_err, "doc": doc_resp}
        if not loaded:
            raise TimeoutError("Timed out waiting for document navigation completion")
        self.wait_for("document.readyState === 'complete'", desc="document ready")
        return {
            "failed": False,
            "error": None,
            "doc": doc_resp,
            "text": self.eval_js("document.body ? document.body.innerText : ''"),
            "html": self.eval_js("document.documentElement.outerHTML"),
        }

    def navigate_doc(self, path_or_url: str) -> dict:
        url = (
            path_or_url
            if path_or_url.startswith("http")
            else f"{self.base_url}{path_or_url}"
        )
        self.clear_events()
        nav = self.send("Page.navigate", {"url": url})
        return self._wait_doc_load(expected_loader_id=nav.get("loaderId"))

    def navigate_console(self, path_or_url: str) -> None:
        url = (
            path_or_url
            if path_or_url.startswith("http")
            else f"{self.base_url}{path_or_url}"
        )
        self.clear_events()
        self.send("Page.navigate", {"url": url})
        self.wait_for("document.readyState === 'complete'", desc=f"load {url}")
        self.wait_for("Boolean(document.querySelector('main.console'))", desc="console shell")

    def reload_console(self) -> None:
        self.eval_js("window.__m12ReloadMarker = 'before'")
        self.clear_events()
        self.send("Page.reload", {"ignoreCache": True})
        self.wait_for(
            "window.__m12ReloadMarker === undefined && document.readyState === 'complete'",
            desc="console reload complete",
        )
        self.wait_for("Boolean(document.querySelector('main.console'))", desc="console shell post-reload")

    def click_element(self, js_get_el: str, desc: str = "", *, scroll: bool = True) -> dict:
        if scroll:
            self.eval_js(
                f"""new Promise(resolve => {{
                    const el = ({js_get_el});
                    if (el) el.scrollIntoView({{ block: 'center', inline: 'center' }});
                    requestAnimationFrame(() => requestAnimationFrame(() => resolve(true)));
                }})"""
            )
        rect = self.eval_js(
            f"""(() => {{
                const el = ({js_get_el});
                if (!el) return null;
                const r = el.getBoundingClientRect();
                return {{
                    x: r.left + r.width / 2,
                    y: r.top + r.height / 2,
                    width: r.width,
                    height: r.height,
                    disabled: Boolean(el.disabled),
                    text: (el.textContent || '').trim()
                }};
            }})()"""
        )
        if not rect or rect["width"] <= 0 or rect["height"] <= 0:
            raise AssertionError(f"Element not clickable ({desc or js_get_el}): {rect!r}")
        if rect["disabled"]:
            raise AssertionError(f"Element is disabled ({desc or js_get_el}): {rect!r}")
        x, y = float(rect["x"]), float(rect["y"])
        self.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
        self.send(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1},
        )
        self.send(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1},
        )
        return rect

    def click_form_submit_and_wait(self, button_text: str) -> dict:
        self.clear_events()
        self.click_element(
            f"""Array.from(document.querySelectorAll('form button')).find(
                b => (b.textContent || '').trim() === {json.dumps(button_text)}
            )""",
            desc=f"ride-back button {button_text!r}",
        )
        return self._wait_doc_load()

    def click_form_submit_drop_response_after_commit(
        self, button_text: str, url_pattern: str
    ) -> dict:
        """Click ride-back form button while CDP Fetch (`requestStage='Response'`)
        captures the committed HTTP 200 HTML response body and drops it with
        `ConnectionReset` before Chrome renders it."""
        self.clear_events()
        self.send(
            "Fetch.enable",
            {"patterns": [{"urlPattern": url_pattern, "requestStage": "Response"}]},
        )
        try:
            self.click_element(
                f"""Array.from(document.querySelectorAll('form button')).find(
                    b => (b.textContent || '').trim() === {json.dumps(button_text)}
                )""",
                desc=f"dropped ride-back button {button_text!r}",
            )
            paused = self._pop_or_wait_event(("Fetch.requestPaused",), timeout=15.0)
            params = paused.get("params") or {}
            req_id = params["requestId"]
            status_code = int(params.get("responseStatusCode", 0))
            body_res = self.send("Fetch.getResponseBody", {"requestId": req_id})
            raw_body = body_res.get("body", "")
            if body_res.get("base64Encoded"):
                raw_body = base64.b64decode(raw_body).decode("utf-8", errors="replace")
            self.send(
                "Fetch.failRequest",
                {"requestId": req_id, "errorReason": "ConnectionReset"},
            )
            fail_ev = self._pop_or_wait_event(("Network.loadingFailed",), timeout=15.0)
            return {
                "intercepted_status": status_code,
                "intercepted_body": raw_body,
                "loading_failed_error": (fail_ev.get("params") or {}).get("errorText"),
            }
        finally:
            try:
                self.send("Fetch.disable")
            except Exception:
                pass

    def hold_element_900ms(
        self, js_get_el: str, desc: str = "", *, hold_s: float = 1.15
    ) -> dict:
        """Perform a real >=900ms pointer press-and-hold on a `.signhold` button,
        confirming `.holding` activates during the hold before releasing."""
        self.eval_js(
            f"""new Promise(resolve => {{
                const el = ({js_get_el});
                if (el) el.scrollIntoView({{ block: 'center', inline: 'center' }});
                requestAnimationFrame(() => requestAnimationFrame(() => resolve(true)));
            }})"""
        )
        time.sleep(0.1)
        rect = self.eval_js(
            f"""(() => {{
                const el = ({js_get_el});
                if (!el) return null;
                const r = el.getBoundingClientRect();
                return {{
                    x: r.left + r.width / 2,
                    y: r.top + r.height / 2,
                    width: r.width,
                    height: r.height,
                    disabled: Boolean(el.disabled),
                    text: (el.textContent || '').trim()
                }};
            }})()"""
        )
        if not rect or rect["width"] <= 0 or rect["height"] <= 0:
            raise AssertionError(f"Hold button not found ({desc}): {rect!r}")
        if rect["disabled"]:
            raise AssertionError(f"Hold button disabled ({desc}): {rect!r}")
        x, y = float(rect["x"]), float(rect["y"])
        self.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
        self.send(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1},
        )
        saw_holding = self.wait_for(
            f"""(() => {{
                const el = ({js_get_el});
                return Boolean(el && el.classList.contains('holding'));
            }})()""",
            timeout=3.0,
            desc=f".holding class on {desc}",
        )
        time.sleep(hold_s)
        self.send(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1},
        )
        return {"rect": rect, "saw_holding": bool(saw_holding)}

    def short_click_and_confirm(
        self, js_get_hold_btn: str, expected_confirm_text: str, desc: str
    ) -> dict:
        """Open the accessible Confirm/Cancel step via short click, assert exact
        Confirm button text, wait past CANCEL_DRAIN_MS (450ms), and click Confirm."""
        hold_rect = self.click_element(js_get_hold_btn, desc=f"short-click {desc}")
        confirm_finder = f"""(() => {{
            const btn = ({js_get_hold_btn});
            if (!btn) return null;
            const actrow = btn.closest('.actrow');
            if (!actrow) return null;
            return actrow.querySelector('.confirmstep button.fill');
        }})()"""
        self.wait_for(f"Boolean({confirm_finder})", desc=f"confirm step for {desc}")
        confirm_text = self.eval_js(
            f"(({confirm_finder}) ? ({confirm_finder}).textContent.trim() : null)"
        )
        if confirm_text != expected_confirm_text:
            raise AssertionError(
                f"Confirm button text mismatch for {desc}: "
                f"expected {expected_confirm_text!r}, got {confirm_text!r}"
            )
        pre_rect = self.eval_js(
            f"""(() => {{
                const el = ({confirm_finder});
                if (!el) return null;
                el.scrollIntoView({{ block: 'center', inline: 'center' }});
                const r = el.getBoundingClientRect();
                return {{ x: r.left + r.width / 2, y: r.top + r.height / 2 }};
            }})()"""
        )
        time.sleep(0.55)
        if pre_rect:
            cx, cy = float(pre_rect["x"]), float(pre_rect["y"])
            self.send(
                "Input.dispatchMouseEvent",
                {"type": "mouseMoved", "x": max(1.0, cx - 30.0), "y": cy},
            )
            self.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": cx, "y": cy})
        confirm_rect = self.click_element(
            confirm_finder, desc=f"confirm {desc}", scroll=False
        )
        return {
            "hold_rect": hold_rect,
            "confirm_rect": confirm_rect,
            "confirm_text": confirm_text,
        }

    def type_into(self, js_get_input: str, text: str, desc: str = "") -> None:
        self.click_element(js_get_input, desc=f"focus {desc or js_get_input}")
        self.eval_js(
            f"""(() => {{
                const el = ({js_get_input});
                el.focus();
                if (typeof el.select === 'function') el.select();
                document.execCommand('selectAll', false);
                document.execCommand('delete', false);
                return true;
            }})()"""
        )
        if text:
            self.send("Input.insertText", {"text": text})
        actual = self.eval_js(f"({js_get_input}).value")
        if actual != text:
            raise AssertionError(
                f"Input value mismatch for {desc}: expected {text!r}, got {actual!r}"
            )

    def select_option(self, js_get_select: str, value: str, desc: str = "") -> None:
        actual = self.eval_js(
            f"""(() => {{
                const el = ({js_get_select});
                if (!el) return null;
                el.scrollIntoView({{ block: 'center', inline: 'center' }});
                el.focus();
                const desc = Object.getOwnPropertyDescriptor(
                    window.HTMLSelectElement.prototype, 'value'
                );
                desc.set.call(el, {json.dumps(value)});
                el.dispatchEvent(new Event('change', {{ bubbles: true }}));
                return el.value;
            }})()"""
        )
        if actual != value:
            raise AssertionError(
                f"Select value mismatch for {desc}: expected {value!r}, got {actual!r}"
            )

    def expand_details(self, details_js: str, desc: str = "") -> None:
        """Wait for surrounding console sections to settle, click `<summary>`
        to expand `<details>`, and confirm `details.open === true`."""
        self.wait_for(f"Boolean({details_js})", desc=f"{desc} details mounted")
        self.wait_for(
            'Boolean(document.querySelector(\'section[aria-label="Open appeals"]\'))',
            desc="Open appeals mounted before details click",
        )
        time.sleep(0.25)
        for _ in range(3):
            if self.eval_js(f"Boolean(({details_js}).open)"):
                return
            self.click_element(f"({details_js}).querySelector('summary')", desc=f"expand {desc}")
            time.sleep(0.15)
            if self.eval_js(f"Boolean(({details_js}).open)"):
                return
        raise AssertionError(f"Failed to expand <details> for {desc}")

    def sign_in(self, handle: str, password: str, expected_display: str) -> None:
        self.navigate_console("/console")
        self.wait_for("Boolean(document.getElementById('op-handle'))", desc="sign-in form")
        self.type_into("document.getElementById('op-handle')", handle, desc="op-handle")
        self.type_into("document.getElementById('op-password')", password, desc="op-password")
        self.click_element(
            "document.querySelector('section.signin button[type=\"submit\"]')",
            desc="Sign in submit",
        )
        self.wait_for(
            f"((document.querySelector('.mast .meta') || {{}}).textContent || '').includes({json.dumps(expected_display)})",
            desc=f"masthead signed in as {expected_display}",
        )
        self.wait_for(
            "Boolean(document.querySelector('section.storm'))",
            desc="Storm section mounted",
        )

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._ws is not None:
            try:
                self.send("Browser.close", timeout=2.0)
            except Exception:
                pass
            self._ws.close()
            self._ws = None
        if self._proc is not None:
            pgid = self._proc.pid
            try:
                os.killpg(pgid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                self._proc.wait(timeout=3.0)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(pgid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                self._proc.wait(timeout=5.0)
            finally:
                if self._proc.stderr is not None:
                    try:
                        self._proc.stderr.close()
                    except OSError:
                        pass
            self._proc = None
        for _ in range(20):
            if not self.profile_dir.exists():
                return
            shutil.rmtree(self.profile_dir, ignore_errors=True)
            if not self.profile_dir.exists():
                return
            time.sleep(0.1)


# ── DOM helper snippets for CardWorkActions / StaleTasks / Storm / Holds ───
def _js_cwa_block(heading: str) -> str:
    return (
        f"Array.from(document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')).find("
        f"el => ((el.querySelector('.escwho') || {{}}).textContent || '').trim() === {json.dumps(heading)})"
    )


class M12RepairReturnBaselineTest(unittest.TestCase):
    """Live baseline evidence for M12 repair-return on main@60b7c032."""

    @classmethod
    def setUpClass(cls) -> None:
        # 1. Start live PG18 on SPINE_TEST_WORKER=5873 with real migrations.
        db_util.start_db()
        cls.addClassCleanup(db_util.remove_container)
        cls.addClassCleanup(db_util.stop_db)

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute(f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PW}'")
        cls.addClassCleanup(cls._revoke_app_login)

        cls.app_dsn = (
            f"postgresql://spine_app:{APP_PW}@127.0.0.1:{db_util.PORT}/postgres"
        )

        # Keep quiet_hours well clear of current local campus time so sends run.
        local_now = datetime.now(timezone.utc).astimezone(ZoneInfo(CAMPUS_TZ))
        quiet_start = (local_now + timedelta(hours=3)).strftime("%H:%M")
        quiet_end = (local_now + timedelta(hours=4)).strftime("%H:%M")
        with cls.admin.cursor() as cur:
            cur.execute(
                "UPDATE spine.send_policy SET value = %s WHERE policy_key = 'quiet_hours'",
                (json.dumps({"start": quiet_start, "end": quiet_end}),),
            )

        # 2. Local synthetic RFC-3161 TSA for real worker.beat anchoring.
        cls.tsa_dir = pathlib.Path(tempfile.mkdtemp(prefix="m12-rb-tsa-"))
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(str(cls.tsa_dir), name="M12 Repair Return Synthetic TSA")
        cls.tsa_sign = staticmethod(local_tsa_signer(str(cls.tsa_dir)))
        cls.tsa_ca_pem = (cls.tsa_dir / "ca.crt").read_bytes()

        # 3. Build Vite SPA strictly into temp dirs and mount on real FastAPI app.
        cls.vite_work_dir, cls.vite_dist_dir = _build_spa_into_tempdir()
        cls.addClassCleanup(shutil.rmtree, cls.vite_work_dir, True)
        cls.addClassCleanup(shutil.rmtree, cls.vite_dist_dir, True)

        port = _free_loopback_port()
        cls.base_url = f"http://127.0.0.1:{port}"

        cls._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": cls.app_dsn,
                "SPINE_TENANT_ID": db_util.TENANT,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
                "SPINE_PAGE_BASE_URL": cls.base_url,
                "SPINE_WEBHOOK_REQUIRE_SIGNATURE": "1",
                "SPINE_SMS_WEBHOOK_SECRET": SMS_WEBHOOK_SECRET,
            },
        )
        cls._env.start()
        cls.addClassCleanup(cls._env.stop)

        cls._prior_routes = list(app_mod.app.router.routes)
        app_mod.mount_console(app_mod.app, cls.vite_dist_dir)
        cls.addClassCleanup(cls._restore_routes)

        cls.server = _LoopbackServer(app_mod.app, port)
        cls.server.start()
        cls.addClassCleanup(cls.server.stop)

    @classmethod
    def _restore_routes(cls) -> None:
        app_mod.app.router.routes[:] = cls._prior_routes

    @classmethod
    def _revoke_app_login(cls) -> None:
        try:
            with cls.admin.cursor() as cur:
                cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        except psycopg.Error:
            pass

    # ── DB, fixture, SMS, worker & browser helpers ─────────────────────────

    def _app_conn(self, tenant_id: str) -> psycopg.Connection:
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _health_conn(self, tenant_id: str) -> psycopg.Connection:
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        return conn

    def _q(self, conn: psycopg.Connection, sql: str, *params):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def _new_chrome(self) -> ChromeCdpSession:
        ch = ChromeCdpSession(self.base_url)
        self.addCleanup(ch.close)
        return ch

    def _as_operator(
        self, handle: str, method: str, path: str, *, json_body: dict | None = None
    ) -> httpx.Response:
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            lr = c.post(
                "/api/console/session/login", json={"handle": handle, "password": PW}
            )
            self.assertEqual(lr.status_code, 200, lr.text)
            return c.request(method, path, json=json_body)

    def _signed_sms_inbound(
        self, from_number: str, body_text: str, *, carrier_message_id: str | None = None
    ) -> httpx.Response:
        payload: dict[str, str] = {"from_number": from_number, "body": body_text}
        if carrier_message_id is not None:
            payload["carrier_message_id"] = carrier_message_id
        raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        sig = webhook_auth.sign_hmac_sha256(SMS_WEBHOOK_SECRET.encode("utf-8"), raw)
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            return c.post(
                "/webhooks/sms/inbound",
                content=raw,
                headers={
                    "Content-Type": "application/json",
                    "X-Libration-Signature": sig,
                },
            )

    def _seed_campus(self, tag: str) -> tuple[str, str]:
        """Seed one isolated synthetic fictional campus with graph, single-member
        `access.entrance` nodes, operators, on-call roster, and retention clock."""
        tid = str(uuid.uuid4())
        slug = f"fictional-m12-{tag}-{tid[:8]}"
        graph_release = f"m12-campus-{tag}-{tid[:8]}/v1"
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants "
                "(tenant_id, slug, display_name, synthetic, timezone) "
                "VALUES (%s, %s, %s, true, %s)",
                (tid, slug, f"Fictional M12 Campus {tag}", CAMPUS_TZ),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            for handle, role in (
                (DEAN, "approver"),
                (OPS, "on_call"),
                (SHIELD, "shield_officer"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
                    (tid, handle, DISPLAY_NAMES[handle], PW),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, "
                    "granted_by) VALUES (%s, %s, %s, NULL, 'fixture:m12')",
                    (tid, handle, role),
                )

            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            (ontology,) = cur.fetchone()
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'm12-sweep', '2026-12-30', 'm12 fictional campus')",
                (graph_release,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic m12\"}')",
                (tid, graph_release, ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes "
                "(tenant_id, release_id, ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance) VALUES "
                "(%s, %s, %s, %s, 'duty_seat', 'M12 Facilities Desk', "
                "'asserted_fact', '{\"source_document\":\"m12.pdf\"}')",
                (tid, graph_release, ontology, DESK_NODE),
            )
            for node_id, label, member_ref, phone in ENTRANCES.values():
                cur.execute(
                    "INSERT INTO spine.graph_nodes "
                    "(tenant_id, release_id, ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'entrance', %s, 'asserted_fact', "
                    "'{\"source_document\":\"m12.pdf\"}')",
                    (tid, graph_release, ontology, node_id, label),
                )
                cur.execute(
                    "INSERT INTO spine.graph_edges "
                    "(tenant_id, release_id, ontology_release, edge_type, src_node, dst_node, "
                    "epistemic_class, provenance, attrs) VALUES "
                    "(%s, %s, %s, 'route_to', %s, %s, 'asserted_fact', "
                    "'{\"source_document\":\"m12.pdf\"}', %s::jsonb)",
                    (tid, graph_release, ontology, node_id, DESK_NODE,
                     json.dumps({"issue_class": "access.entrance"})),
                )
                cur.execute(
                    "INSERT INTO spine.memberships "
                    "(tenant_id, member_ref, entity_ref, relation, valid_from, source, "
                    "as_of, mirrored_at) VALUES "
                    "(%s, %s, %s, 'role', now() - interval '30 days', 'sis.roles', "
                    "now() - interval '1 hour', now())",
                    (tid, member_ref, node_id),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s, %s, 'sms', %s, 'sis.contacts', now() - interval '1 hour', now(), false), "
                    "(%s, %s, 'email', %s, 'sis.contacts', now() - interval '1 hour', now(), false)",
                    (tid, member_ref, phone, tid, member_ref, f"{member_ref}@example.edu"),
                )
            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)",
                (tid, OPS),
            )
            cur.execute(
                "INSERT INTO spine.retention_clocks "
                "(tenant_id, subject_ref, data_class, policy_ref, expires_at) "
                "VALUES (%s, 'm12-fictional', 'notice_delivery', %s, now() + interval '30 days')",
                (tid, POLICY_REF),
            )

        os.environ["SPINE_TENANT_ID"] = tid
        r = self._as_operator(
            DEAN,
            "PUT",
            "/api/console/oncall/roster",
            json_body={
                "primary_ref": DEAN,
                "primary_endpoint": EP_ONCALL_PRIMARY,
                "backup_ref": OPS,
                "backup_endpoint": EP_ONCALL_BACKUP,
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        return tid, graph_release

    def _make_understanding(
        self, tid: str, graph_release: str, card_targets: dict[str, tuple[str, str]]
    ) -> worker.Understanding:
        def prompts_for(_conn, card_id, step, _card_so_far, **_kw):
            return f"m12-prompt::{step}::{card_id}"

        def call(step, prompt, _on_progress):
            card_id = prompt.rsplit("::", 1)[1]
            entity_ref, leaf = card_targets[card_id]
            base = {"rationale": "fictional m12 check", "confidence": 0.94}
            return {
                "u1": {
                    **base,
                    "campus_relevant": True,
                    "emergency_like": False,
                    "person_implicating": False,
                },
                "u2": {**base, "leaf": leaf},
                "u3": {
                    **base,
                    "graph_release_ref": graph_release,
                    "candidates": [{"entity_ref": entity_ref, "rank": 1, "score": 0.97}],
                },
                "u4": {
                    **base,
                    "urgency": "elevated",
                    "safety_adjacent": False,
                    "person_implicating": False,
                },
                "u5": {**base},
                "u6": {**base},
                "u7": {**base, "issue_description": f"fictional entrance latch issue at {entity_ref}"},
                "u8": {**base},
            }[step]

        return worker.Understanding(
            call=call,
            prompts_for=prompts_for,
            model_for=lambda _step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=WINDOW_BUSINESS,
            health=DbProviderHealth(lambda: self._health_conn(tid)),
        )

    def _run_beat(
        self,
        conn: psycopg.Connection,
        tid: str,
        *,
        sms_wire: _RecordingSmsWire | None = None,
        mail_wire: _RecordingMailWire | None = None,
        understanding: worker.Understanding | None = None,
    ) -> dict:
        out = worker.beat(
            conn,
            tenant_id=tid,
            adapter=sms_wire,
            email_adapter=mail_wire,
            understanding=understanding,
            sign=self.tsa_sign,
            trusted_ca_pem=self.tsa_ca_pem,
            window_at=WINDOW_BUSINESS,
        )
        self.assertEqual(out["errors"], {}, f"worker.beat errors: {out}")
        return out

    def _walk_sms_card_to_work_done(
        self,
        conn: psycopg.Connection,
        tid: str,
        graph_release: str,
        card_targets: dict[str, tuple[str, str]],
        entrance_key: str,
    ) -> dict:
        """Walk one SMS-reported `access.entrance` repair to
        `('active', 'work_done', 'protect_complete')`."""
        node_id, label, member_ref, phone = ENTRANCES[entrance_key]
        tag = uuid.uuid4().hex[:8]
        body_text = f"The {label} door latch is stuck and will not open ({tag})."
        self.assertFalse(tripwire_hit(body_text))

        r_in = self._signed_sms_inbound(phone, body_text)
        self.assertEqual(r_in.status_code, 200, r_in.text)
        intake_out = r_in.json()
        self.assertEqual(intake_out["disposition"], "admitted")
        self.assertIs(intake_out["emergency_redirect"], False)

        rows = self._q(
            conn,
            "SELECT card_id::text, report_id::text FROM spine.reports "
            "WHERE tenant_id = %s AND content_text = %s",
            tid,
            body_text,
        )
        self.assertEqual(len(rows), 1)
        card_id, report_id = rows[0]
        card_targets[card_id] = (node_id, "access.entrance")

        sms_wire = _RecordingSmsWire()
        mail_wire = _RecordingMailWire()
        self._run_beat(
            conn,
            tid,
            sms_wire=sms_wire,
            mail_wire=mail_wire,
            understanding=self._make_understanding(tid, graph_release, card_targets),
        )

        # Approve, dispatch, and resolve the single-member entrance notice -> protect_complete.
        r_n = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_id}/notices")
        self.assertEqual(r_n.status_code, 200, r_n.text)
        notices = r_n.json()["notices"]
        self.assertEqual(len(notices), 1)
        notice_id = notices[0]["notice_id"]
        digest = notices[0]["rendering_hash"]

        r_app = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/notices/{notice_id}/approve",
            json_body={
                "reason": "Entrance latch notice affects the assigned single member.",
                "rendering_hash": digest,
            },
        )
        self.assertEqual(r_app.status_code, 200, r_app.text)

        self._run_beat(conn, tid, sms_wire=sms_wire, mail_wire=mail_wire)

        r_res = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/notices/{notice_id}/resolve",
            json_body={"reason": "Initial entrance repair completed."},
        )
        self.assertEqual(r_res.status_code, 200, r_res.text)

        r_asg = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/cards/{card_id}/assign",
            json_body={"assignee_ref": DEAN, "ack_minutes": 30},
        )
        self.assertEqual(r_asg.status_code, 200, r_asg.text)
        assignment_id = r_asg.json()["assignment_id"]

        r_ack = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/assignments/{assignment_id}/acknowledge",
            json_body={},
        )
        self.assertEqual(r_ack.status_code, 200, r_ack.text)

        wo_rows = self._q(
            conn,
            "SELECT wo_id::text FROM spine.work_orders "
            "WHERE tenant_id = %s AND card_id = %s AND state <> 'closed'",
            tid,
            card_id,
        )
        self.assertEqual(len(wo_rows), 1)
        wo_1 = wo_rows[0][0]

        r_cl = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/work-orders/{wo_1}/close",
            json_body={"cause": "done", "note": "Initial latch repair finished."},
        )
        self.assertEqual(r_cl.status_code, 200, r_cl.text)

        card_tuple = self._q(
            conn,
            "SELECT base, resolve, protect, stale_pending FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_id,
        )[0]
        self.assertEqual(card_tuple, ("active", "work_done", "protect_complete", False))

        return {
            "card_id": card_id,
            "report_id": report_id,
            "notice_id": notice_id,
            "wo_1": wo_1,
            "phone": phone,
            "label": label,
            "member_ref": member_ref,
            "intake_reply": intake_out["reply"],
            "report_body": body_text,
        }

    def _wait_card_console_settled(self, ch: ChromeCdpSession, card_id: str) -> None:
        """Wait for every async panel on `/console?card={card_id}` (Storm,
        CaseRoom, Holds, LateDisposition, CardWorkActions WO read, Ledger) to
        settle before measuring button rects or starting a 900ms hold."""
        ch.wait_for(
            f"""(() => {{
                const storm = document.querySelector('section.storm');
                const cr = document.querySelector('section.caseroom[data-card-id={json.dumps(card_id)}]');
                const holds = document.querySelector('section[aria-label="What holds this card open"]');
                const late = document.querySelector('section[aria-label="Late disposition facts"]');
                const cwa = document.querySelector('section[aria-label="Card work actions"]');
                const led = document.querySelector('section.ledgrid');
                if (!storm || !cr || !holds || !late || !cwa || !led) return false;
                if (cwa.innerText.includes('Refreshing work-order status')) return false;
                return true;
            }})()""",
            desc=f"all /console?card={card_id} panels settled",
        )
        time.sleep(0.15)

    def _approve_ride_back_in_chrome(
        self,
        ch: ChromeCdpSession,
        card_id: str,
        reason: str,
        *,
        use_hold: bool = True,
    ) -> str:
        """Approve a ride-back ask via live Chrome 159 `CardWorkActions.tsx`."""
        ch.navigate_console(f"/console?card={card_id}")
        self._wait_card_console_settled(ch, card_id)
        block_js = _js_cwa_block("Approve reporter ride-back")
        ch.wait_for(f"Boolean({block_js})", desc="Approve reporter ride-back block")
        ch.type_into(f"({block_js}).querySelector('input.reasonin')", reason, desc="ride-back reason")
        btn_js = f"({block_js}).querySelector('button.signhold')"
        if use_hold:
            hold_res = ch.hold_element_900ms(btn_js, desc="Approve reporter ride-back")
            self.assertIs(hold_res["saw_holding"], True)
        else:
            ch.short_click_and_confirm(
                btn_js,
                "Confirm: approve ride-back",
                desc="Approve reporter ride-back",
            )
        ch.wait_for(
            """(() => {
                const sec = document.querySelector('section[aria-label="Card work actions"]');
                const st = sec ? sec.querySelector('p[role="status"]') : null;
                return Boolean(st && st.textContent.includes('Reporter ride-back ask approved'));
            })()""",
            desc="ride-back approval status banner",
        )
        return str(
            ch.eval_js(
                "document.querySelector('section[aria-label=\"Card work actions\"] p[role=\"status\"]').textContent.trim()"
            )
        )

    def _dispatch_ride_back(
        self, conn: psycopg.Connection, tid: str, card_id: str, expected_phone: str
    ) -> dict:
        """Run real `worker.beat` to dispatch the approved ride-back ask on the
        closed local fake SMS wire and capture exact SMS body + UUID token."""
        sms_wire = _RecordingSmsWire()
        self._run_beat(conn, tid, sms_wire=sms_wire)
        matching = [m for m in sms_wire.sent if m["endpoint"] == expected_phone]
        self.assertEqual(len(matching), 1, f"Expected 1 ride-back SMS to {expected_phone}, got {sms_wire.sent!r}")
        sms_body = matching[0]["body"]
        m = re.search(r"/n/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\Z", sms_body)
        self.assertIsNotNone(m, f"Outbound ride-back SMS missing trailing /n/{{token}}: {sms_body!r}")
        token = m.group(1)
        ask_row = self._q(
            conn,
            "SELECT ask_id::text, state, answer, why, window_ends_at IS NOT NULL "
            "FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s AND page_token = %s",
            tid,
            card_id,
            token,
        )[0]
        self.assertEqual(ask_row[1], "sent")
        self.assertIsNone(ask_row[2])
        self.assertIsNone(ask_row[3])
        self.assertIs(ask_row[4], True)
        return {
            "ask_id": ask_row[0],
            "token": token,
            "sms_body": sms_body,
            "client_ref": matching[0]["client_ref"],
        }

    # ── Test 1: Written SMS path first unsupported step & side effects ─────

    def test_1_written_sms_path_first_unsupported_step_and_side_effects(self) -> None:
        tid, graph_release = self._seed_campus("t1-sms-path")
        conn = self._app_conn(tid)
        card_targets: dict[str, tuple[str, str]] = {}

        # Unsigned POST /webhooks/sms/inbound must fail closed with HTTP 403.
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            r_unsigned = c.post(
                "/webhooks/sms/inbound",
                json={"from_number": EP_MEMBER_A, "body": "Unsigned test message"},
            )
        self.assertEqual(r_unsigned.status_code, 403)
        self.assertEqual(r_unsigned.json(), {"detail": "Invalid webhook signature."})

        # Walk two SMS-reported repairs (Card A & Card B) to ('active', 'work_done', 'protect_complete').
        card_a = self._walk_sms_card_to_work_done(conn, tid, graph_release, card_targets, "a")
        card_b = self._walk_sms_card_to_work_done(conn, tid, graph_release, card_targets, "b")

        # Verify exact SMS intake reply carries zero receipt link or URL.
        self.assertEqual(card_a["intake_reply"], EXPECTED_INTAKE_ADMITTED_REPLY)
        self.assertNotIn("/r/", card_a["intake_reply"])
        self.assertNotIn("/n/", card_a["intake_reply"])
        self.assertNotIn("http", card_a["intake_reply"])
        self.assertEqual(card_b["intake_reply"], EXPECTED_INTAKE_ADMITTED_REPLY)

        # Authorized operator approves Ask 1 for Card A (900ms hold) & Card B (Confirm) in Chrome 159.
        ch_op = self._new_chrome()
        ch_op.sign_in(DEAN, PW, DISPLAY_NAMES[DEAN])
        banner_a = self._approve_ride_back_in_chrome(
            ch_op, card_a["card_id"], "Check North Courtyard Entrance repair with reporter.", use_hold=True
        )
        self.assertIn(card_a["card_id"], banner_a)
        banner_b = self._approve_ride_back_in_chrome(
            ch_op, card_b["card_id"], "Check South Courtyard Entrance repair with reporter.", use_hold=False
        )
        self.assertIn(card_b["card_id"], banner_b)

        # Single worker.beat dispatches both Ask 1 SMS messages over the closed local fake wire.
        sms_wire = _RecordingSmsWire()
        self._run_beat(conn, tid, sms_wire=sms_wire)
        self.assertEqual(len(sms_wire.sent), 2)
        sms_a = next(m["body"] for m in sms_wire.sent if m["endpoint"] == EP_MEMBER_A)
        sms_b = next(m["body"] for m in sms_wire.sent if m["endpoint"] == EP_MEMBER_B)
        tok_1a = sms_a.rsplit("/n/", 1)[1]
        tok_1b = sms_b.rsplit("/n/", 1)[1]

        expected_prose_a = ride_back.SMS.replace("{place}", card_a["label"])
        expected_prose_b = ride_back.SMS.replace("{place}", card_b["label"])
        self.assertEqual(sms_a, f"{expected_prose_a}\n{self.base_url}/n/{tok_1a}")
        self.assertEqual(sms_b, f"{expected_prose_b}\n{self.base_url}/n/{tok_1b}")
        self.assertIn("Open the link in this message to tell us whether it held.", sms_a)
        self.assertIn("Reply STOP to opt out of routine texts.", sms_a)
        self.assertNotIn("/r/", sms_a)
        self.assertNotIn("1st", sms_a)
        self.assertNotIn("first", sms_a.lower())
        self.assertNotIn("cycle", sms_a.lower())

        # ── FIRST UNSUPPORTED STEP ON WRITTEN SMS PATH (Card A texts "YES") ─
        r_yes_sms = self._signed_sms_inbound(EP_MEMBER_A, "YES")
        self.assertEqual(r_yes_sms.status_code, 200, r_yes_sms.text)
        yes_sms_json = r_yes_sms.json()
        self.assertEqual(yes_sms_json["disposition"], "consent")
        self.assertEqual(yes_sms_json["reply"], EXPECTED_SMS_START_REPLY)
        self.assertIs(yes_sms_json["emergency_redirect"], False)

        # Card A & ask_1a are completely unchanged; zero new reports/cards, zero verification.confirmed.
        ask_1a_after_sms = self._q(
            conn,
            "SELECT state, answer, answered_at, unsure_at FROM spine.ride_back_asks "
            "WHERE tenant_id = %s AND page_token = %s",
            tid,
            tok_1a,
        )[0]
        self.assertEqual(ask_1a_after_sms, ("sent", None, None, None))
        card_a_after_sms = self._q(
            conn,
            "SELECT base, resolve, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_a["card_id"],
        )[0]
        self.assertEqual(card_a_after_sms, ("active", "work_done", "protect_complete"))
        reports_a_count = self._q(
            conn,
            "SELECT count(*) FROM spine.reports WHERE tenant_id = %s AND reporter_ref = %s",
            tid,
            EP_MEMBER_A,
        )[0][0]
        self.assertEqual(reports_a_count, 1)
        confirmed_a_count = self._q(
            conn,
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.confirmed'",
            tid,
            card_a["card_id"],
        )[0][0]
        self.assertEqual(confirmed_a_count, 0)

        # ── FIRST UNSUPPORTED STEP ON WRITTEN SMS PATH (Card B texts "NO" & prose) ─
        r_no_sms = self._signed_sms_inbound(EP_MEMBER_B, "NO")
        self.assertEqual(r_no_sms.status_code, 200, r_no_sms.text)
        no_sms_json = r_no_sms.json()
        self.assertEqual(no_sms_json["disposition"], "admitted")
        self.assertEqual(no_sms_json["reply"], EXPECTED_INTAKE_ADMITTED_REPLY)
        self.assertIs(no_sms_json["emergency_redirect"], False)

        new_no_rows = self._q(
            conn,
            "SELECT r.card_id::text, c.base, c.resolve, r.provenance "
            "FROM spine.reports r JOIN spine.cards c "
            "ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
            "WHERE r.tenant_id = %s AND r.reporter_ref = %s AND r.content_text = 'NO'",
            tid,
            EP_MEMBER_B,
        )
        self.assertEqual(len(new_no_rows), 1)
        new_card_no, new_base_no, new_resolve_no, new_prov_no = new_no_rows[0]
        self.assertNotEqual(new_card_no, card_b["card_id"])
        self.assertEqual((new_base_no, new_resolve_no), ("received", "none"))
        self.assertEqual(new_prov_no.get("endpoint_matched"), True)

        prose_no = "No, the door is still jammed"
        r_prose_sms = self._signed_sms_inbound(EP_MEMBER_B, prose_no)
        self.assertEqual(r_prose_sms.status_code, 200, r_prose_sms.text)
        prose_sms_json = r_prose_sms.json()
        self.assertEqual(prose_sms_json["disposition"], "admitted")
        self.assertEqual(prose_sms_json["reply"], EXPECTED_INTAKE_ADMITTED_REPLY)

        new_prose_rows = self._q(
            conn,
            "SELECT r.card_id::text, c.base, c.resolve "
            "FROM spine.reports r JOIN spine.cards c "
            "ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
            "WHERE r.tenant_id = %s AND r.reporter_ref = %s AND r.content_text = %s",
            tid,
            EP_MEMBER_B,
            prose_no,
        )
        self.assertEqual(len(new_prose_rows), 1)
        new_card_prose = new_prose_rows[0][0]
        self.assertNotEqual(new_card_prose, card_b["card_id"])
        self.assertNotEqual(new_card_prose, new_card_no)
        self.assertEqual((new_prose_rows[0][1], new_prose_rows[0][2]), ("received", "none"))

        # Original Card B and ask_1b remain untouched despite both texted "NO" replies.
        card_b_after_sms = self._q(
            conn,
            "SELECT base, resolve, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_b["card_id"],
        )[0]
        self.assertEqual(card_b_after_sms, ("active", "work_done", "protect_complete"))
        ask_1b_after_sms = self._q(
            conn,
            "SELECT state, answer, answered_at FROM spine.ride_back_asks "
            "WHERE tenant_id = %s AND page_token = %s",
            tid,
            tok_1b,
        )[0]
        self.assertEqual(ask_1b_after_sms, ("sent", None, None))
        neg_b_count = self._q(
            conn,
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.negative'",
            tid,
            card_b["card_id"],
        )[0][0]
        self.assertEqual(neg_b_count, 0)

        # ── CONTRAST: SUPPORTED BROWSER PATH (/n/{tok_1a} in Chrome 159) ───
        ch_mem = self._new_chrome()
        doc_a = ch_mem.navigate_doc(f"/n/{tok_1a}")
        self.assertEqual(doc_a["doc"]["status"], 200)
        self.assertIn("text/html", doc_a["doc"]["headers"]["content-type"])
        self.assertIn(EXPECTED_RIDE_BACK_SAFETY, doc_a["text"])
        self.assertIn(ride_back.LEAD.replace("{place}", card_a["label"]), doc_a["text"])
        self.assertIn(EXPECTED_RIDE_BACK_QUESTION, doc_a["text"])
        self.assertIn(EXPECTED_DRAFT_MARK, doc_a["text"])
        rendered_btns = ch_mem.eval_js(
            "Array.from(document.querySelectorAll('form button')).map(b => b.textContent.trim())"
        )
        self.assertEqual(rendered_btns, EXPECTED_RIDE_BACK_BUTTONS)

        sub_a = ch_mem.click_form_submit_and_wait("Yes")
        self.assertEqual(sub_a["doc"]["status"], 200)
        self.assertIn("text/html", sub_a["doc"]["headers"]["content-type"])
        self.assertIn(EXPECTED_RIDE_BACK_THANKS_TEXT, sub_a["text"])
        self.assertEqual(
            self._q(
                conn,
                "SELECT state, answer FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND page_token = %s",
                tid,
                tok_1a,
            )[0],
            ("answered", "yes"),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a["card_id"],
            )[0],
            ("active", "verified_resolved"),
        )

    # ── Test 2: Multi-cycle No -> resume -> Ask 2 -> No #2 + missing ack + console ──

    def test_2_multi_cycle_no_resume_ask2_no2_member_missing_ack_and_operator_console(self) -> None:
        tid, graph_release = self._seed_campus("t2-multi-no")
        conn = self._app_conn(tid)
        card_targets: dict[str, tuple[str, str]] = {}

        card = self._walk_sms_card_to_work_done(conn, tid, graph_release, card_targets, "c")
        card_id = card["card_id"]

        ch_op = self._new_chrome()
        ch_op.sign_in(DEAN, PW, DISPLAY_NAMES[DEAN])
        self._approve_ride_back_in_chrome(
            ch_op, card_id, "Cycle 1 ride-back verification for East Ramp Entrance.", use_hold=True
        )
        ask1 = self._dispatch_ride_back(conn, tid, card_id, card["phone"])
        ask_1_id = ask1["ask_id"]
        tok_1 = ask1["token"]
        sms_1 = ask1["sms_body"]

        # ── CYCLE 1: Member opens /n/{tok_1} and submits No with post-commit response drop ──
        ch_mem = self._new_chrome()
        page_1 = ch_mem.navigate_doc(f"/n/{tok_1}")
        self.assertEqual(page_1["doc"]["status"], 200)
        self.assertIn("text/html", page_1["doc"]["headers"]["content-type"])
        html_ask_1 = page_1["html"]
        text_ask_1 = page_1["text"]

        drop_1 = ch_mem.click_form_submit_drop_response_after_commit(
            "No", f"*/n/{tok_1}/no"
        )
        self.assertEqual(drop_1["intercepted_status"], 200)
        self.assertEqual(drop_1["intercepted_body"], EXPECTED_THANKS_HTML)
        self.assertIn("ERR_CONNECTION_RESET", drop_1["loading_failed_error"])

        # Verify actual DB effect of Ask 1 No despite missing ack.
        ask1_db = self._q(
            conn,
            "SELECT state, answer, answered_at IS NOT NULL FROM spine.ride_back_asks "
            "WHERE tenant_id = %s AND ask_id = %s",
            tid,
            ask_1_id,
        )[0]
        self.assertEqual(ask1_db, ("answered", "no", True))
        neg1_rows = self._q(
            conn,
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.negative' "
            "ORDER BY staging_seq",
            tid,
            card_id,
        )
        self.assertEqual(len(neg1_rows), 1)
        neg1_payload = neg1_rows[0][0]
        self.assertEqual(neg1_payload["negatives"], 1)
        self.assertEqual(neg1_payload["ask_id"], ask_1_id)
        self.assertEqual(neg1_payload["answer"], "no")
        self.assertNotIn("escalation_task_id", neg1_payload)
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve, protect, stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0],
            ("active", "in_progress", "protect_complete", False),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0][0],
            0,
        )

        # Member return after Ask 1 ack drops: GET /n/{tok_1} and POST /n/{tok_1}/no -> raw JSON 404.
        revisit_1 = ch_mem.navigate_doc(f"/n/{tok_1}")
        self.assertEqual(revisit_1["doc"]["status"], 404)
        self.assertIn("application/json", revisit_1["doc"]["headers"]["content-type"])
        self.assertEqual(revisit_1["text"].strip(), EXPECTED_RAW_404_JSON)
        self.assertNotIn("911", revisit_1["text"])
        self.assertNotIn("recorded", revisit_1["text"].lower())

        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            r_replay_1 = c.post(f"/n/{tok_1}/no")
        self.assertEqual(r_replay_1.status_code, 404)
        self.assertEqual(r_replay_1.text, EXPECTED_RAW_404_JSON)
        self.assertEqual(
            self._q(
                conn,
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.negative'",
                tid,
                card_id,
            )[0][0],
            1,
        )

        # Before worker.beat auto-drafts wo_2: CardWorkActions shows zero closable WOs and no Create WO UI.
        ch_op.navigate_console(f"/console?card={card_id}")
        ch_op.wait_for(
            """(() => {
                const sec = document.querySelector('section[aria-label="Card work actions"]');
                return Boolean(sec && sec.innerText.includes('No closable work orders on this card.'));
            })()""",
            desc="CardWorkActions shows no closable work orders before worker.beat",
        )
        cwa_headings = ch_op.eval_js(
            "Array.from(document.querySelectorAll('section[aria-label=\"Card work actions\"] .escwho')).map(e => e.textContent.trim())"
        )
        self.assertEqual(
            cwa_headings,
            [
                "Ratify triage",
                "Manual route override",
                "Close as not-campus",
                "Attest verification",
                "Approve reporter ride-back",
            ],
        )

        # ── WORK RESUMES: worker.beat organ 9 drafts/links wo_2; Chrome closes wo_2 (done) & approves Ask 2 ──
        beat_resume = self._run_beat(conn, tid)
        self.assertEqual(beat_resume["workorder"]["drafted"], 1)
        wo2_rows = self._q(
            conn,
            "SELECT wo_id::text, state FROM spine.work_orders "
            "WHERE tenant_id = %s AND card_id = %s AND state <> 'closed'",
            tid,
            card_id,
        )
        self.assertEqual(len(wo2_rows), 1)
        wo_2, wo_2_state = wo2_rows[0]
        self.assertNotEqual(wo_2, card["wo_1"])
        self.assertEqual(wo_2_state, "linked")

        # Supported Chrome 159 screen step (a): Close work order (wo_2, cause='done') -> work_done.
        ch_op.reload_console()
        self._wait_card_console_settled(ch_op, card_id)
        wo_block_js = _js_cwa_block("Close work order")
        ch_op.wait_for(
            f"Boolean({wo_block_js}) && ({wo_block_js}).innerText.includes({json.dumps(wo_2)})",
            desc="Close work order lists wo_2",
        )
        ch_op.select_option(
            f"({wo_block_js}).querySelectorAll('select.reasonin')[0]",
            wo_2,
            desc="select wo_2",
        )
        ch_op.select_option(
            f"({wo_block_js}).querySelectorAll('select.reasonin')[1]",
            "done",
            desc="select cause done",
        )
        ch_op.type_into(
            f"({wo_block_js}).querySelector('input.reasonin')",
            "Replaced jammed latch strike plate and re-tested.",
            desc="wo_2 close note",
        )
        ch_op.short_click_and_confirm(
            f"({wo_block_js}).querySelector('button.signhold')",
            "Confirm: close work order",
            desc="Close work order wo_2",
        )
        ch_op.wait_for(
            f"""(() => {{
                const st = document.querySelector('section[aria-label="Card work actions"] p[role="status"]');
                return Boolean(st && st.textContent.includes({json.dumps(f"Work order {wo_2} closed (done).")}))
            }})()""",
            desc="wo_2 closed banner",
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0],
            ("active", "work_done"),
        )

        # Supported Chrome 159 screen step (b): Approve reporter ride-back (Ask 2) + worker.beat dispatch.
        self._approve_ride_back_in_chrome(
            ch_op, card_id, "Cycle 2 ride-back check after latch strike replacement.", use_hold=True
        )
        ask2 = self._dispatch_ride_back(conn, tid, card_id, card["phone"])
        ask_2_id = ask2["ask_id"]
        tok_2 = ask2["token"]
        sms_2 = ask2["sms_body"]
        self.assertNotEqual(ask_2_id, ask_1_id)
        self.assertNotEqual(tok_2, tok_1)

        # ── EARLIER (Ask 1) vs. CURRENT (Ask 2) CONVERSATION COMPARISON ────
        sms_1_prose, sms_1_url = sms_1.split("\n", 1)
        sms_2_prose, sms_2_url = sms_2.split("\n", 1)
        self.assertEqual(sms_1_prose, sms_2_prose)
        self.assertEqual(sms_1_url, f"{self.base_url}/n/{tok_1}")
        self.assertEqual(sms_2_url, f"{self.base_url}/n/{tok_2}")
        self.assertNotIn("second", sms_2_prose.lower())
        self.assertNotIn("again", sms_2_prose.lower())
        self.assertNotIn("escalat", sms_2_prose.lower())

        # Earlier link GET /n/{tok_1} returns raw JSON 404 (zero pointer to Ask 2, zero earlier No).
        earlier_page = ch_mem.navigate_doc(f"/n/{tok_1}")
        self.assertEqual(earlier_page["doc"]["status"], 404)
        self.assertIn("application/json", earlier_page["doc"]["headers"]["content-type"])
        self.assertEqual(earlier_page["text"].strip(), EXPECTED_RAW_404_JSON)
        self.assertNotIn(tok_2, earlier_page["text"])

        # Current link GET /n/{tok_2} renders byte-identical question & 3 buttons as Ask 1.
        page_2 = ch_mem.navigate_doc(f"/n/{tok_2}")
        self.assertEqual(page_2["doc"]["status"], 200)
        self.assertIn("text/html", page_2["doc"]["headers"]["content-type"])
        self.assertEqual(page_2["text"], text_ask_1)
        self.assertEqual(
            page_2["html"].replace(tok_2, "<TOKEN>"),
            html_ask_1.replace(tok_1, "<TOKEN>"),
        )
        self.assertNotIn("second", page_2["text"].lower())
        self.assertNotIn("escalat", page_2["text"].lower())

        # ── CYCLE 2: Member submits No #2 with post-commit response drop ───
        drop_2 = ch_mem.click_form_submit_drop_response_after_commit(
            "No", f"*/n/{tok_2}/no"
        )
        self.assertEqual(drop_2["intercepted_status"], 200)
        self.assertEqual(drop_2["intercepted_body"], EXPECTED_THANKS_HTML)
        self.assertIn("ERR_CONNECTION_RESET", drop_2["loading_failed_error"])

        # Verify actual DB effect of Ask 2 No #2 -> escalation opens + stale_pending = true.
        self.assertEqual(
            self._q(
                conn,
                "SELECT state, answer, answered_at IS NOT NULL FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                tid,
                ask_2_id,
            )[0],
            ("answered", "no", True),
        )
        esc_rows = self._q(
            conn,
            "SELECT task_id::text, kind, resolved_at FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_id,
        )
        self.assertEqual(len(esc_rows), 1)
        esc_task_id, esc_kind, esc_resolved = esc_rows[0]
        self.assertEqual(esc_kind, "ride_back_negatives")
        self.assertIsNone(esc_resolved)

        neg2_rows = self._q(
            conn,
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'verification.negative' "
            "ORDER BY staging_seq",
            tid,
            card_id,
        )
        self.assertEqual(len(neg2_rows), 2)
        neg2_payload = neg2_rows[1][0]
        self.assertEqual(neg2_payload["negatives"], 2)
        self.assertEqual(neg2_payload["ask_id"], ask_2_id)
        self.assertEqual(neg2_payload["escalation_task_id"], esc_task_id)

        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve, protect, stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0],
            ("active", "in_progress", "protect_complete", True),
        )

        # Member return after Ask 2 ack drops: BOTH /n/{tok_1} and /n/{tok_2} return identical raw JSON 404.
        post2_tok1 = ch_mem.navigate_doc(f"/n/{tok_1}")
        post2_tok2 = ch_mem.navigate_doc(f"/n/{tok_2}")
        self.assertEqual(post2_tok1["doc"]["status"], 404)
        self.assertEqual(post2_tok2["doc"]["status"], 404)
        self.assertIn("application/json", post2_tok1["doc"]["headers"]["content-type"])
        self.assertIn("application/json", post2_tok2["doc"]["headers"]["content-type"])
        self.assertEqual(post2_tok1["text"].strip(), EXPECTED_RAW_404_JSON)
        self.assertEqual(post2_tok2["text"].strip(), EXPECTED_RAW_404_JSON)

        # ── AUTHORIZED OPERATOR CONSOLE VISIBILITY (PRE-FOLD) ──────────────
        r_queue = self._as_operator(DEAN, "GET", "/api/console/queue")
        self.assertEqual(r_queue.status_code, 200, r_queue.text)
        q_row = next(r for r in r_queue.json()["rows"] if r["card_id"] == card_id)
        self.assertEqual(q_row["base"], "active")
        self.assertEqual(q_row["resolve"], "in_progress")
        self.assertIs(q_row["stale_pending"], True)

        ch_op.navigate_console("/console")
        ch_op.wait_for(
            f"Boolean(document.querySelector('section.storm a[href=\"/console?card={card_id}\"]'))",
            desc="Storm shows card with Open card link",
        )
        storm_card_text = ch_op.eval_js(
            f"""(() => {{
                const a = document.querySelector('section.storm a[href="/console?card={card_id}"]');
                return a.closest('.esccard').innerText;
            }})()"""
        )
        self.assertIn("STALE ESCALATION OPEN", storm_card_text)
        self.assertIn("active · understood", storm_card_text)
        # Storm.tsx renders `{r.base} · {r.assist_state}` and omits `r.resolve` (`in_progress`).
        self.assertNotIn("in_progress", storm_card_text)

        # Expand StaleTasks panel on /console: ride_back_negatives visible with live resolve control.
        ch_op.expand_details(
            "document.querySelector('section[aria-label=\"Campus-wide stale tasks\"] details')",
            desc="Stale tasks",
        )
        ch_op.wait_for(
            f"""(() => {{
                const sec = document.querySelector('section[aria-label="Campus-wide stale tasks"]');
                return Boolean(sec && sec.innerText.includes({json.dumps(esc_task_id)}));
            }})()""",
            desc="StaleTasks shows ride_back_negatives task",
        )
        stale_text = ch_op.eval_js(
            "document.querySelector('section[aria-label=\"Campus-wide stale tasks\"]').textContent"
        )
        self.assertIn("1 open stale clock", stale_text)
        self.assertIn("ride_back_negatives", stale_text)
        self.assertIn(esc_task_id, stale_text)
        self.assertIn(card_id, stale_text)
        self.assertIn("Hold to answer this clock", stale_text)

        # Click Open card from Storm -> inspect /console?card={card_id} PRE-FOLD.
        ch_op.click_element(
            f"document.querySelector('section.storm a[href=\"/console?card={card_id}\"]')",
            desc="click Open card from Storm",
        )
        self._wait_card_console_settled(ch_op, card_id)
        ch_op.wait_for(
            f"""(() => {{
                const h = document.querySelector('section[aria-label="What holds this card open"]');
                const l = document.querySelector('section.ledgrid');
                return Boolean(h && l && h.innerText.includes({json.dumps(ask_2_id)}));
            }})()""",
            desc="Holds and Ledger mounted for card_id",
        )

        # Holds API & DOM: RideBackHoldRow shows ONLY newest_ask (ask_2, ask_1 omitted!) + open escalation.
        r_holds = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_id}/holds")
        self.assertEqual(r_holds.status_code, 200, r_holds.text)
        holds_json = r_holds.json()
        self.assertEqual(len(holds_json["ride_back"]), 1)
        self.assertEqual(holds_json["ride_back"][0]["ask_id"], ask_2_id)
        self.assertEqual(holds_json["ride_back"][0]["state"], "answered")
        self.assertEqual(holds_json["ride_back"][0]["answer"], "no")
        self.assertEqual(len(holds_json["open_tasks"]), 1)
        self.assertEqual(holds_json["open_tasks"][0]["task_id"], esc_task_id)
        self.assertEqual(holds_json["open_tasks"][0]["kind"], "ride_back_negatives")

        holds_dom = ch_op.eval_js(
            "document.querySelector('section[aria-label=\"What holds this card open\"]').textContent"
        )
        self.assertIn("1 escalation unanswered", holds_dom)
        self.assertIn("ride_back_negatives", holds_dom)
        self.assertIn("escalation · the clock noticed silence", holds_dom)
        self.assertIn("1 ride-back hold", holds_dom)
        self.assertIn("ride-back ask · blocks attestation", holds_dom)
        self.assertIn(ask_2_id, holds_dom)
        self.assertIn("answer no", holds_dom)
        self.assertNotIn(ask_1_id, holds_dom)

        # CardWorkActions while in_progress: Approve reporter ride-back -> live 409 not_work_done.
        rb_block_js = _js_cwa_block("Approve reporter ride-back")
        ch_op.type_into(
            f"({rb_block_js}).querySelector('input.reasonin')",
            "Premature ask while work is still in_progress.",
            desc="premature ride-back reason",
        )
        ch_op.short_click_and_confirm(
            f"({rb_block_js}).querySelector('button.signhold')",
            "Confirm: approve ride-back",
            desc="premature ride-back confirm",
        )
        ch_op.wait_for(
            f"Boolean(({rb_block_js}).querySelector('p.refused'))",
            desc="409 not_work_done refusal in CardWorkActions",
        )
        refusal_in_prog = ch_op.eval_js(
            f"({rb_block_js}).querySelector('p.refused').textContent.trim()"
        )
        self.assertEqual(refusal_in_prog, "the ride-back ask is refused: not_work_done")

        # Ledger BEFORE worker.beat fold: Ask 2's verification.negative is NOT yet sealed!
        r_led_pre = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_id}/ledger")
        self.assertEqual(r_led_pre.status_code, 200, r_led_pre.text)
        pre_verif_literals = [
            e["literal"]
            for e in r_led_pre.json()["entries"]
            if e["literal"].startswith("verification.")
        ]
        self.assertEqual(
            pre_verif_literals,
            [
                "verification.class_selected",
                "verification.ride_back_sent",
                "verification.negative",
                "verification.class_selected",
                "verification.ride_back_sent",
            ],
        )
        dom_pre_literals = ch_op.eval_js(
            "Array.from(document.querySelectorAll('section.ledgrid article.lentry h4')).map(h => h.textContent.trim())"
        )
        self.assertEqual(dom_pre_literals.count("verification.ride_back_sent"), 2)
        self.assertEqual(dom_pre_literals.count("verification.negative"), 1)

        # ── WORKER.BEAT FOLD (seals Neg #2 AND drafts wo_3 for in_progress) ──
        beat_fold2 = self._run_beat(conn, tid)
        self.assertEqual(beat_fold2["workorder"]["drafted"], 1)
        wo_3 = self._q(
            conn,
            "SELECT wo_id::text FROM spine.work_orders "
            "WHERE tenant_id = %s AND card_id = %s AND state <> 'closed'",
            tid,
            card_id,
        )[0][0]
        self.assertNotEqual(wo_3, wo_2)

        # Ledger AFTER worker.beat fold: 2x ride_back_sent + 2x negative, payload values stripped!
        r_led_post = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_id}/ledger")
        self.assertEqual(r_led_post.status_code, 200, r_led_post.text)
        led_post = r_led_post.json()
        self.assertEqual(led_post["chain"]["breaks"], 0)
        post_verif_entries = [
            e for e in led_post["entries"] if e["literal"].startswith("verification.")
        ]
        self.assertEqual(
            [e["literal"] for e in post_verif_entries],
            [
                "verification.class_selected",
                "verification.ride_back_sent",
                "verification.negative",
                "verification.class_selected",
                "verification.ride_back_sent",
                "verification.negative",
            ],
        )
        # Verify actor_kind/actor_ref withholding and payload_keys vs stripped payload values.
        sent_entries = [e for e in post_verif_entries if e["literal"] == "verification.ride_back_sent"]
        neg_entries = [e for e in post_verif_entries if e["literal"] == "verification.negative"]
        for se in sent_entries:
            self.assertEqual(se["actor_type"], "system_job")
            self.assertEqual(se["actor_kind"], "machine")
            self.assertEqual(se["actor_ref"], "worker.ride_back")
        for ne in neg_entries:
            self.assertEqual(ne["actor_type"], "human")
            self.assertEqual(ne["actor_kind"], "member")
            self.assertIsNone(ne["actor_ref"])
        self.assertNotIn("escalation_task_id", neg_entries[0]["payload_keys"])
        self.assertIn("escalation_task_id", neg_entries[1]["payload_keys"])
        self.assertIn("negatives", neg_entries[1]["payload_keys"])
        self.assertIn("ask_id", neg_entries[1]["payload_keys"])

        led_post_raw = json.dumps(led_post)
        for stripped_val in (ask_1_id, ask_2_id, esc_task_id, tok_1, tok_2, card["phone"]):
            self.assertNotIn(stripped_val, led_post_raw)

        ch_op.reload_console()
        self._wait_card_console_settled(ch_op, card_id)
        ch_op.wait_for(
            """(() => {
                const hs = Array.from(document.querySelectorAll('section.ledgrid article.lentry h4'))
                    .map(h => h.textContent.trim());
                return hs.filter(x => x === 'verification.negative').length === 2;
            })()""",
            desc="Ledger DOM shows 2 verification.negative entries post-fold",
        )
        ledger_dom_text = ch_op.eval_js("document.querySelector('section.ledgrid').innerText")
        for stripped_val in (ask_1_id, ask_2_id, esc_task_id, tok_1, tok_2, card["phone"]):
            self.assertNotIn(stripped_val, ledger_dom_text)
        self.assertIn("act of member", ledger_dom_text)
        self.assertIn("by worker.ride_back", ledger_dom_text)

        # ── CLOSE wo_3 (done) -> work_done WHILE ride_back_negatives STILL OPEN ──
        wo_block_js = _js_cwa_block("Close work order")
        ch_op.wait_for(
            f"Boolean({wo_block_js}) && ({wo_block_js}).innerText.includes({json.dumps(wo_3)})",
            desc="Close work order lists wo_3",
        )
        ch_op.select_option(f"({wo_block_js}).querySelectorAll('select.reasonin')[0]", wo_3, desc="select wo_3")
        ch_op.select_option(f"({wo_block_js}).querySelectorAll('select.reasonin')[1]", "done", desc="wo_3 done")
        ch_op.short_click_and_confirm(
            f"({wo_block_js}).querySelector('button.signhold')",
            "Confirm: close work order",
            desc="Close wo_3",
        )
        ch_op.wait_for(
            f"""(() => {{
                const st = document.querySelector('section[aria-label="Card work actions"] p[role="status"]');
                return Boolean(st && st.textContent.includes({json.dumps(f"Work order {wo_3} closed (done).")}))
            }})()""",
            desc="wo_3 closed banner",
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve, stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0],
            ("active", "work_done", True),
        )

        # At work_done with open escalation: BOTH Approve reporter ride-back AND Attest verification -> 409 ride_back_negatives!
        rb_block_js = _js_cwa_block("Approve reporter ride-back")
        ch_op.type_into(
            f"({rb_block_js}).querySelector('input.reasonin')",
            "Attempt Ask 3 while ride_back_negatives escalation is still open.",
            desc="ask 3 blocked reason",
        )
        ch_op.short_click_and_confirm(
            f"({rb_block_js}).querySelector('button.signhold')",
            "Confirm: approve ride-back",
            desc="ask 3 blocked confirm",
        )
        ch_op.wait_for(
            f"Boolean(({rb_block_js}).querySelector('p.refused')) && "
            f"({rb_block_js}).querySelector('p.refused').textContent.includes('ride_back_negatives')",
            desc="409 ride_back_negatives refusal on ride-back approval",
        )
        self.assertEqual(
            ch_op.eval_js(f"({rb_block_js}).querySelector('p.refused').textContent.trim()"),
            "the ride-back ask is refused: ride_back_negatives",
        )

        att_block_js = _js_cwa_block("Attest verification")
        ch_op.select_option(
            f"({att_block_js}).querySelector('select.reasonin')",
            "affected_people_unreachable",
            desc="attest reason code",
        )
        ch_op.type_into(
            f"({att_block_js}).querySelectorAll('input.reasonin')[0]",
            "Tested door latch ten cycles in person.",
            desc="attest evidence",
        )
        ch_op.type_into(
            f"({att_block_js}).querySelectorAll('input.reasonin')[1]",
            "Attempt attestation while escalation is open.",
            desc="attest override reason",
        )
        ch_op.short_click_and_confirm(
            f"({att_block_js}).querySelector('button.signhold')",
            "Confirm: attest verification",
            desc="attest blocked confirm",
        )
        ch_op.wait_for(
            f"Boolean(({att_block_js}).querySelector('p.refused')) && "
            f"({att_block_js}).querySelector('p.refused').textContent.includes('ride_back_negatives')",
            desc="409 ride_back_negatives refusal on attestation",
        )
        self.assertEqual(
            ch_op.eval_js(f"({att_block_js}).querySelector('p.refused').textContent.trim()"),
            "'reporter_ride_back': a named human answers the escalation first (ride_back_negatives)",
        )

        # ── SUPPORTED OPERATOR RECOVERY IN CHROME 159: Resolve in StaleTasks ──
        ch_op.navigate_console("/console")
        ch_op.expand_details(
            "document.querySelector('section[aria-label=\"Campus-wide stale tasks\"] details')",
            desc="Stale tasks for recovery",
        )
        ch_op.wait_for(
            f"""(() => {{
                const sec = document.querySelector('section[aria-label="Campus-wide stale tasks"]');
                return Boolean(sec && sec.innerText.includes({json.dumps(esc_task_id)}));
            }})()""",
            desc="StaleTasks row ready for resolution",
        )
        stale_row_js = (
            f"Array.from(document.querySelectorAll('section[aria-label=\"Campus-wide stale tasks\"] article.esc'))"
            f".find(a => a.innerText.includes({json.dumps(esc_task_id)}))"
        )
        ch_op.type_into(
            f"({stale_row_js}).querySelector('input.reasonin')",
            "Inspected East Ramp Entrance latch alignment on site and replaced frame strike.",
            desc="stale resolve reason",
        )
        hold_res = ch_op.hold_element_900ms(
            f"({stale_row_js}).querySelector('button.signhold')",
            desc="Hold to answer this clock",
        )
        self.assertIs(hold_res["saw_holding"], True)
        ch_op.wait_for(
            """(() => {
                const sec = document.querySelector('section[aria-label="Campus-wide stale tasks"]');
                return Boolean(sec && sec.querySelector('p.esccalm'));
            })()""",
            desc="StaleTasks calm after resolution",
        )
        self.assertEqual(
            ch_op.eval_js(
                "document.querySelector('section[aria-label=\"Campus-wide stale tasks\"] p.esccalm').textContent.trim()"
            ),
            "No open stale tasks across the campus.",
        )

        # Verify stale_pending cleared in PG18 and task row recorded dean-rivera.
        self.assertEqual(
            self._q(
                conn,
                "SELECT stale_pending FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0][0],
            False,
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT resolved_by, resolved_at IS NOT NULL FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                tid,
                esc_task_id,
            )[0],
            (DEAN, True),
        )

        # Approve reporter ride-back now SUCCEEDS again in Chrome 159 (Ask 3 approved)!
        banner_3 = self._approve_ride_back_in_chrome(
            ch_op, card_id, "Cycle 3 ask after resolving ride_back_negatives escalation.", use_hold=True
        )
        self.assertIn(card_id, banner_3)
        ask3_count = self._q(
            conn,
            "SELECT count(*) FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_id,
        )[0][0]
        self.assertEqual(ask3_count, 3)

    # ── Test 3: Yes comparison (Cycle 2 No -> Yes, and Cycle 1 direct Yes) ─

    def test_3_yes_comparison_cycle2_no_then_yes_and_cycle1_direct_yes(self) -> None:
        tid, graph_release = self._seed_campus("t3-yes-cmp")
        conn = self._app_conn(tid)
        card_targets: dict[str, tuple[str, str]] = {}

        # ── SUB-CASE 3A: Ask 1 No -> work resumes -> Ask 2 Yes ─────────────
        card_a = self._walk_sms_card_to_work_done(conn, tid, graph_release, card_targets, "d")
        card_a_id = card_a["card_id"]

        ch_op = self._new_chrome()
        ch_op.sign_in(DEAN, PW, DISPLAY_NAMES[DEAN])
        self._approve_ride_back_in_chrome(
            ch_op, card_a_id, "Sub-case 3A Cycle 1 ask.", use_hold=True
        )
        ask_a1 = self._dispatch_ride_back(conn, tid, card_a_id, card_a["phone"])

        ch_mem = self._new_chrome()
        ch_mem.navigate_doc(f"/n/{ask_a1['token']}")
        sub_a1_no = ch_mem.click_form_submit_and_wait("No")
        self.assertEqual(sub_a1_no["doc"]["status"], 200)
        thanks_html_no = sub_a1_no["html"]
        thanks_text_no = sub_a1_no["text"]
        self.assertIn(EXPECTED_RIDE_BACK_THANKS_TEXT, thanks_text_no)

        # Resume work: worker.beat drafts wo_2, operator closes wo_2 (done) & approves Ask 2.
        self._run_beat(conn, tid)
        wo_a2 = self._q(
            conn,
            "SELECT wo_id::text FROM spine.work_orders "
            "WHERE tenant_id = %s AND card_id = %s AND state <> 'closed'",
            tid,
            card_a_id,
        )[0][0]
        r_cl2 = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/work-orders/{wo_a2}/close",
            json_body={"cause": "done", "note": "Second repair pass completed."},
        )
        self.assertEqual(r_cl2.status_code, 200, r_cl2.text)

        self._approve_ride_back_in_chrome(
            ch_op, card_a_id, "Sub-case 3A Cycle 2 ask.", use_hold=False
        )
        ask_a2 = self._dispatch_ride_back(conn, tid, card_a_id, card_a["phone"])

        # Member clicks Yes on /n/{tok_2}.
        ch_mem.navigate_doc(f"/n/{ask_a2['token']}")
        sub_a2_yes = ch_mem.click_form_submit_and_wait("Yes")
        self.assertEqual(sub_a2_yes["doc"]["status"], 200)
        self.assertIn("text/html", sub_a2_yes["doc"]["headers"]["content-type"])
        # Thank-you page for Yes is byte-for-byte identical to thank-you page for No!
        self.assertEqual(sub_a2_yes["text"], thanks_text_no)
        self.assertEqual(sub_a2_yes["html"], thanks_html_no)

        # Verify DB effect pre-beat.
        self.assertEqual(
            self._q(
                conn,
                "SELECT state, answer FROM spine.ride_back_asks WHERE tenant_id = %s AND ask_id = %s",
                tid,
                ask_a2["ask_id"],
            )[0],
            ("answered", "yes"),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve, protect, stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a_id,
            )[0],
            ("active", "verified_resolved", "protect_complete", False),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a_id,
            )[0][0],
            0,
        )

        # Revisiting /n/{tok_2} and /n/{tok_1} returns identical raw JSON 404 (indistinguishable from No #2).
        rev_a2 = ch_mem.navigate_doc(f"/n/{ask_a2['token']}")
        rev_a1 = ch_mem.navigate_doc(f"/n/{ask_a1['token']}")
        self.assertEqual(rev_a2["doc"]["status"], 404)
        self.assertEqual(rev_a1["doc"]["status"], 404)
        self.assertEqual(rev_a2["text"].strip(), EXPECTED_RAW_404_JSON)
        self.assertEqual(rev_a1["text"].strip(), EXPECTED_RAW_404_JSON)

        # ── OPERATOR CONSOLE PRE-BEAT (Sub-case 3A) ────────────────────────
        r_q_pre = self._as_operator(DEAN, "GET", "/api/console/queue")
        self.assertEqual(r_q_pre.status_code, 200)
        row_a_pre = next(r for r in r_q_pre.json()["rows"] if r["card_id"] == card_a_id)
        self.assertEqual(row_a_pre["base"], "active")
        self.assertEqual(row_a_pre["resolve"], "verified_resolved")

        ch_op.navigate_console("/console")
        ch_op.wait_for(
            f"Boolean(document.querySelector('section.storm a[href=\"/console?card={card_a_id}\"]'))",
            desc="Sub-case 3A card still in Storm pre-beat",
        )
        ch_op.expand_details(
            "document.querySelector('section[aria-label=\"Campus-wide stale tasks\"] details')",
            desc="Stale tasks pre-beat",
        )
        ch_op.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Campus-wide stale tasks\"] p.esccalm'))",
            desc="StaleTasks calm pre-beat",
        )

        ch_op.navigate_console(f"/console?card={card_a_id}")
        ch_op.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"What holds this card open\"] p.esccalm'))",
            desc="Holds calm pre-beat after Yes",
        )
        r_h_pre = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_a_id}/holds")
        self.assertEqual(r_h_pre.status_code, 200)
        self.assertEqual(r_h_pre.json()["ride_back"], [])
        self.assertEqual(r_h_pre.json()["open_tasks"], [])

        # CardWorkActions refuses both ride-back (409 not_work_done) and attestation (409 verified_resolved).
        r_rb_ref = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/cards/{card_a_id}/ride-back",
            json_body={"reason": "Attempt ride-back after verified_resolved."},
        )
        self.assertEqual(r_rb_ref.status_code, 409)
        self.assertEqual(r_rb_ref.json()["detail"], "the ride-back ask is refused: not_work_done")

        r_att_ref = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/cards/{card_a_id}/attest-verification",
            json_body={
                "reason_code": "affected_people_unreachable",
                "evidence": "Redundant check after verified_resolved.",
                "override_reason": "Testing 409 after verified_resolved.",
            },
        )
        self.assertEqual(r_att_ref.status_code, 409)
        self.assertIn("('active', 'verified_resolved')", r_att_ref.json()["detail"])

        # Pre-beat Ledger does NOT yet include verification.confirmed (still in event_staging).
        r_led_3a_pre = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_a_id}/ledger")
        self.assertEqual(r_led_3a_pre.status_code, 200)
        self.assertNotIn(
            "verification.confirmed",
            [e["literal"] for e in r_led_3a_pre.json()["entries"]],
        )

        # ── RUN REAL worker.beat (POST-BEAT Sub-case 3A) ───────────────────
        beat_3a = self._run_beat(conn, tid)
        self.assertEqual(beat_3a["terminal"]["resolved"], 1)
        # Actual statespec terminal is base='resolved', resolve='verified_resolved' (no 'closed_verified' literal).
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a_id,
            )[0],
            ("resolved", "verified_resolved", "protect_complete"),
        )
        # Second beat folds `card.proof_finalized` (staged by organ("terminal") after organ("chain") in beat 1).
        self._run_beat(conn, tid)

        # Card leaves Storm completely!
        r_q_post = self._as_operator(DEAN, "GET", "/api/console/queue")
        self.assertEqual(r_q_post.status_code, 200)
        self.assertEqual([r["card_id"] for r in r_q_post.json()["rows"]], [])
        ch_op.navigate_console("/console")
        ch_op.wait_for(
            "Boolean(document.querySelector('section.storm p.esccalm'))",
            desc="Storm calm after verified card resolves",
        )
        self.assertEqual(
            ch_op.eval_js("document.querySelector('section.storm p.esccalm').textContent.trim()"),
            "no cards waiting",
        )

        # Ledger post-beat shows exact chronological sequence with payload values stripped!
        r_led_3a_post = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_a_id}/ledger")
        self.assertEqual(r_led_3a_post.status_code, 200)
        led_3a = r_led_3a_post.json()
        self.assertEqual(led_3a["chain"]["breaks"], 0)
        verif_and_proof = [
            e for e in led_3a["entries"]
            if e["literal"].startswith("verification.") or e["literal"] == "card.proof_finalized"
        ]
        self.assertEqual(
            [e["literal"] for e in verif_and_proof],
            [
                "verification.class_selected",
                "verification.ride_back_sent",
                "verification.negative",
                "verification.class_selected",
                "verification.ride_back_sent",
                "verification.confirmed",
                "card.proof_finalized",
            ],
        )
        conf_entry = next(e for e in verif_and_proof if e["literal"] == "verification.confirmed")
        self.assertEqual(conf_entry["actor_type"], "human")
        self.assertEqual(conf_entry["actor_kind"], "member")
        self.assertIsNone(conf_entry["actor_ref"])
        self.assertIn("ask_id", conf_entry["payload_keys"])
        self.assertNotIn("reason_code", conf_entry["payload_keys"])

        led_3a_raw = json.dumps(led_3a)
        for stripped in (
            ask_a1["ask_id"],
            ask_a2["ask_id"],
            ask_a1["token"],
            ask_a2["token"],
            card_a["phone"],
        ):
            self.assertNotIn(stripped, led_3a_raw)

        ch_op.navigate_console(f"/console?card={card_a_id}")
        ch_op.wait_for(
            """(() => {
                const hs = Array.from(document.querySelectorAll('section.ledgrid article.lentry h4'))
                    .map(h => h.textContent.trim());
                return hs.includes('verification.confirmed') && hs.includes('card.proof_finalized');
            })()""",
            desc="Ledger DOM shows verification.confirmed and card.proof_finalized",
        )

        # ── SUB-CASE 3B: Direct Cycle-1 Yes with post-commit response drop ─
        card_b = self._walk_sms_card_to_work_done(conn, tid, graph_release, card_targets, "e")
        card_b_id = card_b["card_id"]
        self._approve_ride_back_in_chrome(
            ch_op, card_b_id, "Sub-case 3B direct Cycle 1 ask.", use_hold=True
        )
        ask_b1 = self._dispatch_ride_back(conn, tid, card_b_id, card_b["phone"])

        ch_mem.navigate_doc(f"/n/{ask_b1['token']}")
        drop_yes = ch_mem.click_form_submit_drop_response_after_commit(
            "Yes", f"*/n/{ask_b1['token']}/yes"
        )
        self.assertEqual(drop_yes["intercepted_status"], 200)
        self.assertEqual(drop_yes["intercepted_body"], EXPECTED_THANKS_HTML)
        self.assertIn("ERR_CONNECTION_RESET", drop_yes["loading_failed_error"])

        # Member revisits /n/{tok_b1} -> identical raw JSON 404 (cannot distinguish Yes from dropped No!).
        rev_b1 = ch_mem.navigate_doc(f"/n/{ask_b1['token']}")
        self.assertEqual(rev_b1["doc"]["status"], 404)
        self.assertIn("application/json", rev_b1["doc"]["headers"]["content-type"])
        self.assertEqual(rev_b1["text"].strip(), EXPECTED_RAW_404_JSON)

        # Pre-beat DB & Holds: verified_resolved, empty Holds, 0 escalations, zero remaining duty.
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve, protect, stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_b_id,
            )[0],
            ("active", "verified_resolved", "protect_complete", False),
        )
        r_hb = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_b_id}/holds")
        self.assertEqual(r_hb.status_code, 200)
        self.assertEqual(r_hb.json()["ride_back"], [])
        self.assertEqual(r_hb.json()["open_tasks"], [])
        self.assertEqual(
            self._q(
                conn,
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_b_id,
            )[0][0],
            0,
        )

        # Post-beat: resolves to ('resolved', 'verified_resolved', 'protect_complete') and leaves Storm.
        beat_3b = self._run_beat(conn, tid)
        self.assertEqual(beat_3b["terminal"]["resolved"], 1)
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_b_id,
            )[0],
            ("resolved", "verified_resolved", "protect_complete"),
        )
        r_q_3b = self._as_operator(DEAN, "GET", "/api/console/queue")
        self.assertEqual(r_q_3b.status_code, 200)
        self.assertEqual([r["card_id"] for r in r_q_3b.json()["rows"]], [])

        r_led_3b = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_b_id}/ledger")
        self.assertEqual(r_led_3b.status_code, 200)
        self.assertEqual(
            [e["literal"] for e in r_led_3b.json()["entries"] if e["literal"].startswith("verification.")],
            [
                "verification.class_selected",
                "verification.ride_back_sent",
                "verification.confirmed",
            ],
        )

    # ── Test 4: Unsure return on Cycle 2 & spent Ask 1 isolation ───────────

    def test_4_unsure_return_and_spent_ask1_isolation(self) -> None:
        tid, graph_release = self._seed_campus("t4-unsure")
        conn = self._app_conn(tid)
        card_targets: dict[str, tuple[str, str]] = {}

        card = self._walk_sms_card_to_work_done(conn, tid, graph_release, card_targets, "f")
        card_id = card["card_id"]

        # Cycle 1: Ask 1 -> No -> resume -> Ask 2 dispatched.
        r_ap1 = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/cards/{card_id}/ride-back",
            json_body={"reason": "T4 Cycle 1 ask."},
        )
        self.assertEqual(r_ap1.status_code, 200, r_ap1.text)
        ask1 = self._dispatch_ride_back(conn, tid, card_id, card["phone"])

        ch_mem = self._new_chrome()
        ch_mem.navigate_doc(f"/n/{ask1['token']}")
        sub_no = ch_mem.click_form_submit_and_wait("No")
        self.assertEqual(sub_no["doc"]["status"], 200)

        self._run_beat(conn, tid)
        wo_2 = self._q(
            conn,
            "SELECT wo_id::text FROM spine.work_orders "
            "WHERE tenant_id = %s AND card_id = %s AND state <> 'closed'",
            tid,
            card_id,
        )[0][0]
        r_cl2 = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/work-orders/{wo_2}/close",
            json_body={"cause": "done", "note": "T4 follow-up work complete."},
        )
        self.assertEqual(r_cl2.status_code, 200, r_cl2.text)

        r_ap2 = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/cards/{card_id}/ride-back",
            json_body={"reason": "T4 Cycle 2 ask."},
        )
        self.assertEqual(r_ap2.status_code, 200, r_ap2.text)
        ask2 = self._dispatch_ride_back(conn, tid, card_id, card["phone"])
        tok_1 = ask1["token"]
        tok_2 = ask2["token"]

        staging_before_unsure = self._q(
            conn,
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_id,
        )[0][0]

        # Cycle 2: Member clicks "I can't tell from here" -> 200 identical thanks(), unsure_at set, ask stays sent.
        ch_mem.navigate_doc(f"/n/{tok_2}")
        sub_unsure = ch_mem.click_form_submit_and_wait("I can't tell from here")
        self.assertEqual(sub_unsure["doc"]["status"], 200)
        self.assertIn("text/html", sub_unsure["doc"]["headers"]["content-type"])
        self.assertEqual(sub_unsure["html"], sub_no["html"])
        self.assertIn(EXPECTED_RIDE_BACK_THANKS_TEXT, sub_unsure["text"])

        self.assertEqual(
            self._q(
                conn,
                "SELECT state, answer, answered_at, unsure_at IS NOT NULL "
                "FROM spine.ride_back_asks WHERE tenant_id = %s AND ask_id = %s",
                tid,
                ask2["ask_id"],
            )[0],
            ("sent", None, None, True),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve, protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0],
            ("active", "work_done", "protect_complete"),
        )
        # Unsure seals ZERO events!
        self.assertEqual(
            self._q(
                conn,
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0][0],
            staging_before_unsure,
        )

        # Returning to GET /n/{tok_2} STILL opens HTTP 200 with all 3 buttons!
        return_page = ch_mem.navigate_doc(f"/n/{tok_2}")
        self.assertEqual(return_page["doc"]["status"], 200)
        self.assertIn("text/html", return_page["doc"]["headers"]["content-type"])
        self.assertEqual(
            ch_mem.eval_js(
                "Array.from(document.querySelectorAll('form button')).map(b => b.textContent.trim())"
            ),
            EXPECTED_RIDE_BACK_BUTTONS,
        )

        # Operator Holds shows ask_2 as state='sent', answer=None, and omits unsure_at entirely!
        r_holds = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_id}/holds")
        self.assertEqual(r_holds.status_code, 200, r_holds.text)
        rb_holds = r_holds.json()["ride_back"]
        self.assertEqual(len(rb_holds), 1)
        self.assertEqual(rb_holds[0]["ask_id"], ask2["ask_id"])
        self.assertEqual(rb_holds[0]["state"], "sent")
        self.assertIsNone(rb_holds[0]["answer"])
        self.assertNotIn("unsure_at", rb_holds[0])
        self.assertNotIn("unsure", json.dumps(rb_holds[0]).lower())

        ch_op = self._new_chrome()
        ch_op.sign_in(DEAN, PW, DISPLAY_NAMES[DEAN])
        ch_op.navigate_console(f"/console?card={card_id}")
        ch_op.wait_for(
            f"""(() => {{
                const h = document.querySelector('section[aria-label="What holds this card open"]');
                return Boolean(h && h.innerText.includes({json.dumps(ask2['ask_id'])}));
            }})()""",
            desc="Holds renders sent ask_2",
        )
        holds_dom = ch_op.eval_js(
            "document.querySelector('section[aria-label=\"What holds this card open\"]').innerText"
        )
        self.assertIn("state sent", holds_dom)
        self.assertNotIn("unsure", holds_dom.lower())

        # Stale spent Ask 1 POST /n/{tok_1}/yes returns raw JSON 404 with ZERO mutation to Ask 2!
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            r_stale_yes = c.post(f"/n/{tok_1}/yes")
        self.assertEqual(r_stale_yes.status_code, 404)
        self.assertEqual(r_stale_yes.text, EXPECTED_RAW_404_JSON)
        self.assertEqual(
            self._q(
                conn,
                "SELECT state, answer, unsure_at IS NOT NULL FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                tid,
                ask2["ask_id"],
            )[0],
            ("sent", None, True),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0],
            ("active", "work_done"),
        )

        # Member can now submit Yes on /n/{tok_2} cleanly.
        sub_yes = ch_mem.click_form_submit_and_wait("Yes")
        self.assertEqual(sub_yes["doc"]["status"], 200)
        self.assertIn(EXPECTED_RIDE_BACK_THANKS_TEXT, sub_yes["text"])
        self.assertEqual(
            self._q(
                conn,
                "SELECT state, answer, unsure_at IS NOT NULL FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                tid,
                ask2["ask_id"],
            )[0],
            ("answered", "yes", True),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_id,
            )[0],
            ("active", "verified_resolved"),
        )

    # ── Test 5: Authority, shield separation, anti-oracle & Person B isolation ──

    def test_5_authority_shield_separation_and_person_b_isolation(self) -> None:
        tid, graph_release = self._seed_campus("t5-auth-iso")
        conn = self._app_conn(tid)
        card_targets: dict[str, tuple[str, str]] = {}

        # Walk untouched Person B (+12015550169) to work_done with live Ask B.
        person_b = self._walk_sms_card_to_work_done(conn, tid, graph_release, card_targets, "person_b")
        r_ap_b = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/cards/{person_b['card_id']}/ride-back",
            json_body={"reason": "Person B untouched live ask."},
        )
        self.assertEqual(r_ap_b.status_code, 200, r_ap_b.text)
        ask_b = self._dispatch_ride_back(conn, tid, person_b["card_id"], person_b["phone"])
        b_staging_before = self._q(
            conn,
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
            tid,
            person_b["card_id"],
        )[0][0]

        # Walk Person A (+12015550163) to work_done.
        person_a = self._walk_sms_card_to_work_done(conn, tid, graph_release, card_targets, "a")
        card_a_id = person_a["card_id"]

        # Shield seat refused (403 ShieldSeatRefused) on ride-back approval -> zero DB mutation.
        r_sh_rb = self._as_operator(
            SHIELD,
            "POST",
            f"/api/console/cards/{card_a_id}/ride-back",
            json_body={"reason": "Shield seat attempting ride-back approval."},
        )
        self.assertEqual(r_sh_rb.status_code, 403, r_sh_rb.text)
        self.assertEqual(r_sh_rb.json()["detail"]["code"], "shield_seat")
        self.assertEqual(r_sh_rb.json()["detail"]["message"], roles.SHIELD_SEAT_MESSAGE)
        self.assertEqual(
            self._q(
                conn,
                "SELECT count(*) FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a_id,
            )[0][0],
            0,
        )

        # Unauthenticated callers get 401 across console routes with zero DB mutation.
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            self.assertEqual(
                c.post(
                    f"/api/console/cards/{card_a_id}/ride-back",
                    json={"reason": "Unauth attempt."},
                ).status_code,
                401,
            )
            self.assertEqual(c.get(f"/api/console/cards/{card_a_id}/holds").status_code, 401)
            self.assertEqual(c.get("/api/console/stale").status_code, 401)
            self.assertEqual(c.get("/api/console/queue").status_code, 401)
            self.assertEqual(c.get(f"/api/console/cards/{card_a_id}/ledger").status_code, 401)
        self.assertEqual(
            self._q(
                conn,
                "SELECT count(*) FROM spine.ride_back_asks WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a_id,
            )[0][0],
            0,
        )

        # Exercise Person A through texted YES/NO, Cycle 1 Unsure + No, resume, Cycle 2 No #2 -> escalation.
        r_ap_a1 = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/cards/{card_a_id}/ride-back",
            json_body={"reason": "Person A Ask 1."},
        )
        self.assertEqual(r_ap_a1.status_code, 200, r_ap_a1.text)
        ask_a1 = self._dispatch_ride_back(conn, tid, card_a_id, person_a["phone"])

        self.assertEqual(self._signed_sms_inbound(person_a["phone"], "YES").json()["disposition"], "consent")
        self.assertEqual(self._signed_sms_inbound(person_a["phone"], "NO").json()["disposition"], "admitted")

        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            self.assertEqual(c.post(f"/n/{ask_a1['token']}/unsure").status_code, 200)
            self.assertEqual(c.post(f"/n/{ask_a1['token']}/no").status_code, 200)

        self._run_beat(conn, tid)
        wo_a2 = self._q(
            conn,
            "SELECT wo_id::text FROM spine.work_orders "
            "WHERE tenant_id = %s AND card_id = %s AND state <> 'closed'",
            tid,
            card_a_id,
        )[0][0]
        self.assertEqual(
            self._as_operator(
                DEAN,
                "POST",
                f"/api/console/work-orders/{wo_a2}/close",
                json_body={"cause": "done"},
            ).status_code,
            200,
        )
        self.assertEqual(
            self._as_operator(
                DEAN,
                "POST",
                f"/api/console/cards/{card_a_id}/ride-back",
                json_body={"reason": "Person A Ask 2."},
            ).status_code,
            200,
        )
        ask_a2 = self._dispatch_ride_back(conn, tid, card_a_id, person_a["phone"])
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            self.assertEqual(c.post(f"/n/{ask_a2['token']}/no").status_code, 200)

        task_a_id = self._q(
            conn,
            "SELECT task_id::text FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND card_id = %s AND kind = 'ride_back_negatives' AND resolved_at IS NULL",
            tid,
            card_a_id,
        )[0][0]

        # Shield seat refused (403 ShieldSeatRefused) on stale resolve, stale read, and attestation.
        r_sh_res = self._as_operator(
            SHIELD,
            "POST",
            f"/api/console/stale/{task_a_id}/resolve",
            json_body={"reason": "Shield seat attempting stale resolve."},
        )
        self.assertEqual(r_sh_res.status_code, 403, r_sh_res.text)
        self.assertEqual(r_sh_res.json()["detail"]["code"], "shield_seat")
        self.assertEqual(r_sh_res.json()["detail"]["message"], roles.SHIELD_SEAT_MESSAGE)

        r_sh_stale_get = self._as_operator(SHIELD, "GET", "/api/console/stale")
        self.assertEqual(r_sh_stale_get.status_code, 403)
        self.assertEqual(r_sh_stale_get.json()["detail"]["code"], "shield_seat")

        # Unauthenticated caller gets 401 on stale resolve.
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            self.assertEqual(
                c.post(
                    f"/api/console/stale/{task_a_id}/resolve",
                    json={"reason": "Unauth stale resolve."},
                ).status_code,
                401,
            )

        # Verify zero mutation to Person A's open escalation task.
        self.assertEqual(
            self._q(
                conn,
                "SELECT resolved_at, resolved_by FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                tid,
                task_a_id,
            )[0],
            (None, None),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT stale_pending, resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a_id,
            )[0],
            (True, "in_progress"),
        )

        # Token validation (422) & anti-oracle raw JSON 404 parity with spent tok_a1 / tok_a2.
        unknown_tok = str(uuid.uuid4())
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            self.assertEqual(c.get("/n/not-a-uuid").status_code, 422)
            self.assertEqual(c.post("/n/not-a-uuid/yes").status_code, 422)
            self.assertEqual(c.get(f"/n/{ask_a1['token'].upper()}").status_code, 422)

            r_unk_get = c.get(f"/n/{unknown_tok}")
            r_sp1_get = c.get(f"/n/{ask_a1['token']}")
            r_sp2_get = c.get(f"/n/{ask_a2['token']}")
            r_unk_post = c.post(f"/n/{unknown_tok}/yes")
            r_sp1_post = c.post(f"/n/{ask_a1['token']}/yes")
            r_bad_word = c.post(f"/n/{ask_b['token']}/maybe")

        for resp in (r_unk_get, r_sp1_get, r_sp2_get, r_unk_post, r_sp1_post, r_bad_word):
            self.assertEqual(resp.status_code, 404)
            self.assertEqual(resp.text, EXPECTED_RAW_404_JSON)
            self.assertIn("application/json", resp.headers["content-type"])

        # ── UNTOUCHED PERSON B COMPLETE ISOLATION CHECK ────────────────────
        self.assertEqual(
            self._q(
                conn,
                "SELECT base, resolve, protect, stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                tid,
                person_b["card_id"],
            )[0],
            ("active", "work_done", "protect_complete", False),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT state, answer, answered_at, unsure_at FROM spine.ride_back_asks "
                "WHERE tenant_id = %s AND ask_id = %s",
                tid,
                ask_b["ask_id"],
            )[0],
            ("sent", None, None, None),
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s AND card_id = %s",
                tid,
                person_b["card_id"],
            )[0][0],
            0,
        )
        self.assertEqual(
            self._q(
                conn,
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
                tid,
                person_b["card_id"],
            )[0][0],
            b_staging_before,
        )
        ch_b = self._new_chrome()
        doc_b = ch_b.navigate_doc(f"/n/{ask_b['token']}")
        self.assertEqual(doc_b["doc"]["status"], 200)
        self.assertIn("text/html", doc_b["doc"]["headers"]["content-type"])
        self.assertIn(person_b["label"], doc_b["text"])
        self.assertEqual(
            ch_b.eval_js(
                "Array.from(document.querySelectorAll('form button')).map(b => b.textContent.trim())"
            ),
            EXPECTED_RIDE_BACK_BUTTONS,
        )


if __name__ == "__main__":
    unittest.main()
