"""Live baseline investigation witness: O08 delivery-total vs. individual on main@60b7c032.

Exercises the real product stack end-to-end on `main@60b7c032` (short tree
`99b828b09831`) with ZERO tracked edits:
  - real PostgreSQL 18 (`SPINE_TEST_WORKER=5875`, non-superuser `spine_app`
    with `FORCE RLS`, real migrations, real `worker.beat` with local synthetic
    RFC-3161 TSA),
  - real loopback FastAPI (`packages/spine/api/app.py`) serving a temp-built
    Vite SPA (using read-only `/tmp/ux-review-ws/repo/web/node_modules`, never
    touching worktree `web/` or any tracked file),
  - webhook signature enforcement ON (`SPINE_WEBHOOK_REQUIRE_SIGNATURE=1`,
    `X-Libration-Signature` HMAC-SHA256 on `POST /webhooks/email/events`),
  - closed local fake SMS & email wires (`wire="fake"`), zero external traffic,
  - live headless Chrome 159 via raw stdlib RFC-6455 CDP with hardened PGID
    teardown (`start_new_session=True`, `os.killpg` SIGTERM -> SIGKILL,
    `shutil.rmtree(..., ignore_errors=True)`).

Covers the five live O08 baseline witnesses:
  1. `test_1_matched_identical_totals_expiry_and_delayed_provider_update`:
     Matched ordinary notices (`Notice X` vs. `Notice Y` at `dispatch_expired`)
     reaching byte-for-byte identical `CaseRoom` aggregate `DeliveryRung` sets
     after a post-expiry delayed SMS carrier DLR on `Notice X`, while holding
     distinct per-person histories, distinct `reached_at_end` expiry seals, and
     distinct ordinary duties (`2` vs `1`), verified in DB, API, and Chrome 159.
  2. `test_2_transfer_first_unsupported_step_reload_and_original_operator_remaining_task`:
     Identifies the first unsupported steps on screen & API (zero personal-ack
     control, zero follow-up transfer control, and supported card `Reassign` in
     `Dispatch.tsx` does NOT transfer open follow-ups while `ops-lead` stays
     active), performs a lawful `0152` service-level transfer of `task_x1` ONLY
     (`ops-lead -> case-morgan`, `ended_reason='duty_moved'`, original
     `ack_deadline` preserved), and traces BOTH operators across stale tabs,
     delayed SMS DLR, reload, sibling `Dispatch.tsx` staleness, and supported
     Chrome 159 `Escalations.tsx` closure.
  3. `test_3_live_email_webhook_delayed_delivery_and_late_bounce_at_expiry`:
     Live signed `POST /webhooks/email/events` after `dispatch_expired`:
     (a) delayed `Delivery` moves `dispatched -> gateway_accepted` in `CaseRoom`
     while leaving `task_e1` OPEN (`#483` `_REACH_PROVEN`), and (b) delayed
     `Bounce` demotes pre-expiry `gateway_accepted -> failed` in `CaseRoom` and
     opens a new `restore_reach_task` for `member-e2` on the next sweep.
  4. `test_4_five_way_separation_and_ledger_honesty`:
     Separates (a) provider acceptance (`dispatched`, `accepted_at`),
     (b) later status (`gateway_accepted` vs `failed`) and expiry evidence,
     (c) human contact (unverified by any wire), (d) accepting responsibility
     (`last_inch_holders` unacked, zero UI/API ack control), and (e) closure
     (`restore_reach.resolved` folded into `Ledger` with stripped payload values
     while `CaseRoom` delivery totals and `claims_read=False` stay untouched).
  5. `test_5_privacy_boundaries_authority_and_untouched_control`:
     Verifies every privacy boundary remains intact (zero `member_ref`/phone/
     email leakage across `CaseRoom`, `Dispatch`, `Holds`, `Ledger`, and zero
     phone/email leakage on `Escalations`), `401` unauthenticated & `403`
     `shield-officer` (`code='shield_seat'`) enforcement with zero DB mutation,
     and 100% untouched isolation of a separate ordinary notice/recipient.

Fictional local fixtures ONLY (`@example.edu`, `+12015550171`..`+12015550179`).
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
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

from packages.spine import worker  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import webhook_auth  # noqa: E402
from packages.spine.notify import owed, restore_reach, send  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendRefused  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

# ── Fictional local fixtures (strictly reserved test addresses/numbers) ─────
PW = "meridian-sandbox"
APP_PW = "spine-app-o08-delivery-total-local"
SESSION_SECRET = "baseline-o08-delivery-total-session-secret-60b7c032"
SMS_WEBHOOK_SECRET = "baseline-o08-sms-webhook-secret-60b7c032"
EMAIL_WEBHOOK_SECRET = "baseline-o08-email-webhook-secret-60b7c032"
CAMPUS_TZ = "America/Los_Angeles"
POLICY_REF = "retention/v0:notice-delivery (fictional-o08)"
HTTP_TIMEOUT = 25.0

DEAN = "dean-rivera"
OPS = "ops-lead"
MORGAN = "case-morgan"
SHIELD = "shield-officer"
DESK_NODE = "seat-o08-access-desk"
SLA_POLICY_NODE = "pol-o08-ack-sla"

DISPLAY_NAMES = {
    DEAN: "Dean Rivera (fictional)",
    OPS: "Operations Lead (fictional)",
    MORGAN: "Case Morgan (fictional)",
    SHIELD: "Shield Officer (fictional)",
}

# Strictly reserved fictional NANP numbers (+12015550171..+12015550179).
PHONE_X1 = "+12015550171"
PHONE_X2 = "+12015550172"
PHONE_Y1 = "+12015550173"
PHONE_Y2 = "+12015550174"
PHONE_E1 = "+12015550175"
PHONE_E2 = "+12015550176"
PHONE_UNTOUCHED = "+12015550177"
PHONE_ONCALL_PRIMARY = "+12015550178"
PHONE_ONCALL_BACKUP = "+12015550179"

EXPECTED_DISPATCH_EXPIRED_REASON_SENTENCE = (
    "The notice expired before dispatch finished. The record does not "
    "confirm reach for this person. A human must check the last inch."
)
EXPECTED_WITHHELD_SAID = "Recipient identities are withheld from this seat"
EXPECTED_WITHHELD_TIER = "you act on the audience, not the person"
EXPECTED_CALM_ESCALATIONS = (
    "No one is unreached — every notice’s audience has been reached, "
    "or its last inch is already worked."
)
EXPECTED_RESOLVED_LEDGER_HEADLINE = "A human says they reached them"

WINDOW_BUSINESS = lambda _now: "business_hours"  # noqa: E731

SHARED_NODE_MODULES = pathlib.Path("/tmp/ux-review-ws/repo/web/node_modules")
CHROME_CANDIDATES = (
    os.environ.get("CHROME_BIN") or "",
    os.environ.get("LIBRATION_BROWSER_SHELL") or "",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
)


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

    build_root = pathlib.Path(tempfile.mkdtemp(prefix="o08-dt-vite-work-"))
    out_dir = pathlib.Path(tempfile.mkdtemp(prefix="o08-dt-vite-dist-"))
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


class _LocalSmsWire:
    """Closed local SMS wire (`wire='fake'`) supporting refusal & mid-flight hooks."""

    wire = "fake"

    def __init__(
        self,
        *,
        refuse: set[str] | None = None,
        before_send: dict[str, object] | None = None,
    ) -> None:
        self.refuse = set(refuse or ())
        self.before_send = dict(before_send or {})
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        hook = self.before_send.pop(endpoint, None)
        if callable(hook):
            hook()
        if endpoint in self.refuse:
            raise SendRefused("carrier refused fictional test number")
        ref = f"SM-o08-{len(self.sent) + 1}-{client_ref[:8]}"
        self.sent.append(
            {"endpoint": endpoint, "body": body, "client_ref": client_ref, "ref": ref}
        )
        return ref

    def lookup(self, *, client_ref: str):
        return None


class _LocalMailWire:
    """Closed local email wire (`wire='fake'`) supporting refusal & mid-flight hooks."""

    wire = "fake"

    def __init__(
        self,
        *,
        refuse: set[str] | None = None,
        before_send: dict[str, object] | None = None,
    ) -> None:
        self.refuse = set(refuse or ())
        self.before_send = dict(before_send or {})
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        hook = self.before_send.pop(endpoint, None)
        if callable(hook):
            hook()
        if endpoint in self.refuse:
            raise SendRefused("mail relay refused fictional test address")
        ref = f"EM-o08-{len(self.sent) + 1}-{client_ref[:8]}"
        self.sent.append(
            {
                "endpoint": endpoint,
                "subject": subject,
                "body": body,
                "client_ref": client_ref,
                "ref": ref,
            }
        )
        return ref

    def lookup(self, *, client_ref: str):
        return None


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
        del self._buf[: header_end + 4]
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
        self.profile_dir = pathlib.Path(tempfile.mkdtemp(prefix="o08-dt-chrome-"))
        self._proc: subprocess.Popen | None = None
        self._ws: _StdlibWebSocket | None = None
        self._msg_id = 0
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
            self._events.append(msg)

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

    def navigate_console(self, path_or_url: str) -> None:
        url = (
            path_or_url
            if path_or_url.startswith("http")
            else f"{self.base_url}{path_or_url}"
        )
        self._events.clear()
        self.send("Page.navigate", {"url": url})
        self.wait_for("document.readyState === 'complete'", desc=f"load {url}")
        self.wait_for("Boolean(document.querySelector('main.console'))", desc="console shell")

    def reload_console(self) -> None:
        self.eval_js("window.__o08ReloadMarker = 'before'")
        self._events.clear()
        self.send("Page.reload", {"ignoreCache": True})
        self.wait_for(
            "window.__o08ReloadMarker === undefined && document.readyState === 'complete'",
            desc="console reload complete",
        )
        self.wait_for(
            "Boolean(document.querySelector('main.console'))",
            desc="console shell post-reload",
        )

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

    def hold_element_900ms(
        self, js_get_el: str, desc: str = "", *, hold_s: float = 1.15
    ) -> dict:
        """Real >=900ms pointer hold on a `.signhold` button, verifying `.holding`."""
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
            "Boolean(document.querySelector('section.escalations'))",
            desc="Escalations mounted after sign-in",
        )
        self.wait_for(
            "Boolean(document.querySelector('section.dispatch'))",
            desc="Dispatch mounted after sign-in",
        )

    def wait_for_card_panels(self, card_id: str, *, expect_ledger: bool = True) -> None:
        self.wait_for(
            f"Boolean(document.querySelector('section.caseroom[data-card-id=\"{card_id}\"] .deliverypanel'))",
            desc=f"CaseRoom deliverypanel for {card_id}",
        )
        self.wait_for(
            "Boolean(document.querySelector('section.escalations'))",
            desc="Escalations section",
        )
        self.wait_for(
            "Boolean(document.querySelector('section.dispatch'))",
            desc="Dispatch section",
        )
        self.wait_for(
            "Boolean(document.querySelector('section.holds'))",
            desc="Holds section",
        )
        if expect_ledger:
            self.wait_for(
                "Boolean(document.querySelector('section.ledgrid .lhead'))",
                desc="Ledger section",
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


class O08DeliveryTotalBaselineTest(unittest.TestCase):
    """Live baseline evidence for O08 delivery-total vs. individual on main@60b7c032."""

    @classmethod
    def setUpClass(cls) -> None:
        # 1. Start live PG18 on SPINE_TEST_WORKER=5875 with real migrations.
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
        cls.tsa_dir = pathlib.Path(tempfile.mkdtemp(prefix="o08-dt-tsa-"))
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(str(cls.tsa_dir), name="O08 Delivery Total Synthetic TSA")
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
                "SPINE_EMAIL_WEBHOOK_SECRET": EMAIL_WEBHOOK_SECRET,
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

    # ── DB, fixture, webhook, worker & browser helpers ─────────────────────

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

    def _q(self, conn: psycopg.Connection, sql: str, *params):
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _db_now(self, conn: psycopg.Connection) -> datetime:
        return self._q(conn, "SELECT now()")[0][0]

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

    def _seed_campus(
        self,
        tag: str,
        spaces: dict[str, tuple[str, list[tuple[str, str, str]]]],
    ) -> tuple[str, psycopg.Connection]:
        """Seed one isolated synthetic fictional campus with ordinary recipients
        (`high_need=False`, via `spine.memberships`), both SMS and email live
        contacts, operators (`dean-rivera`, `ops-lead`, `case-morgan`,
        `shield-officer`), SLA policy, and on-call roster."""
        tid = str(uuid.uuid4())
        slug = f"fictional-o08-{tag}-{tid[:8]}"
        graph_release = f"o08-campus-{tag}-{tid[:8]}/v1"
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants "
                "(tenant_id, slug, display_name, synthetic, timezone) "
                "VALUES (%s, %s, %s, true, %s)",
                (tid, slug, f"Fictional O08 Campus {tag}", CAMPUS_TZ),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            for handle, role in (
                (DEAN, "approver"),
                (OPS, "on_call"),
                (MORGAN, "on_call"),
                (SHIELD, "shield_officer"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
                    (tid, handle, DISPLAY_NAMES[handle], PW),
                )
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, "
                    "granted_by) VALUES (%s, %s, %s, NULL, 'fixture:o08')",
                    (tid, handle, role),
                )

            cur.execute(
                "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
            )
            (ontology,) = cur.fetchone()
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'o08-sweep', '2026-12-30', 'o08 fictional campus')",
                (graph_release,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"synthetic o08\"}')",
                (tid, graph_release, ontology),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes "
                "(tenant_id, release_id, ontology_release, node_id, node_type, label, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s, %s, %s, %s, 'duty_seat', 'O08 Access Desk', "
                "'asserted_fact', '{\"source_document\":\"o08.pdf\"}', '{}'::jsonb), "
                "(%s, %s, %s, %s, 'escalation_policy', 'O08 SLA Policy', "
                "'asserted_fact', '{\"source_document\":\"o08.pdf\"}', %s::jsonb)",
                (
                    tid,
                    graph_release,
                    ontology,
                    DESK_NODE,
                    tid,
                    graph_release,
                    ontology,
                    SLA_POLICY_NODE,
                    json.dumps(
                        {
                            "ack_minutes": {"urgent": 30, "elevated": 45, "routine": 60},
                            "sla_minutes": {},
                        }
                    ),
                ),
            )
            cur.execute(
                "INSERT INTO spine.graph_edges "
                "(tenant_id, release_id, ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s, %s, %s, 'governed_by', %s, %s, 'asserted_fact', "
                "'{\"source_document\":\"o08.pdf\"}', '{}'::jsonb)",
                (tid, graph_release, ontology, DESK_NODE, SLA_POLICY_NODE),
            )

            for space_id, (label, members) in spaces.items():
                cur.execute(
                    "INSERT INTO spine.graph_nodes "
                    "(tenant_id, release_id, ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
                    "'{\"source_document\":\"o08.pdf\"}')",
                    (tid, graph_release, ontology, space_id, label),
                )
                for member_ref, phone, email_addr in members:
                    cur.execute(
                        "INSERT INTO spine.memberships "
                        "(tenant_id, member_ref, entity_ref, relation, valid_from, source, "
                        "as_of, mirrored_at) VALUES "
                        "(%s, %s, %s, 'residence', now() - interval '30 days', 'sis.housing', "
                        "now() - interval '1 hour', now())",
                        (tid, member_ref, space_id),
                    )
                    cur.execute(
                        "INSERT INTO spine.member_contacts "
                        "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at, opted_out) "
                        "VALUES (%s, %s, 'sms', %s, 'sis.contacts', now() - interval '1 hour', now(), false), "
                        "(%s, %s, 'email', %s, 'sis.contacts', now() - interval '1 hour', now(), false)",
                        (tid, member_ref, phone, tid, member_ref, email_addr),
                    )

            cur.execute(
                "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) VALUES (%s, %s)",
                (tid, OPS),
            )
            cur.execute(
                "INSERT INTO spine.retention_clocks "
                "(tenant_id, subject_ref, data_class, policy_ref, expires_at) "
                "VALUES (%s, 'o08-fictional', 'notice_delivery', %s, now() + interval '30 days')",
                (tid, POLICY_REF),
            )

        os.environ["SPINE_TENANT_ID"] = tid
        r = self._as_operator(
            DEAN,
            "PUT",
            "/api/console/oncall/roster",
            json_body={
                "primary_ref": OPS,
                "primary_endpoint": PHONE_ONCALL_PRIMARY,
                "backup_ref": MORGAN,
                "backup_endpoint": PHONE_ONCALL_BACKUP,
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        return tid, self._app_conn(tid)

    def _create_assigned_card_and_approved_notice(
        self,
        tid: str,
        app_conn: psycopg.Connection,
        *,
        space_id: str,
        assignee_ref: str,
        approve_reason: str,
    ) -> tuple[str, str, str]:
        """Create a triaged card, assign it via the supported console API, draft
        an urgent ordinary notice (`assess_and_draft`), and approve via API."""
        card_id = self._q(
            app_conn,
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id::text",
            tid,
        )[0][0]
        r_assign = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/cards/{card_id}/assign",
            json_body={"assignee_ref": assignee_ref, "ack_minutes": 45},
        )
        self.assertEqual(r_assign.status_code, 200, r_assign.text)
        assignment_id = r_assign.json()["assignment_id"]

        now_db = self._db_now(app_conn)
        drafted = assess_and_draft(
            app_conn,
            tenant_id=tid,
            card_id=card_id,
            entities=[space_id],
            owner_ref=DESK_NODE,
            now=now_db,
            urgency="urgent",
        )
        notice_id = str(drafted["notice_id"])
        r_notices = self._as_operator(DEAN, "GET", f"/api/console/cards/{card_id}/notices")
        self.assertEqual(r_notices.status_code, 200, r_notices.text)
        [draft_notice] = [
            n for n in r_notices.json()["notices"] if n["notice_id"] == notice_id
        ]
        r_app = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/notices/{notice_id}/approve",
            json_body={
                "reason": approve_reason,
                "rendering_hash": draft_notice["rendering_hash"],
            },
        )
        self.assertEqual(r_app.status_code, 200, r_app.text)
        return card_id, notice_id, assignment_id

    def _run_beat(
        self,
        tid: str,
        app_conn: psycopg.Connection,
        *,
        sms_wire: _LocalSmsWire | None = None,
        mail_wire: _LocalMailWire | None = None,
        allow_dispatch_error: bool = False,
    ) -> dict:
        now_db = self._db_now(app_conn)
        out = worker.beat(
            app_conn,
            tenant_id=tid,
            adapter=sms_wire or _LocalSmsWire(),
            email_adapter=mail_wire or _LocalMailWire(),
            sign=self.tsa_sign,
            trusted_ca_pem=self.tsa_ca_pem,
            window_at=WINDOW_BUSINESS,
            now=now_db,
            send_clock=now_db,
        )
        checked_organs = ("lifecycle", "last_inch", "seal", "page", "page_delivery")
        for organ in checked_organs:
            self.assertNotIn(organ, out["errors"], f"{organ} failed: {out['errors']}")
        if not allow_dispatch_error:
            self.assertNotIn("dispatch", out["errors"], f"dispatch failed: {out['errors']}")
        return out

    def _expire_notice_mid_flight(
        self,
        tid: str,
        notice_id: str,
        *,
        before_expire=None,
    ):
        """Return a mid-flight hook run during the last delivery row's send():
        optionally delivers pre-expiry callbacks, sets `expiry = clock_timestamp()`,
        and runs `worker._expire` via a separate `spine_app` connection."""
        ender_conn = self._app_conn(tid)

        def hook() -> None:
            if callable(before_expire):
                before_expire(ender_conn)
            self._q(
                ender_conn,
                "UPDATE spine.notices SET expiry = clock_timestamp() "
                "WHERE tenant_id = %s AND notice_id = %s",
                tid,
                notice_id,
            )
            ended = worker._expire(ender_conn, tenant_id=tid)
            self.assertEqual(ended.get("dispatch_expired"), 1, ended)

        return hook

    def _delivery_rows(
        self, app_conn: psycopg.Connection, tid: str, notice_id: str
    ) -> dict[tuple[str, str], dict]:
        rows = self._q(
            app_conn,
            "SELECT delivery_id::text, recipient_ref, channel, state, "
            "receipt_ref, accepted_at, detail "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s "
            "ORDER BY recipient_ref, channel",
            tid,
            notice_id,
        )
        out: dict[tuple[str, str], dict] = {}
        for did, ref, ch, st, receipt, acc, detail in rows:
            out[(ref, ch)] = {
                "delivery_id": did,
                "recipient_ref": ref,
                "channel": ch,
                "state": st,
                "receipt_ref": receipt,
                "accepted_at": acc,
                "detail": detail,
            }
        return out

    def _expired_seal_payload(
        self, app_conn: psycopg.Connection, tid: str, card_id: str, notice_id: str
    ) -> dict:
        rows = self._q(
            app_conn,
            "SELECT payload FROM ("
            "  SELECT payload FROM spine.events "
            "  WHERE tenant_id = %s AND card_id = %s "
            "    AND literal = 'notice.expired' "
            "    AND payload->>'notice_id' = %s "
            "  UNION ALL "
            "  SELECT payload FROM spine.event_staging "
            "  WHERE tenant_id = %s AND card_id = %s "
            "    AND literal = 'notice.expired' "
            "    AND payload->>'notice_id' = %s"
            ") x LIMIT 1",
            tid,
            card_id,
            notice_id,
            tid,
            card_id,
            notice_id,
        )
        self.assertEqual(len(rows), 1, f"Missing notice.expired seal for {notice_id}")
        return rows[0][0]

    def _open_tasks_by_member(
        self, app_conn: psycopg.Connection, tid: str, notice_id: str
    ) -> dict[str, dict]:
        rows = self._q(
            app_conn,
            "SELECT t.task_id::text, t.member_ref, t.reason, t.high_need, "
            "t.opened_at, t.resolved_at, h.holding_id::text, h.holder_ref, "
            "h.basis, h.ack_deadline, h.acked_at, h.acked_by "
            "FROM spine.restore_reach_tasks t "
            "LEFT JOIN spine.last_inch_holders h "
            "  ON h.tenant_id = t.tenant_id AND h.task_id = t.task_id "
            " AND h.ended_at IS NULL "
            "WHERE t.tenant_id = %s AND t.notice_id = %s AND t.resolved_at IS NULL "
            "ORDER BY t.member_ref",
            tid,
            notice_id,
        )
        return {
            m: {
                "task_id": tid_row,
                "member_ref": m,
                "reason": reason,
                "high_need": hn,
                "opened_at": opened_at,
                "resolved_at": resolved_at,
                "holding_id": hid,
                "holder_ref": href,
                "basis": basis,
                "ack_deadline": ack_dl,
                "acked_at": acked_at,
                "acked_by": acked_by,
            }
            for (
                tid_row,
                m,
                reason,
                hn,
                opened_at,
                resolved_at,
                hid,
                href,
                basis,
                ack_dl,
                acked_at,
                acked_by,
            ) in rows
        }

    # ── TEST 1 ─────────────────────────────────────────────────────────────

    def test_1_matched_identical_totals_expiry_and_delayed_provider_update(self) -> None:
        """Matched comparison (Notice X vs Notice Y at dispatch_expired):
        post-expiry delayed SMS DLR makes Notice X's aggregate DeliveryRungs
        byte-for-byte identical to Notice Y's in API & Chrome 159 CaseRoom,
        while their underlying per-person channel histories, reached_at_end
        seals, and open ordinary duties (2 vs 1) remain fundamentally different."""
        tid, app_conn = self._seed_campus(
            "t1",
            {
                "space-o08-hall-x": (
                    "O08 Hall X (fictional)",
                    [
                        ("member-x1", PHONE_X1, "member-x1@example.edu"),
                        ("member-x2", PHONE_X2, "member-x2@example.edu"),
                    ],
                ),
                "space-o08-hall-y": (
                    "O08 Hall Y (fictional)",
                    [
                        ("member-y1", PHONE_Y1, "member-y1@example.edu"),
                        ("member-y2", PHONE_Y2, "member-y2@example.edu"),
                    ],
                ),
            },
        )

        # ── Notice X: member-x1 SMS dispatched + email failed;
        #              member-x2 SMS failed + email dispatched;
        #              expires mid-flight with reached_at_end = []. ──────────
        card_x, notice_x, _ = self._create_assigned_card_and_approved_notice(
            tid,
            app_conn,
            space_id="space-o08-hall-x",
            assignee_ref=OPS,
            approve_reason="O08 Hall X water shutoff notice (fictional)",
        )
        sms_x = _LocalSmsWire(
            refuse={PHONE_X2},
            before_send={PHONE_X2: self._expire_notice_mid_flight(tid, notice_x)},
        )
        mail_x = _LocalMailWire(refuse={"member-x1@example.edu"})
        self._run_beat(
            tid, app_conn, sms_wire=sms_x, mail_wire=mail_x, allow_dispatch_error=True
        )

        rows_x_pre = self._delivery_rows(app_conn, tid, notice_x)
        self.assertEqual(len(rows_x_pre), 4)
        self.assertEqual(rows_x_pre[("member-x1", "sms")]["state"], "dispatched")
        self.assertIsNotNone(rows_x_pre[("member-x1", "sms")]["accepted_at"])
        self.assertEqual(rows_x_pre[("member-x1", "email")]["state"], "failed")
        self.assertIsNone(rows_x_pre[("member-x1", "email")]["accepted_at"])
        self.assertEqual(rows_x_pre[("member-x2", "sms")]["state"], "failed")
        self.assertIsNone(rows_x_pre[("member-x2", "sms")]["accepted_at"])
        self.assertEqual(rows_x_pre[("member-x2", "email")]["state"], "dispatched")
        self.assertIsNotNone(rows_x_pre[("member-x2", "email")]["accepted_at"])

        seal_x = self._expired_seal_payload(app_conn, tid, card_x, notice_x)
        self.assertEqual(seal_x["from_state"], "dispatching")
        self.assertEqual(seal_x["to_state"], "dispatch_expired")
        self.assertEqual(seal_x["reached_at_end"], [])

        # Confirm 2 distinct ordinary duties opened for Notice X, both held by ops-lead.
        tasks_x_pre = self._open_tasks_by_member(app_conn, tid, notice_x)
        self.assertEqual(set(tasks_x_pre.keys()), {"member-x1", "member-x2"})
        for mref in ("member-x1", "member-x2"):
            self.assertEqual(tasks_x_pre[mref]["reason"], "dispatch_expired")
            self.assertFalse(tasks_x_pre[mref]["high_need"])
            self.assertEqual(tasks_x_pre[mref]["holder_ref"], OPS)
            self.assertEqual(tasks_x_pre[mref]["basis"], "card_assignee")
            self.assertIsNone(tasks_x_pre[mref]["acked_at"])

        # Delayed SMS carrier DLR arrives AFTER expiry for member-x1.
        x1_sms_ref = rows_x_pre[("member-x1", "sms")]["receipt_ref"]
        send.record_dlr(
            app_conn,
            tenant_id=tid,
            provider_ref=x1_sms_ref,
            status="delivered",
            channel="sms",
        )
        rows_x_post = self._delivery_rows(app_conn, tid, notice_x)
        self.assertEqual(rows_x_post[("member-x1", "sms")]["state"], "gateway_accepted")

        # Re-run open_restore_reach_tasks and beat: #483 keeps task_x1 OPEN!
        sweep_x = restore_reach.open_restore_reach_tasks(
            app_conn, tenant_id=tid, notice_id=notice_x
        )
        self.assertEqual(
            {(u["member_ref"], u["opened"]) for u in sweep_x},
            {("member-x1", False), ("member-x2", False)},
        )
        self.assertEqual(
            restore_reach.reached_only_after_end(
                app_conn, tenant_id=tid, notice_id=notice_x
            ),
            {"member-x1"},
        )
        tasks_x_post = self._open_tasks_by_member(app_conn, tid, notice_x)
        self.assertEqual(
            tasks_x_post["member-x1"]["task_id"], tasks_x_pre["member-x1"]["task_id"]
        )
        self.assertIsNone(tasks_x_post["member-x1"]["resolved_at"])

        # ── Matched Twin Notice Y: member-y1 SMS gateway_accepted BEFORE expiry
        #    + email failed; member-y2 SMS failed + email dispatched. ─────────
        card_y, notice_y, _ = self._create_assigned_card_and_approved_notice(
            tid,
            app_conn,
            space_id="space-o08-hall-y",
            assignee_ref=OPS,
            approve_reason="O08 Hall Y water shutoff notice (fictional)",
        )

        def deliver_y1_before_expiry(ender_conn: psycopg.Connection) -> None:
            [(y1_ref,)] = self._q(
                ender_conn,
                "SELECT receipt_ref FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s "
                "  AND recipient_ref = 'member-y1' AND channel = 'sms'",
                tid,
                notice_y,
            )
            send.record_dlr(
                ender_conn,
                tenant_id=tid,
                provider_ref=y1_ref,
                status="delivered",
                channel="sms",
            )

        sms_y = _LocalSmsWire(
            refuse={PHONE_Y2},
            before_send={
                PHONE_Y2: self._expire_notice_mid_flight(
                    tid, notice_y, before_expire=deliver_y1_before_expiry
                )
            },
        )
        mail_y = _LocalMailWire(refuse={"member-y1@example.edu"})
        self._run_beat(
            tid, app_conn, sms_wire=sms_y, mail_wire=mail_y, allow_dispatch_error=True
        )
        # Fold all staged events from Notice X delayed DLR and Notice Y.
        self._run_beat(tid, app_conn)

        rows_y = self._delivery_rows(app_conn, tid, notice_y)
        self.assertEqual(rows_y[("member-y1", "sms")]["state"], "gateway_accepted")
        self.assertEqual(rows_y[("member-y1", "email")]["state"], "failed")
        self.assertEqual(rows_y[("member-y2", "sms")]["state"], "failed")
        self.assertEqual(rows_y[("member-y2", "email")]["state"], "dispatched")

        seal_y = self._expired_seal_payload(app_conn, tid, card_y, notice_y)
        self.assertEqual(seal_y["to_state"], "dispatch_expired")
        self.assertEqual(
            seal_y["reached_at_end"], [rows_y[("member-y1", "sms")]["delivery_id"]]
        )
        self.assertEqual(
            restore_reach.reached_only_after_end(
                app_conn, tenant_id=tid, notice_id=notice_y
            ),
            set(),
        )

        # Notice Y opens ONLY 1 duty (member-y2); member-y1 has 0 tasks!
        tasks_y = self._open_tasks_by_member(app_conn, tid, notice_y)
        self.assertEqual(set(tasks_y.keys()), {"member-y2"})
        self.assertEqual(tasks_y["member-y2"]["reason"], "dispatch_expired")
        self.assertFalse(tasks_y["member-y2"]["high_need"])
        self.assertEqual(tasks_y["member-y2"]["holder_ref"], OPS)

        # ── API comparison: byte-for-byte identical aggregate DeliveryRungs ───
        r_nx = self._as_operator(OPS, "GET", f"/api/console/cards/{card_x}/notices")
        r_ny = self._as_operator(OPS, "GET", f"/api/console/cards/{card_y}/notices")
        self.assertEqual(r_nx.status_code, 200, r_nx.text)
        self.assertEqual(r_ny.status_code, 200, r_ny.text)
        [nx_json] = r_nx.json()["notices"]
        [ny_json] = r_ny.json()["notices"]

        expected_rungs = [
            {
                "channel": "email",
                "state": "dispatched",
                "count": 1,
                "honesty": "presumed",
                "claims_read": False,
                "why": None,
                "refused": None,
            },
            {
                "channel": "email",
                "state": "failed",
                "count": 1,
                "honesty": "did_not_go",
                "claims_read": False,
                "why": None,
                "refused": None,
            },
            {
                "channel": "sms",
                "state": "failed",
                "count": 1,
                "honesty": "did_not_go",
                "claims_read": False,
                "why": None,
                "refused": None,
            },
            {
                "channel": "sms",
                "state": "gateway_accepted",
                "count": 1,
                "honesty": "presumed",
                "claims_read": False,
                "why": None,
                "refused": None,
            },
        ]
        self.assertEqual(nx_json["deliveries"], expected_rungs)
        self.assertEqual(ny_json["deliveries"], expected_rungs)
        self.assertEqual(
            json.dumps(nx_json["deliveries"], sort_keys=True),
            json.dumps(ny_json["deliveries"], sort_keys=True),
        )
        self.assertEqual(nx_json["state"], "dispatch_expired")
        self.assertEqual(ny_json["state"], "dispatch_expired")
        self.assertEqual(nx_json["recipient_count"], 2)
        self.assertEqual(ny_json["recipient_count"], 2)

        # Ledger strips all payload values to payload_keys only on both cards.
        r_lx = self._as_operator(OPS, "GET", f"/api/console/cards/{card_x}/ledger")
        r_ly = self._as_operator(OPS, "GET", f"/api/console/cards/{card_y}/ledger")
        self.assertEqual(r_lx.status_code, 200, r_lx.text)
        self.assertEqual(r_ly.status_code, 200, r_ly.text)
        self.assertEqual(r_lx.json()["chain"]["breaks"], 0)
        self.assertEqual(r_ly.json()["chain"]["breaks"], 0)
        [exp_lx] = [e for e in r_lx.json()["entries"] if e["literal"] == "notice.expired"]
        [exp_ly] = [e for e in r_ly.json()["entries"] if e["literal"] == "notice.expired"]
        self.assertEqual(exp_lx["payload_keys"], exp_ly["payload_keys"])
        self.assertIn("reached_at_end", exp_lx["payload_keys"])
        self.assertNotIn(rows_y[("member-y1", "sms")]["delivery_id"], r_ly.text)

        # Holds on both cards show Design-A served slot, zero per-person detail.
        r_hx = self._as_operator(OPS, "GET", f"/api/console/cards/{card_x}/holds")
        r_hy = self._as_operator(OPS, "GET", f"/api/console/cards/{card_y}/holds")
        self.assertEqual(r_hx.status_code, 200, r_hx.text)
        self.assertEqual(r_hy.status_code, 200, r_hy.text)
        self.assertEqual(r_hx.json()["unserved"], [])
        self.assertEqual(r_hx.json()["in_flight"], [])
        self.assertEqual(r_hy.json()["unserved"], [])
        self.assertEqual(r_hy.json()["in_flight"], [])

        # ── Live Chrome 159 comparison across CaseRoom, Escalations, Dispatch,
        #    Holds, and Ledger ────────────────────────────────────────────────
        chrome = self._new_chrome()
        chrome.sign_in(OPS, PW, DISPLAY_NAMES[OPS])

        chrome.navigate_console(f"/console?card={card_x}")
        chrome.wait_for_card_panels(card_x)
        deliv_text_x = chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_x}\"] .deliverypanel').textContent.trim()"
        )
        deliv_inner_x = chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_x}\"] .deliverypanel').innerText.trim()"
        )
        esc_text = chrome.eval_js("document.querySelector('section.escalations').textContent")
        disp_text = chrome.eval_js("document.querySelector('section.dispatch').textContent")
        holds_text_x = chrome.eval_js("document.querySelector('section.holds').textContent")
        ledger_text_x = chrome.eval_js("document.querySelector('section.ledgrid').textContent")

        chrome.navigate_console(f"/console?card={card_y}")
        chrome.wait_for_card_panels(card_y)
        deliv_text_y = chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_y}\"] .deliverypanel').textContent.trim()"
        )
        deliv_inner_y = chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_y}\"] .deliverypanel').innerText.trim()"
        )
        ledger_text_y = chrome.eval_js("document.querySelector('section.ledgrid').textContent")

        # Identical rendered delivery panel on both cards (DOM textContent & visible innerText)!
        self.assertEqual(deliv_text_x, deliv_text_y)
        self.assertEqual(deliv_inner_x, deliv_inner_y)
        self.assertIn("1 on SMS", deliv_text_x)
        self.assertIn("the wire proves gateway_accepted, no more — never a read", deliv_text_x)
        self.assertIn("1 on email", deliv_text_x)
        self.assertIn("the wire proves dispatched, no more — never a read", deliv_text_x)
        self.assertIn("1 SMS · the carrier failed it — nothing reached them", deliv_text_x)
        self.assertIn("1 email · the carrier failed it — nothing reached them", deliv_text_x)
        self.assertIn(EXPECTED_WITHHELD_SAID, deliv_text_x)
        self.assertIn(EXPECTED_WITHHELD_TIER, deliv_text_x)

        # Escalations names 3 unreached people, all with identical notice-level
        # dispatch_expired sentence and zero per-channel or before/after-expiry facts.
        self.assertIn("3 unreached · a named human is owed", esc_text)
        self.assertIn("member-x1", esc_text)
        self.assertIn("member-x2", esc_text)
        self.assertIn("member-y2", esc_text)
        self.assertNotIn("member-y1", esc_text)
        self.assertEqual(esc_text.count(EXPECTED_DISPATCH_EXPIRED_REASON_SENTENCE), 3)
        self.assertNotIn("gateway_accepted", esc_text)
        self.assertNotIn("reached_at_end", esc_text)
        self.assertNotIn("sms", esc_text.lower())
        self.assertNotIn("email", esc_text.lower())

        # Dispatch, Holds, and Ledger expose zero per-person channel pairing or
        # reached_at_end values.
        self.assertIn("3 follow-ups open", disp_text)
        self.assertNotIn("member-x1", disp_text)
        self.assertNotIn("member-x2", disp_text)
        self.assertNotIn("member-y2", disp_text)
        self.assertNotIn("reached_at_end", holds_text_x)
        self.assertNotIn("reached_at_end", ledger_text_x)
        self.assertNotIn("reached_at_end", ledger_text_y)
        self.assertIn("notice.expired", ledger_text_x)
        self.assertIn("notice.expired", ledger_text_y)

    # ── TEST 2 ─────────────────────────────────────────────────────────────

    def test_2_transfer_first_unsupported_step_reload_and_original_operator_remaining_task(
        self,
    ) -> None:
        """First unsupported steps (no personal-ack control, no follow-up
        transfer control, card Reassign leaves follow-ups on ops-lead),
        service-level transfer of task_x1 only (ops-lead -> case-morgan), and
        full live Chrome 159 trace of BOTH operators across stale tabs, delayed
        provider update, reload, sibling Dispatch staleness, and closure."""
        tid, app_conn = self._seed_campus(
            "t2",
            {
                "space-o08-hall-t2": (
                    "O08 Transfer Hall (fictional)",
                    [
                        ("member-x1", PHONE_X1, "member-x1@example.edu"),
                        ("member-x2", PHONE_X2, "member-x2@example.edu"),
                    ],
                ),
            },
        )
        card_x, notice_x, assign_id_1 = self._create_assigned_card_and_approved_notice(
            tid,
            app_conn,
            space_id="space-o08-hall-t2",
            assignee_ref=OPS,
            approve_reason="O08 Transfer Hall outage notice (fictional)",
        )
        sms_x = _LocalSmsWire(
            refuse={PHONE_X2},
            before_send={PHONE_X2: self._expire_notice_mid_flight(tid, notice_x)},
        )
        mail_x = _LocalMailWire(refuse={"member-x1@example.edu"})
        self._run_beat(
            tid, app_conn, sms_wire=sms_x, mail_wire=mail_x, allow_dispatch_error=True
        )
        self._run_beat(tid, app_conn)

        tasks_init = self._open_tasks_by_member(app_conn, tid, notice_x)
        self.assertEqual(set(tasks_init.keys()), {"member-x1", "member-x2"})
        task_x1 = tasks_init["member-x1"]["task_id"]
        task_x2 = tasks_init["member-x2"]["task_id"]
        holding_x1_orig = tasks_init["member-x1"]["holding_id"]
        ack_dl_x1_orig = tasks_init["member-x1"]["ack_deadline"]
        ack_dl_x2_orig = tasks_init["member-x2"]["ack_deadline"]
        self.assertEqual(tasks_init["member-x1"]["holder_ref"], OPS)
        self.assertEqual(tasks_init["member-x2"]["holder_ref"], OPS)

        # ── Step 1: Prove first unsupported steps on screen & API ─────────────
        ops_chrome = self._new_chrome()
        ops_chrome.sign_in(OPS, PW, DISPLAY_NAMES[OPS])
        ops_chrome.navigate_console(f"/console?card={card_x}")
        ops_chrome.wait_for_card_panels(card_x)

        # Dispatch follow-up rows carry ZERO buttons/inputs & state "closed from the escalations list".
        followup_controls = ops_chrome.eval_js(
            f"""(() => {{
                const rows = Array.from(document.querySelectorAll('section.dispatch .esc')).filter(
                    el => (el.textContent || '').includes({json.dumps(task_x1)}) || (el.textContent || '').includes({json.dumps(task_x2)})
                );
                return rows.map(el => ({{
                    kicker: (el.querySelector('.esckick') || {{}}).textContent || '',
                    meta: (el.querySelector('.escmeta') || {{}}).textContent || '',
                    buttons: el.querySelectorAll('button').length,
                    inputs: el.querySelectorAll('input, select, textarea').length
                }}));
            }})()"""
        )
        self.assertEqual(len(followup_controls), 2)
        for row in followup_controls:
            self.assertEqual(row["kicker"].strip(), "follow-up · held by you")
            self.assertIn("closed from the escalations list", row["meta"])
            self.assertEqual(row["buttons"], 0)
            self.assertEqual(row["inputs"], 0)

        # Escalations rows offer ONLY terminal closure (zero ack or transfer controls).
        esc_controls = ops_chrome.eval_js(
            f"""(() => {{
                const ids = [{json.dumps(task_x1)}, {json.dumps(task_x2)}];
                return ids.map(id => {{
                    const who = document.getElementById('esc-who-' + id);
                    const row = who ? who.closest('.esc') : null;
                    const btns = row ? Array.from(row.querySelectorAll('button')).map(b => b.innerText.trim()) : [];
                    return {{ id, btns }};
                }});
            }})()"""
        )
        for item in esc_controls:
            self.assertEqual(len(item["btns"]), 1)
            self.assertIn("Hold to close the last inch", item["btns"][0])
            self.assertNotIn("Acknowledge", item["btns"][0])
            self.assertNotIn("Transfer", item["btns"][0])
            self.assertNotIn("Reassign", item["btns"][0])

        # Verify zero in-page Refresh buttons exist across Escalations/Dispatch/CaseRoom.
        refresh_btns = ops_chrome.eval_js(
            """Array.from(document.querySelectorAll(
                'section.escalations button, section.dispatch button, section.caseroom button'
            )).filter(b => /refresh|reload/i.test(b.innerText || '')).length"""
        )
        self.assertEqual(refresh_btns, 0)

        # Verify API has NO acknowledge/transfer/reassign routes for last-inch escalations.
        for missing_path in (
            f"/api/console/escalations/{task_x1}/acknowledge",
            f"/api/console/escalations/{task_x1}/transfer",
            f"/api/console/escalations/{task_x1}/reassign",
        ):
            r_missing = self._as_operator(OPS, "POST", missing_path, json_body={})
            self.assertEqual(r_missing.status_code, 404, f"{missing_path}: {r_missing.text}")

        # ── Step 2: Supported Dispatch.tsx card Reassign (ops-lead -> case-morgan)
        #    does NOT transfer open follow-ups task_x1 or task_x2! ─────────────
        ops_chrome.type_into(
            f"document.getElementById('reseat-{assign_id_1}')",
            MORGAN,
            desc="reassign seat input",
        )
        ops_chrome.type_into(
            f"document.getElementById('rewhy-{assign_id_1}')",
            "Shift handover of Card X to Case Morgan",
            desc="reassign reason input",
        )
        hold_reassign = ops_chrome.hold_element_900ms(
            f"document.getElementById('reassign-hold-{assign_id_1}')",
            desc="Hold to reassign Card X",
        )
        self.assertTrue(hold_reassign["saw_holding"])
        ops_chrome.wait_for(
            f"!document.getElementById('reassign-hold-{assign_id_1}') "
            f"&& document.querySelector('section.dispatch').innerText.includes({json.dumps(MORGAN)})",
            desc="Dispatch re-read after card reassignment",
        )

        # Confirm Card X assignment moved in DB, then run owed.hold_unheld & worker.beat.
        assign_rows = self._q(
            app_conn,
            "SELECT state, assignee_ref FROM spine.assignment_states "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY assigned_at",
            tid,
            card_x,
        )
        self.assertEqual(
            assign_rows,
            [("reassigned", OPS), ("assigned", MORGAN)],
        )
        owed.hold_unheld(app_conn, tenant_id=tid)
        self._run_beat(tid, app_conn)

        # PROVEN: reassigning the card does NOT transfer task_x1 or task_x2!
        tasks_after_card_reassign = self._open_tasks_by_member(app_conn, tid, notice_x)
        self.assertEqual(tasks_after_card_reassign["member-x1"]["holder_ref"], OPS)
        self.assertEqual(tasks_after_card_reassign["member-x2"]["holder_ref"], OPS)
        self.assertEqual(
            tasks_after_card_reassign["member-x1"]["holding_id"], holding_x1_orig
        )

        # ── Step 3: Lawful 0152 service-level single-task transfer of task_x1
        #    ONLY (`duty_moved` + `owed.hold(..., from_holding=...)`), leaving
        #    task_x2 live on ops-lead. ─────────────────────────────────────────
        with app_conn.transaction(), app_conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s FOR NO KEY UPDATE",
                (tid, notice_x),
            )
            cur.fetchone()
            cur.execute(
                "UPDATE spine.last_inch_holders "
                "SET ended_at = now(), ended_reason = 'duty_moved' "
                "WHERE tenant_id = %s AND holding_id = %s AND ended_at IS NULL",
                (tid, holding_x1_orig),
            )
            self.assertEqual(cur.rowcount, 1)
            new_holding_x1 = owed.hold(
                app_conn,
                cur,
                tenant_id=tid,
                task_id=task_x1,
                notice_id=notice_x,
                from_holding=holding_x1_orig,
            )

        self.assertEqual(new_holding_x1["holder"], MORGAN)
        self.assertEqual(new_holding_x1["basis"], "card_assignee")

        # Verify holding lineage and preserved original ack_deadline in DB.
        x1_holdings = self._q(
            app_conn,
            "SELECT holding_id::text, holder_ref, basis, ack_deadline, "
            "ended_reason, from_holding::text, acked_at, acked_by "
            "FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s ORDER BY assigned_at",
            tid,
            task_x1,
        )
        self.assertEqual(len(x1_holdings), 2)
        self.assertEqual(x1_holdings[0][0], holding_x1_orig)
        self.assertEqual(x1_holdings[0][1], OPS)
        self.assertEqual(x1_holdings[0][4], "duty_moved")
        self.assertIsNone(x1_holdings[0][5])
        self.assertEqual(x1_holdings[1][0], new_holding_x1["holding_id"])
        self.assertEqual(x1_holdings[1][1], MORGAN)
        self.assertEqual(x1_holdings[1][2], "card_assignee")
        self.assertEqual(x1_holdings[1][3], ack_dl_x1_orig)
        self.assertIsNone(x1_holdings[1][4])
        self.assertEqual(x1_holdings[1][5], holding_x1_orig)
        self.assertIsNone(x1_holdings[1][6])
        self.assertIsNone(x1_holdings[1][7])

        # task_x2 remains untouched on ops-lead.
        tasks_post_xfer = self._open_tasks_by_member(app_conn, tid, notice_x)
        self.assertEqual(tasks_post_xfer["member-x1"]["holder_ref"], MORGAN)
        self.assertEqual(tasks_post_xfer["member-x2"]["holder_ref"], OPS)
        self.assertEqual(tasks_post_xfer["member-x2"]["ack_deadline"], ack_dl_x2_orig)

        # ── Step 4: Original operator's already-open tab stays STALE before reload
        ops_stale_esc_x1 = ops_chrome.eval_js(
            f"document.getElementById('esc-who-{task_x1}').closest('.esc').textContent"
        )
        self.assertIn(f"follow-up held by you · {OPS}", ops_stale_esc_x1)

        # ── Step 5: Currently responsible operator (`case-morgan`) live Chrome ─
        morgan_chrome = self._new_chrome()
        morgan_chrome.sign_in(MORGAN, PW, DISPLAY_NAMES[MORGAN])
        morgan_chrome.navigate_console(f"/console?card={card_x}")
        morgan_chrome.wait_for_card_panels(card_x)

        morgan_esc_x1 = morgan_chrome.eval_js(
            f"document.getElementById('esc-who-{task_x1}').closest('.esc').textContent"
        )
        morgan_esc_x2 = morgan_chrome.eval_js(
            f"document.getElementById('esc-who-{task_x2}').closest('.esc').textContent"
        )
        self.assertIn("member-x1", morgan_esc_x1)
        self.assertIn(f"follow-up held by you · {MORGAN} · basis card_assignee", morgan_esc_x1)
        self.assertIn(EXPECTED_DISPATCH_EXPIRED_REASON_SENTENCE, morgan_esc_x1)
        self.assertIn("member-x2", morgan_esc_x2)
        self.assertIn(f"follow-up held by {OPS} · basis card_assignee", morgan_esc_x2)

        morgan_disp_x1 = morgan_chrome.eval_js(
            f"""Array.from(document.querySelectorAll('section.dispatch .esc')).find(
                el => (el.textContent || '').includes({json.dumps(task_x1)})
            ).textContent"""
        )
        morgan_disp_x2 = morgan_chrome.eval_js(
            f"""Array.from(document.querySelectorAll('section.dispatch .esc')).find(
                el => (el.textContent || '').includes({json.dumps(task_x2)})
            ).textContent"""
        )
        self.assertIn("follow-up · held by you", morgan_disp_x1)
        self.assertIn(MORGAN, morgan_disp_x1)
        self.assertNotIn("member-x1", morgan_disp_x1)
        self.assertNotIn("follow-up · held by you", morgan_disp_x2)
        self.assertIn(OPS, morgan_disp_x2)

        morgan_case_pre = morgan_chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_x}\"] .deliverypanel').textContent"
        )
        self.assertIn("1 on SMS", morgan_case_pre)
        self.assertIn("the wire proves dispatched, no more — never a read", morgan_case_pre)
        self.assertNotIn("gateway_accepted", morgan_case_pre)

        # Delayed SMS carrier DLR arrives for member-x1 while morgan_chrome is open.
        rows_x = self._delivery_rows(app_conn, tid, notice_x)
        send.record_dlr(
            app_conn,
            tenant_id=tid,
            provider_ref=rows_x[("member-x1", "sms")]["receipt_ref"],
            status="delivered",
            channel="sms",
        )
        restore_reach.open_restore_reach_tasks(
            app_conn, tenant_id=tid, notice_id=notice_x
        )

        # Before reload: morgan's open CaseRoom stays stale (no auto-poll).
        morgan_case_stale = morgan_chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_x}\"] .deliverypanel').textContent"
        )
        self.assertNotIn("gateway_accepted", morgan_case_stale)

        # After reload: CaseRoom updates to gateway_accepted; Escalations/Dispatch
        # show ZERO change on task_x1 (still open, zero mention of delayed DLR).
        morgan_chrome.reload_console()
        morgan_chrome.wait_for_card_panels(card_x)
        morgan_case_post_dlr = morgan_chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_x}\"] .deliverypanel').textContent"
        )
        self.assertIn("the wire proves gateway_accepted, no more — never a read", morgan_case_post_dlr)
        morgan_esc_x1_post_dlr = morgan_chrome.eval_js(
            f"document.getElementById('esc-who-{task_x1}').closest('.esc').textContent"
        )
        self.assertIn(f"follow-up held by you · {MORGAN} · basis card_assignee", morgan_esc_x1_post_dlr)
        self.assertIn(EXPECTED_DISPATCH_EXPIRED_REASON_SENTENCE, morgan_esc_x1_post_dlr)
        self.assertNotIn("gateway_accepted", morgan_esc_x1_post_dlr)

        # ── Step 6: case-morgan closes task_x1 via live 900ms hold in Chrome ──
        r_notices_before_close = self._as_operator(
            MORGAN, "GET", f"/api/console/cards/{card_x}/notices"
        ).json()["notices"][0]["deliveries"]

        morgan_chrome.type_into(
            f"document.getElementById('walk-{task_x1}')",
            "Called member-x1 on campus line and delivered shutoff guidance",
            desc="resolve reason task_x1",
        )
        hold_close_x1 = morgan_chrome.hold_element_900ms(
            f"document.getElementById('close-{task_x1}')",
            desc="Hold to close task_x1",
        )
        self.assertTrue(hold_close_x1["saw_holding"])
        morgan_chrome.wait_for(
            f"!document.getElementById('esc-who-{task_x1}')",
            desc="task_x1 vanished from Escalations immediately after resolve",
        )

        # Verify sibling Dispatch.tsx on the SAME tab stays STALE until reload!
        sibling_disp_still_has_x1 = morgan_chrome.eval_js(
            f"document.querySelector('section.dispatch').textContent.includes({json.dumps(task_x1)})"
        )
        self.assertTrue(
            sibling_disp_still_has_x1,
            "Dispatch.tsx listens only to useActed('dispatch'), so task_x1 remains stale until reload",
        )

        # Verify restore_reach.resolved staged & CaseRoom totals 100% unchanged.
        staged_res_x1 = self._q(
            app_conn,
            "SELECT payload->>'task_id', payload->>'resolved_by', payload->>'member_ref' "
            "FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'restore_reach.resolved' "
            "  AND payload->>'task_id' = %s",
            tid,
            card_x,
            task_x1,
        )
        self.assertEqual(staged_res_x1, [(task_x1, MORGAN, "member-x1")])

        r_notices_after_close_x1 = self._as_operator(
            MORGAN, "GET", f"/api/console/cards/{card_x}/notices"
        ).json()["notices"][0]["deliveries"]
        self.assertEqual(r_notices_after_close_x1, r_notices_before_close)

        # After reload, Dispatch clears task_x1 while CaseRoom stays unchanged.
        morgan_chrome.reload_console()
        morgan_chrome.wait_for_card_panels(card_x)
        self.assertFalse(
            morgan_chrome.eval_js(
                f"document.querySelector('section.dispatch').textContent.includes({json.dumps(task_x1)})"
            )
        )
        self.assertEqual(
            morgan_chrome.eval_js(
                f"document.querySelector('section.caseroom[data-card-id=\"{card_x}\"] .deliverypanel').textContent"
            ),
            morgan_case_post_dlr,
        )

        # ── Step 7: Original operator (`ops-lead`) reloads & sees her remaining
        #    task_x2 intact, task_x1 gone, unchanged CaseRoom totals, then closes
        #    her own remaining task_x2 cleanly in Chrome 159. ──────────────────
        ops_chrome.reload_console()
        ops_chrome.wait_for_card_panels(card_x)

        self.assertIsNone(
            ops_chrome.eval_js(f"document.getElementById('esc-who-{task_x1}')")
        )
        ops_esc_x2 = ops_chrome.eval_js(
            f"document.getElementById('esc-who-{task_x2}').closest('.esc').textContent"
        )
        self.assertIn("member-x2", ops_esc_x2)
        self.assertIn(f"follow-up held by you · {OPS} · basis card_assignee", ops_esc_x2)
        self.assertIn(EXPECTED_DISPATCH_EXPIRED_REASON_SENTENCE, ops_esc_x2)

        ops_disp_text = ops_chrome.eval_js("document.querySelector('section.dispatch').textContent")
        self.assertNotIn(task_x1, ops_disp_text)
        self.assertIn(task_x2, ops_disp_text)
        self.assertIn("follow-up · held by you", ops_disp_text)

        # ops-lead still sees unchanged Notice X aggregate totals (including the
        # 1 gateway_accepted SMS that belonged to already-closed member-x1!).
        ops_case_text = ops_chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_x}\"] .deliverypanel').textContent"
        )
        self.assertEqual(ops_case_text, morgan_case_post_dlr)
        self.assertEqual(
            self._open_tasks_by_member(app_conn, tid, notice_x)["member-x2"]["ack_deadline"],
            ack_dl_x2_orig,
        )

        # ops-lead closes her remaining task_x2 via live 900ms hold in Chrome.
        ops_chrome.type_into(
            f"document.getElementById('walk-{task_x2}')",
            "Visited member-x2 desk in person and delivered notice",
            desc="resolve reason task_x2",
        )
        hold_close_x2 = ops_chrome.hold_element_900ms(
            f"document.getElementById('close-{task_x2}')",
            desc="Hold to close task_x2",
        )
        self.assertTrue(hold_close_x2["saw_holding"])
        ops_chrome.wait_for(
            f"document.querySelector('section.escalations').textContent.includes({json.dumps(EXPECTED_CALM_ESCALATIONS)})",
            desc="Escalations calm state after ops-lead closes remaining task_x2",
        )
        ops_chrome.reload_console()
        ops_chrome.wait_for_card_panels(card_x)
        self.assertNotIn(
            task_x2,
            ops_chrome.eval_js("document.querySelector('section.dispatch').textContent"),
        )
        self.assertEqual(
            self._as_operator(OPS, "GET", f"/api/console/cards/{card_x}/notices").json()[
                "notices"
            ][0]["deliveries"],
            r_notices_before_close,
        )

    # ── TEST 3 ─────────────────────────────────────────────────────────────

    def test_3_live_email_webhook_delayed_delivery_and_late_bounce_at_expiry(
        self,
    ) -> None:
        """Live signed HTTP POST /webhooks/email/events after dispatch_expired:
        (a) delayed Delivery for member-e1 updates CaseRoom to gateway_accepted
        while keeping task_e1 OPEN (#483), and (b) delayed Bounce for member-e2
        demotes pre-expiry gateway_accepted -> failed and opens a new task_e2 on
        the next restore_reach sweep."""
        tid, app_conn = self._seed_campus(
            "t3",
            {
                "space-o08-hall-e": (
                    "O08 Email Webhook Hall (fictional)",
                    [
                        ("member-e1", PHONE_E1, "member-e1@example.edu"),
                        ("member-e2", PHONE_E2, "member-e2@example.edu"),
                    ],
                ),
            },
        )
        card_e, notice_e, _ = self._create_assigned_card_and_approved_notice(
            tid,
            app_conn,
            space_id="space-o08-hall-e",
            assignee_ref=OPS,
            approve_reason="O08 Hall E delayed email callback test (fictional)",
        )

        # Unsigned email webhook must fail closed with 403 before touching DB.
        r_unsigned = self._signed_email_webhook(
            "EM-o08-unsigned-probe", "Delivery", signed=False
        )
        self.assertEqual(r_unsigned.status_code, 403)
        self.assertEqual(r_unsigned.json(), {"detail": "Invalid webhook signature."})

        def deliver_e2_email_before_expiry(ender_conn: psycopg.Connection) -> None:
            [(e2_ref,)] = self._q(
                ender_conn,
                "SELECT receipt_ref FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s "
                "  AND recipient_ref = 'member-e2' AND channel = 'email'",
                tid,
                notice_e,
            )
            r_pre = self._signed_email_webhook(e2_ref, "Delivery", signed=True)
            self.assertEqual(r_pre.status_code, 200, r_pre.text)
            self.assertEqual(r_pre.json(), {"disposition": "accepted"})

        sms_e = _LocalSmsWire(
            refuse={PHONE_E1, PHONE_E2},
            before_send={
                PHONE_E2: self._expire_notice_mid_flight(
                    tid, notice_e, before_expire=deliver_e2_email_before_expiry
                )
            },
        )
        mail_e = _LocalMailWire()
        self._run_beat(
            tid, app_conn, sms_wire=sms_e, mail_wire=mail_e, allow_dispatch_error=True
        )
        self._run_beat(tid, app_conn)

        rows_e_init = self._delivery_rows(app_conn, tid, notice_e)
        self.assertEqual(rows_e_init[("member-e1", "sms")]["state"], "failed")
        self.assertEqual(rows_e_init[("member-e1", "email")]["state"], "dispatched")
        self.assertEqual(rows_e_init[("member-e2", "sms")]["state"], "failed")
        self.assertEqual(rows_e_init[("member-e2", "email")]["state"], "gateway_accepted")

        seal_e = self._expired_seal_payload(app_conn, tid, card_e, notice_e)
        self.assertEqual(seal_e["to_state"], "dispatch_expired")
        self.assertEqual(
            seal_e["reached_at_end"], [rows_e_init[("member-e2", "email")]["delivery_id"]]
        )

        # At expiry: member-e1 has 1 open task (task_e1); member-e2 has 0 tasks.
        tasks_e_init = self._open_tasks_by_member(app_conn, tid, notice_e)
        self.assertEqual(set(tasks_e_init.keys()), {"member-e1"})
        task_e1 = tasks_e_init["member-e1"]["task_id"]

        chrome = self._new_chrome()
        chrome.sign_in(OPS, PW, DISPLAY_NAMES[OPS])
        chrome.navigate_console(f"/console?card={card_e}")
        chrome.wait_for_card_panels(card_e)

        case_init = chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_e}\"] .deliverypanel').textContent"
        )
        esc_init = chrome.eval_js("document.querySelector('section.escalations').textContent")
        self.assertIn("2 SMS · the carrier failed it — nothing reached them", case_init)
        self.assertIn("the wire proves dispatched, no more — never a read", case_init)
        self.assertIn("the wire proves gateway_accepted, no more — never a read", case_init)
        self.assertIn("member-e1", esc_init)
        self.assertNotIn("member-e2", esc_init)

        # ── 1. Delayed post-expiry email Delivery for member-e1 via signed HTTP ─
        e1_email_ref = rows_e_init[("member-e1", "email")]["receipt_ref"]
        r_deliv = self._signed_email_webhook(e1_email_ref, "Delivery", signed=True)
        self.assertEqual(r_deliv.status_code, 200, r_deliv.text)
        self.assertEqual(r_deliv.json(), {"disposition": "accepted"})

        rows_e_after_deliv = self._delivery_rows(app_conn, tid, notice_e)
        self.assertEqual(
            rows_e_after_deliv[("member-e1", "email")]["state"], "gateway_accepted"
        )
        sweep_after_deliv = restore_reach.open_restore_reach_tasks(
            app_conn, tenant_id=tid, notice_id=notice_e
        )
        self.assertEqual(
            [(u["member_ref"], u["opened"]) for u in sweep_after_deliv],
            [("member-e1", False)],
        )
        self.assertEqual(
            restore_reach.reached_only_after_end(
                app_conn, tenant_id=tid, notice_id=notice_e
            ),
            {"member-e1"},
        )
        tasks_after_deliv = self._open_tasks_by_member(app_conn, tid, notice_e)
        self.assertEqual(set(tasks_after_deliv.keys()), {"member-e1"})
        self.assertEqual(tasks_after_deliv["member-e1"]["task_id"], task_e1)

        # Before reload: Chrome stays stale (still shows dispatched).
        self.assertIn(
            "the wire proves dispatched, no more — never a read",
            chrome.eval_js(
                f"document.querySelector('section.caseroom[data-card-id=\"{card_e}\"] .deliverypanel').textContent"
            ),
        )
        # After reload: CaseRoom shows 2 on email (gateway_accepted), zero dispatched,
        # while Escalations STILL keeps member-e1 open!
        chrome.reload_console()
        chrome.wait_for_card_panels(card_e)
        case_after_deliv = chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_e}\"] .deliverypanel').textContent"
        )
        esc_after_deliv = chrome.eval_js("document.querySelector('section.escalations').textContent")
        self.assertIn("2 on email", case_after_deliv)
        self.assertIn("the wire proves gateway_accepted, no more — never a read", case_after_deliv)
        self.assertNotIn("dispatched", case_after_deliv)
        self.assertIn("1 unreached · a named human is owed", esc_after_deliv)
        self.assertIn("member-e1", esc_after_deliv)

        # ── 2. Delayed post-expiry email Bounce for member-e2 via signed HTTP ──
        e2_email_ref = rows_e_init[("member-e2", "email")]["receipt_ref"]
        r_bounce = self._signed_email_webhook(e2_email_ref, "Bounce", signed=True)
        self.assertEqual(r_bounce.status_code, 200, r_bounce.text)
        self.assertEqual(r_bounce.json(), {"disposition": "accepted"})

        rows_e_after_bounce = self._delivery_rows(app_conn, tid, notice_e)
        self.assertEqual(rows_e_after_bounce[("member-e2", "email")]["state"], "failed")
        self.assertEqual(
            rows_e_after_bounce[("member-e2", "email")]["detail"], "dlr:failed"
        )

        # Next sweep opens a NEW restore_reach_task for member-e2!
        sweep_after_bounce = restore_reach.open_restore_reach_tasks(
            app_conn, tenant_id=tid, notice_id=notice_e
        )
        by_ref = {u["member_ref"]: u for u in sweep_after_bounce}
        self.assertEqual(set(by_ref.keys()), {"member-e1", "member-e2"})
        self.assertFalse(by_ref["member-e1"]["opened"])
        self.assertTrue(by_ref["member-e2"]["opened"])
        self.assertIsNotNone(by_ref["member-e2"]["task_id"])
        self.assertEqual(by_ref["member-e2"]["reason"], "dispatch_expired")
        self.assertFalse(by_ref["member-e2"]["high_need"])

        tasks_after_bounce = self._open_tasks_by_member(app_conn, tid, notice_e)
        self.assertEqual(set(tasks_after_bounce.keys()), {"member-e1", "member-e2"})
        self.assertEqual(tasks_after_bounce["member-e2"]["holder_ref"], OPS)

        # Before reload: Chrome still shows stale 2 on email & 1 escalation.
        self.assertIn(
            "2 on email",
            chrome.eval_js(
                f"document.querySelector('section.caseroom[data-card-id=\"{card_e}\"] .deliverypanel').textContent"
            ),
        )
        self.assertNotIn(
            "member-e2",
            chrome.eval_js("document.querySelector('section.escalations').textContent"),
        )

        # After reload: CaseRoom shows 1 gateway_accepted + 1 failed email;
        # Escalations now lists BOTH member-e1 and member-e2 identically as dispatch_expired.
        chrome.reload_console()
        chrome.wait_for_card_panels(card_e)
        case_after_bounce = chrome.eval_js(
            f"document.querySelector('section.caseroom[data-card-id=\"{card_e}\"] .deliverypanel').textContent"
        )
        esc_after_bounce = chrome.eval_js(
            "document.querySelector('section.escalations').textContent"
        )
        self.assertIn("1 on email", case_after_bounce)
        self.assertIn("the wire proves gateway_accepted, no more — never a read", case_after_bounce)
        self.assertIn("1 email · the carrier failed it — nothing reached them", case_after_bounce)
        self.assertIn("2 unreached · a named human is owed", esc_after_bounce)
        self.assertIn("member-e1", esc_after_bounce)
        self.assertIn("member-e2", esc_after_bounce)
        self.assertEqual(
            esc_after_bounce.count(EXPECTED_DISPATCH_EXPIRED_REASON_SENTENCE), 2
        )

    # ── TEST 4 ─────────────────────────────────────────────────────────────

    def test_4_five_way_separation_and_ledger_honesty(self) -> None:
        """Empirical 5-way separation across DB, console JSON APIs, folded
        Ledger, and live Chrome 159 DOM:
          (a) provider acceptance (`dispatched`, `accepted_at`),
          (b) later status (`gateway_accepted` vs `failed`) & expiry evidence,
          (c) contact (human outreach, unverified by any wire),
          (d) accepting responsibility (`last_inch_holders` unacked),
          (e) closure (`restore_reach.resolved` folded with stripped payload
              values while CaseRoom totals & `claims_read=False` stay unchanged)."""
        tid, app_conn = self._seed_campus(
            "t4",
            {
                "space-o08-hall-s": (
                    "O08 Five-Way Separation Hall (fictional)",
                    [
                        ("member-s1", PHONE_X1, "member-s1@example.edu"),
                        ("member-s2", PHONE_X2, "member-s2@example.edu"),
                    ],
                ),
            },
        )
        card_s, notice_s, _ = self._create_assigned_card_and_approved_notice(
            tid,
            app_conn,
            space_id="space-o08-hall-s",
            assignee_ref=OPS,
            approve_reason="O08 five-way separation notice (fictional)",
        )
        sms_s = _LocalSmsWire(
            refuse={PHONE_X2},
            before_send={PHONE_X2: self._expire_notice_mid_flight(tid, notice_s)},
        )
        mail_s = _LocalMailWire(refuse={"member-s1@example.edu"})
        self._run_beat(
            tid, app_conn, sms_wire=sms_s, mail_wire=mail_s, allow_dispatch_error=True
        )
        self._run_beat(tid, app_conn)

        # (a) Provider acceptance: dispatched has accepted_at & receipt_ref;
        #     honesty='presumed', claims_read=False.
        rows_pre = self._delivery_rows(app_conn, tid, notice_s)
        self.assertEqual(rows_pre[("member-s1", "sms")]["state"], "dispatched")
        self.assertIsNotNone(rows_pre[("member-s1", "sms")]["accepted_at"])
        self.assertIsNotNone(rows_pre[("member-s1", "sms")]["receipt_ref"])
        self.assertEqual(rows_pre[("member-s2", "email")]["state"], "dispatched")
        self.assertIsNotNone(rows_pre[("member-s2", "email")]["accepted_at"])
        self.assertEqual(rows_pre[("member-s1", "email")]["state"], "failed")
        self.assertIsNone(rows_pre[("member-s1", "email")]["accepted_at"])

        r_notices_pre = self._as_operator(
            OPS, "GET", f"/api/console/cards/{card_s}/notices"
        ).json()["notices"][0]
        for rung in r_notices_pre["deliveries"]:
            self.assertFalse(rung["claims_read"])
            if rung["state"] == "dispatched":
                self.assertEqual(rung["honesty"], "presumed")
            else:
                self.assertEqual(rung["state"], "failed")
                self.assertEqual(rung["honesty"], "did_not_go")

        # (b) Later status: post-expiry SMS DLR -> gateway_accepted (presumed,
        #     claims_read=False) + post-expiry email Bounce -> failed (did_not_go).
        send.record_dlr(
            app_conn,
            tenant_id=tid,
            provider_ref=rows_pre[("member-s1", "sms")]["receipt_ref"],
            status="delivered",
            channel="sms",
        )
        r_bounce = self._signed_email_webhook(
            rows_pre[("member-s2", "email")]["receipt_ref"], "Bounce", signed=True
        )
        self.assertEqual(r_bounce.status_code, 200, r_bounce.text)
        self._run_beat(tid, app_conn)

        r_notices_post_dlr = self._as_operator(
            OPS, "GET", f"/api/console/cards/{card_s}/notices"
        ).json()["notices"][0]
        by_ch_state = {
            (d["channel"], d["state"]): (d["count"], d["honesty"], d["claims_read"])
            for d in r_notices_post_dlr["deliveries"]
        }
        self.assertEqual(
            by_ch_state,
            {
                ("sms", "gateway_accepted"): (1, "presumed", False),
                ("sms", "failed"): (1, "did_not_go", False),
                ("email", "failed"): (2, "did_not_go", False),
            },
        )
        # Task for member-s1 stays open because reached_at_end was [].
        tasks_s = self._open_tasks_by_member(app_conn, tid, notice_s)
        self.assertEqual(set(tasks_s.keys()), {"member-s1", "member-s2"})
        task_s1 = tasks_s["member-s1"]["task_id"]

        # (c) Contact & (d) Accepting responsibility:
        #     last_inch_holders names ops-lead with acked_at/acked_by NULL;
        #     zero pages were sent for ordinary high_need=False tasks;
        #     delivery_projections carry no human-contact or confirmed_read state.
        self.assertEqual(tasks_s["member-s1"]["holder_ref"], OPS)
        self.assertIsNone(tasks_s["member-s1"]["acked_at"])
        self.assertIsNone(tasks_s["member-s1"]["acked_by"])
        [(followup_page_count,)] = self._q(
            app_conn,
            "SELECT count(*) FROM spine.pages "
            "WHERE tenant_id = %s "
            "  AND (subject_kind = 'restore_reach_high_need' "
            "       OR subject_id = ANY(%s::uuid[]))",
            tid,
            [task_s1, tasks_s["member-s2"]["task_id"]],
        )
        self.assertEqual(followup_page_count, 0)
        [(confirmed_count,)] = self._q(
            app_conn,
            "SELECT count(*) FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND state = 'confirmed_read'",
            tid,
        )
        self.assertEqual(confirmed_count, 0)

        # (e) Closure via live Chrome 159 + real worker.beat fold & Ledger honesty.
        deliv_snapshot_before = self._q(
            app_conn,
            "SELECT delivery_id::text, recipient_ref, channel, state, receipt_ref, "
            "accepted_at, detail FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s ORDER BY delivery_id",
            tid,
            notice_s,
        )

        chrome = self._new_chrome()
        chrome.sign_in(OPS, PW, DISPLAY_NAMES[OPS])
        chrome.navigate_console(f"/console?card={card_s}")
        chrome.wait_for_card_panels(card_s)

        # Verify Escalations explicitly states claim-not-receipt before closing.
        weight_text = chrome.eval_js(
            f"document.getElementById('weight-{task_s1}').textContent"
        )
        self.assertIn("your claim to have reached them — never a delivery the wire proved", weight_text)

        chrome.type_into(
            f"document.getElementById('walk-{task_s1}')",
            "Confirmed reach with member-s1 during in-person check",
            desc="resolve reason task_s1",
        )
        hold_res = chrome.hold_element_900ms(
            f"document.getElementById('close-{task_s1}')",
            desc="Hold to close task_s1",
        )
        self.assertTrue(hold_res["saw_holding"])
        chrome.wait_for(
            f"!document.getElementById('esc-who-{task_s1}')",
            desc="task_s1 removed from Escalations",
        )

        # Fold restore_reach.resolved onto the hash chain + RFC-3161 TSA anchor.
        self._run_beat(tid, app_conn)

        # Delivery rows & CaseRoom aggregate totals are 100% unchanged by closure!
        deliv_snapshot_after = self._q(
            app_conn,
            "SELECT delivery_id::text, recipient_ref, channel, state, receipt_ref, "
            "accepted_at, detail FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s ORDER BY delivery_id",
            tid,
            notice_s,
        )
        self.assertEqual(deliv_snapshot_after, deliv_snapshot_before)

        r_notices_after = self._as_operator(
            OPS, "GET", f"/api/console/cards/{card_s}/notices"
        ).json()["notices"][0]
        self.assertEqual(r_notices_after["deliveries"], r_notices_post_dlr["deliveries"])

        # Escalations & Dispatch drop task_s1; Holds stays clear.
        r_esc_after = self._as_operator(OPS, "GET", "/api/console/escalations").json()
        self.assertEqual(
            [e["member_ref"] for e in r_esc_after["escalations"]], ["member-s2"]
        )
        r_disp_after = self._as_operator(OPS, "GET", "/api/console/dispatch").json()
        self.assertEqual(
            [f["task_id"] for f in r_disp_after["follow_ups"]],
            [tasks_s["member-s2"]["task_id"]],
        )
        r_holds_after = self._as_operator(
            OPS, "GET", f"/api/console/cards/{card_s}/holds"
        ).json()
        self.assertEqual(r_holds_after["unserved"], [])
        self.assertEqual(r_holds_after["in_flight"], [])

        # Ledger API & Chrome DOM: 0 breaks, honest headline, stripped payload values.
        r_ledger = self._as_operator(OPS, "GET", f"/api/console/cards/{card_s}/ledger")
        self.assertEqual(r_ledger.status_code, 200, r_ledger.text)
        led = r_ledger.json()
        self.assertEqual(led["chain"]["breaks"], 0)
        self.assertEqual(led["chain"]["checked"], ["canonical", "chain"])
        self.assertEqual(
            led["chain"]["unchecked"], ["merkle", "timestamp", "coverage"]
        )
        literals = [e["literal"] for e in led["entries"]]
        self.assertIn("notice.approved", literals)
        self.assertIn("notice.expired", literals)
        self.assertIn("delivery.state_changed", literals)
        self.assertIn("restore_reach.opened", literals)
        self.assertIn("restore_reach.resolved", literals)

        [res_entry] = [
            e for e in led["entries"] if e["literal"] == "restore_reach.resolved"
        ]
        self.assertEqual(res_entry["actor_type"], "human")
        self.assertEqual(res_entry["actor_ref"], OPS)
        self.assertEqual(res_entry["actor_kind"], "seat")
        self.assertIn("resolved_reason", res_entry["payload_keys"])
        self.assertNotIn("member-s1", r_ledger.text)
        self.assertNotIn("in-person check", r_ledger.text)

        chrome.reload_console()
        chrome.wait_for_card_panels(card_s)
        led_dom = chrome.eval_js("document.querySelector('section.ledgrid').textContent")
        self.assertIn("0 breaks", led_dom)
        self.assertIn(EXPECTED_RESOLVED_LEDGER_HEADLINE, led_dom)
        self.assertIn(f"act of {OPS}", led_dom)
        self.assertNotIn("member-s1", led_dom)
        self.assertNotIn("in-person check", led_dom)

    # ── TEST 5 ─────────────────────────────────────────────────────────────

    def test_5_privacy_boundaries_authority_and_untouched_control(self) -> None:
        """Privacy boundaries intact across CaseRoom, Dispatch, Holds, Ledger,
        and Escalations; 401 unauthenticated & 403 shield-officer enforcement
        with zero DB mutation; untouched control notice/recipient 100% isolated."""
        tid, app_conn = self._seed_campus(
            "t5",
            {
                "space-o08-hall-a": (
                    "O08 Primary Hall A (fictional)",
                    [
                        ("member-x1", PHONE_X1, "member-x1@example.edu"),
                        ("member-x2", PHONE_X2, "member-x2@example.edu"),
                    ],
                ),
                "space-o08-hall-u": (
                    "O08 Untouched Control Hall U (fictional)",
                    [
                        ("member-u1", PHONE_UNTOUCHED, "member-u1@example.edu"),
                    ],
                ),
            },
        )
        card_a, notice_a, assign_a = self._create_assigned_card_and_approved_notice(
            tid,
            app_conn,
            space_id="space-o08-hall-a",
            assignee_ref=OPS,
            approve_reason="O08 Hall A primary notice (fictional)",
        )
        sms_a = _LocalSmsWire(
            refuse={PHONE_X2},
            before_send={PHONE_X2: self._expire_notice_mid_flight(tid, notice_a)},
        )
        mail_a = _LocalMailWire(refuse={"member-x1@example.edu"})
        self._run_beat(
            tid, app_conn, sms_wire=sms_a, mail_wire=mail_a, allow_dispatch_error=True
        )

        # Untouched separate ordinary notice/recipient on the same fictional campus.
        card_u, notice_u, _ = self._create_assigned_card_and_approved_notice(
            tid,
            app_conn,
            space_id="space-o08-hall-u",
            assignee_ref=OPS,
            approve_reason="O08 Hall U untouched control notice (fictional)",
        )
        sms_u = _LocalSmsWire(
            before_send={PHONE_UNTOUCHED: self._expire_notice_mid_flight(tid, notice_u)}
        )
        mail_u = _LocalMailWire(refuse={"member-u1@example.edu"})
        self._run_beat(
            tid, app_conn, sms_wire=sms_u, mail_wire=mail_u, allow_dispatch_error=True
        )
        self._run_beat(tid, app_conn)

        tasks_a = self._open_tasks_by_member(app_conn, tid, notice_a)
        tasks_u_before = self._open_tasks_by_member(app_conn, tid, notice_u)
        self.assertEqual(set(tasks_a.keys()), {"member-x1", "member-x2"})
        self.assertEqual(set(tasks_u_before.keys()), {"member-u1"})
        task_x1 = tasks_a["member-x1"]["task_id"]
        task_x2 = tasks_a["member-x2"]["task_id"]

        # Snapshot untouched control Notice U across DB and API.
        ctrl_notice_before = self._q(
            app_conn,
            "SELECT state, expiry FROM spine.notices "
            "WHERE tenant_id = %s AND notice_id = %s",
            tid,
            notice_u,
        )
        ctrl_delivs_before = self._q(
            app_conn,
            "SELECT delivery_id::text, recipient_ref, channel, state, receipt_ref, "
            "accepted_at, detail FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s ORDER BY delivery_id",
            tid,
            notice_u,
        )
        ctrl_tasks_before = self._q(
            app_conn,
            "SELECT task_id::text, member_ref, reason, high_need, resolved_at "
            "FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s ORDER BY task_id",
            tid,
            notice_u,
        )
        ctrl_holdings_before = self._q(
            app_conn,
            "SELECT holding_id::text, holder_ref, basis, ack_deadline, ended_at, ended_reason "
            "FROM spine.last_inch_holders "
            "WHERE tenant_id = %s AND task_id = %s ORDER BY assigned_at",
            tid,
            tasks_u_before["member-u1"]["task_id"],
        )
        ctrl_api_before = self._as_operator(
            OPS, "GET", f"/api/console/cards/{card_u}/notices"
        ).json()

        # ── 1. Privacy boundaries on ordinary supported APIs & Chrome 159 DOM ──
        forbidden_ids = (
            "member-x1",
            "member-x2",
            "member-u1",
            PHONE_X1,
            PHONE_X2,
            PHONE_UNTOUCHED,
            "5550171",
            "5550172",
            "5550177",
            "@example.edu",
        )
        r_notices_a = self._as_operator(OPS, "GET", f"/api/console/cards/{card_a}/notices")
        r_dispatch = self._as_operator(OPS, "GET", "/api/console/dispatch")
        r_holds_a = self._as_operator(OPS, "GET", f"/api/console/cards/{card_a}/holds")
        r_ledger_a = self._as_operator(OPS, "GET", f"/api/console/cards/{card_a}/ledger")
        r_esc = self._as_operator(OPS, "GET", "/api/console/escalations")
        for resp in (r_notices_a, r_dispatch, r_holds_a, r_ledger_a, r_esc):
            self.assertEqual(resp.status_code, 200, resp.text)

        for surface_name, raw_text in (
            ("CaseRoom JSON", r_notices_a.text),
            ("Dispatch JSON", r_dispatch.text),
            ("Holds JSON", r_holds_a.text),
            ("Ledger JSON", r_ledger_a.text),
        ):
            for secret in forbidden_ids:
                self.assertNotIn(
                    secret, raw_text, f"{surface_name} leaked {secret!r}"
                )

        # Escalations carries governed member_ref ONLY — never phone or email!
        for contact_secret in (
            PHONE_X1,
            PHONE_X2,
            PHONE_UNTOUCHED,
            "5550171",
            "5550172",
            "5550177",
            "@example.edu",
        ):
            self.assertNotIn(contact_secret, r_esc.text)

        chrome = self._new_chrome()
        chrome.sign_in(OPS, PW, DISPLAY_NAMES[OPS])
        chrome.navigate_console(f"/console?card={card_a}")
        chrome.wait_for_card_panels(card_a)

        dom_surfaces = {
            "CaseRoom DOM": chrome.eval_js(
                f"document.querySelector('section.caseroom[data-card-id=\"{card_a}\"]').textContent"
            ),
            "Dispatch DOM": chrome.eval_js(
                "document.querySelector('section.dispatch').textContent"
            ),
            "Holds DOM": chrome.eval_js(
                "document.querySelector('section.holds').textContent"
            ),
            "Ledger DOM": chrome.eval_js(
                "document.querySelector('section.ledgrid').textContent"
            ),
        }
        self.assertIn(EXPECTED_WITHHELD_SAID, dom_surfaces["CaseRoom DOM"])
        self.assertIn(EXPECTED_WITHHELD_TIER, dom_surfaces["CaseRoom DOM"])
        for surface_name, text in dom_surfaces.items():
            for secret in forbidden_ids:
                self.assertNotIn(secret, text, f"{surface_name} leaked {secret!r}")

        esc_dom = chrome.eval_js("document.querySelector('section.escalations').textContent")
        for contact_secret in (PHONE_X1, PHONE_X2, PHONE_UNTOUCHED, "@example.edu"):
            self.assertNotIn(contact_secret, esc_dom)

        # ── 2. Authority: unauthenticated 401 & shield-officer 403 ────────────
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as anon:
            for method, path, body in (
                ("GET", "/api/console/escalations", None),
                ("GET", "/api/console/dispatch", None),
                ("POST", f"/api/console/escalations/{task_x1}/resolve", {"reason": "no auth"}),
                ("GET", f"/api/console/cards/{card_a}/notices", None),
                ("GET", f"/api/console/cards/{card_a}/holds", None),
                ("GET", f"/api/console/cards/{card_a}/ledger", None),
            ):
                r_unauth = anon.request(method, path, json=body)
                self.assertEqual(r_unauth.status_code, 401, f"{method} {path}: {r_unauth.text}")

        for method, path, body in (
            ("GET", "/api/console/escalations", None),
            ("GET", "/api/console/dispatch", None),
            ("POST", f"/api/console/escalations/{task_x1}/resolve", {"reason": "shield attempt"}),
        ):
            r_sh = self._as_operator(SHIELD, method, path, json_body=body)
            self.assertEqual(r_sh.status_code, 403, f"shield {method} {path}: {r_sh.text}")
            self.assertEqual(r_sh.json()["detail"]["code"], "shield_seat")

        # Confirm zero DB mutation from refused shield-officer resolve attempt.
        [(res_at_after_shield,)] = self._q(
            app_conn,
            "SELECT resolved_at FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND task_id = %s",
            tid,
            task_x1,
        )
        self.assertIsNone(res_at_after_shield)
        [(resolved_events,)] = self._q(
            app_conn,
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'restore_reach.resolved'",
            tid,
        )
        self.assertEqual(resolved_events, 0)

        # ── 3. Mutate Card A (reassign, transfer, delayed SMS DLR, delayed email
        #    webhook, close task_x1 & task_x2) and verify untouched Control U ─
        r_re = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/assignments/{assign_a}/reassign",
            json_body={
                "assignee_ref": MORGAN,
                "ack_minutes": 45,
                "reason": "Handover Card A to Case Morgan",
            },
        )
        self.assertEqual(r_re.status_code, 200, r_re.text)

        with app_conn.transaction(), app_conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s FOR NO KEY UPDATE",
                (tid, notice_a),
            )
            cur.fetchone()
            cur.execute(
                "UPDATE spine.last_inch_holders "
                "SET ended_at = now(), ended_reason = 'duty_moved' "
                "WHERE tenant_id = %s AND holding_id = %s AND ended_at IS NULL",
                (tid, tasks_a["member-x1"]["holding_id"]),
            )
            owed.hold(
                app_conn,
                cur,
                tenant_id=tid,
                task_id=task_x1,
                notice_id=notice_a,
                from_holding=tasks_a["member-x1"]["holding_id"],
            )

        rows_a = self._delivery_rows(app_conn, tid, notice_a)
        send.record_dlr(
            app_conn,
            tenant_id=tid,
            provider_ref=rows_a[("member-x1", "sms")]["receipt_ref"],
            status="delivered",
            channel="sms",
        )
        r_wh = self._signed_email_webhook(
            rows_a[("member-x2", "email")]["receipt_ref"], "Delivery", signed=True
        )
        self.assertEqual(r_wh.status_code, 200, r_wh.text)

        r_c1 = self._as_operator(
            MORGAN,
            "POST",
            f"/api/console/escalations/{task_x1}/resolve",
            json_body={"reason": "Reached member-x1 via phone"},
        )
        self.assertEqual(r_c1.status_code, 200, r_c1.text)
        r_c2 = self._as_operator(
            OPS,
            "POST",
            f"/api/console/escalations/{task_x2}/resolve",
            json_body={"reason": "Reached member-x2 at desk"},
        )
        self.assertEqual(r_c2.status_code, 200, r_c2.text)
        self._run_beat(tid, app_conn)

        # Untouched control Notice U & member-u1 must be 100% byte-for-byte unchanged!
        self.assertEqual(
            self._q(
                app_conn,
                "SELECT state, expiry FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s",
                tid,
                notice_u,
            ),
            ctrl_notice_before,
        )
        self.assertEqual(
            self._q(
                app_conn,
                "SELECT delivery_id::text, recipient_ref, channel, state, receipt_ref, "
                "accepted_at, detail FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s ORDER BY delivery_id",
                tid,
                notice_u,
            ),
            ctrl_delivs_before,
        )
        self.assertEqual(
            self._q(
                app_conn,
                "SELECT task_id::text, member_ref, reason, high_need, resolved_at "
                "FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND notice_id = %s ORDER BY task_id",
                tid,
                notice_u,
            ),
            ctrl_tasks_before,
        )
        self.assertEqual(
            self._q(
                app_conn,
                "SELECT holding_id::text, holder_ref, basis, ack_deadline, ended_at, ended_reason "
                "FROM spine.last_inch_holders "
                "WHERE tenant_id = %s AND task_id = %s ORDER BY assigned_at",
                tid,
                tasks_u_before["member-u1"]["task_id"],
            ),
            ctrl_holdings_before,
        )
        self.assertEqual(
            self._as_operator(OPS, "GET", f"/api/console/cards/{card_u}/notices").json(),
            ctrl_api_before,
        )


if __name__ == "__main__":
    unittest.main()
