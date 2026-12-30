"""Live baseline witness for UX O03 -> O04 routing-exception handoff (#3671).

Follows ordinary fictional routing exceptions on main@60b7c0324dfd6428b999f3f0d960d02665078ae0
through real PG18 (`SPINE_TEST_WORKER=5869`, `spine_app` NOSUPERUSER + FORCE RLS +
real migrations + real `worker.beat` with local synthetic TSA), real loopback FastAPI
serving a temp-built Vite SPA, and live headless Chrome 159 via CDP with hardened
PGID teardown.

Explicit 4-layer separation captured across all tests:
  (1) Confirmed browser clicks (live DOM Hold-to-Sign -> Confirm / navigation / reload),
  (2) API facts (exact HTTP statuses and JSON payloads),
  (3) PG18 persistence (`spine.cards`, `spine.assignment_states`, `spine.event_staging`,
      folded `spine.events`, `spine.audiences`, `spine.notices`, `spine.work_orders`),
  (4) What each seat (`facilities-day`, `owning-desk`, `dispatch-desk`) actually reads
      in live Chrome DOM before fold, after `worker.beat` fold, on return from a
      sibling case, and after full `Page.reload()`.

Fictional local fixtures only (`@example.edu`, `+12015550161`..`+12015550169`).
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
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
import urllib.request
import uuid

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import httpx  # noqa: E402
import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.understand.contracts import Abstained  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402

TENANT = "00000000-0000-4000-8000-000000005869"
PW = "meridian-sandbox"
DISPATCH_SEAT = "dispatch-desk"
PERSON_SEAT = "facilities-day"
OWNING_DESK_SEAT = "owning-desk"
ALT_SEAT = "facilities-night"
SHIELD_SEAT = "shield-officer"

GRAPH_RELEASE = "o03-o04-handoff-graph/v0"
ASSET_UNROUTED = "asset-west-gate-unrouted"
SPACE_ROUTED = "space-east-courtyard-routed"
SEAT_NODE_OWNING = "seat-owning-desk"
POLICY_NODE_STD = "policy-o03-o04-std"
ISSUE_CLASS = "condition.security_hardware"

RESIDENT_REF = "resident.one@example.edu"
RESIDENT_PHONE = "+12015550161"
DESK_PHONE = "+12015550162"
REPORTER_1 = "reporter.one@example.edu"
REPORTER_2 = "reporter.two@example.edu"
REPORTER_3 = "reporter.three@example.edu"
REPORTER_4 = "reporter.four@example.edu"
REPORTER_5 = "reporter.five@example.edu"

CHROME_CANDIDATES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
)
SHARED_NODE_MODULES = pathlib.Path("/tmp/ux-review-ws/repo/web/node_modules")
DOMAIN_NOW = datetime(2026, 11, 24, 14, 0, tzinfo=timezone.utc)
WINDOW_BUSINESS = lambda _now: "business_hours"  # noqa: E731

CARD_WORK_MANUAL_ROUTE_COPY = (
    "Places a routing-exception card onto a named owning desk; "
    "refused if work is already acknowledged."
)
FLAT_MISS_NOTICE = (
    "no notice record is readable for that card from this seat — "
    "it may not exist, may belong to another campus, or may carry no "
    "notice yet. This refusal does not say which, deliberately."
)


def _find_chrome() -> str:
    for candidate in CHROME_CANDIDATES:
        if candidate and pathlib.Path(candidate).is_file():
            return candidate
    raise RuntimeError("Headless Chrome binary not found for CDP tests")


def _build_spa_into_tempdir() -> tuple[pathlib.Path, pathlib.Path]:
    """Build Vite SPA from worktree `web/` into a fresh `tempfile.mkdtemp()`,
    using read-only `/tmp/ux-review-ws/repo/web/node_modules` and never writing
    to worktree `web/dist` or any tracked file."""
    web_src = REPO / "web"
    node_modules = SHARED_NODE_MODULES
    if not node_modules.is_dir():
        raise RuntimeError(f"Read-only node_modules missing: {node_modules}")
    vite_bin = node_modules / ".bin" / "vite"
    if not vite_bin.exists():
        raise RuntimeError(f"Vite binary missing: {vite_bin}")

    build_root = pathlib.Path(tempfile.mkdtemp(prefix="o03-o04-vite-work-"))
    out_dir = pathlib.Path(tempfile.mkdtemp(prefix="o03-o04-vite-dist-"))
    try:
        for fname in ("index.html", "package.json", "tsconfig.json", "vite.config.ts"):
            shutil.copy2(web_src / fname, build_root / fname)
        shutil.copytree(web_src / "src", build_root / "src")
        os.symlink(str(node_modules), str(build_root / "node_modules"))
        env = dict(os.environ)
        env["NODE_PATH"] = str(node_modules)
        run = subprocess.run(
            [
                str(vite_bin),
                "build",
                "--outDir",
                str(out_dir),
                "--emptyOutDir",
            ],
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


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class _LoopbackServer:
    """Real loopback uvicorn FastAPI server running in a daemon thread."""

    def __init__(self, app_obj, port: int):
        self.port = port
        self.base_url = f"http://127.0.0.1:{port}"
        config = uvicorn.Config(
            app_obj,
            host="127.0.0.1",
            port=port,
            log_level="warning",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(target=self._server.run, daemon=True)

    def start(self) -> None:
        self._thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=0.5):
                    return
            except OSError:
                time.sleep(0.05)
        raise RuntimeError(f"Loopback FastAPI server did not listen on {self.base_url}")

    def stop(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10.0)


class _StdlibWebSocket:
    """Minimal RFC 6455 loopback WebSocket client for Chrome DevTools Protocol."""

    def __init__(self, ws_url: str, timeout: float = 15.0):
        assert ws_url.startswith("ws://"), f"expected ws:// URL, got {ws_url!r}"
        rest = ws_url[len("ws://"):]
        hostport, path = rest.split("/", 1)
        host, port_s = hostport.split(":", 1)
        self._sock = socket.create_connection((host, int(port_s)), timeout=timeout)
        self._sock.settimeout(timeout)
        self._buf = bytearray()

        key = base64.b64encode(os.urandom(16)).decode("ascii")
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
        if "101" not in status_line:
            raise RuntimeError(f"WebSocket handshake failed: {status_line}")
        expected = base64.b64encode(
            hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()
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
        mask = os.urandom(4)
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

    def recv_text(self, timeout: float = 15.0) -> str:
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
    """Isolated headless Chrome 159 browser session via CDP with hardened PGID
    teardown (`os.setsid` + `os.killpg` + 20x0.1s `shutil.rmtree`)."""

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.profile_dir = pathlib.Path(tempfile.mkdtemp(prefix="o03-o04-chrome-"))
        self._proc: subprocess.Popen | None = None
        self._ws: _StdlibWebSocket | None = None
        self._msg_id = 0
        self._pending_requests: dict[str, dict] = {}
        self.network_responses: list[dict] = []
        self._closed = False
        self._launch()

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
            preexec_fn=os.setsid,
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
            self.close()
            raise RuntimeError("Timed out waiting for Chrome DevToolsActivePort")

        ws_url = None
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
            except Exception:
                pass
            time.sleep(0.05)
        if not ws_url:
            self.close()
            raise RuntimeError("Could not locate Chrome CDP page target")

        self._ws = _StdlibWebSocket(ws_url, timeout=20.0)
        self.send("Page.enable")
        self.send("Runtime.enable")
        self.send("Network.enable")

    def _record_event(self, msg: dict) -> None:
        method = msg.get("method")
        params = msg.get("params") or {}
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
            if "/api/" in url:
                self.network_responses.append({
                    "method": req_info.get("method", ""),
                    "url": url,
                    "status": int(resp.get("status", 0)),
                })

    def send(self, method: str, params: dict | None = None, timeout: float = 20.0) -> dict:
        assert self._ws is not None
        self._msg_id += 1
        target_id = self._msg_id
        payload = {"id": target_id, "method": method}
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
            except TimeoutError:
                return
            except socket.timeout:
                return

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
            details = res["exceptionDetails"]
            raise RuntimeError(f"JS exception: {details}")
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
            body_preview = str(self.eval_js("document.body ? document.body.innerText.slice(0, 1200) : ''"))
        except Exception:
            pass
        raise AssertionError(
            f"Timed out waiting for {desc or js_expr} (last={last_val!r}).\n"
            f"DOM preview:\n{body_preview}"
        )

    def navigate(self, path_or_url: str) -> None:
        url = (
            path_or_url
            if path_or_url.startswith("http")
            else f"{self.base_url}{path_or_url}"
        )
        self.send("Page.navigate", {"url": url})
        self.wait_for("document.readyState === 'complete'", desc=f"load {url}")
        self.wait_for("Boolean(document.querySelector('main.console'))", desc="console shell")

    def reload(self) -> None:
        self.eval_js("window.__o03ReloadMarker = 'before'")
        self.send("Page.reload", {"ignoreCache": True})
        self.wait_for(
            "window.__o03ReloadMarker === undefined && document.readyState === 'complete'",
            desc="full page reload",
        )
        self.wait_for("Boolean(document.querySelector('main.console'))", desc="console shell post-reload")

    def click_element(self, js_get_el: str, desc: str = "", *, scroll: bool = True) -> dict:
        """Optionally scroll element into view and dispatch real CDP mouse events at its center."""
        scroll_stmt = "el.scrollIntoView({ block: 'center', inline: 'center' });" if scroll else ""
        rect = self.eval_js(
            f"""(() => {{
                const el = ({js_get_el});
                if (!el) return null;
                {scroll_stmt}
                const r = el.getBoundingClientRect();
                return {{ x: r.left + r.width / 2, y: r.top + r.height / 2, width: r.width, height: r.height, disabled: Boolean(el.disabled), text: (el.textContent || '').trim() }};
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
        """Click/focus an input, clear it, and insert text via real CDP Input.insertText."""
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
            raise AssertionError(f"Input value mismatch for {desc}: expected {text!r}, got {actual!r}")

    def sign_in(self, handle: str, password: str, expected_display: str) -> None:
        self.navigate("/console")
        self.wait_for("Boolean(document.getElementById('op-handle'))", desc="sign-in form")
        self.type_into("document.getElementById('op-handle')", handle, desc="op-handle")
        self.type_into("document.getElementById('op-password')", password, desc="op-password")
        self.click_element("document.querySelector('section.signin button[type=\"submit\"]')", desc="Sign in")
        self.wait_for(
            f"((document.querySelector('.mast .meta') || {{}}).textContent || '').includes({json.dumps(expected_display)})",
            desc=f"masthead signed in as {expected_display}",
        )
        self.wait_for(
            "Boolean(document.querySelector('section.storm')) && Boolean(document.querySelector('section.dispatch'))",
            desc="Storm and Dispatch mounted",
        )

    def hold_and_confirm(self, js_get_hold_btn: str, desc: str) -> dict:
        """Perform accessible two-step Hold-to-Sign -> Confirm via real CDP clicks,
        honoring Dispatch.tsx's CANCEL_DRAIN_MS (450ms) and reflow-aim settle guards."""
        hold_rect = self.click_element(js_get_hold_btn, desc=f"hold button: {desc}")
        confirm_finder = f"""(() => {{
            const btn = ({js_get_hold_btn});
            if (!btn) return null;
            const actrow = btn.closest('.actrow');
            if (!actrow) return null;
            return actrow.querySelector('.confirmstep button.fill');
        }})()"""
        self.wait_for(f"Boolean({confirm_finder})", desc=f"confirm step for {desc}")
        # Scroll Confirm into view first, then wait past CANCEL_DRAIN_MS (450ms),
        # move pointer smoothly onto Confirm (clearing reflow/open-tap guards),
        # and click without triggering a fresh scroll event.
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
            self.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": max(1.0, cx - 30.0), "y": cy})
            self.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": cx, "y": cy})
        confirm_rect = self.click_element(
            confirm_finder, desc=f"confirm button: {desc}", scroll=False
        )
        return {"hold_rect": hold_rect, "confirm_rect": confirm_rect}

    def open_card_from_storm(self, card_id: str) -> dict:
        finder = f"""(() => {{
            const links = [...document.querySelectorAll('section.storm a')];
            return links.find(a => (a.getAttribute('href') || '').includes({json.dumps(card_id)})) || null;
        }})()"""
        self.wait_for(f"Boolean({finder})", desc=f"Storm link for {card_id}")
        rect = self.click_element(finder, desc=f"Open card {card_id}")
        self.wait_for(
            f"window.location.search.includes({json.dumps(card_id)})",
            desc=f"URL card={card_id}",
        )
        return rect

    def wait_card_panels_settled(self, card_id: str) -> None:
        """Wait until CaseRoom, Holds, LateDisposition, CardWorkActions, and Ledger
        for `card_id` have finished their reads and materialized in the DOM."""
        self.wait_for(
            f"""(() => {{
                const cr = document.querySelector('section.caseroom[data-card-id={json.dumps(card_id)}]');
                const holds = document.querySelector('section.holds[aria-label="What holds this card open"]');
                const late = document.querySelector('section.holds[aria-label="Late disposition facts"] details');
                const cwa = document.querySelector('section.holds[aria-label="Card work actions"]');
                const led = document.querySelector('section.ledgrid');
                return Boolean(cr && holds && late && cwa && led);
            }})()""",
            desc=f"all card panels settled for {card_id}",
        )

    def snapshot_console_dom(self, card_id: str, sibling_card_id: str | None = None) -> dict:
        """Expand LateDisposition `<details>` and capture exact observed DOM across
        all console surfaces for `card_id` (and `sibling_card_id` in view)."""
        self.eval_js(
            """(() => {
                const d = document.querySelector('section.holds[aria-label="Late disposition facts"] details');
                if (d && !d.open) d.open = true;
                return Boolean(d && d.open);
            })()"""
        )
        return self.eval_js(
            f"""(() => {{
                const cardId = {json.dumps(card_id)};
                const sibId = {json.dumps(sibling_card_id)};
                const txt = (sel) => {{
                    const el = document.querySelector(sel);
                    return el ? (el.innerText || el.textContent || '').trim() : null;
                }};
                const stormCards = [...document.querySelectorAll('section.storm .esccard')].map(el => ({{
                    text: (el.innerText || '').trim(),
                    href: el.querySelector('a') ? el.querySelector('a').getAttribute('href') : null,
                }}));
                const ledgerEntries = [...document.querySelectorAll('section.ledgrid article.lentry')].map(el => ({{
                    headline: (el.querySelector('h4') || {{}}).textContent?.trim() || '',
                    who: (el.querySelector('.who') || {{}}).textContent?.trim() || '',
                    chip: (el.querySelector('.sealchip') || {{}}).textContent?.trim() || '',
                }}));
                const visibleRefreshButtons = [...document.querySelectorAll('button')]
                    .filter(b => /refresh/i.test((b.textContent || '').trim()))
                    .map(b => ({{
                        text: (b.textContent || '').trim(),
                        section: (b.closest('section') && b.closest('section').getAttribute('aria-label')) || '',
                        inClosedDetails: Boolean(b.closest('details:not([open])')),
                    }}));
                const cardScopedRefreshButtons = visibleRefreshButtons.filter(
                    b => ['What holds this card open', 'Late disposition facts', 'Card work actions', 'The queue — Screen 2, storm', 'Dispatch — pages, assignments and follow-ups'].includes(b.section)
                );
                const fullText = (document.querySelector('main.console')?.innerText || '').trim();
                return {{
                    url: window.location.pathname + window.location.search,
                    masthead: txt('.mast .meta'),
                    storm_text: txt('section.storm'),
                    storm_cards: stormCards,
                    storm_has_card: stormCards.some(c => (c.href || '').includes(cardId)),
                    storm_has_sibling: sibId ? stormCards.some(c => (c.href || '').includes(sibId)) : null,
                    dispatch_text: txt('section.dispatch'),
                    caseroom_text: txt('section.caseroom'),
                    holds_text: txt('section.holds[aria-label="What holds this card open"]'),
                    late_disposition_text: txt('section.holds[aria-label="Late disposition facts"]'),
                    card_work_actions_text: txt('section.holds[aria-label="Card work actions"]'),
                    ledger_text: txt('section.ledgrid'),
                    ledger_entries: ledgerEntries,
                    visible_refresh_buttons: visibleRefreshButtons,
                    card_scoped_refresh_buttons: cardScopedRefreshButtons,
                    full_console_text: fullText,
                }};
            }})()"""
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
        last_err: Exception | None = None
        for _ in range(20):
            if not self.profile_dir.exists():
                return
            try:
                shutil.rmtree(self.profile_dir)
                return
            except OSError as exc:
                last_err = exc
                time.sleep(0.1)
        if self.profile_dir.exists():
            raise RuntimeError(
                f"Failed to remove Chrome profile dir {self.profile_dir}: {last_err}"
            )


def _abstain_prompt(
    conn, card_id, step, card_so_far, *, taxonomy_release=None, graph_release=None
) -> str:
    return f"Fictional scripted prompt for {card_id} step {step}"


class O03O04HandoffBaselineTest(unittest.TestCase):
    evidence: dict = {}

    @classmethod
    def setUpClass(cls) -> None:
        cls._temp_dirs: list[pathlib.Path] = []
        cls._chrome_sessions: list[ChromeCdpSession] = []
        cls.evidence = {}

        # 1. Start live PG18 on SPINE_TEST_WORKER=5869 with real migrations.
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.app_dsn = make_conninfo(db_util.DSN, options="-c role=spine_app")
        cls.admin_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin_conn.close)
        cls.app_conn = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)

        # Verify spine_app role is NOSUPERUSER NOBYPASSRLS and FORCE RLS binds.
        with cls.app_conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            )
            role_row = cur.fetchone()
            assert role_row == ("spine_app", False, False), f"unexpected role: {role_row!r}"
            cur.execute(
                "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND c.relname IN "
                "('cards', 'assignment_states', 'event_staging', 'events') "
                "ORDER BY c.relname"
            )
            rls_rows = cur.fetchall()
            assert rls_rows == [
                ("assignment_states", True, True),
                ("cards", True, True),
                ("event_staging", True, True),
                ("events", True, True),
            ], f"FORCE RLS check failed: {rls_rows!r}"
        cls.evidence["pg_role_and_rls"] = {
            "role": list(role_row),
            "rls": [list(r) for r in rls_rows],
            "worker": db_util.WORKER,
            "port": db_util.PORT,
        }

        # 2. Seed fictional synthetic campus, seats, roles, and deterministic graph.
        with cls.admin_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, 'o03-o04-handoff-college', 'O03 O04 Handoff College', true)",
                (TENANT,),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
            seats = (
                (DISPATCH_SEAT, "Dispatch Desk"),
                (PERSON_SEAT, "Facilities Day"),
                (OWNING_DESK_SEAT, "Owning Desk"),
                (ALT_SEAT, "Facilities Night"),
                (SHIELD_SEAT, "Shield Officer"),
            )
            for handle, display_name in seats:
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
                    (TENANT, handle, display_name, PW),
                )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, %s, 'shield_officer', NULL, 'o03-o04-witness')",
                (TENANT, SHIELD_SEAT),
            )
            cur.execute(
                "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                "VALUES (%s, %s, 'approver', NULL, 'o03-o04-witness')",
                (TENANT, DISPATCH_SEAT),
            )

            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            ontology_release = cur.fetchone()[0]
            cur.execute(
                "SELECT release_id FROM spine.releases WHERE kind = 'taxonomy' "
                "ORDER BY ratified_at DESC LIMIT 1"
            )
            cls.taxonomy_release = cur.fetchone()[0]

            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'o03-o04-witness', '2026-11-24', "
                "'synthetic graph with unrouted gate asset and routed courtyard space')",
                (GRAPH_RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\": \"o03-o04-synthetic\"}')",
                (TENANT, GRAPH_RELEASE, ontology_release),
            )
            prov = '{"source_document": "o03-o04-plan-v0.pdf", "page": 1, "ingestion_run": "w-5869"}'
            for node_id, node_type, label, attrs in (
                (ASSET_UNROUTED, "asset", "Halvorsen Annex west courtyard gate", "{}"),
                (SPACE_ROUTED, "space", "East Courtyard Commons", "{}"),
                (
                    SEAT_NODE_OWNING,
                    "duty_seat",
                    "Owning Desk",
                    json.dumps({"contact": "owning-desk@example.edu", "phone": DESK_PHONE}),
                ),
                (
                    POLICY_NODE_STD,
                    "escalation_policy",
                    "Standard campus security SLA",
                    json.dumps({
                        "ack_minutes": {"emergency": 5, "urgent": 15, "normal": 120},
                        "sla_minutes": {"emergency": 30, "urgent": 240, "normal": 1440},
                    }),
                ),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance, attrs) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s::jsonb, %s::jsonb)",
                    (TENANT, GRAPH_RELEASE, ontology_release, node_id, node_type, label, prov, attrs),
                )
            # Only SPACE_ROUTED has a route_to edge; ASSET_UNROUTED intentionally has none
            # so `route_card()` lands cleanly in `routing_exception`.
            for edge_type, src, dst, attrs in (
                ("route_to", SPACE_ROUTED, SEAT_NODE_OWNING, json.dumps({"issue_class": ISSUE_CLASS})),
                ("governed_by", SEAT_NODE_OWNING, POLICY_NODE_STD, "{}"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                    "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s::jsonb, %s::jsonb)",
                    (TENANT, GRAPH_RELEASE, ontology_release, edge_type, src, dst, prov, attrs),
                )
            # Seed one fictional resident of SPACE_ROUTED for test_03's noticed sibling contrast.
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                "valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (
                    TENANT,
                    RESIDENT_REF,
                    SPACE_ROUTED,
                    DOMAIN_NOW - timedelta(days=30),
                    DOMAIN_NOW - timedelta(hours=1),
                    DOMAIN_NOW,
                ),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                "source, as_of, mirrored_at) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (
                    TENANT,
                    RESIDENT_REF,
                    RESIDENT_PHONE,
                    DOMAIN_NOW - timedelta(hours=1),
                    DOMAIN_NOW,
                ),
            )

        with cls.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))

        # 3. Build local synthetic RFC-3161 TSA for real worker.beat anchoring.
        tsa_dir = pathlib.Path(tempfile.mkdtemp(prefix="o03-o04-tsa-"))
        cls.addClassCleanup(shutil.rmtree, tsa_dir, True)
        _generate_local_tsa(str(tsa_dir), name="O03 O04 Synthetic TSA")
        cls.tsa_sign = staticmethod(local_tsa_signer(str(tsa_dir)))
        cls.tsa_ca_pem = (tsa_dir / "ca.crt").read_bytes()

        # 4. Build Vite SPA strictly into tempfile.mkdtemp() and mount on FastAPI.
        build_root, dist_dir = _build_spa_into_tempdir()
        cls.addClassCleanup(shutil.rmtree, build_root, True)
        cls.addClassCleanup(shutil.rmtree, dist_dir, True)

        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = TENANT
        os.environ["SPINE_SESSION_SECRET"] = "o03-o04-fictional-session-secret"

        from packages.spine.api import app as app_mod  # noqa: PLC0415

        cls.app = app_mod.app
        # Mount temp-built SPA on the real FastAPI app (never touching worktree web/dist).
        if not any(getattr(r, "name", None) == "console-assets" for r in cls.app.routes):
            app_mod.mount_console(cls.app, dist_dir)

        port = _free_loopback_port()
        cls.server = _LoopbackServer(cls.app, port)
        cls.server.start()
        cls.base_url = cls.server.base_url

    @classmethod
    def tearDownClass(cls) -> None:
        evidence_path = os.environ.get("O03_O04_EVIDENCE_OUT")
        if evidence_path:
            pathlib.Path(evidence_path).write_text(
                json.dumps(cls.evidence, indent=2, default=str),
                encoding="utf-8",
            )
        for sess in list(cls._chrome_sessions):
            try:
                sess.close()
            except Exception:
                pass
        cls._chrome_sessions.clear()
        if hasattr(cls, "server"):
            cls.server.stop()
        for td in list(cls._temp_dirs):
            for _ in range(20):
                if not td.exists():
                    break
                try:
                    shutil.rmtree(td)
                    break
                except OSError:
                    time.sleep(0.1)
        cls._temp_dirs.clear()

    def _new_chrome(self) -> ChromeCdpSession:
        sess = ChromeCdpSession(self.base_url)
        self._chrome_sessions.append(sess)
        self.addCleanup(sess.close)
        return sess

    def _api_client(self, handle: str | None = None) -> httpx.Client:
        client = httpx.Client(base_url=self.base_url, timeout=15.0)
        self.addCleanup(client.close)
        if handle is not None:
            r = client.post(
                "/api/console/session/login",
                json={"handle": handle, "password": PW},
            )
            self.assertEqual(r.status_code, 200, f"login failed for {handle}: {r.text}")
        return client

    def _beat(self, *, abstain_understanding: bool = False) -> dict:
        und = None
        if abstain_understanding:
            und = worker.Understanding(
                call=lambda step, prompt, on_progress: Abstained(cause="low_confidence"),
                prompts_for=_abstain_prompt,
                model_for=lambda step: ("fictional-abstain-stub", "v0"),
                taxonomy_release=self.taxonomy_release,
                window_at=WINDOW_BUSINESS,
                health=DbProviderHealth(lambda: psycopg.connect(self.app_dsn, autocommit=True)),
            )
        out = worker.beat(
            self.app_conn,
            tenant_id=TENANT,
            understanding=und,
            sign=self.tsa_sign,
            window_at=WINDOW_BUSINESS,
            now=DOMAIN_NOW,
            trusted_ca_pem=self.tsa_ca_pem,
        )
        self.assertEqual(out["errors"], {}, f"worker.beat reported organ errors: {out}")
        return out

    def _db_card_snapshot(self, card_id: str) -> dict:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
            cur.execute(
                "SELECT base, resolve, protect, overlay, prior_terminal, stale_pending "
                "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card_id),
            )
            crow = cur.fetchone()
            self.assertIsNotNone(crow, f"card {card_id} missing in spine.cards")
            card = {
                "base": crow[0],
                "resolve": crow[1],
                "protect": crow[2],
                "overlay": crow[3],
                "prior_terminal": crow[4],
                "stale_pending": crow[5],
            }
            cur.execute(
                "SELECT assignment_id::text, state, assignee_ref, assigned_by, "
                "assigned_at, ack_deadline, acknowledged_at, acknowledged_by "
                "FROM spine.assignment_states WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY assigned_at, assignment_id",
                (TENANT, card_id),
            )
            assignments = [
                {
                    "assignment_id": r[0],
                    "state": r[1],
                    "assignee_ref": r[2],
                    "assigned_by": r[3],
                    "assigned_at": r[4].isoformat() if r[4] else None,
                    "ack_deadline": r[5].isoformat() if r[5] else None,
                    "acknowledged_at": r[6].isoformat() if r[6] else None,
                    "acknowledged_by": r[7],
                }
                for r in cur.fetchall()
            ]
            cur.execute(
                "SELECT staging_seq, literal, folded, payload "
                "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY staging_seq",
                (TENANT, card_id),
            )
            staging = [
                {"staging_seq": r[0], "literal": r[1], "folded": r[2], "payload": r[3]}
                for r in cur.fetchall()
            ]
            cur.execute(
                "SELECT seq, event_id::text, literal, actor_type, actor_ref, payload "
                "FROM spine.events WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY seq",
                (TENANT, card_id),
            )
            events = [
                {
                    "seq": r[0],
                    "event_id": r[1],
                    "literal": r[2],
                    "actor_type": r[3],
                    "actor_ref": r[4],
                    "payload": r[5],
                }
                for r in cur.fetchall()
            ]
            cur.execute(
                "SELECT audience_idx, status, discharged_by "
                "FROM spine.audiences WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY audience_idx",
                (TENANT, card_id),
            )
            audiences = [
                {"audience_idx": r[0], "status": r[1], "discharged_by": r[2]}
                for r in cur.fetchall()
            ]
            cur.execute(
                "SELECT notice_id::text, audience_idx, state, owner_ref "
                "FROM spine.notices WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at, notice_id",
                (TENANT, card_id),
            )
            notices = [
                {"notice_id": r[0], "audience_idx": r[1], "state": r[2], "owner_ref": r[3]}
                for r in cur.fetchall()
            ]
            cur.execute(
                "SELECT wo_id::text, state, abandoned "
                "FROM spine.work_orders WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at, wo_id",
                (TENANT, card_id),
            )
            work_orders = [
                {"wo_id": r[0], "state": r[1], "abandoned": r[2]}
                for r in cur.fetchall()
            ]
        return {
            "card": card,
            "assignments": assignments,
            "staging": staging,
            "events": events,
            "audiences": audiences,
            "notices": notices,
            "work_orders": work_orders,
        }

    def _api_card_reads(self, client: httpx.Client, card_id: str) -> dict:
        out = {}
        for name, path in (
            ("queue", "/api/console/queue"),
            ("dispatch", "/api/console/dispatch"),
            ("evidence", f"/api/console/cards/{card_id}/evidence"),
            ("ledger", f"/api/console/cards/{card_id}/ledger"),
            ("notices", f"/api/console/cards/{card_id}/notices"),
            ("holds", f"/api/console/cards/{card_id}/holds"),
            ("late_disposition", f"/api/console/cards/{card_id}/late-disposition"),
        ):
            r = client.get(path)
            body = r.json()
            if name == "queue" and r.status_code == 200:
                row = next((x for x in body["rows"] if x["card_id"] == card_id), None)
                out[name] = {
                    "status": r.status_code,
                    "total": body["total"],
                    "card_row": row,
                    "all_card_ids": [x["card_id"] for x in body["rows"]],
                }
            else:
                out[name] = {"status": r.status_code, "body": body}
        return out

    def _create_report(self, content_text: str, reporter_ref: str) -> str:
        anon = self._api_client(None)
        r = anon.post(
            "/api/reports",
            json={"content_text": content_text, "reporter_ref": reporter_ref},
        )
        self.assertEqual(r.status_code, 200, f"POST /api/reports failed: {r.text}")
        body = r.json()
        self.assertEqual(body["disposition"], "admitted")
        self.assertFalse(body["emergency_redirect"])
        return body["card_id"]

    def _create_routing_exception_card(
        self,
        *,
        content_text: str,
        reporter_ref: str,
        ratify_reason: str,
    ) -> str:
        """Create a real routing_exception card carrying NO notice through
        supported routes: POST /api/reports -> worker.beat (abstain) ->
        POST /api/console/cards/{id}/ratify -> worker.beat (route_exception + fold)."""
        card_id = self._create_report(content_text, reporter_ref)
        self._beat(abstain_understanding=True)
        snap_triage = self._db_card_snapshot(card_id)
        self.assertEqual(snap_triage["card"]["base"], "triage_review")

        dispatcher = self._api_client(DISPATCH_SEAT)
        r_rat = dispatcher.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": ISSUE_CLASS,
                "entity_ref": ASSET_UNROUTED,
                "urgency": "routine",
                "safety_adjacent": False,
                "reason": ratify_reason,
            },
        )
        self.assertEqual(r_rat.status_code, 200, f"ratify failed: {r_rat.text}")
        # Beat 1 folds claim.ratified and runs organ('ratified') -> routing_exception.
        self._beat(abstain_understanding=False)
        # Beat 2 folds route.exception into spine.events (anchored with local TSA).
        self._beat(abstain_understanding=False)

        snap = self._db_card_snapshot(card_id)
        self.assertEqual(snap["card"]["base"], "routing_exception")
        self.assertEqual(snap["card"]["resolve"], "none")
        self.assertEqual(snap["card"]["protect"], "none")
        self.assertEqual(snap["card"]["overlay"], "none")
        self.assertEqual(snap["audiences"], [])
        self.assertEqual(snap["notices"], [])
        self.assertIn("route.exception", [e["literal"] for e in snap["events"]])
        return card_id

    def _create_noticed_active_card(
        self,
        *,
        content_text: str,
        reporter_ref: str,
        ratify_reason: str,
    ) -> str:
        """Create an ordinary active sibling card WITH an operator-visible drafted notice
        via supported POST /api/reports -> abstain beat -> POST /ratify (routed space) -> beat."""
        card_id = self._create_report(content_text, reporter_ref)
        self._beat(abstain_understanding=True)
        dispatcher = self._api_client(DISPATCH_SEAT)
        r_rat = dispatcher.post(
            f"/api/console/cards/{card_id}/ratify",
            json={
                "issue_class": ISSUE_CLASS,
                "entity_ref": SPACE_ROUTED,
                "urgency": "routine",
                "safety_adjacent": False,
                "reason": ratify_reason,
            },
        )
        self.assertEqual(r_rat.status_code, 200, f"ratify noticed card failed: {r_rat.text}")
        self._beat(abstain_understanding=False)
        self._beat(abstain_understanding=False)
        snap = self._db_card_snapshot(card_id)
        self.assertEqual(snap["card"]["base"], "active")
        self.assertEqual(snap["card"]["resolve"], "owner_assigned")
        self.assertEqual(len(snap["audiences"]), 1)
        self.assertEqual(len(snap["notices"]), 1)
        return card_id

    # ── Test 1 ───────────────────────────────────────────────────────────────
    def test_01_o03_routing_exception_assign_accept_then_choose_owning_desk_no_notice_chrome(self):
        c1 = self._create_routing_exception_card(
            content_text="Halvorsen Annex west courtyard gate latch sticks and fails to close.",
            reporter_ref=REPORTER_1,
            ratify_reason="Verified west courtyard gate hardware report; route for desk.",
        )
        c2 = self._create_report(
            content_text="East Library second floor study lamp flickers intermittently.",
            reporter_ref=REPORTER_2,
        )
        self.assertEqual(self._db_card_snapshot(c2)["card"]["base"], "received")

        dispatch_api = self._api_client(DISPATCH_SEAT)
        person_api = self._api_client(PERSON_SEAT)

        # ── Step A: Dispatcher assigns Case 1 to facilities-day in live Chrome 159 ──
        chrome_disp = self._new_chrome()
        chrome_disp.sign_in(DISPATCH_SEAT, PW, "Dispatch Desk")
        chrome_disp.wait_for(
            f"document.querySelector('section.storm').innerText.includes({json.dumps(c1)}) "
            f"&& document.querySelector('section.storm').innerText.includes({json.dumps(c2)})",
            desc="both Case 1 and Sibling Case 2 visible in Storm",
        )
        chrome_disp.clear_network_log()
        chrome_disp.type_into("document.getElementById('assign-card')", c1, desc="assign-card")
        chrome_disp.type_into("document.getElementById('assign-seat')", PERSON_SEAT, desc="assign-seat")
        chrome_disp.type_into("document.getElementById('assign-mins')", "30", desc="assign-mins")
        step_a_clicks = chrome_disp.hold_and_confirm(
            """(() => [...document.querySelectorAll('section.dispatch button.signhold')]
                .find(b => b.textContent.includes('Hold to assign the case')) || null)()""",
            desc="assign Case 1",
        )
        chrome_disp.wait_for(
            f"""(() => {{
                const d = document.querySelector('section.dispatch');
                return Boolean(d && d.textContent.includes({json.dumps(c1)}) && d.textContent.includes('assigned · unacknowledged'));
            }})()""",
            desc="Case 1 appears in Dispatch after assign",
        )
        chrome_disp.drain_events()
        assign_posts = [
            e for e in chrome_disp.network_responses
            if e["method"] == "POST" and f"/api/console/cards/{c1}/assign" in e["url"]
        ]
        self.assertEqual(len(assign_posts), 1, f"expected 1 POST /assign, saw {assign_posts}")
        self.assertEqual(assign_posts[0]["status"], 200)

        api_after_a = self._api_card_reads(dispatch_api, c1)
        db_after_a = self._db_card_snapshot(c1)
        self.assertEqual(api_after_a["dispatch"]["status"], 200)
        asgn_rows = [
            a for a in api_after_a["dispatch"]["body"]["assignments"] if a["card_id"] == c1
        ]
        self.assertEqual(len(asgn_rows), 1)
        asgn_id = asgn_rows[0]["assignment_id"]
        self.assertEqual(asgn_rows[0]["assignee_ref"], PERSON_SEAT)
        self.assertEqual(api_after_a["notices"]["status"], 404)
        self.assertEqual(api_after_a["notices"]["body"]["detail"], FLAT_MISS_NOTICE)
        self.assertEqual(db_after_a["card"]["base"], "routing_exception")
        self.assertEqual(db_after_a["card"]["resolve"], "none")
        self.assertEqual(len(db_after_a["assignments"]), 1)
        self.assertEqual(db_after_a["assignments"][0]["state"], "assigned")
        self.assertEqual(db_after_a["assignments"][0]["assignee_ref"], PERSON_SEAT)
        self.assertEqual(db_after_a["assignments"][0]["assigned_by"], DISPATCH_SEAT)
        self.assertIsNone(db_after_a["assignments"][0]["acknowledged_at"])
        staged_unfolded_a = [s["literal"] for s in db_after_a["staging"] if not s["folded"]]
        self.assertIn("assign.assigned", staged_unfolded_a)
        self.assertNotIn("assign.assigned", [e["literal"] for e in db_after_a["events"]])

        # ── Step B: Named Person facilities-day accepts in fresh Chrome 159 session ──
        chrome_person = self._new_chrome()
        chrome_person.sign_in(PERSON_SEAT, PW, "Facilities Day")
        chrome_person.wait_for(
            f"Boolean(document.getElementById('ack-assignment-{asgn_id}'))",
            desc=f"assignee ack button for {asgn_id}",
        )
        chrome_person.clear_network_log()
        step_b_clicks = chrome_person.hold_and_confirm(
            f"document.getElementById('ack-assignment-{asgn_id}')",
            desc="acknowledge assignment",
        )
        chrome_person.wait_for(
            f"""(() => {{
                const d = document.querySelector('section.dispatch');
                return Boolean(d && !document.getElementById('ack-assignment-{asgn_id}') && !d.textContent.includes({json.dumps(c1)}));
            }})()""",
            desc="Case 1 disappears from Dispatch after acknowledge",
        )
        chrome_person.drain_events()
        ack_posts = [
            e for e in chrome_person.network_responses
            if e["method"] == "POST" and f"/api/console/assignments/{asgn_id}/acknowledge" in e["url"]
        ]
        self.assertEqual(len(ack_posts), 1, f"expected 1 POST /acknowledge, saw {ack_posts}")
        self.assertEqual(ack_posts[0]["status"], 200)

        api_after_b = self._api_card_reads(person_api, c1)
        db_after_b = self._db_card_snapshot(c1)
        dispatch_dom_b = chrome_person.eval_js("document.querySelector('section.dispatch').innerText")
        self.assertEqual(
            [a for a in api_after_b["dispatch"]["body"]["assignments"] if a["card_id"] == c1],
            [],
        )
        self.assertNotIn(c1, dispatch_dom_b)
        self.assertEqual(db_after_b["assignments"][0]["state"], "assignee_acknowledged")
        self.assertEqual(db_after_b["assignments"][0]["acknowledged_by"], PERSON_SEAT)
        self.assertIsNotNone(db_after_b["assignments"][0]["acknowledged_at"])
        self.assertEqual(db_after_b["card"]["base"], "routing_exception")
        self.assertEqual(db_after_b["card"]["resolve"], "none")
        staged_unfolded_b = [s["literal"] for s in db_after_b["staging"] if not s["folded"]]
        self.assertIn("assign.assigned", staged_unfolded_b)
        self.assertIn("assign.acknowledged", staged_unfolded_b)
        self.assertNotIn("assign.acknowledged", [e["literal"] for e in db_after_b["events"]])

        # ── Step C: Dispatcher opens Case 1 and chooses owning-desk via CardWorkActions ──
        chrome_disp.open_card_from_storm(c1)
        chrome_disp.wait_card_panels_settled(c1)

        rendered_guidance = chrome_disp.eval_js(
            """(() => {
                const cards = [...document.querySelectorAll('section.holds[aria-label="Card work actions"] .esc')];
                const mr = cards.find(el => (el.querySelector('.escwho')?.textContent || '').trim() === 'Manual route override');
                return mr ? (mr.querySelector('.escmeta')?.textContent || '').trim() : null;
            })()"""
        )
        self.assertEqual(rendered_guidance, CARD_WORK_MANUAL_ROUTE_COPY)

        override_reason = (
            "Assigned courtyard gate ownership to owning-desk after facilities-day accepted field work."
        )
        chrome_disp.clear_network_log()
        owner_input_js = """(() => {
            const mr = [...document.querySelectorAll('section.holds[aria-label="Card work actions"] .esc')]
                .find(el => (el.querySelector('.escwho')?.textContent || '').trim() === 'Manual route override');
            return mr ? mr.querySelectorAll('input.reasonin')[0] : null;
        })()"""
        reason_input_js = """(() => {
            const mr = [...document.querySelectorAll('section.holds[aria-label="Card work actions"] .esc')]
                .find(el => (el.querySelector('.escwho')?.textContent || '').trim() === 'Manual route override');
            return mr ? mr.querySelectorAll('input.reasonin')[1] : null;
        })()"""
        route_btn_js = """(() => {
            const mr = [...document.querySelectorAll('section.holds[aria-label="Card work actions"] .esc')]
                .find(el => (el.querySelector('.escwho')?.textContent || '').trim() === 'Manual route override');
            return mr ? mr.querySelector('button.signhold') : null;
        })()"""

        chrome_disp.type_into(owner_input_js, OWNING_DESK_SEAT, desc="Manual route owner_ref")
        chrome_disp.type_into(reason_input_js, override_reason, desc="Manual route reason")
        step_c_clicks = chrome_disp.hold_and_confirm(route_btn_js, desc="manual route override")

        chrome_disp.wait_for(
            f"""(() => {{
                const s = document.querySelector('section.holds[aria-label="Card work actions"] p[role="status"]');
                return Boolean(s && s.textContent.includes('Manual route override recorded for card {c1}.'));
            }})()""",
            desc="CardWorkActions override status banner",
        )
        chrome_disp.drain_events()
        route_posts = [
            e for e in chrome_disp.network_responses
            if e["method"] == "POST" and f"/api/console/cards/{c1}/route" in e["url"]
        ]
        self.assertEqual(len(route_posts), 1, f"expected 1 POST /route, saw {route_posts}")
        # Contradicting CardWorkActions.tsx:585 ("refused if work is already acknowledged"),
        # POST /route succeeds HTTP 200.
        self.assertEqual(route_posts[0]["status"], 200)
        self.assertEqual(chrome_disp.eval_js(f"({owner_input_js}).value"), "")
        self.assertEqual(chrome_disp.eval_js(f"({reason_input_js}).value"), "")

        # Same-tab Storm check before reload: Storm has no useActed subscription, so it
        # still displays routing_exception until page reload.
        dom_c_before_reload = chrome_disp.snapshot_console_dom(c1, sibling_card_id=c2)
        c1_storm_before_reload = next(
            row["text"] for row in dom_c_before_reload["storm_cards"] if c1 in (row["href"] or "")
        )
        self.assertIn("routing_exception", c1_storm_before_reload)

        api_after_c = self._api_card_reads(dispatch_api, c1)
        db_after_c = self._db_card_snapshot(c1)
        db_c2_after_c = self._db_card_snapshot(c2)

        # Layer 2 API facts after Step C (pre-fold):
        self.assertEqual(api_after_c["queue"]["card_row"]["base"], "active")
        self.assertEqual(api_after_c["queue"]["card_row"]["resolve"], "acknowledged")
        self.assertEqual(api_after_c["queue"]["card_row"]["protect"], "impact_assessing")
        self.assertEqual(api_after_c["notices"]["status"], 404)
        self.assertEqual(api_after_c["holds"]["status"], 200)
        self.assertEqual(api_after_c["holds"]["body"]["unserved"], [])
        self.assertEqual(api_after_c["holds"]["body"]["in_flight"], [])
        self.assertEqual(api_after_c["late_disposition"]["status"], 200)
        self.assertEqual(api_after_c["late_disposition"]["body"]["base"], "active")
        self.assertTrue(api_after_c["late_disposition"]["body"]["applicable"])
        self.assertEqual(api_after_c["late_disposition"]["body"]["audiences"], [])

        # Layer 3 PG18 persistence after Step C:
        # route/apply.py::override() -> _advance_resolution_if_acknowledged() ->
        # assign/store.py::_open_resolution() -> commit_action("resolve_ack") moves
        # spine.cards atomically to ('active', 'acknowledged', 'impact_assessing').
        self.assertEqual(db_after_c["card"]["base"], "active")
        self.assertEqual(db_after_c["card"]["resolve"], "acknowledged")
        self.assertEqual(db_after_c["card"]["protect"], "impact_assessing")
        self.assertEqual(db_after_c["assignments"][0]["state"], "assignee_acknowledged")
        self.assertEqual(db_after_c["assignments"][0]["assignee_ref"], PERSON_SEAT)
        self.assertEqual(db_after_c["assignments"][0]["acknowledged_by"], PERSON_SEAT)
        self.assertEqual(db_after_c["audiences"], [])
        self.assertEqual(db_after_c["notices"], [])
        staged_unfolded_c = [
            (s["literal"], s["payload"]) for s in db_after_c["staging"] if not s["folded"]
        ]
        self.assertEqual(
            [lit for lit, _ in staged_unfolded_c],
            ["assign.assigned", "assign.acknowledged", "route.resolved"],
        )
        route_payload = staged_unfolded_c[2][1]
        self.assertEqual(route_payload["owner_ref"], OWNING_DESK_SEAT)
        self.assertEqual(route_payload["override_reason"], override_reason)
        self.assertEqual(route_payload["overrides"], "routing_exception")
        self.assertEqual(route_payload["_actor"], {"type": "human", "ref": DISPATCH_SEAT})
        self.assertEqual(db_c2_after_c["card"]["base"], "received")

        self.evidence["test_01"] = {
            "c1": c1,
            "c2": c2,
            "assignment_id": asgn_id,
            "rendered_manual_route_copy": rendered_guidance,
            "step_a": {
                "clicks": step_a_clicks,
                "network_post": assign_posts[0],
                "db_card": db_after_a["card"],
                "db_assignment": db_after_a["assignments"][0],
                "unfolded_staging": staged_unfolded_a,
            },
            "step_b": {
                "clicks": step_b_clicks,
                "network_post": ack_posts[0],
                "dispatch_api_assignments_for_c1": [],
                "db_card": db_after_b["card"],
                "db_assignment": db_after_b["assignments"][0],
                "unfolded_staging": staged_unfolded_b,
            },
            "step_c": {
                "clicks": step_c_clicks,
                "network_post": route_posts[0],
                "same_tab_storm_before_reload": c1_storm_before_reload,
                "api_queue_row": api_after_c["queue"]["card_row"],
                "api_notices": api_after_c["notices"],
                "api_holds": api_after_c["holds"]["body"],
                "api_late_disposition": api_after_c["late_disposition"]["body"],
                "db_card": db_after_c["card"],
                "db_assignment": db_after_c["assignments"][0],
                "unfolded_staging": [lit for lit, _ in staged_unfolded_c],
            },
        }

    # ── Test 2 ───────────────────────────────────────────────────────────────
    def test_02_independent_verification_on_return_and_refresh_with_sibling_case_in_view_chrome(self):
        c1 = self._create_routing_exception_card(
            content_text="South stairwell handrail bracket loose near Halvorsen Annex entry.",
            reporter_ref=REPORTER_1,
            ratify_reason="Verified south stairwell handrail report; route for desk.",
        )
        c2 = self._create_report(
            content_text="North quad bench slat cracked beside Maple Hall walkway.",
            reporter_ref=REPORTER_2,
        )
        override_reason = (
            "Placed stairwell handrail case on owning-desk; facilities-day accepted work."
        )

        # Complete assign -> ack -> manual route override via supported routes (staged, unfolded).
        disp_api = self._api_client(DISPATCH_SEAT)
        person_api = self._api_client(PERSON_SEAT)
        owner_api = self._api_client(OWNING_DESK_SEAT)

        r_asgn = disp_api.post(
            f"/api/console/cards/{c1}/assign",
            json={"assignee_ref": PERSON_SEAT, "ack_minutes": 30},
        )
        self.assertEqual(r_asgn.status_code, 200, r_asgn.text)
        asgn_id = r_asgn.json()["assignment_id"]
        r_ack = person_api.post(f"/api/console/assignments/{asgn_id}/acknowledge", json={})
        self.assertEqual(r_ack.status_code, 200, r_ack.text)
        r_route = disp_api.post(
            f"/api/console/cards/{c1}/route",
            json={"owner_ref": OWNING_DESK_SEAT, "reason": override_reason},
        )
        self.assertEqual(r_route.status_code, 200, r_route.text)

        def inspect_seat(handle: str, display: str, api_client: httpx.Client, phase: str) -> dict:
            chrome = self._new_chrome()
            chrome.sign_in(handle, PW, display)
            # Open Sibling Case 2 first, then return to Case 1, then full Page.reload().
            chrome.open_card_from_storm(c2)
            chrome.wait_card_panels_settled(c2)
            dom_on_c2 = chrome.snapshot_console_dom(c2, sibling_card_id=c1)
            self.assertIn(c2, dom_on_c2["url"])

            chrome.open_card_from_storm(c1)
            chrome.wait_card_panels_settled(c1)
            dom_return = chrome.snapshot_console_dom(c1, sibling_card_id=c2)

            chrome.reload()
            chrome.wait_card_panels_settled(c1)
            dom_reloaded = chrome.snapshot_console_dom(c1, sibling_card_id=c2)
            api_reads = self._api_card_reads(api_client, c1)

            return {
                "seat": handle,
                "phase": phase,
                "dom_return": dom_return,
                "dom_reloaded": dom_reloaded,
                "api": api_reads,
            }

        # ── Phase 1: BEFORE worker.beat (staged-only in spine.event_staging) ──
        db_before_fold = self._db_card_snapshot(c1)
        self.assertEqual(
            [s["literal"] for s in db_before_fold["staging"] if not s["folded"]],
            ["assign.assigned", "assign.acknowledged", "route.resolved"],
        )
        self.assertNotIn("route.resolved", [e["literal"] for e in db_before_fold["events"]])

        before_results = {}
        for handle, display, client in (
            (PERSON_SEAT, "Facilities Day", person_api),
            (OWNING_DESK_SEAT, "Owning Desk", owner_api),
            (DISPATCH_SEAT, "Dispatch Desk", disp_api),
        ):
            res = inspect_seat(handle, display, client, "before_fold")
            before_results[handle] = res
            dom = res["dom_reloaded"]
            api = res["api"]

            # Sibling Case 2 remains visible & distinct as `received` in Storm.
            self.assertTrue(dom["storm_has_card"])
            self.assertTrue(dom["storm_has_sibling"])
            c1_row_txt = next(r["text"] for r in dom["storm_cards"] if c1 in (r["href"] or ""))
            c2_row_txt = next(r["text"] for r in dom["storm_cards"] if c2 in (r["href"] or ""))
            self.assertIn("active", c1_row_txt)
            self.assertIn("received", c2_row_txt)

            # No card-scoped in-page Refresh button exists on Storm/Dispatch/Holds/LateDisposition/CWA/Ledger.
            self.assertEqual(dom["card_scoped_refresh_buttons"], [])

            # API carries resolve='acknowledged' in queue, but live DOM never renders it.
            self.assertEqual(api["queue"]["card_row"]["base"], "active")
            self.assertEqual(api["queue"]["card_row"]["resolve"], "acknowledged")
            self.assertNotIn("acknowledged", c1_row_txt)

            # Before fold: NONE of assign.assigned / assign.acknowledged / route.resolved
            # appears in GET /ledger or Ledger DOM!
            ledger_literals_api = [e["literal"] for e in api["ledger"]["body"]["entries"]]
            ledger_headlines_dom = [e["headline"] for e in dom["ledger_entries"]]
            for staged_lit in ("assign.assigned", "assign.acknowledged", "route.resolved"):
                self.assertNotIn(staged_lit, ledger_literals_api)
                self.assertNotIn(staged_lit, ledger_headlines_dom)

            # Before fold: neither owning-desk nor override_reason nor facilities-day acceptance
            # appears in CaseRoom/Holds/LateDisposition/Ledger/Dispatch DOM!
            self.assertNotIn(c1, dom["dispatch_text"])
            self.assertNotIn(OWNING_DESK_SEAT, dom["ledger_text"])
            self.assertNotIn(override_reason, dom["full_console_text"])
            self.assertNotIn(OWNING_DESK_SEAT, dom["caseroom_text"])
            self.assertNotIn(OWNING_DESK_SEAT, dom["holds_text"])
            self.assertNotIn(OWNING_DESK_SEAT, dom["late_disposition_text"])

            # No-notice verification surface:
            # CaseRoom receives 404 flat miss (deliberately ambiguous vs missing/other campus).
            self.assertEqual(api["notices"]["status"], 404)
            self.assertIn("✕ no case", dom["caseroom_text"])
            self.assertIn(FLAT_MISS_NOTICE, dom["caseroom_text"])
            self.assertIn("Nothing holds this card open", dom["holds_text"])
            self.assertIn("No audience rows recorded.", dom["late_disposition_text"])

        # ── Phase 2: AFTER worker.beat (folded into spine.events + local TSA anchored) ──
        beat_out = self._beat(abstain_understanding=False)
        db_after_fold = self._db_card_snapshot(c1)
        db_c2_after_fold = self._db_card_snapshot(c2)
        self.assertEqual(db_c2_after_fold["card"]["base"], "received")
        folded_literals = [e["literal"] for e in db_after_fold["events"]]
        for lit in ("report.received", "understand.abstained", "claim.ratified",
                    "route.exception", "assign.assigned", "assign.acknowledged", "route.resolved"):
            self.assertIn(lit, folded_literals)

        after_results = {}
        for handle, display, client in (
            (PERSON_SEAT, "Facilities Day", person_api),
            (OWNING_DESK_SEAT, "Owning Desk", owner_api),
            (DISPATCH_SEAT, "Dispatch Desk", disp_api),
        ):
            res = inspect_seat(handle, display, client, "after_fold")
            after_results[handle] = res
            dom = res["dom_reloaded"]
            api = res["api"]

            # Sibling Case 2 remains unaffected and distinct.
            self.assertTrue(dom["storm_has_card"])
            self.assertTrue(dom["storm_has_sibling"])
            c2_row_txt = next(r["text"] for r in dom["storm_cards"] if c2 in (r["href"] or ""))
            self.assertIn("received", c2_row_txt)

            # After fold: Ledger API & DOM now show assign.assigned, assign.acknowledged, route.resolved!
            api_entries = api["ledger"]["body"]["entries"]
            by_lit = {e["literal"]: e for e in api_entries}
            self.assertIn("assign.assigned", by_lit)
            self.assertIn("assign.acknowledged", by_lit)
            self.assertIn("route.resolved", by_lit)
            self.assertEqual(by_lit["assign.assigned"]["actor_ref"], DISPATCH_SEAT)
            self.assertEqual(by_lit["assign.acknowledged"]["actor_ref"], PERSON_SEAT)
            self.assertEqual(by_lit["route.resolved"]["actor_ref"], DISPATCH_SEAT)
            # Ledger API carries payload_keys only, NEVER values:
            self.assertEqual(
                by_lit["route.resolved"]["payload_keys"],
                ["override_reason", "overrides", "owner_ref"],
            )
            self.assertNotIn(OWNING_DESK_SEAT, json.dumps(api["ledger"]["body"]))
            self.assertNotIn(override_reason, json.dumps(api["ledger"]["body"]))

            dom_by_head = {e["headline"]: e for e in dom["ledger_entries"]}
            self.assertIn("assign.assigned", dom_by_head)
            self.assertIn("assign.acknowledged", dom_by_head)
            self.assertIn("route.resolved", dom_by_head)
            self.assertIn(DISPATCH_SEAT, dom_by_head["assign.assigned"]["who"])
            self.assertIn(PERSON_SEAT, dom_by_head["assign.acknowledged"]["who"])
            self.assertIn(DISPATCH_SEAT, dom_by_head["route.resolved"]["who"])

            # CRITICAL EMPIRICAL FINDING: Even AFTER fold + Reload, NEITHER `owning-desk`
            # NOR `override_reason` NOR `resolve='acknowledged'` is rendered ANYWHERE in
            # CaseRoom, Holds, LateDisposition, Storm, Dispatch, or Ledger DOM!
            # (Note: when signed in as owning-desk, owning-desk's own display name "Owning Desk"
            # appears in the masthead/button small text, NOT as the card's chosen owner_ref
            # `owning-desk` in CaseRoom/Holds/LateDisposition/Storm/Ledger.)
            self.assertNotIn(OWNING_DESK_SEAT, dom["ledger_text"])
            self.assertNotIn(OWNING_DESK_SEAT, dom["caseroom_text"])
            self.assertNotIn(OWNING_DESK_SEAT, dom["holds_text"])
            self.assertNotIn(OWNING_DESK_SEAT, dom["late_disposition_text"])
            self.assertNotIn(OWNING_DESK_SEAT, dom["storm_text"])
            self.assertNotIn(override_reason, dom["full_console_text"])
            self.assertNotIn("owner_ref", dom["ledger_text"])
            self.assertNotIn("override_reason", dom["ledger_text"])

        # Contrast (after all 3 seats' clean console reads are verified): downloadable
        # offline proof export (`GET /export`) DOES contain full verbatim payloads once folded!
        export_contrast = {}
        for handle, client in (
            (PERSON_SEAT, person_api),
            (OWNING_DESK_SEAT, owner_api),
            (DISPATCH_SEAT, disp_api),
        ):
            r_exp = client.get(f"/api/console/cards/{c1}/export")
            self.assertEqual(r_exp.status_code, 200)
            exp_card_events = [
                {
                    "seq": e["seq"],
                    "literal": e["literal"],
                    "actor_type": e["actor_type"],
                    "actor_ref": e["actor_ref"],
                    "payload": e["payload"],
                }
                for e in r_exp.json()["events"]
                if e.get("card_id") == c1
            ]
            exp_route = next(e for e in exp_card_events if e["literal"] == "route.resolved")
            self.assertEqual(exp_route["payload"]["owner_ref"], OWNING_DESK_SEAT)
            self.assertEqual(exp_route["payload"]["override_reason"], override_reason)
            export_contrast[handle] = {
                "status": r_exp.status_code,
                "route_resolved_payload": exp_route["payload"],
            }

        self.evidence["test_02"] = {
            "c1": c1,
            "c2": c2,
            "assignment_id": asgn_id,
            "beat_out": beat_out,
            "db_before_fold": {
                "card": db_before_fold["card"],
                "unfolded": [s["literal"] for s in db_before_fold["staging"] if not s["folded"]],
                "folded": [e["literal"] for e in db_before_fold["events"]],
                "work_orders": db_before_fold["work_orders"],
            },
            "db_after_fold": {
                "card": db_after_fold["card"],
                "unfolded": [s["literal"] for s in db_after_fold["staging"] if not s["folded"]],
                "folded": [e["literal"] for e in db_after_fold["events"]],
                "work_orders": db_after_fold["work_orders"],
            },
            "before_fold": {
                k: {
                    "ledger_entries_dom": v["dom_reloaded"]["ledger_entries"],
                    "caseroom_text": v["dom_reloaded"]["caseroom_text"],
                    "holds_text": v["dom_reloaded"]["holds_text"],
                    "late_disposition_text": v["dom_reloaded"]["late_disposition_text"],
                    "dispatch_text": v["dom_reloaded"]["dispatch_text"],
                    "storm_cards": v["dom_reloaded"]["storm_cards"],
                    "visible_refresh_buttons": v["dom_reloaded"]["visible_refresh_buttons"],
                    "api_queue_row": v["api"]["queue"]["card_row"],
                    "api_notices_status": v["api"]["notices"]["status"],
                    "api_ledger_literals": [e["literal"] for e in v["api"]["ledger"]["body"]["entries"]],
                }
                for k, v in before_results.items()
            },
            "after_fold": {
                k: {
                    "ledger_entries_dom": v["dom_reloaded"]["ledger_entries"],
                    "caseroom_text": v["dom_reloaded"]["caseroom_text"],
                    "holds_text": v["dom_reloaded"]["holds_text"],
                    "late_disposition_text": v["dom_reloaded"]["late_disposition_text"],
                    "dispatch_text": v["dom_reloaded"]["dispatch_text"],
                    "storm_cards": v["dom_reloaded"]["storm_cards"],
                    "api_queue_row": v["api"]["queue"]["card_row"],
                    "api_ledger_entries": v["api"]["ledger"]["body"]["entries"],
                }
                for k, v in after_results.items()
            },
            "export_contrast": export_contrast,
        }

    # ── Test 3 ───────────────────────────────────────────────────────────────
    def test_03_reverse_order_choose_owning_desk_first_then_assign_and_accept_plus_noticed_sibling_contrast(self):
        # Forward-order card (c_fwd): assign + ack -> route
        c_fwd = self._create_routing_exception_card(
            content_text="West courtyard bollard lock jammed near Halvorsen Annex.",
            reporter_ref=REPORTER_1,
            ratify_reason="Forward-order baseline case.",
        )
        # Reverse-order card (c_rev): route -> assign + ack
        c_rev = self._create_routing_exception_card(
            content_text="West courtyard service door closer leaking near Halvorsen Annex.",
            reporter_ref=REPORTER_3,
            ratify_reason="Reverse-order contrast case.",
        )
        # Noticed active sibling card (c_noticed): routed to SPACE_ROUTED -> drafts notice!
        c_noticed = self._create_noticed_active_card(
            content_text="East Courtyard Commons main entry latch broken affecting residents.",
            reporter_ref=REPORTER_4,
            ratify_reason="Noticed active sibling contrast case.",
        )

        disp_api = self._api_client(DISPATCH_SEAT)
        person_api = self._api_client(PERSON_SEAT)
        owner_api = self._api_client(OWNING_DESK_SEAT)

        # Complete forward order on c_fwd: assign -> ack -> route
        r1 = disp_api.post(
            f"/api/console/cards/{c_fwd}/assign",
            json={"assignee_ref": PERSON_SEAT, "ack_minutes": 30},
        )
        self.assertEqual(r1.status_code, 200, r1.text)
        asgn_fwd = r1.json()["assignment_id"]
        self.assertEqual(
            person_api.post(f"/api/console/assignments/{asgn_fwd}/acknowledge", json={}).status_code,
            200,
        )
        self.assertEqual(
            disp_api.post(
                f"/api/console/cards/{c_fwd}/route",
                json={"owner_ref": OWNING_DESK_SEAT, "reason": "Forward order: route after ack."},
            ).status_code,
            200,
        )

        # Complete reverse order on c_rev:
        # Step 1: Dispatcher chooses owning desk FIRST -> ('active', 'owner_assigned')
        rev_reason = "Reverse order: choose owning-desk before assigning facilities-day."
        r_rev_route = disp_api.post(
            f"/api/console/cards/{c_rev}/route",
            json={"owner_ref": OWNING_DESK_SEAT, "reason": rev_reason},
        )
        self.assertEqual(r_rev_route.status_code, 200, r_rev_route.text)
        db_rev_after_route = self._db_card_snapshot(c_rev)
        self.assertEqual(db_rev_after_route["card"]["base"], "active")
        self.assertEqual(db_rev_after_route["card"]["resolve"], "owner_assigned")
        self.assertEqual(db_rev_after_route["card"]["protect"], "impact_assessing")

        # Step 2: Dispatcher assigns facilities-day -> still ('active', 'owner_assigned')
        r_rev_assign = disp_api.post(
            f"/api/console/cards/{c_rev}/assign",
            json={"assignee_ref": PERSON_SEAT, "ack_minutes": 30},
        )
        self.assertEqual(r_rev_assign.status_code, 200, r_rev_assign.text)
        asgn_rev = r_rev_assign.json()["assignment_id"]
        db_rev_after_assign = self._db_card_snapshot(c_rev)
        self.assertEqual(db_rev_after_assign["card"]["base"], "active")
        self.assertEqual(db_rev_after_assign["card"]["resolve"], "owner_assigned")
        self.assertEqual(db_rev_after_assign["assignments"][0]["state"], "assigned")

        # Step 3: Named Person facilities-day accepts -> ('active', 'acknowledged')
        r_rev_ack = person_api.post(
            f"/api/console/assignments/{asgn_rev}/acknowledge", json={}
        )
        self.assertEqual(r_rev_ack.status_code, 200, r_rev_ack.text)
        db_rev_after_ack = self._db_card_snapshot(c_rev)
        self.assertEqual(db_rev_after_ack["card"]["base"], "active")
        self.assertEqual(db_rev_after_ack["card"]["resolve"], "acknowledged")
        self.assertEqual(db_rev_after_ack["assignments"][0]["state"], "assignee_acknowledged")

        # Fold both c_fwd and c_rev via real worker.beat.
        self._beat(abstain_understanding=False)
        db_fwd_final = self._db_card_snapshot(c_fwd)
        db_rev_final = self._db_card_snapshot(c_rev)

        # Contrast DB state: identical final card tuple & assignment state, opposite event order!
        self.assertEqual(db_fwd_final["card"]["base"], db_rev_final["card"]["base"])
        self.assertEqual(db_fwd_final["card"]["resolve"], db_rev_final["card"]["resolve"])
        self.assertEqual(db_fwd_final["card"]["resolve"], "acknowledged")
        self.assertEqual(db_fwd_final["assignments"][0]["state"], "assignee_acknowledged")
        self.assertEqual(db_rev_final["assignments"][0]["state"], "assignee_acknowledged")

        fwd_tail = [
            e["literal"] for e in db_fwd_final["events"]
            if e["literal"] in ("assign.assigned", "assign.acknowledged", "route.resolved")
        ]
        rev_tail = [
            e["literal"] for e in db_rev_final["events"]
            if e["literal"] in ("assign.assigned", "assign.acknowledged", "route.resolved")
        ]
        self.assertEqual(fwd_tail, ["assign.assigned", "assign.acknowledged", "route.resolved"])
        self.assertEqual(rev_tail, ["route.resolved", "assign.assigned", "assign.acknowledged"])

        # Live Chrome DOM contrast across facilities-day, owning-desk, dispatch-desk on c_rev,
        # AND contrast noticed c_noticed vs no-notice c_rev!
        seat_rev_dom = {}
        for handle, display in (
            (PERSON_SEAT, "Facilities Day"),
            (OWNING_DESK_SEAT, "Owning Desk"),
            (DISPATCH_SEAT, "Dispatch Desk"),
        ):
            chrome = self._new_chrome()
            chrome.sign_in(handle, PW, display)
            chrome.open_card_from_storm(c_fwd)
            chrome.wait_card_panels_settled(c_fwd)
            dom_fwd = chrome.snapshot_console_dom(c_fwd, sibling_card_id=c_rev)

            chrome.open_card_from_storm(c_rev)
            chrome.wait_card_panels_settled(c_rev)
            chrome.reload()
            chrome.wait_card_panels_settled(c_rev)
            dom_rev = chrome.snapshot_console_dom(c_rev, sibling_card_id=c_noticed)

            fwd_heads = [
                e["headline"] for e in dom_fwd["ledger_entries"]
                if e["headline"] in ("assign.assigned", "assign.acknowledged", "route.resolved")
            ]
            rev_heads = [
                e["headline"] for e in dom_rev["ledger_entries"]
                if e["headline"] in ("assign.assigned", "assign.acknowledged", "route.resolved")
            ]
            self.assertEqual(fwd_heads, ["assign.assigned", "assign.acknowledged", "route.resolved"])
            self.assertEqual(rev_heads, ["route.resolved", "assign.assigned", "assign.acknowledged"])
            self.assertNotIn(OWNING_DESK_SEAT, dom_rev["ledger_text"])
            self.assertNotIn(rev_reason, dom_rev["full_console_text"])
            self.assertIn("✕ no case", dom_rev["caseroom_text"])
            seat_rev_dom[handle] = {
                "fwd_ledger_tail": fwd_heads,
                "rev_ledger_tail": rev_heads,
                "rev_caseroom": dom_rev["caseroom_text"],
            }

            if handle == DISPATCH_SEAT:
                # Open noticed sibling c_noticed in Chrome and prove contrast with no-notice c_rev!
                chrome.open_card_from_storm(c_noticed)
                chrome.wait_card_panels_settled(c_noticed)
                dom_noticed = chrome.snapshot_console_dom(c_noticed, sibling_card_id=c_rev)

                api_noticed = self._api_card_reads(disp_api, c_noticed)
                api_rev = self._api_card_reads(disp_api, c_rev)
                self.assertEqual(api_noticed["notices"]["status"], 200)
                self.assertEqual(len(api_noticed["notices"]["body"]["notices"]), 1)
                self.assertEqual(
                    api_noticed["notices"]["body"]["notices"][0]["owner_ref"],
                    SEAT_NODE_OWNING,
                )
                self.assertEqual(api_rev["notices"]["status"], 404)

                self.assertNotIn("✕ no case", dom_noticed["caseroom_text"])
                self.assertIn(SEAT_NODE_OWNING, dom_noticed["caseroom_text"])
                self.assertIn("DELIVERY HONESTY", dom_noticed["caseroom_text"])
                self.assertIn("not yet — no human has signed this notice", dom_noticed["caseroom_text"])
                self.assertIn("1 AUDIENCE STILL OWED A NOTICE", dom_noticed["holds_text"])
                self.assertIn("Audience slot 0: unserved", dom_noticed["late_disposition_text"])

                self.evidence["test_03_noticed_contrast"] = {
                    "c_noticed": c_noticed,
                    "api_noticed_notices_status": api_noticed["notices"]["status"],
                    "api_noticed_owner_ref": api_noticed["notices"]["body"]["notices"][0]["owner_ref"],
                    "api_noticed_state": api_noticed["notices"]["body"]["notices"][0]["state"],
                    "dom_noticed_caseroom": dom_noticed["caseroom_text"],
                    "dom_noticed_holds": dom_noticed["holds_text"],
                    "dom_noticed_late_disposition": dom_noticed["late_disposition_text"],
                    "api_no_notice_status": api_rev["notices"]["status"],
                    "dom_no_notice_caseroom": dom_rev["caseroom_text"],
                    "dom_no_notice_holds": dom_rev["holds_text"],
                    "dom_no_notice_late_disposition": dom_rev["late_disposition_text"],
                }

        self.evidence["test_03"] = {
            "c_fwd": c_fwd,
            "c_rev": c_rev,
            "fwd_event_tail": fwd_tail,
            "rev_event_tail": rev_tail,
            "rev_after_route": db_rev_after_route["card"],
            "rev_after_assign": db_rev_after_assign["card"],
            "rev_after_ack": db_rev_after_ack["card"],
            "seat_dom": seat_rev_dom,
        }

    # ── Test 4 ───────────────────────────────────────────────────────────────
    def test_04_supported_authority_and_refusal_boundaries(self):
        c_re = self._create_routing_exception_card(
            content_text="West courtyard bollard post loose at Halvorsen Annex.",
            reporter_ref=REPORTER_1,
            ratify_reason="Authority and refusal boundary card.",
        )
        c_received = self._create_report(
            content_text="West lobby bulletin board glass cracked near east door.",
            reporter_ref=REPORTER_2,
        )

        anon = self._api_client(None)
        disp = self._api_client(DISPATCH_SEAT)
        person = self._api_client(PERSON_SEAT)
        owner = self._api_client(OWNING_DESK_SEAT)
        shield = self._api_client(SHIELD_SEAT)

        # Assign c_re to facilities-day first so we can test non-assignee ack & post-ack reassign.
        r_asgn = disp.post(
            f"/api/console/cards/{c_re}/assign",
            json={"assignee_ref": PERSON_SEAT, "ack_minutes": 30},
        )
        self.assertEqual(r_asgn.status_code, 200, r_asgn.text)
        asgn_id = r_asgn.json()["assignment_id"]

        # 1. Non-assignee POST /assignments/{id}/acknowledge -> 403
        r_non_ack_disp = disp.post(f"/api/console/assignments/{asgn_id}/acknowledge", json={})
        self.assertEqual(r_non_ack_disp.status_code, 403)
        self.assertIn("another seat", r_non_ack_disp.json()["detail"])
        r_non_ack_owner = owner.post(f"/api/console/assignments/{asgn_id}/acknowledge", json={})
        self.assertEqual(r_non_ack_owner.status_code, 403)
        self.assertEqual(self._db_card_snapshot(c_re)["assignments"][0]["state"], "assigned")

        # Assignee acknowledges -> 200
        self.assertEqual(
            person.post(f"/api/console/assignments/{asgn_id}/acknowledge", json={}).status_code,
            200,
        )

        # 2. POST /assignments/{id}/reassign after acknowledgment -> 409
        r_reassign = disp.post(
            f"/api/console/assignments/{asgn_id}/reassign",
            json={
                "assignee_ref": ALT_SEAT,
                "ack_minutes": 30,
                "reason": "Attempt reassign after acknowledgment.",
            },
        )
        self.assertEqual(r_reassign.status_code, 409)
        self.assertEqual(
            self._db_card_snapshot(c_re)["assignments"][0]["state"],
            "assignee_acknowledged",
        )

        # 3. Blank reason ("") or blank owner_ref ("") on POST /route -> 422
        #    (Also check whitespace-only "   " -> 409 from override() ValueError!)
        r_empty_reason = disp.post(
            f"/api/console/cards/{c_re}/route",
            json={"owner_ref": OWNING_DESK_SEAT, "reason": ""},
        )
        self.assertEqual(r_empty_reason.status_code, 422)
        r_empty_owner = disp.post(
            f"/api/console/cards/{c_re}/route",
            json={"owner_ref": "", "reason": "Valid reason with empty owner."},
        )
        self.assertEqual(r_empty_owner.status_code, 422)
        r_ws_reason = disp.post(
            f"/api/console/cards/{c_re}/route",
            json={"owner_ref": OWNING_DESK_SEAT, "reason": "   "},
        )
        self.assertEqual(r_ws_reason.status_code, 409)
        r_ws_owner = disp.post(
            f"/api/console/cards/{c_re}/route",
            json={"owner_ref": "   ", "reason": "Valid reason with whitespace owner."},
        )
        self.assertEqual(r_ws_owner.status_code, 409)

        # Route c_re cleanly to active, then test POST /route on already-active & received -> 409
        r_ok_route = disp.post(
            f"/api/console/cards/{c_re}/route",
            json={"owner_ref": OWNING_DESK_SEAT, "reason": "Move c_re to active for 409 test."},
        )
        self.assertEqual(r_ok_route.status_code, 200)

        # 4. POST /cards/{id}/route on already-active card -> 409; on received card -> 409
        r_route_active = disp.post(
            f"/api/console/cards/{c_re}/route",
            json={"owner_ref": ALT_SEAT, "reason": "Second override on active card."},
        )
        self.assertEqual(r_route_active.status_code, 409)
        r_route_received = disp.post(
            f"/api/console/cards/{c_received}/route",
            json={"owner_ref": OWNING_DESK_SEAT, "reason": "Override on received card."},
        )
        self.assertEqual(r_route_received.status_code, 409)
        self.assertEqual(self._db_card_snapshot(c_received)["card"]["base"], "received")

        # 5. shield-officer on /dispatch, /cards/{id}/route, /cards/{id}/assign -> 403 shield_seat
        r_sh_dispatch = shield.get("/api/console/dispatch")
        self.assertEqual(r_sh_dispatch.status_code, 403)
        self.assertEqual(r_sh_dispatch.json()["detail"]["code"], "shield_seat")

        r_sh_route = shield.post(
            f"/api/console/cards/{c_re}/route",
            json={"owner_ref": OWNING_DESK_SEAT, "reason": "Shield seat route attempt."},
        )
        self.assertEqual(r_sh_route.status_code, 403)
        self.assertEqual(r_sh_route.json()["detail"]["code"], "shield_seat")

        r_sh_assign = shield.post(
            f"/api/console/cards/{c_received}/assign",
            json={"assignee_ref": PERSON_SEAT, "ack_minutes": 30},
        )
        self.assertEqual(r_sh_assign.status_code, 403)
        self.assertEqual(r_sh_assign.json()["detail"]["code"], "shield_seat")

        # 6. Unauthenticated -> 401 across reads and writes
        unauth_checks = {}
        for key, method, path, payload in (
            ("get_queue", "GET", "/api/console/queue", None),
            ("get_dispatch", "GET", "/api/console/dispatch", None),
            ("get_ledger", "GET", f"/api/console/cards/{c_re}/ledger", None),
            ("post_assign", "POST", f"/api/console/cards/{c_re}/assign", {"assignee_ref": PERSON_SEAT, "ack_minutes": 30}),
            ("post_ack", "POST", f"/api/console/assignments/{asgn_id}/acknowledge", {}),
            ("post_route", "POST", f"/api/console/cards/{c_re}/route", {"owner_ref": OWNING_DESK_SEAT, "reason": "Unauth"}),
        ):
            resp = anon.get(path) if method == "GET" else anon.post(path, json=payload)
            self.assertEqual(resp.status_code, 401, f"expected 401 for {key}, got {resp.status_code}")
            unauth_checks[key] = resp.status_code

        self.evidence["test_04"] = {
            "non_assignee_ack_dispatch": {"status": r_non_ack_disp.status_code, "detail": r_non_ack_disp.json()["detail"]},
            "non_assignee_ack_owner": {"status": r_non_ack_owner.status_code, "detail": r_non_ack_owner.json()["detail"]},
            "reassign_after_ack": {"status": r_reassign.status_code, "detail": r_reassign.json()["detail"]},
            "empty_reason_route": r_empty_reason.status_code,
            "empty_owner_route": r_empty_owner.status_code,
            "whitespace_reason_route": {"status": r_ws_reason.status_code, "detail": r_ws_reason.json()["detail"]},
            "whitespace_owner_route": {"status": r_ws_owner.status_code, "detail": r_ws_owner.json()["detail"]},
            "route_already_active": {"status": r_route_active.status_code, "detail": r_route_active.json()["detail"]},
            "route_received": {"status": r_route_received.status_code, "detail": r_route_received.json()["detail"]},
            "shield_dispatch": {"status": r_sh_dispatch.status_code, "code": r_sh_dispatch.json()["detail"]["code"]},
            "shield_route": {"status": r_sh_route.status_code, "code": r_sh_route.json()["detail"]["code"]},
            "shield_assign": {"status": r_sh_assign.status_code, "code": r_sh_assign.json()["detail"]["code"]},
            "unauthenticated": unauth_checks,
        }

    # ── Test 5 ───────────────────────────────────────────────────────────────
    def test_05_stale_view_override_refusal_and_refresh_recovery_chrome(self):
        c_stale = self._create_routing_exception_card(
            content_text="North courtyard bike rack anchor bolt sheared at Halvorsen Annex.",
            reporter_ref=REPORTER_5,
            ratify_reason="Stale-tab override refusal witness card.",
        )
        c_sib = self._create_report(
            content_text="South arcade vestibule light ballast humming steadily.",
            reporter_ref=REPORTER_2,
        )

        # Dispatcher opens c_stale in live Chrome 159 and types a Manual route override draft.
        chrome = self._new_chrome()
        chrome.sign_in(DISPATCH_SEAT, PW, "Dispatch Desk")
        chrome.open_card_from_storm(c_stale)
        chrome.wait_card_panels_settled(c_stale)

        stale_owner_draft = OWNING_DESK_SEAT
        stale_reason_draft = "Stale-tab override draft that must remain intact on 409 refusal."
        owner_input_js = """(() => {
            const mr = [...document.querySelectorAll('section.holds[aria-label="Card work actions"] .esc')]
                .find(el => (el.querySelector('.escwho')?.textContent || '').trim() === 'Manual route override');
            return mr ? mr.querySelectorAll('input.reasonin')[0] : null;
        })()"""
        reason_input_js = """(() => {
            const mr = [...document.querySelectorAll('section.holds[aria-label="Card work actions"] .esc')]
                .find(el => (el.querySelector('.escwho')?.textContent || '').trim() === 'Manual route override');
            return mr ? mr.querySelectorAll('input.reasonin')[1] : null;
        })()"""
        route_btn_js = """(() => {
            const mr = [...document.querySelectorAll('section.holds[aria-label="Card work actions"] .esc')]
                .find(el => (el.querySelector('.escwho')?.textContent || '').trim() === 'Manual route override');
            return mr ? mr.querySelector('button.signhold') : null;
        })()"""

        chrome.type_into(owner_input_js, stale_owner_draft, desc="stale owner draft")
        chrome.type_into(reason_input_js, stale_reason_draft, desc="stale reason draft")

        # Behind the open Chrome tab, a concurrent supported POST /route moves c_stale -> active!
        concurrent_api = self._api_client(OWNING_DESK_SEAT)
        concurrent_reason = "Concurrent desk placement already committed before stale submit."
        r_conc = concurrent_api.post(
            f"/api/console/cards/{c_stale}/route",
            json={"owner_ref": ALT_SEAT, "reason": concurrent_reason},
        )
        self.assertEqual(r_conc.status_code, 200, r_conc.text)

        # Now the stale Chrome tab executes Hold -> Confirm for Manual route override.
        chrome.clear_network_log()
        stale_clicks = chrome.hold_and_confirm(route_btn_js, desc="stale manual route override")

        refusal_finder = """(() => {
            const mr = [...document.querySelectorAll('section.holds[aria-label="Card work actions"] .esc')]
                .find(el => (el.querySelector('.escwho')?.textContent || '').trim() === 'Manual route override');
            const p = mr ? mr.querySelector('p.refused[role="status"]') : null;
            return p ? p.textContent.trim() : '';
        })()"""
        refusal_text = chrome.wait_for(refusal_finder, desc="409 refusal in p.refused[role=status]")
        chrome.drain_events()

        route_posts = [
            e for e in chrome.network_responses
            if e["method"] == "POST" and f"/api/console/cards/{c_stale}/route" in e["url"]
        ]
        self.assertEqual(len(route_posts), 1, f"expected 1 stale POST /route, saw {route_posts}")
        self.assertEqual(route_posts[0]["status"], 409)
        self.assertIn("routing_exception", refusal_text)

        # Drafts MUST be preserved on refusal, and NO success banner appears.
        self.assertEqual(chrome.eval_js(f"({owner_input_js}).value"), stale_owner_draft)
        self.assertEqual(chrome.eval_js(f"({reason_input_js}).value"), stale_reason_draft)
        top_status = chrome.eval_js(
            "(document.querySelector('section.holds[aria-label=\"Card work actions\"] > p[role=\"status\"]')?.textContent || '').trim()"
        )
        self.assertEqual(top_status, "")

        # PG18 persistence: zero DB corruption, only concurrent route.resolved staged, sibling intact.
        db_after_refusal = self._db_card_snapshot(c_stale)
        self.assertEqual(db_after_refusal["card"]["base"], "active")
        self.assertEqual(db_after_refusal["card"]["resolve"], "owner_assigned")
        route_staged = [
            s["payload"] for s in db_after_refusal["staging"] if s["literal"] == "route.resolved"
        ]
        self.assertEqual(len(route_staged), 1)
        self.assertEqual(route_staged[0]["owner_ref"], ALT_SEAT)
        self.assertEqual(route_staged[0]["override_reason"], concurrent_reason)
        self.assertEqual(self._db_card_snapshot(c_sib)["card"]["base"], "received")

        # Fold via worker.beat and perform full Page.reload() recovery.
        self._beat(abstain_understanding=False)
        chrome.reload()
        chrome.wait_card_panels_settled(c_stale)
        dom_post_reload = chrome.snapshot_console_dom(c_stale, sibling_card_id=c_sib)

        c_stale_storm = next(
            r["text"] for r in dom_post_reload["storm_cards"] if c_stale in (r["href"] or "")
        )
        c_sib_storm = next(
            r["text"] for r in dom_post_reload["storm_cards"] if c_sib in (r["href"] or "")
        )
        self.assertIn("active", c_stale_storm)
        self.assertIn("received", c_sib_storm)
        self.assertNotIn("This card is not active", dom_post_reload["late_disposition_text"])
        self.assertIn("route.resolved", [e["headline"] for e in dom_post_reload["ledger_entries"]])
        route_dom_entry = next(
            e for e in dom_post_reload["ledger_entries"] if e["headline"] == "route.resolved"
        )
        self.assertIn(OWNING_DESK_SEAT, route_dom_entry["who"])
        self.assertEqual(chrome.eval_js(f"({owner_input_js}).value"), "")
        self.assertEqual(chrome.eval_js(f"({reason_input_js}).value"), "")

        self.evidence["test_05"] = {
            "c_stale": c_stale,
            "c_sib": c_sib,
            "stale_clicks": stale_clicks,
            "stale_network_post": route_posts[0],
            "refusal_text": refusal_text,
            "drafts_preserved_on_refusal": True,
            "db_card_after_refusal": db_after_refusal["card"],
            "post_reload_storm_stale": c_stale_storm,
            "post_reload_storm_sib": c_sib_storm,
            "post_reload_ledger_entries": dom_post_reload["ledger_entries"],
        }


if __name__ == "__main__":
    unittest.main()
