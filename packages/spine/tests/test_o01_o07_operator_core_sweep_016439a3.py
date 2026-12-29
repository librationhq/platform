"""Independent live full-stack + real-Chrome UX sweep for Operator Core tasks
O01, O02, O03, O05, O06, and O07 on landed main commit 016439a3.

Exercises live Docker PostgreSQL 18 (via ``db_util``), live loopback FastAPI
(serving a fresh Vite build into a temporary directory), and real headless
Google Chrome via offline/loopback ``--remote-debugging-pipe`` with
``Accessibility.getFullAXTree`` and keyboard navigation.

Structure:
- Six passing control tests (one per task O01, O02, O03, O05, O06, O07) prove
  what works end-to-end across UI and API today on 016439a3.
- Twelve targeted PG/FF witness tests assert normative task requirements from
  ``exchange/DERIVED-FLOORS-PACKET-r2.md`` (AC-7 rows O01-O07) and fail with
  live Chrome DOM, AXTree, focus, and API-vs-UI evidence where a Product Gap
  (PG) or Functional Failure (FF) blocks completion.

Fictional data only: RFC-2606 ``@example.edu`` addresses and dialable fictional
NANP 555-01xx endpoints. Software sweeps never credit physical AT hardware runs.
"""
from __future__ import annotations

import fcntl
import http.cookiejar
import json
import os
import pathlib
import queue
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
import urllib.request
from datetime import datetime, timedelta, timezone

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import roles, worker  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    APPROVER_AUTHORITY_MESSAGE,
    STALE_REVIEW_MESSAGE,
    rendering_artifact,
)
from packages.spine.notify.reassess import reassess_notice  # noqa: E402
from packages.spine.notify.sms import SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth,
    health_provider,
)
from packages.spine.window import assemble_window  # noqa: E402

T1 = db_util.TENANT
RELEASE = "o01-o07-sweep/v1"
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"

# Seeded seats from migrations 0092 & 0137 (fictional sandbox password).
APPROVER_SEAT = "dean-rivera"
NON_APPROVER_SEAT = "r-okafor"
SHIELD_SEAT = "shield-officer"
SANDBOX_PW = "meridian-sandbox"

HALL = "space-loop-hall"
ANNEX = "space-loop-annex"
DESK = "seat-loop-desk"

WREN = "sweep-wren"
OKAFOR = "sweep-okafor"
NADIA = "sweep-nadia"
TAM = "sweep-tam"
EXTRA = "sweep-extra"

ENDPOINTS = {
    WREN: "+12015550161",
    OKAFOR: "+12015550162",
    NADIA: "+12015550163",
    TAM: "+12015550164",
    EXTRA: "+12015550165",
}
EMAILS = {ref: f"{ref}@example.edu" for ref in ENDPOINTS}
REPORTER_EMAIL = "wren@example.edu"


def _confident(step: str) -> dict:
    base = {"rationale": "sweep fixture", "confidence": 0.9}
    return {
        "u1": {
            **base,
            "campus_relevant": True,
            "emergency_like": False,
            "person_implicating": False,
        },
        "u2": {**base, "leaf": "utility.electric_power"},
        "u3": {
            **base,
            "graph_release_ref": RELEASE,
            "candidates": [
                {"entity_ref": HALL, "rank": 1, "score": 0.95},
                {"entity_ref": ANNEX, "rank": 2, "score": 0.20},
            ],
        },
        "u4": {**base, "urgency": "elevated", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "Loop Hall lost electrical power"},
        "u8": {**base},
    }[step]


def _ambiguous(step: str) -> dict:
    if step == "u3":
        return {
            "rationale": "two plausible spaces match the report",
            "confidence": 0.60,
            "graph_release_ref": RELEASE,
            "candidates": [
                {"entity_ref": HALL, "rank": 1, "score": 0.55},
                {"entity_ref": ANNEX, "rank": 2, "score": 0.50},
            ],
        }
    return _confident(step)


def _annex_only(step: str) -> dict:
    if step == "u3":
        return {
            "rationale": "report names Loop Annex",
            "confidence": 0.95,
            "graph_release_ref": RELEASE,
            "candidates": [
                {"entity_ref": ANNEX, "rank": 1, "score": 0.95},
                {"entity_ref": HALL, "rank": 2, "score": 0.15},
            ],
        }
    return _confident(step)


def _scripted_prompt(
    conn, card_id, step, card_so_far, *, taxonomy_release=None,
    graph_release=None,
) -> str:
    return f"prompt for {step}"


class _FakeSmsWire:
    wire = "fake"

    def __init__(self, refuse=()):
        self.refuse = set(refuse)
        self.sent: list[str] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if endpoint in self.refuse:
            raise SendRefused("carrier refused fictional endpoint")
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class _FakeEmailWire:
    wire = "fake"

    def __init__(self):
        self.sent: list[str] = []

    def send(
        self, *, endpoint: str, subject: str, body: str, client_ref: str,
    ) -> str:
        self.sent.append(endpoint)
        return f"EM-{client_ref[:8]}"


def _find_chrome_binary() -> str:
    env_bin = os.environ.get("CHROME_BIN") or os.environ.get("CHROMIUM_BIN")
    if env_bin and os.path.isfile(env_bin) and os.access(env_bin, os.X_OK):
        return env_bin
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    for candidate in (
        pathlib.Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
        pathlib.Path("/Applications/Chromium.app/Contents/MacOS/Chromium"),
        pathlib.Path("/usr/bin/google-chrome"),
        pathlib.Path("/usr/bin/chromium"),
    ):
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    raise RuntimeError("No local Chrome or Chromium binary found")


class _CdpPipeBrowser:
    """Minimal portable CDP client driving real headless Chrome over
    ``--remote-debugging-pipe`` (fds 3/4) with zero external network access."""

    def __init__(self, chrome_bin: str, profile_dir: pathlib.Path):
        self._profile_dir = profile_dir
        self._lock = threading.Lock()
        self._next_id = 1
        self._pending: dict[int, queue.Queue] = {}
        self._events: list[dict] = []
        self._closed = False
        self._reader_err: Exception | None = None

        to_chrome_r, to_chrome_w = os.pipe()
        from_chrome_r, from_chrome_w = os.pipe()

        def _wire_pipe_fds():
            os.setsid()
            r_safe = fcntl.fcntl(to_chrome_r, fcntl.F_DUPFD, 10)
            w_safe = fcntl.fcntl(from_chrome_w, fcntl.F_DUPFD, 10)
            os.dup2(r_safe, 3)
            os.dup2(w_safe, 4)
            os.closerange(5, 4096)

        args = [
            chrome_bin,
            "--headless",
            "--disable-gpu",
            "--remote-debugging-pipe",
            "--no-first-run",
            "--no-default-browser-check",
            "--use-mock-keychain",
            "--password-store=basic",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-background-timer-throttling",
            "--disable-renderer-backgrounding",
            "--window-size=1280,900",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            f"--user-data-dir={profile_dir}",
            "about:blank",
        ]
        env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": str(profile_dir.parent),
            "TMPDIR": str(profile_dir.parent),
            "MAC_CHROMIUM_TMPDIR": str(profile_dir.parent),
        }
        try:
            self._proc = subprocess.Popen(
                args,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                close_fds=False,
                preexec_fn=_wire_pipe_fds,
                env=env,
            )
        finally:
            os.close(to_chrome_r)
            os.close(from_chrome_w)

        self._tx_fd = to_chrome_w
        self._rx_fd = from_chrome_r
        self._stderr_chunks: list[bytes] = []
        self._stderr_thread = threading.Thread(
            target=self._drain_stderr, daemon=True,
        )
        self._stderr_thread.start()
        self._reader_thread = threading.Thread(
            target=self._read_loop, daemon=True,
        )
        self._reader_thread.start()

    def _drain_stderr(self) -> None:
        if self._proc.stderr is None:
            return
        try:
            while True:
                chunk = self._proc.stderr.read(4096)
                if not chunk:
                    break
                if len(self._stderr_chunks) < 64:
                    self._stderr_chunks.append(chunk)
        except (OSError, ValueError):
            pass

    def _read_loop(self) -> None:
        buf = bytearray()
        try:
            while True:
                chunk = os.read(self._rx_fd, 65536)
                if not chunk:
                    break
                buf.extend(chunk)
                while True:
                    nul = buf.find(0)
                    if nul < 0:
                        break
                    raw = bytes(buf[:nul])
                    del buf[: nul + 1]
                    msg = json.loads(raw.decode("utf-8"))
                    msg_id = msg.get("id")
                    if msg_id is not None:
                        with self._lock:
                            waiter = self._pending.pop(msg_id, None)
                        if waiter is not None:
                            waiter.put(msg)
                    else:
                        with self._lock:
                            self._events.append(msg)
        except Exception as exc:  # noqa: BLE001
            self._reader_err = exc
        finally:
            with self._lock:
                for waiter in self._pending.values():
                    waiter.put({"error": {"message": "CDP pipe closed"}})
                self._pending.clear()

    def send(
        self,
        method: str,
        params: dict | None = None,
        *,
        session_id: str | None = None,
        timeout: float = 20.0,
    ) -> dict:
        if self._closed:
            raise RuntimeError("CDP browser already closed")
        waiter: queue.Queue = queue.Queue(maxsize=1)
        with self._lock:
            msg_id = self._next_id
            self._next_id += 1
            self._pending[msg_id] = waiter
            payload: dict = {"id": msg_id, "method": method, "params": params or {}}
            if session_id is not None:
                payload["sessionId"] = session_id
            wire = json.dumps(payload).encode("utf-8") + b"\x00"
            view = memoryview(wire)
            sent = 0
            while sent < len(wire):
                sent += os.write(self._tx_fd, view[sent:])
        try:
            reply = waiter.get(timeout=timeout)
        except queue.Empty as exc:
            with self._lock:
                self._pending.pop(msg_id, None)
            extra = ""
            if self._reader_err is not None:
                extra = f" (reader_err={self._reader_err!r})"
            raise TimeoutError(
                f"CDP command timed out: {method}{extra}"
            ) from exc
        if "error" in reply:
            raise RuntimeError(f"CDP {method} failed: {reply['error']}")
        return reply.get("result", {})

    def version(self) -> dict:
        return self.send("Browser.getVersion")

    def open_page(self) -> "_CdpPage":
        ctx = self.send("Target.createBrowserContext", {"disposeOnDetach": True})
        ctx_id = ctx["browserContextId"]
        created = self.send(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": ctx_id},
        )
        target_id = created["targetId"]
        attached = self.send(
            "Target.attachToTarget", {"targetId": target_id, "flatten": True},
        )
        session_id = attached["sessionId"]
        page = _CdpPage(self, target_id, session_id, ctx_id)
        page.call("Page.enable")
        page.call("Runtime.enable")
        page.call("DOM.enable")
        page.call("Accessibility.enable")
        page.call("Network.enable")
        return page

    def close(self) -> None:
        if self._closed:
            return
        try:
            self.send("Browser.close", timeout=5.0)
        except Exception:  # noqa: BLE001
            pass
        self._closed = True
        for fd in (self._tx_fd, self._rx_fd):
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            self._proc.wait(timeout=5.0)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(self._proc.pid, signal.SIGKILL)
            except OSError:
                self._proc.kill()
            self._proc.wait(timeout=5.0)
        self._stderr_thread.join(timeout=2.0)
        if self._proc.stderr is not None:
            try:
                self._proc.stderr.close()
            except OSError:
                pass


