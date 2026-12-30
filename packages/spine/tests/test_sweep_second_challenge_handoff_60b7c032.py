"""Live baseline investigation witness: second-challenge handoff on main@60b7c032.

Follows an ordinary no-notice challenge (`appeal_2`) arriving after an earlier
answer (`appeal_1`) on the same report, from the member receipt page through
operator take-over and answer and back to the member, on:
  - real PostgreSQL 18 (`SPINE_TEST_WORKER=5871`, non-superuser `spine_app`
    with `FORCE RLS`, real migrations, real `worker.beat` with local synthetic
    RFC-3161 TSA),
  - real loopback FastAPI (`packages/spine/api/app.py`) serving a temp-built
    Vite SPA (using read-only `/tmp/ux-review-ws/repo/web/node_modules`, never
    touching worktree `web/dist` or any tracked file),
  - live headless Chrome 159 via raw stdlib RFC-6455 CDP with hardened PGID
    teardown (`start_new_session=True`, `os.killpg` SIGTERM -> SIGKILL,
    `shutil.rmtree(..., ignore_errors=True)`).

Covers five live baseline witnesses:
  1. `test_1_reopened_branch_handoff_and_member_return`:
     Reopened (`reopened_for_correction`) branch BEFORE, DURING (after
     take-over, before answer), and AFTER handoff across Member (original tab
     + fresh zero-storage Chrome context), `case-morgan` (including stale open
     tab refusal + live auto-reload), `audit-patel`, `ops-lead`, and
     `dean-rivera`.
  2. `test_2_closed_not_campus_branch_reopen_screen_gap`:
     Un-reopened (`closed_not_campus` after `handling_stands`) branch:
     member `DRAFTS["not_campus"]` suppression (`st.folds`), `handling_was_wrong`
     caveat + live 409 (`HANDLING_STILL_CLOSED`), absence of `Open card` link
     on ordinary appeal row and absence from `Storm`, manual `/console?card=`
     inspection (`CaseRoom` 404, `CardNoticeActions` 404, `Holds`, `LateDisposition`,
     `CardWorkActions`, `Ledger` — zero `Reopen` control anywhere in DOM),
     API-only `POST /api/console/cards/{id}/reopen`, return to `Open appeals`
     confirming post-open reopen does not make `audit-patel` contested, live
     answer, and Member receipt transition (`Contest 1` vs `Contest 2` + body).
  3. `test_3_unheld_second_challenge_takeover_and_member_visibility`:
     All 3 initial operational seats contested before Contest 2 -> `appeal_2`
     opens UNHELD (`state='opened', routed_to=None`), Member receipt shows
     exact `appeal.UNHELD` wording, fixture/directory activation of 4th seat
     `audit-patel`, live 900ms hold-to-sign take-over, visible Member transition
     `UNHELD -> HELD`, and live answer -> Member `Answered: ...`.
  4. `test_4_no_notice_operator_decision_visibility_before_and_after_fold`:
     Full console visibility audit as `audit-patel` BEFORE and AFTER real
     `worker.beat` fold (`Open appeals`, `Storm` showing `reopened_for_correction`
     vs hiding `closed_not_campus`, `/console?card=` `CaseRoom`,
     `CardNoticeActions`, `Holds` `reopen_not_sealed` -> clear,
     `LateDisposition`, `CardWorkActions`, `Ledger` 404 -> folded entries with
     all payload values stripped, and absence of in-page `Refresh` button on
     `Open appeals` in populated and calm states).
  5. `test_5_authority_shield_isolation_and_person_b_control`:
     `shield-officer` view & 403 refusals (`code='shield_seat'`), contested seat
     403 and unauthenticated 401 refusals with zero DB mutation, and untouched
     Person B ordinary report & receipt isolation across every step.

Fictional local fixtures ONLY (`@example.edu`, `+12015550151`..`+12015550159`).
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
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

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import httpx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import appeal, worker  # noqa: E402
from packages.spine.api import app as app_mod  # noqa: E402
from packages.spine.api import console_api, receipt_door  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

# ── Fictional local fixtures (strictly reserved test addresses/numbers) ─────
PW = "meridian-sandbox"
APP_PW = "spine-app-second-challenge-local"
SESSION_SECRET = "baseline-second-challenge-session-secret-60b7c032"

DEAN = "dean-rivera"
OPS = "ops-lead"
MORGAN = "case-morgan"
PATEL = "audit-patel"
SHIELD = "shield-officer"

DISPLAY_NAMES = {
    DEAN: "Dean Rivera (fictional)",
    OPS: "Ops Lead (fictional)",
    MORGAN: "Case Morgan (fictional)",
    PATEL: "Audit Patel (fictional)",
    SHIELD: "Shield Officer (fictional)",
}

EP_PRIMARY = "+12015550151"
EP_BACKUP = "+12015550152"

DOMAIN_NOW = datetime(2026, 12, 30, 18, 0, tzinfo=timezone.utc)
WINDOW_BUSINESS = lambda _now: "business_hours"  # noqa: E731
HTTP_TIMEOUT = 25.0

SHARED_NODE_MODULES = pathlib.Path("/tmp/ux-review-ws/repo/web/node_modules")
CHROME_CANDIDATES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
)

# ── Verbatim expected member & operator strings from 60b7c032 ───────────────
MARK = receipt_door.NOT_SEATED
HELD = appeal.HELD
UNHELD = appeal.UNHELD
ANSWER_WRONG = (
    "Answered: the way your report was handled was wrong. "
    "The person who checked what you said found that your report had been "
    "handled wrongly."
)
ANSWER_RIGHT = (
    "Answered: the way your report was handled was right. "
    "The person who checked what you said found that your report had been "
    "handled correctly."
)
SEATED_NOT_CAMPUS = receipt_door.SEATED["not_campus"]
DRAFT_NOT_CAMPUS = receipt_door.DRAFTS["not_campus"]
DRAFT_REOPENED = receipt_door.DRAFTS["reopened"]
NO_NEED = receipt_door.NO_NEED_TO_REPORT_AGAIN
D12 = receipt_door.ANYONE_WITH_THE_LINK
CONTEST_LIST = receipt_door.CONTEST_LIST
CONTEST_BUTTON = receipt_door.CONTEST_BUTTON

CAVEAT_HANDLING_WAS_WRONG = (
    "Recording that handling was wrong requires the report to be reopened "
    "for correction first from the card."
)
FLAT_MISS_NOTICE = console_api._FLAT_MISS_NOTICE
FLAT_MISS_LEDGER = console_api._FLAT_MISS
EXPECTED_OUTCOME_OPTIONS = [
    ["", "Choose an outcome"],
    ["covered", "Covered (notice reached them)"],
    ["should_have_been", "Should have been covered"],
    ["correctly_not_covered", "Correctly not covered"],
    ["record_expired", "Record expired"],
    ["handling_stands", "Report handling was right"],
    ["handling_was_wrong", "Report handling was wrong"],
]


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

    build_root = pathlib.Path(tempfile.mkdtemp(prefix="sc-handoff-vite-work-"))
    out_dir = pathlib.Path(tempfile.mkdtemp(prefix="sc-handoff-vite-dist-"))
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
        self.profile_dir = pathlib.Path(tempfile.mkdtemp(prefix="sc-handoff-chrome-"))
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
            if "/api/" in url or "/r/" in url:
                self.network_responses.append({
                    "method": req_info.get("method", ""),
                    "url": url,
                    "status": int(resp.get("status", 0)),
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

    def wait_event(self, method: str, timeout: float = 15.0) -> dict:
        assert self._ws is not None
        for idx, ev in enumerate(self._events):
            if ev.get("method") == method:
                return self._events.pop(idx)
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"Timed out waiting for CDP event {method}")
            raw = self._ws.recv_text(timeout=remaining)
            msg = json.loads(raw)
            self._record_event(msg)
            if msg.get("method") == method:
                self._events.pop()
                return msg

    def drain_events(self, duration_s: float = 0.15) -> None:
        assert self._ws is not None
        deadline = time.monotonic() + duration_s
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return
            try:
                raw = self._ws.recv_text(timeout=min(remaining, 0.05))
                msg = json.loads(raw)
                if "method" in msg:
                    self._record_event(msg)
            except (TimeoutError, socket.timeout):
                return

    def clear_network_log(self) -> None:
        self.network_responses.clear()

    def clear_events(self) -> None:
        self._events.clear()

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

    def navigate_html(self, path_or_url: str) -> None:
        url = (
            path_or_url
            if path_or_url.startswith("http")
            else f"{self.base_url}{path_or_url}"
        )
        self.clear_events()
        self.send("Page.navigate", {"url": url})
        self.wait_event("Page.loadEventFired", timeout=15.0)

    def reload_html(self) -> None:
        self.clear_events()
        self.send("Page.reload", {"ignoreCache": True})
        self.wait_event("Page.loadEventFired", timeout=15.0)

    def navigate_console(self, path_or_url: str) -> None:
        url = (
            path_or_url
            if path_or_url.startswith("http")
            else f"{self.base_url}{path_or_url}"
        )
        self.send("Page.navigate", {"url": url})
        self.wait_for("document.readyState === 'complete'", desc=f"load {url}")
        self.wait_for("Boolean(document.querySelector('main.console'))", desc="console shell")

    def reload_console(self) -> None:
        self.eval_js("window.__scReloadMarker = 'before'")
        self.send("Page.reload", {"ignoreCache": True})
        self.wait_for(
            "window.__scReloadMarker === undefined && document.readyState === 'complete'",
            desc="console reload complete",
        )
        self.wait_for("Boolean(document.querySelector('main.console'))", desc="console shell post-reload")

    def click_element(self, js_get_el: str, desc: str = "", *, scroll: bool = True) -> dict:
        scroll_stmt = (
            "el.scrollIntoView({ block: 'center', inline: 'center' });"
            if scroll
            else ""
        )
        rect = self.eval_js(
            f"""(() => {{
                const el = ({js_get_el});
                if (!el) return null;
                {scroll_stmt}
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

    def hold_element_900ms(
        self, js_get_el: str, desc: str = "", *, hold_s: float = 1.05
    ) -> dict:
        """Perform a real >=900ms pointer press-and-hold on a `.signhold` button,
        confirming `.holding` activates during the hold before releasing."""
        rect = self.eval_js(
            f"""(() => {{
                const el = ({js_get_el});
                if (!el) return null;
                el.scrollIntoView({{ block: 'center', inline: 'center' }});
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
        """Change a controlled React `<select>` value cleanly."""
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
            'Boolean(document.querySelector(\'section[aria-label="Open appeals"]\'))',
            desc="Open appeals panel mounted",
        )

    def snapshot_receipt_dom(self) -> dict:
        return self.eval_js(
            """(() => {
                const form = document.querySelector('form');
                const ta = form ? form.querySelector('textarea#why') : null;
                const btn = form ? form.querySelector('button[type="submit"]') : null;
                const listItems = Array.from(
                    document.querySelectorAll('ul[aria-labelledby="contests"] li')
                ).map(li => li.innerText.trim());
                return {
                    url: window.location.href,
                    title: document.title,
                    bodyText: document.body ? document.body.innerText : '',
                    html: document.documentElement ? document.documentElement.outerHTML : '',
                    hasForm: Boolean(form),
                    hasTextareaWhy: Boolean(ta),
                    submitButtonText: btn ? btn.innerText.trim() : null,
                    contestListItems: listItems,
                    cookie: document.cookie,
                    localStorageLen: window.localStorage ? window.localStorage.length : -1,
                    sessionStorageLen: window.sessionStorage ? window.sessionStorage.length : -1
                };
            })()"""
        )

    def expand_details(self, details_js: str, desc: str = "") -> None:
        """Wait for surrounding console sections to settle, then click `<summary>`
        to expand `<details>` and assert `details.open === true`."""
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

    def submit_receipt_contest(self, words: str) -> dict:
        self.clear_events()
        self.clear_network_log()
        self.type_into("document.querySelector('form textarea#why')", words, desc="#why")
        self.click_element(
            "document.querySelector('form button[type=\"submit\"]')",
            desc="Say this is wrong",
        )
        self.wait_event("Page.loadEventFired", timeout=15.0)
        self.drain_events(0.1)
        return self.snapshot_receipt_dom()

    def snapshot_appeals_section(self) -> dict:
        return self.eval_js(
            """(() => {
                const sec = document.querySelector('section[aria-label="Open appeals"]');
                if (!sec) return null;
                const statusEl = sec.querySelector('p[role="status"][aria-live="polite"]');
                const calmEl = sec.querySelector('p.esccalm');
                const headingEl = sec.querySelector('.escwhat');
                const refreshBtns = Array.from(sec.querySelectorAll('button'))
                    .filter(b => /refresh/i.test((b.textContent || '').trim()))
                    .map(b => (b.textContent || '').trim());
                const links = Array.from(sec.querySelectorAll('a'))
                    .map(a => ({ text: (a.textContent || '').trim(), href: a.getAttribute('href') }));
                const rows = Array.from(sec.querySelectorAll('article.esc')).map(art => {
                    const who = art.querySelector('.escwho');
                    const kick = art.querySelector('.esckick');
                    const meta = art.querySelector('.escmeta');
                    const why = art.querySelector('.escwhy');
                    const unsigned = art.querySelector('p.unsigned');
                    const refused = art.querySelector('p.refused');
                    const select = art.querySelector('select');
                    const options = select
                        ? Array.from(select.options).map(o => [o.value, o.textContent.trim()])
                        : [];
                    const holdButtons = Array.from(art.querySelectorAll('button.signhold'))
                        .map(b => (b.childNodes[0] ? b.childNodes[0].textContent : b.textContent).trim());
                    const rowLinks = Array.from(art.querySelectorAll('a'))
                        .map(a => ({ text: (a.textContent || '').trim(), href: a.getAttribute('href') }));
                    const inputs = art.querySelectorAll('input, select, textarea, button').length;
                    const caveats = Array.from(art.querySelectorAll('p.escmeta[id^="appeal-caveat-"]'))
                        .map(p => (p.textContent || '').trim());
                    return {
                        appealId: who ? who.textContent.trim() : '',
                        kicker: kick ? kick.textContent.trim() : '',
                        meta: meta ? meta.textContent.trim() : '',
                        words: why ? why.textContent.trim() : '',
                        unsignedMessage: unsigned ? unsigned.textContent.trim() : null,
                        refusedMessage: refused ? refused.textContent.trim() : null,
                        selectOptions: options,
                        holdButtons,
                        rowLinks,
                        controlCount: inputs,
                        caveats,
                        fullText: (art.innerText || '').trim(),
                    };
                });
                return {
                    statusText: statusEl ? statusEl.textContent.trim() : '',
                    calmText: calmEl ? calmEl.textContent.trim() : null,
                    headingText: headingEl ? headingEl.textContent.trim() : null,
                    refreshButtons: refreshBtns,
                    links,
                    rows,
                    fullText: (sec.innerText || '').trim(),
                };
            })()"""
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


class SecondChallengeHandoffBaselineTest(unittest.TestCase):
    """Live baseline evidence for second-challenge handoff on main@60b7c032."""

    @classmethod
    def setUpClass(cls) -> None:
        # 1. Start live PG18 on SPINE_TEST_WORKER=5871 with real migrations.
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute(f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PW}'")
        cls.addClassCleanup(cls._revoke_app_login)

        cls.app_dsn = (
            f"postgresql://spine_app:{APP_PW}@127.0.0.1:{db_util.PORT}/postgres"
        )

        # 2. Local synthetic RFC-3161 TSA for real worker.beat anchoring.
        cls.tsa_dir = pathlib.Path(tempfile.mkdtemp(prefix="sc-handoff-tsa-"))
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(str(cls.tsa_dir), name="Second Challenge Synthetic TSA")
        cls.tsa_sign = staticmethod(local_tsa_signer(str(cls.tsa_dir)))
        cls.tsa_ca_pem = (cls.tsa_dir / "ca.crt").read_bytes()

        # 3. Build Vite SPA strictly into temp dirs and mount on real FastAPI app.
        cls.vite_work_dir, cls.vite_dist_dir = _build_spa_into_tempdir()
        cls.addClassCleanup(shutil.rmtree, cls.vite_work_dir, True)
        cls.addClassCleanup(shutil.rmtree, cls.vite_dist_dir, True)

        cls._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": cls.app_dsn,
                "SPINE_TENANT_ID": db_util.TENANT,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        cls._env.start()
        cls.addClassCleanup(cls._env.stop)

        cls._prior_routes = list(app_mod.app.router.routes)
        app_mod.mount_console(app_mod.app, cls.vite_dist_dir)
        cls.addClassCleanup(cls._restore_routes)

        port = _free_loopback_port()
        cls.server = _LoopbackServer(app_mod.app, port)
        cls.server.start()
        cls.addClassCleanup(cls.server.stop)
        cls.base_url = cls.server.base_url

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

    # ── DB, fixture, API & browser helpers ──────────────────────────────────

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

    def _add_operator(self, tenant_id: str, handle: str, role: str) -> None:
        """Fixture/directory step: seed an active operator seat and role."""
        with self.admin.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
                (tenant_id, handle, DISPLAY_NAMES[handle], PW),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, "
                "granted_by) VALUES (%s, %s, %s, NULL, 'fixture:second-challenge')",
                (tenant_id, handle, role),
            )

    def _seed_campus(self, tag: str, *, include_patel: bool = True) -> str:
        """Seed a fresh synthetic fictional campus.

        Routing order under `appeal._route`:
          1. primary on-call (`dean-rivera`) -> contested after not-campus close
          2. backup on-call (`ops-lead`) -> holds `appeal_1`; contested after answering
          3. campus-wide `on_call` (`case-morgan`, rank=0) -> holds `appeal_2`
          4. campus-wide `approver` (`audit-patel`, rank=1) -> eligible taking-over seat
          5. shield seat (`shield-officer`) -> excluded from non-elevated appeals
        """
        tid = str(uuid.uuid4())
        slug = f"fictional-sc-{tag}-{tid[:8]}"
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true)",
                (tid, slug, f"Fictional Campus {tag}"),
            )
        seats = [
            (DEAN, "approver"),
            (OPS, "on_call"),
            (MORGAN, "on_call"),
            (SHIELD, "shield_officer"),
        ]
        if include_patel:
            seats.append((PATEL, "approver"))
        for handle, role in seats:
            self._add_operator(tid, handle, role)
        os.environ["SPINE_TENANT_ID"] = tid
        r = self._as_operator(
            DEAN,
            "PUT",
            "/api/console/oncall/roster",
            json={
                "primary_ref": DEAN,
                "primary_endpoint": EP_PRIMARY,
                "backup_ref": OPS,
                "backup_endpoint": EP_BACKUP,
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        return tid

    def _new_chrome(self) -> ChromeCdpSession:
        ch = ChromeCdpSession(self.base_url)
        self.addCleanup(ch.close)
        return ch

    def _http(self) -> httpx.Client:
        c = httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT)
        self.addCleanup(c.close)
        return c

    def _as_operator(
        self, handle: str, method: str, path: str, *, json_body: dict | None = None,
        json: dict | None = None,
    ) -> httpx.Response:
        body = json if json is not None else json_body
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            lr = c.post(
                "/api/console/session/login", json={"handle": handle, "password": PW}
            )
            self.assertEqual(lr.status_code, 200, lr.text)
            return c.request(method, path, json=body)

    def _file_report(self, email: str, text: str) -> dict:
        self.assertFalse(tripwire_hit(text), f"fixture text hit tripwire: {text!r}")
        with httpx.Client(base_url=self.base_url, timeout=HTTP_TIMEOUT) as c:
            r = c.post("/api/reports", json={"reporter_ref": email, "content_text": text})
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        self.assertEqual(data["disposition"], "admitted", data)
        self.assertIsNotNone(data["receipt"])
        return data

    def _close_not_campus(self, handle: str, card_id: str, reason: str) -> dict:
        r = self._as_operator(
            handle,
            "POST",
            f"/api/console/cards/{card_id}/not-campus",
            json={"reason": reason},
        )
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _reopen_card(self, handle: str, card_id: str, reason: str) -> dict:
        r = self._as_operator(
            handle,
            "POST",
            f"/api/console/cards/{card_id}/reopen",
            json={"reason": reason},
        )
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _answer_appeal_api(
        self, handle: str, appeal_id: str, outcome: str, reason: str
    ) -> httpx.Response:
        return self._as_operator(
            handle,
            "POST",
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": outcome, "reason": reason},
        )

    def _take_over_api(
        self, handle: str, appeal_id: str, reason: str
    ) -> httpx.Response:
        return self._as_operator(
            handle,
            "POST",
            f"/api/console/appeals/{appeal_id}/take-over",
            json={"reason": reason},
        )

    def _appeals_api(self, handle: str) -> list[dict]:
        r = self._as_operator(handle, "GET", "/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()["appeals"]

    def _q(self, conn: psycopg.Connection, sql: str, *params) -> list[tuple]:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _card_appeals(
        self, conn: psycopg.Connection, tenant_id: str, card_id: str
    ) -> list[dict]:
        rows = self._q(
            conn,
            "SELECT appeal_id::text, state, routed_to, answer_class, answered_by, "
            "concerns, created_at FROM spine.appeals "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at, appeal_id",
            tenant_id,
            card_id,
        )
        return [
            {
                "appeal_id": r[0],
                "state": r[1],
                "routed_to": r[2],
                "answer_class": r[3],
                "answered_by": r[4],
                "concerns": r[5],
                "created_at": r[6],
            }
            for r in rows
        ]

    def _run_beat(self, conn: psycopg.Connection, tenant_id: str) -> dict:
        out = worker.beat(
            conn,
            tenant_id=tenant_id,
            sign=self.tsa_sign,
            window_at=WINDOW_BUSINESS,
            now=DOMAIN_NOW,
            trusted_ca_pem=self.tsa_ca_pem,
        )
        self.assertEqual(out["errors"], {}, f"worker.beat errors: {out}")
        return out

    # ── Test 1: Reopened branch — BEFORE / DURING / AFTER + Member return ──

    def test_1_reopened_branch_handoff_and_member_return(self) -> None:
        tid = self._seed_campus("t1-reopened", include_patel=True)
        conn = self._app_conn(tid)

        # Fixture setup (prior #1056 end state): Member files -> dean-rivera closes
        # not-campus -> Member files Contest 1 -> ops-lead reopens & answers wrong.
        close_reason = "Fictional close reason T1: sidewalk outside parcel boundary."
        reopen_reason = "Fictional reopen reason T1: parcel map shows campus walkway."
        a1_words = "Contest 1 ordinary fact: walkway lights carry campus asset plates."
        a1_reason = "Fictional answer 1 reason T1: confirmed campus asset ownership."
        a2_words = "Contest 2 ordinary fact: work log still shows zero follow-up entry."
        takeover_reason = "Fictional takeover reason T1: Audit Patel taking second challenge."
        a2_bad_reason = "Fictional disallowed stands reason T1: testing 409 guard."
        a2_good_reason = "Fictional answer 2 reason T1: confirmed handling remained incomplete."

        rep = self._file_report(
            "member.a.1@example.edu",
            "Ordinary non-emergency report T1: north walkway light post out.",
        )
        card_id, report_id, receipt = rep["card_id"], rep["report_id"], rep["receipt"]
        self._close_not_campus(DEAN, card_id, close_reason)

        # Submit Contest 1 via receipt endpoint (ordinary non-emergency).
        with self._http() as client:
            r_c1 = client.post(
                f"/r/{receipt}",
                data={"why": a1_words},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        self.assertEqual(r_c1.status_code, 200)
        appeals_after_c1 = self._card_appeals(conn, tid, card_id)
        self.assertEqual(len(appeals_after_c1), 1)
        appeal_1 = appeals_after_c1[0]["appeal_id"]
        self.assertEqual(appeals_after_c1[0]["routed_to"], OPS)

        self._reopen_card(OPS, card_id, reopen_reason)
        r_ans1 = self._answer_appeal_api(OPS, appeal_1, "handling_was_wrong", a1_reason)
        self.assertEqual(r_ans1.status_code, 200, r_ans1.text)

        # Live Chrome 159: Member opens receipt page and submits Contest 2 (`appeal_2`).
        ch_member = self._new_chrome()
        ch_member.navigate_html(f"/r/{receipt}")
        dom_before_c2 = ch_member.submit_receipt_contest(a2_words)
        # Prove `POST /r/{receipt}` answers HTTP 200 HTML directly (no 303 PRG redirect).
        post_r = [
            n
            for n in ch_member.network_responses
            if n["method"] == "POST" and f"/r/{receipt}" in n["url"]
        ]
        self.assertEqual(len(post_r), 1)
        self.assertEqual(post_r[0]["status"], 200)

        appeals_after_c2 = self._card_appeals(conn, tid, card_id)
        self.assertEqual(len(appeals_after_c2), 2)
        appeal_2_row = appeals_after_c2[1]
        appeal_2 = appeal_2_row["appeal_id"]
        self.assertEqual(appeal_2_row["state"], "routed")
        self.assertEqual(appeal_2_row["routed_to"], MORGAN)

        clock_before = self._q(
            conn,
            "SELECT started_at, escalated_at, clock_minutes, clock_version "
            "FROM spine.appeal_clocks WHERE tenant_id = %s AND appeal_id = %s",
            tid,
            appeal_2,
        )
        self.assertEqual(len(clock_before), 1)
        self.assertIsNone(clock_before[0][1])
        self.assertIsNone(clock_before[0][2])
        self.assertIsNone(clock_before[0][3])

        # ── BEFORE HANDOFF ──────────────────────────────────────────────────
        # 1. Member on receipt page
        expected_c1_li = f"Contest 1: {HELD} {ANSWER_WRONG} {MARK}"
        expected_c2_held_li = f"Contest 2: {HELD} {MARK}"
        self.assertEqual(
            dom_before_c2["contestListItems"],
            [expected_c1_li, expected_c2_held_li],
        )
        self.assertIn(CONTEST_LIST, dom_before_c2["bodyText"])
        self.assertIn(DRAFT_REOPENED, dom_before_c2["bodyText"])
        self.assertIn(NO_NEED, dom_before_c2["bodyText"])
        self.assertIn(D12, dom_before_c2["bodyText"])
        self.assertTrue(dom_before_c2["hasForm"])
        self.assertTrue(dom_before_c2["hasTextareaWhy"])
        self.assertEqual(dom_before_c2["submitButtonText"], CONTEST_BUTTON)
        html_before_handoff = dom_before_c2["html"]

        # 2. Initial holder `case-morgan` (kept open for stale-tab test!)
        ch_morgan = self._new_chrome()
        ch_morgan.sign_in(MORGAN, PW, DISPLAY_NAMES[MORGAN])
        ch_morgan.wait_for(
            f"(document.querySelector('section[aria-label=\"Open appeals\"]')?.innerText || '').includes({json.dumps(appeal_2)})",
            desc="case-morgan sees appeal_2",
        )
        morgan_before_dom = ch_morgan.snapshot_appeals_section()
        self.assertEqual(morgan_before_dom["headingText"], "1 open appeal")
        self.assertEqual(len(morgan_before_dom["rows"]), 1)
        m_row = morgan_before_dom["rows"][0]
        self.assertEqual(m_row["appealId"], appeal_2)
        self.assertEqual(m_row["kicker"], "open appeal · held by you")
        self.assertIn(f"held by {MORGAN}", m_row["meta"])
        self.assertEqual(m_row["words"], a2_words)
        self.assertEqual(m_row["selectOptions"], EXPECTED_OUTCOME_OPTIONS)
        self.assertEqual(m_row["holdButtons"], ["Hold to record this answer"])
        self.assertEqual(m_row["rowLinks"], [])
        self.assertNotIn(appeal_1, morgan_before_dom["fullText"])
        self.assertNotIn(a1_words, morgan_before_dom["fullText"])
        self.assertEqual(morgan_before_dom["links"], [])

        morgan_before_api = self._appeals_api(MORGAN)
        self.assertEqual(len(morgan_before_api), 1)
        self.assertEqual(morgan_before_api[0]["appeal_id"], appeal_2)
        self.assertEqual(
            morgan_before_api[0]["this_seat"],
            {"may_answer": True, "may_take_over": False, "code": None, "message": None},
        )

        # 3. Taking-over eligible operator `audit-patel`
        ch_patel = self._new_chrome()
        ch_patel.sign_in(PATEL, PW, DISPLAY_NAMES[PATEL])
        ch_patel.wait_for(
            f"(document.querySelector('section[aria-label=\"Open appeals\"]')?.innerText || '').includes({json.dumps(appeal_2)})",
            desc="audit-patel sees appeal_2",
        )
        patel_before_dom = ch_patel.snapshot_appeals_section()
        self.assertEqual(len(patel_before_dom["rows"]), 1)
        p_row = patel_before_dom["rows"][0]
        self.assertEqual(p_row["appealId"], appeal_2)
        self.assertEqual(p_row["kicker"], "open appeal · held by another seat")
        self.assertIn(f"held by {MORGAN}", p_row["meta"])
        self.assertEqual(p_row["words"], a2_words)
        self.assertEqual(p_row["holdButtons"], ["Hold to take over this appeal"])
        self.assertEqual(p_row["selectOptions"], [])
        self.assertEqual(p_row["rowLinks"], [])
        self.assertNotIn(appeal_1, patel_before_dom["fullText"])

        patel_before_api = self._appeals_api(PATEL)
        self.assertEqual(len(patel_before_api), 1)
        self.assertEqual(
            patel_before_api[0]["this_seat"],
            {
                "may_answer": False,
                "may_take_over": True,
                "code": "not_yours",
                "message": appeal.NOT_YOURS,
            },
        )

        # 4. Contested prior answerer `ops-lead` and original decider `dean-rivera`
        for seat in (OPS, DEAN):
            seat_api = self._appeals_api(seat)
            self.assertEqual(len(seat_api), 1)
            self.assertEqual(
                seat_api[0]["this_seat"],
                {
                    "may_answer": False,
                    "may_take_over": False,
                    "code": "contested",
                    "message": appeal.CONTESTED,
                },
            )
            ch_seat = self._new_chrome()
            ch_seat.sign_in(seat, PW, DISPLAY_NAMES[seat])
            ch_seat.wait_for(
                f"(document.querySelector('section[aria-label=\"Open appeals\"]')?.innerText || '').includes({json.dumps(appeal_2)})",
                desc=f"{seat} sees appeal_2",
            )
            s_dom = ch_seat.snapshot_appeals_section()
            self.assertEqual(len(s_dom["rows"]), 1)
            s_row = s_dom["rows"][0]
            self.assertEqual(s_row["kicker"], "open appeal · held by another seat")
            self.assertIn(f"held by {MORGAN}", s_row["meta"])
            self.assertEqual(s_row["unsignedMessage"], appeal.CONTESTED)
            self.assertEqual(s_row["holdButtons"], [])
            self.assertEqual(s_row["controlCount"], 0)
            ch_seat.close()

        # ── DURING HANDOFF (after take-over, before answer) ─────────────────
        ch_patel.type_into(
            f"document.getElementById('appeal-takeover-reason-{appeal_2}')",
            takeover_reason,
            desc="patel take-over reason",
        )
        takeover_btn_js = f"document.getElementById('appeal-takeover-act-{appeal_2}')"
        # Prove accessible Confirm step renders exact text, then cancel, then
        # execute real >=900ms hold-to-sign ceremony to commit take-over.
        ch_patel.click_element(takeover_btn_js, desc="short-click take-over to open confirm")
        confirm_to_js = f"document.getElementById('appeal-takeover-act-{appeal_2}-confirm')"
        ch_patel.wait_for(f"Boolean({confirm_to_js})", desc="confirm take-over step")
        confirm_to_text = ch_patel.eval_js(f"({confirm_to_js}).textContent.trim()")
        self.assertEqual(confirm_to_text, "Confirm: take over this appeal")
        ch_patel.click_element(
            f"document.getElementById('appeal-takeover-act-{appeal_2}').closest('.actrow').querySelector('.confirmstep button.quiet')",
            desc="cancel take-over confirm step",
        )
        ch_patel.wait_for(f"!Boolean({confirm_to_js})", desc="confirm step closed")
        time.sleep(0.55)

        ch_patel.clear_network_log()
        hold_to = ch_patel.hold_element_900ms(
            takeover_btn_js, desc="900ms hold take-over"
        )
        self.assertTrue(hold_to["saw_holding"])
        ch_patel.wait_for(
            f"Boolean(document.getElementById('appeal-answer-act-{appeal_2}'))",
            desc="patel flipped live to AnswerAct",
        )
        ch_patel.drain_events(0.2)
        takeover_posts = [
            n
            for n in ch_patel.network_responses
            if n["method"] == "POST" and f"/appeals/{appeal_2}/take-over" in n["url"]
        ]
        self.assertEqual(len(takeover_posts), 1)
        self.assertEqual(takeover_posts[0]["status"], 200)

        # Verify DB: appeal.routed{appeal_id, to, from, reason} staged & clock untouched.
        routed_rows = self._q(
            conn,
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'appeal.routed' "
            "AND payload->>'appeal_id' = %s ORDER BY staging_seq",
            tid,
            card_id,
            appeal_2,
        )
        self.assertEqual(len(routed_rows), 2)
        self.assertEqual(
            routed_rows[0][0]["_actor"],
            {"type": "system_job", "ref": "appeal.route"},
        )
        self.assertEqual(routed_rows[0][0]["to"], MORGAN)
        takeover_payload = routed_rows[1][0]
        self.assertEqual(takeover_payload["appeal_id"], appeal_2)
        self.assertEqual(takeover_payload["to"], PATEL)
        self.assertEqual(takeover_payload["from"], MORGAN)
        self.assertEqual(takeover_payload["reason"], takeover_reason)
        self.assertEqual(takeover_payload["_actor"], {"type": "human", "ref": PATEL})

        clock_during = self._q(
            conn,
            "SELECT started_at, escalated_at, clock_minutes, clock_version "
            "FROM spine.appeal_clocks WHERE tenant_id = %s AND appeal_id = %s",
            tid,
            appeal_2,
        )
        self.assertEqual(clock_during, clock_before)

        patel_during_dom = ch_patel.snapshot_appeals_section()
        self.assertEqual(patel_during_dom["statusText"], f"Took over appeal {appeal_2}.")
        self.assertEqual(patel_during_dom["rows"][0]["kicker"], "open appeal · held by you")
        self.assertIn(f"held by {PATEL}", patel_during_dom["rows"][0]["meta"])
        self.assertEqual(
            patel_during_dom["rows"][0]["holdButtons"],
            ["Hold to record this answer"],
        )

        # Stale already-open `case-morgan` Chrome tab attempts to answer -> 403 not_yours
        # -> refusal rendered + row auto-reloads to `held by audit-patel` with TakeOverAct.
        ch_morgan.select_option(
            f"document.getElementById('appeal-outcome-{appeal_2}')",
            "handling_was_wrong",
            desc="stale morgan outcome",
        )
        ch_morgan.type_into(
            f"document.getElementById('appeal-answer-reason-{appeal_2}')",
            "Stale tab answer attempt by case-morgan after handoff.",
            desc="stale morgan reason",
        )
        ch_morgan.clear_network_log()
        ch_morgan.short_click_and_confirm(
            f"document.getElementById('appeal-answer-act-{appeal_2}')",
            "Confirm: record this answer",
            desc="stale morgan answer submit",
        )
        ch_morgan.wait_for(
            f"Boolean(document.getElementById('appeal-takeover-act-{appeal_2}'))",
            desc="stale morgan auto-reloaded to TakeOverAct",
        )
        ch_morgan.drain_events(0.2)
        stale_posts = [
            n
            for n in ch_morgan.network_responses
            if n["method"] == "POST" and f"/appeals/{appeal_2}/answer" in n["url"]
        ]
        self.assertEqual(len(stale_posts), 1)
        self.assertEqual(stale_posts[0]["status"], 403)
        morgan_during_dom = ch_morgan.snapshot_appeals_section()
        self.assertEqual(morgan_during_dom["statusText"], appeal.NOT_YOURS)
        self.assertEqual(
            morgan_during_dom["rows"][0]["kicker"],
            "open appeal · held by another seat",
        )
        self.assertIn(f"held by {PATEL}", morgan_during_dom["rows"][0]["meta"])
        self.assertEqual(
            morgan_during_dom["rows"][0]["holdButtons"],
            ["Hold to take over this appeal"],
        )

        # Contested seats remain blocked 403 (`contested`) during handoff.
        for seat in (OPS, DEAN):
            r_to = self._take_over_api(seat, appeal_2, "Contested take-over attempt.")
            self.assertEqual(r_to.status_code, 403, r_to.text)
            self.assertEqual(r_to.json()["detail"]["code"], "contested")
            self.assertEqual(r_to.json()["detail"]["held_by"], PATEL)
            self.assertFalse(r_to.json()["detail"]["may_take_over"])
            r_an = self._answer_appeal_api(
                seat, appeal_2, "handling_was_wrong", "Contested answer attempt."
            )
            self.assertEqual(r_an.status_code, 403, r_an.text)
            self.assertEqual(r_an.json()["detail"]["code"], "contested")

        # Member receipt page during held-to-held handoff (clean GET on original tab):
        # ZERO visible change.
        ch_member.navigate_html(f"/r/{receipt}")
        dom_during = ch_member.snapshot_receipt_dom()
        self.assertEqual(dom_during["html"], html_before_handoff)
        self.assertEqual(
            dom_during["contestListItems"],
            [expected_c1_li, expected_c2_held_li],
        )

        # ── AFTER HANDOFF (disallowed 409 then allowed answer) ──────────────
        # 1. `audit-patel` tries `handling_stands` on `reopened_for_correction` -> 409 HANDLING_CORRECTED
        ch_patel.select_option(
            f"document.getElementById('appeal-outcome-{appeal_2}')",
            "handling_stands",
            desc="patel disallowed handling_stands",
        )
        ch_patel.type_into(
            f"document.getElementById('appeal-answer-reason-{appeal_2}')",
            a2_bad_reason,
            desc="patel disallowed reason",
        )
        ch_patel.clear_network_log()
        ch_patel.short_click_and_confirm(
            f"document.getElementById('appeal-answer-act-{appeal_2}')",
            "Confirm: record this answer",
            desc="patel handling_stands confirm",
        )
        ch_patel.wait_for(
            f"((document.querySelector('p.refused[data-refusal-appeal-id={json.dumps(appeal_2)}]') || {{}}).textContent || '').includes('reopened for correction')",
            desc="409 HANDLING_CORRECTED rendered",
        )
        ch_patel.drain_events(0.2)
        bad_ans_posts = [
            n
            for n in ch_patel.network_responses
            if n["method"] == "POST" and f"/appeals/{appeal_2}/answer" in n["url"]
        ]
        self.assertEqual(len(bad_ans_posts), 1)
        self.assertEqual(bad_ans_posts[0]["status"], 409)
        patel_409_dom = ch_patel.snapshot_appeals_section()
        self.assertEqual(
            patel_409_dom["rows"][0]["refusedMessage"],
            appeal.HANDLING_CORRECTED,
        )
        self.assertEqual(self._card_appeals(conn, tid, card_id)[1]["state"], "routed")
        staged_ans_a2 = self._q(
            conn,
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND literal = 'appeal.answered' "
            "AND payload->>'appeal_id' = %s",
            tid,
            appeal_2,
        )[0][0]
        self.assertEqual(staged_ans_a2, 0)

        # 2. `audit-patel` submits allowed `handling_was_wrong` via real 900ms hold.
        ch_patel.select_option(
            f"document.getElementById('appeal-outcome-{appeal_2}')",
            "handling_was_wrong",
            desc="patel allowed handling_was_wrong",
        )
        ch_patel.wait_for(
            f"Boolean(document.getElementById('appeal-caveat-{appeal_2}'))",
            desc="handling_was_wrong caveat shown",
        )
        caveat_txt = ch_patel.eval_js(
            f"document.getElementById('appeal-caveat-{appeal_2}').textContent.trim()"
        )
        self.assertEqual(caveat_txt, CAVEAT_HANDLING_WAS_WRONG)
        ch_patel.type_into(
            f"document.getElementById('appeal-answer-reason-{appeal_2}')",
            a2_good_reason,
            desc="patel allowed answer reason",
        )
        time.sleep(0.55)
        ch_patel.clear_network_log()
        hold_ans = ch_patel.hold_element_900ms(
            f"document.getElementById('appeal-answer-act-{appeal_2}')",
            desc="900ms hold answer",
        )
        self.assertTrue(hold_ans["saw_holding"])
        ch_patel.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Open appeals\"] p.esccalm'))",
            desc="Open appeals calm after answer",
        )
        ch_patel.drain_events(0.2)
        good_ans_posts = [
            n
            for n in ch_patel.network_responses
            if n["method"] == "POST" and f"/appeals/{appeal_2}/answer" in n["url"]
        ]
        self.assertEqual(len(good_ans_posts), 1)
        self.assertEqual(good_ans_posts[0]["status"], 200)

        patel_after_dom = ch_patel.snapshot_appeals_section()
        self.assertEqual(
            patel_after_dom["statusText"], f"Answer recorded for appeal {appeal_2}."
        )
        self.assertEqual(patel_after_dom["calmText"], "No open appeals.")
        self.assertEqual(patel_after_dom["rows"], [])

        # `appeal_2` vanished from `Open appeals` for ALL seats.
        for seat in (PATEL, MORGAN, OPS, DEAN, SHIELD):
            self.assertEqual(self._appeals_api(seat), [])
        ch_morgan.reload_console()
        ch_morgan.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Open appeals\"] p.esccalm'))",
            desc="morgan sees No open appeals after reload",
        )
        self.assertEqual(
            ch_morgan.snapshot_appeals_section()["calmText"], "No open appeals."
        )

        # Post-answer take-over & answer return 409 ANSWERED_ALREADY.
        r_late_to = self._take_over_api(MORGAN, appeal_2, "Late take-over after answer.")
        self.assertEqual(r_late_to.status_code, 409, r_late_to.text)
        self.assertEqual(r_late_to.json()["detail"], appeal.ANSWERED_ALREADY)
        r_late_ans = self._answer_appeal_api(
            PATEL, appeal_2, "handling_was_wrong", "Duplicate answer after answer."
        )
        self.assertEqual(r_late_ans.status_code, 409, r_late_ans.text)
        self.assertEqual(r_late_ans.json()["detail"], appeal.ANSWERED_ALREADY)

        # Member return: BOTH reloaded original Tab A AND fresh zero-storage Chrome context.
        ch_member.reload_html()
        dom_after_orig = ch_member.snapshot_receipt_dom()

        ch_fresh = self._new_chrome()
        ch_fresh.navigate_html(f"/r/{receipt}")
        dom_after_fresh = ch_fresh.snapshot_receipt_dom()

        self.assertEqual(dom_after_orig["html"], dom_after_fresh["html"])
        self.assertEqual(dom_after_fresh["cookie"], "")
        self.assertEqual(dom_after_fresh["localStorageLen"], 0)
        self.assertEqual(dom_after_fresh["sessionStorageLen"], 0)

        expected_c2_ans_li = f"Contest 2: {HELD} {ANSWER_WRONG} {MARK}"
        self.assertEqual(
            dom_after_fresh["contestListItems"],
            [expected_c1_li, expected_c2_ans_li],
        )
        self.assertIn(DRAFT_REOPENED, dom_after_fresh["bodyText"])
        self.assertIn(NO_NEED, dom_after_fresh["bodyText"])

        # Empirically prove what the member CANNOT tell from the receipt page:
        # no timestamps, no excerpt of her words, no seat handles/names, no typed
        # reasons, no handoff trace, no internal IDs.
        for absent in (
            a1_words,
            a2_words,
            close_reason,
            reopen_reason,
            a1_reason,
            takeover_reason,
            a2_good_reason,
            DEAN,
            OPS,
            MORGAN,
            PATEL,
            DISPLAY_NAMES[MORGAN],
            DISPLAY_NAMES[PATEL],
            appeal_1,
            appeal_2,
            card_id,
            report_id,
            "take-over",
            "taken over",
            "handed over",
            "2026-",
            "UTC",
        ):
            self.assertNotIn(absent, dom_after_fresh["html"])

    # ── Test 2: Closed not-campus branch + reopen screen gap ────────────────

    def test_2_closed_not_campus_branch_reopen_screen_gap(self) -> None:
        tid = self._seed_campus("t2-closed-nc", include_patel=True)
        conn = self._app_conn(tid)

        rep = self._file_report(
            "member.a.2@example.edu",
            "Ordinary non-emergency report T2: east gate bench loose bolts.",
        )
        card_id, receipt = rep["card_id"], rep["receipt"]
        self._close_not_campus(
            DEAN, card_id, "Fictional close T2: municipal park bench outside campus."
        )

        # Contest 1 -> ops-lead answers handling_stands WITHOUT reopening.
        with self._http() as client:
            r_c1 = client.post(
                f"/r/{receipt}",
                data={"why": "Contest 1 T2: bench sits beside campus path sign."},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        self.assertEqual(r_c1.status_code, 200)
        appeal_1 = self._card_appeals(conn, tid, card_id)[0]["appeal_id"]
        r_ans1 = self._answer_appeal_api(
            OPS,
            appeal_1,
            "handling_stands",
            "Fictional answer 1 T2: confirmed municipal parcel.",
        )
        self.assertEqual(r_ans1.status_code, 200, r_ans1.text)
        base_after_a1 = self._q(
            conn,
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_id,
        )[0][0]
        self.assertEqual(base_after_a1, "closed_not_campus")

        # Member submits Contest 2 via Chrome -> routed to `case-morgan`.
        ch_member = self._new_chrome()
        ch_member.navigate_html(f"/r/{receipt}")
        dom_c2_open = ch_member.submit_receipt_contest(
            "Contest 2 T2: city map confirms east gate strip belongs to campus."
        )
        appeals_now = self._card_appeals(conn, tid, card_id)
        self.assertEqual(len(appeals_now), 2)
        appeal_2 = appeals_now[1]["appeal_id"]
        self.assertEqual(appeals_now[1]["routed_to"], MORGAN)

        # Member receipt BEFORE answer: suppresses DRAFTS["not_campus"] (st.folds),
        # while keeping SEATED["not_campus"].
        self.assertEqual(
            dom_c2_open["contestListItems"],
            [
                f"Contest 1: {HELD} {ANSWER_RIGHT} {MARK}",
                f"Contest 2: {HELD} {MARK}",
            ],
        )
        self.assertIn(SEATED_NOT_CAMPUS, dom_c2_open["bodyText"])
        self.assertNotIn(DRAFT_NOT_CAMPUS, dom_c2_open["bodyText"])

        # `audit-patel` signs into Chrome: verify NO `Open card` link on ordinary
        # appeal row AND card absent from `Storm` (`closed_not_campus` excluded).
        ch_patel = self._new_chrome()
        ch_patel.sign_in(PATEL, PW, DISPLAY_NAMES[PATEL])
        ch_patel.wait_for(
            f"(document.querySelector('section[aria-label=\"Open appeals\"]')?.innerText || '').includes({json.dumps(appeal_2)})",
            desc="patel sees appeal_2 in T2",
        )
        ch_patel.wait_for(
            "Boolean(document.querySelector('section.storm'))",
            desc="Storm mounted in T2",
        )
        patel_appeals_dom = ch_patel.snapshot_appeals_section()
        self.assertEqual(patel_appeals_dom["rows"][0]["rowLinks"], [])
        self.assertEqual(patel_appeals_dom["links"], [])
        storm_text = ch_patel.eval_js("document.querySelector('section.storm').innerText.trim()")
        self.assertEqual(storm_text, "no cards waiting")
        self.assertNotIn(card_id, storm_text)

        # `audit-patel` takes over `appeal_2` via Confirm ceremony.
        ch_patel.type_into(
            f"document.getElementById('appeal-takeover-reason-{appeal_2}')",
            "Fictional takeover T2: reviewing updated parcel boundary map.",
            desc="T2 takeover reason",
        )
        ch_patel.short_click_and_confirm(
            f"document.getElementById('appeal-takeover-act-{appeal_2}')",
            "Confirm: take over this appeal",
            desc="T2 takeover confirm",
        )
        ch_patel.wait_for(
            f"Boolean(document.getElementById('appeal-answer-act-{appeal_2}'))",
            desc="T2 patel holds appeal_2",
        )

        # Select `handling_was_wrong` -> caveat + live 409 HANDLING_STILL_CLOSED.
        ch_patel.select_option(
            f"document.getElementById('appeal-outcome-{appeal_2}')",
            "handling_was_wrong",
            desc="T2 select handling_was_wrong",
        )
        ch_patel.wait_for(
            f"Boolean(document.getElementById('appeal-caveat-{appeal_2}'))",
            desc="T2 caveat visible",
        )
        self.assertEqual(
            ch_patel.eval_js(
                f"document.getElementById('appeal-caveat-{appeal_2}').textContent.trim()"
            ),
            CAVEAT_HANDLING_WAS_WRONG,
        )
        ch_patel.type_into(
            f"document.getElementById('appeal-answer-reason-{appeal_2}')",
            "Fictional T2 handling_was_wrong attempt while still closed.",
            desc="T2 answer reason before reopen",
        )
        ch_patel.clear_network_log()
        ch_patel.short_click_and_confirm(
            f"document.getElementById('appeal-answer-act-{appeal_2}')",
            "Confirm: record this answer",
            desc="T2 submit handling_was_wrong before reopen",
        )
        ch_patel.wait_for(
            f"((document.querySelector('p.refused[data-refusal-appeal-id={json.dumps(appeal_2)}]') || {{}}).textContent || '').includes('still closed')",
            desc="409 HANDLING_STILL_CLOSED rendered",
        )
        ch_patel.drain_events(0.2)
        ans_409_posts = [
            n
            for n in ch_patel.network_responses
            if n["method"] == "POST" and f"/appeals/{appeal_2}/answer" in n["url"]
        ]
        self.assertEqual(len(ans_409_posts), 1)
        self.assertEqual(ans_409_posts[0]["status"], 409)
        self.assertEqual(
            ch_patel.snapshot_appeals_section()["rows"][0]["refusedMessage"],
            appeal.HANDLING_STILL_CLOSED,
        )

        # Follow exact screen path: NO `Open card` link on appeal row, NO Storm row ->
        # manually navigate in Chrome 159 to `/console?card={card_id}`.
        ch_patel.navigate_console(f"/console?card={card_id}")
        ch_patel.wait_for(
            f"""(() => {{
                const cr = document.querySelector('section.caseroom[data-card-id={json.dumps(card_id)}]');
                const cna = document.querySelector('section.holds[aria-label="Card and notice actions"] details');
                const holds = document.querySelector('section.holds[aria-label="What holds this card open"]');
                const late = document.querySelector('section.holds[aria-label="Late disposition facts"] details');
                const cwa = document.querySelector('section.holds[aria-label="Card work actions"]');
                const led = document.querySelector('section.ledgrid');
                return Boolean(cr && cna && holds && late && cwa && led);
            }})()""",
            desc="T2 all card panels settled",
        )

        # Expand `Card and notice actions` `<details>` via real click on `<summary>`.
        ch_patel.expand_details(
            'document.querySelector(\'section.holds[aria-label="Card and notice actions"] details\')',
            desc="Card and notice actions",
        )
        ch_patel.wait_for(
            'Boolean(document.querySelector(\'section.holds[aria-label="Card and notice actions"] p.escrefused\'))',
            desc="CardNoticeActions settled to 404 flat miss",
        )
        # Expand `Late disposition facts` `<details>` too.
        ch_patel.expand_details(
            'document.querySelector(\'section.holds[aria-label="Late disposition facts"] details\')',
            desc="Late disposition facts",
        )

        card_dom = ch_patel.eval_js(
            f"""(() => {{
                const txt = (sel) => {{
                    const el = document.querySelector(sel);
                    return el ? (el.innerText || '').trim() : null;
                }};
                const reopenControls = Array.from(
                    document.querySelectorAll('main.console button, main.console a, main.console summary, main.console input[type="submit"]')
                ).filter(el => /reopen/i.test((el.textContent || el.value || '').trim()))
                 .map(el => ({{ tag: el.tagName, text: (el.textContent || el.value || '').trim() }}));
                return {{
                    caseRoom: txt('section.caseroom[data-card-id={json.dumps(card_id)}]'),
                    cardNoticeActions: txt('section.holds[aria-label="Card and notice actions"]'),
                    holds: txt('section.holds[aria-label="What holds this card open"]'),
                    lateDisposition: txt('section.holds[aria-label="Late disposition facts"]'),
                    cardWorkActions: txt('section.holds[aria-label="Card work actions"]'),
                    ledger: txt('section.ledgrid'),
                    reopenControls,
                }};
            }})()"""
        )
        # Verify exact observed screen gaps on no-notice `closed_not_campus` card:
        self.assertIn("✕ no case", card_dom["caseRoom"])
        self.assertIn(FLAT_MISS_NOTICE, card_dom["caseRoom"])
        # On a no-notice card, CardNoticeActions gets 404 from /notices and renders
        # flat miss — neither Withdraw nor Draft instruction sections mount, and ZERO
        # Reopen control exists anywhere on the card page!
        self.assertIn(FLAT_MISS_NOTICE, card_dom["cardNoticeActions"])
        self.assertNotIn("Withdraw approved notice", card_dom["cardNoticeActions"])
        self.assertNotIn("Draft instruction line", card_dom["cardNoticeActions"])
        self.assertIn("Nothing holds this card open", card_dom["holds"])
        self.assertIn("closed_not_campus", card_dom["lateDisposition"])
        self.assertIn("✕ no ledger", card_dom["ledger"])
        self.assertIn(FLAT_MISS_LEDGER, card_dom["ledger"])
        self.assertEqual(card_dom["reopenControls"], [])

        # API-ONLY step: `audit-patel` calls `POST /api/console/cards/{card_id}/reopen`.
        reopened = self._reopen_card(
            PATEL,
            card_id,
            "API-only reopen T2: confirmed east gate strip is campus property.",
        )
        self.assertEqual(reopened["base"], "reopened_for_correction")
        self.assertEqual(reopened["prior_terminal"], "closed_not_campus")
        self.assertEqual(reopened["reopened_by"], PATEL)

        # Return to `Open appeals` in Chrome 159 as `audit-patel`: prove empirically
        # that reopening AFTER `appeal_2` opened does NOT make `audit-patel` contested,
        # so `audit-patel` can now answer `appeal_2` as `handling_was_wrong`.
        patel_after_reopen_api = self._appeals_api(PATEL)
        self.assertEqual(len(patel_after_reopen_api), 1)
        self.assertEqual(
            patel_after_reopen_api[0]["this_seat"],
            {"may_answer": True, "may_take_over": False, "code": None, "message": None},
        )
        ch_patel.navigate_console("/console")
        ch_patel.wait_for(
            f"Boolean(document.getElementById('appeal-answer-act-{appeal_2}'))",
            desc="T2 patel still holds AnswerAct after post-open reopen",
        )
        ch_patel.select_option(
            f"document.getElementById('appeal-outcome-{appeal_2}')",
            "handling_was_wrong",
            desc="T2 select handling_was_wrong after reopen",
        )
        ch_patel.type_into(
            f"document.getElementById('appeal-answer-reason-{appeal_2}')",
            "Fictional answer 2 T2: card reopened and handling recorded as wrong.",
            desc="T2 answer reason after reopen",
        )
        ch_patel.clear_network_log()
        ch_patel.short_click_and_confirm(
            f"document.getElementById('appeal-answer-act-{appeal_2}')",
            "Confirm: record this answer",
            desc="T2 answer handling_was_wrong after reopen",
        )
        ch_patel.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Open appeals\"] p.esccalm'))",
            desc="T2 Open appeals calm after answer",
        )
        ch_patel.drain_events(0.2)
        ans_200_posts = [
            n
            for n in ch_patel.network_responses
            if n["method"] == "POST" and f"/appeals/{appeal_2}/answer" in n["url"]
        ]
        self.assertEqual(len(ans_200_posts), 1)
        self.assertEqual(ans_200_posts[0]["status"], 200)

        # Reload Member receipt page via clean GET: verify Contest 1 (handling_stands)
        # vs Contest 2 (handling_was_wrong) AND body copy transition.
        ch_member.navigate_html(f"/r/{receipt}")
        dom_final = ch_member.snapshot_receipt_dom()
        self.assertEqual(
            dom_final["contestListItems"],
            [
                f"Contest 1: {HELD} {ANSWER_RIGHT} {MARK}",
                f"Contest 2: {HELD} {ANSWER_WRONG} {MARK}",
            ],
        )
        self.assertNotIn(SEATED_NOT_CAMPUS, dom_final["bodyText"])
        self.assertIn(DRAFT_REOPENED, dom_final["bodyText"])
        self.assertIn(NO_NEED, dom_final["bodyText"])

    # ── Test 3: Unheld second challenge -> take-over -> member visibility ───

    def test_3_unheld_second_challenge_takeover_and_member_visibility(self) -> None:
        # Initially only 3 non-shield seats (`dean-rivera`, `ops-lead`, `case-morgan`)
        # plus `shield-officer` (excluded from non-elevated routing).
        tid = self._seed_campus("t3-unheld", include_patel=False)
        conn = self._app_conn(tid)

        rep = self._file_report(
            "member.a.3@example.edu",
            "Ordinary non-emergency report T3: south lot handrail loose.",
        )
        card_id, receipt = rep["card_id"], rep["receipt"]

        # Seat 1 (`dean-rivera`) closes not-campus.
        self._close_not_campus(DEAN, card_id, "Fictional close T3: outside campus lot.")
        # Contest 1 routes to `ops-lead`.
        with self._http() as client:
            r_c1 = client.post(
                f"/r/{receipt}",
                data={"why": "Contest 1 T3: south lot sign is campus parking."},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        self.assertEqual(r_c1.status_code, 200)
        appeal_1 = self._card_appeals(conn, tid, card_id)[0]["appeal_id"]
        # Seat 2 (`case-morgan`) reopens card (`card.reopened` -> contested on appeal_2).
        self._reopen_card(MORGAN, card_id, "Fictional reopen T3 by case-morgan.")
        # Seat 3 (`ops-lead`) answers Contest 1 (`appeal.answered` -> contested on appeal_2).
        r_ans1 = self._answer_appeal_api(
            OPS,
            appeal_1,
            "handling_was_wrong",
            "Fictional answer 1 T3 by ops-lead.",
        )
        self.assertEqual(r_ans1.status_code, 200, r_ans1.text)

        # Member submits Contest 2 (`appeal_2`) via Chrome -> all 3 initial seats
        # contested, so `appeal_2` opens UNHELD (`state='opened', routed_to=None`).
        ch_member = self._new_chrome()
        ch_member.navigate_html(f"/r/{receipt}")
        dom_unheld = ch_member.submit_receipt_contest(
            "Contest 2 T3: handrail remains unattached after reopen."
        )
        appeals_after_c2 = self._card_appeals(conn, tid, card_id)
        self.assertEqual(len(appeals_after_c2), 2)
        appeal_2 = appeals_after_c2[1]["appeal_id"]
        self.assertEqual(appeals_after_c2[1]["state"], "opened")
        self.assertIsNone(appeals_after_c2[1]["routed_to"])

        # Member receipt BEFORE take-over shows exact `appeal.UNHELD` wording on 60b7c032.
        self.assertEqual(
            dom_unheld["contestListItems"],
            [
                f"Contest 1: {HELD} {ANSWER_WRONG} {MARK}",
                f"Contest 2: {UNHELD} {MARK}",
            ],
        )
        self.assertNotIn("A named human holds that.", dom_unheld["contestListItems"][1])

        # Verify all 3 initial seats see `appeal_2` as contested & non-actionable.
        for seat in (DEAN, MORGAN, OPS):
            items = self._appeals_api(seat)
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0]["state"], "opened")
            self.assertIsNone(items[0]["held_by"])
            self.assertEqual(items[0]["this_seat"]["code"], "contested")
            self.assertFalse(items[0]["this_seat"]["may_take_over"])

        # Fixture/directory step: seed/activate 4th uncontested eligible seat `audit-patel`.
        self._add_operator(tid, PATEL, "approver")

        patel_unheld_api = self._appeals_api(PATEL)
        self.assertEqual(len(patel_unheld_api), 1)
        self.assertEqual(patel_unheld_api[0]["state"], "opened")
        self.assertIsNone(patel_unheld_api[0]["held_by"])
        self.assertEqual(
            patel_unheld_api[0]["this_seat"],
            {
                "may_answer": False,
                "may_take_over": True,
                "code": "not_held",
                "message": appeal.NOT_HELD,
            },
        )

        # `audit-patel` signs into Chrome 159 -> sees `open appeal · nobody holds it`,
        # `unheld`, `TakeOverAct` -> completes real >=900ms hold-to-sign take-over.
        ch_patel = self._new_chrome()
        ch_patel.sign_in(PATEL, PW, DISPLAY_NAMES[PATEL])
        ch_patel.wait_for(
            f"(document.querySelector('section[aria-label=\"Open appeals\"]')?.innerText || '').includes({json.dumps(appeal_2)})",
            desc="T3 patel sees unheld appeal_2",
        )
        unheld_dom = ch_patel.snapshot_appeals_section()
        self.assertEqual(unheld_dom["rows"][0]["kicker"], "open appeal · nobody holds it")
        self.assertIn("· unheld", unheld_dom["rows"][0]["meta"])
        self.assertEqual(
            unheld_dom["rows"][0]["holdButtons"],
            ["Hold to take over this appeal"],
        )

        ch_patel.type_into(
            f"document.getElementById('appeal-takeover-reason-{appeal_2}')",
            "Fictional unheld take-over T3 by newly activated audit-patel.",
            desc="T3 take-over reason",
        )
        hold_to = ch_patel.hold_element_900ms(
            f"document.getElementById('appeal-takeover-act-{appeal_2}')",
            desc="T3 900ms hold take-over",
        )
        self.assertTrue(hold_to["saw_holding"])
        ch_patel.wait_for(
            f"Boolean(document.getElementById('appeal-answer-act-{appeal_2}'))",
            desc="T3 patel flipped to AnswerAct after take-over",
        )

        row_after_to = self._card_appeals(conn, tid, card_id)[1]
        self.assertEqual(row_after_to["state"], "routed")
        self.assertEqual(row_after_to["routed_to"], PATEL)
        routed_payload = self._q(
            conn,
            "SELECT payload FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'appeal.routed' "
            "AND payload->>'appeal_id' = %s",
            tid,
            card_id,
            appeal_2,
        )
        self.assertEqual(len(routed_payload), 1)
        self.assertIsNone(routed_payload[0][0]["from"])
        self.assertEqual(routed_payload[0][0]["to"], PATEL)

        # Member receipt DURING handoff (clean GET tab) visibly transitions UNHELD -> HELD.
        ch_member_get = self._new_chrome()
        ch_member_get.navigate_html(f"/r/{receipt}")
        dom_held = ch_member_get.snapshot_receipt_dom()
        self.assertEqual(
            dom_held["contestListItems"],
            [
                f"Contest 1: {HELD} {ANSWER_WRONG} {MARK}",
                f"Contest 2: {HELD} {MARK}",
            ],
        )

        # `audit-patel` answers `appeal_2` in Chrome 159 -> Member receipt AFTER shows answer.
        ch_patel.select_option(
            f"document.getElementById('appeal-outcome-{appeal_2}')",
            "handling_was_wrong",
            desc="T3 select handling_was_wrong",
        )
        ch_patel.type_into(
            f"document.getElementById('appeal-answer-reason-{appeal_2}')",
            "Fictional answer 2 T3: confirmed handrail repair not yet tracked.",
            desc="T3 answer reason",
        )
        ch_patel.short_click_and_confirm(
            f"document.getElementById('appeal-answer-act-{appeal_2}')",
            "Confirm: record this answer",
            desc="T3 answer confirm",
        )
        ch_patel.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Open appeals\"] p.esccalm'))",
            desc="T3 Open appeals calm",
        )

        ch_member_get.reload_html()
        dom_after = ch_member_get.snapshot_receipt_dom()
        self.assertEqual(
            dom_after["contestListItems"],
            [
                f"Contest 1: {HELD} {ANSWER_WRONG} {MARK}",
                f"Contest 2: {HELD} {ANSWER_WRONG} {MARK}",
            ],
        )
        self.assertEqual(len(self._card_appeals(conn, tid, card_id)), 2)

        # Prove live browser hazard of HTTP-200 non-PRG `POST /r/{receipt}`:
        # reloading the original post-POST tab (`ch_member`) AFTER `appeal_2` is
        # answered re-submits the form and creates an unintended unheld Contest 3!
        ch_member.reload_html()
        dom_post_reload = ch_member.snapshot_receipt_dom()
        self.assertEqual(
            dom_post_reload["contestListItems"],
            [
                f"Contest 1: {HELD} {ANSWER_WRONG} {MARK}",
                f"Contest 2: {HELD} {ANSWER_WRONG} {MARK}",
                f"Contest 3: {UNHELD} {MARK}",
            ],
        )
        self.assertEqual(len(self._card_appeals(conn, tid, card_id)), 3)

    # ── Test 4: No-notice operator decision visibility BEFORE & AFTER fold ──

    def test_4_no_notice_operator_decision_visibility_before_and_after_fold(self) -> None:
        tid = self._seed_campus("t4-visibility", include_patel=True)
        conn = self._app_conn(tid)

        # Card A: ordinary no-notice reopened branch (Contest 1 -> Reopen/Answer -> Contest 2).
        a1_words = "Contest 1 T4: stairwell rail belongs to library wing."
        a2_words = "Contest 2 T4: reopened card still has no repair assignment."
        takeover_reason = "Takeover T4 reason: Audit Patel stepping in for second contest."
        a2_reason = "Answer 2 T4 reason: verified prior handling omitted facilities handoff."

        rep_a = self._file_report(
            "member.a.4@example.edu",
            "Ordinary non-emergency report T4A: west stairwell handrail loose.",
        )
        card_a, receipt_a = rep_a["card_id"], rep_a["receipt"]
        self._close_not_campus(DEAN, card_a, "Close T4A reason: initial map misread.")
        with self._http() as client:
            self.assertEqual(
                client.post(
                    f"/r/{receipt_a}",
                    data={"why": a1_words},
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                ).status_code,
                200,
            )
        appeal_1 = self._card_appeals(conn, tid, card_a)[0]["appeal_id"]
        self._reopen_card(OPS, card_a, "Reopen T4A reason: library wing is campus.")
        self.assertEqual(
            self._answer_appeal_api(
                OPS, appeal_1, "handling_was_wrong", "Answer 1 T4A reason: wrong close."
            ).status_code,
            200,
        )
        with self._http() as client:
            self.assertEqual(
                client.post(
                    f"/r/{receipt_a}",
                    data={"why": a2_words},
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                ).status_code,
                200,
            )
        appeal_2 = self._card_appeals(conn, tid, card_a)[1]["appeal_id"]

        # Card B: ordinary no-notice `closed_not_campus` control (handling_stands, un-reopened)
        # to prove Storm queue visibility difference side by side.
        rep_b = self._file_report(
            "member.b.4@example.edu",
            "Ordinary non-emergency report T4B: municipal curb sign faded.",
        )
        card_b, receipt_b = rep_b["card_id"], rep_b["receipt"]
        self._close_not_campus(DEAN, card_b, "Close T4B reason: city street curb.")
        with self._http() as client:
            self.assertEqual(
                client.post(
                    f"/r/{receipt_b}",
                    data={"why": "Contest 1 T4B: curb faces campus crosswalk."},
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                ).status_code,
                200,
            )
        appeal_b1 = self._card_appeals(conn, tid, card_b)[0]["appeal_id"]
        self.assertEqual(
            self._answer_appeal_api(
                OPS, appeal_b1, "handling_stands", "Answer 1 T4B reason: confirmed city curb."
            ).status_code,
            200,
        )

        # Sign in as `audit-patel` while `appeal_2` is OPEN (populated state).
        ch_patel = self._new_chrome()
        ch_patel.sign_in(PATEL, PW, DISPLAY_NAMES[PATEL])
        ch_patel.wait_for(
            f"(document.querySelector('section[aria-label=\"Open appeals\"]')?.innerText || '').includes({json.dumps(appeal_2)})",
            desc="T4 patel sees appeal_2",
        )
        ch_patel.wait_for(
            f"(document.querySelector('section.storm')?.innerText || '').includes({json.dumps(card_a)})",
            desc="T4 Storm lists reopened card_a",
        )

        # 1. `Open appeals` populated state: ONLY `appeal_2`, zero `appeal_1`/verdict/reopen,
        # ZERO in-page Refresh button!
        appeals_pop = ch_patel.snapshot_appeals_section()
        self.assertEqual(appeals_pop["headingText"], "1 open appeal")
        self.assertEqual(appeals_pop["refreshButtons"], [])
        self.assertNotIn(appeal_1, appeals_pop["fullText"])
        self.assertNotIn(a1_words, appeals_pop["fullText"])
        self.assertNotIn("handling_was_wrong", appeals_pop["fullText"])
        self.assertNotIn("reopened_for_correction", appeals_pop["fullText"])
        self.assertNotIn(OPS, appeals_pop["fullText"])
        self.assertNotIn(DEAN, appeals_pop["fullText"])

        # 2. `Storm`: `reopened_for_correction` (Card A) IS listed with clickable
        # `Open card` link; `closed_not_campus` (Card B) IS NOT listed at all!
        storm_info = ch_patel.eval_js(
            """(() => {
                const sec = document.querySelector('section.storm');
                const links = Array.from(sec.querySelectorAll('a'))
                    .map(a => ({ text: a.textContent.trim(), href: a.getAttribute('href') }));
                return { text: sec.innerText.trim(), links };
            })()"""
        )
        self.assertIn("reopened_for_correction · not_run", storm_info["text"])
        self.assertIn(card_a, storm_info["text"])
        self.assertNotIn(card_b, storm_info["text"])
        self.assertEqual(
            storm_info["links"],
            [{"text": f"Open card {card_a}", "href": f"/console?card={card_a}"}],
        )

        # Complete take-over + answer of `appeal_2` in Chrome 159.
        ch_patel.type_into(
            f"document.getElementById('appeal-takeover-reason-{appeal_2}')",
            takeover_reason,
            desc="T4 take-over reason",
        )
        ch_patel.short_click_and_confirm(
            f"document.getElementById('appeal-takeover-act-{appeal_2}')",
            "Confirm: take over this appeal",
            desc="T4 take-over confirm",
        )
        ch_patel.wait_for(
            f"Boolean(document.getElementById('appeal-answer-act-{appeal_2}'))",
            desc="T4 patel holds appeal_2",
        )
        ch_patel.select_option(
            f"document.getElementById('appeal-outcome-{appeal_2}')",
            "handling_was_wrong",
            desc="T4 answer outcome",
        )
        ch_patel.type_into(
            f"document.getElementById('appeal-answer-reason-{appeal_2}')",
            a2_reason,
            desc="T4 answer reason",
        )
        ch_patel.short_click_and_confirm(
            f"document.getElementById('appeal-answer-act-{appeal_2}')",
            "Confirm: record this answer",
            desc="T4 answer confirm",
        )
        ch_patel.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Open appeals\"] p.esccalm'))",
            desc="T4 Open appeals calm",
        )
        appeals_calm = ch_patel.snapshot_appeals_section()
        self.assertEqual(appeals_calm["calmText"], "No open appeals.")
        self.assertEqual(appeals_calm["refreshButtons"], [])

        # ── BEFORE `worker.beat` FOLD: click Card A from Storm ──────────────
        sealed_before_fold = self._q(
            conn,
            "SELECT count(*) FROM spine.events WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_a,
        )[0][0]
        self.assertEqual(sealed_before_fold, 0)

        ch_patel.click_element(
            f"document.querySelector('section.storm a[href=\"/console?card={card_a}\"]')",
            desc="click Open card_a from Storm",
        )
        ch_patel.wait_for(
            f"window.location.search.includes({json.dumps(card_a)})",
            desc="URL navigated to card_a",
        )
        ch_patel.wait_for(
            f"""(() => {{
                const cr = document.querySelector('section.caseroom[data-card-id={json.dumps(card_a)}]');
                const cna = document.querySelector('section.holds[aria-label="Card and notice actions"] details');
                const holds = document.querySelector('section.holds[aria-label="What holds this card open"]');
                const late = document.querySelector('section.holds[aria-label="Late disposition facts"] details');
                const cwa = document.querySelector('section.holds[aria-label="Card work actions"]');
                const led = document.querySelector('section.ledgrid');
                return Boolean(cr && cna && holds && late && cwa && led);
            }})()""",
            desc="T4 card_a panels settled pre-fold",
        )
        ch_patel.expand_details(
            'document.querySelector(\'section.holds[aria-label="Card and notice actions"] details\')',
            desc="CardNoticeActions pre-fold",
        )
        ch_patel.wait_for(
            'Boolean(document.querySelector(\'section.holds[aria-label="Card and notice actions"] p.escrefused\'))',
            desc="CardNoticeActions 404 pre-fold",
        )
        ch_patel.expand_details(
            'document.querySelector(\'section.holds[aria-label="Late disposition facts"] details\')',
            desc="LateDisposition pre-fold",
        )

        pre_fold_holds_api = self._as_operator(
            PATEL, "GET", f"/api/console/cards/{card_a}/holds"
        )
        self.assertEqual(pre_fold_holds_api.status_code, 200, pre_fold_holds_api.text)
        self.assertEqual(
            pre_fold_holds_api.json()["correction_holds"],
            [
                {
                    "correction_event_id": None,
                    "notice_id": None,
                    "reason": "returns_to_triage",
                    "people": 0,
                }
            ],
        )

        pre_fold_dom = ch_patel.eval_js(
            f"""(() => {{
                const txt = (sel) => {{
                    const el = document.querySelector(sel);
                    return el ? (el.innerText || '').trim() : null;
                }};
                const rawTxt = (sel) => {{
                    const el = document.querySelector(sel);
                    return el ? (el.textContent || '').trim() : null;
                }};
                return {{
                    caseRoom: txt('section.caseroom[data-card-id={json.dumps(card_a)}]'),
                    cardNoticeActions: txt('section.holds[aria-label="Card and notice actions"]'),
                    holdsText: rawTxt('section.holds[aria-label="What holds this card open"]'),
                    holdsInner: txt('section.holds[aria-label="What holds this card open"]'),
                    lateDisposition: txt('section.holds[aria-label="Late disposition facts"]'),
                    ledger: txt('section.ledgrid'),
                }};
            }})()"""
        )
        self.assertIn("✕ no case", pre_fold_dom["caseRoom"])
        self.assertIn(FLAT_MISS_NOTICE, pre_fold_dom["caseRoom"])
        self.assertIn(FLAT_MISS_NOTICE, pre_fold_dom["cardNoticeActions"])
        self.assertNotIn("reopened_for_correction", pre_fold_dom["cardNoticeActions"])
        # Pre-fold Holds on a no-notice card reopened from `closed_not_campus`
        # reports `returns_to_triage` (`notify/correction.py:280-285`), not `reopen_not_sealed`.
        self.assertIn("1 correction hold", pre_fold_dom["holdsText"])
        self.assertIn("returns_to_triage", pre_fold_dom["holdsInner"])
        self.assertIn("reopened_for_correction", pre_fold_dom["lateDisposition"])
        # Pre-fold Ledger returns flat 404 because `spine.events` has 0 rows yet!
        self.assertIn("✕ no ledger", pre_fold_dom["ledger"])
        self.assertIn(FLAT_MISS_LEDGER, pre_fold_dom["ledger"])

        # ── RUN REAL `worker.beat` TO FOLD `spine.event_staging` ────────────
        # Real `worker.beat` both folds the 10 staged events AND runs
        # `worker._verdict_errors` (`reopen_verdict_error`), returning the
        # no-notice card to `triaged` with a sealed `card.reterminalized`
        # (`verdict_error: true`, system_job/worker.terminal) as the 11th event.
        self._run_beat(conn, tid)
        card_a_base_post = self._q(
            conn,
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_a,
        )[0][0]
        self.assertEqual(card_a_base_post, "triaged")

        folded_rows = self._q(
            conn,
            "SELECT literal, actor_type, actor_ref FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
            tid,
            card_a,
        )
        folded_literals = [r[0] for r in folded_rows]
        self.assertEqual(
            folded_literals,
            [
                "report.received",
                "report.dispositioned",
                "appeal.opened",
                "appeal.routed",
                "card.reopened",
                "appeal.answered",
                "appeal.opened",
                "appeal.routed",
                "appeal.routed",
                "appeal.answered",
                "card.reterminalized",
            ],
        )

        # Verify Ledger API returns payload_keys ONLY (zero payload values!).
        r_led_api = self._as_operator(PATEL, "GET", f"/api/console/cards/{card_a}/ledger")
        self.assertEqual(r_led_api.status_code, 200, r_led_api.text)
        led_api = r_led_api.json()
        self.assertEqual(led_api["chain"]["breaks"], 0)
        self.assertEqual(len(led_api["entries"]), 11)
        led_api_raw = json.dumps(led_api)
        for stripped in (
            appeal_1,
            appeal_2,
            "handling_was_wrong",
            MORGAN,
            takeover_reason,
            a2_reason,
            a1_words,
            a2_words,
        ):
            self.assertNotIn(stripped, led_api_raw)

        # ── AFTER `worker.beat` FOLD: reload `/console?card={card_a}` ───────
        ch_patel.reload_console()
        ch_patel.wait_for(
            f"""(() => {{
                const cr = document.querySelector('section.caseroom[data-card-id={json.dumps(card_a)}]');
                const cna = document.querySelector('section.holds[aria-label="Card and notice actions"] details');
                const holds = document.querySelector('section.holds[aria-label="What holds this card open"]');
                const entries = document.querySelectorAll('section.ledgrid article.lentry');
                return Boolean(cr && cna && holds && entries.length === 11);
            }})()""",
            desc="T4 card_a panels + 11 folded ledger entries post-fold",
        )
        ch_patel.expand_details(
            'document.querySelector(\'section.holds[aria-label="Card and notice actions"] details\')',
            desc="CardNoticeActions post-fold",
        )
        ch_patel.wait_for(
            'Boolean(document.querySelector(\'section.holds[aria-label="Card and notice actions"] p.escrefused\'))',
            desc="CardNoticeActions 404 post-fold",
        )
        post_fold_dom = ch_patel.eval_js(
            f"""(() => {{
                const txt = (sel) => {{
                    const el = document.querySelector(sel);
                    return el ? (el.innerText || '').trim() : null;
                }};
                const entries = Array.from(document.querySelectorAll('section.ledgrid article.lentry'))
                    .map(art => ({{
                        headline: (art.querySelector('h4') || {{}}).textContent?.trim() || '',
                        who: (art.querySelector('.who') || {{}}).textContent?.trim() || '',
                    }}));
                return {{
                    storm: txt('section.storm'),
                    caseRoom: txt('section.caseroom[data-card-id={json.dumps(card_a)}]'),
                    cardNoticeActions: txt('section.holds[aria-label="Card and notice actions"]'),
                    holds: txt('section.holds[aria-label="What holds this card open"]'),
                    ledgerText: txt('section.ledgrid'),
                    entries,
                }};
            }})()"""
        )
        self.assertIn("triaged · not_run", post_fold_dom["storm"])
        self.assertIn("✕ no case", post_fold_dom["caseRoom"])
        self.assertIn(FLAT_MISS_NOTICE, post_fold_dom["cardNoticeActions"])
        # Post-fold Holds clears `returns_to_triage` -> calm!
        self.assertIn("Nothing holds this card open", post_fold_dom["holds"])
        self.assertNotIn("returns_to_triage", post_fold_dom["holds"])
        # Exact folded Ledger headlines & actor lines:
        self.assertEqual(
            post_fold_dom["entries"],
            [
                {"headline": "Case opened", "who": "act of member"},
                {"headline": "report.dispositioned", "who": f"act of {DEAN}"},
                {"headline": "appeal.opened", "who": "act of member"},
                {"headline": "appeal.routed", "who": "by appeal.route · a system job"},
                {"headline": "card.reopened", "who": f"act of {OPS}"},
                {"headline": "appeal.answered", "who": f"act of {OPS}"},
                {"headline": "appeal.opened", "who": "act of member"},
                {"headline": "appeal.routed", "who": "by appeal.route · a system job"},
                {"headline": "appeal.routed", "who": f"act of {PATEL}"},
                {"headline": "appeal.answered", "who": f"act of {PATEL}"},
                {"headline": "card.reterminalized", "who": "by worker.terminal · a system job"},
            ],
        )
        # Verify Ledger DOM strips outcome, reason, from/to (`case-morgan`), appeal_ids:
        for stripped in (
            appeal_1,
            appeal_2,
            "handling_was_wrong",
            "handling_stands",
            "verdict_error",
            MORGAN,
            takeover_reason,
            a2_reason,
            a1_words,
            a2_words,
        ):
            self.assertNotIn(stripped, post_fold_dom["ledgerText"])

        # Post-beat Member A receipt page now reflects `REENTERED_TRIAGE`!
        ch_mem_a = self._new_chrome()
        ch_mem_a.navigate_html(f"/r/{receipt_a}")
        mem_a_post = ch_mem_a.snapshot_receipt_dom()
        self.assertIn(receipt_door.REENTERED_TRIAGE, mem_a_post["bodyText"])
        self.assertNotIn(DRAFT_REOPENED, mem_a_post["bodyText"])

        # Prove empirically that `Open appeals` has NO Refresh button and does NOT
        # auto-update when a new contest arrives while sitting on `/console`.
        ch_patel.navigate_console("/console")
        ch_patel.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Open appeals\"] p.esccalm'))",
            desc="T4 patel sitting on calm Open appeals",
        )
        self.assertEqual(ch_patel.snapshot_appeals_section()["refreshButtons"], [])
        with self._http() as client:
            r_c3 = client.post(
                f"/r/{receipt_a}",
                data={"why": "Contest 3 T4: newly arrived while operator tab is open."},
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
        self.assertEqual(r_c3.status_code, 200)
        appeal_3 = self._card_appeals(conn, tid, card_a)[2]["appeal_id"]
        time.sleep(0.4)
        still_calm = ch_patel.snapshot_appeals_section()
        self.assertEqual(still_calm["calmText"], "No open appeals.")
        self.assertEqual(still_calm["refreshButtons"], [])
        ch_patel.reload_console()
        ch_patel.wait_for(
            f"(document.querySelector('section[aria-label=\"Open appeals\"]')?.innerText || '').includes({json.dumps(appeal_3)})",
            desc="appeal_3 appears only after full page reload",
        )

    # ── Test 5: Authority, shield seat isolation & untouched Person B ───────

    def test_5_authority_shield_isolation_and_person_b_control(self) -> None:
        tid = self._seed_campus("t5-authority", include_patel=True)
        conn = self._app_conn(tid)

        # Person A: ordinary no-notice report with Contest 1 answered + Contest 2 open.
        rep_a = self._file_report(
            "member.a.5@example.edu",
            "Ordinary non-emergency report T5A: courtyard drain grate loose.",
        )
        card_a, receipt_a = rep_a["card_id"], rep_a["receipt"]
        self._close_not_campus(DEAN, card_a, "Close T5A: private alley drain.")
        with self._http() as client:
            self.assertEqual(
                client.post(
                    f"/r/{receipt_a}",
                    data={"why": "Contest 1 T5A: grate is inside campus courtyard."},
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                ).status_code,
                200,
            )
        appeal_1 = self._card_appeals(conn, tid, card_a)[0]["appeal_id"]
        self._reopen_card(OPS, card_a, "Reopen T5A: verified courtyard map.")
        self.assertEqual(
            self._answer_appeal_api(
                OPS, appeal_1, "handling_was_wrong", "Answer 1 T5A: reopened."
            ).status_code,
            200,
        )
        with self._http() as client:
            self.assertEqual(
                client.post(
                    f"/r/{receipt_a}",
                    data={"why": "Contest 2 T5A: grate still unsecured."},
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                ).status_code,
                200,
            )
        appeal_2 = self._card_appeals(conn, tid, card_a)[1]["appeal_id"]

        # Person B: untouched control report on the same fictional campus.
        rep_b = self._file_report(
            "member.b.control@example.edu",
            "Ordinary non-emergency report T5B: bicycle rack bolt loose at annex.",
        )
        card_b, receipt_b = rep_b["card_id"], rep_b["receipt"]
        ch_person_b = self._new_chrome()
        ch_person_b.navigate_html(f"/r/{receipt_b}")
        person_b_baseline = ch_person_b.snapshot_receipt_dom()
        self.assertEqual(person_b_baseline["contestListItems"], [])
        self.assertIn(receipt_door.DRAFTS["received"], person_b_baseline["bodyText"])

        staging_count_before = self._q(
            conn,
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_a,
        )[0][0]

        # 1. `shield-officer` visibility on `Open appeals` (Chrome 159 + API) + 403 refusals.
        shield_api = self._appeals_api(SHIELD)
        self.assertEqual(len(shield_api), 1)
        self.assertEqual(shield_api[0]["appeal_id"], appeal_2)
        self.assertFalse(shield_api[0]["card_accessible"])
        self.assertEqual(
            shield_api[0]["this_seat"],
            {
                "may_answer": False,
                "may_take_over": False,
                "code": "shield_seat",
                "message": appeal.SHIELD_SEAT,
            },
        )
        ch_shield = self._new_chrome()
        ch_shield.sign_in(SHIELD, PW, DISPLAY_NAMES[SHIELD])
        ch_shield.wait_for(
            f"(document.querySelector('section[aria-label=\"Open appeals\"]')?.innerText || '').includes({json.dumps(appeal_2)})",
            desc="shield-officer sees appeal_2 as non-actionable",
        )
        shield_dom = ch_shield.snapshot_appeals_section()
        self.assertEqual(len(shield_dom["rows"]), 1)
        sh_row = shield_dom["rows"][0]
        self.assertEqual(sh_row["kicker"], "open appeal · held by another seat")
        self.assertIn(f"held by {MORGAN}", sh_row["meta"])
        self.assertEqual(sh_row["unsignedMessage"], appeal.SHIELD_SEAT)
        self.assertEqual(sh_row["holdButtons"], [])
        self.assertEqual(sh_row["controlCount"], 0)
        self.assertEqual(sh_row["rowLinks"], [])

        r_sh_to = self._take_over_api(SHIELD, appeal_2, "Shield seat unauthorized takeover.")
        self.assertEqual(r_sh_to.status_code, 403, r_sh_to.text)
        self.assertEqual(
            r_sh_to.json()["detail"],
            {
                "code": "shield_seat",
                "message": appeal.SHIELD_SEAT,
                "held_by": MORGAN,
                "may_take_over": False,
            },
        )
        r_sh_ans = self._answer_appeal_api(
            SHIELD, appeal_2, "handling_was_wrong", "Shield seat unauthorized answer."
        )
        self.assertEqual(r_sh_ans.status_code, 403, r_sh_ans.text)
        self.assertEqual(
            r_sh_ans.json()["detail"],
            {
                "code": "shield_seat",
                "message": appeal.SHIELD_SEAT,
                "held_by": MORGAN,
                "may_take_over": False,
            },
        )

        # 2. Contested seats (`dean-rivera`, `ops-lead`) 403 + unauthenticated 401.
        for seat in (DEAN, OPS):
            r_to = self._take_over_api(seat, appeal_2, f"Contested {seat} take-over.")
            self.assertEqual(r_to.status_code, 403, r_to.text)
            self.assertEqual(
                r_to.json()["detail"],
                {
                    "code": "contested",
                    "message": appeal.CONTESTED,
                    "held_by": MORGAN,
                    "may_take_over": False,
                },
            )
            r_ans = self._answer_appeal_api(
                seat, appeal_2, "handling_was_wrong", f"Contested {seat} answer."
            )
            self.assertEqual(r_ans.status_code, 403, r_ans.text)
            self.assertEqual(
                r_ans.json()["detail"],
                {
                    "code": "contested",
                    "message": appeal.CONTESTED,
                    "held_by": MORGAN,
                    "may_take_over": False,
                },
            )

        with self._http() as anon:
            self.assertEqual(anon.get("/api/console/appeals").status_code, 401)
            self.assertEqual(
                anon.post(
                    f"/api/console/appeals/{appeal_2}/take-over",
                    json={"reason": "Unauthenticated take-over."},
                ).status_code,
                401,
            )
            self.assertEqual(
                anon.post(
                    f"/api/console/appeals/{appeal_2}/answer",
                    json={
                        "outcome": "handling_was_wrong",
                        "reason": "Unauthenticated answer.",
                    },
                ).status_code,
                401,
            )

        # Zero DB mutation across all refusals.
        a2_after_refusals = self._card_appeals(conn, tid, card_a)[1]
        self.assertEqual(a2_after_refusals["state"], "routed")
        self.assertEqual(a2_after_refusals["routed_to"], MORGAN)
        self.assertIsNone(a2_after_refusals["answer_class"])
        self.assertIsNone(a2_after_refusals["answered_by"])
        staging_count_after = self._q(
            conn,
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_a,
        )[0][0]
        self.assertEqual(staging_count_after, staging_count_before)

        # 3. Complete lawful handoff (`audit-patel`) and confirm Person B 100% untouched.
        self.assertEqual(
            self._take_over_api(PATEL, appeal_2, "Lawful take-over T5A.").status_code,
            200,
        )
        self.assertEqual(
            self._answer_appeal_api(
                PATEL, appeal_2, "handling_was_wrong", "Lawful answer T5A."
            ).status_code,
            200,
        )

        ch_person_b.reload_html()
        person_b_after = ch_person_b.snapshot_receipt_dom()
        self.assertEqual(person_b_after["html"], person_b_baseline["html"])
        self.assertEqual(person_b_after["contestListItems"], [])
        for leaked in (appeal_1, appeal_2, card_a, "Contest 1", "Contest 2", PATEL, MORGAN):
            self.assertNotIn(leaked, person_b_after["html"])

        self.assertEqual(self._appeals_api(PATEL), [])
        self.assertEqual(self._appeals_api(SHIELD), [])
        self.assertEqual(self._card_appeals(conn, tid, card_b), [])
        card_b_state = self._q(
            conn,
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_b,
        )[0][0]
        self.assertEqual(card_b_state, "received")
        card_b_staging = self._q(
            conn,
            "SELECT literal FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_b,
        )
        self.assertEqual(card_b_staging, [("report.received",)])


if __name__ == "__main__":
    unittest.main()
