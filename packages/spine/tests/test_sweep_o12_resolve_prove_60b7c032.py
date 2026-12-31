"""Independent UX baseline evidence for O12 (resolve and prove) on main@60b7c032.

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
fictional phones strictly within `+12015550171`..`+12015550179`).
"""
from __future__ import annotations

import base64
import contextlib
import copy
import json
import os
import pathlib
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
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import httpx
import psycopg
import uvicorn

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine import escalation as spine_escalation  # noqa: E402
from packages.spine import worker as spine_worker  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api.console_api import _FLAT_MISS  # noqa: E402
from packages.spine.assign.store import assign_card  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.reassess import reassess_notice  # noqa: E402
from packages.spine.route.apply import commit_action  # noqa: E402
from packages.spine.store import anchor  # noqa: E402
from packages.spine.tests import db_util, local_tsa  # noqa: E402
from packages.spine.understand.pipeline import (  # noqa: E402
    _seal_pipeline,
    enter_understanding,
)

T1 = db_util.TENANT
T_UNANCHORED = "00000000-0000-4000-8000-000000000012"
OTHER_TENANT = "00000000-0000-4000-8000-000000000099"
PW = "meridian-sandbox"
GRAPH_RELEASE = "meridian-ridge-graph/v0"
ONTOLOGY_RELEASE = "synthetic-campus-ontology/v0"
APP_ROLE_PW = "o12-resolve-prove-app-pass"
SESSION_SECRET = "o12-resolve-prove-session-secret-60b7c032"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SHARED_NODE_MODULES = Path("/tmp/ux-review-ws/repo/web/node_modules")
VERIFIER_SCRIPT = REPO / "verifier" / "verify_libration_export.py"
OPENSSL_3_BIN = "/opt/homebrew/opt/openssl@3/bin/openssl"
HOST_OPENSSL_4_BIN = "/opt/homebrew/bin/openssl"
SYSTEM_LIBRESSL_BIN = "/usr/bin/openssl"

# Dialable fictional numbers strictly within +12015550171..+12015550179 only.
PHONE_RING = (
    "+12015550171",
    "+12015550172",
    "+12015550173",
    "+12015550174",
    "+12015550175",
    "+12015550176",
    "+12015550177",
    "+12015550178",
    "+12015550179",
)

CORE_RLS_TABLES = (
    "cards",
    "notices",
    "audiences",
    "approvals",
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
)

