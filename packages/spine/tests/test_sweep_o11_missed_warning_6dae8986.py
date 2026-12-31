"""Independent UX baseline evidence for O11 (staff side of a question about a
missed warning) on main@6dae89861adb53361c05d7318eadf111f1d7f649.

Connected live evidence across real PG18 (`spine_app` non-superuser /
non-bypassrls + FORCE RLS verified), local synthetic RFC-3161 TSA, loopback
uvicorn + temp-built Vite SPA (from worktree `web/` into `/tmp`), headless
Google Chrome 159 via `--remote-debugging-pipe` with `os.setsid()` + `os.killpg`
teardown, and real `subprocess.run` invocations of the published standalone
verifier (`verifier/verify_libration_export.py`).

AI calls and delivery are strictly disabled throughout (`understanding=None`,
`adapter=None, email_adapter=None` on every `worker.beat`; zero `spine.ai_runs`
rows; zero `spine.delivery_projections` rows across all 5 tests; zero live
destinations). Fictional data only (`@example.edu` emails and dialable
fictional phones strictly within `+12015550181`..`+12015550189`). Only
authorized seats are exercised on their intended controls (`shield-officer` /
`shield-backup` on `RecordRequests`; ordinary non-shield holders `ops-lead` /
`dean-rivera` on ordinary non-elevated `Appeals`).
"""
from __future__ import annotations

import contextlib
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
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx
import psycopg
import uvicorn

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine import access as spine_access  # noqa: E402
from packages.spine import appeal as spine_appeal  # noqa: E402
from packages.spine import escalation as spine_escalation  # noqa: E402
from packages.spine import record_requests as spine_rr  # noqa: E402
from packages.spine import worker as spine_worker  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.store import anchor  # noqa: E402
from packages.spine.tests import db_util, local_tsa  # noqa: E402
from packages.spine.understand.pipeline import (  # noqa: E402
    _seal_pipeline,
    enter_understanding,
)

T1 = db_util.TENANT
OTHER_TENANT = "00000000-0000-4000-8000-000000000099"
PW = "meridian-sandbox"
GRAPH_RELEASE = "meridian-ridge-graph/v0"
ONTOLOGY_RELEASE = "synthetic-campus-ontology/v0"
APP_ROLE_PW = "o11-missed-warning-app-pass"
SESSION_SECRET = "o11-missed-warning-session-secret-6dae8986"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SHARED_NODE_MODULES = Path("/tmp/ux-review-ws/repo/web/node_modules")
VERIFIER_SCRIPT = REPO / "verifier" / "verify_libration_export.py"
OPENSSL_3_BIN = "/opt/homebrew/opt/openssl@3/bin/openssl"
OPENSSL_3_DIR = "/opt/homebrew/opt/openssl@3/bin"

# Dialable fictional numbers strictly within +12015550181..+12015550189 only.
PHONE_RING = (
    "+12015550181",
    "+12015550182",
    "+12015550183",
    "+12015550184",
    "+12015550185",
    "+12015550186",
    "+12015550187",
    "+12015550188",
    "+12015550189",
)
EP_OPS_LEAD = "+12015550188"
EP_DEAN_RIVERA = "+12015550189"

CORE_RLS_TABLES = (
    "cards",
    "reports",
    "appeals",
    "appeal_clocks",
    "record_requests",
    "retention_policies",
    "notices",
    "audiences",
    "impact_snapshots",
    "memberships",
    "delivery_projections",
    "escalation_tasks",
    "event_staging",
    "events",
    "card_merkle",
    "checkpoints",
    "operators",
    "operator_roles",
    "oncall_roster",
    "oncall_contacts",
)

AFFECTED_SAMPLE_LEAF = "utility.electric_power"
RETENTION_POLICY_REF = "campus-o11-ret-90d"


def _dup_fds_for_chrome_pipe(p2c_r: int, c2p_w: int):
    """Return a preexec_fn that starts a new session and binds FDs 3 and 4."""
    def _preexec() -> None:
        os.setsid()
        r_fd = p2c_r
        w_fd = c2p_w
        if r_fd in (3, 4):
            r_fd = os.dup(r_fd)
        if w_fd in (3, 4):
            w_fd = os.dup(w_fd)
        os.dup2(r_fd, 3)
        os.dup2(w_fd, 4)
        os.set_inheritable(3, True)
        os.set_inheritable(4, True)

    return _preexec


class _ChromePipeBrowser:
    """Minimal synchronous CDP driver over Chrome `--remote-debugging-pipe`."""

    def __init__(self, binary: str = CHROME_BIN) -> None:
        if not os.path.isfile(binary):
            raise RuntimeError(f"Chrome binary not found at {binary}")
        self._profile_dir = tempfile.mkdtemp(prefix="o11-missed-warning-chrome-")
        self._lock = threading.Lock()
        self._next_id = 1
        self._pending: dict[int, tuple[threading.Event, list[Any]]] = {}
        self._events: list[dict[str, Any]] = []
        self._stderr_chunks: list[bytes] = []
        self._closed = False
        self._reader_error: BaseException | None = None

        args = [
            binary,
            "--headless",
            "--disable-gpu",
            "--no-first-run",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-background-timer-throttling",
            "--disable-renderer-backgrounding",
            "--disable-backgrounding-occluded-windows",
            "--window-size=1440,1200",
            "--remote-debugging-pipe",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            f"--user-data-dir={self._profile_dir}",
            "about:blank",
        ]
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": self._profile_dir,
            "TMPDIR": self._profile_dir,
            "MAC_CHROMIUM_TMPDIR": self._profile_dir,
        }

        guards: list[int] = []
        p2c_r = p2c_w = c2p_r = c2p_w = -1
        try:
            for target in (3, 4):
                try:
                    os.fstat(target)
                except OSError:
                    guards.append(os.open(os.devnull, os.O_RDONLY))
            p2c_r, p2c_w = os.pipe()
            c2p_r, c2p_w = os.pipe()
            self._tx_fd = p2c_w
            self._rx_fd = c2p_r
            self._proc = subprocess.Popen(
                args,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                close_fds=False,
                preexec_fn=_dup_fds_for_chrome_pipe(p2c_r, c2p_w),
                env=env,
            )
        except BaseException:
            for fd in (p2c_w, c2p_r):
                if fd >= 0:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
            shutil.rmtree(self._profile_dir, ignore_errors=True)
            raise
        finally:
            for fd in (p2c_r, c2p_w, *guards):
                if fd >= 0:
                    try:
                        os.close(fd)
                    except OSError:
                        pass

        self._reader_thread = threading.Thread(
            target=self._read_loop, name="o11-chrome-cdp-reader", daemon=True
        )
        self._reader_thread.start()
        self._stderr_thread = threading.Thread(
            target=self._drain_stderr, name="o11-chrome-stderr", daemon=True
        )
        self._stderr_thread.start()

        try:
            ver = self.send("Browser.getVersion")
            self.product = ver.get("product", "")
        except BaseException as exc:
            stderr_tail = b"".join(self._stderr_chunks).decode("utf-8", "replace")[-2000:]
            self.close()
            raise RuntimeError(
                f"Chrome CDP handshake failed: {exc}; stderr={stderr_tail!r}"
            ) from exc

    def _drain_stderr(self) -> None:
        assert self._proc.stderr is not None
        try:
            while True:
                chunk = self._proc.stderr.read(4096)
                if not chunk:
                    break
                if sum(len(c) for c in self._stderr_chunks) < 32768:
                    self._stderr_chunks.append(chunk)
        except (OSError, ValueError):
            pass

    def _read_loop(self) -> None:
        buf = bytearray()
        try:
            while True:
                rlist, _, _ = select.select([self._rx_fd], [], [], 0.25)
                if not rlist:
                    if self._closed or self._proc.poll() is not None:
                        break
                    continue
                chunk = os.read(self._rx_fd, 65536)
                if not chunk:
                    break
                buf.extend(chunk)
                while True:
                    nul = buf.find(0)
                    if nul == -1:
                        break
                    raw = bytes(buf[:nul])
                    del buf[: nul + 1]
                    if not raw:
                        continue
                    msg = json.loads(raw.decode("utf-8"))
                    msg_id = msg.get("id")
                    if msg_id is not None:
                        with self._lock:
                            slot = self._pending.pop(msg_id, None)
                        if slot is not None:
                            ev, box = slot
                            box.append(msg)
                            ev.set()
                    else:
                        with self._lock:
                            self._events.append(msg)
                            if len(self._events) > 2000:
                                del self._events[:500]
        except BaseException as exc:  # noqa: BLE001
            self._reader_error = exc
        finally:
            with self._lock:
                for ev, box in self._pending.values():
                    if not box:
                        box.append({"error": {"message": "CDP pipe closed"}})
                    ev.set()
                self._pending.clear()

    def send(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        *,
        session_id: str | None = None,
        timeout: float = 20.0,
    ) -> dict[str, Any]:
        with self._lock:
            if self._closed:
                raise RuntimeError("CDP browser is closed")
            req_id = self._next_id
            self._next_id += 1
            ev = threading.Event()
            box: list[Any] = []
            self._pending[req_id] = (ev, box)
            payload: dict[str, Any] = {"id": req_id, "method": method}
            if params:
                payload["params"] = params
            if session_id is not None:
                payload["sessionId"] = session_id
            wire = (json.dumps(payload, separators=(",", ":")) + "\0").encode("utf-8")
            written = 0
            while written < len(wire):
                written += os.write(self._tx_fd, wire[written:])

        if not ev.wait(timeout):
            with self._lock:
                self._pending.pop(req_id, None)
            raise TimeoutError(f"CDP command timed out: {method}")
        msg = box[0]
        if "error" in msg:
            raise RuntimeError(f"CDP {method} failed: {msg['error']}")
        return msg.get("result", {})

    def clear_events(self, session_id: str) -> None:
        with self._lock:
            self._events = [
                e for e in self._events if e.get("sessionId") != session_id
            ]

    def events_for(self, session_id: str, method: str) -> list[dict[str, Any]]:
        with self._lock:
            return [
                e
                for e in self._events
                if e.get("sessionId") == session_id and e.get("method") == method
            ]

    def new_isolated_page(self) -> "_CdpPage":
        ctx = self.send(
            "Target.createBrowserContext", {"disposeOnDetach": True}
        )["browserContextId"]
        target_id = self.send(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": ctx},
        )["targetId"]
        session_id = self.send(
            "Target.attachToTarget", {"targetId": target_id, "flatten": True}
        )["sessionId"]
        page = _CdpPage(self, ctx, target_id, session_id)
        page.cdp("Page.enable")
        page.cdp("Runtime.enable")
        page.cdp("Network.enable")
        page.cdp(
            "Emulation.setDeviceMetricsOverride",
            {"width": 1440, "height": 1200, "deviceScaleFactor": 1, "mobile": False},
        )
        return page

    def close(self) -> None:
        if self._closed:
            return
        try:
            self.send("Browser.close", timeout=3.0)
        except Exception:  # noqa: BLE001
            pass
        self._closed = True
        for fd in (self._tx_fd, self._rx_fd):
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            self._proc.wait(timeout=3.0)
        except subprocess.TimeoutExpired:
            pass
        finally:
            try:
                os.killpg(self._proc.pid, signal.SIGKILL)
            except (ProcessLookupError, OSError):
                pass
            try:
                self._proc.wait(timeout=3.0)
            except subprocess.TimeoutExpired:
                pass
            if self._proc.stderr is not None:
                try:
                    self._proc.stderr.close()
                except OSError:
                    pass
            shutil.rmtree(self._profile_dir, ignore_errors=True)