class _CdpPage:
    """Single Chrome target session supporting keyboard navigation, JS eval,
    live DOM inspection, and ``Accessibility.getFullAXTree``."""

    def __init__(
        self,
        browser: _CdpPipeBrowser,
        target_id: str,
        session_id: str,
        context_id: str | None = None,
    ):
        self._browser = browser
        self.target_id = target_id
        self.session_id = session_id
        self.context_id = context_id

    def call(
        self, method: str, params: dict | None = None, timeout: float = 20.0,
    ) -> dict:
        return self._browser.send(
            method, params, session_id=self.session_id, timeout=timeout,
        )

    def close(self) -> None:
        try:
            self._browser.send(
                "Target.closeTarget", {"targetId": self.target_id}, timeout=5.0,
            )
        except Exception:  # noqa: BLE001
            pass
        if self.context_id:
            try:
                self._browser.send(
                    "Target.disposeBrowserContext",
                    {"browserContextId": self.context_id},
                    timeout=5.0,
                )
            except Exception:  # noqa: BLE001
                pass

    def clear_cookies(self) -> None:
        params = {"browserContextId": self.context_id} if self.context_id else {}
        self._browser.send("Storage.clearCookies", params)

    def navigate(self, url: str) -> None:
        self.call("Page.navigate", {"url": url})

    def eval(self, expression: str, *, await_promise: bool = True):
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

    def wait_for(
        self, js_predicate: str, *, timeout: float = 10.0, desc: str = "",
    ):
        deadline = time.monotonic() + timeout
        last = None
        while time.monotonic() < deadline:
            last = self.eval(js_predicate)
            if last:
                return last
            time.sleep(0.05)
        body = self.eval("document.body ? document.body.innerText : ''")
        raise AssertionError(
            f"Timed out waiting for {desc or js_predicate}; last={last!r}\n"
            f"--- PAGE TEXT ---\n{body[:2500]}"
        )

    def key_press(
        self,
        key: str,
        code: str,
        windows_vk: int,
        *,
        modifiers: int = 0,
        text: str | None = None,
    ) -> None:
        down: dict = {
            "type": "rawKeyDown",
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": windows_vk,
            "nativeVirtualKeyCode": windows_vk,
            "modifiers": modifiers,
        }
        if text is not None:
            down["text"] = text
            down["unmodifiedText"] = text
        self.call("Input.dispatchKeyEvent", down)
        if text is not None:
            self.call(
                "Input.dispatchKeyEvent",
                {
                    "type": "char",
                    "text": text,
                    "unmodifiedText": text,
                    "key": key,
                    "code": code,
                    "windowsVirtualKeyCode": windows_vk,
                    "modifiers": modifiers,
                },
            )
        self.call(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": windows_vk,
                "nativeVirtualKeyCode": windows_vk,
                "modifiers": modifiers,
            },
        )

    def press_enter(self) -> None:
        self.key_press("Enter", "Enter", 13, text="\r")

    def press_tab(self, *, shift: bool = False) -> None:
        self.key_press("Tab", "Tab", 9, modifiers=8 if shift else 0)

    def insert_text(self, text: str) -> None:
        self.call("Input.insertText", {"text": text})

    def focus_selector(self, selector: str) -> bool:
        ok = self.eval(
            f"""(() => {{
                const el = document.querySelector({json.dumps(selector)});
                if (!el) return false;
                el.scrollIntoView({{ block: 'center' }});
                el.focus();
                return document.activeElement === el;
            }})()"""
        )
        if not ok:
            raise AssertionError(f"Could not focus selector: {selector}")
        return True

    def clear_and_type(self, selector: str, value: str) -> None:
        self.focus_selector(selector)
        self.eval(
            f"""(() => {{
                const el = document.querySelector({json.dumps(selector)});
                if (el && typeof el.select === 'function') el.select();
            }})()"""
        )
        self.key_press("Backspace", "Backspace", 8)
        self.insert_text(value)
        got = self.eval(
            f"document.querySelector({json.dumps(selector)})?.value"
        )
        if got != value:
            raise AssertionError(
                f"Expected {selector} value {value!r}, got {got!r}"
            )

    def select_option(self, selector: str, value: str) -> None:
        self.focus_selector(selector)
        ok = self.eval(
            f"""(() => {{
                const el = document.querySelector({json.dumps(selector)});
                if (!el) return false;
                const setter = Object.getOwnPropertyDescriptor(
                    HTMLSelectElement.prototype, 'value'
                ).set;
                setter.call(el, {json.dumps(value)});
                el.dispatchEvent(new Event('change', {{ bubbles: true }}));
                return el.value === {json.dumps(value)};
            }})()"""
        )
        if not ok:
            raise AssertionError(
                f"Could not select option {value!r} on {selector}"
            )

    def active_element(self) -> dict:
        return self.eval(
            """(() => {
                const el = document.activeElement;
                if (!el) return { tag: null };
                return {
                    tag: el.tagName,
                    id: el.id || '',
                    className: typeof el.className === 'string' ? el.className : '',
                    role: el.getAttribute('role') || '',
                    ariaLive: el.getAttribute('aria-live') || '',
                    text: (el.innerText || el.textContent || '').trim().slice(0, 200),
                    value: 'value' in el ? String(el.value || '') : '',
                };
            })()"""
        )

    def ax_nodes(self) -> list[dict]:
        raw = self.call("Accessibility.getFullAXTree")
        out: list[dict] = []
        for node in raw.get("nodes", []):
            if node.get("ignored"):
                continue
            role = (node.get("role") or {}).get("value", "")
            name = (node.get("name") or {}).get("value", "")
            props = {
                p["name"]: (p.get("value") or {}).get("value")
                for p in node.get("properties", [])
            }
            out.append({"role": role, "name": name, "props": props})
        return out

    def ax_status_texts(self) -> list[str]:
        """Collect live status/alert announcements visible in Chrome's real
        accessibility tree (including text descendants of status nodes)."""
        raw = self.call("Accessibility.getFullAXTree")
        by_id = {n["nodeId"]: n for n in raw.get("nodes", [])}

        def _subtree_text(nid: str) -> str:
            node = by_id.get(nid)
            if not node:
                return ""
            parts: list[str] = []
            name = (node.get("name") or {}).get("value", "")
            if name:
                parts.append(name)
            for cid in node.get("childIds", []):
                sub = _subtree_text(cid)
                if sub and sub not in parts:
                    parts.append(sub)
            return " ".join(parts).strip()

        found: list[str] = []
        for node in raw.get("nodes", []):
            if node.get("ignored"):
                continue
            role = (node.get("role") or {}).get("value", "")
            props = {
                p["name"]: (p.get("value") or {}).get("value")
                for p in node.get("properties", [])
            }
            if role in ("status", "alert") or props.get("live") in (
                "polite", "assertive",
            ):
                txt = _subtree_text(node["nodeId"])
                if txt:
                    found.append(f"[{role or props.get('live')}] {txt}")
        return found


class _HttpApiClient:
    """Real loopback HTTP client against the live uvicorn FastAPI server."""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar),
        )

    def clear_cookies(self) -> None:
        self.jar.clear()

    def request(
        self, method: str, path: str, body: dict | None = None,
    ) -> tuple[int, object]:
        data = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json"} if data is not None else {}
        req = urllib.request.Request(
            self.base_url + path, data=data, headers=headers, method=method,
        )
        try:
            with self.opener.open(req, timeout=15) as resp:
                raw = resp.read().decode("utf-8")
                try:
                    return resp.status, json.loads(raw)
                except ValueError:
                    return resp.status, raw
        except urllib.error.HTTPError as err:
            try:
                raw = err.read().decode("utf-8")
            finally:
                err.close()
            try:
                return err.code, json.loads(raw)
            except ValueError:
                return err.code, raw

    def get(self, path: str) -> tuple[int, object]:
        return self.request("GET", path)

    def post(self, path: str, body: dict | None = None) -> tuple[int, object]:
        return self.request("POST", path, body)

    def sign_in(self, handle: str, password: str = SANDBOX_PW) -> None:
        self.clear_cookies()
        code, body = self.post(
            "/api/console/session/login",
            {"handle": handle, "password": password},
        )
        if code != 200:
            raise AssertionError(f"API login failed for {handle}: {code} {body}")


