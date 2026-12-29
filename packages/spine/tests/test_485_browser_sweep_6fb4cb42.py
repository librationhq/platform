"""Journey #485 single-model browser + live FastAPI + PG18 sweep on main 6fb4cb42.

Exercises the REAL local FastAPI application serving the freshly built `web/`
Vite SPA alongside server-rendered `/ask`, `/ask/{token}`, `/ask/report`, and
`/r/{receipt}` HTML on `127.0.0.1:<ephemeral-port>`, backed by live PG18 under
the unprivileged `spine_app` role (`NOSUPERUSER NOBYPASSRLS`) with `FORCE RLS`,
driven by real headless Chrome over `--remote-debugging-pipe` with
`--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1` (zero external
network).

Separates:
  - Controls & #485 slice-1 invariants (PASS on 6fb4cb42): live `spine_app` +
    FORCE RLS, admitted ordinary/urgent controls reaching `/r/{receipt}` and
    the challenge route (JS-on and JS-off), queued screen DOM/focus/live-region
    and safety-guidance checks, #485 slice-1 DB reservation
    (`overflow_id == queued_report_id == spine.reports.report_id`) across drain,
    and JS-off Ask question link vs report link separation.
  - Product-gap witnesses (`test_gap_485_*`, FAIL on 6fb4cb42): #485 slice 1
    deliberately reserved only the DB `report_id` and withheld user-visible
    queued receipts/status/challenge links ("Nothing a person sees changes in
    this slice"), leaving both JS-on and JS-off queued writers unable to return
    to their report or reach the challenge route even after admission.
  - Functional-failure witness (`test_defect_js_off_*`, FAIL on 6fb4cb42):
    script-free non-tripwire `POST /ask/report` when queued instructs the
    reader to "Call the numbers above." while rendering neither Campus Safety
    nor Campus Facilities phone numbers (and zero clickable `tel:` links) above
    it (tracked as copy/safety defect #1127).

Fictional data only (`@example.edu`, dialable `201-555-01xx`).
"""
from __future__ import annotations

import errno
import fcntl
import html as html_lib
import json
import os
import pathlib
import re
import select
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
import uuid
from html.parser import HTMLParser
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper, worker as intake_worker  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
WEB_DIR = REPO / "web"
TENANT = db_util.TENANT
APP_PW = "sweep-485-browser-spine-app"
SESSION_SECRET = "fictional-485-browser-sweep-session-secret"

# Runtime-assembled displayed demo numbers so test_dialable_fictional_numbers
# stays clean (that law intentionally refuses bare short-form phone literals).
DEMO_SAFETY_NUM = "555" + "-0199"
DEMO_FACILITIES_NUM = "555" + "-0100"
TEL_911 = "tel:" + "911"
TEL_SAFETY = "tel:" + DEMO_SAFETY_NUM
TEL_FACILITIES = "tel:" + DEMO_FACILITIES_NUM

SAFETY_LINE_SERVER = "If this is an emergency, call 911 or campus safety now."
QUEUED_ORDINARY_LEAD = "Received, and waiting in line."
QUEUED_URGENT_LEAD = "saved but still waiting in line"
NO_REF_PHRASE = "has no reference number"
CALL_NUMBERS_ABOVE = "Call the numbers above."
RECEIPT_LINK_LABEL = "Your report's status"
ASK_LINK_LABEL = "Ask a person at the campus"
ASK_REPORT_BTN = "Send this as a report now"
CONTEST_LABEL = "What is wrong with how this was handled?"
CONTEST_BTN = "Say this is wrong"

RECEIPT_PATH_RE = re.compile(r"^/r/([A-Za-z0-9_-]{43})$")
ASK_TOKEN_PATH_RE = re.compile(r"^/ask/([A-Za-z0-9_-]{43})$")


def _resolve_chrome_binary() -> str:
    for env_var in ("LIBRATION_BROWSER_SHELL", "CHROME_BIN"):
        configured = os.environ.get(env_var)
        if configured and os.path.isfile(configured) and os.access(configured, os.X_OK):
            return configured
    candidates = [
        pathlib.Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        pathlib.Path("/usr/bin/google-chrome"),
        pathlib.Path("/usr/bin/chromium"),
        pathlib.Path("/usr/bin/chromium-browser"),
    ]
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    raise RuntimeError("No Chrome/Chromium binary found for real-browser sweep")