class _CdpPage:
    """Single isolated Chrome tab/context with real input + DOM inspection."""

    def __init__(
        self,
        browser: _ChromePipeBrowser,
        context_id: str,
        target_id: str,
        session_id: str,
    ) -> None:
        self.browser = browser
        self.context_id = context_id
        self.target_id = target_id
        self.session_id = session_id

    def cdp(
        self,
        method: str,
        params: dict[str, Any] | None = None,
        *,
        timeout: float = 20.0,
    ) -> dict[str, Any]:
        return self.browser.send(
            method, params, session_id=self.session_id, timeout=timeout
        )

    def bring_to_front(self) -> None:
        self.cdp("Page.bringToFront")

    def goto_html(self, url: str) -> None:
        """Navigate to any server-rendered HTML door (/ask, /ask/{token}, /r/{token})."""
        self.bring_to_front()
        self.browser.clear_events(self.session_id)
        self.cdp("Page.navigate", {"url": url})
        self.wait_for(
            "document.readyState === 'complete' && document.body !== null "
            "&& (document.body.innerText || '').trim().length > 0",
            desc=f"HTML page load at {url}",
        )

    def goto_console(self, url: str) -> None:
        self.bring_to_front()
        self.browser.clear_events(self.session_id)
        self.cdp("Page.navigate", {"url": url})
        self.wait_for(
            "document.readyState === 'complete' && !!document.querySelector('main.console')",
            desc=f"console shell load at {url}",
        )

    def eval(self, expression: str) -> Any:
        res = self.cdp(
            "Runtime.evaluate",
            {
                "expression": f"(() => {{ {expression} }})()",
                "returnByValue": True,
                "awaitPromise": True,
            },
        )
        if "exceptionDetails" in res:
            raise AssertionError(
                f"JS exception in page eval: {res['exceptionDetails']}"
            )
        return res.get("result", {}).get("value")

    def wait_for(
        self, js_expr: str, *, timeout: float = 15.0, desc: str = "condition"
    ) -> Any:
        deadline = time.monotonic() + timeout
        last_val = None
        while time.monotonic() < deadline:
            last_val = self.eval(f"return Boolean({js_expr});")
            if last_val:
                return last_val
            time.sleep(0.05)
        diag = self.eval(
            """
            return {
              url: window.location.href,
              appeals: document.querySelector("section.holds[aria-label='Open appeals']")?.innerText || '',
              rr: document.querySelector("section.holds[aria-label='Record requests']")?.innerText || '',
              body: (document.body?.innerText || '').slice(0, 800),
            };
            """
        )
        raise AssertionError(
            f"Timed out after {timeout}s waiting for {desc} "
            f"(expr={js_expr!r}, last={last_val!r}, url={diag['url']!r}).\n"
            f"Appeals:\n{diag['appeals'][:600]}\n"
            f"RecordRequests:\n{diag['rr'][:600]}\n"
            f"Body:\n{diag['body'][:600]}"
        )

    def sign_in(
        self,
        base_url: str,
        handle: str,
        password: str = PW,
        *,
        card_id: str | None = None,
    ) -> None:
        url = f"{base_url}/console" + (f"?card={card_id}" if card_id else "")
        self.goto_console(url)
        self.wait_for("document.querySelector('#op-handle') !== null", desc="sign-in form")
        self.set_input("#op-handle", handle)
        self.set_input("#op-password", password)
        self.click("section.signin button[type='submit']")
        self.wait_for(
            "document.querySelector('section.signin') === null "
            "&& (document.querySelector('header.mast .meta')?.textContent || '').length > 0 "
            "&& (document.querySelector('header.mast .meta')?.textContent || '') !== 'no operator signed in'",
            desc=f"signed in masthead for {handle}",
        )

    def set_input(self, selector: str, value: str) -> None:
        self.bring_to_front()
        ok = self.eval(
            f"""
            const el = document.querySelector({json.dumps(selector)});
            if (!el) return false;
            el.scrollIntoView({{block: 'center', behavior: 'instant'}});
            el.focus();
            const proto = el.tagName === 'TEXTAREA'
              ? window.HTMLTextAreaElement.prototype
              : window.HTMLInputElement.prototype;
            const setter = Object.getOwnPropertyDescriptor(proto, 'value').set;
            setter.call(el, {json.dumps(value)});
            el.dispatchEvent(new Event('input', {{ bubbles: true }}));
            el.dispatchEvent(new Event('change', {{ bubbles: true }}));
            el.blur();
            return el.value === {json.dumps(value)};
            """
        )
        if not ok:
            raise AssertionError(f"Failed to set input {selector!r}")

    def set_select(self, selector: str, value: str) -> None:
        self.bring_to_front()
        ok = self.eval(
            f"""
            const el = document.querySelector({json.dumps(selector)});
            if (!el) return false;
            el.scrollIntoView({{block: 'center', behavior: 'instant'}});
            el.focus();
            const setter = Object.getOwnPropertyDescriptor(
              window.HTMLSelectElement.prototype, 'value'
            ).set;
            setter.call(el, {json.dumps(value)});
            el.dispatchEvent(new Event('input', {{ bubbles: true }}));
            el.dispatchEvent(new Event('change', {{ bubbles: true }}));
            el.blur();
            return el.value === {json.dumps(value)};
            """
        )
        if not ok:
            raise AssertionError(f"Failed to set select {selector!r} to {value!r}")

    def _stable_center(
        self, selector: str, *, require_enabled: bool = False
    ) -> tuple[float, float]:
        self.bring_to_front()
        deadline = time.monotonic() + 10.0
        prev_rect: tuple[float, float] | None = None
        while time.monotonic() < deadline:
            pt = self.eval(
                f"""
                const el = document.querySelector({json.dumps(selector)});
                if (!el) return null;
                if ({json.dumps(require_enabled)} && el.disabled) return null;
                el.scrollIntoView({{block: 'center', behavior: 'instant'}});
                const r = el.getBoundingClientRect();
                if (r.width <= 0 || r.height <= 0) return null;
                const x = r.left + Math.min(r.width / 2, 40);
                const y = r.top + r.height / 2;
                const hit = document.elementFromPoint(x, y);
                const hitOk = Boolean(hit && (hit === el || el.contains(hit)));
                return {{ x, y, top: r.top, hitOk }};
                """
            )
            if pt and pt["hitOk"]:
                cur = (round(pt["x"], 1), round(pt["top"], 1))
                if prev_rect == cur:
                    return float(pt["x"]), float(pt["y"])
                prev_rect = cur
            else:
                prev_rect = None
            time.sleep(0.06)
        raise AssertionError(
            f"Element did not settle in viewport for interaction: {selector!r}"
        )

    def click(self, selector: str) -> None:
        x, y = self._stable_center(selector, require_enabled=False)
        self.cdp("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
        self.cdp(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": x, "y": y, "button": "left", "buttons": 1, "clickCount": 1},
        )
        self.cdp(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": x, "y": y, "button": "left", "buttons": 0, "clickCount": 1},
        )

    def hold_button(self, selector: str, *, hold_seconds: float = 1.15) -> None:
        x, y = self._stable_center(selector, require_enabled=True)
        self.cdp("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": x, "y": y})
        self.cdp(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": x, "y": y, "button": "left", "buttons": 1, "clickCount": 1},
        )
        time.sleep(hold_seconds)
        self.cdp(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": x, "y": y, "button": "left", "buttons": 0, "clickCount": 1},
        )

    def wait_for_network_response(
        self, url_substring: str, *, status: int | None = None, timeout: float = 15.0
    ) -> dict[str, Any]:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for ev in self.browser.events_for(self.session_id, "Network.responseReceived"):
                resp = ev.get("params", {}).get("response", {})
                if url_substring in resp.get("url", ""):
                    if status is None or resp.get("status") == status:
                        return resp
            time.sleep(0.05)
        seen = [
            (
                e.get("params", {}).get("response", {}).get("status"),
                e.get("params", {}).get("response", {}).get("url"),
            )
            for e in self.browser.events_for(self.session_id, "Network.responseReceived")
        ]
        raise AssertionError(
            f"Timed out waiting for network response containing {url_substring!r} "
            f"(status={status}). Seen: {seen[-15:]}"
        )

    def close(self) -> None:
        try:
            self.browser.send("Target.closeTarget", {"targetId": self.target_id}, timeout=5.0)
        except Exception:  # noqa: BLE001
            pass
        try:
            self.browser.send(
                "Target.disposeBrowserContext",
                {"browserContextId": self.context_id},
                timeout=5.0,
            )
        except Exception:  # noqa: BLE001
            pass


