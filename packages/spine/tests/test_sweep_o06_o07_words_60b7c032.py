"""Independent UX baseline witness for O06 and O07 on main@60b7c032.

Connected live evidence across real PG18 (`spine_app` non-superuser /
non-bypassrls + FORCE RLS verified), local synthetic RFC-3161 TSA, loopback
uvicorn + temp-built Vite SPA (from worktree `web/` into `/tmp`), and headless
Google Chrome 159 via `--remote-debugging-pipe` with process-group teardown.

Delivery is strictly disabled throughout (`adapter=None, email_adapter=None` on
every `worker.beat`; zero dispatch/send runs; zero `spine.delivery_projections`
rows across all 5 tests; zero live destinations). Fictional data only
(`@example.edu` emails and dialable fictional phones `+12015550171`..`+12015550179`).
"""
from __future__ import annotations

import contextlib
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

from packages.spine import worker as spine_worker  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.notify.compose import (  # noqa: E402
    APPROVER_AUTHORITY_MESSAGE,
    STALE_REVIEW_MESSAGE,
)
from packages.spine.notify.draft import _assess, assess_and_draft  # noqa: E402
from packages.spine.notify.reassess import reassess_notice  # noqa: E402
from packages.spine.notify.templates import render_body  # noqa: E402
from packages.spine.proof.export import read_export  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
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
APP_ROLE_PW = "o06-o07-words-app-pass"
SESSION_SECRET = "o06-o07-words-session-secret-60b7c032"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SHARED_NODE_MODULES = Path("/tmp/ux-review-ws/repo/web/node_modules")

# Dialable fictional numbers (+12015550171..+12015550179) and @example.edu only.
PHONES = {
    "p1": "+12015550171",
    "p2": "+12015550172",
    "p3": "+12015550173",
    "p4": "+12015550174",
    "p5": "+12015550175",
    "p6": "+12015550176",
    "p7": "+12015550177",
    "p8": "+12015550178",
    "ctrl": "+12015550179",
}