AFFECTED_SAMPLE_LEAF = "utility.electric_power"
CALM_HOLDS_BANNER = (
    "Nothing holds this card open — no emergency hold, no obligation "
    "outstanding, no notice in flight, no clock waiting."
)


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
        self._profile_dir = tempfile.mkdtemp(prefix="o12-resolve-prove-chrome-")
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
            target=self._read_loop, name="o12-chrome-cdp-reader", daemon=True
        )
        self._reader_thread.start()
        self._stderr_thread = threading.Thread(
            target=self._drain_stderr, name="o12-chrome-stderr", daemon=True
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
            except ProcessLookupError:
                pass
            except OSError:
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

    def goto(self, url: str) -> None:
        self.bring_to_front()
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
              caseroom: document.querySelector('section.caseroom')?.innerText || '',
              holds: document.querySelector("section.holds[aria-label='What holds this card open']")?.innerText || '',
              cna: document.querySelector("section.holds[aria-label='Card and notice actions']")?.innerText || '',
              cwa: document.querySelector("section.holds[aria-label='Card work actions']")?.innerText || '',
              ledger: document.querySelector('section.ledgrid')?.innerText || '',
              storm: document.querySelector('section.storm')?.innerText || '',
            };
            """
        )
        raise AssertionError(
            f"Timed out after {timeout}s waiting for {desc} "
            f"(expr={js_expr!r}, last={last_val!r}).\n"
            f"CaseRoom:\n{diag['caseroom'][:500]}\n"
            f"Holds:\n{diag['holds'][:500]}\n"
            f"CardNoticeActions:\n{diag['cna'][:400]}\n"
            f"CardWorkActions:\n{diag['cwa'][:400]}\n"
            f"Ledger:\n{diag['ledger'][:400]}\n"
            f"Storm:\n{diag['storm'][:300]}"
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
        self.goto(url)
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
    tmp_root = Path(tempfile.mkdtemp(prefix="o12-resolve-prove-spa-"))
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


class SweepO12ResolveProveTest(unittest.TestCase):
    """Independent baseline evidence for O12 (resolve and prove) on main@60b7c032."""

    completed_card_1: str | None = None
    completed_notice_1: str | None = None
    completed_details_1: dict[str, str] | None = None

    @classmethod
    def setUpClass(cls) -> None:
        worker_num = int(os.environ.get("SPINE_TEST_WORKER", "0"))
        if worker_num <= 0:
            raise RuntimeError(
                "SPINE_TEST_WORKER must be > 0 (e.g. SPINE_TEST_WORKER=5885) "
                "so this test runs on an isolated PG18 container."
            )
        cls.worker_num = worker_num
        cls._prev_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        cls._spa_tmp: Path | None = None
        cls._tsa_dir: str | None = None
        cls._wrong_tsa_dir: str | None = None
        cls._server: uvicorn.Server | None = None
        cls._server_thread: threading.Thread | None = None
        cls._sock: socket.socket | None = None
        cls.browser: _ChromePipeBrowser | None = None
        cls.conn = None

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

                    # Seed a second isolated synthetic tenant (T_UNANCHORED) with
                    # zero TSA checkpoints so Test 2(c) reproduces the pre-anchor
                    # flat 404 export regime independently of test execution order.
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_UNANCHORED,))
                    cur.execute(
                        "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic, timezone) "
                        "VALUES (%s, 'cedar-creek-unanchored', 'Cedar Creek Unanchored (synthetic)', "
                        "        true, 'America/New_York')",
                        (T_UNANCHORED,),
                    )
                    cur.execute(
                        "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                        "VALUES (%s, 'dean-rivera', 'Dean Rivera', crypt(%s, gen_salt('bf')))",
                        (T_UNANCHORED, PW),
                    )
                    cur.execute(
                        "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, granted_by) "
                        "VALUES (%s, 'dean-rivera', 'approver', NULL, 'o12-fixture')",
                        (T_UNANCHORED,),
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

            # Local synthetic RFC-3161 TSA (trusted) + second distinct CA (untrusted).
            cls._tsa_dir = tempfile.mkdtemp(prefix="o12-resolve-prove-tsa-")
            local_tsa._generate_local_tsa(cls._tsa_dir, name="Meridian O12 TSA")
            cls.tsa_signer = anchor.local_tsa_signer(cls._tsa_dir)
            cls.ca_path = Path(cls._tsa_dir) / "ca.crt"
            cls.trusted_ca_pem = cls.ca_path.read_bytes()

            cls._wrong_tsa_dir = tempfile.mkdtemp(prefix="o12-resolve-prove-wrong-tsa-")
            local_tsa._generate_local_tsa(cls._wrong_tsa_dir, name="Untrusted External TSA")
            cls.wrong_ca_path = Path(cls._wrong_tsa_dir) / "ca.crt"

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
                name="o12-resolve-prove-uvicorn",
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

            # Seed fictional campus spaces and residents for O12 tests + control card.
            cls._seed_graph_and_people()

            # Create untouched control card (folded with sign=None so T1 starts
            # with 0 anchored checkpoints for Test 1's pre-anchor 404 observation).
            cls._seed_control_card()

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
        if getattr(cls, "_wrong_tsa_dir", None) is not None:
            shutil.rmtree(cls._wrong_tsa_dir, ignore_errors=True)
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
        return PHONE_RING[idx % len(PHONE_RING)]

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
        prov = json.dumps({"source_document": "meridian-o12-resolve-prove-fixture.pdf", "page": 1})
        cls.seeded_pii_tokens: list[str] = list(PHONE_RING)
        with cls.conn.cursor() as cur:
            spaces = (
                ("space-o12-control", "Aspen O12 Control Closet", 8),
                ("space-o12-t1", "Aspen North Breaker Wing", 0),
                ("space-o12-t2a", "Aspen East Subpanel Room", 2),
                ("space-o12-t2b", "Aspen South Relay Bay", 4),
                ("space-o12-t2d", "Aspen West Escalation Study", 6),
                ("space-o12-t4c", "Aspen Tail Truncation Lab", 1),
                ("space-o12-t4e", "Aspen Reratify Studio", 3),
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
            # Record one specific membership_id on space-o12-t2b so Test 2(b) can
            # lawfully shrink its audience before calling reassess_notice.
            cur.execute(
                "SELECT membership_id::text FROM spine.memberships "
                "WHERE tenant_id = %s AND member_ref = 'm-space-o12-t2b-2'",
                (T1,),
            )
            cls.t2b_shrink_membership_id = cur.fetchone()[0]

    @classmethod
    def _seed_control_card(cls) -> None:
        with httpx.Client(base_url=cls.base_url, timeout=15.0) as client:
            r = client.post(
                "/api/reports",
                json={
                    "content_text": "Aspen O12 Control Closet indicator lamp flickering gently.",
                    "reporter_ref": "ctrl.o12.reporter@example.edu",
                },
            )
            if r.status_code != 200:
                raise AssertionError(f"Control report failed: {r.status_code} {r.text}")
            cls.control_card_id = r.json()["card_id"]

        enter_understanding(cls.conn, tenant_id=T1, card_id=cls.control_card_id)
        _seal_pipeline(
            cls.conn,
            T1,
            cls.control_card_id,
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
                (T1, cls.control_card_id),
            )
            cur.execute(
                "UPDATE spine.cards SET base = 'active', resolve = 'owner_assigned', "
                "protect = 'impact_assessing' "
                "WHERE tenant_id = %s AND card_id = %s AND base = 'triaged'",
                (T1, cls.control_card_id),
            )
        drafted = assess_and_draft(
            cls.conn,
            tenant_id=T1,
            card_id=cls.control_card_id,
            entities=["space-o12-control"],
            owner_ref="seat-mech-utilities",
            now=cls.now,
            urgency="routine",
        )
        cls.control_notice_id = drafted["notice_id"]
        # Fold twice with sign=None (beat 1 drafts OwnStore work order after chain;
        # beat 2 folds workorder.* into spine.events) so control card settles cleanly
        # while T1 still starts at 0 TSA checkpoints for Test 1's pre-anchor 404 check.
        cls._run_beat_no_delivery(with_tsa=False, with_window=False)
        cls._run_beat_no_delivery(with_tsa=False, with_window=False)
        cls.control_baseline = cls._snapshot_control_state()

    @classmethod
    def _snapshot_control_state(cls) -> dict[str, Any]:
        with cls.conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve, protect, overlay, stale_pending "
                "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, cls.control_card_id),
            )
            card_row = cur.fetchone()
            cur.execute(
                "SELECT notice_id::text, state, owner_ref, urgency, instruction, "
                "       approval_id::text, template_release, template_id, template_slots "
                "FROM spine.notices WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at, notice_id",
                (T1, cls.control_card_id),
            )
            notices = cur.fetchall()
            cur.execute(
                "SELECT audience_idx, status, discharge_reason, discharged_by "
                "FROM spine.audiences WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY audience_idx",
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
                "SELECT count(*) FROM spine.approvals WHERE tenant_id = %s AND card_id = %s",
                (T1, cls.control_card_id),
            )
            approvals = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, cls.control_card_id),
            )
            tasks = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.delivery_projections dp "
                "JOIN spine.notices n ON n.tenant_id = dp.tenant_id AND n.notice_id = dp.notice_id "
                "WHERE dp.tenant_id = %s AND n.card_id = %s",
                (T1, cls.control_card_id),
            )
            deliveries = cur.fetchone()[0]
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
            "approvals": approvals,
            "tasks": tasks,
            "deliveries": deliveries,
            "events": events,
            "staging": staging,
        }

    @classmethod
    def _run_beat_no_delivery(
        cls,
        *,
        with_tsa: bool = True,
        with_window: bool = True,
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

    def _card_state(self, card_id: str, *, tenant_id: str = T1) -> tuple[str, str, str, str, bool]:
        with psycopg.connect(self.app_dsn, autocommit=True) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
                cur.execute(
                    "SELECT base, resolve, protect, overlay, stale_pending "
                    "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                    (tenant_id, card_id),
                )
                row = cur.fetchone()
                self.assertIsNotNone(row, f"Card {card_id} not found in tenant {tenant_id}")
                return tuple(row)

    def _tenant_head(self, tenant_id: str = T1) -> tuple[int, str]:
        with psycopg.connect(self.app_dsn, autocommit=True) as c:
            with c.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
                cur.execute(
                    "SELECT seq, encode(row_hash, 'hex') FROM spine.events "
                    "WHERE tenant_id = %s ORDER BY seq DESC LIMIT 1",
                    (tenant_id,),
                )
                row = cur.fetchone()
                self.assertIsNotNone(row, f"No folded events for tenant {tenant_id}")
                return int(row[0]), str(row[1])

    def _run_published_verifier(
        self,
        bundle_path: Path,
        *,
        ca_path: Path,
        openssl_bin: str | None = OPENSSL_3_BIN,
        head: str | None = None,
    ) -> subprocess.CompletedProcess[str]:
        cmd = [sys.executable, str(VERIFIER_SCRIPT), str(bundle_path), "--ca", str(ca_path)]
        if openssl_bin is not None:
            cmd.extend(["--openssl", openssl_bin])
        if head is not None:
            cmd.extend(["--head", head])
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60)

    @contextlib.contextmanager
    def _api_client(self, handle: str | None = None):
        with httpx.Client(base_url=self.base_url, timeout=15.0) as client:
            if handle is not None:
                r = client.post(
                    "/api/console/session/login",
                    json={"handle": handle, "password": PW},
                )
                self.assertEqual(r.status_code, 200, f"Login failed for {handle}: {r.text}")
            yield client

    def _walk_card_to_work_done_and_guiding(
        self,
        *,
        entity_ref: str,
        report_text: str,
        reporter_email: str,
        leaf: str = AFFECTED_SAMPLE_LEAF,
        urgency: str = "urgent",
        with_tsa: bool = False,
        approve_notice: bool = False,
    ) -> dict[str, str]:
        """Submit report -> degraded triage -> ratify -> route+draft+workorder ->
        assign -> ack -> close work order done (and optionally approve notice),
        all with AI & delivery strictly OFF."""
        with self._api_client() as anon:
            r = anon.post(
                "/api/reports",
                json={"content_text": report_text, "reporter_ref": reporter_email},
            )
            self.assertEqual(r.status_code, 200, r.text)
            card_id = r.json()["card_id"]

        enter_understanding(self.conn, tenant_id=T1, card_id=card_id)
        _seal_pipeline(
            self.conn,
            T1,
            card_id,
            "understand.pipeline_degraded",
            ["u1"],
            ["breaker_open"],
            gated=False,
            route="triage_review",
        )

        with self._api_client("dean-rivera") as dean:
            r_rat = dean.post(
                f"/api/console/cards/{card_id}/ratify",
                json={
                    "issue_class": leaf,
                    "entity_ref": entity_ref,
                    "urgency": urgency,
                    "safety_adjacent": False,
                    "reason": f"Ratified {leaf} on {entity_ref} from operator desk.",
                },
            )
            self.assertEqual(r_rat.status_code, 200, r_rat.text)

            # Beat routes ratified card -> active/guiding, drafts notice + work order.
            self._run_beat_no_delivery(with_tsa=with_tsa, with_window=True)

            r_notices = dean.get(f"/api/console/cards/{card_id}/notices")
            self.assertEqual(r_notices.status_code, 200, r_notices.text)
            notices = r_notices.json()["notices"]
            self.assertEqual(len(notices), 1, notices)
            notice_id = notices[0]["notice_id"]
            rendering_hash = notices[0]["rendering_hash"]
            self.assertIsNotNone(rendering_hash)

            # Assign -> acknowledge -> close linked OwnStore work order as 'done'.
            r_asg = dean.post(
                f"/api/console/cards/{card_id}/assign",
                json={"assignee_ref": "dean-rivera", "ack_minutes": 30},
            )
            self.assertEqual(r_asg.status_code, 200, r_asg.text)
            asg_id = r_asg.json()["assignment_id"]

            r_ack = dean.post(f"/api/console/assignments/{asg_id}/acknowledge", json={})
            self.assertEqual(r_ack.status_code, 200, r_ack.text)

            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT wo_id::text FROM spine.work_orders "
                    "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at DESC LIMIT 1",
                    (T1, card_id),
                )
                wo_row = cur.fetchone()
                self.assertIsNotNone(wo_row, f"No work order drafted for {card_id}")
                wo_id = wo_row[0]

            r_wo = dean.post(
                f"/api/console/work-orders/{wo_id}/close",
                json={"cause": "done", "note": "Circuit feeder restored and load-tested."},
            )
            self.assertEqual(r_wo.status_code, 200, r_wo.text)

            if approve_notice:
                r_app = dean.post(
                    f"/api/console/notices/{notice_id}/approve",
                    json={
                        "reason": "Confirmed power outage scope in Aspen wing.",
                        "rendering_hash": rendering_hash,
                    },
                )
                self.assertEqual(r_app.status_code, 200, r_app.text)

        self.assertEqual(self._card_state(card_id)[:3], ("active", "work_done", "guiding"))
        return {"card_id": card_id, "notice_id": notice_id, "wo_id": wo_id}

    def _ensure_completed_card_1(self) -> tuple[str, str, dict[str, str]]:
        """Return Test 1's completed resolved card (creating one if Test 3/4/5
        is run standalone without Test 1)."""
        if self.__class__.completed_card_1 is not None:
            assert self.__class__.completed_notice_1 is not None
            assert self.__class__.completed_details_1 is not None
            return (
                self.__class__.completed_card_1,
                self.__class__.completed_notice_1,
                self.__class__.completed_details_1,
            )
        tag = uuid.uuid4().hex[:8]
        info = self._walk_card_to_work_done_and_guiding(
            entity_ref="space-o12-t1",
            report_text=f"Aspen North Breaker Wing feeder outage {tag} affecting study outlets.",
            reporter_email=f"rep.o12.t1.{tag}@example.edu",
            with_tsa=False,
            approve_notice=True,
        )
        card_id = info["card_id"]
        notice_id = info["notice_id"]
        details = {
            "withdraw_reason": "Breaker restored before dispatch window; recalling notice.",
            "discharge_reason": "Power restored in 4 minutes prior to any dispatch; no notice owed.",
            "reason_code": "affected_people_unreachable",
            "evidence": "Panel B voltage verified at 120.2V under load with meter log.",
            "override_reason": "Overnight maintenance window; residents off-site and unreachable.",
        }
        with self._api_client("dean-rivera") as dean:
            self.assertEqual(
                dean.post(
                    f"/api/console/notices/{notice_id}/withdraw",
                    json={"reason": details["withdraw_reason"]},
                ).status_code,
                200,
            )
            self.assertEqual(
                dean.post(
                    f"/api/console/cards/{card_id}/audiences/0/discharge",
                    json={"reason": details["discharge_reason"]},
                ).status_code,
                200,
            )
            self.assertEqual(
                dean.post(
                    f"/api/console/cards/{card_id}/attest-verification",
                    json={
                        "reason_code": details["reason_code"],
                        "evidence": details["evidence"],
                        "override_reason": details["override_reason"],
                    },
                ).status_code,
                200,
            )
        self._run_beat_no_delivery(with_tsa=True, with_window=True)
        self.assertEqual(self._card_state(card_id)[:3], ("resolved", "verified_resolved", "protect_complete"))
        self.__class__.completed_card_1 = card_id
        self.__class__.completed_notice_1 = notice_id
        self.__class__.completed_details_1 = details
        return card_id, notice_id, details

    # ── TEST 1 ──────────────────────────────────────────────────────────────

    def test_1_operator_refusal_next_control_completion_and_published_export(self) -> None:
        """Follow ONE authorized operator (dean-rivera) from unfinished
        protection (audience 0 unserved + approved pre-dispatch notice in
        flight) AND unfinished verification (affected_sample leaf at work_done)
        through both refusals, actual next controls, lawful completion,
        off-desk terminalization + TSA anchoring, and published standalone
        verifier GREEN."""
        info = self._walk_card_to_work_done_and_guiding(
            entity_ref="space-o12-t1",
            report_text="Aspen North Breaker Wing feeder trip darkening north desks.",
            reporter_email="rep.o12.t1@example.edu",
            leaf=AFFECTED_SAMPLE_LEAF,
            with_tsa=False,
            approve_notice=True,
        )
        card_id = info["card_id"]
        notice_id = info["notice_id"]

        details = {
            "withdraw_reason": "Breaker restored before dispatch left the wire; recalling approved notice.",
            "discharge_reason": "Outage lasted 4 minutes before dispatch; nobody needed an outage notice.",
            "reason_code": "affected_people_unreachable",
            "evidence": "Load-tested Panel B at 120.2V across all 6 receptacles with facilities meter.",
            "override_reason": "Overnight recess; Aspen North wing residents away from campus and unreachable.",
        }

        # Refusal 1 (API): discharging audience 0 while approved notice is in flight -> 409.
        with self._api_client("dean-rivera") as dean:
            r_dis_409 = dean.post(
                f"/api/console/cards/{card_id}/audiences/0/discharge",
                json={"reason": "Attempted discharge while approved notice stands."},
            )
            self.assertEqual(r_dis_409.status_code, 409, r_dis_409.text)
            self.assertIn("in flight (approved)", r_dis_409.json()["detail"])

        page = self.browser.new_isolated_page()
        try:
            page.sign_in(self.base_url, "dean-rivera", card_id=card_id)
            page.wait_for(
                "document.querySelector(\"section.holds[aria-label='What holds this card open']\") !== null "
                "&& document.querySelector('section.caseroom') !== null "
                "&& document.querySelector(\"section.holds[aria-label='Card and notice actions'] details\") !== null "
                "&& document.querySelector(\"section.holds[aria-label='Card work actions']\") !== null",
                desc="all card surfaces loaded for Test 1",
            )

            # UI next-control mismatch check in Holds, CaseRoom, and CardNoticeActions.
            ui_refusal1 = page.eval(
                """
                const holds = document.querySelector("section.holds[aria-label='What holds this card open']");
                const caseroom = document.querySelector("section.caseroom");
                const cnaDetails = document.querySelector("section.holds[aria-label='Card and notice actions'] details");
                return {
                  holdsText: holds?.innerText || '',
                  holdsHasDischargeBtn: (holds?.innerText || '').includes('Hold to discharge the obligation'),
                  holdsHasNoticeBtn: Array.from(holds?.querySelectorAll('button') || []).map(b => b.innerText),
                  caseroomText: caseroom?.innerText || '',
                  caseroomButtons: Array.from(caseroom?.querySelectorAll('button') || []).map(b => b.innerText),
                  cnaInitiallyOpen: Boolean(cnaDetails && cnaDetails.open),
                };
                """
            )
            self.assertFalse(ui_refusal1["holdsHasDischargeBtn"])
            self.assertEqual(ui_refusal1["holdsHasNoticeBtn"], [])
            self.assertIn("end the notice below, and this row ends with it", ui_refusal1["holdsText"])
            self.assertIn(
                "this one is not ended here — an approved notice is recalled in the case-room",
                ui_refusal1["holdsText"],
            )
            # CaseRoom has ZERO recall/withdraw control for an approved notice!
            self.assertEqual(ui_refusal1["caseroomButtons"], [])
            self.assertNotIn("withdraw", ui_refusal1["caseroomText"].lower())
            # CardNoticeActions is collapsed by default (`collapsed` prop in ConsoleShell.tsx:1957).
            self.assertFalse(ui_refusal1["cnaInitiallyOpen"])

            # Actual Next Control 1: expand CardNoticeActions and withdraw approved notice.
            page.click("section.holds[aria-label='Card and notice actions'] summary")
            page.wait_for(
                f"document.querySelector('#cna-withdraw-reason-{notice_id}') !== null",
                desc="CardNoticeActions withdraw form mounted",
            )
            self.browser.clear_events(page.session_id)
            page.set_input(f"#cna-withdraw-reason-{notice_id}", details["withdraw_reason"])
            page.hold_button(f"#cna-withdraw-act-{notice_id}")
            resp_wd = page.wait_for_network_response(f"/api/console/notices/{notice_id}/withdraw")
            self.assertEqual(resp_wd["status"], 200, resp_wd)

            # Verify Holds clears in_flight, yet audience 0 STILL stays unserved
            # (refuting AudienceRow's earlier "end the notice below, and this row ends with it")
            # and NOW mounts "Hold to discharge the obligation".
            page.wait_for(
                f"document.querySelector('#hold-aud-{card_id}-0') !== null",
                desc="Holds mounts discharge input after notice withdrawal",
            )
            holds_after_wd = page.eval(
                """
                const holds = document.querySelector("section.holds[aria-label='What holds this card open']");
                return holds?.innerText || '';
                """
            )
            self.assertIn("obligation · a notice is still owed", holds_after_wd.lower())
            self.assertIn("status unserved", holds_after_wd)
            self.assertIn("Hold to discharge the obligation", holds_after_wd)
            self.assertNotIn("notice · still in flight", holds_after_wd.lower())
            self.assertEqual(self._card_state(card_id)[:3], ("active", "work_done", "guiding"))

            # Actual Next Control 2: execute real audience 0 discharge in Chrome Holds.
            self.browser.clear_events(page.session_id)
            page.set_input(f"#hold-aud-{card_id}-0", details["discharge_reason"])
            page.hold_button(f"#hold-act-aud-{card_id}-0")
            resp_dis = page.wait_for_network_response(
                f"/api/console/cards/{card_id}/audiences/0/discharge"
            )
            self.assertEqual(resp_dis["status"], 200, resp_dis)

            page.wait_for(
                "((document.querySelector(\"section.holds[aria-label='What holds this card open']\")?.innerText) || '').includes('Nothing holds this card open')",
                desc="Holds transitions to calm banner after discharge",
            )
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT status, discharge_reason, discharged_by FROM spine.audiences "
                    "WHERE tenant_id = %s AND card_id = %s AND audience_idx = 0",
                    (T1, card_id),
                )
                aud_status, aud_reason, aud_by = cur.fetchone()
            self.assertEqual(aud_status, "discharged")
            self.assertEqual(aud_reason, details["discharge_reason"])
            self.assertEqual(aud_by, "dean-rivera")
            self.assertEqual(self._card_state(card_id)[:3], ("active", "work_done", "protect_complete"))

            # Refusal 2 (Verification weakening): CardWorkActions AttestVerificationAct
            # omits current resolve (`work_done`), mapped default_class (`affected_sample`),
            # leaf (`utility.electric_power`), and whether weakening override is required.
            cwa_before = page.eval(
                """
                const cwa = document.querySelector("section.holds[aria-label='Card work actions']");
                const attestBox = cwa?.querySelector("select[id$='-cwa-attest-code']")?.closest('.esc');
                const attestText = attestBox?.innerText || '';
                const cwaText = cwa?.innerText || '';
                return {
                  attestText,
                  hasWorkDone: cwaText.includes('work_done'),
                  hasAffectedSample: cwaText.includes('affected_sample'),
                  attestHasLeaf: attestText.includes('utility.electric_power'),
                  overrideLabel: attestBox?.querySelector("label[id$='-cwa-attest-override-label']")?.innerText || '',
                };
                """
            )
            self.assertFalse(cwa_before["hasWorkDone"])
            self.assertFalse(cwa_before["hasAffectedSample"])
            self.assertFalse(cwa_before["attestHasLeaf"])
            self.assertIn("optional; required only when weakening", cwa_before["overrideLabel"])

            # Submit AttestVerificationAct WITHOUT override_reason -> 409 refusal.
            self.browser.clear_events(page.session_id)
            page.set_select(
                "section.holds[aria-label='Card work actions'] select[id$='-cwa-attest-code']",
                details["reason_code"],
            )
            page.set_input(
                "section.holds[aria-label='Card work actions'] input[id$='-cwa-attest-evidence']",
                details["evidence"],
            )
            page.hold_button(
                "section.holds[aria-label='Card work actions'] button[id$='-cwa-attest-act']"
            )
            resp_att_409 = page.wait_for_network_response(
                f"/api/console/cards/{card_id}/attest-verification"
            )
            self.assertEqual(resp_att_409["status"], 409, resp_att_409)
            page.wait_for(
                "Boolean(document.querySelector(\"section.holds[aria-label='Card work actions'] p.refused\"))",
                desc="CardWorkActions renders 409 weakening refusal",
            )
            refusal2_text = page.eval(
                "return document.querySelector(\"section.holds[aria-label='Card work actions'] p.refused\")?.innerText || '';"
            )
            self.assertIn(AFFECTED_SAMPLE_LEAF, refusal2_text)
            self.assertIn("affected_sample", refusal2_text)
            self.assertIn("WEAKENING", refusal2_text)
            self.assertEqual(self._card_state(card_id)[:3], ("active", "work_done", "protect_complete"))

            # Actual Next Control 3: fill override_reason and submit in Chrome -> 200.
            self.browser.clear_events(page.session_id)
            page.set_input(
                "section.holds[aria-label='Card work actions'] input[id$='-cwa-attest-override']",
                details["override_reason"],
            )
            page.hold_button(
                "section.holds[aria-label='Card work actions'] button[id$='-cwa-attest-act']"
            )
            resp_att_200 = page.wait_for_network_response(
                f"/api/console/cards/{card_id}/attest-verification"
            )
            self.assertEqual(resp_att_200["status"], 200, resp_att_200)
            page.wait_for(
                f"((document.querySelector(\"section.holds[aria-label='Card work actions'] p[role='status']\")?.innerText) || '').includes('Verification attested for card {card_id}')",
                desc="CardWorkActions attestation confirmation status",
            )
            self.assertEqual(
                self._card_state(card_id)[:3],
                ("active", "verified_resolved", "protect_complete"),
            )

            # Step Requiring Leaving the Desk: at (active, verified_resolved, protect_complete),
            # Holds displays calm green banner, ZERO close/seal/anchor control exists on /console,
            # base stays 'active', and GET /export returns flat 404 (_FLAT_MISS) before anchoring.
            desk_stuck = page.eval(
                """
                const holds = document.querySelector("section.holds[aria-label='What holds this card open']")?.innerText || '';
                const allBtnTexts = Array.from(document.querySelectorAll('main.console button, main.console a'))
                  .map(el => (el.innerText || '').trim().toLowerCase());
                return {
                  holds,
                  hasSealOrAnchorOrResolveCardBtn: allBtnTexts.some(t =>
                    t.includes('seal proof') || t.includes('anchor') || t.includes('close card') || t.includes('finalize')
                  ),
                };
                """
            )
            self.assertIn(CALM_HOLDS_BANNER, desk_stuck["holds"])
            self.assertFalse(desk_stuck["hasSealOrAnchorOrResolveCardBtn"])
            self.assertEqual(self._card_state(card_id)[0], "active")
        finally:
            page.close()

        with self._api_client("dean-rivera") as dean:
            r_exp_pre = dean.get(f"/api/console/cards/{card_id}/export")
            self.assertEqual(r_exp_pre.status_code, 404, r_exp_pre.text)
            self.assertEqual(r_exp_pre.json()["detail"], _FLAT_MISS)

        # Leave the desk: run off-desk worker.beat (fold_staging + anchor + _terminal::seal_proof).
        beat_out = self._run_beat_no_delivery(with_tsa=True, with_window=True)
        self.assertEqual(beat_out["errors"], {}, beat_out)
        self.assertGreaterEqual(beat_out["terminal"]["resolved"], 1, beat_out["terminal"])
        self.assertEqual(
            self._card_state(card_id)[:3],
            ("resolved", "verified_resolved", "protect_complete"),
        )

        # Fetch GET /api/console/cards/{id}/export (200) and run published standalone verifier.
        with self._api_client("dean-rivera") as dean:
            r_exp = dean.get(f"/api/console/cards/{card_id}/export")
            self.assertEqual(r_exp.status_code, 200, r_exp.text)
            bundle = r_exp.json()

        head_seq, head_hash = self._tenant_head(T1)
        with tempfile.TemporaryDirectory(prefix="o12-t1-verify-") as td:
            bundle_path = Path(td) / f"libration-proof-{card_id}.json"
            bundle_path.write_text(json.dumps(bundle), encoding="utf-8")
            proc = self._run_published_verifier(
                bundle_path,
                ca_path=self.ca_path,
                openssl_bin=OPENSSL_3_BIN,
                head=f"{head_seq}:{head_hash}",
            )
        self.assertEqual(proc.returncode, 0, f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        lines = proc.stdout.strip().splitlines()
        self.assertTrue(lines[0].startswith("GREEN:"), lines[0])
        self.assertIn("(head pinned and reached)", lines[0])
        self.assertTrue(
            any(ln.startswith(f"anchored: card {card_id} at ") for ln in lines[1:]),
            lines,
        )
        self.assertTrue(
            any(ln.startswith("anchored: tenant chain seq 1..") for ln in lines[1:]),
            lines,
        )

        self.__class__.completed_card_1 = card_id
        self.__class__.completed_notice_1 = notice_id
        self.__class__.completed_details_1 = details
        self._assert_ai_and_delivery_off()

    # ── TEST 2 ──────────────────────────────────────────────────────────────

    def test_2_ordinary_cases_cannot_tell_what_remains_or_whom_to_ask(self) -> None:
        """Exercise all four ordinary blind-spot cases live in PG18 + Chrome 159:
        (a) False-calm Holds while work_done verification remains;
        (b) Zero-audience rest_holds (Ruling 118) blocking closure with zero
            button in Holds and zero named approver/owner for non-approver;
        (c) resolved_pending_proof awaiting off-desk TSA checkpoint -> flat 404
            on GET /export despite calm Holds + chain-verified Ledger;
        (d) Unanswered open_tasks escalation (TaskRow) naming zero card owner,
            assignee, or escalation holder."""

        # ── (a) False-calm Holds while work_done verification remains ──
        info_2a = self._walk_card_to_work_done_and_guiding(
            entity_ref="space-o12-t2a",
            report_text="Aspen East Subpanel Room breaker tripped on study wall.",
            reporter_email="rep.o12.t2a@example.edu",
            with_tsa=True,
            approve_notice=False,
        )
        card_2a = info_2a["card_id"]
        notice_2a = info_2a["notice_id"]
        with self._api_client("dean-rivera") as dean:
            self.assertEqual(
                dean.post(
                    f"/api/console/notices/{notice_2a}/reject",
                    json={"reason": "Outage cleared before notice needed."},
                ).status_code,
                200,
            )
            self.assertEqual(
                dean.post(
                    f"/api/console/cards/{card_2a}/audiences/0/discharge",
                    json={"reason": "No disruption occurred; obligation discharged."},
                ).status_code,
                200,
            )
        self.assertEqual(self._card_state(card_2a)[:3], ("active", "work_done", "protect_complete"))

        # Off-desk worker.beat leaves card_2a at base='active' (verification still owed!).
        self._run_beat_no_delivery(with_tsa=True, with_window=True)
        self.assertEqual(self._card_state(card_2a)[:3], ("active", "work_done", "protect_complete"))

        page_2a = self.browser.new_isolated_page()
        try:
            page_2a.sign_in(self.base_url, "dean-rivera", card_id=card_2a)
            page_2a.wait_for(
                "((document.querySelector(\"section.holds[aria-label='What holds this card open']\")?.innerText) || '').includes('Nothing holds this card open') "
                "&& document.querySelector('section.storm .esccard') !== null "
                "&& document.querySelector(\"section.holds[aria-label='Card work actions']\") !== null",
                desc="Test 2(a) surfaces loaded",
            )
            dom_2a = page_2a.eval(
                f"""
                const holds = document.querySelector("section.holds[aria-label='What holds this card open']")?.innerText || '';
                const stormRow = Array.from(document.querySelectorAll('section.storm .esccard'))
                  .find(el => (el.innerText || '').includes({json.dumps(card_2a)}))?.innerText || '';
                const cwa = document.querySelector("section.holds[aria-label='Card work actions']")?.innerText || '';
                const mainText = document.querySelector('main.console')?.innerText || '';
                return {{ holds, stormRow, cwa, mainText }};
                """
            )
            self.assertIn(CALM_HOLDS_BANNER, dom_2a["holds"])
            self.assertIn(card_2a, dom_2a["stormRow"])
            # Storm omits resolve and protect axes on screen (Storm.tsx:222 renders `base · assist_state` only).
            self.assertNotIn("work_done", dom_2a["stormRow"])
            self.assertNotIn("protect_complete", dom_2a["stormRow"])
            # CardWorkActions omits current resolve, mapped default_class, and card owner.
            self.assertNotIn("work_done", dom_2a["cwa"])
            self.assertNotIn("affected_sample", dom_2a["cwa"])
            self.assertNotIn("seat-mech-utilities", dom_2a["cwa"])
            # Zero surface anywhere states what remains (work_done / affected_sample) or whom to ask.
            self.assertNotIn("work_done", dom_2a["mainText"])
            self.assertNotIn("affected_sample", dom_2a["mainText"])
        finally:
            page_2a.close()

        # ── (b) Zero-audience rest_holds (Ruling 118) blocking closure ──
        info_2b = self._walk_card_to_work_done_and_guiding(
            entity_ref="space-o12-t2b",
            report_text="Aspen South Relay Bay branch panel shutoff.",
            reporter_email="rep.o12.t2b@example.edu",
            with_tsa=True,
            approve_notice=True,
        )
        card_2b = info_2b["card_id"]
        notice_2b = info_2b["notice_id"]

        # Arm approved notice onto spine.outbox (zero dispatches; delivery remains off),
        # then lawfully shrink membership and run reassess_notice -> retouch back to
        # pending_approval while spine.outbox item remains pending (`draft_armed`).
        armed = spine_worker._arm_approved(self.conn, tenant_id=T1)
        self.assertGreaterEqual(armed, 1)
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.memberships SET superseded_at = %s "
                "WHERE tenant_id = %s AND membership_id = %s",
                (self.now, T1, self.t2b_shrink_membership_id),
            )
        reassessed = reassess_notice(
            self.conn,
            tenant_id=T1,
            card_id=card_2b,
            notice_id=notice_2b,
            entities=["space-o12-t2b"],
            now=self.now,
        )
        self.assertEqual(reassessed["classification"], "retouch", reassessed)

        # Discharge audience 0 (0 served) + attest verification -> (active, verified_resolved, protect_complete).
        with self._api_client("dean-rivera") as dean:
            self.assertEqual(
                dean.post(
                    f"/api/console/cards/{card_2b}/audiences/0/discharge",
                    json={"reason": "Relay restored before dispatch; obligation discharged."},
                ).status_code,
                200,
            )
            self.assertEqual(
                dean.post(
                    f"/api/console/cards/{card_2b}/attest-verification",
                    json={
                        "reason_code": "affected_people_unreachable",
                        "evidence": "Relay bay thermal and voltage check passed.",
                        "override_reason": "Bay unoccupied during recess; no residents reachable.",
                    },
                ).status_code,
                200,
            )
        self.assertEqual(
            self._card_state(card_2b)[:3],
            ("active", "verified_resolved", "protect_complete"),
        )

        # worker.beat refuses to close card_2b because of Ruling 118 rest_holds (`draft_armed`).
        beat_2b = self._run_beat_no_delivery(with_tsa=True, with_window=True)
        self.assertEqual(self._card_state(card_2b)[0], "active")
        held_2b = [h for h in beat_2b["terminal"]["held"] if h["card_id"] == card_2b]
        self.assertEqual(len(held_2b), 1, beat_2b["terminal"]["held"])
        self.assertEqual(held_2b[0]["layer"], "rest")
        self.assertIn("draft_armed", held_2b[0]["detail"])
        self.assertIn(notice_2b, held_2b[0]["detail"])

        # Non-approver r-okafor inspects card_2b in Chrome 159:
        # Holds shows RestHoldRow with 0 buttons and 0 pointer to CaseRoom/RefusePanel;
        # CaseRoom shows no_approval_authority, 0 RefusePanel, 0 named approver to ask.
        with self._api_client("r-okafor") as okafor:
            r_n_ok = okafor.get(f"/api/console/cards/{card_2b}/notices")
            self.assertEqual(r_n_ok.status_code, 200, r_n_ok.text)
            n_ok = r_n_ok.json()["notices"][0]
            self.assertFalse(n_ok["approvable"])
            self.assertEqual(n_ok["unapprovable_reason"], "no_approval_authority")
            self.assertIsNotNone(n_ok["approvable_detail"])
            self.assertNotIn("dean-rivera", n_ok["approvable_detail"])
            self.assertNotIn("ops-lead", n_ok["approvable_detail"])

        page_ok = self.browser.new_isolated_page()
        try:
            page_ok.sign_in(self.base_url, "r-okafor", card_id=card_2b)
            page_ok.wait_for(
                "((document.querySelector(\"section.holds[aria-label='What holds this card open']\")?.innerText) || '').includes('draft_armed') "
                "&& document.querySelector('section.caseroom article.casenote') !== null",
                desc="Test 2(b) r-okafor Holds and CaseRoom loaded",
            )
            dom_ok = page_ok.eval(
                """
                const holds = document.querySelector("section.holds[aria-label='What holds this card open']");
                const caseroom = document.querySelector("section.caseroom");
                return {
                  holdsText: holds?.innerText || '',
                  holdsBtnCount: holds?.querySelectorAll('button').length || 0,
                  caseroomText: caseroom?.innerText || '',
                  refusePanelCount: caseroom?.querySelectorAll('.refuseact').length || 0,
                  signPanelCount: caseroom?.querySelectorAll('.signact').length || 0,
                  authorityNote: caseroom?.querySelector("p.wmeta[role='status']")?.innerText || '',
                };
                """
            )
            self.assertIn("rest gate · rail item live", dom_ok["holdsText"].lower())
            self.assertIn("draft_armed", dom_ok["holdsText"])
            self.assertIn(notice_2b, dom_ok["holdsText"])
            self.assertEqual(dom_ok["holdsBtnCount"], 0)
            self.assertNotIn("case-room", dom_ok["holdsText"].lower())
            self.assertNotIn("refuse", dom_ok["holdsText"].lower())
            self.assertEqual(dom_ok["refusePanelCount"], 0)
            self.assertEqual(dom_ok["signPanelCount"], 0)
            self.assertTrue(len(dom_ok["authorityNote"]) > 0)
            self.assertNotIn("dean-rivera", dom_ok["authorityNote"])
            self.assertNotIn("ops-lead", dom_ok["authorityNote"])
        finally:
            page_ok.close()

        # Authorized approver dean-rivera rejects the armed draft in Chrome CaseRoom RefusePanel ->
        # rest_holds clears on off-desk worker.beat (complete_recalls) and closes active -> resolved!
        page_dean_2b = self.browser.new_isolated_page()
        try:
            page_dean_2b.sign_in(self.base_url, "dean-rivera", card_id=card_2b)
            page_dean_2b.wait_for(
                f"document.querySelector('#no-{notice_2b}') !== null",
                desc="dean-rivera CaseRoom RefusePanel mounted",
            )
            self.browser.clear_events(page_dean_2b.session_id)
            page_dean_2b.set_input(
                f"#no-{notice_2b}",
                "Armed draft no longer owed after discharge; rejecting to clear rest gate.",
            )
            page_dean_2b.hold_button("section.caseroom .refuseact button.signhold")
            resp_rej = page_dean_2b.wait_for_network_response(
                f"/api/console/notices/{notice_2b}/reject"
            )
            self.assertEqual(resp_rej["status"], 200, resp_rej)
        finally:
            page_dean_2b.close()

        beat_2b_close = self._run_beat_no_delivery(with_tsa=True, with_window=True)
        self.assertEqual(beat_2b_close["errors"], {}, beat_2b_close)
        self.assertGreaterEqual(beat_2b_close["terminal"].get("recalled", 0), 1, beat_2b_close["terminal"])
        self.assertGreaterEqual(beat_2b_close["terminal"]["resolved"], 1, beat_2b_close["terminal"])
        self.assertEqual(
            self._card_state(card_2b)[:3],
            ("resolved", "verified_resolved", "protect_complete"),
        )

        # ── (c) resolved_pending_proof awaiting off-desk TSA checkpoint ──
        # Use T_UNANCHORED (0 rows in spine.checkpoints) so GET /export returns
        # flat 404 (_FLAT_MISS) while Holds shows calm banner and Ledger shows
        # chain verified · N entries · 0 breaks (canonical + chain only).
        prev_tenant = os.environ["SPINE_TENANT_ID"]
        os.environ["SPINE_TENANT_ID"] = T_UNANCHORED
        try:
            with self._api_client() as anon:
                r_rep_2c = anon.post(
                    "/api/reports",
                    json={
                        "content_text": "Cedar Creek Annex breaker restored awaiting TSA proof.",
                        "reporter_ref": "rep.o12.t2c@example.edu",
                    },
                )
                self.assertEqual(r_rep_2c.status_code, 200, r_rep_2c.text)
                card_2c = r_rep_2c.json()["card_id"]

            with psycopg.connect(self.app_dsn, autocommit=True) as c2:
                with c2.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_UNANCHORED,))
                enter_understanding(c2, tenant_id=T_UNANCHORED, card_id=card_2c)
                _seal_pipeline(
                    c2,
                    T_UNANCHORED,
                    card_2c,
                    "understand.pipeline_degraded",
                    ["u1"],
                    ["breaker_open"],
                    gated=False,
                    route="triage_review",
                )

            with self._api_client("dean-rivera") as dean_u:
                r_rat_2c = dean_u.post(
                    f"/api/console/cards/{card_2c}/ratify",
                    json={
                        "issue_class": AFFECTED_SAMPLE_LEAF,
                        "entity_ref": "space-cedar-creek-1",
                        "urgency": "routine",
                        "safety_adjacent": False,
                        "reason": "Ratified unanchored campus breaker restoration.",
                    },
                )
                self.assertEqual(r_rat_2c.status_code, 200, r_rat_2c.text)

            with psycopg.connect(self.app_dsn, autocommit=True) as c2:
                with c2.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_UNANCHORED,))
                    cur.execute(
                        "UPDATE spine.cards SET base = 'active', resolve = 'owner_assigned', "
                        "protect = 'impact_assessing' WHERE tenant_id = %s AND card_id = %s",
                        (T_UNANCHORED, card_2c),
                    )
                    cur.execute(
                        "UPDATE spine.cards SET protect = 'guiding' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T_UNANCHORED, card_2c),
                    )
                    cur.execute(
                        "UPDATE spine.cards SET protect = 'protect_complete' "
                        "WHERE tenant_id = %s AND card_id = %s",
                        (T_UNANCHORED, card_2c),
                    )
                for action_name, exp_res in (
                    ("resolve_ack", "owner_assigned"),
                    ("resolve_start", "acknowledged"),
                    ("resolve_work_done", "in_progress"),
                ):
                    commit_action(
                        c2,
                        T_UNANCHORED,
                        card_2c,
                        action_name,
                        None,
                        expect_base="active",
                        expect_resolve=exp_res,
                    )

            with self._api_client("dean-rivera") as dean_u:
                r_att_2c = dean_u.post(
                    f"/api/console/cards/{card_2c}/attest-verification",
                    json={
                        "reason_code": "no_affected_person_identified",
                        "evidence": "Breaker panel load-tested normal in empty annex.",
                        "override_reason": "Zero residents assigned to annex; attestation only.",
                    },
                )
                self.assertEqual(r_att_2c.status_code, 200, r_att_2c.text)

            with psycopg.connect(self.app_dsn, autocommit=True) as c2:
                with c2.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T_UNANCHORED,))
                # Move active -> resolved_pending_proof via real statespec engine
                # and fold events with sign=None (0 TSA checkpoints).
                commit_action(
                    c2,
                    T_UNANCHORED,
                    card_2c,
                    "resolve_pending_proof",
                    None,
                    expect_base="active",
                    expect_resolve="verified_resolved",
                )
                spine_worker.beat(
                    c2,
                    tenant_id=T_UNANCHORED,
                    adapter=None,
                    email_adapter=None,
                    understanding=None,
                    sign=None,
                    trusted_ca_pem=None,
                    now=self.now,
                )
            self.assertEqual(
                self._card_state(card_2c, tenant_id=T_UNANCHORED)[:3],
                ("resolved_pending_proof", "verified_resolved", "protect_complete"),
            )

            with self._api_client("dean-rivera") as dean_u:
                r_led_2c = dean_u.get(f"/api/console/cards/{card_2c}/ledger")
                self.assertEqual(r_led_2c.status_code, 200, r_led_2c.text)
                led_2c = r_led_2c.json()
                self.assertEqual(led_2c["chain"]["breaks"], 0)
                self.assertEqual(led_2c["chain"]["checked"], ["canonical", "chain"])
                self.assertEqual(led_2c["chain"]["unchecked"], ["merkle", "timestamp", "coverage"])

                r_exp_2c = dean_u.get(f"/api/console/cards/{card_2c}/export")
                r_exp_missing = dean_u.get(f"/api/console/cards/{uuid.uuid4()}/export")
                self.assertEqual(r_exp_2c.status_code, 404, r_exp_2c.text)
                self.assertEqual(r_exp_missing.status_code, 404, r_exp_missing.text)
                # Byte-identical flat 404 miss to a nonexistent card!
                self.assertEqual(r_exp_2c.json(), r_exp_missing.json())
                self.assertEqual(r_exp_2c.json()["detail"], _FLAT_MISS)

            page_2c = self.browser.new_isolated_page()
            try:
                page_2c.sign_in(self.base_url, "dean-rivera", card_id=card_2c)
                page_2c.wait_for(
                    "((document.querySelector(\"section.holds[aria-label='What holds this card open']\")?.innerText) || '').includes('Nothing holds this card open') "
                    "&& ((document.querySelector('section.ledgrid')?.innerText) || '').toLowerCase().includes('chain verified')",
                    desc="Test 2(c) Holds and Ledger mounted for resolved_pending_proof card",
                )
                dom_2c = page_2c.eval(
                    """
                    return {
                      holds: document.querySelector("section.holds[aria-label='What holds this card open']")?.innerText || '',
                      ledger: document.querySelector('section.ledgrid')?.innerText || '',
                      exportHref: document.querySelector('section.ledgrid a.sealbtn[download]')?.getAttribute('href') || '',
                      mainText: document.querySelector('main.console')?.innerText || '',
                    };
                    """
                )
                self.assertIn(CALM_HOLDS_BANNER, dom_2c["holds"])
                self.assertIn("chain verified", dom_2c["ledger"].lower())
                self.assertIn("0 breaks", dom_2c["ledger"].lower())
                self.assertIn("canonical + chain", dom_2c["ledger"].lower())
                self.assertEqual(dom_2c["exportHref"], f"/api/console/cards/{card_2c}/export")
                self.assertNotIn("checkpoint", dom_2c["holds"].lower())
                self.assertNotIn("resolved_pending_proof", dom_2c["holds"])
            finally:
                page_2c.close()
        finally:
            os.environ["SPINE_TENANT_ID"] = prev_tenant

        # ── (d) Unanswered open_tasks escalation (TaskRow) & authority opacity ──
        with self._api_client() as anon:
            r_rep_2d = anon.post(
                "/api/reports",
                json={
                    "content_text": "Aspen West Escalation Study receptacle outage.",
                    "reporter_ref": "rep.o12.t2d@example.edu",
                },
            )
            self.assertEqual(r_rep_2d.status_code, 200, r_rep_2d.text)
            card_2d = r_rep_2d.json()["card_id"]
        enter_understanding(self.conn, tenant_id=T1, card_id=card_2d)
        _seal_pipeline(
            self.conn,
            T1,
            card_2d,
            "understand.pipeline_degraded",
            ["u1"],
            ["breaker_open"],
            gated=False,
            route="triage_review",
        )
        with self._api_client("dean-rivera") as dean:
            r_rat_2d = dean.post(
                f"/api/console/cards/{card_2d}/ratify",
                json={
                    "issue_class": AFFECTED_SAMPLE_LEAF,
                    "entity_ref": "space-o12-t2d",
                    "urgency": "urgent",
                    "safety_adjacent": False,
                    "reason": "Ratified receptacle outage for escalation opacity witness.",
                },
            )
            self.assertEqual(r_rat_2d.status_code, 200, r_rat_2d.text)
        self._run_beat_no_delivery(with_tsa=True, with_window=True)
        # Create an overdue assignment (ack_deadline < now()) and run real sweep_stale
        # so an authentic `assignment_unacknowledged` escalation task opens.
        assign_card(
            self.conn,
            tenant_id=T1,
            card_id=card_2d,
            assignee_ref="ops-lead",
            assigned_by="dean-rivera",
            ack_deadline=self.now - timedelta(minutes=30),
            now=self.now - timedelta(hours=1),
        )
        sweep_out = spine_escalation.sweep_stale(self.conn, tenant_id=T1, now=self.now)
        self.assertGreaterEqual(sweep_out["ack_tasks"], 1, sweep_out)
        self.assertTrue(self._card_state(card_2d)[4])  # stale_pending == True

        with self._api_client("dean-rivera") as dean:
            holds_2d = dean.get(f"/api/console/cards/{card_2d}/holds").json()
        self.assertEqual(len(holds_2d["open_tasks"]), 1, holds_2d)
        task_2d = holds_2d["open_tasks"][0]
        self.assertEqual(task_2d["kind"], "assignment_ack")
        self.assertEqual(set(task_2d.keys()), {"task_id", "kind", "opened_at"})

        page_2d = self.browser.new_isolated_page()
        try:
            page_2d.sign_in(self.base_url, "dean-rivera", card_id=card_2d)
            page_2d.wait_for(
                f"((document.querySelector(\"section.holds[aria-label='What holds this card open']\")?.innerText) || '').includes({json.dumps(task_2d['task_id'])})",
                desc="Test 2(d) TaskRow rendered in Holds",
            )
            task_dom = page_2d.eval(
                f"""
                const holds = document.querySelector("section.holds[aria-label='What holds this card open']");
                const row = document.querySelector('#hold-task-{task_2d["task_id"]}')?.closest('.esc');
                return {{
                  rowText: row?.innerText || '',
                  holdsText: holds?.innerText || '',
                }};
                """
            )
            self.assertIn(task_2d["task_id"], task_dom["rowText"])
            self.assertIn("assignment_ack", task_dom["rowText"])
            self.assertIn("open ", task_dom["rowText"])
            # TaskRow names ZERO card owner, assignee (`ops-lead`), or escalation holder (`seat-mech-utilities`).
            self.assertNotIn("ops-lead", task_dom["rowText"])
            self.assertNotIn("seat-mech-utilities", task_dom["rowText"])
            self.assertNotIn("Operations Lead", task_dom["rowText"])
        finally:
            page_2d.close()

        self._assert_ai_and_delivery_off()

    # ── TEST 3 ──────────────────────────────────────────────────────────────

    def test_3_second_operator_at_desk_vs_published_standalone_verifier_offline(self) -> None:
        """Using a SECOND distinct authorized operator (ops-lead, uninvolved in
        withdrawing/discharging/attesting), distinguish empirically what can vs.
        cannot be established at the desk from what the published standalone
        verifier establishes offline (without --head vs. with --head)."""
        card_id, notice_id, details = self._ensure_completed_card_1()
        self.assertEqual(
            self._card_state(card_id)[:3],
            ("resolved", "verified_resolved", "protect_complete"),
        )

        # Second distinct operator ops-lead inspects console APIs.
        with self._api_client("ops-lead") as ops:
            r_queue = ops.get("/api/console/queue")
            self.assertEqual(r_queue.status_code, 200, r_queue.text)
            queue_ids = [r["card_id"] for r in r_queue.json()["rows"]]
            # Storm / queue omits resolved cards (console.queue filters terminal bases).
            self.assertNotIn(card_id, queue_ids)

            r_holds = ops.get(f"/api/console/cards/{card_id}/holds")
            self.assertEqual(r_holds.status_code, 200, r_holds.text)
            holds_json = r_holds.json()
            self.assertEqual(holds_json["unserved"], [])
            self.assertEqual(holds_json["in_flight"], [])
            self.assertEqual(holds_json["open_tasks"], [])
            self.assertEqual(holds_json["rest_holds"], [])
            self.assertNotIn("base", holds_json)
            self.assertNotIn("resolve", holds_json)
            self.assertNotIn("protect", holds_json)

            r_notices = ops.get(f"/api/console/cards/{card_id}/notices")
            self.assertEqual(r_notices.status_code, 200, r_notices.text)
            n_json = r_notices.json()["notices"][0]
            self.assertEqual(n_json["notice_id"], notice_id)
            self.assertEqual(n_json["state"], "withdrawn")
            self.assertIsNone(n_json["approval"])

            r_ledger = ops.get(f"/api/console/cards/{card_id}/ledger")
            self.assertEqual(r_ledger.status_code, 200, r_ledger.text)
            led_json = r_ledger.json()
            self.assertEqual(led_json["chain"]["breaks"], 0)
            self.assertEqual(led_json["chain"]["checked"], ["canonical", "chain"])
            self.assertEqual(led_json["chain"]["unchecked"], ["merkle", "timestamp", "coverage"])

            # Verify Ledger strips ALL payload values to payload_keys only.
            literals_seen = [e["literal"] for e in led_json["entries"]]
            for expected_lit in (
                "report.received",
                "claim.ratified",
                "notice.approved",
                "notice.withdrawn",
                "protect.obligation_discharged",
                "verification.class_selected",
                "verification.confirmed",
                "card.proof_finalized",
            ):
                self.assertIn(expected_lit, literals_seen)
            for entry in led_json["entries"]:
                self.assertNotIn("payload", entry)
                self.assertIn("payload_keys", entry)
            led_blob = json.dumps(led_json)
            for stripped_val in (
                details["withdraw_reason"],
                details["discharge_reason"],
                details["reason_code"],
                details["evidence"],
                details["override_reason"],
                AFFECTED_SAMPLE_LEAF,
                "affected_sample",
            ):
                self.assertNotIn(stripped_val, led_blob)
            vcs_led_entry = next(
                e for e in led_json["entries"] if e["literal"] == "verification.class_selected"
            )
            self.assertEqual(
                vcs_led_entry["payload_keys"],
                ["actor", "class", "evidence", "leaf", "leaf_source", "override", "reason_code"],
            )
            # Confirm leaf_source value ("ratified") and class value ("operator_attestation") are absent.
            vcs_led_blob = json.dumps(vcs_led_entry)
            self.assertNotIn("ratified", vcs_led_blob)
            self.assertNotIn("operator_attestation", vcs_led_blob)

        # Second distinct operator ops-lead inspects Chrome 159 (Storm, Holds, CaseRoom, Ledger).
        page_ops = self.browser.new_isolated_page()
        try:
            page_ops.sign_in(self.base_url, "ops-lead", card_id=card_id)
            page_ops.wait_for(
                "((document.querySelector(\"section.holds[aria-label='What holds this card open']\")?.innerText) || '').includes('Nothing holds this card open') "
                "&& document.querySelector('section.caseroom article.casenote') !== null "
                "&& ((document.querySelector('section.ledgrid')?.innerText) || '').toLowerCase().includes('chain verified')",
                desc="ops-lead Chrome surfaces loaded for resolved card",
            )
            dom_ops = page_ops.eval(
                """
                return {
                  storm: document.querySelector('section.storm')?.innerText || '',
                  holds: document.querySelector("section.holds[aria-label='What holds this card open']")?.innerText || '',
                  caseroom: document.querySelector('section.caseroom')?.innerText || '',
                  ledger: document.querySelector('section.ledgrid')?.innerText || '',
                  exportHref: document.querySelector('section.ledgrid a.sealbtn[download]')?.getAttribute('href') || '',
                };
                """
            )
            self.assertNotIn(card_id, dom_ops["storm"])
            self.assertIn(CALM_HOLDS_BANNER, dom_ops["holds"])
            # CaseRoom Triad after withdrawal says "not yet — no human has signed this notice"!
            self.assertIn("not yet — no human has signed this notice", dom_ops["caseroom"])
            self.assertIn("chain verified", dom_ops["ledger"].lower())
            self.assertIn("0 breaks", dom_ops["ledger"].lower())
            self.assertIn("this walk checked canonical + chain", dom_ops["ledger"].lower())
            self.assertIn("did not check merkle, timestamp, coverage", dom_ops["ledger"].lower())
            self.assertIn("dean-rivera", dom_ops["ledger"])
            self.assertIn("worker.terminal", dom_ops["ledger"])
            self.assertEqual(dom_ops["exportHref"], f"/api/console/cards/{card_id}/export")
            # Confirm ALL stripped payload values are absent from the entire Ledger DOM.
            for stripped_val in (
                details["withdraw_reason"],
                details["discharge_reason"],
                details["reason_code"],
                details["evidence"],
                details["override_reason"],
                "checkpoint_id",
            ):
                self.assertNotIn(stripped_val, dom_ops["ledger"])
        finally:
            page_ops.close()

        # ops-lead downloads GET /api/console/cards/{card_id}/export -> 200;
        # verify access.export_generated is sealed for ops-lead.
        with self._api_client("ops-lead") as ops:
            r_exp_ops = ops.get(f"/api/console/cards/{card_id}/export")
            self.assertEqual(r_exp_ops.status_code, 200, r_exp_ops.text)
            bundle = r_exp_ops.json()

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'access.export_generated' "
                "  AND payload->'_actor'->>'ref' = 'ops-lead'",
                (T1, card_id),
            )
            self.assertGreaterEqual(cur.fetchone()[0], 1)

        # Compute head from the exported bundle's final event (what ops-lead downloaded).
        last_ev = max(bundle["events"], key=lambda e: e["seq"])
        head_seq = last_ev["seq"]
        head_hash = base64.b64decode(last_ev["row_hash"]).hex()

        with tempfile.TemporaryDirectory(prefix="o12-t3-verify-") as td:
            bundle_path = Path(td) / f"libration-proof-{card_id}.json"
            bundle_path.write_text(json.dumps(bundle), encoding="utf-8")

            # Offline check 1: WITHOUT --head -> exit 0 with explicit HEAD NOT PINNED warning.
            proc_unpinned = self._run_published_verifier(
                bundle_path,
                ca_path=self.ca_path,
                openssl_bin=OPENSSL_3_BIN,
                head=None,
            )
            self.assertEqual(
                proc_unpinned.returncode,
                0,
                f"STDOUT:\n{proc_unpinned.stdout}\nSTDERR:\n{proc_unpinned.stderr}",
            )
            unpinned_lines = proc_unpinned.stdout.strip().splitlines()
            self.assertTrue(unpinned_lines[0].startswith("GREEN:"), unpinned_lines[0])
            self.assertIn(
                "(HEAD NOT PINNED — a deleted trailing card is undetectable; "
                "pass --head SEQ:ROWHASH_HEX to close it)",
                unpinned_lines[0],
            )
            self.assertTrue(
                any(ln.startswith(f"anchored: card {card_id} at ") for ln in unpinned_lines[1:]),
                unpinned_lines,
            )
            self.assertTrue(
                any(ln.startswith("anchored: tenant chain seq 1..") for ln in unpinned_lines[1:]),
                unpinned_lines,
            )

            # Offline check 2: WITH --head SEQ:ROWHASH_HEX -> exit 0 (head pinned and reached).
            proc_pinned = self._run_published_verifier(
                bundle_path,
                ca_path=self.ca_path,
                openssl_bin=OPENSSL_3_BIN,
                head=f"{head_seq}:{head_hash}",
            )
            self.assertEqual(
                proc_pinned.returncode,
                0,
                f"STDOUT:\n{proc_pinned.stdout}\nSTDERR:\n{proc_pinned.stderr}",
            )
            pinned_lines = proc_pinned.stdout.strip().splitlines()
            self.assertTrue(pinned_lines[0].startswith("GREEN:"), pinned_lines[0])
            self.assertIn("(head pinned and reached)", pinned_lines[0])

        # Recover all stripped payload values directly from the verified bundle's events[].
        card_evs = {
            e["literal"]: e["payload"]
            for e in bundle["events"]
            if e["card_id"] == card_id
        }
        vcs = card_evs["verification.class_selected"]
        self.assertEqual(vcs["leaf"], AFFECTED_SAMPLE_LEAF)
        self.assertEqual(vcs["leaf_source"], "ratified")
        self.assertEqual(vcs["reason_code"], details["reason_code"])
        self.assertEqual(vcs["evidence"], details["evidence"])
        self.assertEqual(vcs["override"]["old"], "affected_sample")
        self.assertEqual(vcs["override"]["new"], "operator_attestation")
        self.assertEqual(vcs["override"]["actor"], "dean-rivera")
        self.assertEqual(vcs["override"]["reason"], details["override_reason"])

        vconf = card_evs["verification.confirmed"]
        self.assertEqual(vconf["class"], "operator_attestation")
        self.assertEqual(vconf["leaf"], AFFECTED_SAMPLE_LEAF)
        self.assertEqual(vconf["reason_code"], details["reason_code"])

        dis = card_evs["protect.obligation_discharged"]
        self.assertEqual(dis["audience_ref"], "0")
        self.assertEqual(dis["reason"], details["discharge_reason"])
        self.assertEqual(dis["ratified_by"], "dean-rivera")

        wd = card_evs["notice.withdrawn"]
        self.assertEqual(wd["notice_id"], notice_id)
        self.assertEqual(wd["reason"], details["withdraw_reason"])
        self.assertIn("superseded_approval_id", wd)

        pfin = card_evs["card.proof_finalized"]
        self.assertTrue(bool(pfin.get("checkpoint_id")))
        self.assertEqual(len(pfin.get("export_sha256", "")), 64)

        # Fold ops-lead's access.export_generated into spine.events cleanly.
        self._run_beat_no_delivery(with_tsa=True, with_window=True)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s "
                "  AND literal = 'access.export_generated' "
                "  AND actor_ref = 'ops-lead'",
                (T1, card_id),
            )
            self.assertGreaterEqual(cur.fetchone()[0], 1)

        self._assert_ai_and_delivery_off()

    # ── TEST 4 ──────────────────────────────────────────────────────────────

    def test_4_unverified_and_negative_published_verifier_dispositions(self) -> None:
        """Keep every unverified / tampered / unusable / semantic-boundary
        disposition explicit via real subprocess.run calls against
        verifier/verify_libration_export.py."""
        card_id, _notice_id, _details = self._ensure_completed_card_1()
        self._run_beat_no_delivery(with_tsa=True, with_window=True)

        with self._api_client("dean-rivera") as dean:
            r_exp = dean.get(f"/api/console/cards/{card_id}/export")
            self.assertEqual(r_exp.status_code, 200, r_exp.text)
            bundle = r_exp.json()

        with tempfile.TemporaryDirectory(prefix="o12-t4-neg-") as td:
            td_path = Path(td)
            good_path = td_path / "good.json"
            good_path.write_text(json.dumps(bundle), encoding="utf-8")

            # (a) Wrong / untrusted CA PEM -> exit 1, RED [timestamp] + unverified: checkpoint ... [timestamp].
            proc_wrong_ca = self._run_published_verifier(
                good_path,
                ca_path=self.wrong_ca_path,
                openssl_bin=OPENSSL_3_BIN,
            )
            self.assertEqual(proc_wrong_ca.returncode, 1, proc_wrong_ca.stdout)
            self.assertTrue(
                proc_wrong_ca.stdout.startswith("RED [timestamp]:")
                or proc_wrong_ca.stdout.startswith("RED [coverage]:"),
                proc_wrong_ca.stdout,
            )
            self.assertIn("unverified: checkpoint ", proc_wrong_ca.stdout)
            self.assertIn("[timestamp]", proc_wrong_ca.stdout)

            # (b) Tampered event payload byte -> exit 1, RED [canonical].
            tampered = copy.deepcopy(bundle)
            target_ev = next(
                e for e in tampered["events"]
                if e["card_id"] == card_id and e["literal"] == "verification.class_selected"
            )
            target_ev["payload"]["evidence"] = target_ev["payload"]["evidence"] + " (tampered)"
            tampered_path = td_path / "tampered.json"
            tampered_path.write_text(json.dumps(tampered), encoding="utf-8")
            proc_tampered = self._run_published_verifier(
                tampered_path,
                ca_path=self.ca_path,
                openssl_bin=OPENSSL_3_BIN,
            )
            self.assertEqual(proc_tampered.returncode, 1, proc_tampered.stdout)
            self.assertTrue(
                proc_tampered.stdout.startswith("RED [canonical]:"),
                proc_tampered.stdout,
            )

            # (c) Tail-truncated bundle (removing a real trailing card):
            # Record current head seq_cut BEFORE adding a trailing card, then fold &
            # anchor the trailing card to advance true head to seq_tail > seq_cut.
            seq_cut, _hash_cut = self._tenant_head(T1)
            with self._api_client() as anon:
                r_tail = anon.post(
                    "/api/reports",
                    json={
                        "content_text": "Aspen Tail Truncation Lab trailing card witness.",
                        "reporter_ref": "rep.o12.t4c@example.edu",
                    },
                )
                self.assertEqual(r_tail.status_code, 200, r_tail.text)
                tail_card_id = r_tail.json()["card_id"]
            self._run_beat_no_delivery(with_tsa=True, with_window=True)
            seq_tail, hash_tail = self._tenant_head(T1)
            self.assertGreater(seq_tail, seq_cut)

            with self._api_client("dean-rivera") as dean:
                full_after_tail = dean.get(f"/api/console/cards/{tail_card_id}/export").json()

            # Physically drop trailing events (seq > seq_cut), their leaves, and checkpoints > seq_cut.
            dropped_ev_ids = {
                e["event_id"] for e in full_after_tail["events"] if e["seq"] > seq_cut
            }
            self.assertTrue(len(dropped_ev_ids) >= 1)
            truncated = {
                "format_version": full_after_tail["format_version"],
                "events": [e for e in full_after_tail["events"] if e["seq"] <= seq_cut],
                "card_merkle": [
                    m for m in full_after_tail["card_merkle"]
                    if m["event_id"] not in dropped_ev_ids
                ],
                "checkpoints": [
                    c for c in full_after_tail["checkpoints"]
                    if c["seq_to"] <= seq_cut
                ],
            }
            trunc_path = td_path / "truncated.json"
            trunc_path.write_text(json.dumps(truncated), encoding="utf-8")

            # Without --head: still exits 0 with explicit HEAD NOT PINNED warning!
            proc_trunc_unpinned = self._run_published_verifier(
                trunc_path,
                ca_path=self.ca_path,
                openssl_bin=OPENSSL_3_BIN,
                head=None,
            )
            self.assertEqual(proc_trunc_unpinned.returncode, 0, proc_trunc_unpinned.stdout)
            self.assertTrue(proc_trunc_unpinned.stdout.startswith("GREEN:"), proc_trunc_unpinned.stdout)
            self.assertIn("HEAD NOT PINNED", proc_trunc_unpinned.stdout)

            # With out-of-band --head seq_tail:hash_tail: exits 1, RED [truncation]!
            proc_trunc_pinned = self._run_published_verifier(
                trunc_path,
                ca_path=self.ca_path,
                openssl_bin=OPENSSL_3_BIN,
                head=f"{seq_tail}:{hash_tail}",
            )
            self.assertEqual(proc_trunc_pinned.returncode, 1, proc_trunc_pinned.stdout)
            self.assertTrue(
                proc_trunc_pinned.stdout.startswith("RED [truncation]:"),
                proc_trunc_pinned.stdout,
            )
            self.assertIn(f"short of the pinned head seq {seq_tail}", proc_trunc_pinned.stdout)

            # (d) Unusable OpenSSL version (host default OpenSSL 4.1.0 & /usr/bin/openssl LibreSSL) ->
            # exit 2 UNUSABLE, never silently passes (0) or blames the bundle with RED (1).
            if os.path.isfile(HOST_OPENSSL_4_BIN):
                proc_ossl4 = self._run_published_verifier(
                    good_path,
                    ca_path=self.ca_path,
                    openssl_bin=HOST_OPENSSL_4_BIN,
                )
                self.assertEqual(proc_ossl4.returncode, 2, proc_ossl4.stdout)
                self.assertTrue(
                    proc_ossl4.stdout.startswith("UNUSABLE: this verifier requires OpenSSL 3.x"),
                    proc_ossl4.stdout,
                )
                self.assertIn("OpenSSL 4.", proc_ossl4.stdout)

            proc_libressl = self._run_published_verifier(
                good_path,
                ca_path=self.ca_path,
                openssl_bin=SYSTEM_LIBRESSL_BIN,
            )
            self.assertEqual(proc_libressl.returncode, 2, proc_libressl.stdout)
            self.assertTrue(
                proc_libressl.stdout.startswith("UNUSABLE: this verifier requires OpenSSL 3.x"),
                proc_libressl.stdout,
            )
            self.assertIn("LibreSSL", proc_libressl.stdout)

            # (e) Semantic boundary: claim.reratified with supersedes_seq=null verifies GREEN
            # (proving the verifier checks cryptographic byte commitment only, never resolving
            # null supersession pointers or enforcing external real-world repair truth).
            with self._api_client() as anon:
                r_4e = anon.post(
                    "/api/reports",
                    json={
                        "content_text": "Aspen Reratify Studio power panel check.",
                        "reporter_ref": "rep.o12.t4e@example.edu",
                    },
                )
                self.assertEqual(r_4e.status_code, 200, r_4e.text)
                card_4e = r_4e.json()["card_id"]

            enter_understanding(self.conn, tenant_id=T1, card_id=card_4e)
            _seal_pipeline(
                self.conn,
                T1,
                card_4e,
                "understand.pipeline_degraded",
                ["u1"],
                ["breaker_open"],
                gated=False,
                route="triage_review",
            )
            with self._api_client("dean-rivera") as dean:
                # 1st ratification (triage_review -> triaged, unfolded).
                self.assertEqual(
                    dean.post(
                        f"/api/console/cards/{card_4e}/ratify",
                        json={
                            "issue_class": AFFECTED_SAMPLE_LEAF,
                            "entity_ref": "space-o12-t4e",
                            "urgency": "routine",
                            "safety_adjacent": False,
                            "reason": "Initial routine classification.",
                        },
                    ).status_code,
                    200,
                )
                # 2nd ratification BEFORE any fold -> claim.reratified with supersedes_seq=None!
                self.assertEqual(
                    dean.post(
                        f"/api/console/cards/{card_4e}/ratify",
                        json={
                            "issue_class": AFFECTED_SAMPLE_LEAF,
                            "entity_ref": "space-o12-t4e",
                            "urgency": "urgent",
                            "safety_adjacent": False,
                            "reason": "Upgraded urgency inside same 30s beat window.",
                        },
                    ).status_code,
                    200,
                )
            self._run_beat_no_delivery(with_tsa=True, with_window=True)
            head_4e_seq, head_4e_hash = self._tenant_head(T1)
            with self._api_client("dean-rivera") as dean:
                bundle_4e = dean.get(f"/api/console/cards/{card_4e}/export").json()

            rerat_evs = [
                e for e in bundle_4e["events"]
                if e["card_id"] == card_4e and e["literal"] == "claim.reratified"
            ]
            self.assertEqual(len(rerat_evs), 1, rerat_evs)
            self.assertIn("supersedes_seq", rerat_evs[0]["payload"])
            self.assertIsNone(rerat_evs[0]["payload"]["supersedes_seq"])

            path_4e = td_path / "reratified_null.json"
            path_4e.write_text(json.dumps(bundle_4e), encoding="utf-8")
            proc_4e = self._run_published_verifier(
                path_4e,
                ca_path=self.ca_path,
                openssl_bin=OPENSSL_3_BIN,
                head=f"{head_4e_seq}:{head_4e_hash}",
            )
            self.assertEqual(proc_4e.returncode, 0, proc_4e.stdout)
            self.assertTrue(proc_4e.stdout.startswith("GREEN:"), proc_4e.stdout)
            self.assertIn("(head pinned and reached)", proc_4e.stdout)

        self._assert_ai_and_delivery_off()

    # ── TEST 5 ──────────────────────────────────────────────────────────────

    def test_5_leaving_desk_inventory_privacy_roles_ai_delivery_off_and_control(self) -> None:
        """Verify the complete inventory of steps requiring leaving the desk,
        401/403 (shield_seat) across all 5 endpoints, zero recipient PII across
        console APIs & Chrome DOM, zero AI/delivery rows, and untouched control
        card byte-identity."""
        card_id, _notice_id, _details = self._ensure_completed_card_1()

        # 1. Leaving-the-desk inventory: verify ZERO console HTTP endpoint exposes
        #    terminal close (seal_proof / resolve_pending_proof), fold_staging,
        #    TSA checkpoint anchoring, or offline export verification.
        console_routes = sorted(
            {
                getattr(route, "path", "")
                for route in api_app.app.routes
                if getattr(route, "path", "").startswith("/api/console")
            }
        )
        for forbidden_substr in (
            "seal-proof",
            "seal_proof",
            "resolve-pending-proof",
            "fold",
            "anchor",
            "checkpoint",
            "verify-export",
            "verify_export",
        ):
            self.assertFalse(
                any(forbidden_substr in p for p in console_routes),
                f"Unexpected console route matching {forbidden_substr!r}: {console_routes}",
            )

        # 2. Authz gates: 401 unauthenticated AND 403 (`shield_seat`) across all 5 endpoints.
        endpoints: list[tuple[str, str, dict[str, Any] | None]] = [
            ("GET", f"/api/console/cards/{card_id}/holds", None),
            ("POST", f"/api/console/cards/{card_id}/audiences/0/discharge", {"reason": "Authz check."}),
            (
                "POST",
                f"/api/console/cards/{card_id}/attest-verification",
                {
                    "reason_code": "affected_people_unreachable",
                    "evidence": "Authz check evidence.",
                    "override_reason": "Authz check override.",
                },
            ),
            ("GET", f"/api/console/cards/{card_id}/ledger", None),
            ("GET", f"/api/console/cards/{card_id}/export", None),
        ]

        with self._api_client(None) as anon:
            for method, path, body in endpoints:
                r = anon.request(method, path, json=body) if body is not None else anon.request(method, path)
                self.assertEqual(
                    r.status_code,
                    401,
                    f"Expected 401 unauthenticated for {method} {path}, got {r.status_code}: {r.text}",
                )

        with self._api_client("shield-officer") as shield:
            for method, path, body in endpoints:
                r = shield.request(method, path, json=body) if body is not None else shield.request(method, path)
                self.assertEqual(
                    r.status_code,
                    403,
                    f"Expected 403 shield_seat for {method} {path}, got {r.status_code}: {r.text}",
                )
                detail = r.json().get("detail")
                self.assertIsInstance(detail, dict, f"Unexpected 403 detail on {method} {path}: {detail!r}")
                self.assertEqual(detail.get("code"), "shield_seat", detail)

        # 3. Zero recipient PII (`member_ref`, phones +12015550171..+12015550179, @example.edu)
        #    across all console APIs and live Chrome 159 DOM.
        with self._api_client("dean-rivera") as dean:
            api_blobs = [
                dean.get("/api/console/queue").text,
                dean.get(f"/api/console/cards/{card_id}/holds").text,
                dean.get(f"/api/console/cards/{card_id}/notices").text,
                dean.get(f"/api/console/cards/{card_id}/ledger").text,
            ]
        for blob in api_blobs:
            self.assertNotIn("@example.edu", blob)
            for token in self.seeded_pii_tokens:
                self.assertNotIn(token, blob)

        page_priv = self.browser.new_isolated_page()
        try:
            page_priv.sign_in(self.base_url, "dean-rivera", card_id=card_id)
            page_priv.wait_for(
                "((document.querySelector('section.ledgrid')?.innerText) || '').toLowerCase().includes('chain verified') "
                "&& ((document.querySelector(\"section.holds[aria-label='What holds this card open']\")?.innerText) || '').includes('Nothing holds this card open')",
                desc="Test 5 privacy DOM loaded",
            )
            full_dom = page_priv.eval("return document.body?.innerText || '';")
            self.assertNotIn("@example.edu", full_dom)
            for token in self.seeded_pii_tokens:
                self.assertNotIn(token, full_dom)
        finally:
            page_priv.close()

        # 4. Zero AI runs and zero delivery projections across entire database.
        self._assert_ai_and_delivery_off()

        # 5. Separate untouched control card remains byte-identical before and after all 5 tests.
        current_control = self._snapshot_control_state()
        self.assertEqual(current_control, self.control_baseline)


if __name__ == "__main__":
    unittest.main()