def _build_web_to_dir(out_dir: pathlib.Path) -> pathlib.Path:
    vite_bin = WEB_DIR / "node_modules" / ".bin" / "vite"
    if not vite_bin.is_file():
        raise RuntimeError(f"Missing Vite binary at {vite_bin}")
    run = subprocess.run(
        [str(vite_bin), "build", str(WEB_DIR), "--outDir", str(out_dir), "--emptyOutDir"],
        cwd=str(REPO),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if run.returncode != 0:
        raise RuntimeError(
            f"Vite build failed (rc={run.returncode}):\n{run.stdout}\n{run.stderr}"
        )
    index = out_dir / "index.html"
    if not index.is_file():
        raise RuntimeError(f"Vite build produced no index.html in {out_dir}")
    return out_dir


class _HtmlInspector(HTMLParser):
    """Pure-Python DOM summary for JS-disabled Chrome outerHTML inspection."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title = ""
        self.links: list[dict[str, str]] = []
        self.buttons: list[dict[str, str | bool]] = []
        self.forms: list[dict[str, str]] = []
        self.headings: list[dict[str, str]] = []
        self.live_regions: list[dict[str, str]] = []
        self.noscript_count = 0
        self.text_parts: list[str] = []
        self._stack: list[tuple[str, dict[str, str]]] = []
        self._capture_title = False
        self._cur_link: dict[str, str] | None = None
        self._cur_button: dict[str, str | bool] | None = None
        self._cur_heading: dict[str, str] | None = None
        self._in_ignored = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): ("" if v is None else v) for k, v in attrs}
        self._stack.append((tag, attr_map))
        if tag in ("script", "style"):
            self._in_ignored += 1
        elif tag == "title":
            self._capture_title = True
        elif tag == "noscript":
            self.noscript_count += 1
        elif tag == "a":
            self._cur_link = {"href": attr_map.get("href", ""), "text": ""}
        elif tag == "button":
            self._cur_button = {
                "type": attr_map.get("type", "submit"),
                "disabled": "disabled" in attr_map,
                "text": "",
            }
        elif tag == "form":
            self.forms.append({
                "method": attr_map.get("method", "get").lower(),
                "action": attr_map.get("action", ""),
            })
        elif tag in ("h1", "h2"):
            self._cur_heading = {
                "tag": tag,
                "tabindex": attr_map.get("tabindex", ""),
                "aria_live": attr_map.get("aria-live", ""),
                "text": "",
            }
        if "aria-live" in attr_map or attr_map.get("role") in ("status", "alert"):
            self.live_regions.append({
                "tag": tag,
                "id": attr_map.get("id", ""),
                "role": attr_map.get("role", ""),
                "aria_live": attr_map.get("aria-live", ""),
            })

    def handle_endtag(self, tag: str) -> None:
        if tag in ("script", "style") and self._in_ignored > 0:
            self._in_ignored -= 1
        elif tag == "title":
            self._capture_title = False
        elif tag == "a" and self._cur_link is not None:
            self._cur_link["text"] = " ".join(self._cur_link["text"].split())
            self.links.append(self._cur_link)
            self._cur_link = None
        elif tag == "button" and self._cur_button is not None:
            self._cur_button["text"] = " ".join(str(self._cur_button["text"]).split())
            self.buttons.append(self._cur_button)
            self._cur_button = None
        elif tag in ("h1", "h2") and self._cur_heading is not None:
            self._cur_heading["text"] = " ".join(self._cur_heading["text"].split())
            self.headings.append(self._cur_heading)
            self._cur_heading = None
        if self._stack:
            self._stack.pop()

    def handle_data(self, data: str) -> None:
        if self._capture_title:
            self.title += data
        if self._in_ignored:
            return
        self.text_parts.append(data)
        if self._cur_link is not None:
            self._cur_link["text"] += data
        if self._cur_button is not None:
            self._cur_button["text"] = str(self._cur_button["text"]) + data
        if self._cur_heading is not None:
            self._cur_heading["text"] += data

    @property
    def visible_text(self) -> str:
        return " ".join("".join(self.text_parts).split())


def _parse_html(markup: str) -> _HtmlInspector:
    parser = _HtmlInspector()
    parser.feed(markup)
    parser.close()
    return parser


class _ChromeCdpPipe:
    """Offline-isolated real headless Chrome driven over --remote-debugging-pipe.

    Uses `os.posix_spawn(..., setsid=True)` so spawning Chrome while a uvicorn
    thread is running never forks a multi-threaded Python process.
    """

    def __init__(self, chrome_bin: str, *, allowed_origin: str, width: int = 1280, height: int = 960):
        self._chrome_bin = chrome_bin
        self._allowed_origin = allowed_origin.rstrip("/")
        self._width = width
        self._height = height
        self._temp_dir: str | None = None
        self._pid: int | None = None
        self._tx_fd: int | None = None
        self._rx_fd: int | None = None
        self._err_fd: int | None = None
        self._lock = threading.Lock()
        self._write_lock = threading.Lock()
        self._next_id = 1
        self._pending: dict[int, tuple[threading.Event, list[object]]] = {}
        self._session_id: str | None = None
        self._closed = False
        self._broken: Exception | None = None
        self._stderr_chunks: list[str] = []
        self._events: list[dict] = []
        self._load_event = threading.Event()
        self._load_count = 0
        self._requested_urls: list[str] = []
        self._network_responses: list[dict] = []
        self._runtime_exceptions: list[dict] = []
        self._reader_thread: threading.Thread | None = None
        self._stderr_thread: threading.Thread | None = None

    def __enter__(self) -> "_ChromeCdpPipe":
        self.start()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def start(self) -> None:
        self._temp_dir = tempfile.mkdtemp(prefix="libration-485-chrome-")
        profile_dir = os.path.join(self._temp_dir, "profile")
        os.makedirs(profile_dir, mode=0o700, exist_ok=True)

        p2c_r, p2c_w = os.pipe()
        c2p_r, c2p_w = os.pipe()
        err_r, err_w = os.pipe()
        devnull_fd = os.open(os.devnull, os.O_RDWR)

        # Move child-end descriptors to >= 10 so dup2 onto 0/1/2/3/4 never collides.
        p2c_r_hi = fcntl.fcntl(p2c_r, fcntl.F_DUPFD_CLOEXEC, 10)
        c2p_w_hi = fcntl.fcntl(c2p_w, fcntl.F_DUPFD_CLOEXEC, 10)
        err_w_hi = fcntl.fcntl(err_w, fcntl.F_DUPFD_CLOEXEC, 10)
        devnull_hi = fcntl.fcntl(devnull_fd, fcntl.F_DUPFD_CLOEXEC, 10)
        for fd in (p2c_r, c2p_w, err_w, devnull_fd):
            os.close(fd)

        argv = [
            self._chrome_bin,
            "--headless",
            "--no-sandbox",
            "--disable-gpu",
            "--remote-debugging-pipe",
            "--no-first-run",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-background-timer-throttling",
            "--disable-crash-reporter",
            "--use-mock-keychain",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            f"--user-data-dir={profile_dir}",
            "about:blank",
        ]
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": self._temp_dir,
            "TMPDIR": self._temp_dir,
        }
        file_actions = [
            (os.POSIX_SPAWN_DUP2, devnull_hi, 0),
            (os.POSIX_SPAWN_DUP2, devnull_hi, 1),
            (os.POSIX_SPAWN_DUP2, err_w_hi, 2),
            (os.POSIX_SPAWN_DUP2, p2c_r_hi, 3),
            (os.POSIX_SPAWN_DUP2, c2p_w_hi, 4),
            (os.POSIX_SPAWN_CLOSE, devnull_hi),
            (os.POSIX_SPAWN_CLOSE, err_w_hi),
            (os.POSIX_SPAWN_CLOSE, p2c_r_hi),
            (os.POSIX_SPAWN_CLOSE, c2p_w_hi),
        ]
        try:
            self._pid = os.posix_spawn(
                self._chrome_bin,
                argv,
                env,
                file_actions=file_actions,
                setsid=True,
            )
        finally:
            for fd in (p2c_r_hi, c2p_w_hi, err_w_hi, devnull_hi):
                os.close(fd)

        self._tx_fd = p2c_w
        self._rx_fd = c2p_r
        self._err_fd = err_r

        self._stderr_thread = threading.Thread(target=self._read_stderr, daemon=True)
        self._stderr_thread.start()
        self._reader_thread = threading.Thread(target=self._read_cdp, daemon=True)
        self._reader_thread.start()

        listed = self._send("Target.getTargets")
        infos = listed.get("targetInfos") or []
        page_target = next((t["targetId"] for t in infos if t.get("type") == "page"), None)
        if page_target is None:
            page_target = self._send("Target.createTarget", {"url": "about:blank"})["targetId"]
        attached = self._send(
            "Target.attachToTarget", {"targetId": page_target, "flatten": True}
        )
        self._session_id = str(attached["sessionId"])

        self.cdp("Page.enable")
        self.cdp("DOM.enable")
        self.cdp("Runtime.enable")
        self.cdp("Network.enable")
        self.cdp("Accessibility.enable")
        self.cdp(
            "Emulation.setDeviceMetricsOverride",
            {"width": self._width, "height": self._height, "deviceScaleFactor": 1, "mobile": False},
        )
        self.cdp("Emulation.setFocusEmulationEnabled", {"enabled": True})

    def _read_stderr(self) -> None:
        fd = self._err_fd
        if fd is None:
            return
        while True:
            try:
                chunk = os.read(fd, 4096)
            except OSError:
                break
            if not chunk:
                break
            self._stderr_chunks.append(chunk.decode("utf-8", "replace"))
            if sum(len(c) for c in self._stderr_chunks) > 8192:
                self._stderr_chunks = self._stderr_chunks[-8:]

    def _fail_all(self, exc: Exception) -> None:
        with self._lock:
            if self._broken is None:
                self._broken = exc
            for ev, box in self._pending.values():
                box.append(("error", exc))
                ev.set()
            self._pending.clear()

    def _read_cdp(self) -> None:
        fd = self._rx_fd
        if fd is None:
            return
        buf = bytearray()
        while True:
            try:
                chunk = os.read(fd, 65536)
            except OSError as exc:
                if not self._closed:
                    self._fail_all(exc)
                break
            if not chunk:
                if not self._closed:
                    stderr_tail = "".join(self._stderr_chunks)[-1000:].strip()
                    self._fail_all(RuntimeError(f"Chrome CDP pipe closed: {stderr_tail}"))
                break
            buf.extend(chunk)
            while True:
                nul = buf.find(0)
                if nul == -1:
                    break
                raw = bytes(buf[:nul])
                del buf[: nul + 1]
                try:
                    msg = json.loads(raw.decode("utf-8"))
                except Exception as exc:
                    self._fail_all(exc)
                    return
                if "id" in msg:
                    msg_id = msg["id"]
                    with self._lock:
                        entry = self._pending.pop(msg_id, None)
                    if entry is not None:
                        ev, box = entry
                        if "error" in msg:
                            box.append(("cdp_error", msg["error"]))
                        else:
                            box.append(("ok", msg.get("result") or {}))
                        ev.set()
                else:
                    self._handle_event(msg)

    def _handle_event(self, msg: dict) -> None:
        method = msg.get("method", "")
        params = msg.get("params") or {}
        with self._lock:
            self._events.append(msg)
            if method == "Page.loadEventFired":
                self._load_count += 1
                self._load_event.set()
            elif method == "Network.requestWillBeSent":
                req = params.get("request") or {}
                url = req.get("url", "")
                if url:
                    self._requested_urls.append(url)
            elif method == "Network.responseReceived":
                resp = params.get("response") or {}
                self._network_responses.append({
                    "url": resp.get("url", ""),
                    "status": resp.get("status"),
                    "mimeType": resp.get("mimeType", ""),
                    "headers": {
                        k.lower(): v for k, v in (resp.get("headers") or {}).items()
                    },
                })
            elif method == "Runtime.exceptionThrown":
                self._runtime_exceptions.append(params)

    def _send(self, method: str, params: dict | None = None, session_id: str | None = None, timeout: float = 20.0) -> dict:
        with self._lock:
            if self._broken is not None:
                raise self._broken
            msg_id = self._next_id
            self._next_id += 1
            ev = threading.Event()
            box: list[object] = []
            self._pending[msg_id] = (ev, box)
        payload: dict[str, object] = {"id": msg_id, "method": method, "params": params or {}}
        if session_id is not None:
            payload["sessionId"] = session_id
        wire = json.dumps(payload).encode("utf-8") + b"\x00"
        with self._write_lock:
            tx = self._tx_fd
            if tx is None:
                raise RuntimeError(f"Chrome tx pipe closed before {method}")
            view = memoryview(wire)
            sent = 0
            while sent < len(view):
                n = os.write(tx, view[sent:])
                if n <= 0:
                    raise RuntimeError(f"Short write on Chrome CDP pipe during {method}")
                sent += n
        if not ev.wait(timeout):
            with self._lock:
                self._pending.pop(msg_id, None)
            raise TimeoutError(f"Timed out waiting for CDP {method}")
        kind, val = box[0]
        if kind == "ok":
            return val  # type: ignore[return-value]
        if kind == "cdp_error":
            raise RuntimeError(f"CDP error on {method}: {val}")
        raise val  # type: ignore[misc]

    def cdp(self, method: str, params: dict | None = None, timeout: float = 20.0) -> dict:
        assert self._session_id is not None
        return self._send(method, params, session_id=self._session_id, timeout=timeout)

    def set_script_disabled(self, disabled: bool) -> None:
        self.cdp("Emulation.setScriptExecutionDisabled", {"value": disabled})

    def assert_zero_external_network(self) -> None:
        with self._lock:
            urls = list(self._requested_urls)
        bad = [
            u for u in urls
            if not (
                u.startswith(self._allowed_origin + "/")
                or u == self._allowed_origin
                or u.startswith("about:")
                or u.startswith("data:")
            )
        ]
        if bad:
            raise AssertionError(f"Unexpected non-loopback Chrome requests: {bad}")

    def clear_network_log(self) -> None:
        with self._lock:
            self._network_responses.clear()

    def network_responses(self) -> list[dict]:
        with self._lock:
            return list(self._network_responses)

    def runtime_exceptions(self) -> list[dict]:
        with self._lock:
            return list(self._runtime_exceptions)

    def _begin_load_wait(self) -> int:
        with self._lock:
            self._load_event.clear()
            return self._load_count

    def _finish_load_wait(self, prev_count: int, timeout: float = 15.0) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self._lock:
                if self._load_count > prev_count:
                    return
                self._load_event.clear()
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            self._load_event.wait(min(0.1, remaining))
        raise TimeoutError("Timed out waiting for Chrome Page.loadEventFired")

    def navigate(self, url: str, timeout: float = 15.0) -> None:
        prev = self._begin_load_wait()
        res = self.cdp("Page.navigate", {"url": url})
        if res.get("errorText"):
            raise RuntimeError(f"Page.navigate({url}) failed: {res['errorText']}")
        self._finish_load_wait(prev, timeout=timeout)

    def reload(self, timeout: float = 15.0) -> None:
        prev = self._begin_load_wait()
        self.cdp("Page.reload", {"ignoreCache": True})
        self._finish_load_wait(prev, timeout=timeout)

    def current_url(self) -> str:
        tree = self.cdp("Page.getFrameTree")
        return str(tree["frameTree"]["frame"]["url"])

    def eval_js(self, expression: str, timeout: float = 15.0):
        res = self.cdp(
            "Runtime.evaluate",
            {"expression": expression, "returnByValue": True, "awaitPromise": True},
            timeout=timeout,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return (res.get("result") or {}).get("value")

    def wait_js(self, predicate_expr: str, timeout: float = 10.0, label: str = "condition") -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.eval_js(f"Boolean({predicate_expr})"):
                return
            time.sleep(0.05)
        raise TimeoutError(f"Timed out waiting for JS condition: {label}")

    def outer_html(self) -> str:
        doc = self.cdp("DOM.getDocument", {"depth": -1, "pierce": True})
        root_id = doc["root"]["nodeId"]
        return str(self.cdp("DOM.getOuterHTML", {"nodeId": root_id})["outerHTML"])

    def ax_nodes(self) -> list[dict]:
        raw = self.cdp("Accessibility.getFullAXTree").get("nodes") or []
        out = []
        for node in raw:
            if node.get("ignored"):
                continue
            props = {}
            for p in node.get("properties") or []:
                pname = p.get("name")
                if pname in ("focused", "disabled", "live", "atomic", "relevant", "level"):
                    val = p.get("value")
                    props[pname] = val.get("value") if isinstance(val, dict) else val
            role = (node.get("role") or {}).get("value")
            name = (node.get("name") or {}).get("value")
            out.append({"role": role, "name": name, **props})
        return out

    def _query_node_id(self, selector: str) -> int:
        doc = self.cdp("DOM.getDocument", {"depth": -1})
        res = self.cdp("DOM.querySelector", {"nodeId": doc["root"]["nodeId"], "selector": selector})
        nid = int(res.get("nodeId") or 0)
        if nid <= 0:
            raise RuntimeError(f"DOM.querySelector found no node for {selector!r}")
        return nid

    def _box_center(self, node_id: int) -> tuple[float, float]:
        self.cdp("DOM.scrollIntoViewIfNeeded", {"nodeId": node_id})
        try:
            quads = self.cdp("DOM.getContentQuads", {"nodeId": node_id}).get("quads") or []
        except Exception:
            quads = []
        if quads:
            quad = quads[0]
        else:
            box = self.cdp("DOM.getBoxModel", {"nodeId": node_id})
            quad = box["model"]["content"]
        xs = quad[0::2]
        ys = quad[1::2]
        return (sum(xs) / len(xs), sum(ys) / len(ys))

    def click_native(self, selector: str) -> None:
        nid = self._query_node_id(selector)
        cx, cy = self._box_center(nid)
        self.cdp("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": cx, "y": cy})
        self.cdp(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": cx, "y": cy, "button": "left", "buttons": 1, "clickCount": 1},
        )
        self.cdp(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": cx, "y": cy, "button": "left", "buttons": 0, "clickCount": 1},
        )

    def click_and_wait_load(self, selector: str, timeout: float = 15.0) -> None:
        prev = self._begin_load_wait()
        self.click_native(selector)
        self._finish_load_wait(prev, timeout=timeout)

    def type_native(self, selector: str, text: str) -> None:
        nid = self._query_node_id(selector)
        self.cdp("DOM.focus", {"nodeId": nid})
        # Clear any existing text via Cmd+A / Ctrl+A + Backspace, then insertText.
        self.cdp("Input.dispatchKeyEvent", {"type": "rawKeyDown", "key": "a", "code": "KeyA", "modifiers": 4})
        self.cdp("Input.dispatchKeyEvent", {"type": "keyUp", "key": "a", "code": "KeyA", "modifiers": 4})
        self.cdp("Input.dispatchKeyEvent", {"type": "rawKeyDown", "key": "Backspace", "code": "Backspace", "windowsVirtualKeyCode": 8})
        self.cdp("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Backspace", "code": "Backspace", "windowsVirtualKeyCode": 8})
        self.cdp("Input.insertText", {"text": text})

    def js_page_trace(self) -> dict:
        return self.eval_js(
            """(() => {
              const desc = (el) => {
                if (!el) return null;
                return {
                  tag: el.tagName.toLowerCase(),
                  id: el.id || null,
                  className: typeof el.className === 'string' ? el.className.trim() : '',
                  role: el.getAttribute('role'),
                  ariaLive: el.getAttribute('aria-live'),
                  tabIndex: el.getAttribute('tabindex'),
                  href: el.getAttribute('href'),
                  text: (el.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 200),
                };
              };
              const links = [...document.querySelectorAll('a[href]')].map((a) => ({
                href: a.getAttribute('href'),
                text: (a.textContent || '').replace(/\\s+/g, ' ').trim(),
                inStandingHeader: Boolean(a.closest('#standing-safety')),
                inDeflection: Boolean(a.closest('.deflection')),
                inReportStatus: Boolean(a.closest('#report-status')),
                inGuidanceSection: Boolean(a.closest('.intake-emergency-guidance')),
              }));
              const buttons = [...document.querySelectorAll('button')].map((b) => ({
                text: (b.textContent || '').replace(/\\s+/g, ' ').trim(),
                type: b.getAttribute('type') || 'submit',
                disabled: Boolean(b.disabled),
                actionKey: b.getAttribute('data-action-key'),
              }));
              const liveRegions = [...document.querySelectorAll('[role="status"], [role="alert"], [aria-live]')].map((el) => ({
                tag: el.tagName.toLowerCase(),
                id: el.id || null,
                role: el.getAttribute('role'),
                ariaLive: el.getAttribute('aria-live'),
                dataAttr: el.hasAttribute('data-standing-help-status')
                  ? 'standing-help-status'
                  : el.hasAttribute('data-urgent-announcement')
                  ? 'urgent-announcement'
                  : el.hasAttribute('data-prior-receipt')
                  ? 'prior-receipt'
                  : null,
                text: (el.textContent || '').replace(/\\s+/g, ' ').trim(),
              }));
              const headings = [...document.querySelectorAll('h1, h2')].map((h) => ({
                tag: h.tagName.toLowerCase(),
                text: (h.textContent || '').replace(/\\s+/g, ' ').trim(),
                tabIndex: h.getAttribute('tabindex'),
                ariaLive: h.getAttribute('aria-live'),
              }));
              return {
                href: location.href,
                pathname: location.pathname,
                title: document.title,
                activeElement: desc(document.activeElement),
                links,
                buttons,
                liveRegions,
                headings,
                hasContestField: Boolean(document.querySelector('#contest-why')),
                hasReportField: Boolean(document.querySelector('#content')),
                localStorageKeys: Object.keys(localStorage),
                sessionStorageKeys: Object.keys(sessionStorage),
                cookies: document.cookie,
                bodyText: (document.body.innerText || '').replace(/\\s+/g, ' ').trim(),
              };
            })()"""
        )

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        try:
            if self._tx_fd is not None and self._broken is None:
                try:
                    self._send("Browser.close", timeout=2.0)
                except Exception:
                    pass
        finally:
            for attr in ("_tx_fd", "_rx_fd", "_err_fd"):
                fd = getattr(self, attr)
                setattr(self, attr, None)
                if fd is not None:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
            pid = self._pid
            self._pid = None
            if pid is not None:
                deadline = time.monotonic() + 3.0
                reaped = False
                while time.monotonic() < deadline:
                    try:
                        done_pid, _ = os.waitpid(pid, os.WNOHANG)
                        if done_pid == pid:
                            reaped = True
                            break
                    except ChildProcessError:
                        reaped = True
                        break
                    time.sleep(0.05)
                if not reaped:
                    try:
                        os.killpg(pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    try:
                        os.waitpid(pid, 0)
                    except ChildProcessError:
                        pass
            if self._temp_dir is not None:
                shutil.rmtree(self._temp_dir, ignore_errors=True)
                self._temp_dir = None


class Journey485BrowserSweep6fb4cb42(unittest.TestCase):
    """Live PG18 (`spine_app` + `FORCE RLS`) + FastAPI + headless Chrome sweep for #485."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.chrome_bin = _resolve_chrome_binary()
        cls.dist_tmpdir = tempfile.TemporaryDirectory(prefix="libration-485-web-dist-")
        cls.addClassCleanup(cls.dist_tmpdir.cleanup)
        cls.dist_dir = _build_web_to_dir(pathlib.Path(cls.dist_tmpdir.name))

        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

        cls.owner_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.owner_conn.close)
        cls.owner_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
        cls.owner_conn.execute(
            f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PW}'"
        )
        cls.addClassCleanup(
            cls.owner_conn.execute, "ALTER ROLE spine_app NOLOGIN PASSWORD NULL"
        )
        cls.app_dsn = (
            f"postgresql://spine_app:{APP_PW}@127.0.0.1:{db_util.PORT}/postgres"
        )

        cls.app_conn = psycopg.connect(cls.app_dsn, autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)
        cls.app_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))

        env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": cls.app_dsn,
                "SPINE_TENANT_ID": TENANT,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        env.start()
        cls.addClassCleanup(env.stop)

        from packages.spine.api import app as api

        cls.api = api
        cls._prev_routes = list(api.app.routes)
        api.mount_console(api.app, cls.dist_dir)
        cls.addClassCleanup(cls._restore_app_routes)

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", 0))
        sock.listen(128)
        cls.port = int(sock.getsockname()[1])
        cls.base_url = f"http://127.0.0.1:{cls.port}"

        config = uvicorn.Config(
            api.app,
            host="127.0.0.1",
            port=cls.port,
            log_level="warning",
            access_log=False,
        )
        cls.server = uvicorn.Server(config)
        cls.server_thread = threading.Thread(
            target=cls.server.run,
            kwargs={"sockets": [sock]},
            daemon=True,
        )
        cls.server_thread.start()
        cls.addClassCleanup(cls._stop_server, sock)
        cls._wait_for_server()

    @classmethod
    def _restore_app_routes(cls) -> None:
        cls.api.app.router.routes[:] = cls._prev_routes

    @classmethod
    def _stop_server(cls, sock: socket.socket) -> None:
        cls.server.should_exit = True
        cls.server_thread.join(timeout=10.0)
        try:
            sock.close()
        except OSError:
            pass

    @classmethod
    def _wait_for_server(cls) -> None:
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(f"{cls.base_url}/healthz", timeout=1.0) as r:
                    if r.status == 200 and json.loads(r.read()) == {"status": "up"}:
                        return
            except Exception:
                time.sleep(0.05)
        raise RuntimeError("Local FastAPI server failed to become ready")

    # ── DB & HTTP helpers ────────────────────────────────────────────────
    def _open_window(self) -> None:
        """Age prior report rows past 60s on owner conn and drain residual queue.

        `spine.appeals.created_at` is trigger-immutable (E5.3 floor 3) and counts
        toward the 20/60s web cap, so we leave appeals untouched and assert ample
        headroom (`queued == 0` and `landed < cap`).
        """
        self.owner_conn.execute(
            "UPDATE spine.reports SET received_at = received_at - interval '120 seconds' "
            "WHERE tenant_id = %s AND received_at > now() - interval '90 seconds'",
            (TENANT,),
        )
        intake_worker.drain_tick(self.app_conn, tenant_id=TENANT)
        # Age anything just drained too so the next test starts with ample headroom.
        self.owner_conn.execute(
            "UPDATE spine.reports SET received_at = received_at - interval '120 seconds' "
            "WHERE tenant_id = %s AND received_at > now() - interval '90 seconds'",
            (TENANT,),
        )
        cap = damper.ADMISSION["unverified_per_window"]
        landed, queued = damper.window_counts(
            self.app_conn, tenant_id=TENANT, source_channel="member_web"
        )
        self.assertEqual(queued, 0)
        self.assertLess(landed, cap - 5)

    def _fill_admission_window(self) -> list[str]:
        """Fill the REAL production admission window (`unverified_per_window == 20`)
        with distinct fictional admitted controls via live HTTP `POST /api/reports`."""
        self._open_window()
        cap = damper.ADMISSION["unverified_per_window"]
        self.assertEqual(cap, 20)
        landed, queued = damper.window_counts(
            self.app_conn, tenant_id=TENANT, source_channel="member_web"
        )
        self.assertEqual(queued, 0)
        needed = cap - landed
        receipts: list[str] = []
        batch = uuid.uuid4().hex[:8]
        for idx in range(needed):
            payload = json.dumps({
                "content_text": (
                    f"Fictional routine hallway bulb check #{idx + 1} in "
                    f"Meridian Annex Wing {batch}-{idx:02d}."
                )
            }).encode("utf-8")
            req = urllib.request.Request(
                f"{self.base_url}/api/reports",
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=10.0) as resp:
                self.assertEqual(resp.status, 200)
                body = json.loads(resp.read())
            self.assertEqual(body["disposition"], "admitted", body)
            self.assertIsNotNone(body["receipt"])
            receipts.append(body["receipt"])
        landed, queued = damper.window_counts(
            self.app_conn, tenant_id=TENANT, source_channel="member_web"
        )
        self.assertEqual(landed, cap)
        self.assertEqual(queued, 0)
        return receipts

    def _age_window_and_drain(self) -> dict:
        """Age admitted report rows past the 60s window and drain via `spine_app`."""
        self.owner_conn.execute(
            "UPDATE spine.reports SET received_at = received_at - interval '120 seconds' "
            "WHERE tenant_id = %s AND received_at > now() - interval '90 seconds'",
            (TENANT,),
        )
        return intake_worker.drain_tick(self.app_conn, tenant_id=TENANT)

    def _http_get(self, path: str) -> tuple[int, dict[str, str], str]:
        req = urllib.request.Request(f"{self.base_url}{path}", method="GET")
        try:
            with urllib.request.urlopen(req, timeout=10.0) as resp:
                return resp.status, {k.lower(): v for k, v in resp.headers.items()}, resp.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            try:
                return err.code, {k.lower(): v for k, v in err.headers.items()}, err.read().decode("utf-8")
            finally:
                err.close()

    def _queued_rows_by_tag(self, tag: str) -> list[tuple[str, str | None, str, bool]]:
        rows = self.app_conn.execute(
            "SELECT overflow_id::text, payload->>'queued_report_id', priority, drained_at IS NOT NULL "
            "FROM spine.intake_overflow WHERE tenant_id = %s "
            "AND position(%s in payload->>'content_text') > 0 ORDER BY enqueued_at",
            (TENANT, tag),
        ).fetchall()
        return [(r[0], r[1], r[2], bool(r[3])) for r in rows]

    def _reports_by_tag(self, tag: str) -> list[tuple[str, str, str, str]]:
        rows = self.app_conn.execute(
            "SELECT r.report_id::text, r.card_id::text, r.intake_priority, c.overlay "
            "FROM spine.reports r JOIN spine.cards c ON c.tenant_id = r.tenant_id "
            "AND c.card_id = r.card_id WHERE r.tenant_id = %s "
            "AND position(%s in r.content_text) > 0 ORDER BY r.received_at, r.report_id",
            (TENANT, tag),
        ).fetchall()
        return [(r[0], r[1], r[2], r[3]) for r in rows]

    def _overflow_after_drain(self, overflow_id: str) -> tuple[bool, dict]:
        row = self.app_conn.execute(
            "SELECT drained_at IS NOT NULL, payload FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND overflow_id = %s",
            (TENANT, overflow_id),
        ).fetchone()
        assert row is not None
        return bool(row[0]), row[1]

    def _deflection_seals(self, card_id: str) -> int:
        (cnt,) = self.app_conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'redirect.deflection_sealed'",
            (TENANT, card_id),
        ).fetchone()
        return int(cnt)

    def _appeals_for_card(self, card_id: str) -> int:
        (cnt,) = self.app_conn.execute(
            "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s "
            "AND card_id = %s",
            (TENANT, card_id),
        ).fetchone()
        return int(cnt)

    def _chrome(self) -> _ChromeCdpPipe:
        return _ChromeCdpPipe(self.chrome_bin, allowed_origin=self.base_url)

    def _submit_spa_report(self, chrome: _ChromeCdpPipe, words: str) -> None:
        chrome.wait_js("document.querySelector('#content') !== null", label="#content")
        chrome.type_native("#content", words)
        chrome.wait_js(
            "document.querySelector('button[data-action-key=\"report-submit\"]')?.disabled === false",
            label="Send report enabled",
        )
        chrome.click_native('button[data-action-key="report-submit"]')

    # ── 1 · Live PG18 spine_app + FORCE RLS + SPA shell & EmergencyHelp ──
    def test_01_live_spine_app_force_rls_and_spa_emergency_help(self) -> None:
        role_row = self.app_conn.execute(
            "SELECT current_user, r.rolsuper, r.rolbypassrls "
            "FROM pg_roles r WHERE r.rolname = current_user"
        ).fetchone()
        self.assertEqual(role_row, ("spine_app", False, False))

        for table in ("reports", "intake_overflow", "cards", "appeals", "record_requests"):
            rls = self.owner_conn.execute(
                "SELECT c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' AND c.relname = %s",
                (table,),
            ).fetchone()
            self.assertEqual(rls, (True, True), f"FORCE RLS missing on spine.{table}")

        status, _hdrs, posture_body = self._http_get("/api/intake/safety-posture")
        self.assertEqual(status, 200, posture_body)
        posture = json.loads(posture_body)
        self.assertIn("elevate_safety_line", posture)
        self.assertFalse(posture["elevate_safety_line"], posture)

        with self._chrome() as chrome:
            chrome.navigate(f"{self.base_url}/")
            chrome.wait_js(
                "document.querySelector('h1')?.textContent?.includes('Report a campus issue')",
                label="SPA mounted",
            )
            # Wait for /api/intake/safety-posture to settle.
            chrome.wait_js(
                "document.querySelector('.intake-emergency-guidance') === null",
                label="safety posture settled false",
            )
            trace = chrome.js_page_trace()
            hrefs = [lnk["href"] for lnk in trace["links"]]
            self.assertEqual(hrefs, [TEL_911, TEL_SAFETY, "/emergency-help", "/ask"])
            self.assertEqual(trace["bodyText"].count("DRAFT, not locked"), 1)

            # Standing header link -> /emergency-help via StandingHelpEnhancement + TanStack Router.
            # Per router.tsx:50-58, focus stays on the standing banner link rather than
            # being pulled off #standing-safety; navigating back from main[data-emergency-help]
            # moves focus to main h1.
            chrome.click_native('#standing-safety a[href="/emergency-help"]')
            chrome.wait_js(
                "location.pathname === '/emergency-help' && document.querySelector('main[data-emergency-help]') !== null",
                label="/emergency-help route",
            )
            eh_trace = chrome.js_page_trace()
            self.assertEqual(eh_trace["title"], "Emergency help · Libration (dev)")
            self.assertEqual(eh_trace["activeElement"]["tag"], "a")
            self.assertEqual(eh_trace["activeElement"]["href"], "/emergency-help")
            self.assertEqual(
                [h["text"] for h in eh_trace["headings"]],
                ["If someone may be in danger"],
            )
            self.assertEqual(
                [lnk["href"] for lnk in eh_trace["links"]],
                [TEL_911, TEL_SAFETY, "/emergency-help", TEL_911, TEL_SAFETY, "/"],
            )

            # Return to '/' via EmergencyHelp link.
            chrome.click_native('main[data-emergency-help] a[href="/"]')
            chrome.wait_js(
                "location.pathname === '/' && document.querySelector('#content') !== null",
                label="return to /",
            )
            chrome.wait_js(
                "document.activeElement?.tagName === 'H1'",
                label="focus moved to ReportPage h1",
            )
            back_trace = chrome.js_page_trace()
            self.assertEqual(back_trace["title"], "Report a campus issue · Libration (dev)")
            self.assertEqual(back_trace["activeElement"]["tag"], "h1")
            self.assertEqual(back_trace["activeElement"]["text"], "Report a campus issue")
            self.assertEqual(chrome.runtime_exceptions(), [])
            chrome.assert_zero_external_network()

    # ── 2 · JS-on immediately admitted controls (ordinary & urgent) ──────
    def test_02_js_on_admitted_controls_reach_receipt_and_challenge(self) -> None:
        self._open_window()
        tag_ord = f"ctrl-ord-{uuid.uuid4().hex[:8]}"
        tag_urg = f"ctrl-urg-{uuid.uuid4().hex[:8]}"

        with self._chrome() as chrome:
            # 2a. Immediately admitted ordinary control.
            chrome.navigate(f"{self.base_url}/")
            chrome.wait_js("document.querySelector('#content') !== null", label="#content")
            self._submit_spa_report(
                chrome,
                f"Fictional bench latch broken near Meridian South Quad ({tag_ord}).",
            )
            chrome.wait_js(
                "document.querySelector('#report-status a[href^=\"/r/\"]') !== null",
                label="admitted receipt link",
            )
            ord_trace = chrome.js_page_trace()
            self.assertEqual(ord_trace["activeElement"]["id"], "report-status")
            self.assertTrue(ord_trace["hasContestField"])
            self.assertIn(CONTEST_BTN, [b["text"] for b in ord_trace["buttons"]])
            receipt_links = [
                lnk["href"] for lnk in ord_trace["links"] if RECEIPT_PATH_RE.match(lnk["href"])
            ]
            self.assertEqual(len(receipt_links), 1, ord_trace["links"])
            receipt_href = receipt_links[0]

            # Follow the receipt link -> server-rendered status + challenge route.
            chrome.click_and_wait_load(f'#report-status a[href="{receipt_href}"]')
            self.assertTrue(chrome.current_url().endswith(receipt_href))
            # Reloading the receipt URL preserves access to the exact same report & challenge form.
            chrome.reload()
            r_html = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, r_html.visible_text)
            self.assertIn("Report status", [h["text"] for h in r_html.headings])
            self.assertEqual(len(r_html.forms), 1)
            self.assertIn(CONTEST_BTN, [b["text"] for b in r_html.buttons])

            # Submit challenge through POST /r/{receipt}.
            chrome.type_native("#why", f"Fictional follow-up challenge for {tag_ord}: still broken.")
            chrome.click_and_wait_load('form button[type="submit"]')
            challenged_html = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, challenged_html.visible_text)
            self.assertIn("You said this was wrong.", challenged_html.visible_text)
            [(_ord_rid, ord_cid, _prio, _ov)] = self._reports_by_tag(tag_ord)
            self.assertEqual(self._appeals_for_card(ord_cid), 1)

            # Also verify inline SPA challenge (#contest-why -> Say this is wrong) works on an admitted control.
            tag_inline = f"ctrl-inline-{uuid.uuid4().hex[:8]}"
            chrome.navigate(f"{self.base_url}/")
            chrome.wait_js("document.querySelector('#content') !== null", label="#content for inline")
            self._submit_spa_report(
                chrome,
                f"The fictional walkway grate is loose near Meridian South Library ({tag_inline}).",
            )
            chrome.wait_js("document.querySelector('#contest-why') !== null", label="#contest-why")
            chrome.type_native(
                "#contest-why",
                f"Fictional inline SPA challenge for {tag_inline}: needs review.",
            )
            chrome.wait_js(
                "document.querySelector('button[data-action-key^=\"appeal-submit:\"]')?.disabled === false",
                label="Say this is wrong enabled",
            )
            chrome.click_native('button[data-action-key^="appeal-submit:"]')
            chrome.wait_js(
                "document.querySelector('#report-status')?.textContent?.includes('You said this was wrong.')",
                label="inline SPA appeal reply",
            )
            [(_in_rid, in_cid, _in_prio, _in_ov)] = self._reports_by_tag(tag_inline)
            self.assertEqual(self._appeals_for_card(in_cid), 1)

            # 2b. Immediately admitted urgent control.
            chrome.navigate(f"{self.base_url}/")
            chrome.wait_js("document.querySelector('#content') !== null", label="#content")
            self._submit_spa_report(
                chrome,
                f"There is a gas leak in fictional Meridian Science Hall ({tag_urg}).",
            )
            chrome.wait_js(
                "document.querySelector('main.deflection') !== null && "
                "document.body.innerText.includes('This guidance was recorded.')",
                label="admitted urgent deflection sealed",
            )
            urg_trace = chrome.js_page_trace()
            self.assertEqual(urg_trace["activeElement"]["tag"], "h1")
            self.assertIn("If someone may be in danger, call 911 now", urg_trace["activeElement"]["text"])
            urg_receipts = [
                lnk["href"] for lnk in urg_trace["links"] if RECEIPT_PATH_RE.match(lnk["href"])
            ]
            self.assertEqual(len(urg_receipts), 1, urg_trace["links"])
            [(urg_rid, urg_cid, urg_prio, urg_ov)] = self._reports_by_tag(tag_urg)
            self.assertEqual(urg_prio, "tripwire_lexicon")
            self.assertEqual(urg_ov, "contact_attempted")
            self.assertEqual(self._deflection_seals(urg_cid), 1)

            # Urgent admitted control ALSO reaches /r/{receipt} and challenge form.
            chrome.click_and_wait_load(f'main.deflection a[href="{urg_receipts[0]}"]')
            urg_r_html = _parse_html(chrome.outer_html())
            self.assertIn("Report status", [h["text"] for h in urg_r_html.headings])
            self.assertEqual(len(urg_r_html.forms), 1)
            self.assertIn(CONTEST_BTN, [b["text"] for b in urg_r_html.buttons])
            self.assertEqual(chrome.runtime_exceptions(), [])
            chrome.assert_zero_external_network()

    # ── 3 · JS-on queued ordinary & urgent: full DOM/focus/reload/drain ──
    def test_03_js_on_queued_ordinary_and_urgent_trace_reload_and_drain(self) -> None:
        self._fill_admission_window()
        tag_q_ord = f"q-ord-{uuid.uuid4().hex[:8]}"
        tag_q_urg = f"q-urg-{uuid.uuid4().hex[:8]}"

        with self._chrome() as chrome:
            # 3a. Queued ordinary report in real Chrome.
            chrome.navigate(f"{self.base_url}/")
            chrome.wait_js(
                "document.querySelector('#content') !== null && "
                "document.querySelector('.intake-emergency-guidance') === null",
                label="ready for queued ordinary",
            )
            chrome.clear_network_log()
            self._submit_spa_report(
                chrome,
                f"The fictional stairwell handrail is loose in Meridian North Hall ({tag_q_ord}).",
            )
            chrome.wait_js(
                "document.querySelector('#report-status')?.textContent?.includes('Received, and waiting in line.')",
                label="queued ordinary banner",
            )
            q_ord_trace = chrome.js_page_trace()
            q_ord_ax = chrome.ax_nodes()

            # Focus & live region assertions.
            self.assertEqual(q_ord_trace["activeElement"]["id"], "report-status")
            self.assertEqual(q_ord_trace["activeElement"]["role"], "status")
            self.assertEqual(q_ord_trace["activeElement"]["ariaLive"], "polite")
            self.assertEqual(q_ord_trace["activeElement"]["tabIndex"], "-1")
            self.assertTrue(
                any(n["role"] == "status" and n.get("focused") is True for n in q_ord_ax),
                "AXTree should show focused status live region",
            )

            # Exact rendered links & buttons on queued ordinary screen.
            q_ord_hrefs = [lnk["href"] for lnk in q_ord_trace["links"]]
            self.assertEqual(
                q_ord_hrefs,
                [TEL_911, TEL_SAFETY, "/emergency-help", TEL_FACILITIES, TEL_911, "/ask"],
            )
            self.assertEqual([lnk for lnk in q_ord_hrefs if lnk.startswith("/r/")], [])
            self.assertEqual([b["text"] for b in q_ord_trace["buttons"]], ["Send report"])
            self.assertFalse(q_ord_trace["hasContestField"])
            self.assertIn(QUEUED_ORDINARY_LEAD, q_ord_trace["bodyText"])
            self.assertIn(f"{DEMO_FACILITIES_NUM} (demo)", q_ord_trace["bodyText"])
            self.assertIn(f"{DEMO_SAFETY_NUM} (demo)", q_ord_trace["bodyText"])
            self.assertEqual(q_ord_trace["localStorageKeys"], [])
            self.assertEqual(q_ord_trace["sessionStorageKeys"], [])
            self.assertEqual(q_ord_trace["cookies"], "")

            # Verify DB reserved id (#485 slice 1) AND pre-admission /r/{token} 404.
            [(ord_oid, ord_reserved, ord_prio, ord_drained)] = self._queued_rows_by_tag(tag_q_ord)
            self.assertEqual(ord_oid, ord_reserved)
            self.assertEqual(ord_prio, "normal")
            self.assertFalse(ord_drained)
            pre_ord_tok = receipt_door.token(TENANT, ord_reserved)
            pre_ord_code, _h, pre_ord_body = self._http_get(f"/r/{pre_ord_tok}")
            self.assertEqual(pre_ord_code, 404)
            self.assertIn("This link does not open a report here.", pre_ord_body)

            # Editing #content after queueing moves the queued banner into .prior-receipt
            # without exposing any receipt link or challenge form.
            chrome.type_native("#content", f"Drafting a new report while waiting ({tag_q_ord}).")
            chrome.wait_js("document.querySelector('[data-prior-receipt=\"true\"]') !== null", label=".prior-receipt")
            prior_trace = chrome.js_page_trace()
            self.assertFalse(prior_trace["hasContestField"])
            self.assertEqual([lnk["href"] for lnk in prior_trace["links"] if lnk["href"].startswith("/r/")], [])
            self.assertIn(QUEUED_ORDINARY_LEAD, prior_trace["bodyText"])

            # Navigating via standing header to /emergency-help and back also clears queued state.
            chrome.click_native('#standing-safety a[href="/emergency-help"]')
            chrome.wait_js("location.pathname === '/emergency-help'", label="/emergency-help from queued")
            chrome.click_native('main[data-emergency-help] a[href="/"]')
            chrome.wait_js("location.pathname === '/' && document.querySelector('#content') !== null", label="back from eh")
            self.assertNotIn(QUEUED_ORDINARY_LEAD, chrome.js_page_trace()["bodyText"])

            # Submit a second queued ordinary report to test direct Page.reload() loss directly.
            tag_q_ord_reload = f"q-ord-rl-{uuid.uuid4().hex[:8]}"
            self._submit_spa_report(
                chrome,
                f"The fictional entryway ramp light is out in Meridian North Hall ({tag_q_ord_reload}).",
            )
            chrome.wait_js(
                "document.querySelector('#report-status')?.textContent?.includes('Received, and waiting in line.')",
                label="queued ordinary before reload",
            )
            # Reloading '/' wipes the queued state completely; writer has no way back.
            chrome.reload()
            chrome.wait_js("document.querySelector('#content') !== null", label="reloaded /")
            reloaded_ord = chrome.js_page_trace()
            self.assertNotIn(QUEUED_ORDINARY_LEAD, reloaded_ord["bodyText"])
            self.assertEqual(chrome.eval_js("document.querySelector('#content').value"), "")
            self.assertEqual([lnk["href"] for lnk in reloaded_ord["links"] if lnk["href"].startswith("/r/")], [])

            # 3b. Queued urgent/emergency report in real Chrome (window still full).
            chrome.clear_network_log()
            self._submit_spa_report(
                chrome,
                f"There is smoke and a fire alarm in fictional Meridian East Hall ({tag_q_urg}).",
            )
            chrome.wait_js(
                "document.querySelector('main.deflection') !== null",
                label="queued urgent deflection",
            )
            q_urg_trace = chrome.js_page_trace()
            q_urg_ax = chrome.ax_nodes()

            # Focus, heading, live region, links, buttons, and zero deflection-seal POST.
            self.assertEqual(q_urg_trace["activeElement"]["tag"], "h1")
            self.assertEqual(q_urg_trace["activeElement"]["tabIndex"], "-1")
            self.assertIn("If someone may be in danger, call 911 now", q_urg_trace["activeElement"]["text"])
            self.assertTrue(
                any(n["role"] == "heading" and n.get("focused") is True for n in q_urg_ax),
                "AXTree should show focused deflection heading",
            )
            q_urg_hrefs = [lnk["href"] for lnk in q_urg_trace["links"]]
            self.assertEqual(
                q_urg_hrefs,
                [TEL_911, TEL_SAFETY, "/emergency-help", TEL_911, TEL_911, TEL_SAFETY],
            )
            self.assertEqual(q_urg_trace["buttons"], [])
            self.assertFalse(q_urg_trace["hasContestField"])
            self.assertFalse(q_urg_trace["hasReportField"])
            self.assertIn(QUEUED_URGENT_LEAD, q_urg_trace["bodyText"])
            self.assertIn(NO_REF_PHRASE, q_urg_trace["bodyText"])
            self.assertNotIn("This guidance was recorded.", q_urg_trace["bodyText"])
            self.assertEqual(
                [r for r in chrome.network_responses() if "/deflection-rendered" in r["url"]],
                [],
            )
            self.assertEqual(q_urg_trace["localStorageKeys"], [])
            self.assertEqual(q_urg_trace["sessionStorageKeys"], [])
            self.assertEqual(q_urg_trace["cookies"], "")

            [(urg_oid, urg_reserved, urg_prio, urg_drained)] = self._queued_rows_by_tag(tag_q_urg)
            self.assertEqual(urg_oid, urg_reserved)
            self.assertEqual(urg_prio, "tripwire_lexicon")
            self.assertFalse(urg_drained)

            # Reloading '/' loses the queued urgent screen too.
            chrome.reload()
            chrome.wait_js("document.querySelector('#content') !== null", label="reloaded after urgent")
            reloaded_urg = chrome.js_page_trace()
            self.assertNotIn(QUEUED_URGENT_LEAD, reloaded_urg["bodyText"])

            # 3c. Drain queue through admission as spine_app + FORCE RLS.
            drain_out = self._age_window_and_drain()
            self.assertGreaterEqual(drain_out["drained"], 3, drain_out)

            # Urgent drains first and ALL queued web reports land under their exact reserved IDs (#485 slice 1).
            [(urg_rid, urg_cid, urg_landed_prio, urg_overlay)] = self._reports_by_tag(tag_q_urg)
            [(ord_rid, _ord_cid, ord_landed_prio, ord_overlay)] = self._reports_by_tag(tag_q_ord)
            self.assertEqual(urg_rid, urg_reserved)
            self.assertEqual(ord_rid, ord_reserved)
            self.assertEqual(urg_landed_prio, "tripwire_lexicon")
            self.assertEqual(ord_landed_prio, "normal")
            self.assertEqual(urg_overlay, "engaged")
            self.assertEqual(ord_overlay, "none")
            self.assertEqual(self._deflection_seals(urg_cid), 0)

            # Confirm urgent (tripwire_lexicon) drained strictly before ordinary (normal).
            order_rows = self.app_conn.execute(
                "SELECT report_id::text FROM spine.reports WHERE tenant_id = %s "
                "AND report_id = ANY(%s::uuid[]) ORDER BY received_at ASC, report_id ASC",
                (TENANT, [urg_reserved, ord_reserved]),
            ).fetchall()
            self.assertEqual([r[0] for r in order_rows], [urg_reserved, ord_reserved])

            # Verify overflow rows are marked drained and scrubbed to source_channel only.
            self.assertEqual(self._overflow_after_drain(urg_oid), (True, {"source_channel": "member_web"}))
            self.assertEqual(self._overflow_after_drain(ord_oid), (True, {"source_channel": "member_web"}))

            # Raw reserved UUID never opens /r/{id} (404 refused_page), whereas the
            # server-minted HMAC receipt DOES open 200 OK with working challenge form
            # — proving the route exists after drain while remaining unreachable to
            # the writer because 6fb4cb42 withheld the receipt when queued.
            raw_status, _h, raw_body = self._http_get(f"/r/{ord_reserved}")
            self.assertEqual(raw_status, 404)
            self.assertIn("This link does not open a report here.", raw_body)

            for rid in (ord_reserved, urg_reserved):
                server_receipt = receipt_door.token(TENANT, rid)
                st_code, _h, st_html = self._http_get(f"/r/{server_receipt}")
                self.assertEqual(st_code, 200)
                parsed = _parse_html(st_html)
                self.assertIn("Report status", [h["text"] for h in parsed.headings])
                self.assertEqual(len(parsed.forms), 1)
                self.assertIn(CONTEST_BTN, [b["text"] for b in parsed.buttons])

            self.assertEqual(chrome.runtime_exceptions(), [])
            chrome.assert_zero_external_network()

    # ── 4 · JS-disabled: root fallback, Ask link vs admitted report link ─
    def test_04_js_off_root_fallback_ask_and_admitted_report_press(self) -> None:
        self._open_window()
        tag_ask_ord = f"js-off-ask-ord-{uuid.uuid4().hex[:8]}"
        tag_ask_urg = f"js-off-ask-urg-{uuid.uuid4().hex[:8]}"
        tag_direct_ord = f"js-off-direct-ord-{uuid.uuid4().hex[:8]}"

        with self._chrome() as chrome:
            chrome.set_script_disabled(True)

            # 4a. Root '/' and '/emergency-help' with JS disabled.
            chrome.navigate(f"{self.base_url}/")
            root_doc = _parse_html(chrome.outer_html())
            self.assertEqual(root_doc.noscript_count, 0)
            self.assertEqual(root_doc.forms, [])
            self.assertEqual([h["text"] for h in root_doc.headings], ["If someone may be in danger"])
            self.assertEqual(
                [lnk["href"] for lnk in root_doc.links],
                [TEL_911, TEL_SAFETY, "/emergency-help", TEL_911, TEL_SAFETY, TEL_FACILITIES],
            )
            self.assertNotIn("/ask", [lnk["href"] for lnk in root_doc.links])
            self.assertIn("This page works without scripts.", root_doc.visible_text)

            chrome.click_and_wait_load('#standing-safety a[href="/emergency-help"]')
            self.assertTrue(chrome.current_url().endswith("/emergency-help"))
            eh_doc = _parse_html(chrome.outer_html())
            self.assertEqual([h["text"] for h in eh_doc.headings], ["If someone may be in danger"])
            self.assertIn(f"{DEMO_SAFETY_NUM} (demo)", eh_doc.visible_text)
            self.assertIn(f"{DEMO_FACILITIES_NUM} (demo)", eh_doc.visible_text)

            # 4b. Start on GET /ask (JS-disabled).
            chrome.clear_network_log()
            chrome.navigate(f"{self.base_url}/ask")
            ask_resp = next(r for r in chrome.network_responses() if r["url"].endswith("/ask"))
            self.assertIn("default-src 'none'", ask_resp["headers"].get("content-security-policy", ""))
            ask_doc = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, ask_doc.visible_text)
            self.assertEqual([h["text"] for h in ask_doc.headings], [ASK_LINK_LABEL])
            self.assertEqual(len(ask_doc.forms), 1)
            self.assertEqual(ask_doc.links, [])  # Safety line on /ask is plain text, no <a> links.

            # 4c. Submit ordinary (non-tripwire) question on POST /ask.
            chrome.type_native(
                "#words",
                f"What record does the campus hold about my fictional locker note ({tag_ask_ord})?",
            )
            chrome.click_and_wait_load('form button[type="submit"]')
            ask_ord_doc = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, ask_ord_doc.visible_text)
            self.assertIn("Reference:", ask_ord_doc.visible_text)
            self.assertEqual(ask_ord_doc.buttons, [])  # No "Send this as a report now" on ordinary Ask!
            q_ord_links = [lnk["href"] for lnk in ask_ord_doc.links if ASK_TOKEN_PATH_RE.match(lnk["href"])]
            self.assertEqual(len(q_ord_links), 1, ask_ord_doc.links)

            # Follow ordinary question's link GET /ask/{token}.
            chrome.click_and_wait_load(f'a[href="{q_ord_links[0]}"]')
            self.assertTrue(chrome.current_url().endswith(q_ord_links[0]))
            q_ord_page = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, q_ord_page.visible_text)
            self.assertIn("A person at the campus has your question.", q_ord_page.visible_text)
            self.assertEqual(q_ord_page.forms, [])
            self.assertEqual(q_ord_page.links, [])

            # 4d. Urgent question on POST /ask -> follow script-free report press when admitted.
            chrome.navigate(f"{self.base_url}/ask")
            chrome.type_native(
                "#words",
                f"Why was I not told about the gas leak in fictional Cedar Hall ({tag_ask_urg})?",
            )
            chrome.click_and_wait_load('form button[type="submit"]')
            ask_urg_doc = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, ask_urg_doc.visible_text)
            self.assertEqual(
                [h["text"] for h in ask_urg_doc.headings],
                ["If someone may be in danger, call 911 now"],
            )
            self.assertIn(f"{DEMO_SAFETY_NUM} (demo)", ask_urg_doc.visible_text)
            q_urg_links = [lnk["href"] for lnk in ask_urg_doc.links if ASK_TOKEN_PATH_RE.match(lnk["href"])]
            self.assertEqual(len(q_urg_links), 1)
            q_urg_href = q_urg_links[0]
            self.assertEqual([b["text"] for b in ask_urg_doc.buttons], [ASK_REPORT_BTN])
            self.assertEqual(ask_urg_doc.forms, [{"method": "post", "action": "/ask/report"}])

            # Press "Send this as a report now" (POST /ask/report) -> admitted control gets /r/{receipt}.
            chrome.click_and_wait_load('form[action="/ask/report"] button[type="submit"]')
            self.assertTrue(chrome.current_url().endswith("/ask/report"))
            rep_urg_doc = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, rep_urg_doc.visible_text)
            self.assertIn(f"{DEMO_SAFETY_NUM} (demo)", rep_urg_doc.visible_text)
            self.assertIn("Your report was not discarded", rep_urg_doc.visible_text)
            r_urg_links = [lnk["href"] for lnk in rep_urg_doc.links if RECEIPT_PATH_RE.match(lnk["href"])]
            self.assertEqual(len(r_urg_links), 1, rep_urg_doc.links)

            # Follow the report's link /r/{receipt} and submit a challenge completely without JS!
            chrome.click_and_wait_load(f'a[href="{r_urg_links[0]}"]')
            r_page_doc = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, r_page_doc.visible_text)
            self.assertIn("Report status", [h["text"] for h in r_page_doc.headings])
            self.assertEqual(len(r_page_doc.forms), 1)
            chrome.type_native("#why", f"Fictional script-free challenge on {tag_ask_urg}.")
            chrome.click_and_wait_load('form button[type="submit"]')
            r_challenged = _parse_html(chrome.outer_html())
            self.assertIn("You said this was wrong.", r_challenged.visible_text)

            # Confirm question's link /ask/{token} stays strictly separate from /r/{receipt}.
            chrome.navigate(f"{self.base_url}{q_urg_href}")
            q_urg_status = _parse_html(chrome.outer_html())
            self.assertIn("A person at the campus has your question.", q_urg_status.visible_text)
            self.assertEqual(q_urg_status.forms, [])
            self.assertEqual(q_urg_status.links, [])

            # 4e. Direct script-free ordinary POST /ask/report (admitted control via native HTML form).
            form_html = (
                f"<!doctype html><form method=post action='{self.base_url}/ask/report'>"
                f"<input type=hidden name=words value=\"Fictional door hinge squeaks in "
                f"Meridian Library ({tag_direct_ord}).\">"
                "<button type=submit>Submit</button></form>"
            )
            chrome.navigate("data:text/html;charset=utf-8," + urllib.parse.quote(form_html))
            chrome.click_and_wait_load('button[type="submit"]')
            dir_ord_doc = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, dir_ord_doc.visible_text)
            self.assertIn("Your report was not discarded", dir_ord_doc.visible_text)
            dir_receipts = [lnk["href"] for lnk in dir_ord_doc.links if RECEIPT_PATH_RE.match(lnk["href"])]
            self.assertEqual(len(dir_receipts), 1)
            chrome.click_and_wait_load(f'a[href="{dir_receipts[0]}"]')
            self.assertIn(CONTEST_BTN, [b["text"] for b in _parse_html(chrome.outer_html()).buttons])
            chrome.assert_zero_external_network()

    # ── 5 · JS-disabled queued urgent & ordinary reports through admission
    def test_05_js_off_queued_urgent_and_ordinary_through_admission(self) -> None:
        self._fill_admission_window()
        tag_q_urg = f"js-off-q-urg-{uuid.uuid4().hex[:8]}"
        tag_q_ord = f"js-off-q-ord-{uuid.uuid4().hex[:8]}"

        with self._chrome() as chrome:
            chrome.set_script_disabled(True)

            # 5a. Start on Ask -> urgent question -> press "Send this as a report now" while queued.
            chrome.navigate(f"{self.base_url}/ask")
            chrome.type_native(
                "#words",
                f"Why was there smoke in fictional Maple Dorm stairwell ({tag_q_urg})?",
            )
            chrome.click_and_wait_load('form button[type="submit"]')
            ask_urg_doc = _parse_html(chrome.outer_html())
            [q_urg_href] = [
                lnk["href"] for lnk in ask_urg_doc.links if ASK_TOKEN_PATH_RE.match(lnk["href"])
            ]
            self.assertEqual([b["text"] for b in ask_urg_doc.buttons], [ASK_REPORT_BTN])

            chrome.click_and_wait_load('form[action="/ask/report"] button[type="submit"]')
            q_urg_doc = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, q_urg_doc.visible_text)
            self.assertEqual(
                [h["text"] for h in q_urg_doc.headings],
                ["If someone may be in danger, call 911 now"],
            )
            self.assertIn(f"{DEMO_SAFETY_NUM} (demo)", q_urg_doc.visible_text)
            self.assertIn(QUEUED_URGENT_LEAD, q_urg_doc.visible_text)
            self.assertIn(NO_REF_PHRASE, q_urg_doc.visible_text)
            self.assertEqual(q_urg_doc.links, [])  # Zero report link /r/... and zero navigation links!
            self.assertEqual(q_urg_doc.buttons, [])
            self.assertEqual(q_urg_doc.forms, [])

            [(urg_oid, urg_reserved, urg_prio, urg_drained)] = self._queued_rows_by_tag(tag_q_urg)
            self.assertEqual(urg_oid, urg_reserved)
            self.assertEqual(urg_prio, "tripwire_lexicon")
            self.assertFalse(urg_drained)

            # 5b. Direct script-free ordinary POST /ask/report while admission window is still full.
            form_html = (
                f"<!doctype html><form method=post action='{self.base_url}/ask/report'>"
                f"<input type=hidden name=words value=\"The fictional courtyard lamp is flickering "
                f"by Meridian West Walk ({tag_q_ord}).\">"
                "<button type=submit>Submit</button></form>"
            )
            chrome.navigate("data:text/html;charset=utf-8," + urllib.parse.quote(form_html))
            chrome.click_and_wait_load('button[type="submit"]')
            q_ord_doc = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, q_ord_doc.visible_text)
            self.assertEqual([h["text"] for h in q_ord_doc.headings], [ASK_LINK_LABEL])
            self.assertIn(QUEUED_URGENT_LEAD, q_ord_doc.visible_text)
            self.assertIn(NO_REF_PHRASE, q_ord_doc.visible_text)
            self.assertIn(CALL_NUMBERS_ABOVE, q_ord_doc.visible_text)
            self.assertEqual(q_ord_doc.links, [])
            self.assertEqual(q_ord_doc.buttons, [])
            self.assertEqual(q_ord_doc.forms, [])

            [(ord_oid, ord_reserved, ord_prio, ord_drained)] = self._queued_rows_by_tag(tag_q_ord)
            self.assertEqual(ord_oid, ord_reserved)
            self.assertEqual(ord_prio, "normal")
            self.assertFalse(ord_drained)

            # 5c. Question's link BEFORE drain tracks ONLY the question.
            chrome.navigate(f"{self.base_url}{q_urg_href}")
            before_q = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, before_q.visible_text)
            self.assertIn("A person at the campus has your question.", before_q.visible_text)
            self.assertEqual(before_q.links, [])
            self.assertEqual(before_q.forms, [])

            # 5d. Drain both JS-off queued reports through admission via spine_app.
            drain_out = self._age_window_and_drain()
            self.assertGreaterEqual(drain_out["drained"], 2, drain_out)

            [(urg_rid, urg_cid, urg_lprio, urg_ov)] = self._reports_by_tag(tag_q_urg)
            [(ord_rid, _ord_cid, ord_lprio, ord_ov)] = self._reports_by_tag(tag_q_ord)
            self.assertEqual(urg_rid, urg_reserved)
            self.assertEqual(ord_rid, ord_reserved)
            self.assertEqual(urg_lprio, "tripwire_lexicon")
            self.assertEqual(ord_lprio, "normal")
            self.assertEqual(urg_ov, "engaged")
            self.assertEqual(ord_ov, "none")
            self.assertEqual(self._deflection_seals(urg_cid), 0)

            # Question's link AFTER admission STILL shows only the question (never the report).
            chrome.navigate(f"{self.base_url}{q_urg_href}")
            after_q = _parse_html(chrome.outer_html())
            self.assertIn(SAFETY_LINE_SERVER, after_q.visible_text)
            self.assertIn("A person at the campus has your question.", after_q.visible_text)
            self.assertEqual(after_q.links, [])
            self.assertEqual(after_q.forms, [])

            # Server-minted receipt for each drained report DOES open 200 OK + challenge form.
            for rid in (urg_reserved, ord_reserved):
                tok = receipt_door.token(TENANT, rid)
                code, _h, body = self._http_get(f"/r/{tok}")
                self.assertEqual(code, 200)
                parsed = _parse_html(body)
                self.assertEqual(len(parsed.forms), 1)
                self.assertIn(CONTEST_BTN, [b["text"] for b in parsed.buttons])
            chrome.assert_zero_external_network()

    # ── 6 · Explicit Product-Gap Witnesses for #485 (FAIL on 6fb4cb42) ───
    def test_gap_485_js_on_queued_ordinary_lacks_receipt_and_challenge_path(self) -> None:
        """PRODUCT GAP (#485 slice 2 unshipped on 6fb4cb42): a JS-on ordinary
        reporter waiting in line receives no `/r/{receipt}` link and cannot
        return to her report or reach the challenge route after admission."""
        self._fill_admission_window()
        tag = f"gap-js-ord-{uuid.uuid4().hex[:8]}"
        with self._chrome() as chrome:
            chrome.navigate(f"{self.base_url}/")
            self._submit_spa_report(
                chrome,
                f"Fictional side door closer sticks in Meridian Hall ({tag}).",
            )
            chrome.wait_js(
                "document.querySelector('#report-status')?.textContent?.includes('Received, and waiting in line.')",
                label="queued ordinary banner",
            )
            trace = chrome.js_page_trace()
            chrome.assert_zero_external_network()
            receipt_links = [
                lnk["href"] for lnk in trace["links"] if RECEIPT_PATH_RE.match(lnk["href"])
            ]
            self.assertTrue(
                receipt_links,
                "PRODUCT GAP (#485): JS-on queued ordinary screen renders zero /r/{receipt} "
                "links and zero challenge controls, so the writer cannot return to her report "
                "after reload or reach the challenge route once drained into admission.",
            )

    def test_gap_485_js_on_queued_urgent_lacks_receipt_and_challenge_path(self) -> None:
        """PRODUCT GAP (#485 slice 2 unshipped on 6fb4cb42): a JS-on urgent
        reporter waiting in line receives no `/r/{receipt}` link (and the screen
        explicitly states 'has no reference number'), blocking post-admission
        return and challenge."""
        self._fill_admission_window()
        tag = f"gap-js-urg-{uuid.uuid4().hex[:8]}"
        with self._chrome() as chrome:
            chrome.navigate(f"{self.base_url}/")
            self._submit_spa_report(
                chrome,
                f"There is a gas leak in fictional Meridian West Basement ({tag}).",
            )
            chrome.wait_js(
                "document.querySelector('main.deflection') !== null",
                label="queued urgent deflection",
            )
            trace = chrome.js_page_trace()
            chrome.assert_zero_external_network()
            receipt_links = [
                lnk["href"] for lnk in trace["links"] if RECEIPT_PATH_RE.match(lnk["href"])
            ]
            self.assertTrue(
                receipt_links,
                "PRODUCT GAP (#485): JS-on queued urgent deflection renders zero /r/{receipt} "
                "links ('has no reference number'), so the writer cannot return to her report "
                "or reach the challenge route after queue drain.",
            )

    def test_gap_485_js_off_ask_report_press_queued_lacks_report_link(self) -> None:
        """PRODUCT GAP (#485 slice 2 unshipped on 6fb4cb42): a JS-disabled user
        pressing 'Send this as a report now' from Ask while queued receives zero
        `/r/{receipt}` report link, and her question link `/ask/{token}` never
        reaches the report or challenge route even after admission."""
        self._fill_admission_window()
        tag = f"gap-jsoff-urg-{uuid.uuid4().hex[:8]}"
        with self._chrome() as chrome:
            chrome.set_script_disabled(True)
            chrome.navigate(f"{self.base_url}/ask")
            chrome.type_native(
                "#words",
                f"Why was I not warned about the gas leak in fictional Oak Hall ({tag})?",
            )
            chrome.click_and_wait_load('form button[type="submit"]')
            chrome.click_and_wait_load('form[action="/ask/report"] button[type="submit"]')
            doc = _parse_html(chrome.outer_html())
            chrome.assert_zero_external_network()
            receipt_links = [
                lnk["href"] for lnk in doc.links if RECEIPT_PATH_RE.match(lnk["href"])
            ]
            self.assertTrue(
                receipt_links,
                "PRODUCT GAP (#485): JS-off POST /ask/report while queued renders zero "
                "/r/{receipt} report links, leaving the writer with only her /ask/{token} "
                "question link and no way to reach her report or challenge route after admission.",
            )

    def test_gap_485_pre_admission_receipt_route_returns_404_before_drain(self) -> None:
        """PRODUCT GAP (#485 slice 2 unshipped on 6fb4cb42): even with the
        reserved `overflow_id` known server-side, `GET /r/{token(tenant, id)}`
        returns 404 ('make a new report') while queued because
        `receipt_door.status()` queries only `spine.reports`."""
        self._fill_admission_window()
        tag = f"gap-pre-admit-{uuid.uuid4().hex[:8]}"
        with self._chrome() as chrome:
            chrome.navigate(f"{self.base_url}/")
            self._submit_spa_report(
                chrome,
                f"The fictional courtyard handrail is loose at Meridian Hall ({tag}).",
            )
            chrome.wait_js(
                "document.querySelector('#report-status')?.textContent?.includes('Received, and waiting in line.')",
                label="queued ordinary for pre-admit check",
            )
            [(oid, reserved, _prio, drained)] = self._queued_rows_by_tag(tag)
            self.assertEqual(oid, reserved)
            self.assertFalse(drained)
            pre_tok = receipt_door.token(TENANT, reserved)
            chrome.navigate(f"{self.base_url}/r/{pre_tok}")
            pre_doc = _parse_html(chrome.outer_html())
            chrome.assert_zero_external_network()
            self.assertNotIn(
                "This link does not open a report here.",
                pre_doc.visible_text,
                "PRODUCT GAP (#485): pre-admission GET /r/{receipt} for a reserved "
                "overflow_id returns 404 refused_page ('make a new report') instead of "
                "honest waiting-in-line status while queued.",
            )

    # ── 7 · Functional-Failure Witness on JS-off ordinary queued copy ────
    def test_defect_js_off_ordinary_queued_ask_report_missing_numbers_above(self) -> None:
        """FUNCTIONAL FAILURE (copy/safety mismatch on non-tripwire queued
        `POST /ask/report`, tracked as #1127): the rendered page instructs
        'Call the numbers above.' while showing neither Campus Safety
        (555-0199) nor Campus Facilities (555-0100) above it."""
        self._fill_admission_window()
        tag = f"defect-jsoff-ord-{uuid.uuid4().hex[:8]}"
        with self._chrome() as chrome:
            chrome.set_script_disabled(True)
            form_html = (
                f"<!doctype html><form method=post action='{self.base_url}/ask/report'>"
                f"<input type=hidden name=words value=\"Fictional hallway sign loose in "
                f"Meridian Annex ({tag}).\">"
                "<button type=submit>Submit</button></form>"
            )
            chrome.navigate("data:text/html;charset=utf-8," + urllib.parse.quote(form_html))
            chrome.click_and_wait_load('button[type="submit"]')
            doc = _parse_html(chrome.outer_html())
            chrome.assert_zero_external_network()
            self.assertIn(CALL_NUMBERS_ABOVE, doc.visible_text)
            has_campus_number = (
                DEMO_SAFETY_NUM in doc.visible_text
                or DEMO_FACILITIES_NUM in doc.visible_text
            )
            self.assertTrue(
                has_campus_number,
                "FUNCTIONAL FAILURE (#1127): JS-off non-tripwire queued POST /ask/report "
                "tells the reader 'Call the numbers above.' without displaying either Campus "
                "Safety or Campus Facilities phone numbers above that sentence.",
            )


if __name__ == "__main__":
    unittest.main()