CORE_RLS_TABLES = (
    "cards",
    "notices",
    "approvals",
    "impact_snapshots",
    "delivery_projections",
    "event_staging",
    "events",
    "operators",
    "operator_roles",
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
        self._profile_dir = tempfile.mkdtemp(prefix="o06-o07-chrome-")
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

        # Reserve FDs 3 and 4 while spawning so Python's internal errpipe never
        # collides with them; rely on PEP 446 O_CLOEXEC to close all other FDs
        # on exec while preexec_fn makes only dup2'd FDs 3 and 4 inheritable.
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
            target=self._read_loop, name="chrome-cdp-reader", daemon=True
        )
        self._reader_thread.start()
        self._stderr_thread = threading.Thread(
            target=self._drain_stderr, name="chrome-stderr", daemon=True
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
        except OSError:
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
              cwa: document.querySelector("section[aria-label='Card work actions']")?.innerText || '',
              cna: document.querySelector("section[aria-label='Card and notice actions']")?.innerText || '',
              bodyHead: (document.body ? document.body.innerText : '').slice(0, 600),
            };
            """
        )
        raise AssertionError(
            f"Timed out after {timeout}s waiting for {desc} "
            f"(expr={js_expr!r}, last={last_val!r}).\n"
            f"CaseRoom:\n{diag['caseroom'][:800]}\n"
            f"CardWorkActions:\n{diag['cwa'][:800]}\n"
            f"CardNoticeActions:\n{diag['cna'][:600]}"
        )

    def sign_in(self, base_url: str, handle: str, password: str = PW, *, card_id: str | None = None) -> None:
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
            el.scrollIntoView({{block: 'center'}});
            el.focus();
            const setter = Object.getOwnPropertyDescriptor(
              window.HTMLSelectElement.prototype, 'value'
            ).set;
            setter.call(el, {json.dumps(value)});
            el.dispatchEvent(new Event('input', {{ bubbles: true }}));
            el.dispatchEvent(new Event('change', {{ bubbles: true }}));
            return el.value === {json.dumps(value)};
            """
        )
        if not ok:
            raise AssertionError(f"Failed to set select {selector!r} = {value!r}")

    def _stable_center(self, selector: str, *, require_enabled: bool = False) -> tuple[float, float]:
        """Scroll `selector` into view and wait until its rect stops shifting."""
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

    def hold_button(self, selector: str, *, hold_seconds: float = 1.05) -> None:
        """Perform a real pointer hold (>= 900ms) on a `.signhold` control."""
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

    def open_card_notice_actions(self) -> None:
        self.wait_for(
            "document.querySelector(\"section[aria-label='Card and notice actions'] details summary\") !== null",
            desc="CardNoticeActions summary",
        )
        for _ in range(3):
            is_open = self.eval(
                "return Boolean(document.querySelector(\"section[aria-label='Card and notice actions'] details\")?.open);"
            )
            if is_open:
                break
            self.click("section[aria-label='Card and notice actions'] details summary")
            deadline = time.monotonic() + 1.5
            while time.monotonic() < deadline:
                if self.eval(
                    "return Boolean(document.querySelector(\"section[aria-label='Card and notice actions'] details\")?.open);"
                ):
                    break
                time.sleep(0.05)
        self.wait_for(
            "Boolean(document.querySelector(\"section[aria-label='Card and notice actions'] details\")?.open) "
            "&& document.querySelector(\"section[aria-label='Draft instruction line']\") !== null",
            desc="CardNoticeActions expanded",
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
            (e.get("params", {}).get("response", {}).get("status"),
             e.get("params", {}).get("response", {}).get("url"))
            for e in self.browser.events_for(self.session_id, "Network.responseReceived")
        ]
        dom_diag = self.eval(
            """
            const btn = document.querySelector('section.caseroom .theact:not(.refuseact) button.signhold');
            const inp = document.querySelector("section.caseroom .theact:not(.refuseact) input.reasonin");
            return {
              btnDisabled: btn ? btn.disabled : null,
              btnClass: btn ? btn.className : null,
              btnRect: btn ? btn.getBoundingClientRect().toJSON() : null,
              inpVal: inp ? inp.value : null,
              confirmStep: document.querySelector('section.caseroom .confirmstep')?.innerText || null,
              refused: document.querySelector('section.caseroom p.refused')?.innerText || null,
              caseroom: (document.querySelector('section.caseroom')?.innerText || '').slice(0, 600),
            };
            """
        )
        raise AssertionError(
            f"Timed out waiting for network response containing {url_substring!r} "
            f"(status={status}). Seen: {seen[-15:]}\nDOM diag: {dom_diag}"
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
    """Build the worktree's Vite SPA into `/tmp` using shared node_modules without
    leaving any file or symlink inside the worktree."""
    if not SHARED_NODE_MODULES.is_dir():
        raise RuntimeError(f"Shared node_modules absent at {SHARED_NODE_MODULES}")
    tmp_root = Path(tempfile.mkdtemp(prefix="o06-o07-spa-"))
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


class SweepO06O07WordsTest(unittest.TestCase):
    """Independent baseline evidence for O06 and O07 (zero verdicts, delivery disabled)."""

    @classmethod
    def setUpClass(cls) -> None:
        worker_num = int(os.environ.get("SPINE_TEST_WORKER", "0"))
        if worker_num <= 0:
            raise RuntimeError(
                "SPINE_TEST_WORKER must be > 0 (e.g. SPINE_TEST_WORKER=5879) "
                "so this witness runs on an isolated PG18 container."
            )
        cls.worker_num = worker_num
        cls._prev_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        cls._spa_tmp: Path | None = None
        cls._tsa_dir: str | None = None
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

            cls.app_dsn = (
                f"postgresql://spine_app:{APP_ROLE_PW}@127.0.0.1:{db_util.PORT}/postgres"
            )
            os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
            os.environ["SPINE_TENANT_ID"] = T1
            os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET

            # Verify live FORCE RLS isolation under spine_app.
            with psycopg.connect(cls.app_dsn, autocommit=True) as foreign_conn:
                with foreign_conn.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (OTHER_TENANT,))
                    cur.execute("SELECT count(*) FROM spine.operators")
                    if cur.fetchone()[0] != 0:
                        raise AssertionError("FORCE RLS did not hide operators from foreign tenant")

            cls.conn = psycopg.connect(cls.app_dsn, autocommit=True)
            with cls.conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute("SELECT now() - interval '2 hours'")
                cls.now = cur.fetchone()[0].astimezone(timezone.utc)

            # Local synthetic RFC-3161 TSA.
            cls._tsa_dir = tempfile.mkdtemp(prefix="o06-o07-tsa-")
            local_tsa._generate_local_tsa(cls._tsa_dir)
            cls.tsa_signer = anchor.local_tsa_signer(cls._tsa_dir)
            cls.trusted_ca_pem = (Path(cls._tsa_dir) / "ca.crt").read_bytes()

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
                name="o06-o07-uvicorn",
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

            # Seed fictional campus spaces and residents in meridian-ridge-graph/v0.
            cls._seed_spaces_and_people()

            # Create untouched control card ("Meridian Control Annex") + baseline snapshot.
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
        # Restore spine_app NOLOGIN so DB cluster fingerprint stays clean.
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as admin:
                with admin.cursor() as cur:
                    cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        except Exception:  # noqa: BLE001
            pass
        db_util.stop_db()
        for k, v in getattr(cls, "_prev_env", {}).items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    @classmethod
    def _seed_spaces_and_people(cls) -> None:
        """Seed isolated Aspen sub-spaces (covered by both ops-lead's bldg-aspen
        grant and dean-rivera's campus-wide grant) plus Meridian Control Annex."""
        spaces = [
            ("space-meridian-control-annex", "Meridian Control Annex", "zone-north"),
            ("space-aspen-o06-2a", "Aspen East Study", "bldg-aspen"),
            ("space-aspen-o06-2a-clean", "Aspen East Reading Room", "bldg-aspen"),
            ("space-aspen-o06-2b", "Aspen South Lab", "bldg-aspen"),
            ("space-aspen-o07-3a", "Aspen North Studio", "bldg-aspen"),
            ("space-aspen-o07-3b", "Aspen West Seminar", "bldg-aspen"),
            ("space-aspen-o07-3c", "Aspen Central Alcove", "bldg-aspen"),
            ("space-aspen-o07-4", "Aspen Mezzanine", "bldg-aspen"),
            ("space-aspen-o07-5", "Aspen Commons", "bldg-aspen"),
        ]
        prov = json.dumps({"source_document": "meridian-o06-o07-fixture.pdf", "page": 1})
        with cls.conn.cursor() as cur:
            for node_id, label, parent in spaces:
                cur.execute(
                    "INSERT INTO spine.graph_nodes "
                    "(tenant_id, release_id, ontology_release, node_id, node_type, "
                    " label, epistemic_class, provenance, attrs) "
                    "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', %s::jsonb, '{}'::jsonb)",
                    (T1, GRAPH_RELEASE, ONTOLOGY_RELEASE, node_id, label, prov),
                )
                cur.execute(
                    "INSERT INTO spine.graph_edges "
                    "(tenant_id, release_id, ontology_release, edge_type, "
                    " src_node, dst_node, epistemic_class, provenance, attrs) "
                    "VALUES (%s, %s, %s, 'contains', %s, %s, 'asserted_fact', %s::jsonb, '{}'::jsonb)",
                    (T1, GRAPH_RELEASE, ONTOLOGY_RELEASE, parent, node_id, prov),
                )

            # Residents for Test 1 (existing seeded entr-aspen-west) and all spaces.
            cls._add_resident_cur(cur, "m-aspen-1", "entr-aspen-west", PHONES["p1"], "m.aspen1@example.edu")
            cls._add_resident_cur(cur, "m-aspen-2", "entr-aspen-west", PHONES["p2"], "m.aspen2@example.edu")

            cls._add_resident_cur(cur, "m-2a-1", "space-aspen-o06-2a", PHONES["p3"], "m.2a1@example.edu")
            cls._add_resident_cur(cur, "m-2a-2", "space-aspen-o06-2a", PHONES["p4"], "m.2a2@example.edu")
            cls._add_resident_cur(cur, "m-2ac-1", "space-aspen-o06-2a-clean", PHONES["p3"], "m.2ac1@example.edu")
            cls._add_resident_cur(cur, "m-2ac-2", "space-aspen-o06-2a-clean", PHONES["p4"], "m.2ac2@example.edu")

            cls._add_resident_cur(cur, "m-lab-a", "space-aspen-o06-2b", PHONES["p3"], "m.laba@example.edu")
            cls._add_resident_cur(cur, "m-lab-b", "space-aspen-o06-2b", PHONES["p4"], "m.labb@example.edu")

            for tag, space in (
                ("3a", "space-aspen-o07-3a"),
                ("3b", "space-aspen-o07-3b"),
                ("3c", "space-aspen-o07-3c"),
                ("5", "space-aspen-o07-5"),
            ):
                cls._add_resident_cur(cur, f"m-{tag}-1", space, PHONES["p1"], f"m.{tag}1@example.edu")
                cls._add_resident_cur(cur, f"m-{tag}-2", space, PHONES["p2"], f"m.{tag}2@example.edu")

            cls._add_resident_cur(cur, "m-mezz-a", "space-aspen-o07-4", PHONES["p6"], "m.mezza@example.edu")
            cls._add_resident_cur(cur, "m-mezz-b", "space-aspen-o07-4", PHONES["p7"], "m.mezzb@example.edu")

            cls._add_resident_cur(
                cur,
                "ctrl-resident-1",
                "space-meridian-control-annex",
                PHONES["ctrl"],
                "ctrl.resident1@example.edu",
            )

    @classmethod
    def _add_resident_cur(
        cls, cur, member_ref: str, entity_ref: str, phone: str, email: str
    ) -> None:
        cur.execute(
            "INSERT INTO spine.memberships "
            "(tenant_id, member_ref, entity_ref, relation, valid_from, source, as_of, mirrored_at) "
            "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
            (T1, member_ref, entity_ref, cls.now - timedelta(days=30), cls.now - timedelta(hours=1), cls.now),
        )
        cur.execute(
            "INSERT INTO spine.member_contacts "
            "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
            "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
            (T1, member_ref, phone, cls.now - timedelta(hours=1), cls.now),
        )
        cur.execute(
            "INSERT INTO spine.member_contacts "
            "(tenant_id, member_ref, channel, endpoint, source, as_of, mirrored_at) "
            "VALUES (%s, %s, 'email', %s, 'sis.contacts', %s, %s)",
            (T1, member_ref, email, cls.now - timedelta(hours=1), cls.now),
        )

    @classmethod
    def _seed_control_card(cls) -> None:
        """Create and snapshot an untouched control card + draft notice."""
        with httpx.Client(base_url=cls.base_url, timeout=15.0) as client:
            r = client.post(
                "/api/reports",
                json={
                    "content_text": "Meridian Control Annex lobby lighting flicker reported for control check.",
                    "reporter_ref": "ctrl.reporter@example.edu",
                },
            )
            if r.status_code != 200:
                raise AssertionError(f"Control card report failed: {r.status_code} {r.text}")
            cls.control_card_id = r.json()["card_id"]

        # Move control card to active and draft one routine notice (zero delivery).
        with cls.conn.cursor() as cur:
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
            entities=["space-meridian-control-annex"],
            owner_ref="seat-doors-access",
            now=cls.now,
            urgency="routine",
        )
        cls.control_notice_id = drafted["notice_id"]
        # Run two quiescent beats so the control card's initial workorder.drafted
        # event is staged (beat 1) and folded (beat 2) before recording baseline.
        cls._run_beat_no_delivery()
        cls._run_beat_no_delivery()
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
                "SELECT snapshot_id::text, recipient_count, criteria_version "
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
            "snapshots": snapshots,
            "approvals": approvals,
            "deliveries": deliveries,
            "events": events,
            "staging": staging,
        }

    @classmethod
    def _run_beat_no_delivery(cls, *, window_at=None, now: datetime | None = None) -> dict[str, Any]:
        """Run one real worker.beat with AI and delivery strictly disabled."""
        out = spine_worker.beat(
            cls.conn,
            tenant_id=T1,
            adapter=None,
            email_adapter=None,
            understanding=None,
            sign=cls.tsa_signer,
            trusted_ca_pem=cls.trusted_ca_pem,
            window_at=window_at,
            now=cls.now if now is None else now,
        )
        if "unconfigured" not in out.get("dispatch", {}):
            raise AssertionError(f"Delivery must stay disabled: {out.get('dispatch')}")
        if "unconfigured" not in out.get("understanding", {}):
            raise AssertionError(f"AI understanding must stay disabled: {out.get('understanding')}")
        return out

    def _assert_zero_deliveries(self) -> None:
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.delivery_projections")
            total = cur.fetchone()[0]
        self.assertEqual(total, 0, f"Expected 0 delivery_projections rows, found {total}")

    @contextlib.contextmanager
    def _api_client(self, handle: str | None = None):
        with httpx.Client(base_url=self.base_url, timeout=15.0) as client:
            if handle is not None:
                r = client.post(
                    "/api/console/session/login",
                    json={"handle": handle, "password": PW},
                )
                self.assertEqual(
                    r.status_code, 200, f"Login failed for {handle}: {r.text}"
                )
            yield client

    def _create_active_draft_card(
        self,
        *,
        space: str,
        report_text: str,
        reporter_email: str,
        urgency: str = "urgent",
    ) -> tuple[str, str, str]:
        """Create a real report card, move to active, and draft a notice on `space`."""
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
        with self.conn.cursor() as cur:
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
            self.conn,
            tenant_id=T1,
            card_id=card_id,
            entities=[space],
            owner_ref="seat-doors-access",
            now=self.now,
            urgency=urgency,
        )
        self.assertEqual(drafted["recipient_count"], 2)
        self._run_beat_no_delivery()
        return card_id, drafted["notice_id"], drafted["snapshot_id"]

    # ── TEST 1 ──────────────────────────────────────────────────────────────

    def test_1_prepare_without_ai_and_four_way_distinction(self) -> None:
        """Non-AI preparation from POST /api/reports through live Chrome 159
        CardWorkActions + worker._route_ratified + CardNoticeActions, and live
        4-way distinction (saved instruction / rendered words / audience
        evidence / exact signed passage) plus v1 vs v2 template boundary."""
        # 1. File a real fictional member report (POST /api/reports).
        with self._api_client() as anon:
            rep = anon.post(
                "/api/reports",
                json={
                    "content_text": (
                        "Aspen west entrance exterior door opener jammed closed "
                        "since morning delivery."
                    ),
                    "reporter_ref": "r.hall@example.edu",
                },
            )
            self.assertEqual(rep.status_code, 200, rep.text)
            card_id = rep.json()["card_id"]

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], "received")

        # 2. With AI unavailable (understanding=None), worker.beat leaves the
        # card in 'received' and POST /ratify refuses 409 (proving the
        # service/worker vs ordinary UI boundary).
        beat0 = self._run_beat_no_delivery(window_at=lambda _n: "business_hours")
        self.assertIn("unconfigured", beat0["understanding"])
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], "received")
            cur.execute(
                "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        with self._api_client("ops-lead") as ops_http:
            r409 = ops_http.post(
                f"/api/console/cards/{card_id}/ratify",
                json={
                    "issue_class": "access.entrance",
                    "entity_ref": "entr-aspen-west",
                    "urgency": "urgent",
                    "safety_adjacent": False,
                    "reason": "Testing ratify boundary while card is received.",
                },
            )
            self.assertEqual(r409.status_code, 409, r409.text)
            self.assertIn("'received'", r409.json()["detail"])

        # 3. Park at triage_review via the real breaker-open abstain fallback
        # path (enter_understanding + _seal_pipeline), still 0 AI runs.
        enter_understanding(self.conn, tenant_id=T1, card_id=card_id)
        _seal_pipeline(
            self.conn,
            T1,
            card_id,
            "understand.pipeline_degraded",
            ["u1", "u2", "u3", "u4", "u5", "u6", "u7", "u8"],
            ["breaker_open"],
            gated=False,
            route="triage_review",
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], "triage_review")
            cur.execute(
                "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s",
                (T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], 0)

        # 4. Live Chrome 159: ops-lead uses CardWorkActions ("Ratify triage").
        page = self.browser.new_isolated_page()
        try:
            page.sign_in(self.base_url, "ops-lead", card_id=card_id)
            page.wait_for(
                "(document.querySelector(\"section[aria-label='Card work actions']\")?.innerText || '')"
                ".includes('No work orders recorded on this card.') "
                "&& document.querySelector('section.ledgrid .lentry') !== null",
                desc="CardWorkActions and Ledger settled",
            )
            page.set_select("section[aria-label='Card work actions'] select[id$='-cwa-ratify-class']", "access.entrance")
            page.set_input("section[aria-label='Card work actions'] input[id$='-cwa-ratify-entity']", "entr-aspen-west")
            page.set_select("section[aria-label='Card work actions'] select[id$='-cwa-ratify-urgency']", "urgent")
            page.set_select("section[aria-label='Card work actions'] select[id$='-cwa-ratify-safety']", "no")
            page.set_input(
                "section[aria-label='Card work actions'] input[id$='-cwa-ratify-reason']",
                "Manual triage during AI outage: Aspen west entrance door jammed.",
            )
            page.browser.clear_events(page.session_id)
            page.hold_button("section[aria-label='Card work actions'] button[id$='-cwa-ratify-act']")
            page.wait_for_network_response(f"/api/console/cards/{card_id}/ratify", status=200)
            page.wait_for(
                f"(document.querySelector(\"section[aria-label='Card work actions']\")?.innerText || '')"
                f".includes('Triage ratified on card {card_id}')",
                desc="ratification confirmed in CardWorkActions",
            )

            # 5. Run worker.beat(..., understanding=None, adapter=None, email_adapter=None)
            # so chain folds claim.ratified and _route_ratified deterministically routes
            # and drafts a notice-templates/v2 notice with 0 AI calls and 0 deliveries.
            beat1 = self._run_beat_no_delivery(window_at=lambda _n: "business_hours")
            self.assertEqual(beat1["ratified"]["routed"], 1, beat1["ratified"])
            self.assertEqual(beat1["ratified"]["drafted"], 1, beat1["ratified"])
            self.assertEqual(beat1["ratified"]["failures"], [], beat1["ratified"])

            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_id),
                )
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute(
                    "SELECT notice_id::text, state, owner_ref, urgency, "
                    "       template_release, template_id, template_slots, instruction, approval_id "
                    "FROM spine.notices WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_id),
                )
                nrow = cur.fetchone()
                self.assertIsNotNone(nrow)
                (
                    notice_id,
                    nstate,
                    owner_ref,
                    nurg,
                    tpl_rel,
                    tpl_id,
                    tpl_slots,
                    ninst,
                    nappr,
                ) = nrow
                self.assertEqual(nstate, "draft")
                self.assertEqual(owner_ref, "seat-doors-access")
                self.assertEqual(nurg, "urgent")
                self.assertEqual(tpl_rel, "notice-templates/v2")
                self.assertEqual(tpl_id, "ordinary.urgent")
                self.assertEqual(tpl_slots["place"], "Aspen west entrance")
                self.assertIsNone(ninst)
                self.assertIsNone(nappr)

                cur.execute(
                    "SELECT snapshot_id::text, recipient_count, criteria_version, "
                    "       inclusion_traces, seeds "
                    "FROM spine.impact_snapshots WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY created_at DESC LIMIT 1",
                    (T1, card_id),
                )
                snap_id, snap_count, snap_crit_ver, snap_traces, snap_seeds = cur.fetchone()
                self.assertEqual(snap_count, 2)
                self.assertEqual(snap_crit_ver, "criteria/v1")
                self.assertEqual(len(snap_traces), 2)
                self.assertEqual(snap_seeds, ["entr-aspen-west"])

            # 6. Reload tab to view newly drafted notice in CaseRoom, then use live
            # Chrome CardNoticeActions to save instruction V1 and verify
            # markCaseRoomActed() refreshes CaseRoom in the SAME tab without reload.
            page.goto(f"{self.base_url}/console?card={card_id}")
            page.wait_for(
                "document.querySelector('section.caseroom .draftwell') !== null",
                desc="CaseRoom draftwell rendered before V1",
            )
            body_before_v1 = page.eval(
                "return document.querySelector('section.caseroom .draftwell')?.textContent || '';"
            )
            inst_v1 = "Use the north courtyard ramp until Aspen west doors reopen."
            self.assertNotIn(inst_v1, body_before_v1)

            page.open_card_notice_actions()
            page.set_input(f"#cna-inst-line-{notice_id}", inst_v1)
            page.hold_button(f"#cna-inst-save-{notice_id}")

            # Same-tab refresh via markCaseRoomActed() updates CaseRoom .draftwell
            # with NO page navigation!
            page.wait_for(
                f"(document.querySelector('section.caseroom .draftwell')?.textContent || '')"
                f".includes({json.dumps(inst_v1)})",
                desc="CaseRoom .draftwell auto-refreshed with V1 via markCaseRoomActed()",
            )

            # 7. Empirically prove the 4-way distinction across DB, API, and Chrome DOM.
            with self._api_client("ops-lead") as ops_http:
                api_notices = ops_http.get(f"/api/console/cards/{card_id}/notices")
                self.assertEqual(api_notices.status_code, 200, api_notices.text)
                notice_json = api_notices.json()["notices"][0]

            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT instruction FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                    (T1, notice_id),
                )
                db_instruction = cur.fetchone()[0]
                cur.execute(
                    "SELECT count(*) FROM spine.approvals WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_id),
                )
                db_approvals_before_sign = cur.fetchone()[0]

            # (a) Saved instruction: spine.notices.instruction / words.instruction
            self.assertEqual(db_instruction, inst_v1)
            self.assertEqual(notice_json["words"]["instruction"], inst_v1)

            # (b) Rendered outgoing words: words.source == 'notice_columns',
            # merging template + instruction + " "
            expected_rendered = render_body(self.conn, tenant_id=T1, notice_id=notice_id)
            self.assertEqual(notice_json["words"]["source"], "notice_columns")
            self.assertEqual(notice_json["words"]["body"], expected_rendered)
            self.assertIn(f"{inst_v1} Open the link in this message", expected_rendered)
            self.assertIsNotNone(notice_json["rendering_hash"])
            rendering_hash_v1 = notice_json["rendering_hash"]

            # Inspect live Chrome DOM for all 4 layers before signing:
            caseroom_text = page.eval(
                "return document.querySelector('section.caseroom')?.innerText || '';"
            )
            draftwell_text = page.eval(
                "return document.querySelector('section.caseroom .draftwell')?.textContent || '';"
            )
            cna_text = page.eval(
                "return document.querySelector(\"section[aria-label='Card and notice actions']\")?.innerText || '';"
            )

            # (a) Saved instruction is labeled separately ONLY inside CardNoticeActions
            # ("Current instruction: ..."), never labeled separately in CaseRoom.
            self.assertIn(f"Current instruction: {inst_v1}", cna_text)
            self.assertNotIn("Current instruction:", caseroom_text)

            # (b) Rendered outgoing words appear in CaseRoom SignPanel .draftwell in typographic quotes.
            self.assertEqual(draftwell_text, f"\u201c{expected_rendered}\u201d")

            # (c) Audience evidence: DB has snapshot_id, recipient_count=2,
            # criteria_version='criteria/v1', inclusion_traces; rendering_artifact has
            # criteria_trace + sample_suppressed='below_k'; yet CaseRoom DOM shows ONLY
            # recipient_count ("2 people in the bound audience" / "2 phones will ring.")
            # and omits criteria_trace, snapshot_id, sample, criteria_version, rendering_hash.
            self.assertIn("2 people in the bound audience", caseroom_text)
            self.assertIn("2 phones will ring.", caseroom_text)
            for omitted in (
                snap_id,
                snap_crit_ver,
                "criteria_trace",
                "below_k",
                rendering_hash_v1,
                rendering_hash_v1[:12],
            ):
                self.assertNotIn(omitted, caseroom_text)

            # (d) Exact signed passage: absent before signing (0 approvals; Triad states unsigned).
            self.assertEqual(db_approvals_before_sign, 0)
            self.assertIsNone(notice_json["approval"])
            self.assertIn("not yet — no human has signed this notice", caseroom_text)

            # Verify notice-templates/v1 vs v2 instruction boundary on a scratch check:
            # v2 declares 'instruction' in slots; v1 omits 'instruction' from slots & body.
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT release_id, slots, body FROM spine.notice_templates "
                    "WHERE template_id = 'ordinary.urgent' "
                    "  AND release_id IN ('notice-templates/v1', 'notice-templates/v2') "
                    "ORDER BY release_id"
                )
                tpl_rows = {rel: (slots, body) for rel, slots, body in cur.fetchall()}
            self.assertNotIn("instruction", tpl_rows["notice-templates/v1"][0])
            self.assertNotIn("{instruction}", tpl_rows["notice-templates/v1"][1])
            self.assertIn("instruction", tpl_rows["notice-templates/v2"][0])
            self.assertIn("{instruction}", tpl_rows["notice-templates/v2"][1])
        finally:
            page.close()
        self._assert_zero_deliveries()

    # ── TEST 2 ──────────────────────────────────────────────────────────────

    def test_2_same_count_change_during_open_review_and_stale_refusal(self) -> None:
        """Both same-count mid-review mutations while Operator 1 has CaseRoom open:
        (A) Instruction edit V1 -> V2 in a second operator tab (same count = 2),
            409 stale refusal, silent .draftwell swap, preserved V1 reason, and
            both unedited V1-reason sealing and clean revised V2-reason sealing.
        (B) Equal-count audience member swap (2 -> 2 DIFFERENT people, identical
            words), 409 stale refusal, and 100% visually identical CaseRoom DOM."""
        # ── Part (A): Instruction edit during open review (same count = 2) ──
        card_2a, notice_2a, _snap_2a = self._create_active_draft_card(
            space="space-aspen-o06-2a",
            report_text="Aspen East Study HVAC damper stuck during afternoon session.",
            reporter_email="s.patel@example.edu",
        )
        inst_v1 = "Move study groups to Aspen lobby until east vent clears."
        inst_v2 = "Relocate all classes to Cedar Library south wing until 18:00."
        v1_specific_reason = "Verified Aspen lobby relocation (V1 wording) for east study."

        with self._api_client("ops-lead") as ops_http:
            r_v1 = ops_http.post(
                f"/api/console/notices/{notice_2a}/instruction",
                json={"line": inst_v1},
            )
            self.assertEqual(r_v1.status_code, 200, r_v1.text)
            n_v1 = ops_http.get(f"/api/console/cards/{card_2a}/notices").json()["notices"][0]
            hash_v1 = n_v1["rendering_hash"]
            body_v1 = n_v1["words"]["body"]
            self.assertIsNotNone(hash_v1)
            self.assertIn(inst_v1, body_v1)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
                (T1, card_2a),
            )
            staging_before_edit = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.events WHERE tenant_id = %s AND card_id = %s",
                (T1, card_2a),
            )
            events_before_edit = cur.fetchone()[0]

        tab1 = self.browser.new_isolated_page()
        tab2 = self.browser.new_isolated_page()
        try:
            # Operator 1 (ops-lead) opens CaseRoom on V1 and types V1-specific reason.
            tab1.sign_in(self.base_url, "ops-lead", card_id=card_2a)
            tab1.wait_for(
                f"(document.querySelector('section.caseroom .draftwell')?.textContent || '')"
                f".includes({json.dumps(inst_v1)})",
                desc="Tab 1 CaseRoom showing V1",
            )
            tab1.set_input(f"#why-{notice_2a}", v1_specific_reason)

            # Operator 2 (dean-rivera) updates instruction V1 -> V2 in live Chrome Tab 2.
            tab2.sign_in(self.base_url, "dean-rivera", card_id=card_2a)
            tab2.open_card_notice_actions()
            tab2.set_input(f"#cna-inst-line-{notice_2a}", inst_v2)
            tab2.hold_button(f"#cna-inst-save-{notice_2a}")
            tab2.wait_for(
                f"(document.querySelector('section.caseroom .draftwell')?.textContent || '')"
                f".includes({json.dumps(inst_v2)})",
                desc="Tab 2 updated instruction V1 -> V2",
            )

            # Prove V1 -> V2 mutated spine.notices.instruction in place with ZERO staged/folded event
            # and ZERO history of V1 anywhere in event_staging or events.
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT instruction FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                    (T1, notice_2a),
                )
                self.assertEqual(cur.fetchone()[0], inst_v2)
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_2a),
                )
                self.assertEqual(cur.fetchone()[0], staging_before_edit)
                cur.execute(
                    "SELECT count(*) FROM spine.events WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_2a),
                )
                self.assertEqual(cur.fetchone()[0], events_before_edit)
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s AND payload::text LIKE %s",
                    (T1, card_2a, f"%{inst_v1}%"),
                )
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute(
                    "SELECT count(*) FROM spine.events "
                    "WHERE tenant_id = %s AND card_id = %s AND payload::text LIKE %s",
                    (T1, card_2a, f"%{inst_v1}%"),
                )
                self.assertEqual(cur.fetchone()[0], 0)

            # Operator 1 holds-to-sign on stale V1 rendering_hash.
            tab1.browser.clear_events(tab1.session_id)
            tab1.hold_button("section.caseroom .theact:not(.refuseact) button.signhold")
            approve_409 = tab1.wait_for_network_response(
                f"/api/console/notices/{notice_2a}/approve", status=409
            )
            self.assertEqual(approve_409["status"], 409)

            # Wait for onRefresh?.() to swap .draftwell to V2 and display STALE_REVIEW_MESSAGE.
            tab1.wait_for(
                f"(document.querySelector('section.caseroom .draftwell')?.textContent || '')"
                f".includes({json.dumps(inst_v2)}) "
                "&& (document.querySelector('section.caseroom .theact:not(.refuseact) p.refused')?.textContent || '').length > 0",
                desc="Tab 1 refreshed to V2 with stale 409 refusal banner",
            )

            # Verify zero approval written on 409.
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT count(*) FROM spine.approvals WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_2a),
                )
                self.assertEqual(cur.fetchone()[0], 0)

            # Capture exact DOM immediately after 409 refresh.
            refused_text = tab1.eval(
                "return document.querySelector('section.caseroom .theact:not(.refuseact) p.refused')?.textContent || '';"
            )
            preserved_reason = tab1.eval(
                f"return document.querySelector('#why-{notice_2a}')?.value || '';"
            )
            swapped_draftwell = tab1.eval(
                "return document.querySelector('section.caseroom .draftwell')?.textContent || '';"
            )
            caseroom_after_409 = tab1.eval(
                "return document.querySelector('section.caseroom')?.innerText || '';"
            )
            self.assertEqual(refused_text, STALE_REVIEW_MESSAGE)
            self.assertEqual(preserved_reason, v1_specific_reason)
            self.assertIn(inst_v2, swapped_draftwell)
            self.assertNotIn(inst_v1, swapped_draftwell)
            # Zero diff, zero version indicator, zero author (dean-rivera) in CaseRoom.
            self.assertNotIn("dean-rivera", caseroom_after_409)
            self.assertNotIn("Dean Rivera", caseroom_after_409)
            self.assertNotIn(inst_v1, caseroom_after_409)

            # Prove that if Operator 1 holds-to-sign again WITHOUT manually rewriting
            # #why-{notice_2a}, V1's verbatim reason is accepted and sealed onto V2's approval (200 OK).
            tab1.browser.clear_events(tab1.session_id)
            tab1.hold_button("section.caseroom .theact:not(.refuseact) button.signhold")
            approve_200 = tab1.wait_for_network_response(
                f"/api/console/notices/{notice_2a}/approve", status=200
            )
            self.assertEqual(approve_200["status"], 200)
            tab1.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').toLowerCase().includes('signed, not yet sent')",
                desc="notice_2a transitioned to signed, not yet sent",
            )
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT a.approver_ref, a.reason, a.artifact->>'instruction', "
                    "       a.artifact->>'rendered_body', encode(a.rendering_hash, 'hex') "
                    "FROM spine.notices n "
                    "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                    "WHERE n.tenant_id = %s AND n.notice_id = %s",
                    (T1, notice_2a),
                )
                approver, sealed_reason, sealed_inst, sealed_body, sealed_hash = cur.fetchone()
            self.assertEqual(approver, "ops-lead")
            self.assertEqual(sealed_reason, v1_specific_reason)
            self.assertEqual(sealed_inst, inst_v2)
            self.assertIn(inst_v2, sealed_body)
            self.assertNotEqual(sealed_hash, hash_v1)

            # Clean revised V2 reason sequence on a separate draft: edit V1 -> V2 mid-review,
            # take 409, manually rewrite #why to a V2-specific reason, then approve 200 OK.
            card_2ac, notice_2ac, _ = self._create_active_draft_card(
                space="space-aspen-o06-2a-clean",
                report_text="Aspen East Reading Room door closer sticking on exit.",
                reporter_email="k.okafor@example.edu",
            )
            with self._api_client("ops-lead") as ops_http:
                self.assertEqual(
                    ops_http.post(
                        f"/api/console/notices/{notice_2ac}/instruction",
                        json={"line": inst_v1},
                    ).status_code,
                    200,
                )
            tab1.goto(f"{self.base_url}/console?card={card_2ac}")
            tab1.wait_for(
                f"(document.querySelector('section.caseroom .draftwell')?.textContent || '')"
                f".includes({json.dumps(inst_v1)})",
                desc="Tab 1 showing clean-sequence V1",
            )
            tab1.set_input(f"#why-{notice_2ac}", v1_specific_reason)
            with self._api_client("dean-rivera") as dean_http:
                self.assertEqual(
                    dean_http.post(
                        f"/api/console/notices/{notice_2ac}/instruction",
                        json={"line": inst_v2},
                    ).status_code,
                    200,
                )
            tab1.browser.clear_events(tab1.session_id)
            tab1.hold_button("section.caseroom .theact:not(.refuseact) button.signhold")
            tab1.wait_for_network_response(
                f"/api/console/notices/{notice_2ac}/approve", status=409
            )
            tab1.wait_for(
                f"(document.querySelector('section.caseroom .draftwell')?.textContent || '')"
                f".includes({json.dumps(inst_v2)}) "
                "&& (document.querySelector('section.caseroom .theact:not(.refuseact) p.refused')?.textContent || '').length > 0",
                desc="Tab 1 clean sequence refreshed to V2 with stale banner",
            )
            revised_v2_reason = "Verified Cedar Library south wing relocation."
            tab1.set_input(f"#why-{notice_2ac}", revised_v2_reason)
            tab1.wait_for(
                "document.querySelector('section.caseroom .theact:not(.refuseact) p.refused') === null "
                "&& !document.querySelector('section.caseroom .theact:not(.refuseact) button.signhold')?.disabled",
                desc="Tab 1 clean sequence ready after rewriting reason",
            )
            time.sleep(0.1)
            tab1.browser.clear_events(tab1.session_id)
            tab1.hold_button("section.caseroom .theact:not(.refuseact) button.signhold")
            tab1.wait_for_network_response(
                f"/api/console/notices/{notice_2ac}/approve", status=200
            )
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT a.reason, a.artifact->>'instruction' "
                    "FROM spine.notices n "
                    "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                    "WHERE n.tenant_id = %s AND n.notice_id = %s",
                    (T1, notice_2ac),
                )
                clean_reason, clean_inst = cur.fetchone()
            self.assertEqual(clean_reason, revised_v2_reason)
            self.assertEqual(clean_inst, inst_v2)

            # ── Part (B): Equal-count audience member swap during open review ──
            # 2 people (m-lab-a, m-lab-b) -> 2 DIFFERENT people (m-lab-a, m-lab-c),
            # identical recipient_count = 2, identical words.body.
            card_2b, notice_2b, snap_2b_1 = self._create_active_draft_card(
                space="space-aspen-o06-2b",
                report_text="Aspen South Lab fume hood exhaust fan tripped offline.",
                reporter_email="d.lin@example.edu",
            )
            with self._api_client("ops-lead") as ops_http:
                n_2b_before = ops_http.get(
                    f"/api/console/cards/{card_2b}/notices"
                ).json()["notices"][0]
                hash_2b_1 = n_2b_before["rendering_hash"]
                body_2b_1 = n_2b_before["words"]["body"]
                self.assertEqual(n_2b_before["recipient_count"], 2)

            tab1.goto(f"{self.base_url}/console?card={card_2b}")
            tab1.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').includes('2 people in the bound audience')",
                desc="Tab 1 CaseRoom loaded on card_2b",
            )
            reason_2b = "Verified Aspen South Lab exhaust shutdown audience."
            tab1.set_input(f"#why-{notice_2b}", reason_2b)

            def _capture_caseroom_visible(p: _CdpPage) -> dict[str, str]:
                return p.eval(
                    """
                    const note = document.querySelector('section.caseroom article.casenote');
                    if (!note) return {};
                    const clone = note.cloneNode(true);
                    clone.querySelectorAll('p.refused').forEach((el) => el.remove());
                    return {
                      kicker: note.querySelector('.notekick')?.textContent || '',
                      triad: Array.from(note.querySelectorAll('.kv')).map((el) => el.textContent).join(' | '),
                      draftwell: note.querySelector('.draftwell')?.textContent || '',
                      terms: note.querySelector('.theact:not(.refuseact) p.terms')?.textContent || '',
                      wnote: note.querySelector('.theact:not(.refuseact) p.wnote')?.textContent || '',
                      full_without_refused: clone.textContent || '',
                    };
                    """
                )

            dom_before_swap = _capture_caseroom_visible(tab1)
            self.assertIn("2 people in the bound audience", dom_before_swap["terms"])
            self.assertIn("2 phones will ring.", dom_before_swap["wnote"])

            # Swap m-lab-b -> m-lab-c and seal a fresh impact_snapshots row (count stays 2!).
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.memberships SET superseded_at = %s "
                    "WHERE tenant_id = %s AND member_ref = 'm-lab-b' AND entity_ref = 'space-aspen-o06-2b'",
                    (self.now + timedelta(seconds=30), T1),
                )
                self._add_resident_cur(
                    cur, "m-lab-c", "space-aspen-o06-2b", PHONES["p5"], "m.labc@example.edu"
                )
            reassessed_2b = _assess(
                self.conn,
                tenant_id=T1,
                card_id=card_2b,
                entities=["space-aspen-o06-2b"],
                now=self.now + timedelta(minutes=1),
            )
            snap_2b_2 = reassessed_2b["snapshot_id"]
            self.assertNotEqual(snap_2b_2, snap_2b_1)
            self.assertEqual(reassessed_2b["recipient_count"], 2)
            self.assertEqual(
                {p.member_ref for p in reassessed_2b["audience"].people},
                {"m-lab-a", "m-lab-c"},
            )

            with self._api_client("ops-lead") as ops_http:
                n_2b_after = ops_http.get(
                    f"/api/console/cards/{card_2b}/notices"
                ).json()["notices"][0]
                hash_2b_2 = n_2b_after["rendering_hash"]
                self.assertEqual(n_2b_after["recipient_count"], 2)
                self.assertEqual(n_2b_after["words"]["body"], body_2b_1)
                self.assertNotEqual(hash_2b_2, hash_2b_1)

            # Stale approval returns 409 and refreshes in place.
            tab1.browser.clear_events(tab1.session_id)
            tab1.hold_button("section.caseroom .theact:not(.refuseact) button.signhold")
            tab1.wait_for_network_response(
                f"/api/console/notices/{notice_2b}/approve", status=409
            )
            # Wait for onRefresh?.() GET /notices 200 to complete and paint.
            tab1.wait_for_network_response(
                f"/api/console/cards/{card_2b}/notices", status=200
            )
            tab1.wait_for(
                "(document.querySelector('section.caseroom .theact:not(.refuseact) p.refused')?.textContent || '').length > 0",
                desc="card_2b 409 refusal rendered",
            )
            # Allow two animation frames for React state commit after fetch.
            tab1.eval("return new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(true))));")

            refused_2b = tab1.eval(
                "return document.querySelector('section.caseroom .theact:not(.refuseact) p.refused')?.textContent || '';"
            )
            self.assertEqual(refused_2b, STALE_REVIEW_MESSAGE)

            dom_after_swap = _capture_caseroom_visible(tab1)
            # Every single visible character in CaseRoom (outside the generic 409 refusal
            # sentence) is 100% IDENTICAL before and after the equal-count member swap!
            self.assertEqual(dom_after_swap, dom_before_swap)

            # Prove onRefresh?.() actually updated the hidden rendering_hash in React state:
            # a fresh 900ms hold now succeeds 200 OK and binds snapshot_2b_2 (m-lab-a + m-lab-c).
            tab1.browser.clear_events(tab1.session_id)
            tab1.hold_button("section.caseroom .theact:not(.refuseact) button.signhold")
            tab1.wait_for_network_response(
                f"/api/console/notices/{notice_2b}/approve", status=200
            )
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT a.artifact->>'snapshot_id', encode(a.rendering_hash, 'hex') "
                    "FROM spine.notices n "
                    "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                    "WHERE n.tenant_id = %s AND n.notice_id = %s",
                    (T1, notice_2b),
                )
                bound_snap, bound_hash = cur.fetchone()
            self.assertEqual(bound_snap, snap_2b_2)
            self.assertEqual(bound_hash, hash_2b_2)
        finally:
            tab1.close()
            tab2.close()
        self._assert_zero_deliveries()

    # ── TEST 3 ──────────────────────────────────────────────────────────────

    def test_3_second_operator_reopens_after_approved_refused_withdrawn(self) -> None:
        """Second authorized operator (dean-rivera) in a fresh zero-prior-state
        Chrome 159 context reopens /console?card={id} after:
        (1) Approval (state='approved') + Ledger + TSA-anchored Export;
        (2) Refusal (state='rejected' via live Chrome RefusePanel);
        (3) Pre-dispatch Withdrawal (state='withdrawn' via live Chrome CardNoticeActions)."""
        # ── (1) After Approval (state='approved') ───────────────────────────
        card_3a, notice_3a, snap_3a = self._create_active_draft_card(
            space="space-aspen-o07-3a",
            report_text="Aspen North Studio waterline shutoff scheduled by facilities.",
            reporter_email="e.brooks@example.edu",
        )
        inst_3a = "Use drinking fountains on Aspen level 2 until north risers reopen."
        reason_3a = "Confirmed waterline shutoff window with facilities dispatch."
        with self._api_client("ops-lead") as ops_http:
            self.assertEqual(
                ops_http.post(
                    f"/api/console/notices/{notice_3a}/instruction",
                    json={"line": inst_3a},
                ).status_code,
                200,
            )

        op1 = self.browser.new_isolated_page()
        op2 = self.browser.new_isolated_page()
        try:
            op1.sign_in(self.base_url, "ops-lead", card_id=card_3a)
            op1.wait_for(f"document.querySelector('#why-{notice_3a}') !== null", desc="3a SignPanel")
            op1.set_input(f"#why-{notice_3a}", reason_3a)
            op1.browser.clear_events(op1.session_id)
            op1.hold_button("section.caseroom .theact:not(.refuseact) button.signhold")
            op1.wait_for_network_response(f"/api/console/notices/{notice_3a}/approve", status=200)
            op1.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').toLowerCase().includes('signed, not yet sent')",
                desc="3a approved in op1 tab",
            )
            # Fold & anchor with local synthetic RFC-3161 TSA (delivery strictly disabled).
            self._run_beat_no_delivery()

            # Second operator (dean-rivera) reopens in fresh zero-prior-state context.
            op2.sign_in(self.base_url, "dean-rivera", card_id=card_3a)
            op2.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').toLowerCase().includes('signed, not yet sent') "
                "&& document.querySelector('section.ledgrid .lentry') !== null",
                desc="3a reopened by dean-rivera with CaseRoom + Ledger",
            )
            op2.open_card_notice_actions()

            with self._api_client("dean-rivera") as dean_http:
                n3a_resp = dean_http.get(f"/api/console/cards/{card_3a}/notices")
                self.assertEqual(n3a_resp.status_code, 200, n3a_resp.text)
                n3a = n3a_resp.json()["notices"][0]
                led3a = dean_http.get(f"/api/console/cards/{card_3a}/ledger").json()
                exp3a_resp = dean_http.get(f"/api/console/cards/{card_3a}/export")
                self.assertEqual(exp3a_resp.status_code, 200, exp3a_resp.text)
                exp3a_raw = exp3a_resp.json()

            # API returns signed_artifact words + approval, rendering_hash=None.
            self.assertEqual(n3a["state"], "approved")
            self.assertEqual(n3a["words"]["source"], "signed_artifact")
            signed_body_3a = n3a["words"]["body"]
            self.assertIsNotNone(signed_body_3a)
            self.assertIn(inst_3a, signed_body_3a)
            self.assertEqual(n3a["words"]["instruction"], inst_3a)
            self.assertIsNone(n3a["rendering_hash"])
            self.assertEqual(n3a["approval"]["approver_ref"], "ops-lead")
            self.assertEqual(n3a["approval"]["reason"], reason_3a)
            self.assertIsNotNone(n3a["approval"]["approved_at"])

            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT encode(a.rendering_hash, 'hex'), a.artifact->>'rendered_body' "
                    "FROM spine.notices n "
                    "JOIN spine.approvals a ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                    "WHERE n.tenant_id = %s AND n.notice_id = %s",
                    (T1, notice_3a),
                )
                sealed_hash_3a, db_signed_body_3a = cur.fetchone()
            self.assertEqual(db_signed_body_3a, signed_body_3a)

            # Live Chrome DOM check across whole page (CaseRoom, CardNoticeActions, Holds, Ledger):
            full_dom_3a = op2.eval("return document.querySelector('main.console')?.innerText || '';")
            caseroom_3a = op2.eval("return document.querySelector('section.caseroom')?.innerText || '';")
            card_sections_3a = op2.eval(
                """
                return [
                  document.querySelector('section.caseroom')?.innerText || '',
                  document.querySelector("section[aria-label='Card and notice actions']")?.innerText || '',
                  document.querySelector("section[aria-label='Retention holds']")?.innerText || '',
                  document.querySelector('section.ledgrid')?.innerText || '',
                ].join('\\n');
                """
            )
            has_sign_panel_3a = op2.eval("return document.querySelector('section.caseroom .draftwell') !== null;")
            self.assertFalse(has_sign_panel_3a)
            # Triad shows ONLY Owner, Approved by, Reason, Approved, Expiry.
            self.assertIn("Owner", caseroom_3a)
            self.assertIn("seat-doors-access", caseroom_3a)
            self.assertIn("Approved by", caseroom_3a)
            self.assertIn("ops-lead", caseroom_3a)
            self.assertIn("Reason", caseroom_3a)
            self.assertIn(reason_3a, caseroom_3a)
            self.assertIn("Approved", caseroom_3a)
            self.assertIn("Expiry", caseroom_3a)
            # ZERO signed words, ZERO instruction, ZERO rendering_hash, ZERO snapshot_id/criteria_trace
            # anywhere on /console?card={card_3a}!
            for absent in (
                signed_body_3a,
                inst_3a,
                sealed_hash_3a,
                sealed_hash_3a[:12],
                snap_3a,
                "criteria_trace",
                "criteria/v1",
            ):
                self.assertNotIn(absent, full_dom_3a)
            self.assertNotIn("Aspen North Studio", card_sections_3a)

            # Ledger strips payload values (payload_keys only in API; zero payload in DOM).
            approved_led_entries = [
                e for e in led3a["entries"] if e["literal"] == "notice.approved"
            ]
            self.assertEqual(len(approved_led_entries), 1)
            self.assertEqual(approved_led_entries[0]["actor_ref"], "ops-lead")
            self.assertEqual(
                approved_led_entries[0]["payload_keys"], ["approval_id", "notice_id"]
            )

            # Sealed proof export verifies offline against local TSA CA AND notice.approved
            # payload contains ONLY {notice_id, approval_id} (omitting rendered_body,
            # instruction, reason, rendering_hash, snapshot_id).
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
                json.dump(exp3a_raw, tf)
                exp_path = tf.name
            try:
                bundle = read_export(exp_path)
            finally:
                os.unlink(exp_path)
            verdict = verify_export(bundle, trusted_ca_pem=self.trusted_ca_pem)
            self.assertTrue(verdict.ok, f"Offline export verification failed: {verdict}")
            exp_approved = [
                e
                for e in exp3a_raw["events"]
                if e["card_id"] == card_3a and e["literal"] == "notice.approved"
            ]
            self.assertEqual(len(exp_approved), 1)
            self.assertEqual(
                sorted(exp_approved[0]["payload"].keys()), ["approval_id", "notice_id"]
            )
            for omitted_key in (
                "rendered_body",
                "instruction",
                "reason",
                "rendering_hash",
                "snapshot_id",
            ):
                self.assertNotIn(omitted_key, exp_approved[0]["payload"])

            # ── (2) After Refusal (state='rejected' via live Chrome RefusePanel) ──
            card_3b, notice_3b, _snap_3b = self._create_active_draft_card(
                space="space-aspen-o07-3b",
                report_text="Aspen West Seminar projector panel sparking smell reported.",
                reporter_email="t.nguyen@example.edu",
            )
            inst_3b = "Keep seminar room doors closed while electricians inspect panel."
            refusal_reason_3b = "Draft omits electrician clearance time; rewrite before alerting."
            with self._api_client("ops-lead") as ops_http:
                self.assertEqual(
                    ops_http.post(
                        f"/api/console/notices/{notice_3b}/instruction",
                        json={"line": inst_3b},
                    ).status_code,
                    200,
                )

            op1.goto(f"{self.base_url}/console?card={card_3b}")
            op1.wait_for(f"document.querySelector('#no-{notice_3b}') !== null", desc="3b RefusePanel")
            op1.set_input(f"#no-{notice_3b}", refusal_reason_3b)
            op1.browser.clear_events(op1.session_id)
            op1.hold_button("section.caseroom .theact.refuseact button.signhold")
            op1.wait_for_network_response(f"/api/console/notices/{notice_3b}/reject", status=200)
            op1.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').toLowerCase().includes('refused signature')",
                desc="3b rejected in op1 tab",
            )
            self._run_beat_no_delivery()

            # Fresh second-operator reopen of card_3b:
            op2.goto(f"{self.base_url}/console?card={card_3b}")
            op2.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').toLowerCase().includes('refused signature') "
                "&& (document.querySelector('section.ledgrid')?.innerText || '').includes('notice.rejected')",
                desc="3b reopened by dean-rivera",
            )
            op2.open_card_notice_actions()

            with self._api_client("dean-rivera") as dean_http:
                n3b = dean_http.get(f"/api/console/cards/{card_3b}/notices").json()["notices"][0]
                led3b = dean_http.get(f"/api/console/cards/{card_3b}/ledger").json()

            self.assertEqual(n3b["state"], "rejected")
            self.assertIsNone(n3b["approval"])
            self.assertEqual(n3b["words"]["source"], "notice_columns")
            self.assertIn(inst_3b, n3b["words"]["body"])

            caseroom_3b = op2.eval("return document.querySelector('section.caseroom')?.innerText || '';")
            full_dom_3b = op2.eval("return document.querySelector('main.console')?.innerText || '';")
            card_sections_3b = op2.eval(
                """
                return [
                  document.querySelector('section.caseroom')?.innerText || '',
                  document.querySelector("section[aria-label='Card and notice actions']")?.innerText || '',
                  document.querySelector("section[aria-label='Retention holds']")?.innerText || '',
                  document.querySelector('section.ledgrid')?.innerText || '',
                ].join('\\n');
                """
            )
            self.assertIn("refused signature", caseroom_3b.lower())
            self.assertIn("not yet — no human has signed this notice", caseroom_3b)
            # ZERO refuser handle, ZERO refusal reason in CaseRoom; ZERO refusal reason in whole UI;
            # ZERO draft words or saved instruction anywhere on screen!
            self.assertNotIn("ops-lead", caseroom_3b)
            self.assertNotIn(refusal_reason_3b, caseroom_3b)
            self.assertNotIn(refusal_reason_3b, full_dom_3b)
            self.assertNotIn(n3b["words"]["body"], full_dom_3b)
            self.assertNotIn(inst_3b, full_dom_3b)
            self.assertNotIn("Aspen West Seminar", card_sections_3b)

            rej_led = [e for e in led3b["entries"] if e["literal"] == "notice.rejected"]
            self.assertEqual(len(rej_led), 1)
            self.assertEqual(rej_led[0]["actor_ref"], "ops-lead")
            self.assertIn("reason", rej_led[0]["payload_keys"])
            # Ledger API strips values (only payload_keys).
            self.assertNotIn(refusal_reason_3b, json.dumps(led3b))

            # ── (3) After Pre-Dispatch Withdrawal (state='withdrawn' via Chrome CardNoticeActions) ──
            card_3c, notice_3c, _snap_3c = self._create_active_draft_card(
                space="space-aspen-o07-3c",
                report_text="Aspen Central Alcove ceiling tile dampness reported.",
                reporter_email="m.chen@example.edu",
            )
            inst_3c = "Avoid central alcove seating until facilities inspects ceiling."
            approve_reason_3c = "Confirmed ceiling leak above central alcove seating."
            withdraw_reason_3c = "Facilities confirmed condensation only; recall alert before send."
            with self._api_client("ops-lead") as ops_http:
                self.assertEqual(
                    ops_http.post(
                        f"/api/console/notices/{notice_3c}/instruction",
                        json={"line": inst_3c},
                    ).status_code,
                    200,
                )

            # Operator 1 approves via live Chrome SignPanel, then withdraws via live Chrome CardNoticeActions.
            op1.goto(f"{self.base_url}/console?card={card_3c}")
            op1.wait_for(f"document.querySelector('#why-{notice_3c}') !== null", desc="3c SignPanel")
            op1.set_input(f"#why-{notice_3c}", approve_reason_3c)
            op1.browser.clear_events(op1.session_id)
            op1.hold_button("section.caseroom .theact:not(.refuseact) button.signhold")
            op1.wait_for_network_response(f"/api/console/notices/{notice_3c}/approve", status=200)
            op1.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').toLowerCase().includes('signed, not yet sent')",
                desc="3c approved before withdrawal",
            )

            op1.open_card_notice_actions()
            op1.wait_for(
                f"document.querySelector('#cna-withdraw-reason-{notice_3c}') !== null",
                desc="3c withdraw form in CardNoticeActions",
            )
            op1.set_input(f"#cna-withdraw-reason-{notice_3c}", withdraw_reason_3c)
            op1.browser.clear_events(op1.session_id)
            op1.hold_button(f"#cna-withdraw-act-{notice_3c}")
            op1.wait_for_network_response(f"/api/console/notices/{notice_3c}/withdraw", status=200)
            op1.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').toLowerCase().includes('withdrawn before it flew')",
                desc="3c withdrawn in CaseRoom",
            )
            self._run_beat_no_delivery()

            # Empirically verify DB, API, and second-operator Chrome DOM after pre-dispatch withdrawal:
            # lifecycle.py:489-498 clears spine.notices.approval_id = NULL (while preserving the
            # INSERT-only spine.approvals row), so notice_read.py LEFT JOIN returns approval=None
            # and words.source='notice_columns' (re-rendered rather than signed_artifact!).
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT state, approval_id FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                    (T1, notice_3c),
                )
                st_3c, appr_ptr_3c = cur.fetchone()
                self.assertEqual(st_3c, "withdrawn")
                self.assertIsNone(appr_ptr_3c)
                cur.execute(
                    "SELECT approver_ref, reason FROM spine.approvals "
                    "WHERE tenant_id = %s AND card_id = %s",
                    (T1, card_3c),
                )
                hist_appr = cur.fetchall()
                self.assertEqual(hist_appr, [("ops-lead", approve_reason_3c)])

            # Fresh zero-prior-state reopen as second operator (dean-rivera):
            op2_fresh = self.browser.new_isolated_page()
            try:
                op2_fresh.sign_in(self.base_url, "dean-rivera", card_id=card_3c)
                op2_fresh.wait_for(
                    "(document.querySelector('section.caseroom')?.innerText || '').toLowerCase().includes('withdrawn before it flew') "
                    "&& (document.querySelector('section.ledgrid')?.innerText || '').includes('Notice withdrawn')",
                    desc="3c reopened by dean-rivera",
                )
                op2_fresh.open_card_notice_actions()

                with self._api_client("dean-rivera") as dean_http:
                    n3c = dean_http.get(f"/api/console/cards/{card_3c}/notices").json()["notices"][0]
                    led3c = dean_http.get(f"/api/console/cards/{card_3c}/ledger").json()
                    exp3c = dean_http.get(f"/api/console/cards/{card_3c}/export").json()

                self.assertEqual(n3c["state"], "withdrawn")
                self.assertIsNone(n3c["approval"])
                self.assertEqual(n3c["words"]["source"], "notice_columns")

                caseroom_3c = op2_fresh.eval(
                    "return document.querySelector('section.caseroom')?.innerText || '';"
                )
                full_dom_3c = op2_fresh.eval(
                    "return document.querySelector('main.console')?.innerText || '';"
                )
                card_sections_3c = op2_fresh.eval(
                    """
                    return [
                      document.querySelector('section.caseroom')?.innerText || '',
                      document.querySelector("section[aria-label='Card and notice actions']")?.innerText || '',
                      document.querySelector("section[aria-label='Retention holds']")?.innerText || '',
                      document.querySelector('section.ledgrid')?.innerText || '',
                    ].join('\\n');
                    """
                )
                self.assertIn("withdrawn before it flew", caseroom_3c.lower())
                # EMPIRICAL FACT ON 60b7c032: because withdraw_from_approved_notice clears
                # notices.approval_id = NULL, Triad renders "not yet — no human has signed
                # this notice" even though ops-lead HAD signed it before withdrawal!
                self.assertIn("not yet — no human has signed this notice", caseroom_3c)
                # ZERO prior approval reason, ZERO withdrawal actor, ZERO withdrawal reason,
                # ZERO signed words, ZERO saved instruction in CaseRoom!
                for absent_3c in (
                    approve_reason_3c,
                    withdraw_reason_3c,
                    inst_3c,
                    n3c["words"]["body"],
                ):
                    self.assertNotIn(absent_3c, caseroom_3c)
                    self.assertNotIn(absent_3c, full_dom_3c)
                self.assertNotIn("Aspen Central Alcove", card_sections_3c)
                self.assertNotIn("ops-lead", caseroom_3c)

                # Ledger shows BOTH Notice signed and Notice withdrawn, with all reason values stripped.
                led_lits_3c = [e["literal"] for e in led3c["entries"]]
                self.assertIn("notice.approved", led_lits_3c)
                self.assertIn("notice.withdrawn", led_lits_3c)
                self.assertNotIn(withdraw_reason_3c, json.dumps(led3c))
                self.assertNotIn(approve_reason_3c, json.dumps(led3c))

                # Sealed export preserves notice.withdrawn payload (including superseded_approval_id
                # and withdrawal reason), while notice.approved still omits approval reason & body.
                exp_w = [
                    e
                    for e in exp3c["events"]
                    if e["card_id"] == card_3c and e["literal"] == "notice.withdrawn"
                ]
                self.assertEqual(len(exp_w), 1)
                self.assertEqual(exp_w[0]["payload"]["reason"], withdraw_reason_3c)
                self.assertEqual(exp_w[0]["payload"]["from_state"], "approved")
                self.assertIsNotNone(exp_w[0]["payload"]["superseded_approval_id"])
            finally:
                op2_fresh.close()
        finally:
            op1.close()
            op2.close()
        self._assert_zero_deliveries()

    # ── TEST 4 ──────────────────────────────────────────────────────────────

    def test_4_reassess_equal_count_swap_invalidation_and_second_operator_view(self) -> None:
        """Real reassess_notice 2-for-2 equal-count swap on an approved notice
        detects removed person, transitions approved -> pending_approval, clears
        notices.approval_id while preserving historical spine.approvals row, and
        remounts SignPanel for second operator with identical '2 people' count,
        identical draftwell words, unsigned Triad, and zero prior-approval or
        audience-swap diff in CaseRoom / CardNoticeActions."""
        card_4, notice_4, snap_4_before = self._create_active_draft_card(
            space="space-aspen-o07-4",
            report_text="Aspen Mezzanine handrail bracket loose near east stair.",
            reporter_email="j.morales@example.edu",
        )
        inst_4 = "Use west stairs instead of Aspen Mezzanine east handrail."
        prior_reason_4 = "Verified mezzanine rail hazard with facilities crew."
        with self._api_client("ops-lead") as ops_http:
            self.assertEqual(
                ops_http.post(
                    f"/api/console/notices/{notice_4}/instruction",
                    json={"line": inst_4},
                ).status_code,
                200,
            )
            n4_draft = ops_http.get(f"/api/console/cards/{card_4}/notices").json()["notices"][0]
            words_4_before = n4_draft["words"]["body"]
            r_appr = ops_http.post(
                f"/api/console/notices/{notice_4}/approve",
                json={
                    "reason": prior_reason_4,
                    "rendering_hash": n4_draft["rendering_hash"],
                },
            )
            self.assertEqual(r_appr.status_code, 200, r_appr.text)
            approval_id_before = r_appr.json()["approval_id"]

        # 2-for-2 equal-count swap: m-mezz-a + m-mezz-b -> m-mezz-a + m-mezz-c.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.memberships SET superseded_at = %s "
                "WHERE tenant_id = %s AND member_ref = 'm-mezz-b' AND entity_ref = 'space-aspen-o07-4'",
                (self.now + timedelta(minutes=2), T1),
            )
            self._add_resident_cur(
                cur, "m-mezz-c", "space-aspen-o07-4", PHONES["p8"], "m.mezzc@example.edu"
            )

        reassessed = reassess_notice(
            self.conn,
            tenant_id=T1,
            card_id=card_4,
            notice_id=notice_4,
            entities=["space-aspen-o07-4"],
            now=self.now + timedelta(minutes=5),
        )
        self.assertEqual(reassessed["classification"], "retouch")
        self.assertEqual(reassessed["previous_count"], 2)
        self.assertEqual(reassessed["recipient_count"], 2)
        self.assertNotEqual(reassessed["snapshot_id"], snap_4_before)

        # Verify DB state: state='pending_approval', approval_id cleared, historical approval
        # preserved, impact.reassessed staged.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT state, approval_id FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_4),
            )
            st4, appr4 = cur.fetchone()
            self.assertEqual(st4, "pending_approval")
            self.assertIsNone(appr4)
            cur.execute(
                "SELECT approval_id::text, approver_ref, reason FROM spine.approvals "
                "WHERE tenant_id = %s AND approval_id = %s",
                (T1, approval_id_before),
            )
            hist_row = cur.fetchone()
            self.assertEqual(hist_row, (approval_id_before, "ops-lead", prior_reason_4))
            cur.execute(
                "SELECT payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'impact.reassessed'",
                (T1, card_4),
            )
            re_payload = cur.fetchone()[0]
            self.assertEqual(re_payload["classification"], "retouch")
            self.assertEqual(re_payload["previous_count"], 2)
            self.assertEqual(re_payload["recipient_count"], 2)
            self.assertIn("removed 1", re_payload["cause"])

        self._run_beat_no_delivery()

        # Second operator (dean-rivera) opens /console?card={card_4} in live Chrome 159.
        op2 = self.browser.new_isolated_page()
        try:
            op2.sign_in(self.base_url, "dean-rivera", card_id=card_4)
            op2.wait_for(
                f"document.querySelector('#why-{notice_4}') !== null "
                "&& (document.querySelector('section.ledgrid')?.innerText || '').includes('impact.reassessed')",
                desc="card_4 remounted SignPanel + Ledger impact.reassessed",
            )
            op2.open_card_notice_actions()

            caseroom_4 = op2.eval("return document.querySelector('section.caseroom')?.innerText || '';")
            cna_4 = op2.eval(
                "return document.querySelector(\"section[aria-label='Card and notice actions']\")?.innerText || '';"
            )
            draftwell_4 = op2.eval(
                "return document.querySelector('section.caseroom .draftwell')?.textContent || '';"
            )
            ledger_4 = op2.eval("return document.querySelector('section.ledgrid')?.innerText || '';")

            # Identical count "2 people in the bound audience" + identical draftwell words.
            self.assertIn("awaiting signature", caseroom_4.lower())
            self.assertIn("2 people in the bound audience", caseroom_4)
            self.assertIn("2 phones will ring.", caseroom_4)
            self.assertEqual(draftwell_4, f"\u201c{words_4_before}\u201d")
            # Triad reset to unsigned.
            self.assertIn("not yet — no human has signed this notice", caseroom_4)
            # Zero prior approval, prior approver, prior reason, or swap diff in CaseRoom / CardNoticeActions.
            for absent in (
                "ops-lead",
                prior_reason_4,
                "removed 1",
                "retouch",
                "m-mezz-b",
                "m-mezz-c",
                reassessed["snapshot_id"],
                snap_4_before,
            ):
                self.assertNotIn(absent, caseroom_4)
                self.assertNotIn(absent, cna_4)

            # Ledger lists bare impact.reassessed with stripped payload keys.
            self.assertIn("impact.reassessed", ledger_4)
            self.assertNotIn("removed 1", ledger_4)
            with self._api_client("dean-rivera") as dean_http:
                led4 = dean_http.get(f"/api/console/cards/{card_4}/ledger").json()
            re_entries = [e for e in led4["entries"] if e["literal"] == "impact.reassessed"]
            self.assertEqual(len(re_entries), 1)
            self.assertEqual(re_entries[0]["actor_ref"], "notify.reassess")
            self.assertIn("classification", re_entries[0]["payload_keys"])
            self.assertNotIn("removed 1", json.dumps(led4))
        finally:
            op2.close()
        self._assert_zero_deliveries()

    # ── TEST 5 ──────────────────────────────────────────────────────────────

    def test_5_authority_immutability_delivery_disabled_and_untouched_control(self) -> None:
        """Authority boundaries (401 unauth, 403 shield_seat, r-okafor non-approver
        authorityNotice + honest measurement of POST /instruction), 0106 content-seal
        immutability (409 + DB trigger), 0 delivery_projections globally, and
        100% untouched Meridian Control Annex card."""
        card_5, notice_5, _snap_5 = self._create_active_draft_card(
            space="space-aspen-o07-5",
            report_text="Aspen Commons lobby ramp mat buckling near south entry.",
            reporter_email="p.wright@example.edu",
        )
        # Separate triage_review card for /ratify auth tests.
        with self._api_client() as anon:
            r_rep = anon.post(
                "/api/reports",
                json={
                    "content_text": "Aspen Commons vestibule handrail check.",
                    "reporter_ref": "a.santos@example.edu",
                },
            )
            self.assertEqual(r_rep.status_code, 200, r_rep.text)
            ratify_card = r_rep.json()["card_id"]
        enter_understanding(self.conn, tenant_id=T1, card_id=ratify_card)
        _seal_pipeline(
            self.conn,
            T1,
            ratify_card,
            "understand.pipeline_degraded",
            ["u1"],
            ["breaker_open"],
            gated=False,
            route="triage_review",
        )

        # 1. Unauthenticated -> 401 on all 6 endpoints.
        ratify_body = {
            "issue_class": "access.entrance",
            "entity_ref": "entr-aspen-west",
            "urgency": "routine",
            "safety_adjacent": False,
            "reason": "Auth boundary probe.",
        }
        with self._api_client() as unauth:
            for method, path, body in (
                ("POST", f"/api/console/cards/{ratify_card}/ratify", ratify_body),
                ("POST", f"/api/console/notices/{notice_5}/instruction", {"line": "Probe line."}),
                ("POST", f"/api/console/notices/{notice_5}/approve", {"reason": "Probe.", "rendering_hash": "0" * 64}),
                ("POST", f"/api/console/notices/{notice_5}/reject", {"reason": "Probe."}),
                ("POST", f"/api/console/notices/{notice_5}/withdraw", {"reason": "Probe."}),
                ("GET", f"/api/console/cards/{card_5}/notices", None),
            ):
                r = unauth.request(method, path, json=body)
                self.assertEqual(r.status_code, 401, f"Expected 401 on {method} {path}: {r.status_code} {r.text}")

        # 2. shield-officer -> 403 {"code": "shield_seat"} on all 6 endpoints.
        with self._api_client("shield-officer") as shield:
            for method, path, body in (
                ("POST", f"/api/console/cards/{ratify_card}/ratify", ratify_body),
                ("POST", f"/api/console/notices/{notice_5}/instruction", {"line": "Shield probe."}),
                ("POST", f"/api/console/notices/{notice_5}/approve", {"reason": "Probe.", "rendering_hash": "0" * 64}),
                ("POST", f"/api/console/notices/{notice_5}/reject", {"reason": "Probe."}),
                ("POST", f"/api/console/notices/{notice_5}/withdraw", {"reason": "Probe."}),
                ("GET", f"/api/console/cards/{card_5}/notices", None),
            ):
                r = shield.request(method, path, json=body)
                self.assertEqual(r.status_code, 403, f"Expected 403 shield_seat on {method} {path}: {r.status_code} {r.text}")
                detail = r.json()["detail"]
                self.assertIsInstance(detail, dict, f"Expected dict detail on {method} {path}: {detail}")
                self.assertEqual(detail.get("code"), "shield_seat")

        # 3. Non-approver seat r-okafor (on_call only):
        #    - GET /notices -> approvable=False, unapprovable_reason='no_approval_authority',
        #      rendering_hash=None, approvable_detail=APPROVER_AUTHORITY_MESSAGE
        #    - Chrome 159 -> authorityNotice visible, NO SignPanel, NO RefusePanel
        #    - POST /approve -> 403, POST /reject -> 403
        #    - Honestly measure POST /instruction as r-okafor!
        with self._api_client("r-okafor") as oncall:
            r_n5 = oncall.get(f"/api/console/cards/{card_5}/notices")
            self.assertEqual(r_n5.status_code, 200, r_n5.text)
            n5_oncall = r_n5.json()["notices"][0]
            self.assertFalse(n5_oncall["approvable"])
            self.assertEqual(n5_oncall["unapprovable_reason"], "no_approval_authority")
            self.assertIsNone(n5_oncall["rendering_hash"])
            self.assertEqual(n5_oncall["approvable_detail"], APPROVER_AUTHORITY_MESSAGE)

            r_app_403 = oncall.post(
                f"/api/console/notices/{notice_5}/approve",
                json={"reason": "On-call attempt to approve.", "rendering_hash": "0" * 64},
            )
            self.assertEqual(r_app_403.status_code, 403, r_app_403.text)
            self.assertEqual(r_app_403.json()["detail"], APPROVER_AUTHORITY_MESSAGE)

            r_rej_403 = oncall.post(
                f"/api/console/notices/{notice_5}/reject",
                json={"reason": "On-call attempt to reject."},
            )
            self.assertEqual(r_rej_403.status_code, 403, r_rej_403.text)
            self.assertEqual(r_rej_403.json()["detail"], APPROVER_AUTHORITY_MESSAGE)

            # Live Chrome 159 as r-okafor:
            page_oncall = self.browser.new_isolated_page()
            try:
                page_oncall.sign_in(self.base_url, "r-okafor", card_id=card_5)
                page_oncall.wait_for(
                    "(document.querySelector('section.caseroom')?.innerText || '').includes('does not hold notice approval authority')",
                    desc="r-okafor authorityNotice rendered",
                )
                caseroom_oncall = page_oncall.eval(
                    "return document.querySelector('section.caseroom')?.innerText || '';"
                )
                self.assertIn(APPROVER_AUTHORITY_MESSAGE, caseroom_oncall)
                self.assertFalse(
                    page_oncall.eval("return document.querySelector('section.caseroom .theact') !== null;")
                )
                self.assertFalse(
                    page_oncall.eval("return document.querySelector('section.caseroom .draftwell') !== null;")
                )
                self.assertFalse(
                    page_oncall.eval("return document.querySelector('section.caseroom .refuseact') !== null;")
                )
            finally:
                page_oncall.close()

            # Empirically measure POST /notices/{id}/instruction as r-okafor (on_call only):
            # console_api.py:2995 calls _forbid_shield_seat ONLY (not _require_any_notice_approver),
            # so r-okafor CAN mutate spine.notices.instruction -> 200 OK!
            oncall_line = "Use Aspen Commons north entry until south ramp mat is replaced."
            r_inst_oncall = oncall.post(
                f"/api/console/notices/{notice_5}/instruction",
                json={"line": oncall_line},
            )
            self.assertEqual(r_inst_oncall.status_code, 200, r_inst_oncall.text)
            self.assertEqual(r_inst_oncall.json()["typed_by"], "r-okafor")
            self.assertEqual(r_inst_oncall.json()["instruction"], oncall_line)

        # 4. Approve notice_5 as dean-rivera, then verify 0106 immutability:
        #    POST /notices/{id}/instruction -> 409 AND direct DB UPDATE -> RaiseException.
        with self._api_client("dean-rivera") as dean:
            n5_dean = dean.get(f"/api/console/cards/{card_5}/notices").json()["notices"][0]
            self.assertTrue(n5_dean["approvable"])
            self.assertEqual(n5_dean["words"]["instruction"], oncall_line)
            r_sign5 = dean.post(
                f"/api/console/notices/{notice_5}/approve",
                json={
                    "reason": "Approved ramp mat notice after on-call instruction entry.",
                    "rendering_hash": n5_dean["rendering_hash"],
                },
            )
            self.assertEqual(r_sign5.status_code, 200, r_sign5.text)

            r_seal_409 = dean.post(
                f"/api/console/notices/{notice_5}/instruction",
                json={"line": "Attempted post-approval edit."},
            )
            self.assertEqual(r_seal_409.status_code, 409, r_seal_409.text)
            self.assertIn("any change to CONTENT after approval invalidates it", r_seal_409.json()["detail"])

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT instruction FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (T1, notice_5),
            )
            self.assertEqual(cur.fetchone()[0], oncall_line)
            with self.assertRaises(psycopg.errors.RaiseException) as ctx:
                cur.execute(
                    "UPDATE spine.notices SET instruction = 'Direct DB tamper attempt' "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T1, notice_5),
                )
            self.assertIn("any change to CONTENT after approval invalidates it", str(ctx.exception))

        # 5. Global delivery disabled check (0 rows in spine.delivery_projections).
        self._assert_zero_deliveries()

        # 6. Untouched control card ("Meridian Control Annex") 100% unaltered across all 5 tests.
        current_control = self._snapshot_control_state()
        self.assertEqual(current_control, self.control_baseline)


if __name__ == "__main__":
    unittest.main()