def _build_temp_vite_spa(worktree_web: Path) -> tuple[Path, Path]:
    """Build the worktree's Vite SPA into `/tmp` using shared node_modules
    without placing any file or symlink inside the worktree."""
    if not SHARED_NODE_MODULES.is_dir():
        raise RuntimeError(f"Shared node_modules absent at {SHARED_NODE_MODULES}")
    tmp_root = Path(tempfile.mkdtemp(prefix="o11-missed-warning-spa-"))
    web_copy = tmp_root / "web"
    dist_dir = tmp_root / "dist"
    shutil.copytree(
        worktree_web,
        web_copy,
        ignore=shutil.ignore_patterns("node_modules", "dist", ".vite"),
    )
    os.symlink(SHARED_NODE_MODULES, web_copy / "node_modules")
    vite_bin = SHARED_NODE_MODULES / "vite" / "bin" / "vite.js"
    res = subprocess.run(
        ["node", str(vite_bin), "build", "--outDir", str(dist_dir), "--emptyOutDir"],
        cwd=str(web_copy),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if res.returncode != 0:
        shutil.rmtree(tmp_root, ignore_errors=True)
        raise RuntimeError(f"Vite build failed:\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}")
    if not (dist_dir / "index.html").is_file():
        shutil.rmtree(tmp_root, ignore_errors=True)
        raise RuntimeError(f"Vite build produced no index.html in {dist_dir}")
    return tmp_root, dist_dir


class SweepO11MissedWarningTest(unittest.TestCase):
    """Independent baseline evidence for O11 (staff side of a question about a
    missed warning) on main@6dae8986."""

    # Cross-test references collected during Tests 1..4 for Test 5 verification.
    proofed_ask_ids: list[str] = []
    passed_ask_id: str | None = None
    eligible_card_id: str | None = None
    answered_appeal_card_id: str | None = None
    appellant_emails: list[str] = []

    @classmethod
    def setUpClass(cls) -> None:
        worker_num = int(os.environ.get("SPINE_TEST_WORKER", "0"))
        if worker_num <= 0:
            raise RuntimeError(
                "SPINE_TEST_WORKER must be > 0 (e.g. SPINE_TEST_WORKER=5887) "
                "so this test runs on an isolated PG18 container."
            )
        cls.worker_num = worker_num
        cls._prev_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET", "PATH")
        }
        if os.path.isfile(OPENSSL_3_BIN):
            cur_path = os.environ.get("PATH", "")
            os.environ["PATH"] = f"{OPENSSL_3_DIR}:{cur_path}" if cur_path else OPENSSL_3_DIR

        cls._spa_tmp: Path | None = None
        cls._tsa_dir: str | None = None
        cls._server: uvicorn.Server | None = None
        cls._server_thread: threading.Thread | None = None
        cls._sock: socket.socket | None = None
        cls.browser: _ChromePipeBrowser | None = None
        cls.conn = None
        cls.proofed_ask_ids = []
        cls.passed_ask_id = None
        cls.eligible_card_id = None
        cls.answered_appeal_card_id = None
        cls.appellant_emails = []

        try:
            db_util.start_db()

            # Admin setup: enable LOGIN on spine_app + verify role & FORCE RLS.
            with psycopg.connect(db_util.DSN, autocommit=True) as admin:
                with admin.cursor() as cur:
                    cur.execute(
                        f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_ROLE_PW}'"
                    )
                    cur.execute(
                        "SELECT rolsuper, rolbypassrls, rolcanlogin "
                        "FROM pg_roles WHERE rolname = 'spine_app'"
                    )
                    rolsuper, rolbypassrls, rolcanlogin = cur.fetchone()
                    if rolsuper or rolbypassrls or not rolcanlogin:
                        raise AssertionError(
                            f"spine_app role attributes invalid: "
                            f"rolsuper={rolsuper}, rolbypassrls={rolbypassrls}, "
                            f"rolcanlogin={rolcanlogin}"
                        )
                    cur.execute(
                        "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                        "FROM pg_class c "
                        "JOIN pg_namespace n ON n.oid = c.relnamespace "
                        "WHERE n.nspname = 'spine' AND c.relname = ANY(%s)",
                        (list(CORE_RLS_TABLES),),
                    )
                    rls_map = {name: (rls, force) for name, rls, force in cur.fetchall()}
                    for tbl in CORE_RLS_TABLES:
                        if rls_map.get(tbl) != (True, True):
                            raise AssertionError(
                                f"Table spine.{tbl} missing FORCE RLS: {rls_map.get(tbl)}"
                            )

            cls.app_dsn = (
                f"postgresql://spine_app:{APP_ROLE_PW}@127.0.0.1:{db_util.PORT}/postgres"
            )
            os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
            os.environ["SPINE_TENANT_ID"] = T1
            os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET

            # Verify live FORCE RLS tenant isolation under spine_app.
            with psycopg.connect(cls.app_dsn, autocommit=True) as foreign_conn:
                with foreign_conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (OTHER_TENANT,))
                    cur.execute("SELECT count(*) FROM spine.operators")
                    if cur.fetchone()[0] != 0:
                        raise AssertionError("FORCE RLS did not hide operators from foreign tenant")

            cls.conn = psycopg.connect(cls.app_dsn, autocommit=True)
            with cls.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute("SELECT now()")
                cls.now = cur.fetchone()[0].astimezone(timezone.utc)

            # Local synthetic RFC-3161 TSA (trusted).
            cls._tsa_dir = tempfile.mkdtemp(prefix="o11-missed-warning-tsa-")
            local_tsa._generate_local_tsa(cls._tsa_dir, name="Meridian O11 TSA")
            cls.tsa_signer = anchor.local_tsa_signer(cls._tsa_dir)
            cls.ca_path = Path(cls._tsa_dir) / "ca.crt"
            cls.trusted_ca_pem = cls.ca_path.read_bytes()

            # Build Vite SPA in /tmp and mount onto the real FastAPI app.
            cls._spa_tmp, cls.dist_dir = _build_temp_vite_spa(REPO / "web")
            api_app.mount_console(api_app.app, cls.dist_dir)

            # Start real loopback uvicorn server.
            cls._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            cls._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            cls._sock.bind(("127.0.0.1", 0))
            cls.port = cls._sock.getsockname()[1]
            cls.base_url = f"http://127.0.0.1:{cls.port}"

            config = uvicorn.Config(
                api_app.app,
                host="127.0.0.1",
                port=cls.port,
                log_level="error",
                access_log=False,
            )
            cls._server = uvicorn.Server(config)
            cls._server.install_signal_handlers = lambda: None  # type: ignore[method-assign]
            cls._server_thread = threading.Thread(
                target=cls._server.run,
                kwargs={"sockets": [cls._sock]},
                name="o11-missed-warning-uvicorn",
                daemon=True,
            )
            cls._server_thread.start()

            deadline = time.monotonic() + 15.0
            while time.monotonic() < deadline:
                try:
                    r = httpx.get(f"{cls.base_url}/healthz", timeout=2.0)
                    if r.status_code == 200:
                        r_spa = httpx.get(f"{cls.base_url}/console", timeout=2.0)
                        if r_spa.status_code == 200 and 'id="root"' in r_spa.text:
                            break
                except httpx.HTTPError:
                    pass
                time.sleep(0.1)
            else:
                raise RuntimeError("uvicorn server did not become ready")

            # Seed fictional campus spaces/memberships, on-call roster, and
            # separate untouched control card + untouched control appeal.
            cls._seed_graph_and_people()
            cls._set_oncall_roster(
                primary_ref="ops-lead",
                primary_endpoint=EP_OPS_LEAD,
                backup_ref="dean-rivera",
                backup_endpoint=EP_DEAN_RIVERA,
            )
            cls._seed_control_card_and_appeal()

            # Launch live headless Chrome 159 via --remote-debugging-pipe.
            cls.browser = _ChromePipeBrowser(CHROME_BIN)
        except BaseException:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls) -> None:
        if getattr(cls, "browser", None) is not None:
            try:
                cls.browser.close()
            finally:
                cls.browser = None
        if getattr(cls, "_server", None) is not None:
            cls._server.should_exit = True
        if getattr(cls, "_server_thread", None) is not None:
            cls._server_thread.join(timeout=5.0)
        if getattr(cls, "_sock", None) is not None:
            try:
                cls._sock.close()
            except OSError:
                pass
        if getattr(cls, "conn", None) is not None:
            try:
                cls.conn.close()
            except Exception:  # noqa: BLE001
                pass
        if getattr(cls, "_spa_tmp", None) is not None:
            shutil.rmtree(cls._spa_tmp, ignore_errors=True)
        if getattr(cls, "_tsa_dir", None) is not None:
            shutil.rmtree(cls._tsa_dir, ignore_errors=True)
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as admin:
                with admin.cursor() as cur:
                    cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        except Exception:  # noqa: BLE001
            pass
        db_util.stop_db()
        db_util.remove_container()
        for k, v in getattr(cls, "_prev_env", {}).items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @classmethod
    def _phone(cls, idx: int) -> str:
        # Reserve indices 7 and 8 (+12015550188, +12015550189) for staff on-call roster.
        return PHONE_RING[idx % 7]

    @classmethod
    def _add_node(
        cls, cur, node_id: str, node_type: str, label: str, prov: str
    ) -> None:
        cur.execute(
            "INSERT INTO spine.graph_nodes "
            "(tenant_id, release_id, ontology_release, node_id, node_type, "
            " label, epistemic_class, provenance, attrs) "
            "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s::jsonb, '{}'::jsonb)",
            (T1, GRAPH_RELEASE, ONTOLOGY_RELEASE, node_id, node_type, label, prov),
        )

    @classmethod
    def _add_edge(
        cls, cur, edge_type: str, src: str, dst: str, prov: str, attrs: dict | None = None
    ) -> None:
        cur.execute(
            "INSERT INTO spine.graph_edges "
            "(tenant_id, release_id, ontology_release, edge_type, "
            " src_node, dst_node, epistemic_class, provenance, attrs) "
            "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s::jsonb, %s::jsonb)",
            (
                T1,
                GRAPH_RELEASE,
                ONTOLOGY_RELEASE,
                edge_type,
                src,
                dst,
                prov,
                json.dumps(attrs or {}),
            ),
        )

    @classmethod
    def _add_membership(
        cls,
        cur,
        member_ref: str,
        entity_ref: str,
        *,
        phone: str,
        email: str,
        relation: str = "residence",
        source: str = "sis.housing",
    ) -> str:
        vf = cls.now - timedelta(days=30)
        ao = cls.now - timedelta(hours=1)
        ma = cls.now
        cur.execute(
            "INSERT INTO spine.memberships "
            "(tenant_id, member_ref, entity_ref, relation, valid_from, valid_to, "
            " source, as_of, mirrored_at, superseded_at) "
            "VALUES (%s, %s, %s, %s, %s, NULL, %s, %s, %s, NULL) "
            "RETURNING membership_id::text",
            (T1, member_ref, entity_ref, relation, vf, source, ao, ma),
        )
        mid = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.member_contacts "
            "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
            "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
            (T1, member_ref, phone, ao, ma),
        )
        cur.execute(
            "INSERT INTO spine.member_contacts "
            "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
            "VALUES (%s, %s, 'email', %s, 'sis.contacts', %s, %s)",
            (T1, member_ref, email, ao, ma),
        )
        return mid

    @classmethod
    def _seed_graph_and_people(cls) -> None:
        prov = json.dumps({"source_document": "meridian-o11-missed-warning-fixture.pdf", "page": 1})
        cls.seeded_pii_tokens: list[str] = list(PHONE_RING)
        with cls.conn.cursor() as cur:
            spaces = (
                ("space-o11-control", "Aspen O11 Control Alcove", 0),
                ("space-o11-t2", "Aspen O11 West Annex", 2),
                ("space-o11-t3", "Aspen O11 Relay Gallery", 4),
                ("space-o11-t4", "Aspen O11 Eligibility Hall", 5),
            )
            for node_id, label, phone_offset in spaces:
                cls._add_node(cur, node_id, "space", label, prov)
                cls._add_edge(cur, "contains", "bldg-aspen", node_id, prov)
                cls._add_edge(
                    cur,
                    "route_to",
                    node_id,
                    "seat-mech-utilities",
                    prov,
                    attrs={"issue_class": AFFECTED_SAMPLE_LEAF},
                )
                for idx in range(2):
                    mref = f"m-{node_id}-{idx + 1}"
                    email = f"{mref}@example.edu"
                    phone = cls._phone(phone_offset + idx)
                    cls._add_membership(
                        cur, mref, node_id, phone=phone, email=email
                    )
                    cls.seeded_pii_tokens.extend([mref, email])

    @classmethod
    @contextlib.contextmanager
    def _signed_in_client(cls, handle: str, password: str = PW):
        with httpx.Client(base_url=cls.base_url, timeout=15.0) as client:
            r = client.post(
                "/api/console/session/login",
                json={"handle": handle, "password": password},
            )
            if r.status_code != 200:
                raise AssertionError(f"Login failed for {handle}: {r.status_code} {r.text}")
            yield client

    @classmethod
    def _set_oncall_roster(
        cls,
        *,
        primary_ref: str,
        primary_endpoint: str,
        backup_ref: str,
        backup_endpoint: str,
    ) -> dict[str, Any]:
        with cls._signed_in_client("dean-rivera") as client:
            r = client.put(
                "/api/console/oncall/roster",
                json={
                    "primary_ref": primary_ref,
                    "primary_endpoint": primary_endpoint,
                    "backup_ref": backup_ref,
                    "backup_endpoint": backup_endpoint,
                },
            )
            if r.status_code != 200:
                raise AssertionError(f"PUT /api/console/oncall/roster failed: {r.status_code} {r.text}")
            return r.json()

    @classmethod
    def _open_standing_question(
        cls,
        *,
        reporter_email: str,
        description: str,
        where: str,
        when: str,
    ) -> dict[str, Any]:
        cls.appellant_emails.append(reporter_email)
        with httpx.Client(base_url=cls.base_url, timeout=15.0) as client:
            r = client.post(
                "/api/reports",
                json={
                    "reporter_ref": reporter_email,
                    "content_text": description,
                    "appeal": {"where": where, "when": when},
                },
            )
            if r.status_code != 200:
                raise AssertionError(
                    f"Standing question POST /api/reports failed: {r.status_code} {r.text}"
                )
            return r.json()

    @classmethod
    def _create_assessed_incident_card(
        cls, *, space_id: str, reporter_email: str, content_text: str
    ) -> tuple[str, str | None]:
        with httpx.Client(base_url=cls.base_url, timeout=15.0) as client:
            r = client.post(
                "/api/reports",
                json={"content_text": content_text, "reporter_ref": reporter_email},
            )
            if r.status_code != 200:
                raise AssertionError(f"Report POST failed: {r.status_code} {r.text}")
            card_id = r.json()["card_id"]

        enter_understanding(cls.conn, tenant_id=T1, card_id=card_id)
        _seal_pipeline(
            cls.conn,
            T1,
            card_id,
            "understand.pipeline_degraded",
            ["u1"],
            ["breaker_open"],
            gated=False,
            route="triage_review",
        )
        with cls.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET base = 'triaged' "
                "WHERE tenant_id = %s AND card_id = %s AND base = 'triage_review'",
                (T1, card_id),
            )
            cur.execute(
                "UPDATE spine.cards SET base = 'active', resolve = 'owner_assigned', "
                "protect = 'impact_assessing' "
                "WHERE tenant_id = %s AND card_id = %s AND base = 'triaged'",
                (T1, card_id),
            )
        drafted = assess_and_draft(
            cls.conn,
            tenant_id=T1,
            card_id=card_id,
            entities=[space_id],
            owner_ref="seat-mech-utilities",
            now=cls.now,
            urgency="routine",
        )
        return card_id, drafted["notice_id"]

    @classmethod
    def _seed_control_card_and_appeal(cls) -> None:
        cls.control_card_id, cls.control_notice_id = cls._create_assessed_incident_card(
            space_id="space-o11-control",
            reporter_email="ctrl.o11.card@example.edu",
            content_text="Aspen O11 Control Alcove standby beacon blinking steadily.",
        )
        ctrl_ap = cls._open_standing_question(
            reporter_email="ctrl.o11.appeal@example.edu",
            description="Control standing question: checking whether Aspen O11 Control Alcove had a scheduled outage notice.",
            where="Aspen O11 Control Alcove",
            when="Monday 2026-12-28 09:00",
        )
        cls.control_appeal_id = ctrl_ap["appeal_id"]
        cls.control_appeal_card_id = ctrl_ap["card_id"]
        cls.control_appeal_receipt = ctrl_ap["receipt"]

        # Fold and anchor twice so control card's work order and control appeal
        # events are fully folded and anchored before baseline capture.
        cls._run_beat_no_delivery(with_tsa=True, with_window=False)
        cls._run_beat_no_delivery(with_tsa=True, with_window=False)
        cls.control_baseline = cls._snapshot_control_card_state()
        cls.control_appeal_baseline = cls._snapshot_control_appeal_state()

    @classmethod
    def _snapshot_control_card_state(cls) -> dict[str, Any]:
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve, protect, overlay, stale_pending "
                "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, cls.control_card_id),
            )
            card_row = cur.fetchone()
            cur.execute(
                "SELECT notice_id::text, state, urgency "
                "FROM spine.notices WHERE tenant_id = %s AND card_id = %s ORDER BY notice_id",
                (T1, cls.control_card_id),
            )
            notices = cur.fetchall()
            cur.execute(
                "SELECT audience_idx, status "
                "FROM spine.audiences WHERE tenant_id = %s AND card_id = %s ORDER BY audience_idx",
                (T1, cls.control_card_id),
            )
            audiences = cur.fetchall()
            cur.execute(
                "SELECT snapshot_id::text, recipient_count, criteria_version, seeds "
                "FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at, snapshot_id",
                (T1, cls.control_card_id),
            )
            snapshots = cur.fetchall()
            cur.execute(
                "SELECT count(*) FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, cls.control_card_id),
            )
            tasks = cur.fetchone()[0]
            cur.execute(
                "SELECT literal, actor_type, actor_ref, payload "
                "FROM spine.events WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
                (T1, cls.control_card_id),
            )
            events = cur.fetchall()
            cur.execute(
                "SELECT literal, folded FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY staging_seq",
                (T1, cls.control_card_id),
            )
            staging = cur.fetchall()
        return {
            "card": card_row,
            "notices": notices,
            "audiences": audiences,
            "snapshots": snapshots,
            "tasks": tasks,
            "events": events,
            "staging": staging,
        }

    @classmethod
    def _snapshot_control_appeal_state(cls) -> dict[str, Any]:
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT appeal_id::text, card_id::text, state, routed_to, "
                "answer_class, answered_by, opened_by, concerns, created_at "
                "FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
                (T1, cls.control_appeal_id),
            )
            appeal_row = cur.fetchone()
            cur.execute(
                "SELECT started_at, escalated_at, clock_minutes, clock_version "
                "FROM spine.appeal_clocks WHERE tenant_id = %s AND appeal_id = %s",
                (T1, cls.control_appeal_id),
            )
            clock_row = cur.fetchone()
            cur.execute(
                "SELECT base, resolve, protect, overlay, stale_pending "
                "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, cls.control_appeal_card_id),
            )
            card_row = cur.fetchone()
            cur.execute(
                "SELECT literal, actor_type, actor_ref, payload "
                "FROM spine.events WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
                (T1, cls.control_appeal_card_id),
            )
            events = cur.fetchall()
            cur.execute(
                "SELECT literal, folded, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY staging_seq",
                (T1, cls.control_appeal_card_id),
            )
            staging = cur.fetchall()
        return {
            "appeal": appeal_row,
            "clock": clock_row,
            "card": card_row,
            "events": events,
            "staging": staging,
        }

    @classmethod
    def _run_beat_no_delivery(
        cls,
        *,
        with_tsa: bool = True,
        with_window: bool = False,
        now: datetime | None = None,
    ) -> dict[str, Any]:
        """Run one real worker.beat with AI and delivery strictly disabled."""
        out = spine_worker.beat(
            cls.conn,
            tenant_id=T1,
            adapter=None,
            email_adapter=None,
            understanding=None,
            sign=cls.tsa_signer if with_tsa else None,
            trusted_ca_pem=cls.trusted_ca_pem if with_tsa else None,
            window_at=(lambda _t: "business_hours") if with_window else None,
            now=cls.now if now is None else now,
        )
        if "unconfigured" not in out.get("dispatch", {}):
            raise AssertionError(f"Delivery must stay disabled: {out.get('dispatch')}")
        if "unconfigured" not in out.get("understanding", {}):
            raise AssertionError(f"AI understanding must stay disabled: {out.get('understanding')}")
        return out

    def _assert_ai_and_delivery_off(self) -> None:
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            with admin.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.delivery_projections")
                deliveries = cur.fetchone()[0]
                cur.execute("SELECT count(*) FROM spine.ai_runs")
                ai_runs = cur.fetchone()[0]
        self.assertEqual(deliveries, 0, f"Expected 0 delivery_projections rows, found {deliveries}")
        self.assertEqual(ai_runs, 0, f"Expected 0 ai_runs rows, found {ai_runs}")

    def _run_published_verifier(
        self,
        bundle_path: Path,
        *,
        ca_path: Path | None = None,
        head: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        ca = self.ca_path if ca_path is None else ca_path
        cmd = [sys.executable, str(VERIFIER_SCRIPT), str(bundle_path), "--ca", str(ca)]
        if os.path.isfile(OPENSSL_3_BIN):
            cmd.extend(["--openssl", OPENSSL_3_BIN])
        if head is not None:
            cmd.extend(["--head", head])
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60)

    def _tenant_head(self) -> tuple[int, str]:
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT seq, encode(row_hash, 'hex') FROM spine.events "
                "WHERE tenant_id = %s ORDER BY seq DESC LIMIT 1",
                (T1,),
            )
            row = cur.fetchone()
            self.assertIsNotNone(row, "Tenant chain has no sealed events")
            return int(row[0]), str(row[1])

    def _file_ask_via_chrome(self, words: str) -> tuple[str, str, str]:
        """File a fresh fictional /ask question in an unauthenticated Chrome
        context and return `(token, short_ref, request_id)`."""
        page = self.browser.new_isolated_page()
        try:
            page.goto_html(f"{self.base_url}/ask")
            form_info = page.eval(
                """
                return {
                  hasTextarea: Boolean(document.querySelector('textarea#words[name="words"]')),
                  inputTypes: [...document.querySelectorAll('input')].map(i => i.type),
                  submitText: document.querySelector('button[type="submit"]')?.innerText || '',
                  bodyText: document.body.innerText,
                };
                """
            )
            self.assertTrue(form_info["hasTextarea"])
            self.assertEqual(form_info["inputTypes"], [], "Expected no contact input fields on /ask")
            self.assertIn(ask_door.ASK_DRAFTS["N-8"], form_info["submitText"])

            page.set_input("textarea#words", words)
            page.browser.clear_events(page.session_id)
            page.click("form button[type='submit']")
            page.wait_for(
                "document.querySelector('a[href^=\"/ask/\"]') !== null",
                desc="one-time /ask/{token} link after POST /ask",
            )
            posted = page.eval(
                """
                const a = document.querySelector('a[href^="/ask/"]');
                const refEl = document.querySelector('b');
                return {
                  href: a ? a.getAttribute('href') : null,
                  ref: refEl ? refEl.innerText.trim() : null,
                  bodyText: document.body.innerText,
                };
                """
            )
            self.assertIsNotNone(posted["href"])
            self.assertTrue(posted["href"].startswith("/ask/"))
            token = posted["href"][len("/ask/"):]
            self.assertEqual(len(token), spine_rr.TOKEN_LENGTH)
            short_ref = posted["ref"]
            self.assertRegex(short_ref, r"^[0-9a-f]{8}$")
            self.assertIn(ask_door.ASK_DRAFTS["N-9"], posted["bodyText"])
        finally:
            page.close()

        digest = spine_rr.hash_of(token)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT request_id::text FROM spine.record_requests "
                "WHERE tenant_id = %s AND token_hash = %s",
                (T1, digest),
            )
            row = cur.fetchone()
            self.assertIsNotNone(row, "Filed /ask request missing from spine.record_requests")
            request_id = row[0]
        self.assertEqual(spine_rr.ref(request_id), short_ref)
        return token, short_ref, request_id

    def _complete_rr_proofing_in_chrome(
        self, shield_page: _CdpPage, request_id: str, short_ref: str
    ) -> None:
        """Drive RecordRequests.tsx as shield-officer: proofing_needed -> answered_after_proof."""
        art_sel = f"article[aria-label='Request {short_ref}']"
        ans_sel = f"select[aria-labelledby*='answer-label-{request_id}']"
        btn_sel = f"#answer-{request_id}"

        shield_page.wait_for(
            f"document.querySelector({json.dumps(art_sel)}) !== null",
            desc=f"Request {short_ref} in RecordRequests.tsx",
        )
        # Step 1: interim class proofing_needed
        shield_page.set_select(ans_sel, "proofing_needed")
        shield_page.browser.clear_events(shield_page.session_id)
        shield_page.hold_button(btn_sel)
        shield_page.wait_for_network_response(
            f"/api/console/record-requests/{request_id}/answer", status=200
        )
        shield_page.wait_for(
            f"(document.querySelector({json.dumps(art_sel)})?.innerText || '').includes('Waiting for her proof')",
            desc=f"interim state Waiting for her proof for {short_ref}",
        )

        # Step 2: final class answered_after_proof
        shield_page.set_select(ans_sel, "answered_after_proof")
        shield_page.browser.clear_events(shield_page.session_id)
        shield_page.hold_button(btn_sel)
        shield_page.wait_for_network_response(
            f"/api/console/record-requests/{request_id}/answer", status=200
        )
        shield_page.wait_for(
            f"(document.querySelector({json.dumps(art_sel)})?.innerText || '').includes('Answered: answered_after_proof')",
            desc=f"final state answered_after_proof for {short_ref}",
        )

    def _answer_appeal_in_chrome(
        self,
        page: _CdpPage,
        *,
        appeal_id: str,
        outcome: str,
        reason: str,
        checked_cards: str | None = None,
        policy: str | None = None,
        expected_status: int = 200,
    ) -> dict[str, Any]:
        page.wait_for(
            f"document.querySelector('#appeal-outcome-{appeal_id}') !== null",
            desc=f"AnswerAct mounted for appeal {appeal_id}",
        )
        page.set_select(f"#appeal-outcome-{appeal_id}", outcome)
        if policy is not None:
            page.wait_for(
                f"document.querySelector('#appeal-policy-{appeal_id}') !== null "
                f"&& !document.querySelector('#appeal-policy-{appeal_id}').disabled",
                desc=f"policy input enabled for {appeal_id}",
            )
            page.set_input(f"#appeal-policy-{appeal_id}", policy)
        if checked_cards is not None:
            page.wait_for(
                f"document.querySelector('#appeal-cards-{appeal_id}') !== null",
                desc=f"checked_cards input for {appeal_id}",
            )
            page.set_input(f"#appeal-cards-{appeal_id}", checked_cards)
        page.set_input(f"#appeal-answer-reason-{appeal_id}", reason)
        page.browser.clear_events(page.session_id)
        page.hold_button(f"#appeal-answer-act-{appeal_id}")
        resp = page.wait_for_network_response(
            f"/api/console/appeals/{appeal_id}/answer", status=expected_status
        )
        if expected_status == 200:
            page.wait_for(
                f"document.querySelector('#appeal-who-{appeal_id}') === null",
                desc=f"answered appeal {appeal_id} removed from open list",
            )
        return resp

    def _take_over_appeal_in_chrome(
        self,
        page: _CdpPage,
        *,
        appeal_id: str,
        reason: str,
    ) -> dict[str, Any]:
        page.wait_for(
            f"document.querySelector('#appeal-takeover-reason-{appeal_id}') !== null",
            desc=f"TakeOverAct mounted for appeal {appeal_id}",
        )
        page.set_input(f"#appeal-takeover-reason-{appeal_id}", reason)
        page.browser.clear_events(page.session_id)
        page.hold_button(f"#appeal-takeover-act-{appeal_id}")
        resp = page.wait_for_network_response(
            f"/api/console/appeals/{appeal_id}/take-over", status=200
        )
        page.wait_for(
            f"document.querySelector('#appeal-answer-act-{appeal_id}') !== null",
            desc=f"AnswerAct mounted after take-over for appeal {appeal_id}",
        )
        return resp

    # ── TEST 1 ──────────────────────────────────────────────────────────────
    def test_1_first_missing_step_proofed_handoff_and_holder_desk_visibility(self) -> None:
        self._set_oncall_roster(
            primary_ref="ops-lead",
            primary_endpoint=EP_OPS_LEAD,
            backup_ref="dean-rivera",
            backup_endpoint=EP_DEAN_RIVERA,
        )

        # (1) First missing step from proofed sensitive-record request (/ask) to
        # standing question (spine.appeals).
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.appeals WHERE tenant_id = %s", (T1,))
            appeals_before = cur.fetchone()[0]

        ask_words = (
            "I was studying in Aspen O11 West Annex during Tuesday afternoon's "
            "power outage and never got a warning. What does the campus hold or do about me?"
        )
        ask_token, ask_ref, ask_id = self._file_ask_via_chrome(ask_words)
        self.proofed_ask_ids.append(ask_id)

        # Verify member page before proofing shows N-10 (waiting).
        member_page = self.browser.new_isolated_page()
        try:
            member_page.goto_html(f"{self.base_url}/ask/{ask_token}")
            waiting_text = member_page.eval("return document.body.innerText;")
            self.assertIn(ask_door.ASK_DRAFTS["N-10"], waiting_text)
            self.assertIn(ask_ref, waiting_text)
            self.assertNotIn(ask_words, waiting_text)
        finally:
            member_page.close()

        # Authorized shield-officer completes proofing in Chrome RecordRequests.tsx.
        shield_page = self.browser.new_isolated_page()
        try:
            shield_page.sign_in(self.base_url, "shield-officer")
            art_sel = f"article[aria-label='Request {ask_ref}']"
            shield_page.wait_for(
                f"document.querySelector({json.dumps(art_sel)}) !== null",
                desc=f"Request {ask_ref} visible to shield-officer",
            )
            pre_proof_controls = shield_page.eval(
                f"""
                const art = document.querySelector({json.dumps(art_sel)});
                const selects = [...art.querySelectorAll('select')].map(s =>
                  [...s.options].map(o => [o.value, o.textContent])
                );
                const links = [...art.querySelectorAll('a')].map(a => a.getAttribute('href'));
                const buttons = [...art.querySelectorAll('button')].map(b => b.innerText);
                return {{ selects, links, buttons, text: art.innerText }};
                """
            )
            self.assertEqual(len(pre_proof_controls["selects"]), 2)
            answer_opts = [v for v, _ in pre_proof_controls["selects"][0] if v]
            self.assertEqual(
                answer_opts,
                ["proofing_needed", "answered_after_proof", "not_proved", "not_a_record_request"],
            )
            self.assertEqual(pre_proof_controls["links"], [])
            self.assertNotIn("appeal", pre_proof_controls["text"].lower())

            self._complete_rr_proofing_in_chrome(shield_page, ask_id, ask_ref)

            post_proof_dom = shield_page.eval(
                f"""
                const art = document.querySelector({json.dumps(art_sel)});
                return {{
                  text: art.innerText,
                  buttons: art.querySelectorAll('button').length,
                  selects: art.querySelectorAll('select').length,
                  links: art.querySelectorAll('a').length,
                  inputs: art.querySelectorAll('input, textarea').length,
                }};
                """
            )
            self.assertIn("Answered: answered_after_proof by shield-officer.", post_proof_dom["text"])
            self.assertEqual(post_proof_dom["buttons"], 0)
            self.assertEqual(post_proof_dom["selects"], 0)
            self.assertEqual(post_proof_dom["links"], 0)
            self.assertEqual(post_proof_dom["inputs"], 0)
        finally:
            shield_page.close()

        # Fold so card-less access.door_answered enters spine.events.
        self._run_beat_no_delivery(with_tsa=True)

        # Empirically verify: 0 rows added to spine.appeals; card-less
        # access.door_answered sealed; 0 API handoff routes under /record-requests.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.appeals WHERE tenant_id = %s", (T1,))
            appeals_after_proof = cur.fetchone()[0]
            cur.execute(
                "SELECT interim_class, interim_by, final_class, final_by, seal_salt "
                "FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, ask_id),
            )
            rr_row = cur.fetchone()
            expected_seal_ref = spine_rr.seal_ref(bytes(rr_row[4]), T1, ask_id)
            cur.execute(
                "SELECT card_id, actor_type, actor_ref, payload "
                "FROM spine.events WHERE tenant_id = %s "
                "AND literal = 'access.door_answered' "
                "AND payload->>'request_ref' = %s ORDER BY seq",
                (T1, expected_seal_ref),
            )
            door_events = cur.fetchall()

        self.assertEqual(
            appeals_after_proof,
            appeals_before,
            "Completing proofing on RecordRequests must create 0 rows in spine.appeals",
        )
        self.assertEqual(rr_row[:4], ("proofing_needed", "shield-officer", "answered_after_proof", "shield-officer"))
        self.assertEqual(len(door_events), 2)
        for ev_card, ev_actor_type, ev_actor_ref, ev_payload in door_events:
            self.assertIsNone(ev_card, "access.door_answered must be card-less")
            self.assertEqual(ev_actor_type, "human")
            self.assertEqual(ev_actor_ref, "shield-officer")
            self.assertEqual(ev_payload["request_ref"], expected_seal_ref)
        self.assertEqual(
            [e[3]["answer_class"] for e in door_events],
            ["proofing_needed", "answered_after_proof"],
        )

        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon:
            openapi_paths = anon.get("/openapi.json").json()["paths"]
        rr_routes = sorted(
            f"{method.upper()} {path}"
            for path, ops in openapi_paths.items()
            if path.startswith("/api/console/record-requests")
            for method in ops
        )
        self.assertEqual(
            rr_routes,
            [
                "GET /api/console/record-requests",
                "POST /api/console/record-requests/floods/{flood_id}/end",
                "POST /api/console/record-requests/{request_id}/answer",
                "POST /api/console/record-requests/{request_id}/pass",
            ],
        )

        # Member page after proofing shows A-2 and offers 0 links/forms to open a standing question.
        member_page_2 = self.browser.new_isolated_page()
        try:
            member_page_2.goto_html(f"{self.base_url}/ask/{ask_token}")
            a2_info = member_page_2.eval(
                """
                return {
                  text: document.body.innerText,
                  links: [...document.querySelectorAll('a')].map(a => a.getAttribute('href')),
                  forms: document.querySelectorAll('form').length,
                };
                """
            )
            self.assertIn(ask_door.ASK_DRAFTS["A-2"], a2_info["text"])
            self.assertEqual(a2_info["links"], [])
            self.assertEqual(a2_info["forms"], 0)
        finally:
            member_page_2.close()

        # (2) Open two ordinary fictional un-anchored missed-warning standing
        # questions at distinct timestamps routed to already-authorized holder ops-lead.
        q1 = self._open_standing_question(
            reporter_email="elena.vance@example.edu",
            description="I was in Aspen North Wing during the 2pm outage and received no campus warning.",
            where="Aspen North Wing, Room 210",
            when="Tuesday 2026-12-29 14:00",
        )
        time.sleep(1.15)
        q2 = self._open_standing_question(
            reporter_email="marcus.bell@example.edu",
            description="I was in Cedar East Study Hall during the same utility alert and got no notice.",
            where="Cedar East Study Hall",
            when="Tuesday 2026-12-29 14:30",
        )
        for q in (q1, q2):
            self.assertEqual(q["disposition"], "appealed")
            self.assertIsNone(q["report_id"])
            self.assertIsNotNone(q["card_id"])
            self.assertIsNotNone(q["receipt"])
            self.assertEqual(
                receipt_door.read(q["receipt"], T1, receipt_door.APPEAL_DOMAIN),
                q["appeal_id"],
            )

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT (value->>'minutes')::int FROM spine.send_policy "
                "WHERE policy_key = %s ORDER BY version DESC LIMIT 1",
                (spine_escalation.APPEAL_CLOCK_KEY,),
            )
            policy_sla_minutes = cur.fetchone()[0]
            self.assertEqual(policy_sla_minutes, 240)
            cur.execute(
                "SELECT a.appeal_id::text, a.state, a.routed_to, a.created_at, k.started_at "
                "FROM spine.appeals a JOIN spine.appeal_clocks k "
                "ON k.tenant_id = a.tenant_id AND k.appeal_id = a.appeal_id "
                "WHERE a.tenant_id = %s AND a.appeal_id = ANY(%s::uuid[])",
                (T1, [q1["appeal_id"], q2["appeal_id"]]),
            )
            db_rows = {r[0]: r for r in cur.fetchall()}

        self.assertEqual(db_rows[q1["appeal_id"]][1:3], ("routed", "ops-lead"))
        self.assertEqual(db_rows[q2["appeal_id"]][1:3], ("routed", "ops-lead"))
        self.assertLess(db_rows[q1["appeal_id"]][3], db_rows[q2["appeal_id"]][3])
        self.assertLessEqual(db_rows[q1["appeal_id"]][4], db_rows[q1["appeal_id"]][3])
        self.assertLess(
            db_rows[q1["appeal_id"]][3] - db_rows[q1["appeal_id"]][4],
            timedelta(seconds=5),
        )
        self.assertLessEqual(db_rows[q2["appeal_id"]][4], db_rows[q2["appeal_id"]][3])
        self.assertLess(
            db_rows[q2["appeal_id"]][3] - db_rows[q2["appeal_id"]][4],
            timedelta(seconds=5),
        )

        # Authorized holder ops-lead reads GET /api/console/appeals and Chrome Appeals.tsx.
        with self._signed_in_client("ops-lead") as ops_client:
            r_list = ops_client.get("/api/console/appeals")
            self.assertEqual(r_list.status_code, 200, r_list.text)
            api_appeals = r_list.json()["appeals"]

        by_id = {item["appeal_id"]: item for item in api_appeals}
        self.assertIn(q1["appeal_id"], by_id)
        self.assertIn(q2["appeal_id"], by_id)
        ids_in_order = [item["appeal_id"] for item in api_appeals]
        self.assertLess(
            ids_in_order.index(q1["appeal_id"]),
            ids_in_order.index(q2["appeal_id"]),
            "Calm appeals sort by created_at ascending, not due deadline",
        )

        # (a) Which question is due: opened_at ONLY, zero due_at / SLA / clock fields.
        expected_keys = {
            "appeal_id", "card_id", "state", "held_by", "concerns",
            "opened_at", "overlay", "emergency", "content_withheld",
            "card_accessible", "this_seat",
        }
        forbidden_clock_keys = {
            "due_at", "deadline", "sla_minutes", "clock_minutes",
            "escalated_at", "overdue", "remaining_minutes", "started_at",
        }
        for aid in (q1["appeal_id"], q2["appeal_id"]):
            item = by_id[aid]
            self.assertEqual(set(item.keys()), expected_keys)
            self.assertEqual(set(item.keys()) & forbidden_clock_keys, set())
            self.assertEqual(item["held_by"], "ops-lead")
            self.assertEqual(
                item["this_seat"],
                {"may_answer": True, "may_take_over": False, "code": None, "message": None},
            )
            self.assertNotIn("report_id", item["concerns"])
            self.assertIn("uncovered_claim", item["concerns"])
        self.assertLess(by_id[q1["appeal_id"]]["opened_at"], by_id[q2["appeal_id"]]["opened_at"])

        # Inspect live Chrome Appeals.tsx DOM as ops-lead.
        ops_page = self.browser.new_isolated_page()
        try:
            ops_page.sign_in(self.base_url, "ops-lead")
            ops_page.wait_for(
                f"document.querySelector('#appeal-who-{q1['appeal_id']}') !== null "
                f"&& document.querySelector('#appeal-who-{q2['appeal_id']}') !== null",
                desc="both standing questions rendered in Appeals.tsx for ops-lead",
            )
            dom_snapshot = ops_page.eval(
                f"""
                const sec = document.querySelector("section.holds[aria-label='Open appeals']");
                const articles = [...sec.querySelectorAll('article.esc')];
                const ids = articles.map(a => a.querySelector('.escwho')?.innerText?.trim());
                const a1 = articles[ids.indexOf({json.dumps(q1['appeal_id'])})];
                const outcomeSel = a1.querySelector('#appeal-outcome-{q1['appeal_id']}');
                const cardsInput = a1.querySelector('#appeal-cards-{q1['appeal_id']}');
                return {{
                  orderIds: ids,
                  a1Text: a1.innerText,
                  a1Kicker: a1.querySelector('.esckick')?.innerText?.trim() || '',
                  a1Meta: a1.querySelector('.escmeta')?.innerText?.trim() || '',
                  a1Words: a1.querySelector('.askwords')?.innerText?.trim() || '',
                  outcomeOptions: [...outcomeSel.options].map(o => [o.value, o.textContent]),
                  cardsInputTag: cardsInput ? cardsInput.tagName : null,
                  cardsInputType: cardsInput ? cardsInput.type : null,
                  cardsInputList: cardsInput ? cardsInput.getAttribute('list') : null,
                  cardsLabel: a1.querySelector('#appeal-cards-label-{q1['appeal_id']}')?.innerText?.trim() || '',
                  hasDatalist: Boolean(a1.querySelector('datalist')),
                  hasSearchControl: Boolean(a1.querySelector('input[type="search"], button[aria-label*="search" i]')),
                  hasAnswerBtn: Boolean(a1.querySelector('#appeal-answer-act-{q1['appeal_id']}')),
                  hasTakeOverBtn: Boolean(a1.querySelector('#appeal-takeover-act-{q1['appeal_id']}')),
                }};
                """
            )
            self.assertLess(
                dom_snapshot["orderIds"].index(q1["appeal_id"]),
                dom_snapshot["orderIds"].index(q2["appeal_id"]),
            )
            # (a) Due clock absence in DOM
            self.assertRegex(dom_snapshot["a1Meta"], r"opened \d+[mhd] ago")
            lower_a1 = dom_snapshot["a1Text"].lower()
            for absent_term in ("due ", "deadline", "240", "sla", "overdue", "countdown"):
                self.assertNotIn(absent_term, lower_a1)
            # (b) Responsibility & un-anchored contestedness not surfaced upfront
            self.assertEqual(dom_snapshot["a1Kicker"].lower(), "open appeal · held by you")
            self.assertIn("held by ops-lead", dom_snapshot["a1Meta"])
            self.assertTrue(dom_snapshot["hasAnswerBtn"])
            self.assertFalse(dom_snapshot["hasTakeOverBtn"])
            self.assertNotIn("contested", lower_a1)
            # (c) What kind of answer the record supports
            self.assertIn(q1["card_id"], dom_snapshot["a1Meta"])
            self.assertIn("un-anchored question", dom_snapshot["a1Meta"])
            self.assertIn(
                "Reporter identity is withheld on this surface to protect who asked.",
                dom_snapshot["a1Text"],
            )
            self.assertNotIn("elena.vance@example.edu", dom_snapshot["a1Text"])
            self.assertIn("Aspen North Wing, Room 210", dom_snapshot["a1Text"])
            self.assertIn("Tuesday 2026-12-29 14:00", dom_snapshot["a1Text"])
            self.assertEqual(
                dom_snapshot["a1Words"],
                "I was in Aspen North Wing during the 2pm outage and received no campus warning.",
            )
            self.assertEqual(dom_snapshot["cardsInputTag"], "INPUT")
            self.assertEqual(dom_snapshot["cardsInputType"], "text")
            self.assertIsNone(dom_snapshot["cardsInputList"])
            self.assertFalse(dom_snapshot["hasDatalist"])
            self.assertFalse(dom_snapshot["hasSearchControl"])
            self.assertEqual(
                dom_snapshot["cardsLabel"],
                "Checked card IDs (comma-separated, leave blank if none)",
            )
            self.assertNotIn("delivery", lower_a1)
            self.assertNotIn("receipt", lower_a1)
            self.assertNotIn("eligible", lower_a1)
            self.assertEqual(
                dom_snapshot["outcomeOptions"],
                [
                    ["", "Choose an outcome"],
                    ["covered", "Covered (notice reached them)"],
                    ["should_have_been", "Should have been covered"],
                    ["correctly_not_covered", "Correctly not covered"],
                    ["record_expired", "Record expired"],
                ],
            )
        finally:
            ops_page.close()

        self._assert_ai_and_delivery_off()

    # ── TEST 2 ──────────────────────────────────────────────────────────────
    def test_2_accepted_answers_traced_to_what_returning_person_learns(self) -> None:
        # Establish an active campus institutional retention policy through the
        # intended two-human dual-control API (dean-rivera + shield-officer).
        with self._signed_in_client("dean-rivera") as dean_c:
            r_prop = dean_c.post(
                "/api/console/retention/policies/proposals",
                json={
                    "policy_ref": RETENTION_POLICY_REF,
                    "retention_seconds": 90 * 86400,
                    "reason": "Establish fictional 90-day report content retention schedule for O11 baseline",
                },
            )
            self.assertEqual(r_prop.status_code, 200, r_prop.text)
            proposal = r_prop.json()

        with self._signed_in_client("shield-officer") as sh_c:
            r_cosign = sh_c.post(
                f"/api/console/retention/policies/proposals/{proposal['proposal_id']}/co-sign",
                json={
                    "expected_commitment": proposal["action_commitment"],
                    "reason": "Co-sign fictional 90-day retention schedule",
                },
            )
            self.assertEqual(r_cosign.status_code, 200, r_cosign.text)
            self.assertEqual(r_cosign.json()["policy"]["policy_ref"], RETENTION_POLICY_REF)

        # Create one uncontested incident card so the 'covered' answer can cite
        # a real card UUID in checked_cards and verify it stays sealed and off the member page.
        uncontested_card_id, _ = self._create_assessed_incident_card(
            space_id="space-o11-t2",
            reporter_email="t2.incident.reporter@example.edu",
            content_text="Aspen O11 West Annex panel breaker trip reported at 15:00.",
        )

        # Set roster primary to uncontested holder dean-rivera so all 4 questions route to dean-rivera.
        self._set_oncall_roster(
            primary_ref="dean-rivera",
            primary_endpoint=EP_DEAN_RIVERA,
            backup_ref="ops-lead",
            backup_endpoint=EP_OPS_LEAD,
        )

        cases = [
            (
                "covered",
                "t2.covered@example.edu",
                "Standing question for covered outcome: did the West Annex outage notice include me?",
                "Aspen O11 West Annex",
                "Wednesday 2026-12-30 15:05",
                uncontested_card_id,
                None,
                "REASON_SENTINEL_COVERED_PRIVATE_701",
            ),
            (
                "should_have_been",
                "t2.shouldhave@example.edu",
                "Standing question for should_have_been outcome: I live in West Annex and got no warning.",
                "Aspen O11 West Annex, Room 204",
                "Wednesday 2026-12-30 15:10",
                "",
                None,
                "REASON_SENTINEL_SHOULD_HAVE_BEEN_PRIVATE_702",
            ),
            (
                "correctly_not_covered",
                "t2.notcovered@example.edu",
                "Standing question for correctly_not_covered outcome: was South Library covered by the Annex alert?",
                "South Library Reading Room",
                "Wednesday 2026-12-30 15:15",
                "",
                None,
                "REASON_SENTINEL_CORRECTLY_NOT_COVERED_PRIVATE_703",
            ),
            (
                "record_expired",
                "t2.expired@example.edu",
                "Standing question for record_expired outcome: asking about a past-term warning window.",
                "Aspen O11 West Annex",
                "Prior academic term",
                None,
                RETENTION_POLICY_REF,
                "REASON_SENTINEL_RECORD_EXPIRED_PRIVATE_704",
            ),
        ]

        opened: dict[str, dict[str, Any]] = {}
        for outcome, email, desc, where, when, checked, policy, reason in cases:
            res = self._open_standing_question(
                reporter_email=email,
                description=desc,
                where=where,
                when=when,
            )
            opened[outcome] = {
                **res,
                "checked": checked,
                "policy": policy,
                "reason": reason,
            }

        # Snapshot pre-answer correction/reopen/escalation counts for should_have_been check.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal IN ('correction.issued', 'card.reopened')",
                (T1,),
            )
            corr_reopen_before = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.notices "
                "WHERE tenant_id = %s AND harm_correction",
                (T1,),
            )
            harm_notices_before = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s",
                (T1,),
            )
            esc_tasks_before = cur.fetchone()[0]

        # Already-authorized uncontested holder dean-rivera answers all 4 in Chrome Appeals.tsx.
        dean_page = self.browser.new_isolated_page()
        try:
            dean_page.sign_in(self.base_url, "dean-rivera")
            for outcome, _, _, _, _, checked, policy, reason in cases:
                aid = opened[outcome]["appeal_id"]
                if outcome == "should_have_been":
                    dean_page.wait_for(
                        f"document.querySelector('#appeal-outcome-{aid}') !== null",
                        desc=f"AnswerAct for {aid}",
                    )
                    dean_page.set_select(f"#appeal-outcome-{aid}", "should_have_been")
                    caveat_text = dean_page.eval(
                        f"return document.querySelector('#appeal-caveat-{aid}')?.innerText?.trim() || '';"
                    )
                    self.assertEqual(
                        caveat_text,
                        "This answer sends no correction by itself. Reopening the card and "
                        "issuing any correction is your next act from the card.",
                    )
                self._answer_appeal_in_chrome(
                    dean_page,
                    appeal_id=aid,
                    outcome=outcome,
                    reason=reason,
                    checked_cards=checked,
                    policy=policy,
                    expected_status=200,
                )
        finally:
            dean_page.close()

        # Verify should_have_been created 0 correction events, 0 reopens,
        # 0 harm_correction notices, and 0 follow-up escalation tasks.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal IN ('correction.issued', 'card.reopened')",
                (T1,),
            )
            self.assertEqual(cur.fetchone()[0], corr_reopen_before)
            cur.execute(
                "SELECT count(*) FROM spine.notices "
                "WHERE tenant_id = %s AND harm_correction",
                (T1,),
            )
            self.assertEqual(cur.fetchone()[0], harm_notices_before)
            cur.execute(
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s",
                (T1,),
            )
            self.assertEqual(cur.fetchone()[0], esc_tasks_before)

        # Fold and anchor under TSA.
        self._run_beat_no_delivery(with_tsa=True)
        head_seq, head_hash = self._tenant_head()

        # Open each returning person's GET /r/{appeal_token} page in an
        # unauthenticated Chrome 159 context and verify exact sentences & non-leakage.
        expected_sentences = {
            "covered": (
                f"{spine_appeal.HELD} "
                f"Answered: {spine_appeal.OUTCOME_WORDS['covered']}. "
                f"{spine_appeal.WHY_NOT['covered']}"
            ),
            "should_have_been": (
                f"{spine_appeal.HELD} "
                f"Answered: {spine_appeal.OUTCOME_WORDS['should_have_been']}. "
                f"{spine_appeal.WHY_NOT['should_have_been']}"
            ),
            "correctly_not_covered": (
                f"{spine_appeal.HELD} "
                f"Answered: {spine_appeal.OUTCOME_WORDS['correctly_not_covered']}. "
                f"{spine_appeal.WHY_NOT['correctly_not_covered']}"
            ),
            "record_expired": (
                f"{spine_appeal.HELD} "
                f"Answered: {spine_appeal.OUTCOME_WORDS['record_expired'].format(policy=RETENTION_POLICY_REF)}. "
                f"{spine_appeal.WHY_NOT['record_expired']}"
            ),
        }

        member_page = self.browser.new_isolated_page()
        try:
            for outcome, email, _, _, _, _, _, reason in cases:
                info = opened[outcome]
                member_page.goto_html(f"{self.base_url}/r/{info['receipt']}")
                page_data = member_page.eval(
                    """
                    return {
                      text: document.body.innerText,
                      forms: document.querySelectorAll('form').length,
                      paragraphs: [...document.querySelectorAll('p')].map(p => p.innerText),
                    };
                    """
                )
                txt = page_data["text"]
                self.assertIn(expected_sentences[outcome], txt)
                self.assertIn(receipt_door.ANYONE_WITH_THE_APPEAL_LINK, txt)
                self.assertIn(receipt_door.NOT_SEATED, txt)
                self.assertEqual(page_data["forms"], 0, "Un-anchored appeal page has no contest form")
                # Zero operator handle, typed reason, checked_cards, or IDs leak onto member page.
                for forbidden in (
                    "dean-rivera",
                    "Dean Rivera",
                    reason,
                    uncontested_card_id,
                    info["card_id"],
                    info["appeal_id"],
                    email,
                ):
                    self.assertNotIn(forbidden, txt, f"Leaked {forbidden!r} on {outcome} member page")
                if outcome == "should_have_been":
                    self.assertIn("you should have been covered, and a correction follows", txt)
                if outcome == "record_expired":
                    self.assertIn(RETENTION_POLICY_REF, txt)
                    # W8-P3c: cites named retention policy only, never record dates.
                    self.assertIsNone(
                        re.search(r"\b20\d{2}-\d{2}-\d{2}\b", txt),
                        f"Record date leaked on record_expired member page: {txt!r}",
                    )
        finally:
            member_page.close()

        # Verify sealed appeal.answered events in spine.events AND TSA-verified GET /export.
        sample_card = opened["covered"]["card_id"]
        with self._signed_in_client("dean-rivera") as dean_c:
            r_exp = dean_c.get(f"/api/console/cards/{sample_card}/export")
            self.assertEqual(r_exp.status_code, 200, r_exp.text)
            bundle = r_exp.json()

        with tempfile.TemporaryDirectory(prefix="o11-t2-verify-") as td:
            bpath = Path(td) / "export-t2.json"
            bpath.write_text(json.dumps(bundle), encoding="utf-8")
            proc = self._run_published_verifier(bpath, head=f"{head_seq}:{head_hash}")
        self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertTrue(proc.stdout.startswith("GREEN:"), proc.stdout)

        export_answers = {
            ev["payload"]["appeal_id"]: ev
            for ev in bundle["events"]
            if ev["literal"] == "appeal.answered"
        }
        for outcome, _, _, _, _, checked, policy, reason in cases:
            aid = opened[outcome]["appeal_id"]
            self.assertIn(aid, export_answers)
            ev = export_answers[aid]
            self.assertEqual(ev["actor_type"], "human")
            self.assertEqual(ev["actor_ref"], "dean-rivera")
            self.assertEqual(ev["payload"]["outcome"], outcome)
            self.assertEqual(ev["payload"]["reason"], reason)
            if outcome == "record_expired":
                self.assertEqual(ev["payload"]["policy"], policy)
                self.assertNotIn("checked_cards", ev["payload"])
            elif outcome == "covered":
                self.assertEqual(ev["payload"]["checked_cards"], [uncontested_card_id])
            else:
                self.assertEqual(ev["payload"]["checked_cards"], [])

        self._assert_ai_and_delivery_off()

    # ── TEST 3 ──────────────────────────────────────────────────────────────
    def test_3_handoff_to_named_responder_operator_view_and_original_clock(self) -> None:
        # (a) Un-anchored standing question contested on checked_cards.
        self._set_oncall_roster(
            primary_ref="ops-lead",
            primary_endpoint=EP_OPS_LEAD,
            backup_ref="dean-rivera",
            backup_endpoint=EP_DEAN_RIVERA,
        )

        # Create an ordinary non-elevated incident card and have ops-lead perform
        # a lawful prior human act on it (assigning work to r-okafor) BEFORE the appeal opens.
        incident_card_id, _ = self._create_assessed_incident_card(
            space_id="space-o11-t3",
            reporter_email="t3.incident.reporter@example.edu",
            content_text="Aspen O11 Relay Gallery transformer buzz reported at 11:00.",
        )
        with self._signed_in_client("ops-lead") as ops_c:
            r_assign = ops_c.post(
                f"/api/console/cards/{incident_card_id}/assign",
                json={"assignee_ref": "r-okafor", "ack_minutes": 120},
            )
            self.assertEqual(r_assign.status_code, 200, r_assign.text)
        self._run_beat_no_delivery(with_tsa=True)

        # Open un-anchored standing question -> routes to ops-lead (unaware of checked_cards).
        ap_3a = self._open_standing_question(
            reporter_email="t3.contested@example.edu",
            description="I was in Aspen O11 Relay Gallery during the 11:00 transformer work and received no notice.",
            where="Aspen O11 Relay Gallery",
            when="Wednesday 2026-12-30 11:05",
        )
        aid_3a = ap_3a["appeal_id"]
        tok_3a = ap_3a["receipt"]

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.created_at, k.started_at FROM spine.appeals a "
                "JOIN spine.appeal_clocks k ON k.tenant_id = a.tenant_id AND k.appeal_id = a.appeal_id "
                "WHERE a.tenant_id = %s AND a.appeal_id = %s",
                (T1, aid_3a),
            )
            created_3a, started_3a_before = cur.fetchone()
        self.assertLessEqual(started_3a_before, created_3a)
        self.assertLess(created_3a - started_3a_before, timedelta(seconds=5))

        # Verify member page before hand-over shows HELD.
        member_page = self.browser.new_isolated_page()
        try:
            member_page.goto_html(f"{self.base_url}/r/{tok_3a}")
            pre_handoff_member = member_page.eval("return document.body.innerText;")
            self.assertIn(spine_appeal.HELD, pre_handoff_member)
            self.assertNotIn("ops-lead", pre_handoff_member)
            self.assertNotIn("dean-rivera", pre_handoff_member)
        finally:
            member_page.close()

        # ops-lead tries to answer in Chrome Appeals.tsx naming incident_card_id -> lawful 403 NotThisSeat.
        ops_page = self.browser.new_isolated_page()
        try:
            ops_page.sign_in(self.base_url, "ops-lead")
            self._answer_appeal_in_chrome(
                ops_page,
                appeal_id=aid_3a,
                outcome="correctly_not_covered",
                reason="Checked Relay Gallery card from ops-lead desk",
                checked_cards=incident_card_id,
                expected_status=403,
            )
            ops_page.wait_for(
                f"document.querySelector(\"p.refused[data-refusal-appeal-id='{aid_3a}']\") !== null",
                desc="403 NotThisSeat refusal banner rendered in Appeals.tsx",
            )
            refusal_text = ops_page.eval(
                f"return document.querySelector(\"p.refused[data-refusal-appeal-id='{aid_3a}']\")?.innerText?.trim() || '';"
            )
            self.assertEqual(refusal_text, spine_appeal.CONTESTED_ON_A_NAMED_CARD)
            # Refusal does NOT name which uncontested seat should take it over.
            self.assertNotIn("dean-rivera", refusal_text)
            self.assertNotIn("r-okafor", refusal_text)

            # On reload, GET /api/console/appeals still does not know checked_cards,
            # so ops-lead STILL gets may_answer=true and AnswerAct still renders.
            ops_page.goto_console(f"{self.base_url}/console")
            ops_page.wait_for(
                f"document.querySelector('#appeal-who-{aid_3a}') !== null",
                desc=f"appeal {aid_3a} rendered after reload for ops-lead",
            )
            reloaded_may_answer = ops_page.eval(
                f"return Boolean(document.querySelector('#appeal-answer-act-{aid_3a}'));"
            )
            self.assertTrue(reloaded_may_answer)
            with self._signed_in_client("ops-lead") as ops_c:
                item_3a = next(
                    x for x in ops_c.get("/api/console/appeals").json()["appeals"]
                    if x["appeal_id"] == aid_3a
                )
                self.assertTrue(item_3a["this_seat"]["may_answer"])
                self.assertEqual(item_3a["held_by"], "ops-lead")

            # Uncontested named responder dean-rivera opens Chrome Appeals.tsx,
            # sees held by ops-lead + TakeOverAct, and executes take-over.
            dean_page = self.browser.new_isolated_page()
            try:
                dean_page.sign_in(self.base_url, "dean-rivera")
                dean_page.wait_for(
                    f"document.querySelector('#appeal-takeover-act-{aid_3a}') !== null",
                    desc=f"TakeOverAct mounted for dean-rivera on {aid_3a}",
                )
                dean_pre = dean_page.eval(
                    f"""
                    const art = document.querySelector('#appeal-who-{aid_3a}').closest('article.esc');
                    return {{
                      text: art.innerText,
                      hasAnswerBtn: Boolean(art.querySelector('#appeal-answer-act-{aid_3a}')),
                      hasTakeOverBtn: Boolean(art.querySelector('#appeal-takeover-act-{aid_3a}')),
                    }};
                    """
                )
                self.assertIn("held by ops-lead", dean_pre["text"])
                self.assertIn(
                    "Makes this appeal yours and seals the hand-over in your name with your reason. "
                    "Her response clock keeps running.",
                    dean_pre["text"],
                )
                self.assertFalse(dean_pre["hasAnswerBtn"])
                self.assertTrue(dean_pre["hasTakeOverBtn"])

                takeover_reason = "Taking over uncontested review after ops-lead acted on Relay Gallery card"
                self._take_over_appeal_in_chrome(
                    dean_page, appeal_id=aid_3a, reason=takeover_reason
                )

                # Verify appeal.routed{to, from, reason} staged & started_at untouched.
                with self.conn.cursor() as cur:
                    cur.execute(
                        "SELECT a.routed_to, k.started_at, k.escalated_at "
                        "FROM spine.appeals a JOIN spine.appeal_clocks k "
                        "ON k.tenant_id = a.tenant_id AND k.appeal_id = a.appeal_id "
                        "WHERE a.tenant_id = %s AND a.appeal_id = %s",
                        (T1, aid_3a),
                    )
                    routed_to_now, started_3a_after, esc_3a = cur.fetchone()
                    cur.execute(
                        "SELECT payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s AND literal = 'appeal.routed' "
                        "AND payload->'_actor'->>'type' = 'human' "
                        "ORDER BY staging_seq DESC LIMIT 1",
                        (T1, ap_3a["card_id"]),
                    )
                    routed_payload = cur.fetchone()[0]

                self.assertEqual(routed_to_now, "dean-rivera")
                self.assertEqual(started_3a_after, started_3a_before)
                self.assertIsNone(esc_3a)
                self.assertEqual(routed_payload["to"], "dean-rivera")
                self.assertEqual(routed_payload["from"], "ops-lead")
                self.assertEqual(routed_payload["reason"], takeover_reason)
                self.assertEqual(routed_payload["_actor"], {"type": "human", "ref": "dean-rivera"})

                # Reload ops-lead's view -> now sees held by dean-rivera, may_answer=false.
                ops_page.goto_console(f"{self.base_url}/console")
                ops_page.wait_for(
                    f"document.querySelector('#appeal-who-{aid_3a}') !== null",
                    desc=f"appeal {aid_3a} visible to ops-lead after hand-over",
                )
                ops_after = ops_page.eval(
                    f"""
                    const art = document.querySelector('#appeal-who-{aid_3a}').closest('article.esc');
                    return {{
                      text: art.innerText,
                      hasAnswerBtn: Boolean(art.querySelector('#appeal-answer-act-{aid_3a}')),
                    }};
                    """
                )
                self.assertIn("held by dean-rivera", ops_after["text"])
                self.assertFalse(ops_after["hasAnswerBtn"])
                with self._signed_in_client("ops-lead") as ops_c:
                    item_3a_after = next(
                        x for x in ops_c.get("/api/console/appeals").json()["appeals"]
                        if x["appeal_id"] == aid_3a
                    )
                    self.assertFalse(item_3a_after["this_seat"]["may_answer"])
                    self.assertEqual(item_3a_after["held_by"], "dean-rivera")

                # Returning member's GET /r/{token} stays unchanged across hand-over.
                member_mid = self.browser.new_isolated_page()
                try:
                    member_mid.goto_html(f"{self.base_url}/r/{tok_3a}")
                    mid_text = member_mid.eval("return document.body.innerText;")
                    self.assertIn(spine_appeal.HELD, mid_text)
                    self.assertNotIn("ops-lead", mid_text)
                    self.assertNotIn("dean-rivera", mid_text)
                    self.assertNotIn(takeover_reason, mid_text)
                finally:
                    member_mid.close()

                # dean-rivera now answers with checked_cards=[incident_card_id] (200).
                self._answer_appeal_in_chrome(
                    dean_page,
                    appeal_id=aid_3a,
                    outcome="correctly_not_covered",
                    reason="Uncontested review confirmed Relay Gallery area was outside alert radius",
                    checked_cards=incident_card_id,
                    expected_status=200,
                )

                # Original clock continuity proof on a taken-over unanswered appeal (ap_3b):
                ap_3b = self._open_standing_question(
                    reporter_email="t3.clockcontinuity@example.edu",
                    description="Standing question to verify original 240-minute clock across take-over.",
                    where="Aspen O11 Relay Gallery East",
                    when="Wednesday 2026-12-30 11:30",
                )
                aid_3b = ap_3b["appeal_id"]
                tok_3b = ap_3b["receipt"]
                with self.conn.cursor() as cur:
                    cur.execute(
                        "SELECT a.created_at, k.started_at FROM spine.appeals a "
                        "JOIN spine.appeal_clocks k ON k.tenant_id = a.tenant_id AND k.appeal_id = a.appeal_id "
                        "WHERE a.tenant_id = %s AND a.appeal_id = %s",
                        (T1, aid_3b),
                    )
                    created_3b, started_3b_orig = cur.fetchone()
                self.assertLessEqual(started_3b_orig, created_3b)
                self.assertLess(created_3b - started_3b_orig, timedelta(seconds=5))

                dean_page.goto_console(f"{self.base_url}/console")
                self._take_over_appeal_in_chrome(
                    dean_page,
                    appeal_id=aid_3b,
                    reason="Taking over to test original 240m clock continuity",
                )
                with self.conn.cursor() as cur:
                    cur.execute(
                        "SELECT started_at, escalated_at FROM spine.appeal_clocks "
                        "WHERE tenant_id = %s AND appeal_id = %s",
                        (T1, aid_3b),
                    )
                    started_3b_post_takeover, esc_3b_pre = cur.fetchone()
                self.assertEqual(started_3b_post_takeover, started_3b_orig)
                self.assertIsNone(esc_3b_pre)

                # Age ap_3b's original started_at by 241m (schema-permitted move earlier,
                # migration 0142) and run escalation.sweep_appeal_clocks.
                with psycopg.connect(db_util.DSN, autocommit=True) as admin:
                    with admin.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                        cur.execute(
                            "UPDATE spine.appeal_clocks "
                            "SET started_at = started_at - interval '241 minutes' "
                            "WHERE tenant_id = %s AND appeal_id = %s",
                            (T1, aid_3b),
                        )
                sweep_out = spine_escalation.sweep_appeal_clocks(self.conn, tenant_id=T1)
                self.assertEqual(sweep_out, {"escalated": 1})

                with self.conn.cursor() as cur:
                    cur.execute(
                        "SELECT escalated_at, clock_minutes, clock_version "
                        "FROM spine.appeal_clocks WHERE tenant_id = %s AND appeal_id = %s",
                        (T1, aid_3b),
                    )
                    esc_at_3b, clk_mins_3b, clk_ver_3b = cur.fetchone()
                    cur.execute(
                        "SELECT payload FROM spine.event_staging "
                        "WHERE tenant_id = %s AND card_id = %s "
                        "AND literal = 'report.stale_escalated' "
                        "AND payload->>'appeal_id' = %s",
                        (T1, ap_3b["card_id"], aid_3b),
                    )
                    esc_payload_3b = cur.fetchone()[0]
                self.assertIsNotNone(esc_at_3b)
                self.assertEqual(int(clk_mins_3b), 240)
                self.assertEqual(int(clk_ver_3b), 1)
                self.assertEqual(esc_payload_3b["kind"], spine_escalation.APPEAL_KIND)
                self.assertEqual(esc_payload_3b["routed_to"], "dean-rivera")
                self.assertEqual(esc_payload_3b["clock_minutes"], 240)

                # Returning member's page STILL shows HELD (no clock/escalation words).
                member_3b = self.browser.new_isolated_page()
                try:
                    member_3b.goto_html(f"{self.base_url}/r/{tok_3b}")
                    txt_3b = member_3b.eval("return document.body.innerText;")
                    self.assertIn(spine_appeal.HELD, txt_3b)
                    self.assertNotIn("escalat", txt_3b.lower())
                    self.assertNotIn("240", txt_3b)
                finally:
                    member_3b.close()
            finally:
                dean_page.close()
        finally:
            ops_page.close()

        # (b) Sensitive-record proofing pass (RecordRequests: shield-officer -> shield-backup).
        ask_3_token, ask_3_ref, ask_3_id = self._file_ask_via_chrome(
            "Sensitive missed-warning check needing backup shield review for Aspen Relay Gallery."
        )
        type(self).passed_ask_id = ask_3_id

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT created_at, routed_to, passed_at, seal_salt "
                "FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, ask_3_id),
            )
            ask_3_created_orig, ask_3_routed_init, ask_3_passed_init, ask_3_salt = cur.fetchone()
        self.assertEqual(ask_3_routed_init, "shield_officer")
        self.assertIsNone(ask_3_passed_init)
        expected_ask_3_seal_ref = spine_rr.seal_ref(bytes(ask_3_salt), T1, ask_3_id)

        sh_officer_page = self.browser.new_isolated_page()
        try:
            sh_officer_page.sign_in(self.base_url, "shield-officer")
            art_sel = f"article[aria-label='Request {ask_3_ref}']"
            pass_sel = f"select[aria-labelledby*='pass-label-{ask_3_id}']"
            pass_btn = f"#pass-{ask_3_id}"
            sh_officer_page.wait_for(
                f"document.querySelector({json.dumps(pass_sel)}) !== null",
                desc=f"PassAct mounted for {ask_3_ref}",
            )
            sh_officer_page.set_select(pass_sel, "cannot_answer_in_time")
            sh_officer_page.browser.clear_events(sh_officer_page.session_id)
            sh_officer_page.hold_button(pass_btn)
            sh_officer_page.wait_for_network_response(
                f"/api/console/record-requests/{ask_3_id}/pass", status=200
            )
            sh_officer_page.wait_for(
                f"(document.querySelector({json.dumps(art_sel)})?.innerText || '').includes('Passed to the backup')",
                desc=f"shield-officer sees passed state for {ask_3_ref}",
            )
            officer_post_pass = sh_officer_page.eval(
                f"""
                const art = document.querySelector({json.dumps(art_sel)});
                return {{
                  text: art.innerText,
                  hasPassBtn: Boolean(art.querySelector({json.dumps(pass_btn)})),
                }};
                """
            )
            self.assertIn("Passed to the backup", officer_post_pass["text"])
            self.assertFalse(officer_post_pass["hasPassBtn"])
        finally:
            sh_officer_page.close()

        # Verify DB state + card-less seal + untouched created_at.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT created_at, routed_to, passed_by, pass_reason, escalated_at "
                "FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, ask_3_id),
            )
            ask_3_created_post, routed_3, passed_by_3, pass_reason_3, esc_3_pre = cur.fetchone()
            cur.execute(
                "SELECT card_id, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.door_answered' "
                "AND payload->>'request_ref' = %s",
                (T1, expected_ask_3_seal_ref),
            )
            pass_seal_card, pass_seal_payload = cur.fetchone()

        self.assertEqual(ask_3_created_post, ask_3_created_orig)
        self.assertEqual(routed_3, "shield_backup")
        self.assertEqual(passed_by_3, "shield-officer")
        self.assertEqual(pass_reason_3, "cannot_answer_in_time")
        self.assertIsNone(esc_3_pre)
        self.assertIsNone(pass_seal_card)
        self.assertEqual(pass_seal_payload["passed_to"], "shield_backup")
        self.assertEqual(pass_seal_payload["_actor"], {"type": "human", "ref": "shield-officer"})
        self.assertNotIn("pass_reason", pass_seal_payload)
        self.assertNotIn("reason", pass_seal_payload)

        # Member page shows N-11 (passed to a second person at the campus).
        ask_member_page = self.browser.new_isolated_page()
        try:
            ask_member_page.goto_html(f"{self.base_url}/ask/{ask_3_token}")
            n11_text = ask_member_page.eval("return document.body.innerText;")
            self.assertIn(ask_door.ASK_DRAFTS["N-11"], n11_text)
            self.assertNotIn("shield-backup", n11_text)
            self.assertNotIn("cannot_answer_in_time", n11_text)
        finally:
            ask_member_page.close()

        # Verify original 240-minute record_request_answer_escalation clock continues
        # from original created_at untouched across pass -> escalates at created_at + 241m.
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            with admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.record_requests "
                    "SET created_at = created_at - interval '241 minutes' "
                    "WHERE tenant_id = %s AND request_id = %s",
                    (T1, ask_3_id),
                )
        rr_sweep_out = spine_rr.sweep(self.conn, tenant_id=T1)
        self.assertEqual(rr_sweep_out.get("escalated"), 1)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT escalated_at, clock_minutes, clock_version, routed_to "
                "FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, ask_3_id),
            )
            rr_esc_at, rr_clk_mins, rr_clk_ver, rr_routed_after_sweep = cur.fetchone()
        self.assertIsNotNone(rr_esc_at)
        self.assertEqual(int(rr_clk_mins), 240)
        self.assertEqual(int(rr_clk_ver), 1)
        self.assertEqual(rr_routed_after_sweep, "shield_backup")

        # Verify shield-backup is the active holder and can act on RecordRequests.tsx.
        sh_backup_page = self.browser.new_isolated_page()
        try:
            sh_backup_page.sign_in(self.base_url, "shield-backup")
            art_sel = f"article[aria-label='Request {ask_3_ref}']"
            ans_sel = f"select[aria-labelledby*='answer-label-{ask_3_id}']"
            ans_btn = f"#answer-{ask_3_id}"
            sh_backup_page.wait_for(
                f"document.querySelector({json.dumps(ans_sel)}) !== null",
                desc=f"shield-backup sees AnswerAct for passed request {ask_3_ref}",
            )
            sh_backup_page.set_select(ans_sel, "proofing_needed")
            sh_backup_page.browser.clear_events(sh_backup_page.session_id)
            sh_backup_page.hold_button(ans_btn)
            sh_backup_page.wait_for_network_response(
                f"/api/console/record-requests/{ask_3_id}/answer", status=200
            )
            sh_backup_page.wait_for(
                f"(document.querySelector({json.dumps(art_sel)})?.innerText || '').includes('Waiting for her proof')",
                desc=f"shield-backup recorded proofing_needed for {ask_3_ref}",
            )
        finally:
            sh_backup_page.close()

        self._assert_ai_and_delivery_off()

    # ── TEST 4 ──────────────────────────────────────────────────────────────
    def test_4_eligibility_vs_receipt_and_saved_answer_vs_person_read(self) -> None:
        # (a) Eligibility vs. Evidence of Receipt.
        eligible_card_id, eligible_notice_id = self._create_assessed_incident_card(
            space_id="space-o11-t4",
            reporter_email="t4.incident.reporter@example.edu",
            content_text="Aspen O11 Eligibility Hall feeder outage reported at 16:00.",
        )
        type(self).eligible_card_id = eligible_card_id
        self.assertIsNotNone(eligible_notice_id)
        self._run_beat_no_delivery(with_tsa=True)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_count FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at DESC LIMIT 1",
                (T1, eligible_card_id),
            )
            snap_count = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.delivery_projections WHERE tenant_id = %s", (T1,))
            deliv_count = cur.fetchone()[0]
        self.assertEqual(snap_count, 2, "Expected sealed eligible audience snapshot with 2 residents")
        self.assertEqual(deliv_count, 0, "Delivery is strictly OFF: 0 delivery_projections rows")

        self._set_oncall_roster(
            primary_ref="dean-rivera",
            primary_endpoint=EP_DEAN_RIVERA,
            backup_ref="ops-lead",
            backup_endpoint=EP_OPS_LEAD,
        )

        # Open 2 standing questions: 4a checked against eligible_card_id (0 deliveries),
        # 4b checked against checked_cards=[] (no card at all).
        ap_4a = self._open_standing_question(
            reporter_email="t4.elig.card@example.edu",
            description="Eligibility vs receipt (with card): I was in Eligibility Hall and never got a warning.",
            where="Aspen O11 Eligibility Hall",
            when="Wednesday 2026-12-30 16:05",
        )
        ap_4b = self._open_standing_question(
            reporter_email="t4.elig.empty@example.edu",
            description="Eligibility vs receipt (no card): I missed a warning on West Quad.",
            where="West Quad",
            when="Wednesday 2026-12-30 16:10",
        )
        # Open 3rd standing question (4c) for Saved Answer vs. Person Has Read It.
        ap_4c = self._open_standing_question(
            reporter_email="t4.readblind@example.edu",
            description="Read-blindness check: asking whether North Lawn was covered by the afternoon alert.",
            where="North Lawn",
            when="Wednesday 2026-12-30 16:15",
        )
        type(self).answered_appeal_card_id = ap_4c["card_id"]

        dean_page = self.browser.new_isolated_page()
        try:
            dean_page.sign_in(self.base_url, "dean-rivera")
            dean_page.wait_for(
                f"document.querySelector('#appeal-outcome-{ap_4a['appeal_id']}') !== null",
                desc="appeal 4a rendered in Appeals.tsx",
            )
            covered_label = dean_page.eval(
                f"""
                const sel = document.querySelector('#appeal-outcome-{ap_4a['appeal_id']}');
                const opt = [...sel.options].find(o => o.value === 'covered');
                return opt ? opt.textContent : null;
                """
            )
            self.assertEqual(covered_label, "Covered (notice reached them)")

            # Answer 4a with outcome='covered' against eligible_card_id (0 deliveries) -> 200!
            self._answer_appeal_in_chrome(
                dean_page,
                appeal_id=ap_4a["appeal_id"],
                outcome="covered",
                reason="Checked eligible impact snapshot (0 deliveries recorded)",
                checked_cards=eligible_card_id,
                expected_status=200,
            )
            # Answer 4b with outcome='covered' and checked_cards=[] -> 200!
            self._answer_appeal_in_chrome(
                dean_page,
                appeal_id=ap_4b["appeal_id"],
                outcome="covered",
                reason="Marked covered with empty checked_cards list",
                checked_cards="",
                expected_status=200,
            )
            # Answer 4c (with ZERO member fetches of GET /r/{token_4c}) -> 200!
            self._answer_appeal_in_chrome(
                dean_page,
                appeal_id=ap_4c["appeal_id"],
                outcome="correctly_not_covered",
                reason="Saved answer before any member return visit",
                checked_cards="",
                expected_status=200,
            )
        finally:
            dean_page.close()

        # Verify BOTH 4a and 4b returning member pages assert "our notice did reach you"
        # despite 0 rows in spine.delivery_projections!
        member_page = self.browser.new_isolated_page()
        try:
            for ap in (ap_4a, ap_4b):
                member_page.goto_html(f"{self.base_url}/r/{ap['receipt']}")
                txt = member_page.eval("return document.body.innerText;")
                self.assertIn("Answered: you were covered.", txt)
                self.assertIn(
                    "The person who checked found that our notice did reach you.",
                    txt,
                )
        finally:
            member_page.close()
        self._assert_ai_and_delivery_off()

        # (b) Saved Answer vs. Person Has Read It — on ap_4c (ZERO member fetches so far).
        aid_4c = ap_4c["appeal_id"]
        card_4c = ap_4c["card_id"]
        tok_4c = ap_4c["receipt"]

        self._run_beat_no_delivery(with_tsa=True)

        # Immediately after answer & fold (0 member reads): vanished from /appeals,
        # state='answered', appeal.answered sealed, clock will NOT escalate even past 240m.
        with self._signed_in_client("dean-rivera") as dean_c:
            open_ids = [x["appeal_id"] for x in dean_c.get("/api/console/appeals").json()["appeals"]]
            self.assertNotIn(aid_4c, open_ids)

        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            with admin.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.appeal_clocks "
                    "SET started_at = started_at - interval '241 minutes' "
                    "WHERE tenant_id = %s AND appeal_id = %s",
                    (T1, aid_4c),
                )
        self.assertEqual(
            spine_escalation.sweep_appeal_clocks(self.conn, tenant_id=T1),
            {"escalated": 0},
        )

        # Capture COMPLETE BEFORE-READ state for ap_4c.
        def _snapshot_4c_db() -> dict[str, Any]:
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
                    (T1, aid_4c),
                )
                ap_row = cur.fetchone()
                cur.execute(
                    "SELECT * FROM spine.appeal_clocks WHERE tenant_id = %s AND appeal_id = %s",
                    (T1, aid_4c),
                )
                clk_row = cur.fetchone()
                cur.execute(
                    "SELECT staging_seq, literal, folded, payload "
                    "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY staging_seq",
                    (T1, card_4c),
                )
                card_staging = cur.fetchall()
                cur.execute(
                    "SELECT seq, literal, actor_type, actor_ref, payload "
                    "FROM spine.events WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY seq",
                    (T1, card_4c),
                )
                card_events = cur.fetchall()
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND literal = 'access.member_view' "
                    "AND payload->>'scope' = 'receipt_door' "
                    "AND payload->'subjects'->'appeal' ? %s",
                    (T1, aid_4c),
                )
                member_view_count = cur.fetchone()[0]
            return {
                "appeal_row": ap_row,
                "clock_row": clk_row,
                "card_staging": card_staging,
                "card_events": card_events,
                "member_view_count": member_view_count,
            }

        with self._signed_in_client("dean-rivera") as dean_c:
            r_led_before = dean_c.get(f"/api/console/cards/{card_4c}/ledger")
            self.assertEqual(r_led_before.status_code, 200, r_led_before.text)
            ledger_entries_before = r_led_before.json()["entries"]
            r_exp_before = dean_c.get(f"/api/console/cards/{card_4c}/export")
            self.assertEqual(r_exp_before.status_code, 200, r_exp_before.text)
            export_events_before = r_exp_before.json()["events"]

        before_read_4c = _snapshot_4c_db()
        self.assertEqual(before_read_4c["member_view_count"], 0)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, answer_class, answered_by FROM spine.appeals "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (T1, aid_4c),
            )
            self.assertEqual(cur.fetchone(), ("answered", "correctly_not_covered", "dean-rivera"))
            cur.execute(
                "SELECT escalated_at FROM spine.appeal_clocks "
                "WHERE tenant_id = %s AND appeal_id = %s",
                (T1, aid_4c),
            )
            self.assertIsNone(cur.fetchone()[0])

        # Member returns and visibly reads GET /r/{tok_4c} in Chrome 159.
        reader_page = self.browser.new_isolated_page()
        try:
            reader_page.goto_html(f"{self.base_url}/r/{tok_4c}")
            read_text_4c = reader_page.eval("return document.body.innerText;")
            self.assertIn("Answered: you were correctly not covered.", read_text_4c)
            self.assertIn(spine_appeal.WHY_NOT["correctly_not_covered"], read_text_4c)
        finally:
            reader_page.close()

        # Compare AFTER-READ DB state BEFORE any console read (unfiltered exact equality!).
        after_read_4c = _snapshot_4c_db()
        self.assertEqual(after_read_4c["appeal_row"], before_read_4c["appeal_row"])
        self.assertEqual(after_read_4c["clock_row"], before_read_4c["clock_row"])
        self.assertEqual(after_read_4c["card_staging"], before_read_4c["card_staging"])
        self.assertEqual(after_read_4c["card_events"], before_read_4c["card_events"])

        with self._signed_in_client("dean-rivera") as dean_c:
            r_led_after = dean_c.get(f"/api/console/cards/{card_4c}/ledger")
            self.assertEqual(r_led_after.status_code, 200, r_led_after.text)
            ledger_entries_after = r_led_after.json()["entries"]
            r_exp_after = dean_c.get(f"/api/console/cards/{card_4c}/export")
            self.assertEqual(r_exp_after.status_code, 200, r_exp_after.text)
            export_events_after = r_exp_after.json()["events"]
        self.assertEqual(ledger_entries_after, ledger_entries_before)
        self.assertEqual(export_events_after, export_events_before)

        # Inspect the ONE thing GET /r/{receipt} actually staged: a card-free
        # (card_id IS NULL) fail-open, rate-capped E10.2 access.member_view audit
        # row with actor=system_job/receipt_door, seat=None, carrying ZERO state/outcome!
        self.assertEqual(after_read_4c["member_view_count"], 1)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT card_id, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view' "
                "AND payload->>'scope' = 'receipt_door' "
                "AND payload->'subjects'->'appeal' ? %s",
                (T1, aid_4c),
            )
            mv_card, mv_payload = cur.fetchone()
        self.assertIsNone(mv_card)
        self.assertEqual(mv_payload["scope"], "receipt_door")
        self.assertEqual(mv_payload["route"], "GET /r/{receipt}")
        self.assertIsNone(mv_payload["seat"])
        self.assertEqual(mv_payload["_actor"], {"type": "system_job", "ref": "receipt_door"})
        self.assertNotIn("outcome", mv_payload)
        self.assertNotIn("state", mv_payload)
        self.assertNotIn("read_at", mv_payload)

        # Even after folding that card-free access.member_view into spine.events,
        # GET /api/console/cards/{card_4c}/ledger STILL shows ZERO change for card_4c
        # (because access.member_view is card-free and read_ledger filters card_id == wanted),
        # and proving cap=10/hr: 10 additional GETs stop writing even access.member_view!
        with httpx.Client(base_url=self.base_url, timeout=15.0) as anon:
            for _ in range(spine_access.PUBLIC_DOOR_SEAL_CAP):
                r_cap = anon.get(f"/r/{tok_4c}")
                self.assertEqual(r_cap.status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view' "
                "AND payload->>'scope' = 'receipt_door' "
                "AND payload->'subjects'->'appeal' ? %s",
                (T1, aid_4c),
            )
            capped_count = cur.fetchone()[0]
        self.assertEqual(
            capped_count,
            spine_access.PUBLIC_DOOR_SEAL_CAP,
            "11th fetch within 1 hour stages 0 rows due to PUBLIC_DOOR_SEAL_CAP=10",
        )
        self._run_beat_no_delivery(with_tsa=True)
        with self._signed_in_client("dean-rivera") as dean_c:
            ledger_after_fold = dean_c.get(f"/api/console/cards/{card_4c}/ledger").json()["entries"]
        # Filter out access.export_generated from our own earlier GET /export calls.
        non_export_ledger_before = [
            e for e in ledger_entries_before if e["literal"] != "access.export_generated"
        ]
        non_export_ledger_after_fold = [
            e for e in ledger_after_fold if e["literal"] != "access.export_generated"
        ]
        self.assertEqual(non_export_ledger_after_fold, non_export_ledger_before)

        # Repeat read-blindness check on /ask/{token} after answered_after_proof.
        ask_4_token, ask_4_ref, ask_4_id = self._file_ask_via_chrome(
            "Read-blindness check on /ask: asking what the campus holds about my missed warning."
        )
        self.proofed_ask_ids.append(ask_4_id)

        sh_page = self.browser.new_isolated_page()
        try:
            sh_page.sign_in(self.base_url, "shield-officer")
            self._complete_rr_proofing_in_chrome(sh_page, ask_4_id, ask_4_ref)
            art_sel = f"article[aria-label='Request {ask_4_ref}']"
            ui_before_ask_read = sh_page.eval(
                f"return document.querySelector({json.dumps(art_sel)})?.innerText || '';"
            )
        finally:
            sh_page.close()

        # Snapshot record_requests row, her_state, API item, and access.door_answered count BEFORE member read.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, ask_4_id),
            )
            rr_row_before = cur.fetchone()
            cur.execute(
                "SELECT seal_salt FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, ask_4_id),
            )
            ask_4_seal_ref = spine_rr.seal_ref(bytes(cur.fetchone()[0]), T1, ask_4_id)
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.door_answered' "
                "AND payload->>'request_ref' = %s",
                (T1, ask_4_seal_ref),
            )
            door_cnt_before = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view' "
                "AND payload->>'scope' = 'ask_door' "
                "AND payload->'subjects'->'record_request' ? %s",
                (T1, ask_4_seal_ref),
            )
            ask_mv_before = cur.fetchone()[0]

        her_state_before = spine_rr.her_state(self.conn, tenant_id=T1, token=ask_4_token)
        self.assertEqual(her_state_before, (ask_4_ref, "answered_after_proof"))
        self.assertEqual(ask_mv_before, 0)

        with self._signed_in_client("shield-officer") as sh_c:
            rr_api_before = next(
                r for r in sh_c.get("/api/console/record-requests").json()["requests"]
                if r["request_id"] == ask_4_id
            )

        # Member returns and loads GET /ask/{ask_4_token} in Chrome 159.
        ask_reader = self.browser.new_isolated_page()
        try:
            ask_reader.goto_html(f"{self.base_url}/ask/{ask_4_token}")
            ask_read_text = ask_reader.eval("return document.body.innerText;")
            self.assertIn(ask_door.ASK_DRAFTS["A-2"], ask_read_text)
        finally:
            ask_reader.close()

        # Verify ZERO change to spine.record_requests, her_state, access.door_answered,
        # API item (non-age fields), and Chrome RecordRequests.tsx UI.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM spine.record_requests WHERE tenant_id = %s AND request_id = %s",
                (T1, ask_4_id),
            )
            rr_row_after = cur.fetchone()
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.door_answered' "
                "AND payload->>'request_ref' = %s",
                (T1, ask_4_seal_ref),
            )
            door_cnt_after = cur.fetchone()[0]
            cur.execute(
                "SELECT card_id, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view' "
                "AND payload->>'scope' = 'ask_door' "
                "AND payload->'subjects'->'record_request' ? %s",
                (T1, ask_4_seal_ref),
            )
            ask_mv_rows = cur.fetchall()

        self.assertEqual(rr_row_after, rr_row_before)
        self.assertEqual(
            spine_rr.her_state(self.conn, tenant_id=T1, token=ask_4_token),
            her_state_before,
        )
        self.assertEqual(door_cnt_after, door_cnt_before)
        self.assertEqual(len(ask_mv_rows), 1)
        self.assertIsNone(ask_mv_rows[0][0])
        self.assertEqual(ask_mv_rows[0][1]["scope"], "ask_door")
        self.assertIsNone(ask_mv_rows[0][1]["seat"])
        self.assertNotIn("answer_class", ask_mv_rows[0][1])

        with self._signed_in_client("shield-officer") as sh_c:
            rr_api_after = next(
                r for r in sh_c.get("/api/console/record-requests").json()["requests"]
                if r["request_id"] == ask_4_id
            )
        self.assertEqual(
            {k: v for k, v in rr_api_after.items() if k != "age_minutes"},
            {k: v for k, v in rr_api_before.items() if k != "age_minutes"},
        )

        sh_page_after = self.browser.new_isolated_page()
        try:
            sh_page_after.sign_in(self.base_url, "shield-officer")
            art_sel = f"article[aria-label='Request {ask_4_ref}']"
            sh_page_after.wait_for(
                f"document.querySelector({json.dumps(art_sel)}) !== null",
                desc=f"Request {ask_4_ref} reloaded in RecordRequests.tsx",
            )
            ui_after_ask_read = sh_page_after.eval(
                f"return document.querySelector({json.dumps(art_sel)})?.innerText || '';"
            )
            norm_before = re.sub(r"asked \d+ minutes ago", "asked <N> minutes ago", ui_before_ask_read)
            norm_after = re.sub(r"asked \d+ minutes ago", "asked <N> minutes ago", ui_after_ask_read)
            self.assertEqual(norm_after, norm_before)
        finally:
            sh_page_after.close()

        self._assert_ai_and_delivery_off()

    # ── TEST 5 ──────────────────────────────────────────────────────────────
    def test_5_privacy_role_boundaries_ai_delivery_off_and_control(self) -> None:
        # Fold & anchor all events produced in Tests 1..4 so TSA-verified export
        # covers every appeal.answered and card-less access.door_answered seal.
        self._run_beat_no_delivery(with_tsa=True)
        head_seq, head_hash = self._tenant_head()

        self.assertIsNotNone(self.eligible_card_id, "Test 4 must set eligible_card_id")
        self.assertIsNotNone(self.answered_appeal_card_id, "Test 4 must set answered_appeal_card_id")
        self.assertIsNotNone(self.passed_ask_id, "Test 3 must set passed_ask_id")
        target_card = self.eligible_card_id
        appeal_card = self.answered_appeal_card_id
        self.assertNotEqual(target_card, self.control_card_id)
        self.assertNotEqual(appeal_card, self.control_appeal_card_id)

        # Collect all fictional PII tokens that must NOT appear on ordinary console views.
        pii_tokens = sorted(set(self.seeded_pii_tokens) | set(self.appellant_emails))
        self.assertGreaterEqual(len(pii_tokens), 15)

        # (1) Ordinary console views (Appeals, Ledger, Holds) — authorized non-shield
        # seat dean-rivera, checking both API JSON and live Chrome DOM for 0 member PII.
        with self._signed_in_client("dean-rivera") as dean_c:
            r_ap = dean_c.get("/api/console/appeals")
            self.assertEqual(r_ap.status_code, 200, r_ap.text)
            r_led_inc = dean_c.get(f"/api/console/cards/{target_card}/ledger")
            self.assertEqual(r_led_inc.status_code, 200, r_led_inc.text)
            r_holds_inc = dean_c.get(f"/api/console/cards/{target_card}/holds")
            self.assertEqual(r_holds_inc.status_code, 200, r_holds_inc.text)
            r_led_ap = dean_c.get(f"/api/console/cards/{appeal_card}/ledger")
            self.assertEqual(r_led_ap.status_code, 200, r_led_ap.text)
            r_holds_ap = dean_c.get(f"/api/console/cards/{appeal_card}/holds")
            self.assertEqual(r_holds_ap.status_code, 200, r_holds_ap.text)

            api_blobs = {
                "GET /appeals": r_ap.text,
                "GET /cards/{incident}/ledger": r_led_inc.text,
                "GET /cards/{incident}/holds": r_holds_inc.text,
                "GET /cards/{appeal}/ledger": r_led_ap.text,
                "GET /cards/{appeal}/holds": r_holds_ap.text,
            }
            def _has_exact_key(obj: Any, wanted: str) -> bool:
                if isinstance(obj, dict):
                    return wanted in obj or any(_has_exact_key(v, wanted) for v in obj.values())
                if isinstance(obj, list):
                    return any(_has_exact_key(v, wanted) for v in obj)
                return False

            for label, blob in api_blobs.items():
                self.assertNotIn("@example.edu", blob, f"Email leaked in {label}")
                self.assertFalse(
                    _has_exact_key(json.loads(blob), "member_ref"),
                    f"member_ref key leaked in {label}",
                )
                for tok in pii_tokens:
                    self.assertNotIn(tok, blob, f"PII token {tok!r} leaked in {label}")

        dean_page = self.browser.new_isolated_page()
        try:
            dean_page.sign_in(self.base_url, "dean-rivera", card_id=target_card)
            dean_page.wait_for(
                "document.querySelector(\"section.holds[aria-label='Open appeals']\") !== null "
                "&& document.querySelector(\"section.holds[aria-label='What holds this card open']\") !== null "
                "&& document.querySelector('section.ledgrid') !== null",
                desc="Appeals, Holds, and Ledger mounted in Chrome for dean-rivera",
            )
            dom_blobs = dean_page.eval(
                """
                return {
                  appeals: document.querySelector("section.holds[aria-label='Open appeals']")?.innerText || '',
                  holds: document.querySelector("section.holds[aria-label='What holds this card open']")?.innerText || '',
                  ledger: document.querySelector('section.ledgrid')?.innerText || '',
                };
                """
            )
            self.assertGreater(len(dom_blobs["appeals"]), 0)
            self.assertGreater(len(dom_blobs["holds"]), 0)
            self.assertGreater(len(dom_blobs["ledger"]), 0)
            for panel, text in dom_blobs.items():
                self.assertNotIn("@example.edu", text, f"Email leaked in Chrome {panel}")
                self.assertNotIn("member_ref", text, f"member_ref leaked in Chrome {panel}")
                for tok in pii_tokens:
                    self.assertNotIn(tok, text, f"PII token {tok!r} leaked in Chrome {panel}")
        finally:
            dean_page.close()

        # (2) RecordRequests (shield-officer & shield-backup) seal_ref HMAC hiding
        # on card-less access.door_answered in TSA-verified GET /export.
        with self._signed_in_client("shield-officer") as sh_off, \
                self._signed_in_client("shield-backup") as sh_bak:
            r_off = sh_off.get("/api/console/record-requests")
            r_bak = sh_bak.get("/api/console/record-requests")
            self.assertEqual(r_off.status_code, 200, r_off.text)
            self.assertEqual(r_bak.status_code, 200, r_bak.text)
            rr_items_off = {x["request_id"]: x for x in r_off.json()["requests"]}
            rr_items_bak = {x["request_id"]: x for x in r_bak.json()["requests"]}

        self.assertEqual(set(rr_items_off.keys()), set(rr_items_bak.keys()))
        all_tracked_ask_ids = list(self.proofed_ask_ids) + (
            [self.passed_ask_id] if self.passed_ask_id else []
        )
        self.assertGreaterEqual(len(all_tracked_ask_ids), 2)

        with self._signed_in_client("dean-rivera") as dean_c:
            r_exp = dean_c.get(f"/api/console/cards/{target_card}/export")
            self.assertEqual(r_exp.status_code, 200, r_exp.text)
            bundle = r_exp.json()

        with tempfile.TemporaryDirectory(prefix="o11-t5-verify-") as td:
            bpath = Path(td) / "export-t5.json"
            bpath.write_text(json.dumps(bundle), encoding="utf-8")
            proc = self._run_published_verifier(bpath, head=f"{head_seq}:{head_hash}")
        self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        self.assertTrue(proc.stdout.startswith("GREEN:"), proc.stdout)

        door_events = [
            ev for ev in bundle["events"] if ev["literal"] == "access.door_answered"
        ]
        self.assertGreaterEqual(len(door_events), 4)
        door_refs_in_export = {ev["payload"]["request_ref"] for ev in door_events}
        door_json_blob = json.dumps(door_events)
        full_export_blob = json.dumps(bundle)

        for ev in door_events:
            self.assertIsNone(ev["card_id"], "access.door_answered must remain card-less")
            self.assertRegex(ev["payload"]["request_ref"], r"^hmac-sha256-v1:[0-9a-f]{64}$")
            self.assertNotIn("request_id", ev["payload"])
            self.assertNotIn("reference", ev["payload"])
            self.assertNotIn("pass_reason", ev["payload"])
            self.assertNotIn("reason", ev["payload"])
            self.assertNotIn("words", ev["payload"])
            self.assertNotIn("seal_salt", ev["payload"])

        self.assertNotIn("cannot_answer_in_time", door_json_blob)
        self.assertNotIn("cannot_answer_in_time", full_export_blob)

        with self.conn.cursor() as cur:
            for req_id in all_tracked_ask_ids:
                item = rr_items_off[req_id]
                cur.execute(
                    "SELECT seal_salt, words FROM spine.record_requests "
                    "WHERE tenant_id = %s AND request_id = %s",
                    (T1, req_id),
                )
                salt, words = cur.fetchone()
                computed_ref = spine_rr.seal_ref(bytes(salt), T1, req_id)
                self.assertEqual(item["seal_ref"], computed_ref)
                self.assertIn(computed_ref, door_refs_in_export)
                # Raw request_id, seal_salt hex, and asker words never appear in export.
                self.assertNotIn(req_id, full_export_blob)
                self.assertNotIn(bytes(salt).hex(), full_export_blob)
                self.assertNotIn(words, full_export_blob)

        # (3) AI calls & delivery strictly OFF across all 5 tests.
        self._assert_ai_and_delivery_off()

        # (4) Untouched separate control card & untouched separate control appeal
        # remain byte-identical before and after all 5 tests.
        self.assertEqual(self._snapshot_control_card_state(), self.control_baseline)
        self.assertEqual(self._snapshot_control_appeal_state(), self.control_appeal_baseline)


if __name__ == "__main__":
    unittest.main()