def _build_vite_console(out_dir: pathlib.Path) -> pathlib.Path:
    web_dir = REPO / "web"
    vite_bin = web_dir / "node_modules" / ".bin" / "vite"
    if not vite_bin.exists():
        raise RuntimeError(f"Vite binary missing at {vite_bin}")
    proc = subprocess.run(
        [str(vite_bin), "build", "--outDir", str(out_dir), "--emptyOutDir"],
        cwd=str(web_dir),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"Vite build failed ({proc.returncode}):\n{proc.stdout}\n{proc.stderr}"
        )
    index_html = out_dir / "index.html"
    if not index_html.is_file():
        raise RuntimeError(f"Vite build did not emit {index_html}")
    return out_dir


class OperatorCoreSweep016439a3(unittest.TestCase):
    """Live PG18 + live FastAPI + real headless Chrome 159 sweep covering
    Operator Core tasks O01, O02, O03, O05, O06, and O07."""

    @classmethod
    def setUpClass(cls):
        cls._saved_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "o01-o07-sweep-session-secret"

        cls._tmp = tempfile.TemporaryDirectory(prefix="libration-o01-o07-")
        tmp_root = pathlib.Path(cls._tmp.name)
        dist_dir = _build_vite_console(tmp_root / "dist")

        from packages.spine.api import app as app_mod

        if app_mod._mounted_console_index(app_mod.app) is None:
            app_mod.mount_console(app_mod.app, dist_dir)

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls._seed_fictional_campus()

        # Launch headless Chrome before starting background server threads
        # so pipe fd wiring happens in a single-threaded process.
        chrome_bin = _find_chrome_binary()
        profile_dir = tmp_root / "chrome-profile"
        profile_dir.mkdir(parents=True, exist_ok=True)
        cls.browser = _CdpPipeBrowser(chrome_bin, profile_dir)
        cls.chrome_version = cls.browser.version()

        # Bind ephemeral loopback port and run real uvicorn FastAPI server.
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", 0))
        sock.listen(64)
        cls._sock = sock
        cls.port = sock.getsockname()[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"

        config = uvicorn.Config(
            app_mod.app,
            host="127.0.0.1",
            port=cls.port,
            log_level="error",
            access_log=False,
        )
        cls._server = uvicorn.Server(config)
        cls._server.install_signal_handlers = lambda: None
        cls._server_thread = threading.Thread(
            target=cls._server.run,
            kwargs={"sockets": [sock]},
            daemon=True,
        )
        cls._server_thread.start()

        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            try:
                with urllib.request.urlopen(
                    f"{cls.base_url}/healthz", timeout=2,
                ) as resp:
                    if resp.status == 200:
                        break
            except Exception:  # noqa: BLE001
                time.sleep(0.05)
        else:
            raise RuntimeError("Loopback FastAPI server did not become ready")

        # Verify SPA shell is served on /console.
        with urllib.request.urlopen(
            f"{cls.base_url}/console", timeout=5,
        ) as resp:
            spa_html = resp.read().decode("utf-8")
            if resp.status != 200 or '<div id="root">' not in spa_html:
                raise RuntimeError("Mounted /console SPA did not serve root HTML")

        cls.api = _HttpApiClient(cls.base_url)
        # Seed Nadia's SMS STOP through the real webhook route.
        code, body = cls.api.post(
            "/webhooks/sms/inbound",
            {"from_number": ENDPOINTS[NADIA], "body": "STOP"},
        )
        if code != 200 or body.get("disposition") != "consent":
            raise RuntimeError(f"Failed to seed Nadia STOP: {code} {body}")

        win, unconfigured = assemble_window(cls.conn, tenant_id=T1)
        if unconfigured is not None:
            raise RuntimeError(f"Campus window unconfigured: {unconfigured}")
        cls.window = staticmethod(win)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "browser"):
            cls.browser.close()
        if hasattr(cls, "_server"):
            cls._server.should_exit = True
            cls._server_thread.join(timeout=5.0)
        if hasattr(cls, "_sock"):
            try:
                cls._sock.close()
            except OSError:
                pass
        if hasattr(cls, "conn"):
            try:
                cls.conn.close()
            except Exception:  # noqa: BLE001
                pass
        if hasattr(cls, "_tmp"):
            cls._tmp.cleanup()
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_util.stop_db()

    @classmethod
    def _seed_fictional_campus(cls) -> None:
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id FROM spine.ontology_types "
                "WHERE kind = 'edge' LIMIT 1"
            )
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'founder (sweep)', "
                "'2026-08-13', 'fictional sweep campus')",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
                (
                    T1,
                    RELEASE,
                    ontology,
                    '{"source":"synthetic fixture","ingestion_run":"o01-o07"}',
                ),
            )
            for node, kind, label in (
                (HALL, "space", "Loop Hall"),
                (ANNEX, "space", "Loop Annex"),
                (DESK, "duty_seat", "Loop Facilities"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s, %s, %s, %s, %s, %s, 'asserted_fact', "
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, ontology, node, kind, label),
                )
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s, %s, %s, 'route_to', %s, %s, 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}', "
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, RELEASE, ontology, HALL, DESK),
            )
            for ref in (WREN, OKAFOR, NADIA, TAM):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, "
                    "'sis.housing', %s, %s)",
                    (
                        T1,
                        ref,
                        HALL,
                        NOW - timedelta(days=30),
                        NOW - timedelta(hours=1),
                        NOW,
                    ),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at) VALUES "
                    "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                    (T1, ref, ENDPOINTS[ref], NOW - timedelta(hours=1), NOW),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                    "channel, endpoint, source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s, %s, 'email', %s, 'sis.contacts', %s, %s, %s)",
                    (
                        T1,
                        ref,
                        EMAILS[ref],
                        NOW - timedelta(hours=1),
                        NOW,
                        ref == NADIA,
                    ),
                )
            # High-need declared dependency for WREN on Loop Hall (O05).
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s, %s, %s, 'space', 'depends on entrance', %s)",
                (T1, WREN, HALL, NOW - timedelta(days=5)),
            )
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                (CAMPUS_TZ, T1),
            )

    def setUp(self):
        self._reset_breaker()
        self.api.clear_cookies()
        self.page = self.browser.open_page()
        self.page.clear_cookies()

    def tearDown(self):
        self._reset_breaker()
        self.page.close()

    # ── Shared database & worker helpers ────────────────────────────────
    def _reset_breaker(self) -> None:
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")

    def _open_breaker(self) -> DbProviderHealth:
        provider = health_provider(self.conn)
        health = DbProviderHealth(
            lambda: psycopg.connect(db_util.DSN, autocommit=True),
            provider=provider,
        )
        for _ in range(10):
            health.record(False)
        self.assertTrue(health.is_open, "durable breaker did not open")
        return health

    def _submit_report(self, text: str) -> str:
        code, body = self.api.post(
            "/api/reports",
            {"reporter_ref": REPORTER_EMAIL, "content_text": text},
        )
        self.assertEqual(code, 200, f"report submit failed: {code} {body}")
        self.assertEqual(body["disposition"], "admitted", body)
        return body["card_id"]

    def _beat(
        self,
        *,
        answers=None,
        sms_wire=None,
        mail_wire=None,
        now: datetime = NOW,
        breaker_provider: str | None = None,
    ) -> dict:
        provider = breaker_provider or health_provider(self.conn)
        mind = None
        if answers is not None:
            mind = worker.Understanding(
                call=lambda step, prompt, on_progress: answers(step),
                prompts_for=_scripted_prompt,
                model_for=lambda step: ("stub-model", "v0"),
                taxonomy_release="issue-taxonomy/v0",
                window_at=self.window,
                health=DbProviderHealth(
                    lambda: psycopg.connect(db_util.DSN, autocommit=True),
                    provider=provider,
                ),
            )
        out = worker.beat(
            self.conn,
            tenant_id=T1,
            adapter=sms_wire or _FakeSmsWire(),
            email_adapter=mail_wire,
            understanding=mind,
            window_at=self.window,
            now=now,
        )
        self.assertEqual(out["errors"], {}, f"worker.beat errors: {out}")
        return out

    def _card_axes(self, card_id: str) -> tuple[str, str, str]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve, protect FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            return cur.fetchone()

    def _notice_of(self, card_id: str) -> tuple[str, str] | None:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT notice_id::text, state FROM spine.notices "
                "WHERE tenant_id = %s AND card_id = %s "
                "AND harm_correction = false "
                "ORDER BY created_at DESC LIMIT 1",
                (T1, card_id),
            )
            row = cur.fetchone()
            return (row[0], row[1]) if row else None

    def _make_routed_draft_card(self, text: str) -> tuple[str, str]:
        card_id = self._submit_report(text)
        b = self._beat(answers=_confident)
        self.assertGreaterEqual(b["understanding"]["drafted"], 1, b)
        notice_info = self._notice_of(card_id)
        self.assertIsNotNone(notice_info, "expected a drafted notice")
        return card_id, notice_info[0]

    # ── Real Chrome UI helpers ──────────────────────────────────────────
    def _sign_in_chrome(
        self, handle: str, *, card_id: str | None = None,
    ) -> None:
        self.page.clear_cookies()
        url = (
            f"{self.base_url}/console?card={card_id}"
            if card_id
            else f"{self.base_url}/console"
        )
        self.page.navigate(url)
        self.page.wait_for(
            "Boolean(document.querySelector('#op-handle'))",
            desc="operator sign-in form",
        )
        self.page.clear_and_type("#op-handle", handle)
        self.page.clear_and_type("#op-password", SANDBOX_PW)
        self.page.press_enter()
        self.page.wait_for(
            """(() => {
                const m = document.querySelector('.mast .meta');
                const t = m ? m.textContent.trim() : '';
                return Boolean(t) && t !== 'no operator signed in'
                    && !document.querySelector('#op-handle');
            })()""",
            desc=f"signed-in masthead for {handle}",
        )

    def _keyboard_confirm_ceremony(
        self, button_selector: str,
    ) -> dict:
        """Exercise the issue-961 accessible keyboard two-step confirm flow:
        Enter on hold button -> verify `.confirmstep` group receives focus ->
        Tab onto Confirm button -> Enter."""
        self.page.focus_selector(button_selector)
        self.page.press_enter()
        self.page.wait_for(
            f"""(() => {{
                const btn = document.querySelector({json.dumps(button_selector)});
                if (!btn) return false;
                const row = btn.closest('.actrow');
                return Boolean(row && row.querySelector('.confirmstep'));
            }})()""",
            desc=f"confirmstep for {button_selector}",
        )
        step_focus = self.page.active_element()
        self.page.press_tab()
        confirm_focus = self.page.active_element()
        self.page.press_enter()
        return {"step_focus": step_focus, "confirm_focus": confirm_focus}

    # ====================================================================
    # O01 — TRIAGE AN ORDINARY REPORT
    # ====================================================================
    def test_o01_control_queue_open_card_keyboard_ratify_and_api_evidence(self):
        self.assertIn("159.", self.chrome_version.get("product", ""), self.chrome_version)
        report_text = "O01 control: lights failed in Loop Hall main corridor."
        card_id = self._submit_report(report_text)
        b1 = self._beat(answers=_ambiguous)
        self.assertGreaterEqual(b1["understanding"]["to_a_human"], 1, b1)
        self.assertEqual(self._card_axes(card_id)[0], "triage_review")

        # Backend API control: /queue + /evidence both serve this card.
        self.api.sign_in(APPROVER_SEAT)
        q_code, q_body = self.api.get("/api/console/queue")
        self.assertEqual(q_code, 200)
        q_row = next(r for r in q_body["rows"] if r["card_id"] == card_id)
        self.assertEqual(q_row["base"], "triage_review")
        self.assertEqual(q_row["assist_state"], "declined")
        self.assertEqual(q_row["content_text"], report_text)

        ev_code, ev_body = self.api.get(f"/api/console/cards/{card_id}/evidence")
        self.assertEqual(ev_code, 200)
        ev_by_step = {row["step"]: row for row in ev_body}
        self.assertIn("u2", ev_by_step)
        self.assertIn("u3", ev_by_step)
        self.assertEqual(ev_by_step["u2"]["claim"]["leaf"], "utility.electric_power")
        self.assertEqual(len(ev_by_step["u3"]["claim"]["candidates"]), 2)

        # Real Chrome 159: sign in, find item in Storm queue, open via keyboard.
        self._sign_in_chrome(APPROVER_SEAT)
        self.page.wait_for(
            f"Boolean(document.querySelector('a[href=\"/console?card={card_id}\"]'))",
            desc="Storm queue card link",
        )
        queue_text = self.page.eval("document.querySelector('.storm')?.innerText || ''")
        self.assertIn(report_text, queue_text)
        self.assertIn("triage_review", queue_text)
        self.assertIn("declined", queue_text)

        self.page.focus_selector(f'a[href="/console?card={card_id}"]')
        self.page.press_enter()
        self.page.wait_for(
            f"""(() => {{
                return window.location.search.includes({json.dumps(card_id)})
                    && Boolean(document.querySelector('section[aria-label="Card work actions"]'));
            }})()""",
            desc="opened card workspace with CardWorkActions",
        )

        # Fill Ratify triage controls and submit via keyboard confirm flow.
        self.page.select_option('[id$="-cwa-ratify-class"]', "utility.electric_power")
        self.page.clear_and_type('[id$="-cwa-ratify-entity"]', HALL)
        self.page.select_option('[id$="-cwa-ratify-urgency"]', "elevated")
        self.page.select_option('[id$="-cwa-ratify-safety"]', "no")
        self.page.clear_and_type(
            '[id$="-cwa-ratify-reason"]',
            "Confirmed corridor outage is inside Loop Hall.",
        )
        ceremony = self._keyboard_confirm_ceremony('[id$="-cwa-ratify-act"]')
        self.assertEqual(ceremony["step_focus"]["role"], "group")
        self.assertIn("Confirm:", ceremony["confirm_focus"]["text"])

        expected_status = f"Triage ratified on card {card_id}."
        self.page.wait_for(
            f"""(() => {{
                const s = document.querySelector(
                    'section[aria-label="Card work actions"] [role="status"]'
                );
                return Boolean(s && s.textContent.includes({json.dumps(expected_status)}));
            }})()""",
            desc="ratify completion live status",
        )
        focus_after = self.page.active_element()
        self.assertEqual(focus_after["role"], "status")
        self.assertIn(expected_status, focus_after["text"])
        ax_statuses = self.page.ax_status_texts()
        self.assertTrue(
            any(expected_status in line for line in ax_statuses),
            f"AXTree missing stratify status: {ax_statuses}",
        )
        self.assertEqual(self._card_axes(card_id)[0], "triaged")

    def test_o01_pg1_card_view_missing_model_claims_and_raw_report_distinction(self):
        report_text = "O01 PG1: elevator lobby lights out in north wing."
        card_id = self._submit_report(report_text)
        self._beat(answers=_ambiguous)

        # API control confirms backend holds rich U1-U4 model claims.
        self.api.sign_in(APPROVER_SEAT)
        ev_code, ev_body = self.api.get(f"/api/console/cards/{card_id}/evidence")
        self.assertEqual(ev_code, 200)
        self.assertGreaterEqual(len(ev_body), 3)

        # Open card directly in real Chrome 159 and inspect card-scoped surfaces
        # and network fetches.
        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Card work actions\"]')) "
            "&& Boolean(document.querySelector('.caseroom'))",
            desc="card workspace loaded",
        )
        fetched_urls = self.page.eval(
            "performance.getEntriesByType('resource').map(e => e.name)"
        )
        evidence_fetched = any(
            f"/api/console/cards/{card_id}/evidence" in u for u in fetched_urls
        )
        card_panels_text = self.page.eval(
            """(() => {
                const parts = [];
                for (const sel of ['.caseroom', 'section[aria-label="Card work actions"]', '.ledgrid']) {
                    const el = document.querySelector(sel);
                    if (el) parts.push(el.innerText);
                }
                return parts.join('\\n');
            })()"""
        )
        self.assertTrue(
            evidence_fetched
            and "two plausible spaces match the report" in card_panels_text
            and report_text in card_panels_text,
            "FINDING O01-PG1 [BLOCKING]: /console never fetches "
            f"GET /api/console/cards/{card_id}/evidence (evidence_fetched="
            f"{evidence_fetched}; api_evidence_steps={[r['step'] for r in ev_body]}) "
            "and the opened card surface renders neither the raw member report "
            "nor U1-U4 model claims/confidences/candidates to distinguish raw "
            "information from model claims before ratification.",
        )

    def test_o01_ff1_open_card_focus_and_stale_queue_after_ratify(self):
        report_text = "O01 FF1: east staircase bulbs flickered off."
        card_id = self._submit_report(report_text)
        self._beat(answers=_ambiguous)

        self._sign_in_chrome(APPROVER_SEAT)
        link_sel = f'a[href="/console?card={card_id}"]'
        self.page.wait_for(
            f"Boolean(document.querySelector({json.dumps(link_sel)}))",
            desc="queue link",
        )
        self.page.focus_selector(link_sel)
        self.page.press_enter()
        self.page.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Card work actions\"]'))",
            desc="card panels mounted",
        )
        focus_after_open = self.page.active_element()

        self.page.select_option('[id$="-cwa-ratify-class"]', "utility.electric_power")
        self.page.clear_and_type('[id$="-cwa-ratify-entity"]', HALL)
        self.page.select_option('[id$="-cwa-ratify-urgency"]', "elevated")
        self.page.select_option('[id$="-cwa-ratify-safety"]', "no")
        self.page.clear_and_type('[id$="-cwa-ratify-reason"]', "Hall staircase verified.")
        self._keyboard_confirm_ceremony('[id$="-cwa-ratify-act"]')
        self.page.wait_for(
            f"document.querySelector('section[aria-label=\"Card work actions\"] [role=\"status\"]')"
            f"?.textContent.includes({json.dumps(card_id)})",
            desc="ratify confirmed",
        )
        time.sleep(0.3)
        queue_row_text = self.page.eval(
            f"""(() => {{
                const a = document.querySelector({json.dumps(link_sel)});
                const card = a ? a.closest('.esccard') : null;
                return card ? card.innerText : '';
            }})()"""
        )
        self.assertTrue(
            focus_after_open["tag"] != "A"
            and "triage_review" not in queue_row_text,
            "FINDING O01-FF1 [BLOCKING]: Activating 'Open card' from Storm leaves "
            f"focus on the queue anchor ({focus_after_open}) instead of moving "
            "into the opened card workspace, AND Storm never subscribes to "
            "useActed/refreshes after ratification — leaving the queue row "
            f"displaying stale state ({queue_row_text!r}) while DB base is "
            f"{self._card_axes(card_id)[0]!r}.",
        )

    # ====================================================================
    # O02 — TRIAGE DURING MODEL DEGRADATION
    # ====================================================================
    def test_o02_control_degraded_banner_health_manual_triage_and_clock_preservation(self):
        self._open_breaker()
        report_text = "O02 control: power outage on Loop Hall second floor during breaker open."
        card_id = self._submit_report(report_text)
        b_deg = self._beat(answers=_confident)
        self.assertEqual(b_deg["understanding"]["to_a_human"], 1, b_deg)
        self.assertEqual(self._card_axes(card_id)[0], "triage_review")

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT c.created_at, r.received_at, r.content_text "
                "FROM spine.cards c JOIN spine.reports r "
                "  ON r.tenant_id = c.tenant_id AND r.card_id = c.card_id "
                "WHERE c.tenant_id = %s AND c.card_id = %s",
                (T1, card_id),
            )
            before_card_created, before_received, before_text = cur.fetchone()

        # API controls: queue raises degraded banner; health reports breaker open.
        self.api.sign_in(APPROVER_SEAT)
        q_code, q_body = self.api.get("/api/console/queue")
        self.assertEqual(q_code, 200)
        self.assertEqual(q_body["assist_banner"], "AI assist degraded — raw triage")
        row = next(r for r in q_body["rows"] if r["card_id"] == card_id)
        self.assertEqual(row["assist_state"], "raw_degraded")

        h_code, h_body = self.api.get("/api/console/health")
        self.assertEqual(h_code, 200)
        self.assertTrue(h_body["provider_breaker_open"])

        # Chrome 159: verify Storm degraded banner & raw intake, expand Console health.
        self._sign_in_chrome(APPROVER_SEAT)
        self.page.wait_for(
            "document.querySelector('.storm .escrefused')?.textContent"
            ".includes('AI assist degraded — raw triage')",
            desc="Storm degraded banner",
        )
        ax_statuses = self.page.ax_status_texts()
        self.assertTrue(
            any("AI assist degraded — raw triage" in s for s in ax_statuses),
            f"AXTree missing degraded status banner: {ax_statuses}",
        )
        storm_text = self.page.eval("document.querySelector('.storm')?.innerText || ''")
        self.assertIn(report_text, storm_text)
        self.assertIn("raw_degraded", storm_text)

        # Expand Console health via keyboard Enter.
        self.page.focus_selector('section[aria-label="Console health"] summary')
        self.page.press_enter()
        self.page.wait_for(
            "document.querySelector('section[aria-label=\"Console health\"]')"
            "?.innerText.includes('open (understanding degraded)')",
            desc="ConsoleHealth open breaker readout",
        )

        # Open degraded card and complete manual triage via keyboard.
        self.page.focus_selector(f'a[href="/console?card={card_id}"]')
        self.page.press_enter()
        self.page.wait_for(
            "Boolean(document.querySelector('[id$=\"-cwa-ratify-act\"]'))",
            desc="Ratify triage form on degraded card",
        )
        self.page.select_option('[id$="-cwa-ratify-class"]', "utility.electric_power")
        self.page.clear_and_type('[id$="-cwa-ratify-entity"]', HALL)
        self.page.select_option('[id$="-cwa-ratify-urgency"]', "urgent")
        self.page.select_option('[id$="-cwa-ratify-safety"]', "yes")
        self.page.clear_and_type(
            '[id$="-cwa-ratify-reason"]',
            "Manual triage during model outage; hall confirmed dark.",
        )
        self._keyboard_confirm_ceremony('[id$="-cwa-ratify-act"]')
        self.page.wait_for(
            f"document.querySelector('section[aria-label=\"Card work actions\"] [role=\"status\"]')"
            f"?.textContent.includes({json.dumps(card_id)})",
            desc="manual triage ratification confirmed",
        )

        # Verify report text + clocks preserved and deterministic Organ 6 runs with NO AI.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT c.created_at, r.received_at, r.content_text "
                "FROM spine.cards c JOIN spine.reports r "
                "  ON r.tenant_id = c.tenant_id AND r.card_id = c.card_id "
                "WHERE c.tenant_id = %s AND c.card_id = %s",
                (T1, card_id),
            )
            after_card_created, after_received, after_text = cur.fetchone()
        self.assertEqual(after_card_created, before_card_created)
        self.assertEqual(after_received, before_received)
        self.assertEqual(after_text, before_text)

        # Worker beat with understanding=None (AI absent) routes + drafts deterministically.
        b_no_ai = self._beat(answers=None)
        self.assertGreaterEqual(b_no_ai["ratified"]["routed"], 1, b_no_ai)
        self.assertGreaterEqual(b_no_ai["ratified"]["drafted"], 1, b_no_ai)
        self.assertEqual(self._card_axes(card_id)[:2], ("active", "owner_assigned"))
        self.assertIsNotNone(self._notice_of(card_id))

    def test_o02_pg1_unconfigured_received_intake_blocked_from_manual_triage(self):
        # Model/understanding worker is unavailable: breaker is open, and a fresh
        # report arrives and stays in base='received' (assist_state='not_run').
        self._open_breaker()
        report_text = "O02 PG1: water leak blocking Loop Hall south entry while AI worker is down."
        card_id = self._submit_report(report_text)
        self.assertEqual(self._card_axes(card_id)[0], "received")

        # API control: ratify refuses 'received' with HTTP 409.
        self.api.sign_in(APPROVER_SEAT)
        r_code, r_body = self.api.post(
            f"/api/console/cards/{card_id}/ratify",
            {
                "issue_class": "utility.electric_power",
                "entity_ref": HALL,
                "urgency": "urgent",
                "safety_adjacent": True,
                "reason": "Manual triage of raw received report during outage.",
            },
        )
        self.assertEqual(r_code, 409, r_body)

        # Chrome 159: attempt manual triage in UI on the received card.
        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('[id$=\"-cwa-ratify-act\"]'))",
            desc="Ratify form mounted on received card",
        )
        self.page.select_option('[id$="-cwa-ratify-class"]', "utility.electric_power")
        self.page.clear_and_type('[id$="-cwa-ratify-entity"]', HALL)
        self.page.select_option('[id$="-cwa-ratify-urgency"]', "urgent")
        self.page.select_option('[id$="-cwa-ratify-safety"]', "yes")
        self.page.clear_and_type(
            '[id$="-cwa-ratify-reason"]',
            "Manual triage while understanding worker is unavailable.",
        )
        self._keyboard_confirm_ceremony('[id$="-cwa-ratify-act"]')
        self.page.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Card work actions\"] .refused'))",
            desc="409 refusal rendered in CardWorkActions",
        )
        ui_refusal = self.page.eval(
            "document.querySelector('section[aria-label=\"Card work actions\"] .refused')?.innerText || ''"
        )
        self.assertEqual(
            self._card_axes(card_id)[0],
            "triaged",
            "FINDING O02-PG1 [BLOCKING]: When AI/understanding is unavailable and "
            "raw actionable intake rests in base='received' (assist_state='not_run'), "
            "both POST /api/console/cards/{id}/ratify (HTTP 409) and CardWorkActions "
            f"refuse manual triage ({ui_refusal!r}); card stays trapped in 'received' "
            "until an automated understanding worker pass fails and moves it to "
            "'triage_review'.",
        )

    # ====================================================================
    # O03 — ROUTE / ASSIGN THROUGH AMBIGUITY
    # ====================================================================
    def test_o03_control_routing_exception_manual_route_override_and_api_controls(self):
        # Active card control: manual route override refused 409 when not routing_exception.
        active_card, _ = self._make_routed_draft_card(
            "O03 control active baseline: Loop Hall panel fault."
        )
        self.api.sign_in(APPROVER_SEAT)
        ref_code, _ = self.api.post(
            f"/api/console/cards/{active_card}/route",
            {"owner_ref": DESK, "reason": "should refuse on active card"},
        )
        self.assertEqual(ref_code, 409)

        # Routing exception card: U3 resolves ANNEX which has no route_to edge.
        exc_text = "O03 control: Loop Annex corridor lights flickering."
        card_id = self._submit_report(exc_text)
        self._beat(answers=_annex_only)
        self.assertEqual(self._card_axes(card_id)[:2], ("routing_exception", "none"))

        # Chrome 159: find routing_exception card in Storm, open, override route by keyboard.
        self._sign_in_chrome(APPROVER_SEAT)
        link_sel = f'a[href="/console?card={card_id}"]'
        self.page.wait_for(
            f"Boolean(document.querySelector({json.dumps(link_sel)}))",
            desc="routing_exception card link in Storm",
        )
        row_text = self.page.eval(
            f"document.querySelector({json.dumps(link_sel)})?.closest('.esccard')?.innerText || ''"
        )
        self.assertIn("routing_exception", row_text)

        self.page.focus_selector(link_sel)
        self.page.press_enter()
        self.page.wait_for(
            "Boolean(document.querySelector('[id$=\"-cwa-route-act\"]'))",
            desc="Manual route override form",
        )
        self.page.clear_and_type('[id$="-cwa-route-owner"]', DESK)
        self.page.clear_and_type(
            '[id$="-cwa-route-reason"]',
            "Loop Facilities covers Annex electrical faults during evening shift.",
        )
        ceremony = self._keyboard_confirm_ceremony('[id$="-cwa-route-act"]')
        self.assertEqual(ceremony["step_focus"]["role"], "group")
        self.assertIn("Confirm:", ceremony["confirm_focus"]["text"])

        expected_status = f"Manual route override recorded for card {card_id}."
        self.page.wait_for(
            f"document.querySelector('section[aria-label=\"Card work actions\"] [role=\"status\"]')"
            f"?.textContent.includes({json.dumps(expected_status)})",
            desc="manual route completion status",
        )
        focus_after = self.page.active_element()
        self.assertEqual(focus_after["role"], "status")
        self.assertIn(expected_status, focus_after["text"])
        self.assertEqual(self._card_axes(card_id)[:2], ("active", "owner_assigned"))

    def test_o03_pg1_ambiguity_candidates_exception_cause_and_owner_choices_missing(self):
        exc_text = "O03 PG1: Loop Annex breaker trip."
        card_id = self._submit_report(exc_text)
        self._beat(answers=_annex_only)
        # Fold route.exception so Ledger shows the sealed chain entry.
        self._beat(answers=None)

        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('[id$=\"-cwa-route-owner\"]')) "
            "&& Boolean(document.querySelector('.ledgrid'))",
            desc="routing_exception card workspace",
        )
        owner_tag = self.page.eval(
            "document.querySelector('[id$=\"-cwa-route-owner\"]')?.tagName || ''"
        )
        owner_list_attr = self.page.eval(
            "document.querySelector('[id$=\"-cwa-route-owner\"]')?.getAttribute('list') || ''"
        )
        card_text = self.page.eval(
            """(() => {
                const out = [];
                for (const sel of ['.caseroom', '.holds', 'section[aria-label="Card work actions"]', '.ledgrid']) {
                    const el = document.querySelector(sel);
                    if (el) out.push(el.innerText);
                }
                return out.join('\\n');
            })()"""
        )
        self.assertTrue(
            (owner_tag == "SELECT" or bool(owner_list_attr))
            and DESK in card_text
            and ANNEX in card_text,
            "FINDING O03-PG1 [BLOCKING]: On a routing_exception card in /console, "
            "neither location candidates (/evidence never fetched), nor the "
            "route.exception payload reason/partial path (Ledger strips payloads), "
            f"nor lawful owning desks ({DESK}) are displayed; Owning desk reference "
            f"is an unassisted bare <{owner_tag}> (list={owner_list_attr!r}).",
        )

    def test_o03_pg2_manual_route_hides_assignment_status_and_strands_notice_drafting(self):
        exc_text = "O03 PG2: Loop Annex power loss requires routing override."
        card_id = self._submit_report(exc_text)
        self._beat(answers=_annex_only)

        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('[id$=\"-cwa-route-act\"]'))",
            desc="Manual route override form",
        )
        self.page.clear_and_type('[id$="-cwa-route-owner"]', DESK)
        self.page.clear_and_type(
            '[id$="-cwa-route-reason"]',
            "Assigned to Loop Facilities desk for Annex power recovery.",
        )
        self._keyboard_confirm_ceremony('[id$="-cwa-route-act"]')
        self.page.wait_for(
            f"document.querySelector('section[aria-label=\"Card work actions\"] [role=\"status\"]')"
            f"?.textContent.includes({json.dumps(card_id)})",
            desc="manual route recorded",
        )

        # Run a subsequent worker beat (no AI) to verify whether any organ drafts
        # a notice for a manually routed card.
        b_after = self._beat(answers=None)
        self.api.sign_in(APPROVER_SEAT)
        n_code, _ = self.api.get(f"/api/console/cards/{card_id}/notices")

        card_text = self.page.eval(
            """(() => {
                const out = [];
                for (const sel of ['.caseroom', '.dispatch', 'section[aria-label="Card work actions"]', '.ledgrid']) {
                    const el = document.querySelector(sel);
                    if (el) out.push(el.innerText);
                }
                return out.join('\\n');
            })()"""
        )
        storm_row = self.page.eval(
            f"document.querySelector('a[href=\"/console?card={card_id}\"]')"
            "?.closest('.esccard')?.innerText || ''"
        )
        self.assertTrue(
            DESK in card_text and "owner_assigned" in card_text and n_code == 200,
            "FINDING O03-PG2 [BLOCKING]: After manual route override moves card to "
            f"DB state {self._card_axes(card_id)!r}, /console displays neither the "
            f"assigned owner ({DESK}) nor 'owner_assigned' status (Storm row stays "
            f"stale: {storm_row!r}), AND subsequent worker.beat drafted ZERO notices "
            f"(GET /notices -> HTTP {n_code}; beat={b_after.get('ratified')}), "
            "leaving CaseRoom permanently stranded at 404 'no case'.",
        )

    # ====================================================================
    # O05 — INSPECT THE PROPOSED AUDIENCE
    # ====================================================================
    def test_o05_control_pre_approval_count_withholding_authority_and_shield_api_gate(self):
        card_id, notice_id = self._make_routed_draft_card(
            "O05 control: Loop Hall power outage affecting four residents."
        )

        # Backend ground truth: rendering_artifact already computes criteria_version
        # and criteria_trace (including WREN's high_need=True declared dependency).
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT snapshot_id::text, graph_release_ref, criteria_version "
                "FROM spine.impact_snapshots WHERE tenant_id = %s "
                "AND card_id = %s ORDER BY created_at DESC LIMIT 1",
                (T1, card_id),
            )
            snap_id, snap_graph_release, snap_criteria = cur.fetchone()
        art = rendering_artifact(
            self.conn, tenant_id=T1, snapshot_id=snap_id, notice_id=notice_id,
        )
        self.assertEqual(snap_graph_release, RELEASE)
        self.assertEqual(snap_criteria, "criteria/v1")
        self.assertEqual(art["recipient_count"], 4)
        self.assertTrue(
            any(row["high_need"] and row["declared"] and row["people"] == 1
                for row in art["criteria_trace"]),
            f"Expected high_need declared dependency trace: {art['criteria_trace']}",
        )

        # API authority & shield-seat controls across 3 seats.
        self.api.sign_in(APPROVER_SEAT)
        c_app, b_app = self.api.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(c_app, 200)
        self.assertTrue(b_app["notices"][0]["approvable"])
        self.assertEqual(b_app["notices"][0]["recipient_count"], 4)
        self.assertEqual(len(b_app["notices"][0]["rendering_hash"]), 64)

        self.api.sign_in(NON_APPROVER_SEAT)
        c_non, b_non = self.api.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(c_non, 200)
        self.assertFalse(b_non["notices"][0]["approvable"])
        self.assertEqual(
            b_non["notices"][0]["unapprovable_reason"], "no_approval_authority",
        )
        self.assertEqual(
            b_non["notices"][0]["approvable_detail"], APPROVER_AUTHORITY_MESSAGE,
        )

        self.api.sign_in(SHIELD_SEAT)
        for path in (
            "/api/console/queue",
            f"/api/console/cards/{card_id}/notices",
            f"/api/console/cards/{card_id}/holds",
            f"/api/console/cards/{card_id}/ledger",
            f"/api/console/cards/{card_id}/evidence",
        ):
            sc, sb = self.api.get(path)
            self.assertEqual(sc, 403, f"shield seat should be 403 on {path}: {sb}")
            self.assertEqual(sb["detail"]["code"], "shield_seat", sb)
            self.assertEqual(sb["detail"]["message"], roles.SHIELD_SEAT_MESSAGE, sb)
        rr_code, _ = self.api.get("/api/console/record-requests")
        self.assertEqual(rr_code, 200)

        # Chrome 159: approver sees count, weight-note, and recipient withholding.
        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('.casenote .theact'))",
            desc="CaseRoom SignPanel for approver",
        )
        approver_text = self.page.eval("document.querySelector('.caseroom')?.innerText || ''")
        self.assertIn("4 people in the bound audience", approver_text)
        self.assertIn("4 phones will ring.", approver_text)
        self.assertIn("Recipient identities are withheld from this seat", approver_text)

        # Chrome 159: non-approver seat sees authority refusal and no SignPanel.
        self._sign_in_chrome(NON_APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "document.querySelector('.caseroom')?.innerText.includes('approval authority')",
            desc="CaseRoom authority notice for non-approver",
        )
        has_sign_btn = self.page.eval(
            "Boolean(document.querySelector('.casenote .signhold'))"
        )
        self.assertFalse(has_sign_btn)

    def test_o05_pg1_proposed_audience_omits_criteria_graph_release_inclusions_and_high_need(self):
        card_id, notice_id = self._make_routed_draft_card(
            "O05 PG1: Loop Hall outage with high-need resident dependency."
        )
        # Mark report elevated to also verify elevated-shield notice indication.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )

        self.api.sign_in(APPROVER_SEAT)
        code, body = self.api.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(code, 200)
        notice_keys = sorted(body["notices"][0].keys())

        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('.casenote .theact'))",
            desc="CaseRoom draft notice loaded",
        )
        caseroom_text = self.page.eval("document.querySelector('.caseroom')?.innerText || ''")
        storm_text = self.page.eval(
            f"document.querySelector('a[href=\"/console?card={card_id}\"]')"
            "?.closest('.esccard')?.innerText || ''"
        )
        self.assertIn("content withheld — elevated shield", storm_text)

        missing = []
        if "criteria/v1" not in caseroom_text:
            missing.append("criteria_version")
        if RELEASE not in caseroom_text:
            missing.append("graph_release_ref")
        if "declared" not in caseroom_text.lower() and "residence" not in caseroom_text.lower():
            missing.append("inclusion_reasons")
        if "high-need" not in caseroom_text.lower() and "high_need" not in caseroom_text.lower():
            missing.append("high_need_consequences")
        if "elevated shield" not in caseroom_text.lower():
            missing.append("elevated_shield_indicator_in_caseroom")

        self.assertEqual(
            missing,
            [],
            "FINDING O05-PG1 [BLOCKING]: Before approval, GET /cards/{id}/notices "
            f"(keys={notice_keys}) and CaseRoom omit {missing} even though "
            "spine.impact_snapshots and compose.rendering_artifact already compute "
            f"criteria_version='criteria/v1', graph_release_ref={RELEASE!r}, "
            "criteria_trace inclusion reasons, and high_need=1 for WREN.",
        )

    def test_o05_ff1_shield_officer_drops_ruling_140_message_and_mounts_operational_acts(self):
        card_id, _ = self._make_routed_draft_card(
            "O05 FF1: Loop Hall outage viewed by shield-officer seat."
        )

        self._sign_in_chrome(SHIELD_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('.storm .escrefused')) "
            "&& Boolean(document.querySelector('.caseroom .who')) "
            "&& Boolean(document.querySelector('section[aria-label=\"What holds this card open\"] .escrefused')) "
            "&& Boolean(document.querySelector('.ledgrid .who[role=\"status\"]'))",
            desc="shield-officer console panels settled",
        )
        # Expand CardNoticeActions to contrast its structured-detail parsing.
        self.page.focus_selector(
            'section[aria-label="Card and notice actions"] summary'
        )
        self.page.press_enter()
        self.page.wait_for(
            "document.querySelector('section[aria-label=\"Card and notice actions\"]')"
            "?.innerText.includes('ruling 140')",
            desc="CardNoticeActions Ruling 140 message",
        )

        panels = self.page.eval(
            """(() => ({
                storm: document.querySelector('.storm .escrefused')?.innerText || '',
                caseroom: document.querySelector('.caseroom .who')?.innerText || '',
                holds: document.querySelector('section[aria-label="What holds this card open"] .escrefused')?.innerText || '',
                ledger: document.querySelector('.ledgrid .who[role="status"]')?.innerText || '',
                lateDisp: document.querySelector('section[aria-label="Late disposition facts"]')?.innerText || '',
                noticeActs: document.querySelector('section[aria-label="Card and notice actions"]')?.innerText || '',
                workActionButtons: Array.from(
                    document.querySelectorAll('section[aria-label="Card work actions"] button.signhold')
                ).map(b => b.innerText.split('\\n')[0]),
            }))()"""
        )
        dropped = [
            name for name in ("storm", "caseroom", "holds", "ledger", "lateDisp")
            if "ruling 140" not in panels[name].lower()
        ]
        self.assertTrue(
            not dropped and len(panels["workActionButtons"]) == 0,
            "FINDING O05-FF1 [BLOCKING]: For signed-in shield-officer seat, "
            f"panels {dropped} drop structured 403 detail.message and display "
            "opaque generic 'the read failed (403)' / 'Read unavailable (403)' "
            f"({ {k: panels[k][:120] for k in dropped} }) while CardNoticeActions "
            "correctly displays Ruling 140 — AND CardWorkActions still mounts "
            f"{len(panels['workActionButtons'])} operational act buttons "
            f"({panels['workActionButtons']}) for a shield seat.",
        )

    # ====================================================================
    # O06 — COMPOSE & APPROVE ORDINARY GUIDANCE + MANUAL COMPOSITION
    # ====================================================================
    def test_o06_control_instruction_draft_approve_and_honest_dispatch_ladder(self):
        card_id, notice_id = self._make_routed_draft_card(
            "O06 control: Loop Hall power lost in east wing."
        )
        typed_line = "Use the west stair until building power is restored."
        reason = "Verified outage in Loop Hall; residents need lit exit guidance."

        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('.casenote .draftwell'))",
            desc="CaseRoom draft well rendered",
        )
        # Expand CardNoticeActions via keyboard Enter and save operator instruction.
        self.page.focus_selector(
            'section[aria-label="Card and notice actions"] summary'
        )
        self.page.press_enter()
        inst_input = f"#cna-inst-line-{notice_id}"
        inst_save_btn = f"#cna-inst-save-{notice_id}"
        self.page.wait_for(
            f"Boolean(document.querySelector({json.dumps(inst_input)}))",
            desc="Draft instruction line input",
        )
        self.page.clear_and_type(inst_input, typed_line)
        self._keyboard_confirm_ceremony(inst_save_btn)
        self.page.wait_for(
            f"document.querySelector('.casenote .draftwell')?.innerText"
            f".includes({json.dumps(typed_line)})",
            desc="CaseRoom draftwell refreshed with operator instruction",
        )
        cna_statuses = self.page.ax_status_texts()
        self.assertTrue(
            any("Instruction line saved" in s for s in cna_statuses),
            f"AXTree missing instruction saved status: {cna_statuses}",
        )

        # Approve in CaseRoom via keyboard hold-to-sign confirm flow.
        self.page.clear_and_type(f"#why-{notice_id}", reason)
        self._keyboard_confirm_ceremony(".casenote .theact:not(.refuseact) .signhold")
        self.page.wait_for(
            "document.querySelector('.casenote')?.innerText.includes('dean-rivera') "
            "&& !document.querySelector('.casenote .theact:not(.refuseact) .signhold')",
            desc="CaseRoom updated to approved state",
        )
        self.assertEqual(self._notice_of(card_id), (notice_id, "approved"))

        # API control: instruction edits after approval are refused 409.
        self.api.sign_in(APPROVER_SEAT)
        post_code, _ = self.api.post(
            f"/api/console/notices/{notice_id}/instruction",
            {"line": "Attempt edit after approval"},
        )
        self.assertEqual(post_code, 409)

        # Dispatch via worker.beat with fake SMS (refusing WREN) + fake email wires.
        sms = _FakeSmsWire(refuse=[ENDPOINTS[WREN]])
        mail = _FakeEmailWire()
        b_disp = self._beat(answers=None, sms_wire=sms, mail_wire=mail)
        self.assertGreaterEqual(b_disp["dispatch"]["armed"], 1, b_disp)

        # Reload /console?card=<id> and verify honest delivery ladder (no read lie).
        self.page.navigate(f"{self.base_url}/console?card={card_id}")
        self.page.wait_for(
            "(document.querySelector('.deliverypanel')?.textContent || '')"
            ".toLowerCase().includes('dispatched')",
            desc="honest delivery ladder rendered after dispatch",
        )
        deliv_text = self.page.eval(
            "document.querySelector('.deliverypanel')?.textContent || ''"
        )
        self.assertIn(
            "the wire proves dispatched, no more — never a read",
            deliv_text.lower(),
        )
        self.assertNotIn("confirmed_read", deliv_text.lower())
        has_presumed = self.page.eval(
            "Boolean(document.querySelector('.deliverypanel .entry.presumed'))"
        )
        self.assertTrue(has_presumed)
        has_fate = self.page.eval(
            "Boolean(document.querySelector('.deliverypanel .fate'))"
        )
        self.assertTrue(has_fate)

    def test_o06_pg1_pre_approval_withholds_channel_order_cap_and_expiry(self):
        card_id, _ = self._make_routed_draft_card(
            "O06 PG1: inspect pre-approval channel plan and expiry."
        )
        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('.casenote .termsmeta'))",
            desc="CaseRoom termsmeta",
        )
        terms_text = self.page.eval("document.querySelector('.casenote')?.innerText || ''")
        termsmeta = self.page.eval("document.querySelector('.casenote .termsmeta')?.innerText || ''")
        has_expiry_input = self.page.eval(
            "Boolean(document.querySelector('.casenote input[type=\"datetime-local\"], "
            ".casenote input[name*=\"expiry\"], .casenote input[id*=\"expiry\"]'))"
        )
        self.assertTrue(
            "withheld from this read" not in termsmeta.lower()
            and has_expiry_input
            and ("sms" in terms_text.lower() or "email" in terms_text.lower()),
            "FINDING O06-PG1 [BLOCKING]: Before approval, CaseRoom explicitly "
            f"states {termsmeta!r}, shows 'no expiry set yet' with zero expiry "
            f"input (has_expiry_input={has_expiry_input}), and exposes no planned "
            "channels (SMS/email) or channel cascade order.",
        )

    def test_o06_pg2_no_manual_notice_composition_without_worker_draft(self):
        # Card in triage_review manually ratified to triaged, with NO worker beat
        # running (AI unavailable) — operator has zero UI or API path to draft a notice.
        card_id = self._submit_report(
            "O06 PG2: manual composition probe with AI unavailable."
        )
        self._beat(answers=_ambiguous)
        self.api.sign_in(APPROVER_SEAT)
        rc, rb = self.api.post(
            f"/api/console/cards/{card_id}/ratify",
            {
                "issue_class": "utility.electric_power",
                "entity_ref": HALL,
                "urgency": "elevated",
                "safety_adjacent": False,
                "reason": "Manual triage before manual notice composition.",
            },
        )
        self.assertEqual(rc, 200, rb)

        oc, openapi = self.api.get("/openapi.json")
        self.assertEqual(oc, 200)
        draft_post_paths = [
            p for p, ops in openapi.get("paths", {}).items()
            if "post" in ops and ("draft" in p or "compose" in p or p.endswith("/notices"))
        ]

        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('.caseroom'))",
            desc="CaseRoom settled on undrafted card",
        )
        self.page.focus_selector(
            'section[aria-label="Card and notice actions"] summary'
        )
        self.page.press_enter()
        self.page.wait_for(
            "document.querySelector('section[aria-label=\"Card and notice actions\"]')"
            "?.innerText.includes('no notice record')",
            desc="CardNoticeActions 404 on undrafted card",
        )
        caseroom_text = self.page.eval("document.querySelector('.caseroom')?.innerText || ''")
        self.assertTrue(
            bool(draft_post_paths) and "no notice record" not in caseroom_text.lower(),
            "FINDING O06-PG2 [BLOCKING]: Neither /console nor the API exposes an "
            "operator-initiated manual notice composition / template-selection flow "
            f"(matching OpenAPI POST paths={draft_post_paths}); on a ratified card "
            f"without a background worker draft, CaseRoom shows {caseroom_text!r} "
            "and CardNoticeActions refuses 404.",
        )

    def test_o06_ff1_post_approval_drops_focus_to_body_without_live_status(self):
        card_id, notice_id = self._make_routed_draft_card(
            "O06 FF1: verify focus and live announcement immediately after approval."
        )
        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            f"Boolean(document.querySelector('#why-{notice_id}'))",
            desc="CaseRoom approval reason input",
        )
        self.page.clear_and_type(
            f"#why-{notice_id}", "Approving ordinary outage notice for Loop Hall.",
        )
        self._keyboard_confirm_ceremony(".casenote .theact:not(.refuseact) .signhold")
        self.page.wait_for(
            "document.querySelector('.casenote')?.innerText.includes('dean-rivera') "
            "&& !document.querySelector('.casenote .theact:not(.refuseact) .signhold')",
            desc="notice transitioned to approved",
        )
        active = self.page.active_element()
        caseroom_live = self.page.eval(
            """Array.from(document.querySelectorAll(
                '.caseroom [role="status"], .caseroom [role="alert"], .caseroom [aria-live]'
            )).map(el => el.innerText.trim()).filter(Boolean)"""
        )
        ax_statuses = self.page.ax_status_texts()
        self.assertTrue(
            active["tag"] != "BODY" and len(caseroom_live) > 0,
            "FINDING O06-FF1 [BLOCKING]: After POST /notices/{id}/approve succeeds "
            "(HTTP 200), CaseRoom.reload() sets data=null and unmounts SignPanel, "
            f"dropping keyboard focus to {active} with ZERO live status "
            f"announcement inside .caseroom (caseroom_live={caseroom_live}; "
            f"all_ax_status_nodes={ax_statuses}).",
        )

    # ====================================================================
    # O07 — RECOVER INVALIDATED APPROVAL
    # ====================================================================
    def test_o07_control_stale_409_in_place_refresh_preserved_reason_and_reapprove(self):
        card_id, notice_id = self._make_routed_draft_card(
            "O07 control: stale rendering hash recovery and reassess recovery."
        )
        reason_v1 = "Approving notice after confirming west corridor closure."
        updated_instruction = "Updated: exit via south stairwell only."

        # 1. Load draft in Chrome 159 (holds rendering_hash H1) and type reason.
        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            f"Boolean(document.querySelector('#why-{notice_id}'))",
            desc="O07 SignPanel loaded",
        )
        self.page.clear_and_type(f"#why-{notice_id}", reason_v1)

        # 2. Mutate bound instruction behind the scenes -> server hash moves H1 -> H2.
        self.api.sign_in(APPROVER_SEAT)
        ic, ib = self.api.post(
            f"/api/console/notices/{notice_id}/instruction",
            {"line": updated_instruction},
        )
        self.assertEqual(ic, 200, ib)

        # 3. Attempt approval in Chrome 159 with stale H1 -> HTTP 409 + in-place refresh.
        self._keyboard_confirm_ceremony(".casenote .theact:not(.refuseact) .signhold")
        self.page.wait_for(
            f"""(() => {{
                const ref = document.querySelector('.casenote .theact .refused');
                const well = document.querySelector('.casenote .draftwell');
                return Boolean(ref && ref.textContent.includes('current version')
                    && well && well.textContent.includes({json.dumps(updated_instruction)}));
            }})()""",
            desc="409 stale-review refusal and in-place refreshed draftwell",
        )
        refusal_text = self.page.eval(
            "document.querySelector('.casenote .theact .refused')?.innerText || ''"
        )
        self.assertEqual(refusal_text, STALE_REVIEW_MESSAGE)
        preserved_reason = self.page.eval(
            f"document.querySelector('#why-{notice_id}')?.value || ''"
        )
        self.assertEqual(preserved_reason, reason_v1)
        ax_statuses_409 = self.page.ax_status_texts()
        self.assertTrue(
            any(STALE_REVIEW_MESSAGE in s for s in ax_statuses_409),
            f"AXTree missing 409 stale refusal status: {ax_statuses_409}",
        )
        focus_after_409 = self.page.active_element()
        self.assertEqual(focus_after_409["tag"], "BUTTON", focus_after_409)
        self.assertIn("signhold", focus_after_409["className"], focus_after_409)

        # 4. Re-review updated draft and explicitly re-approve with H2 -> HTTP 200.
        self._keyboard_confirm_ceremony(".casenote .theact:not(.refuseact) .signhold")
        self.page.wait_for(
            "document.querySelector('.casenote')?.innerText.includes('dean-rivera') "
            "&& !document.querySelector('.casenote .theact:not(.refuseact) .signhold')",
            desc="explicit re-approval succeeded",
        )
        self.assertEqual(self._notice_of(card_id), (notice_id, "approved"))

        # 5. Post-approval invalidation via reassess_notice (criteria version + new resident).
        # Insert EXTRA with valid_from = NOW + 1m so sibling tests at now=NOW still see 4 residents
        # without ever deleting an immutable mirrored membership belief.
        extra_ref = f"{EXTRA}-{card_id[:8]}"
        reassess_at = NOW + timedelta(minutes=2)
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) VALUES "
                "(%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (
                    T1,
                    extra_ref,
                    HALL,
                    NOW + timedelta(minutes=1),
                    NOW + timedelta(minutes=1),
                    reassess_at,
                ),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at) VALUES "
                "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (T1, extra_ref, ENDPOINTS[EXTRA], NOW + timedelta(minutes=1), reassess_at),
            )
        reassessed = reassess_notice(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            notice_id=notice_id,
            entities=[HALL],
            now=reassess_at,
            criteria_version="criteria/v2",
        )
        self.assertEqual(reassessed["classification"], "invalidated", reassessed)
        self.assertEqual(reassessed["recipient_count"], 5, reassessed)
        self.assertEqual(self._notice_of(card_id), (notice_id, "pending_approval"))

        # Reload in Chrome 159: updated count=5, awaiting signature, re-approve explicitly.
        self.page.navigate(f"{self.base_url}/console?card={card_id}")
        self.page.wait_for(
            f"Boolean(document.querySelector('#why-{notice_id}')) "
            "&& document.querySelector('.casenote')?.innerText.includes('5 people')",
            desc="invalidated notice re-mounted SignPanel with 5 people",
        )
        self.page.clear_and_type(
            f"#why-{notice_id}",
            "Re-approved after criteria/v2 reassessment expanded audience to 5.",
        )
        self._keyboard_confirm_ceremony(".casenote .theact:not(.refuseact) .signhold")
        self.page.wait_for(
            "document.querySelector('.casenote')?.innerText.includes('dean-rivera') "
            "&& !document.querySelector('.casenote .theact:not(.refuseact) .signhold')",
            desc="re-approval after reassessment succeeded",
        )
        self.assertEqual(self._notice_of(card_id), (notice_id, "approved"))

    def test_o07_pg1_reassessed_invalidation_hides_change_reason_and_prior_approval(self):
        card_id, notice_id = self._make_routed_draft_card(
            "O07 PG1: reassess invalidation context check."
        )
        self.api.sign_in(APPROVER_SEAT)
        c1, b1 = self.api.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(c1, 200)
        h1 = b1["notices"][0]["rendering_hash"]
        ac, ab = self.api.post(
            f"/api/console/notices/{notice_id}/approve",
            {"reason": "Initial approval prior to reassessment.", "rendering_hash": h1},
        )
        self.assertEqual(ac, 200, ab)

        reassessed = reassess_notice(
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            notice_id=notice_id,
            entities=[HALL],
            now=NOW,
            criteria_version="criteria/v2",
        )
        self.assertEqual(reassessed["classification"], "invalidated")

        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            f"Boolean(document.querySelector('#why-{notice_id}'))",
            desc="re-opened SignPanel after reassessment",
        )
        caseroom_text = self.page.eval("document.querySelector('.caseroom')?.innerText || ''")
        self.assertTrue(
            "invalidat" in caseroom_text.lower()
            or "reassess" in caseroom_text.lower()
            or "criteria/v2" in caseroom_text.lower(),
            "FINDING O07-PG1 [BLOCKING]: After reassess_notice invalidates an "
            "approved notice back to 'pending_approval', CaseRoom displays zero "
            "invalidation reason, criteria/audience delta, or prior-approval "
            f"reference (renders only: {caseroom_text[:320]!r}).",
        )

    def test_o07_ff1_reapproval_drops_focus_to_body_without_live_status(self):
        card_id, notice_id = self._make_routed_draft_card(
            "O07 FF1: post-recovery re-approval focus and live status."
        )
        self._sign_in_chrome(APPROVER_SEAT, card_id=card_id)
        self.page.wait_for(
            f"Boolean(document.querySelector('#why-{notice_id}'))",
            desc="SignPanel ready",
        )
        self.page.clear_and_type(
            f"#why-{notice_id}", "Re-approval focus check after 409 recovery.",
        )

        # Trigger real 409 stale refusal via instruction change.
        self.api.sign_in(APPROVER_SEAT)
        ic, ib = self.api.post(
            f"/api/console/notices/{notice_id}/instruction",
            {"line": "Updated: use north ramp while west door is blocked."},
        )
        self.assertEqual(ic, 200, ib)

        self._keyboard_confirm_ceremony(".casenote .theact:not(.refuseact) .signhold")
        self.page.wait_for(
            "document.querySelector('.casenote .draftwell')?.innerText"
            ".includes('use north ramp')",
            desc="409 refresh completed",
        )

        # Explicitly re-approve updated notice.
        self._keyboard_confirm_ceremony(".casenote .theact:not(.refuseact) .signhold")
        self.page.wait_for(
            "document.querySelector('.casenote')?.innerText.includes('dean-rivera') "
            "&& !document.querySelector('.casenote .theact:not(.refuseact) .signhold')",
            desc="explicit re-approval completed",
        )
        active = self.page.active_element()
        caseroom_live = self.page.eval(
            """Array.from(document.querySelectorAll(
                '.caseroom [role="status"], .caseroom [role="alert"], .caseroom [aria-live]'
            )).map(el => el.innerText.trim()).filter(Boolean)"""
        )
        self.assertTrue(
            active["tag"] != "BODY" and len(caseroom_live) > 0,
            "FINDING O07-FF1 [BLOCKING]: After explicit re-approval recovers from "
            f"HTTP 409 stale refusal, CaseRoom drops keyboard focus to {active} "
            f"and emits zero live status announcement (caseroom_live={caseroom_live}).",
        )


if __name__ == "__main__":
    unittest.main()
