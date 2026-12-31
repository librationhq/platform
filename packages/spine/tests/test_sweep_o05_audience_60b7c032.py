"""Independent UX baseline evidence for O05 (audience legibility pre-sign) on main@60b7c032.

Connected live evidence across real PG18 (`spine_app` non-superuser /
non-bypassrls + FORCE RLS verified), local synthetic RFC-3161 TSA, loopback
uvicorn + temp-built Vite SPA (from worktree `web/` into `/tmp`), and headless
Google Chrome 159 via `--remote-debugging-pipe` with process-group teardown.

AI calls and delivery are strictly disabled throughout (`understanding=None`,
`adapter=None, email_adapter=None` on every `worker.beat`; zero `spine.ai_runs`
rows; zero `spine.delivery_projections` rows across all 5 tests; zero live
destinations). Fictional data only (`@example.edu` emails and dialable
fictional phones strictly within `+12015550151`..`+12015550159`).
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
from packages.spine.api.console_api import _FLAT_MISS, _FLAT_MISS_NOTICE  # noqa: E402
from packages.spine.criteria.people import (  # noqa: E402
    NO_DOUBT_EXPANSION_CEILING,
    NO_MAGNITUDE_SEEDS,
)
from packages.spine.notify.compose import (  # noqa: E402
    APPROVER_AUTHORITY_MESSAGE,
    K_THRESHOLD,
    STALE_REVIEW_MESSAGE,
    artifact_hash,
    compose_notice,
    rendering_artifact,
)
from packages.spine.notify.draft import (  # noqa: E402
    CRITERIA_VERSION,
    DEPTH_BOUND,
    FRESHNESS_THRESHOLD,
    IMPACT_WINDOW,
    _assess,
    assess_and_draft,
)
from packages.spine.notify.reassess import reassess_notice  # noqa: E402
from packages.spine.notify.templates import (  # noqa: E402
    NoLawfulTemplate,
    as_json,
    render_body,
    select_and_fill,
)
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
APP_ROLE_PW = "o05-audience-app-pass"
SESSION_SECRET = "o05-audience-session-secret-60b7c032"
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SHARED_NODE_MODULES = Path("/tmp/ux-review-ws/repo/web/node_modules")

# Dialable fictional numbers strictly within +12015550151..+12015550159 only.
PHONE_RING = (
    "+12015550151",
    "+12015550152",
    "+12015550153",
    "+12015550154",
    "+12015550155",
    "+12015550156",
    "+12015550157",
    "+12015550158",
    "+12015550159",
)

CORE_RLS_TABLES = (
    "cards",
    "notices",
    "approvals",
    "impact_snapshots",
    "impact_deltas",
    "memberships",
    "declared_dependencies",
    "delivery_projections",
    "event_staging",
    "events",
    "operators",
    "operator_roles",
)

EXPECTED_IMPACT_ASSESSED_KEYS = sorted([
    "snapshot_id",
    "recipient_count",
    "criteria_version",
    "graph_release_ref",
    "truncated_at_depth",
    "unfollowed",
    "unknown_seeds",
    "included_without_named_relation",
    "coverage_gap",
    "stale_sources",
    "entities_without_people",
    "entities_whose_people_were_all_excluded",
    "entities_whose_declarations_were_all_revoked",
    "possible_ref_case_mismatch",
    "possible_member_ref_case_mismatch",
])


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
        self._profile_dir = tempfile.mkdtemp(prefix="o05-audience-chrome-")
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
            target=self._read_loop, name="o05-chrome-cdp-reader", daemon=True
        )
        self._reader_thread.start()
        self._stderr_thread = threading.Thread(
            target=self._drain_stderr, name="o05-chrome-stderr", daemon=True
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
              holds: document.querySelector('section.holds')?.innerText || '',
              ledger: document.querySelector('section.ledgrid')?.innerText || '',
              storm: document.querySelector('section.storm')?.innerText || '',
              bodyHead: (document.body ? document.body.innerText : '').slice(0, 600),
            };
            """
        )
        raise AssertionError(
            f"Timed out after {timeout}s waiting for {desc} "
            f"(expr={js_expr!r}, last={last_val!r}).\n"
            f"CaseRoom:\n{diag['caseroom'][:700]}\n"
            f"Holds:\n{diag['holds'][:400]}\n"
            f"Ledger:\n{diag['ledger'][:400]}\n"
            f"Storm:\n{diag['storm'][:400]}"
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

    def hold_button(self, selector: str, *, hold_seconds: float = 1.05) -> None:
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
    tmp_root = Path(tempfile.mkdtemp(prefix="o05-audience-spa-"))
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


def _collect_all_json_keys(obj: Any) -> set[str]:
    """Recursively collect every dict key anywhere inside a JSON object."""
    keys: set[str] = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.add(str(k))
            keys.update(_collect_all_json_keys(v))
    elif isinstance(obj, list):
        for item in obj:
            keys.update(_collect_all_json_keys(item))
    return keys


class SweepO05AudienceTest(unittest.TestCase):
    """Independent baseline evidence for O05 (AI & delivery strictly disabled)."""

    @classmethod
    def setUpClass(cls) -> None:
        worker_num = int(os.environ.get("SPINE_TEST_WORKER", "0"))
        if worker_num <= 0:
            raise RuntimeError(
                "SPINE_TEST_WORKER must be > 0 (e.g. SPINE_TEST_WORKER=5883) "
                "so this test runs on an isolated PG18 container."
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
                cur.execute("SELECT now() - interval '2 hours'")
                cls.now = cur.fetchone()[0].astimezone(timezone.utc)

            # Local synthetic RFC-3161 TSA.
            cls._tsa_dir = tempfile.mkdtemp(prefix="o05-audience-tsa-")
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
                name="o05-audience-uvicorn",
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

            # Seed fictional campus graph additions and fictional residents.
            cls._seed_graph_and_people()

            # Create untouched control card + baseline snapshot.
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
        cls, cur, edge_type: str, src: str, dst: str, prov: str
    ) -> None:
        cur.execute(
            "INSERT INTO spine.graph_edges "
            "(tenant_id, release_id, ontology_release, edge_type, "
            " src_node, dst_node, epistemic_class, provenance, attrs) "
            "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', %s::jsonb, '{}'::jsonb)",
            (T1, GRAPH_RELEASE, ONTOLOGY_RELEASE, edge_type, src, dst, prov),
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
        valid_from: datetime | None = None,
        valid_to: datetime | None = None,
        as_of: datetime | None = None,
        mirrored_at: datetime | None = None,
        superseded_at: datetime | None = None,
        add_contacts: bool = True,
    ) -> str:
        vf = cls.now - timedelta(days=30) if valid_from is None else valid_from
        ao = cls.now - timedelta(hours=1) if as_of is None else as_of
        ma = cls.now if mirrored_at is None else mirrored_at
        cur.execute(
            "INSERT INTO spine.memberships "
            "(tenant_id, member_ref, entity_ref, relation, valid_from, valid_to, "
            " source, as_of, mirrored_at, superseded_at) "
            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s) "
            "RETURNING membership_id::text",
            (T1, member_ref, entity_ref, relation, vf, valid_to, source, ao, ma, superseded_at),
        )
        mid = cur.fetchone()[0]
        if add_contacts:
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
        return mid

    @classmethod
    def _add_declared_dep(
        cls,
        cur,
        member_ref: str,
        target_ref: str,
        *,
        target_kind: str,
        relation: str,
        placed_at: datetime | None = None,
    ) -> str:
        pa = cls.now - timedelta(days=5) if placed_at is None else placed_at
        cur.execute(
            "INSERT INTO spine.declared_dependencies "
            "(tenant_id, member_ref, target_ref, target_kind, relation, placed_at) "
            "VALUES (%s, %s, %s, %s, %s, %s) "
            "RETURNING dep_id::text",
            (T1, member_ref, target_ref, target_kind, relation, pa),
        )
        return cur.fetchone()[0]

    @classmethod
    def _seed_graph_and_people(cls) -> None:
        """Seed isolated fictional campus zones, buildings, routes, spaces, and
        fictional residents for Tests 1-5 plus the untouched control card."""
        prov = json.dumps({"source_document": "meridian-o05-audience-fixture.pdf", "page": 1})
        with cls.conn.cursor() as cur:
            # ── Control Annex (Zone North) ──
            cls._add_node(cur, "space-o05-control-annex", "space", "Meridian Control Annex", prov)
            cls._add_edge(cur, "contains", "zone-north", "space-o05-control-annex", prov)
            cls._add_membership(
                cur,
                "ctrl-o05-resident-1",
                "space-o05-control-annex",
                phone=cls._phone(8),
                email="ctrl.o05.1@example.edu",
            )

            # ── Test 1: Rich graph under zone-north + all-clear comparison space ──
            cls._add_node(cur, "bldg-o05-hub", "building", "Osprey Access Hub", prov)
            cls._add_edge(cur, "contains", "zone-north", "bldg-o05-hub", prov)

            cls._add_node(cur, "space-o05-dorm", "space", "Osprey North Residence", prov)
            cls._add_edge(cur, "contains", "bldg-o05-hub", "space-o05-dorm", prov)

            cls._add_node(cur, "route-o05-walkway", "route", "Osprey Covered Walkway", prov)
            cls._add_edge(cur, "serves", "bldg-o05-hub", "route-o05-walkway", prov)

            cls._add_node(cur, "space-o05-stale-lab", "space", "Osprey Stale Lab", prov)
            cls._add_edge(cur, "contains", "bldg-o05-hub", "space-o05-stale-lab", prov)

            cls._add_node(cur, "space-o05-empty-closet", "space", "Osprey Mechanical Closet", prov)
            cls._add_edge(cur, "contains", "bldg-o05-hub", "space-o05-empty-closet", prov)

            cls._add_node(cur, "space-o05-excluded-wing", "space", "Osprey Seasonal Wing", prov)
            cls._add_edge(cur, "contains", "bldg-o05-hub", "space-o05-excluded-wing", prov)

            # >4-hop chain from bldg-o05-hub (DEPTH_BOUND = 4 stops at hop4, leaving hop5 unreached)
            prev_node = "bldg-o05-hub"
            for hop in range(1, 6):
                nid = f"space-o05-hop{hop}"
                cls._add_node(cur, nid, "space", f"Osprey Corridor Segment {hop}", prov)
                cls._add_edge(cur, "contains", prev_node, nid, prov)
                prev_node = nid

            # Residents for Test 1 rich graph (total reached = 5; hop5 resident unreached)
            cls._add_membership(
                cur, "m-o05-t1-reg1", "space-o05-dorm",
                phone=cls._phone(0), email="m.o05.t1.reg1@example.edu",
                relation="residence", source="sis.housing",
            )
            cls._add_membership(
                cur, "m-o05-t1-reg2", "space-o05-dorm",
                phone=cls._phone(1), email="m.o05.t1.reg2@example.edu",
                relation="registration", source="sis.registrar",
            )
            cls._add_membership(
                cur, "m-o05-t1-role1", "route-o05-walkway",
                phone=cls._phone(2), email="m.o05.t1.role1@example.edu",
                relation="role", source="sis.staff",
            )
            cls._add_declared_dep(
                cur, "m-o05-t1-hn1", "route-o05-walkway",
                target_kind="route", relation="step-free mobility route blocks access",
            )
            cls._add_membership(
                cur, "m-o05-t1-stale1", "space-o05-stale-lab",
                phone=cls._phone(3), email="m.o05.t1.stale1@example.edu",
                relation="residence", source="sis.legacy_housing",
                as_of=cls.now - timedelta(days=5),
                mirrored_at=cls.now - timedelta(days=4),
            )
            # Excluded person on space-o05-excluded-wing (expired before impact window)
            cls._add_membership(
                cur, "m-o05-t1-excl1", "space-o05-excluded-wing",
                phone=cls._phone(4), email="m.o05.t1.excl1@example.edu",
                relation="residence", source="sis.housing",
                valid_from=cls.now - timedelta(days=90),
                valid_to=cls.now - timedelta(days=10),
            )
            # Resident beyond DEPTH_BOUND=4 (must NOT be included)
            cls._add_membership(
                cur, "m-o05-t1-hop5-unreached", "space-o05-hop5",
                phone=cls._phone(5), email="m.o05.t1.hop5@example.edu",
                relation="residence", source="sis.housing",
            )

            # All-clear comparison leaf space (zero unknowns, zero truncation)
            cls._add_node(cur, "space-o05-clean-room", "space", "Aspen Clear Seminar Room", prov)
            cls._add_edge(cur, "contains", "bldg-aspen", "space-o05-clean-room", prov)
            cls._add_membership(
                cur, "m-o05-clean-1", "space-o05-clean-room",
                phone=cls._phone(0), email="m.o05.clean1@example.edu",
            )
            cls._add_membership(
                cur, "m-o05-clean-2", "space-o05-clean-room",
                phone=cls._phone(1), email="m.o05.clean2@example.edu",
            )

            # ── Test 2: Legitimate empty audience vs missing assessment ──
            cls._add_node(cur, "bldg-o05-empty-2a", "building", "Linden Utility Shed", prov)
            cls._add_edge(cur, "contains", "zone-north", "bldg-o05-empty-2a", prov)
            cls._add_node(cur, "space-o05-empty-2a-zero", "space", "Linden Storage Bay", prov)
            cls._add_edge(cur, "contains", "bldg-o05-empty-2a", "space-o05-empty-2a-zero", prov)
            cls._add_node(cur, "space-o05-empty-2a-excl", "space", "Linden Closed Loft", prov)
            cls._add_edge(cur, "contains", "bldg-o05-empty-2a", "space-o05-empty-2a-excl", prov)
            cls._add_membership(
                cur, "m-o05-2a-excl", "space-o05-empty-2a-excl",
                phone=cls._phone(6), email="m.o05.2a.excl@example.edu",
                valid_from=cls.now - timedelta(days=60),
                valid_to=cls.now - timedelta(days=5),
            )

            cls._add_node(cur, "space-o05-2b-draft", "space", "Aspen East Reading Alcove", prov)
            cls._add_edge(cur, "contains", "bldg-aspen", "space-o05-2b-draft", prov)
            cls._add_membership(
                cur, "m-o05-2b-temp", "space-o05-2b-draft",
                phone=cls._phone(7), email="m.o05.2b.temp@example.edu",
            )

            cls._add_node(cur, "space-o05-2c-missing", "space", "Aspen North Archive", prov)
            cls._add_edge(cur, "contains", "bldg-aspen", "space-o05-2c-missing", prov)

            # ── Test 3: Three-tier evidence boundary (desk vs export vs DB-only) ──
            cls._add_node(cur, "bldg-o05-t3", "building", "Cedar North Conservatory", prov)
            cls._add_edge(cur, "contains", "zone-north", "bldg-o05-t3", prov)
            cls._add_node(cur, "space-o05-t3-dorm", "space", "Cedar Conservatory Loft", prov)
            cls._add_edge(cur, "contains", "bldg-o05-t3", "space-o05-t3-dorm", prov)
            cls._add_node(cur, "route-o05-t3-ramp", "route", "Cedar East Access Ramp", prov)
            cls._add_edge(cur, "serves", "bldg-o05-t3", "route-o05-t3-ramp", prov)
            cls._add_node(cur, "space-o05-t3-empty", "space", "Cedar Valve Room", prov)
            cls._add_edge(cur, "contains", "bldg-o05-t3", "space-o05-t3-empty", prov)
            cls._add_membership(
                cur, "m-o05-t3-bldg", "bldg-o05-t3",
                phone=cls._phone(3), email="m.o05.t3.bldg@example.edu",
            )
            cls._add_membership(
                cur, "m-o05-t3-1", "space-o05-t3-dorm",
                phone=cls._phone(0), email="m.o05.t3.1@example.edu",
            )
            cls._add_membership(
                cur, "m-o05-t3-2", "space-o05-t3-dorm",
                phone=cls._phone(1), email="m.o05.t3.2@example.edu",
                source="sis.legacy_t3",
                as_of=cls.now - timedelta(days=4),
                mirrored_at=cls.now - timedelta(days=3),
            )
            cls._add_declared_dep(
                cur, "m-o05-t3-hn", "route-o05-t3-ramp",
                target_kind="route", relation="primary ramp blocks egress",
            )

            # ── Test 4: Unchanged vs changed audiences (pre-sign & post-approval) ──
            for tag, label in (
                ("4a", "Aspen Studio A"),
                ("4b", "Aspen Studio B"),
                ("4e2", "Aspen Lecture Hall C"),
            ):
                nid = f"space-o05-{tag}"
                cls._add_node(cur, nid, "space", label, prov)
                cls._add_edge(cur, "contains", "bldg-aspen", nid, prov)
                cls._add_membership(
                    cur, f"m-o05-{tag}-1", nid,
                    phone=cls._phone(0), email=f"m.o05.{tag}.1@example.edu",
                )
                cls._add_membership(
                    cur, f"m-o05-{tag}-2", nid,
                    phone=cls._phone(1), email=f"m.o05.{tag}.2@example.edu",
                )

            # ── Test 5: Privacy (>K_THRESHOLD=6) + Zone A vs Zone B authority ──
            cls._add_node(cur, "space-o05-zone-a", "space", "Aspen Commons Study Wing", prov)
            cls._add_edge(cur, "contains", "bldg-aspen", "space-o05-zone-a", prov)
            cls.t5_privacy_members: list[dict[str, str]] = []
            for idx in range(6):
                mref = f"m-o05-priv-{idx + 1}"
                phone = cls._phone(idx)
                email = f"priv.o05.{idx + 1}@example.edu"
                mid = cls._add_membership(
                    cur, mref, "space-o05-zone-a", phone=phone, email=email
                )
                cls.t5_privacy_members.append(
                    {"member_ref": mref, "phone": phone, "email": email, "membership_id": mid}
                )

            # Zone B (outside ops-lead's zone-north/bldg-aspen/bldg-cedar grants)
            cls._add_node(cur, "zone-south", "site_zone", "South Zone", prov)
            cls._add_edge(cur, "contains", "campus-meridian", "zone-south", prov)
            cls._add_node(cur, "bldg-birch", "building", "Birch Hall", prov)
            cls._add_edge(cur, "contains", "zone-south", "bldg-birch", prov)
            cls._add_node(cur, "space-o05-zone-b", "space", "Birch South Reading Room", prov)
            cls._add_edge(cur, "contains", "bldg-birch", "space-o05-zone-b", prov)
            cls._add_membership(
                cur, "m-o05-zb-1", "space-o05-zone-b",
                phone=cls._phone(6), email="m.o05.zb.1@example.edu",
            )
            cls._add_membership(
                cur, "m-o05-zb-2", "space-o05-zone-b",
                phone=cls._phone(7), email="m.o05.zb.2@example.edu",
            )

    @classmethod
    def _seed_control_card(cls) -> None:
        """Create and snapshot an untouched control card + draft notice."""
        with httpx.Client(base_url=cls.base_url, timeout=15.0) as client:
            r = client.post(
                "/api/reports",
                json={
                    "content_text": "Meridian Control Annex lobby sconce dimmed for control verification.",
                    "reporter_ref": "ctrl.o05.reporter@example.edu",
                },
            )
            if r.status_code != 200:
                raise AssertionError(f"Control report failed: {r.status_code} {r.text}")
            cls.control_card_id = r.json()["card_id"]

        cls._advance_card_to_active(cls.control_card_id)
        drafted = assess_and_draft(
            cls.conn,
            tenant_id=T1,
            card_id=cls.control_card_id,
            entities=["space-o05-control-annex"],
            owner_ref="seat-doors-access",
            now=cls.now,
            urgency="routine",
        )
        cls.control_notice_id = drafted["notice_id"]
        cls._run_beat_no_delivery()
        cls._run_beat_no_delivery()
        cls.control_baseline = cls._snapshot_control_state()

    @classmethod
    def _advance_card_to_active(cls, card_id: str) -> None:
        """Advance a newly submitted card to active/impact_assessing with zero AI calls."""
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
    def _run_beat_no_delivery(cls, *, now: datetime | None = None) -> dict[str, Any]:
        """Run one real worker.beat with AI and delivery strictly disabled."""
        out = spine_worker.beat(
            cls.conn,
            tenant_id=T1,
            adapter=None,
            email_adapter=None,
            understanding=None,
            sign=cls.tsa_signer,
            trusted_ca_pem=cls.trusted_ca_pem,
            now=cls.now if now is None else now,
        )
        if "unconfigured" not in out.get("dispatch", {}):
            raise AssertionError(f"Delivery must stay disabled: {out.get('dispatch')}")
        if "unconfigured" not in out.get("understanding", {}):
            raise AssertionError(f"AI understanding must stay disabled: {out.get('understanding')}")
        return out

    def _assert_ai_and_delivery_off(self) -> None:
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.delivery_projections")
            deliveries = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.ai_runs")
            ai_runs = cur.fetchone()[0]
        self.assertEqual(deliveries, 0, f"Expected 0 delivery_projections rows, found {deliveries}")
        self.assertEqual(ai_runs, 0, f"Expected 0 ai_runs rows, found {ai_runs}")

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

    def _submit_active_card(self, report_text: str, reporter_email: str) -> str:
        with self._api_client() as anon:
            r = anon.post(
                "/api/reports",
                json={"content_text": report_text, "reporter_ref": reporter_email},
            )
            self.assertEqual(r.status_code, 200, r.text)
            card_id = r.json()["card_id"]
        self._advance_card_to_active(card_id)
        return card_id

    # ── TEST 1 ──────────────────────────────────────────────────────────────

    def test_1_pre_sign_desk_visibility_vs_sealed_snapshot_and_unknowns(self) -> None:
        """Rich fictional campus graph (buildings, routes, zones, high_need
        declared dependency, stale source, zero-people entity, all-excluded
        entity, unknown_seed, >4-hop truncation) inspected live across Chrome
        159 (`CaseRoom`, `Holds`, `Storm`, `Ledger`) and console APIs vs.
        `spine.impact_snapshots`, `compose.rendering_artifact`, and an
        all-clear comparison card."""
        card_rich = self._submit_active_card(
            "Osprey Access Hub east corridor badge reader fault blocking walkway.",
            "r.t1.rich@example.edu",
        )
        card_clean = self._submit_active_card(
            "Aspen Clear Seminar Room door latch sticking slightly.",
            "r.t1.clean@example.edu",
        )

        # 1. Run real assess_and_draft on card_rich with known building + unknown_seed.
        # _assess commits Tx 1 (impact_snapshots + impact.assessed with ALL warnings),
        # assess_and_draft commits Tx 2 (audiences slot 0 + protect='guiding'),
        # then compose_notice -> select_and_fill -> _place refuses len(entities)==2
        # (single-entity {place} rule). Then compose_notice drafts cleanly against
        # that exact single sealed snapshot using the single resolved building.
        with self.assertRaises(NoLawfulTemplate) as multi_exc:
            assess_and_draft(
                self.conn,
                tenant_id=T1,
                card_id=card_rich,
                entities=["bldg-o05-hub", "node-o05-unknown-annex"],
                owner_ref="seat-doors-access",
                now=self.now,
                urgency="urgent",
            )
        self.assertIn("2 entities", str(multi_exc.exception))

        notice_rich = compose_notice(
            self.conn,
            tenant_id=T1,
            card_id=card_rich,
            audience_idx=0,
            owner_ref="seat-doors-access",
            entities=["bldg-o05-hub"],
            urgency="urgent",
        )

        # Run real assess_and_draft end-to-end (single seed) on the all-clear card.
        clean_drafted = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_clean,
            entities=["space-o05-clean-room"],
            owner_ref="seat-doors-access",
            now=self.now,
            urgency="urgent",
        )
        self.assertEqual(clean_drafted["recipient_count"], 2)
        self.assertIsNotNone(clean_drafted["notice_id"])
        self.assertFalse(clean_drafted["margin_expanded"])

        # Fold both cards' staged events (AI & delivery strictly OFF).
        self._run_beat_no_delivery()

        # Verify backend sealed snapshot & impact.assessed event for card_rich vs card_clean.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT snapshot_id::text, criteria_version, graph_release_ref, "
                "       recipient_count, inclusion_traces, threshold_versions, "
                "       seeds, memberships_digest "
                "FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_rich),
            )
            rich_snaps = cur.fetchall()
            self.assertEqual(len(rich_snaps), 1)
            (
                snap_rich,
                crit_ver,
                graph_rel,
                rcount,
                traces,
                thresholds,
                seeds,
                digest,
            ) = rich_snaps[0]

            cur.execute(
                "SELECT payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'impact.assessed'",
                (T1, card_rich),
            )
            rich_ev_payload = cur.fetchone()[0]

            cur.execute(
                "SELECT payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'impact.assessed'",
                (T1, card_clean),
            )
            clean_ev_payload = cur.fetchone()[0]

        # Assert rich backend evidence is genuinely populated with all required facets.
        self.assertEqual(crit_ver, CRITERIA_VERSION)
        self.assertEqual(graph_rel, GRAPH_RELEASE)
        self.assertEqual(rcount, 5)
        self.assertEqual(seeds, ["bldg-o05-hub", "node-o05-unknown-annex"])
        self.assertEqual(len(bytes(digest)), 32)
        self.assertEqual(len(traces), 5)
        self.assertEqual(sum(1 for t in traces if t["high_need"]), 1)
        self.assertEqual(sum(1 for t in traces if t["declared"]), 1)
        self.assertEqual(sum(1 for t in traces if t["stale"]), 1)
        self.assertTrue(all(t["under_doubt"] is False for t in traces))

        self.assertTrue(rich_ev_payload["truncated_at_depth"])
        self.assertEqual(rich_ev_payload["unfollowed"], ["space-o05-hop4"])
        self.assertEqual(rich_ev_payload["unknown_seeds"], ["node-o05-unknown-annex"])
        self.assertEqual(rich_ev_payload["stale_sources"], ["sis.legacy_housing"])
        self.assertIn("space-o05-empty-closet", rich_ev_payload["entities_without_people"])
        self.assertEqual(
            rich_ev_payload["entities_whose_people_were_all_excluded"],
            ["space-o05-excluded-wing"],
        )
        self.assertEqual(rich_ev_payload["coverage_gap"], [])

        # Contrast with all-clear card's sealed event payload.
        self.assertFalse(clean_ev_payload["truncated_at_depth"])
        self.assertEqual(clean_ev_payload["unfollowed"], [])
        self.assertEqual(clean_ev_payload["unknown_seeds"], [])
        self.assertEqual(clean_ev_payload["stale_sources"], [])
        self.assertEqual(clean_ev_payload["entities_without_people"], [])
        self.assertEqual(clean_ev_payload["entities_whose_people_were_all_excluded"], [])
        self.assertEqual(clean_ev_payload["coverage_gap"], [])

        # (d) Structural unknowns uncomputed/unsealed even in backend.
        self.assertEqual(thresholds["depth_bound"], DEPTH_BOUND)
        self.assertEqual(DEPTH_BOUND, 4)
        self.assertEqual(thresholds["doubt_expansion"], {"doubt": False, "relations": None})
        self.assertEqual(thresholds["doubt_expansion_ceiling"], NO_DOUBT_EXPANSION_CEILING)
        self.assertEqual(thresholds["magnitude_seeds"], NO_MAGNITUDE_SEEDS)
        self.assertEqual(
            thresholds["freshness_threshold_seconds"],
            int(FRESHNESS_THRESHOLD.total_seconds()),
        )
        self.assertEqual(FRESHNESS_THRESHOLD, timedelta(days=2))
        self.assertEqual(IMPACT_WINDOW, (timedelta(days=1), timedelta(days=7)))
        self.assertEqual(thresholds["ontology_release"], ONTOLOGY_RELEASE)
        self.assertEqual(thresholds["rules_applied"], [["contains", "fwd"], ["serves", "fwd"]])
        # Impact window (-1d/+7d) and evaluation `now` reach no seal anywhere.
        for unsealed_key in ("window_start", "window_end", "impact_window", "now"):
            self.assertNotIn(unsealed_key, thresholds)
            self.assertNotIn(unsealed_key, rich_ev_payload)

        # (b) Verify compose.rendering_artifact computes criteria_trace + criteria_version
        # purely to hash rendering_hash, then read_notices discards them, and
        # rendering_artifact itself omits graph_release_ref and seeds.
        art = rendering_artifact(
            self.conn,
            tenant_id=T1,
            snapshot_id=snap_rich,
            notice_id=notice_rich,
        )
        expected_hash = artifact_hash(art).hex()
        self.assertEqual(art["criteria_version"], CRITERIA_VERSION)
        self.assertEqual(art["recipient_count"], 5)
        self.assertEqual(art["k_threshold"], K_THRESHOLD)
        self.assertEqual(art["sample_suppressed"], "below_k")
        self.assertEqual(art["sample"], [])
        self.assertEqual(sum(b["people"] for b in art["criteria_trace"]), 5)
        self.assertEqual(sum(b["people"] for b in art["criteria_trace"] if b["high_need"]), 1)
        self.assertEqual(sum(b["people"] for b in art["criteria_trace"] if b["declared"]), 1)
        self.assertEqual(sum(b["people"] for b in art["criteria_trace"] if b["stale"]), 1)
        self.assertTrue(any("serves" in b["edge_types"] for b in art["criteria_trace"]))
        self.assertTrue(any("contains" in b["edge_types"] for b in art["criteria_trace"]))
        for omitted_from_art in (
            "graph_release_ref",
            "seeds",
            "threshold_versions",
            "memberships_digest",
            "truncated_at_depth",
            "unfollowed",
            "unknown_seeds",
            "stale_sources",
            "entities_without_people",
            "entities_whose_people_were_all_excluded",
        ):
            self.assertNotIn(omitted_from_art, art)

        # Inspect console read APIs as campus-wide approver dean-rivera (who can
        # approve even with unknown_seed in seeds; also note ops-lead's zoned refusal).
        with self._api_client("dean-rivera") as dean_http:
            r_notices = dean_http.get(f"/api/console/cards/{card_rich}/notices")
            self.assertEqual(r_notices.status_code, 200, r_notices.text)
            notices_json = r_notices.json()
            self.assertEqual(len(notices_json["notices"]), 1)
            n_rich = notices_json["notices"][0]

            r_led_rich = dean_http.get(f"/api/console/cards/{card_rich}/ledger")
            self.assertEqual(r_led_rich.status_code, 200, r_led_rich.text)
            led_rich = r_led_rich.json()

            r_led_clean = dean_http.get(f"/api/console/cards/{card_clean}/ledger")
            self.assertEqual(r_led_clean.status_code, 200, r_led_clean.text)
            led_clean = r_led_clean.json()

            r_holds = dean_http.get(f"/api/console/cards/{card_rich}/holds")
            self.assertEqual(r_holds.status_code, 200, r_holds.text)
            holds_json = r_holds.json()

            r_queue = dean_http.get("/api/console/queue")
            self.assertEqual(r_queue.status_code, 200, r_queue.text)
            queue_json = r_queue.json()

        # Side check: zoned approver ops-lead fails closed on card_rich because
        # unknown_seed cannot resolve to zone-north in _approver_zones_cover_seeded_snapshot.
        with self._api_client("ops-lead") as ops_http:
            n_rich_ops = ops_http.get(f"/api/console/cards/{card_rich}/notices").json()["notices"][0]
            self.assertFalse(n_rich_ops["approvable"])
            self.assertEqual(n_rich_ops["unapprovable_reason"], "no_approval_authority")
            self.assertIsNone(n_rich_ops["rendering_hash"])

        # (a) & (b) Verify exact CardNotice JSON fields vs discarded rendering_artifact fields.
        self.assertEqual(n_rich["recipient_count"], 5)
        self.assertTrue(n_rich["approvable"])
        self.assertIsNone(n_rich["approval"])
        self.assertEqual(n_rich["rendering_hash"], expected_hash)
        self.assertEqual(n_rich["words"]["source"], "notice_columns")
        self.assertIn("Osprey Access Hub", n_rich["words"]["body"])
        self.assertEqual(n_rich["words"]["body"], art["rendered_body"])
        for discarded_key in (
            "criteria_trace",
            "criteria_version",
            "snapshot_id",
            "sample",
            "sample_suppressed",
            "k_threshold",
            "graph_release_ref",
            "seeds",
            "high_need",
            "stale_sources",
            "truncated_at_depth",
            "unknown_seeds",
        ):
            self.assertNotIn(discarded_key, n_rich)

        # Verify Holds & Queue omit audience criteria, counts, high_need, and unknowns.
        self.assertEqual(holds_json["unserved"], [{"audience_idx": 0, "status": "unserved"}])
        self.assertEqual(holds_json["in_flight"], [])
        self.assertEqual(holds_json["open_tasks"], [])  # truncated_at_depth opens NO escalation task
        queue_row = next((r for r in queue_json["rows"] if r["card_id"] == card_rich), None)
        self.assertIsNotNone(queue_row)
        self.assertEqual(queue_row["base"], "active")
        self.assertEqual(queue_row["protect"], "guiding")
        self.assertFalse(queue_row["stale_pending"])

        # (c) Ledger strips all impact.assessed payload values; rich vs all-clear have
        # byte-identical payload_keys.
        rich_assess_entries = [e for e in led_rich["entries"] if e["literal"] == "impact.assessed"]
        clean_assess_entries = [e for e in led_clean["entries"] if e["literal"] == "impact.assessed"]
        self.assertEqual(len(rich_assess_entries), 1)
        self.assertEqual(len(clean_assess_entries), 1)
        self.assertEqual(rich_assess_entries[0]["payload_keys"], EXPECTED_IMPACT_ASSESSED_KEYS)
        self.assertEqual(
            rich_assess_entries[0]["payload_keys"],
            clean_assess_entries[0]["payload_keys"],
        )
        self.assertNotIn("payload", rich_assess_entries[0])
        self.assertNotIn("payload", clean_assess_entries[0])

        # Live Chrome 159 inspection across CaseRoom, Holds, Storm, and Ledger.
        page = self.browser.new_isolated_page()
        try:
            page.sign_in(self.base_url, "dean-rivera", card_id=card_rich)
            page.wait_for(
                "document.querySelector('section.caseroom .draftwell') !== null "
                "&& document.querySelector(\"section.holds[aria-label='What holds this card open']\") !== null "
                "&& document.querySelector('section.storm .esccard') !== null "
                "&& document.querySelector('section.ledgrid .lentry') !== null",
                desc="CaseRoom, Holds, Storm, and Ledger mounted for card_rich",
            )
            dom_rich = page.eval(
                """
                return {
                  caseroom: document.querySelector('section.caseroom')?.innerText || '',
                  draftwell: document.querySelector('section.caseroom .draftwell')?.textContent || '',
                  holds: document.querySelector("section.holds[aria-label='What holds this card open']")?.innerText || '',
                  storm: document.querySelector('section.storm')?.innerText || '',
                  ledger: document.querySelector('section.ledgrid')?.innerText || '',
                  wholeMain: document.querySelector('main.console')?.innerText || '',
                };
                """
            )

            # (a) Exact visible pre-sign desk text in CaseRoom (note .termsmeta uses CSS uppercase).
            self.assertIn("5 people in the bound audience", dom_rich["caseroom"])
            self.assertIn("5 phones will ring.", dom_rich["caseroom"])
            self.assertEqual(dom_rich["draftwell"], f"\u201c{n_rich['words']['body']}\u201d")
            self.assertIn("Recipient identities are withheld from this seat", dom_rich["caseroom"])
            self.assertIn(
                "cap · channel order withheld from this read — not yet on the wire",
                dom_rich["caseroom"].lower(),
            )
            self.assertIn("not yet — no human has signed this notice", dom_rich["caseroom"])

            # Storm lists card_rich; Holds shows audience slot 0 unserved; Ledger shows headline only.
            self.assertIn(card_rich, dom_rich["storm"])
            self.assertIn("audience 0", dom_rich["holds"].lower())
            self.assertIn("unserved", dom_rich["holds"].lower())
            self.assertIn("Audience assessed", dom_rich["ledger"])
            self.assertIn("by criteria.assess · a system job", dom_rich["ledger"])

            # None of the backend audience rationale, versions, high_need, unknowns, or
            # opaque rendering_hash appear anywhere in the live Chrome console DOM.
            for hidden_term in (
                expected_hash,
                expected_hash[:12],
                snap_rich,
                GRAPH_RELEASE,
                ONTOLOGY_RELEASE,
                CRITERIA_VERSION,
                "criteria_trace",
                "high_need",
                "high need",
                "step-free mobility",
                "sis.legacy_housing",
                "stale_sources",
                "node-o05-unknown-annex",
                "unknown_seeds",
                "truncated_at_depth",
                "space-o05-hop4",
                "space-o05-empty-closet",
                "space-o05-excluded-wing",
                "route-o05-walkway",
                "bldg-o05-hub",
                "zone-north",
            ):
                self.assertNotIn(
                    hidden_term,
                    dom_rich["wholeMain"],
                    f"Unexpected backend detail {hidden_term!r} found in Chrome DOM",
                )

            # Inspect Ledger on card_clean in Chrome and prove identical entry shape.
            page.goto(f"{self.base_url}/console?card={card_clean}")
            page.wait_for(
                "(document.querySelector('section.ledgrid')?.innerText || '').includes('Audience assessed')",
                desc="Ledger mounted for card_clean",
            )
            ledger_clean_dom = page.eval(
                "return document.querySelector('section.ledgrid')?.innerText || '';"
            )
            self.assertIn("Audience assessed", ledger_clean_dom)
            self.assertIn("by criteria.assess · a system job", ledger_clean_dom)
            for payload_key in EXPECTED_IMPACT_ASSESSED_KEYS:
                self.assertNotIn(payload_key, dom_rich["ledger"])
                self.assertNotIn(payload_key, ledger_clean_dom)
        finally:
            page.close()
        self._assert_ai_and_delivery_off()

    # ── TEST 2 ──────────────────────────────────────────────────────────────

    def test_2_legitimate_empty_audience_vs_missing_evidence(self) -> None:
        """Compare all three pre-sign states live in PG18 + console API + Chrome 159:
        (a) Legitimate empty audience via real assess_and_draft (notice_id=None) vs
            unassessed card vs nonexistent UUID -> flat 404 & identical `✕ no case`.
        (b) Legitimate empty audience (recipient_count=0) bound to an existing draft
            -> SignPanel does NOT mount (zero explanation), POST /approve 409.
        (c) Missing sealed assessment (recipient_count=None) on a draft
            -> SignPanel DOES mount with amber diagnostic & unarmed hold, POST /approve 409."""
        # ── (a) Legitimate empty audience via real assess_and_draft ──
        card_empty = self._submit_active_card(
            "Linden Utility Shed dehumidifier drain backed up.",
            "r.t2.empty@example.edu",
        )
        empty_res = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_empty,
            entities=["bldg-o05-empty-2a"],
            owner_ref="seat-doors-access",
            now=self.now,
            urgency="urgent",
        )
        self.assertEqual(empty_res["recipient_count"], 0)
        self.assertIsNone(empty_res["notice_id"])
        self.assertFalse(empty_res["margin_expanded"])

        # Sibling comparison: unassessed active card + nonexistent random UUID.
        card_unassessed = self._submit_active_card(
            "Aspen hall bulletin board glass cracked (not yet assessed).",
            "r.t2.unassessed@example.edu",
        )
        fake_card_id = str(uuid.uuid4())

        self._run_beat_no_delivery()

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT protect FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (T1, card_empty),
            )
            self.assertEqual(cur.fetchone()[0], "impact_estimated")
            cur.execute(
                "SELECT recipient_count FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s",
                (T1, card_empty),
            )
            self.assertEqual(cur.fetchall(), [(0,)])
            cur.execute(
                "SELECT count(*) FROM spine.notices WHERE tenant_id = %s AND card_id = %s",
                (T1, card_empty),
            )
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute(
                "SELECT payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'impact.assessed'",
                (T1, card_empty),
            )
            empty_payload = cur.fetchone()[0]
            self.assertEqual(empty_payload["recipient_count"], 0)
            self.assertIn("space-o05-empty-2a-zero", empty_payload["entities_without_people"])
            self.assertEqual(
                empty_payload["entities_whose_people_were_all_excluded"],
                ["space-o05-empty-2a-excl"],
            )

        with self._api_client("ops-lead") as ops_http:
            for cid in (card_empty, card_unassessed, fake_card_id):
                r404 = ops_http.get(f"/api/console/cards/{cid}/notices")
                self.assertEqual(r404.status_code, 404, f"Expected 404 for {cid}: {r404.text}")
                self.assertEqual(r404.json()["detail"], _FLAT_MISS_NOTICE)

            # Ledger distinguishes card_empty (has impact.assessed key names only, no `0`)
            # from card_unassessed (no impact.assessed) and fake_card_id (404).
            led_empty = ops_http.get(f"/api/console/cards/{card_empty}/ledger")
            self.assertEqual(led_empty.status_code, 200)
            empty_assess_l = [e for e in led_empty.json()["entries"] if e["literal"] == "impact.assessed"]
            self.assertEqual(len(empty_assess_l), 1)
            self.assertEqual(empty_assess_l[0]["payload_keys"], EXPECTED_IMPACT_ASSESSED_KEYS)
            self.assertNotIn("payload", empty_assess_l[0])

            led_unassessed = ops_http.get(f"/api/console/cards/{card_unassessed}/ledger")
            self.assertEqual(led_unassessed.status_code, 200)
            self.assertEqual(
                [e for e in led_unassessed.json()["entries"] if e["literal"] == "impact.assessed"],
                [],
            )

            led_fake = ops_http.get(f"/api/console/cards/{fake_card_id}/ledger")
            self.assertEqual(led_fake.status_code, 404)
            self.assertEqual(led_fake.json()["detail"], _FLAT_MISS)

        # ── (b) Legitimate empty audience (recipient_count=0) bound to existing draft ──
        card_2b = self._submit_active_card(
            "Aspen East Reading Alcove radiator shutoff valve tripped.",
            "r.t2.2b@example.edu",
        )
        draft_2b = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_2b,
            entities=["space-o05-2b-draft"],
            owner_ref="seat-doors-access",
            now=self.now,
            urgency="urgent",
        )
        notice_2b = draft_2b["notice_id"]
        self.assertEqual(draft_2b["recipient_count"], 1)

        # Supersede the sole resident's membership and seal a new assessment -> recipient_count=0.
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.memberships SET superseded_at = %s "
                "WHERE tenant_id = %s AND member_ref = 'm-o05-2b-temp' "
                "  AND entity_ref = 'space-o05-2b-draft'",
                (self.now + timedelta(minutes=5), T1),
            )
            self.assertEqual(cur.rowcount, 1)
        re_2b = _assess(
            self.conn,
            tenant_id=T1,
            card_id=card_2b,
            entities=["space-o05-2b-draft"],
            now=self.now + timedelta(minutes=6),
        )
        self.assertEqual(re_2b["recipient_count"], 0)

        with self._api_client("ops-lead") as ops_http:
            r_2b = ops_http.get(f"/api/console/cards/{card_2b}/notices")
            self.assertEqual(r_2b.status_code, 200, r_2b.text)
            n_2b = r_2b.json()["notices"][0]
            self.assertEqual(n_2b["recipient_count"], 0)
            self.assertFalse(n_2b["approvable"])
            self.assertEqual(n_2b["unapprovable_reason"], "no_recipients")
            self.assertIsNone(n_2b["rendering_hash"])

            appr_2b = ops_http.post(
                f"/api/console/notices/{notice_2b}/approve",
                json={"reason": "Attempt to approve zero-recipient draft."},
            )
            self.assertEqual(appr_2b.status_code, 409, appr_2b.text)
            self.assertIn("0 recipients", appr_2b.json()["detail"])

        # ── (c) Missing sealed assessment (recipient_count=None) on a draft ──
        card_2c = self._submit_active_card(
            "Aspen North Archive humidity alarm triggered before assessment.",
            "r.t2.2c@example.edu",
        )
        sel_2c = select_and_fill(
            self.conn,
            tenant_id=T1,
            entities=["space-o05-2c-missing"],
            urgency="urgent",
            harm_correction=False,
        )
        with self.conn.transaction(), self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) "
                "VALUES (%s, %s, 0)",
                (T1, card_2c),
            )
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, urgency, "
                " safety_adjacent, harm_correction, template_release, template_id, template_slots) "
                "VALUES (%s, %s, 0, 'draft', 'seat-doors-access', 'urgent', false, false, %s, %s, %s) "
                "RETURNING notice_id::text",
                (T1, card_2c, sel_2c.release_id, sel_2c.template_id, as_json(sel_2c.slots)),
            )
            notice_2c = cur.fetchone()[0]

        # For campus-wide approver dean-rivera, missing sealed assessment surfaces
        # explicitly as unapprovable_reason='no_sealed_assessment' and POST /approve 409.
        # For zoned approver ops-lead, zone coverage fails closed when snap_id is None,
        # masking no_sealed_assessment behind no_approval_authority (and 403 on POST /approve).
        with self._api_client("dean-rivera") as dean_http:
            r_2c = dean_http.get(f"/api/console/cards/{card_2c}/notices")
            self.assertEqual(r_2c.status_code, 200, r_2c.text)
            n_2c = r_2c.json()["notices"][0]
            self.assertIsNone(n_2c["recipient_count"])
            self.assertFalse(n_2c["approvable"])
            self.assertEqual(n_2c["unapprovable_reason"], "no_sealed_assessment")
            self.assertIsNone(n_2c["rendering_hash"])

            appr_2c = dean_http.post(
                f"/api/console/notices/{notice_2c}/approve",
                json={"reason": "Attempt to approve draft with no sealed assessment."},
            )
            self.assertEqual(appr_2c.status_code, 409, appr_2c.text)
            self.assertIn("no sealed assessment", appr_2c.json()["detail"])

        # Note the live seat-dependent read vs write asymmetry on missing assessments:
        # GET /notices tells zoned approver ops-lead `no_approval_authority` (because
        # seat_may_decide fails closed when snap_id is None), whereas POST /approve
        # checks `snap is None` before zone coverage and returns 409 (`no sealed assessment`).
        with self._api_client("ops-lead") as ops_http:
            n_2c_ops = ops_http.get(f"/api/console/cards/{card_2c}/notices").json()["notices"][0]
            self.assertIsNone(n_2c_ops["recipient_count"])
            self.assertFalse(n_2c_ops["approvable"])
            self.assertEqual(n_2c_ops["unapprovable_reason"], "no_approval_authority")
            self.assertIsNone(n_2c_ops["rendering_hash"])
            appr_2c_ops = ops_http.post(
                f"/api/console/notices/{notice_2c}/approve",
                json={"reason": "Zoned approver attempt on unassessed draft."},
            )
            self.assertEqual(appr_2c_ops.status_code, 409, appr_2c_ops.text)
            self.assertIn("no sealed assessment", appr_2c_ops.json()["detail"])

        # ── Live Chrome 159 verification of all three states (signed in as dean-rivera) ──
        page = self.browser.new_isolated_page()
        try:
            # (a) Identical `✕ no case` on card_empty, card_unassessed, and fake_card_id.
            page.sign_in(self.base_url, "dean-rivera", card_id=card_empty)
            page.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').includes('no case') "
                "&& document.querySelector('section.ledgrid .lentry') !== null",
                desc="CaseRoom no-case and Ledger entries on card_empty",
            )
            msg_empty = page.eval(
                "return document.querySelector('section.caseroom .who')?.innerText || '';"
            )
            ledger_empty_dom = page.eval(
                "return document.querySelector('section.ledgrid')?.innerText || '';"
            )
            self.assertIn("✕ no case", msg_empty)
            self.assertIn(_FLAT_MISS_NOTICE, msg_empty)
            self.assertIn("Audience assessed", ledger_empty_dom)
            self.assertNotIn("recipient_count", ledger_empty_dom)

            for other_cid, label in (
                (card_unassessed, "unassessed card"),
                (fake_card_id, "nonexistent card UUID"),
            ):
                page.goto(f"{self.base_url}/console?card={other_cid}")
                page.wait_for(
                    "(document.querySelector('section.caseroom')?.innerText || '').includes('no case')",
                    desc=f"CaseRoom no-case on {label}",
                )
                msg_other = page.eval(
                    "return document.querySelector('section.caseroom .who')?.innerText || '';"
                )
                self.assertEqual(
                    msg_other,
                    msg_empty,
                    f"CaseRoom message differed between empty audience and {label}",
                )

            # (b) Draft with recipient_count=0: SignPanel does NOT mount (zero explanation).
            page.goto(f"{self.base_url}/console?card={card_2b}")
            page.wait_for(
                "document.querySelector('section.caseroom article.casenote') !== null",
                desc="CaseRoom notice card rendered for card_2b",
            )
            dom_2b = page.eval(
                """
                return {
                  caseroom: document.querySelector('section.caseroom')?.innerText || '',
                  signPanelCount: document.querySelectorAll('section.caseroom .theact:not(.refuseact)').length,
                  refusePanelCount: document.querySelectorAll('section.caseroom .theact.refuseact').length,
                };
                """
            )
            self.assertEqual(dom_2b["signPanelCount"], 0)
            self.assertEqual(dom_2b["refusePanelCount"], 1)
            for absent in ("0 people", "0 phones", "no_recipients", "Approve this notice"):
                self.assertNotIn(absent, dom_2b["caseroom"])

            # (c) Draft with recipient_count=None: SignPanel DOES mount with amber diagnostic
            # and unarmed Hold-to-Sign (zero signhold button inside SignPanel).
            page.goto(f"{self.base_url}/console?card={card_2c}")
            page.wait_for(
                "document.querySelector('section.caseroom .theact:not(.refuseact)') !== null",
                desc="SignPanel mounted for missing assessment on card_2c",
            )
            dom_2c = page.eval(
                """
                const sp = document.querySelector('section.caseroom .theact:not(.refuseact)');
                return {
                  signPanelText: sp ? sp.innerText : '',
                  warnText: sp?.querySelector('.terms b.warn')?.innerText || '',
                  signHoldButtons: sp ? sp.querySelectorAll('button.signhold').length : -1,
                  reasonInputs: sp ? sp.querySelectorAll('input.reasonin').length : -1,
                };
                """
            )
            self.assertIn(
                "no sealed assessment in this notice’s lineage",
                dom_2c["warnText"],
            )
            self.assertEqual(dom_2c["signHoldButtons"], 0)
            self.assertEqual(dom_2c["reasonInputs"], 0)
        finally:
            page.close()
        self._assert_ai_and_delivery_off()

    # ── TEST 3 ──────────────────────────────────────────────────────────────

    def test_3_desk_discoverable_vs_offline_examiner_reconstructible(self) -> None:
        """Prove the exact three-tier evidence boundary across live desk console
        (Tier 1), offline RFC-3161 verified `GET /export` (Tier 2), and DB-only
        tables/columns absent from BOTH (Tier 3), plus access controls and
        `access.export_generated` sealing."""
        card_t3 = self._submit_active_card(
            "Cedar North Conservatory west entry ramp snow melt system offline.",
            "r.t3.export@example.edu",
        )
        draft_t3 = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_t3,
            entities=["bldg-o05-t3"],
            owner_ref="seat-doors-access",
            now=self.now,
            urgency="urgent",
        )
        notice_t3 = draft_t3["notice_id"]
        snap_t3_1 = draft_t3["snapshot_id"]
        self.assertEqual(draft_t3["recipient_count"], 4)

        # Approve as ops-lead using live rendering_hash (delivery strictly OFF).
        with self._api_client("ops-lead") as ops_http:
            n_pre = ops_http.get(f"/api/console/cards/{card_t3}/notices").json()["notices"][0]
            self.assertTrue(n_pre["approvable"])
            self.assertIsNotNone(n_pre["rendering_hash"])
            r_appr = ops_http.post(
                f"/api/console/notices/{notice_t3}/approve",
                json={
                    "reason": "Verified Cedar North Conservatory ramp outage audience.",
                    "rendering_hash": n_pre["rendering_hash"],
                },
            )
            self.assertEqual(r_appr.status_code, 200, r_appr.text)
            approval_id_t3 = r_appr.json()["approval_id"]

        # Add 1 resident and run real reassess_notice (within-band +1 -> rides)
        # so impact.reassessed and spine.impact_deltas are both populated.
        with self.conn.cursor() as cur:
            self._add_membership(
                cur, "m-o05-t3-added", "space-o05-t3-dorm",
                phone=self._phone(2), email="m.o05.t3.added@example.edu",
            )
        re_t3 = reassess_notice(
            self.conn,
            tenant_id=T1,
            card_id=card_t3,
            notice_id=notice_t3,
            entities=["bldg-o05-t3"],
            now=self.now + timedelta(minutes=10),
        )
        self.assertEqual(re_t3["classification"], "rides")
        self.assertEqual(re_t3["previous_count"], 4)
        self.assertEqual(re_t3["recipient_count"], 5)
        snap_t3_2 = re_t3["snapshot_id"]

        # Fold all staged events & anchor with local synthetic RFC-3161 TSA.
        self._run_beat_no_delivery()
        self._run_beat_no_delivery()

        # Verify access controls on GET /export: unauthenticated 401 & shield-officer 403.
        with self._api_client() as anon:
            r401 = anon.get(f"/api/console/cards/{card_t3}/export")
            self.assertEqual(r401.status_code, 401)
        with self._api_client("shield-officer") as shield_http:
            r403 = shield_http.get(f"/api/console/cards/{card_t3}/export")
            self.assertEqual(r403.status_code, 403)
            self.assertEqual(r403.json()["detail"]["code"], "shield_seat")

        # Retrieve live console APIs (Tier 1) + export bundle (Tier 2) as dean-rivera.
        with self._api_client("dean-rivera") as dean_http:
            t1_notices = dean_http.get(f"/api/console/cards/{card_t3}/notices").json()
            t1_ledger = dean_http.get(f"/api/console/cards/{card_t3}/ledger").json()
            t1_holds = dean_http.get(f"/api/console/cards/{card_t3}/holds").json()
            t1_queue = dean_http.get("/api/console/queue").json()
            r_exp = dean_http.get(f"/api/console/cards/{card_t3}/export")
            self.assertEqual(r_exp.status_code, 200, r_exp.text)
            export_raw = r_exp.json()

        # Fold so access.export_generated is sealed into spine.events, then verify.
        self._run_beat_no_delivery()
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT actor_type, actor_ref, payload "
                "FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'access.export_generated'",
                (T1, card_t3),
            )
            exp_audit_rows = cur.fetchall()
            self.assertEqual(len(exp_audit_rows), 1)
            self.assertEqual(exp_audit_rows[0][0], "human")
            self.assertEqual(exp_audit_rows[0][1], "dean-rivera")

            # Fetch Tier 3 DB-only rows for explicit contrast.
            cur.execute(
                "SELECT snapshot_id::text, seeds, inclusion_traces, threshold_versions, "
                "       encode(memberships_digest, 'hex') "
                "FROM spine.impact_snapshots "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at, snapshot_id",
                (T1, card_t3),
            )
            db_snaps = cur.fetchall()
            self.assertEqual(len(db_snaps), 2)

            cur.execute(
                "SELECT approval_id::text, encode(rendering_hash, 'hex'), artifact "
                "FROM spine.approvals WHERE tenant_id = %s AND approval_id = %s",
                (T1, approval_id_t3),
            )
            db_appr_id, db_appr_rhash, db_appr_artifact = cur.fetchone()

            cur.execute(
                "SELECT delta_id::text, kind, direction, delta, cause, ratified_by "
                "FROM spine.impact_deltas WHERE tenant_id = %s AND card_id = %s",
                (T1, card_t3),
            )
            db_deltas = cur.fetchall()
            self.assertEqual(len(db_deltas), 1)

        # Offline verification of export bundle via proof/verify.py against local synthetic CA.
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
            json.dump(export_raw, tf)
            exp_path = tf.name
        try:
            bundle = read_export(exp_path)
        finally:
            os.unlink(exp_path)
        verdict = verify_export(bundle, trusted_ca_pem=self.trusted_ca_pem)
        self.assertTrue(verdict.ok, f"Offline verify_export failed: {verdict}")

        # ── Verify Tier 1 (Live Console APIs + Chrome 159) ──
        tier1_text = json.dumps([t1_notices, t1_ledger, t1_holds, t1_queue])
        for not_in_tier1 in (
            GRAPH_RELEASE,
            CRITERIA_VERSION,
            "sis.legacy_t3",
            "space-o05-t3-empty",
            "bldg-o05-t3",
            snap_t3_1,
            snap_t3_2,
            "within band",
            "criteria_trace",
            "high_need",
        ):
            self.assertNotIn(not_in_tier1, tier1_text)

        # ── Verify Tier 2 (Offline Verified Export, NOT on Live Console) ──
        card_events = [e for e in export_raw["events"] if e["card_id"] == card_t3]
        exp_assessed = [e for e in card_events if e["literal"] == "impact.assessed"]
        exp_reassessed = [e for e in card_events if e["literal"] == "impact.reassessed"]
        exp_approved = [e for e in card_events if e["literal"] == "notice.approved"]
        self.assertEqual(len(exp_assessed), 2)
        self.assertEqual(len(exp_reassessed), 1)
        self.assertEqual(len(exp_approved), 1)

        a1 = exp_assessed[0]["payload"]
        self.assertEqual(sorted(a1.keys()), EXPECTED_IMPACT_ASSESSED_KEYS)
        self.assertEqual(a1["snapshot_id"], snap_t3_1)
        self.assertEqual(a1["recipient_count"], 4)
        self.assertEqual(a1["criteria_version"], CRITERIA_VERSION)
        self.assertEqual(a1["graph_release_ref"], GRAPH_RELEASE)
        self.assertEqual(a1["stale_sources"], ["sis.legacy_t3"])
        self.assertEqual(
            a1["entities_without_people"],
            ["route-o05-t3-ramp", "space-o05-t3-empty"],
        )

        ra = exp_reassessed[0]["payload"]
        self.assertEqual(
            sorted(ra.keys()),
            ["cause", "classification", "notice_id", "previous_count", "recipient_count", "snapshot_id"],
        )
        self.assertEqual(ra["notice_id"], notice_t3)
        self.assertEqual(ra["classification"], "rides")
        self.assertIn("+1 within band", ra["cause"])
        self.assertEqual(ra["previous_count"], 4)
        self.assertEqual(ra["recipient_count"], 5)
        self.assertEqual(ra["snapshot_id"], snap_t3_2)

        ap = exp_approved[0]["payload"]
        self.assertEqual(sorted(ap.keys()), ["approval_id", "notice_id"])
        self.assertEqual(ap["approval_id"], approval_id_t3)
        self.assertEqual(ap["notice_id"], notice_t3)
        self.assertEqual(exp_approved[0]["actor_ref"], "ops-lead")

        # ── Verify Tier 3 (DB-Only: ABSENT from BOTH Live Console AND Offline Export) ──
        # Confirm Tier 3 values exist in DB first.
        self.assertEqual(db_snaps[0][1], ["bldg-o05-t3"])  # seeds
        self.assertEqual(len(db_snaps[0][2]), 4)  # inclusion_traces
        self.assertEqual(sum(1 for t in db_snaps[0][2] if t["high_need"]), 1)
        self.assertIn("depth_bound", db_snaps[0][3])  # threshold_versions
        self.assertEqual(len(db_snaps[0][4]), 64)  # memberships_digest hex
        self.assertEqual(db_appr_id, approval_id_t3)
        self.assertIn("criteria_trace", db_appr_artifact)
        self.assertEqual(
            sum(b["people"] for b in db_appr_artifact["criteria_trace"] if b["high_need"]),
            1,
        )
        self.assertEqual(db_appr_artifact["sample_suppressed"], "below_k")
        self.assertEqual(db_appr_artifact["k_threshold"], K_THRESHOLD)
        self.assertEqual(db_deltas[0][1:3], ("reassessed", "addition"))

        # Assert NONE of Tier 3's structural keys or identifiers appear in the
        # verified export bundle or live console responses.
        export_keys = _collect_all_json_keys(export_raw)
        for db_only_key in (
            "seeds",
            "inclusion_traces",
            "threshold_versions",
            "memberships_digest",
            "criteria_trace",
            "high_need",
            "sample",
            "sample_suppressed",
            "k_threshold",
            "delta_id",
            "impact_deltas",
            "rendering_hash",
        ):
            self.assertNotIn(db_only_key, export_keys)

        export_text = json.dumps(export_raw)
        for db_only_val in (
            db_snaps[0][4],       # memberships_digest hex
            db_appr_rhash,        # approval rendering_hash hex
            db_deltas[0][0],      # impact_deltas.delta_id
            "bldg-o05-t3",        # impact_snapshots.seeds value (not in impact.assessed)
            "below_k",
        ):
            self.assertNotIn(db_only_val, export_text)
            self.assertNotIn(db_only_val, tier1_text)

        # Also verify live Chrome 159 CaseRoom + Ledger for Tier 1 + Export link.
        page = self.browser.new_isolated_page()
        try:
            page.sign_in(self.base_url, "dean-rivera", card_id=card_t3)
            page.wait_for(
                "document.querySelector('section.ledgrid a.sealbtn') !== null "
                "&& (document.querySelector('section.ledgrid')?.innerText || '').includes('impact.reassessed')",
                desc="Ledger with Export sealed proof link rendered for card_t3",
            )
            t3_dom = page.eval(
                """
                const a = document.querySelector('section.ledgrid a.sealbtn');
                return {
                  href: a ? a.getAttribute('href') : null,
                  mainText: document.querySelector('main.console')?.innerText || '',
                };
                """
            )
            self.assertEqual(t3_dom["href"], f"/api/console/cards/{card_t3}/export")
            for not_in_chrome in (
                GRAPH_RELEASE,
                CRITERIA_VERSION,
                "sis.legacy_t3",
                "space-o05-t3-empty",
                "bldg-o05-t3",
                snap_t3_1,
                snap_t3_2,
                "within band",
                "high_need",
                "criteria_trace",
            ):
                self.assertNotIn(not_in_chrome, t3_dom["mainText"])
        finally:
            page.close()

        self._assert_ai_and_delivery_off()

    # ── TEST 4 ──────────────────────────────────────────────────────────────

    def test_4_unchanged_audience_vs_changed_audience_distinct(self) -> None:
        """Keep unchanged vs changed audiences distinct across BOTH pre-sign
        and post-approval (delivery OFF) without recreating O06/O07's equal-count
        2-for-2 member swap:
        (a) Pre-sign UNCHANGED re-assessment -> new snapshot_id, same digest/count,
            changed rendering_hash, 409 stale review on open tab with zero UI distinction.
        (b) Pre-sign CHANGED assessment (2 -> 3) -> count & hash change, stale 409,
            reloaded UI shows 3 with zero diff from prior 2.
        (c) Post-approval UNCHANGED reassess_notice -> new snapshot, rides (+0),
            impact_deltas(previous==current), impact.reassessed, approval_id preserved.
        (d) Post-approval within-band growth (+1, 3 -> 4) reassess_notice -> rides,
            state='approved' preserved with signed artifact.recipient_count==3 while
            NEWEST_SNAPSHOT==4; verify live API & Chrome CaseRoom display.
        (e) Post-approval criteria change (invalidated) AND out-of-band growth
            (+21 -> retouch) -> approval_id cleared, pending_approval, SignPanel
            remounts with zero explanation of invalidation or change."""
        # ── (a) Pre-sign UNCHANGED re-assessment ──
        card_4a = self._submit_active_card(
            "Aspen Studio A south door closer leaking oil.",
            "r.t4.4a@example.edu",
        )
        d4a = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_4a,
            entities=["space-o05-4a"],
            owner_ref="seat-doors-access",
            now=self.now,
            urgency="urgent",
        )
        notice_4a = d4a["notice_id"]
        snap_4a_1 = d4a["snapshot_id"]
        self.assertEqual(d4a["recipient_count"], 2)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT encode(memberships_digest, 'hex'), inclusion_traces "
                "FROM spine.impact_snapshots WHERE tenant_id = %s AND snapshot_id = %s",
                (T1, snap_4a_1),
            )
            digest_4a_1, traces_4a_1 = cur.fetchone()

        with self._api_client("ops-lead") as ops_http:
            n_4a_before = ops_http.get(f"/api/console/cards/{card_4a}/notices").json()["notices"][0]
            hash_4a_1 = n_4a_before["rendering_hash"]
            self.assertIsNotNone(hash_4a_1)

        page = self.browser.new_isolated_page()
        try:
            page.sign_in(self.base_url, "ops-lead", card_id=card_4a)
            page.wait_for(
                "document.querySelector('section.caseroom .theact:not(.refuseact) button.signhold') !== null",
                desc="CaseRoom SignPanel mounted for card_4a",
            )
            caseroom_4a_before = page.eval(
                "return document.querySelector('section.caseroom')?.innerText || '';"
            )
            self.assertIn("2 people in the bound audience", caseroom_4a_before)
            page.set_input(f"#why-{notice_4a}", "Approving Aspen Studio A notice at 2 recipients.")

            # Re-run _assess with IDENTICAL entities, IDENTICAL people, IDENTICAL criteria, IDENTICAL now.
            re_4a = _assess(
                self.conn,
                tenant_id=T1,
                card_id=card_4a,
                entities=["space-o05-4a"],
                now=self.now,
            )
            snap_4a_2 = re_4a["snapshot_id"]
            self.assertNotEqual(snap_4a_2, snap_4a_1)
            self.assertEqual(re_4a["recipient_count"], 2)

            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT encode(memberships_digest, 'hex'), inclusion_traces "
                    "FROM spine.impact_snapshots WHERE tenant_id = %s AND snapshot_id = %s",
                    (T1, snap_4a_2),
                )
                digest_4a_2, traces_4a_2 = cur.fetchone()
            self.assertEqual(digest_4a_2, digest_4a_1)
            self.assertEqual(traces_4a_2, traces_4a_1)

            with self._api_client("ops-lead") as ops_http:
                n_4a_after = ops_http.get(f"/api/console/cards/{card_4a}/notices").json()["notices"][0]
                hash_4a_2 = n_4a_after["rendering_hash"]
            # rendering_hash changed solely because rendering_artifact binds snapshot_id.
            self.assertNotEqual(hash_4a_2, hash_4a_1)
            self.assertEqual(n_4a_after["recipient_count"], 2)

            # Open Chrome tab still holds hash_4a_1 -> Hold-to-Sign gets 409 stale review
            # even though ZERO people and ZERO words changed!
            page.browser.clear_events(page.session_id)
            page.hold_button("section.caseroom .theact:not(.refuseact) button.signhold")
            page.wait_for_network_response(f"/api/console/notices/{notice_4a}/approve", status=409)
            page.wait_for(
                "(document.querySelector('section.caseroom p.refused')?.innerText || '').length > 0",
                desc="409 stale refusal rendered on unchanged re-assessment",
            )
            refused_4a = page.eval(
                "return document.querySelector('section.caseroom p.refused')?.innerText || '';"
            )
            self.assertEqual(refused_4a, STALE_REVIEW_MESSAGE)
            caseroom_4a_after = page.eval(
                "return document.querySelector('section.caseroom')?.innerText || '';"
            )
            self.assertIn("2 people in the bound audience", caseroom_4a_after)
            self.assertNotIn("unchanged", caseroom_4a_after.lower())

            # ── (b) Pre-sign CHANGED assessment (count change 2 -> 3) ──
            card_4b = self._submit_active_card(
                "Aspen Studio B fire door magnetic hold-open released.",
                "r.t4.4b@example.edu",
            )
            d4b = assess_and_draft(
                self.conn,
                tenant_id=T1,
                card_id=card_4b,
                entities=["space-o05-4b"],
                owner_ref="seat-doors-access",
                now=self.now,
                urgency="urgent",
            )
            notice_4b = d4b["notice_id"]
            self.assertEqual(d4b["recipient_count"], 2)

            with self._api_client("ops-lead") as ops_http:
                hash_4b_1 = ops_http.get(
                    f"/api/console/cards/{card_4b}/notices"
                ).json()["notices"][0]["rendering_hash"]

            # Add 3rd resident and seal new assessment (2 -> 3).
            with self.conn.cursor() as cur:
                self._add_membership(
                    cur, "m-o05-4b-3", "space-o05-4b",
                    phone=self._phone(2), email="m.o05.4b.3@example.edu",
                )
            re_4b = _assess(
                self.conn,
                tenant_id=T1,
                card_id=card_4b,
                entities=["space-o05-4b"],
                now=self.now + timedelta(minutes=2),
            )
            self.assertEqual(re_4b["recipient_count"], 3)

            with self._api_client("ops-lead") as ops_http:
                n_4b_2 = ops_http.get(f"/api/console/cards/{card_4b}/notices").json()["notices"][0]
                hash_4b_2 = n_4b_2["rendering_hash"]
                self.assertEqual(n_4b_2["recipient_count"], 3)
                self.assertNotEqual(hash_4b_2, hash_4b_1)

                # Stale approve with hash_4b_1 returns 409.
                r409_4b = ops_http.post(
                    f"/api/console/notices/{notice_4b}/approve",
                    json={"reason": "Stale 2-person approval.", "rendering_hash": hash_4b_1},
                )
                self.assertEqual(r409_4b.status_code, 409)
                self.assertEqual(r409_4b.json()["detail"], STALE_REVIEW_MESSAGE)

            # Reloaded Chrome CaseRoom shows 3 with ZERO diff from prior 2.
            page.goto(f"{self.base_url}/console?card={card_4b}")
            page.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').includes('3 people in the bound audience')",
                desc="CaseRoom showing 3 people after count growth 2 -> 3",
            )
            caseroom_4b = page.eval(
                "return document.querySelector('section.caseroom')?.innerText || '';"
            )
            self.assertIn("3 people in the bound audience", caseroom_4b)
            self.assertIn("3 phones will ring.", caseroom_4b)
            for no_diff in ("2 people", "+1", "previous", "was 2", "2 -> 3"):
                self.assertNotIn(no_diff, caseroom_4b)

            # ── (c) Post-approval UNCHANGED reassess_notice (delivery OFF) ──
            with self._api_client("ops-lead") as ops_http:
                r_ok_4b = ops_http.post(
                    f"/api/console/notices/{notice_4b}/approve",
                    json={
                        "reason": "Verified 3-person Aspen Studio B audience.",
                        "rendering_hash": hash_4b_2,
                    },
                )
                self.assertEqual(r_ok_4b.status_code, 200, r_ok_4b.text)
                appr_4b = r_ok_4b.json()["approval_id"]

            re_4c = reassess_notice(
                self.conn,
                tenant_id=T1,
                card_id=card_4b,
                notice_id=notice_4b,
                entities=["space-o05-4b"],
                now=self.now + timedelta(minutes=4),
            )
            self.assertEqual(re_4c["classification"], "rides")
            self.assertEqual(re_4c["previous_count"], 3)
            self.assertEqual(re_4c["recipient_count"], 3)
            snap_4c = re_4c["snapshot_id"]

            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT state, approval_id::text FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T1, notice_4b),
                )
                self.assertEqual(cur.fetchone(), ("approved", appr_4b))
                cur.execute(
                    "SELECT kind, direction, delta, cause, ratified_by "
                    "FROM spine.impact_deltas WHERE tenant_id = %s AND card_id = %s "
                    "ORDER BY created_at, delta_id",
                    (T1, card_4b),
                )
                deltas_4c = cur.fetchall()
                self.assertEqual(len(deltas_4c), 1)
                self.assertEqual(deltas_4c[0][0], "reassessed")
                self.assertEqual(deltas_4c[0][1], "addition")
                self.assertEqual(
                    deltas_4c[0][2],
                    {"previous": 3, "current": 3, "snapshot_id": snap_4c},
                )
                self.assertIn("+0 within band", deltas_4c[0][3])
                self.assertIsNone(deltas_4c[0][4])

            # ── (d) Post-approval CHANGED within-band growth (+1, 3 -> 4) ──
            with self.conn.cursor() as cur:
                self._add_membership(
                    cur, "m-o05-4b-4", "space-o05-4b",
                    phone=self._phone(3), email="m.o05.4b.4@example.edu",
                )
            re_4d = reassess_notice(
                self.conn,
                tenant_id=T1,
                card_id=card_4b,
                notice_id=notice_4b,
                entities=["space-o05-4b"],
                now=self.now + timedelta(minutes=6),
            )
            self.assertEqual(re_4d["classification"], "rides")
            self.assertEqual(re_4d["previous_count"], 3)
            self.assertEqual(re_4d["recipient_count"], 4)
            snap_4d = re_4d["snapshot_id"]

            self._run_beat_no_delivery()

            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT n.state, n.approval_id::text, "
                    "       (a.artifact->>'recipient_count')::int "
                    "FROM spine.notices n "
                    "JOIN spine.approvals a "
                    "  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
                    "WHERE n.tenant_id = %s AND n.notice_id = %s",
                    (T1, notice_4b),
                )
                self.assertEqual(cur.fetchone(), ("approved", appr_4b, 3))
                cur.execute(
                    "SELECT delta, cause FROM spine.impact_deltas "
                    "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at, delta_id",
                    (T1, card_4b),
                )
                deltas_4d = cur.fetchall()
                self.assertEqual(len(deltas_4d), 2)
                self.assertEqual(
                    deltas_4d[1][0],
                    {"previous": 3, "current": 4, "snapshot_id": snap_4d},
                )
                self.assertIn("+1 within band", deltas_4d[1][1])

            # Inspect live API & Chrome 159 CaseRoom after within-band rides (+1: 3 -> 4).
            with self._api_client("ops-lead") as ops_http:
                n_4d = ops_http.get(f"/api/console/cards/{card_4b}/notices").json()["notices"][0]
            # API returns state='approved' + ops-lead's original approval (signed at 3)
            # alongside NEWEST_SNAPSHOT recipient_count == 4 (silent drift vs signed artifact 3)!
            self.assertEqual(n_4d["state"], "approved")
            self.assertEqual(n_4d["approval"]["approver_ref"], "ops-lead")
            self.assertEqual(n_4d["recipient_count"], 4)

            page.goto(f"{self.base_url}/console?card={card_4b}")
            page.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').toLowerCase().includes('signed, not yet sent') "
                "&& (document.querySelector('section.ledgrid')?.innerText || '').includes('impact.reassessed')",
                desc="CaseRoom approved & Ledger impact.reassessed rendered for card_4b",
            )
            dom_4d = page.eval(
                """
                return {
                  caseroom: document.querySelector('section.caseroom')?.innerText || '',
                  signPanelCount: document.querySelectorAll('section.caseroom .theact:not(.refuseact)').length,
                  ledger: document.querySelector('section.ledgrid')?.innerText || '',
                };
                """
            )
            # On an approved notice, CaseRoom does NOT mount SignPanel and displays NO
            # recipient count at all, nor any disclosure of rides / +1 / signed 3 vs current 4.
            self.assertEqual(dom_4d["signPanelCount"], 0)
            for undisclosed in ("rides", "+1", "4 people", "3 people", "within band"):
                self.assertNotIn(undisclosed, dom_4d["caseroom"])
            # Ledger shows raw literal `impact.reassessed` with zero values.
            self.assertIn("impact.reassessed", dom_4d["ledger"])
            self.assertIn("by notify.reassess · a system job", dom_4d["ledger"])
            self.assertNotIn("rides", dom_4d["ledger"])

            # ── (e1) Post-approval CHANGED criteria version -> invalidated ──
            re_4e1 = reassess_notice(
                self.conn,
                tenant_id=T1,
                card_id=card_4b,
                notice_id=notice_4b,
                entities=["space-o05-4b"],
                now=self.now + timedelta(minutes=8),
                criteria_version="criteria/v2",
            )
            self.assertEqual(re_4e1["classification"], "invalidated")
            self.assertEqual(re_4e1["recipient_count"], 4)

            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT state, approval_id FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T1, notice_4b),
                )
                self.assertEqual(cur.fetchone(), ("pending_approval", None))

            with self._api_client("ops-lead") as ops_http:
                n_4e1 = ops_http.get(f"/api/console/cards/{card_4b}/notices").json()["notices"][0]
            self.assertEqual(n_4e1["state"], "pending_approval")
            self.assertIsNone(n_4e1["approval"])
            self.assertTrue(n_4e1["approvable"])
            self.assertEqual(n_4e1["recipient_count"], 4)
            self.assertIsNotNone(n_4e1["rendering_hash"])
            self.assertNotEqual(n_4e1["rendering_hash"], hash_4b_2)

            page.goto(f"{self.base_url}/console?card={card_4b}")
            page.wait_for(
                "document.querySelector('section.caseroom .theact:not(.refuseact) button.signhold') !== null "
                "&& (document.querySelector('section.caseroom')?.innerText || '').includes('4 people in the bound audience')",
                desc="CaseRoom SignPanel remounted after criteria invalidation",
            )
            caseroom_4e1 = page.eval(
                "return document.querySelector('section.caseroom')?.innerText || '';"
            )
            self.assertIn("4 people in the bound audience", caseroom_4e1)
            self.assertIn("4 phones will ring.", caseroom_4e1)
            self.assertIn("not yet — no human has signed this notice", caseroom_4e1)
            for unexplained in ("invalidated", "criteria/v2", "criteria/v1", "criteria changed", "prior approval"):
                self.assertNotIn(unexplained, caseroom_4e1.lower())

            # ── (e2) Post-approval out-of-band growth (+21 -> retouch) ──
            card_4e2 = self._submit_active_card(
                "Aspen Lecture Hall C east vestibule ramp blocked for repair.",
                "r.t4.4e2@example.edu",
            )
            d4e2 = assess_and_draft(
                self.conn,
                tenant_id=T1,
                card_id=card_4e2,
                entities=["space-o05-4e2"],
                owner_ref="seat-doors-access",
                now=self.now,
                urgency="urgent",
            )
            notice_4e2 = d4e2["notice_id"]
            self.assertEqual(d4e2["recipient_count"], 2)

            with self._api_client("ops-lead") as ops_http:
                n_4e2_pre = ops_http.get(f"/api/console/cards/{card_4e2}/notices").json()["notices"][0]
                hash_4e2_pre = n_4e2_pre["rendering_hash"]
                r_ok_4e2 = ops_http.post(
                    f"/api/console/notices/{notice_4e2}/approve",
                    json={
                        "reason": "Verified initial 2-person Lecture Hall C audience.",
                        "rendering_hash": hash_4e2_pre,
                    },
                )
                self.assertEqual(r_ok_4e2.status_code, 200, r_ok_4e2.text)

            # Add 21 fictional residents -> 2 -> 23 (+21 > max(int(2*0.10), 20) == 20 -> retouch).
            with self.conn.cursor() as cur:
                for i in range(21):
                    self._add_membership(
                        cur,
                        f"m-o05-4e2-add-{i + 1:02d}",
                        "space-o05-4e2",
                        phone=self._phone(i),
                        email=f"m.o05.4e2.add{i + 1:02d}@example.edu",
                    )

            re_4e2 = reassess_notice(
                self.conn,
                tenant_id=T1,
                card_id=card_4e2,
                notice_id=notice_4e2,
                entities=["space-o05-4e2"],
                now=self.now + timedelta(minutes=10),
            )
            self.assertEqual(re_4e2["classification"], "retouch")
            self.assertEqual(re_4e2["previous_count"], 2)
            self.assertEqual(re_4e2["recipient_count"], 23)

            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT state, approval_id FROM spine.notices "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (T1, notice_4e2),
                )
                self.assertEqual(cur.fetchone(), ("pending_approval", None))

            with self._api_client("ops-lead") as ops_http:
                n_4e2_post = ops_http.get(f"/api/console/cards/{card_4e2}/notices").json()["notices"][0]
            self.assertEqual(n_4e2_post["state"], "pending_approval")
            self.assertIsNone(n_4e2_post["approval"])
            self.assertTrue(n_4e2_post["approvable"])
            self.assertEqual(n_4e2_post["recipient_count"], 23)
            self.assertIsNotNone(n_4e2_post["rendering_hash"])
            self.assertNotEqual(n_4e2_post["rendering_hash"], hash_4e2_pre)

            page.goto(f"{self.base_url}/console?card={card_4e2}")
            page.wait_for(
                "document.querySelector('section.caseroom .theact:not(.refuseact) button.signhold') !== null "
                "&& (document.querySelector('section.caseroom')?.innerText || '').includes('23 people in the bound audience')",
                desc="CaseRoom SignPanel remounted after out-of-band +21 retouch",
            )
            caseroom_4e2 = page.eval(
                "return document.querySelector('section.caseroom')?.innerText || '';"
            )
            self.assertIn("23 people in the bound audience", caseroom_4e2)
            self.assertIn("23 phones will ring.", caseroom_4e2)
            self.assertIn("not yet — no human has signed this notice", caseroom_4e2)
            for unexplained in ("retouch", "+21", "beyond band", "was 2", "2 people"):
                self.assertNotIn(unexplained, caseroom_4e2.lower())
        finally:
            page.close()
        self._assert_ai_and_delivery_off()

    # ── TEST 5 ──────────────────────────────────────────────────────────────

    def test_5_audience_privacy_holder_review_ai_delivery_off_and_control(self) -> None:
        """Prove:
        - >K_THRESHOLD (6-person) audience populates `sample` (5 refs) internally in
          `rendering_artifact`, yet ZERO member_ref/phone/email/endpoint/sample UUIDs
          leak across ALL console read API JSON responses or Chrome 159 DOM.
        - Holder-only & authority separation across unauthenticated (401),
          shield-officer (403), non-approver r-okafor (`no_approval_authority` + 403),
          zoned approver ops-lead (approvable on Zone A, refused on Zone B — indirect
          zone-scoping signal without naming seeds/zones), and campus-wide dean-rivera
          (approvable on both Zone A and Zone B).
        - Zero `delivery_projections`, zero `ai_runs`, and byte-identical untouched
          control card before and after all exercises."""
        reporter_a = "r.t5.zonea@example.edu"
        card_za = self._submit_active_card(
            "Aspen Commons Study Wing west entry door latch obstructed.",
            reporter_a,
        )
        d_za = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_za,
            entities=["space-o05-zone-a"],
            owner_ref="seat-doors-access",
            now=self.now,
            urgency="urgent",
        )
        notice_za = d_za["notice_id"]
        snap_za = d_za["snapshot_id"]
        self.assertEqual(d_za["recipient_count"], 6)
        self.assertGreater(d_za["recipient_count"], K_THRESHOLD)

        card_zb = self._submit_active_card(
            "Birch South Reading Room entry intercom unresponsive.",
            "r.t5.zoneb@example.edu",
        )
        d_zb = assess_and_draft(
            self.conn,
            tenant_id=T1,
            card_id=card_zb,
            entities=["space-o05-zone-b"],
            owner_ref="seat-doors-access",
            now=self.now,
            urgency="urgent",
        )
        notice_zb = d_zb["notice_id"]
        self.assertEqual(d_zb["recipient_count"], 2)

        self._run_beat_no_delivery()

        # Verify internally that compose.rendering_artifact populates 5 sample refs
        # and sets sample_suppressed = None when recipient_count == 6 > K_THRESHOLD.
        art_za = rendering_artifact(
            self.conn,
            tenant_id=T1,
            snapshot_id=snap_za,
            notice_id=notice_za,
        )
        self.assertEqual(art_za["recipient_count"], 6)
        self.assertEqual(art_za["k_threshold"], 5)
        self.assertIsNone(art_za["sample_suppressed"])
        self.assertEqual(len(art_za["sample"]), 5)
        all_member_ids = {m["membership_id"] for m in self.t5_privacy_members}
        self.assertTrue(set(art_za["sample"]).issubset(all_member_ids))

        # Collect ALL sensitive tokens that must NEVER appear in console APIs or DOM.
        forbidden_tokens: list[str] = [reporter_a]
        for m in self.t5_privacy_members:
            forbidden_tokens.extend([
                m["member_ref"],
                m["phone"],
                m["phone"][-7:],
                m["email"],
                m["membership_id"],
            ])

        # Fetch ALL console read API JSON responses as campus-wide dean-rivera.
        with self._api_client("dean-rivera") as dean_http:
            api_payloads: dict[str, Any] = {}
            for path in (
                "/api/console/queue",
                f"/api/console/cards/{card_za}/notices",
                f"/api/console/cards/{card_za}/ledger",
                f"/api/console/cards/{card_za}/holds",
                f"/api/console/cards/{card_za}/evidence",
                f"/api/console/cards/{card_za}/late-disposition",
                "/api/console/escalations",
                "/api/console/stale",
                "/api/console/dispatch",
                "/api/console/send-posture",
            ):
                resp = dean_http.get(path)
                self.assertEqual(resp.status_code, 200, f"GET {path} failed: {resp.text}")
                api_payloads[path] = resp.json()

        serialized_apis = json.dumps(api_payloads)
        for tok in forbidden_tokens:
            self.assertNotIn(tok, serialized_apis, f"Privacy leak in console APIs: {tok!r}")

        # ── Unauthenticated (401) & shield-officer (403) gates ──
        guarded_gets = (
            "/api/console/queue",
            f"/api/console/cards/{card_za}/notices",
            f"/api/console/cards/{card_za}/ledger",
            f"/api/console/cards/{card_za}/holds",
            f"/api/console/cards/{card_za}/export",
        )
        with self._api_client() as anon:
            for path in guarded_gets:
                self.assertEqual(anon.get(path).status_code, 401, path)
            self.assertEqual(
                anon.post(
                    f"/api/console/notices/{notice_za}/approve",
                    json={"reason": "Unauthenticated attempt."},
                ).status_code,
                401,
            )

        with self._api_client("shield-officer") as shield_http:
            for path in guarded_gets:
                r = shield_http.get(path)
                self.assertEqual(r.status_code, 403, f"{path}: {r.text}")
                self.assertEqual(r.json()["detail"]["code"], "shield_seat")
            r_ap = shield_http.post(
                f"/api/console/notices/{notice_za}/approve",
                json={"reason": "Shield seat attempt."},
            )
            self.assertEqual(r_ap.status_code, 403)
            self.assertEqual(r_ap.json()["detail"]["code"], "shield_seat")

        # ── Non-approver r-okafor (on_call only) ──
        with self._api_client("r-okafor") as okafor_http:
            n_za_ok = okafor_http.get(f"/api/console/cards/{card_za}/notices").json()["notices"][0]
            self.assertFalse(n_za_ok["approvable"])
            self.assertEqual(n_za_ok["unapprovable_reason"], "no_approval_authority")
            self.assertIsNone(n_za_ok["rendering_hash"])
            self.assertEqual(n_za_ok["approvable_detail"], APPROVER_AUTHORITY_MESSAGE)
            r_ok_403 = okafor_http.post(
                f"/api/console/notices/{notice_za}/approve",
                json={"reason": "Non-approver attempt."},
            )
            self.assertEqual(r_ok_403.status_code, 403)
            self.assertEqual(r_ok_403.json()["detail"], APPROVER_AUTHORITY_MESSAGE)

        # ── Zoned approver ops-lead (Zone A allowed, Zone B refused) ──
        with self._api_client("ops-lead") as ops_http:
            n_za_ops = ops_http.get(f"/api/console/cards/{card_za}/notices").json()["notices"][0]
            self.assertTrue(n_za_ops["approvable"])
            self.assertIsNotNone(n_za_ops["rendering_hash"])

            n_zb_ops = ops_http.get(f"/api/console/cards/{card_zb}/notices").json()["notices"][0]
            self.assertFalse(n_zb_ops["approvable"])
            self.assertEqual(n_zb_ops["unapprovable_reason"], "no_approval_authority")
            self.assertIsNone(n_zb_ops["rendering_hash"])
            self.assertEqual(n_zb_ops["approvable_detail"], APPROVER_AUTHORITY_MESSAGE)

            r_zb_403 = ops_http.post(
                f"/api/console/notices/{notice_zb}/approve",
                json={"reason": "Zone A approver attempting Zone B approval."},
            )
            self.assertEqual(r_zb_403.status_code, 403)
            self.assertEqual(r_zb_403.json()["detail"], APPROVER_AUTHORITY_MESSAGE)

        # ── Campus-wide approver dean-rivera (both Zone A and Zone B approvable) ──
        with self._api_client("dean-rivera") as dean_http:
            n_za_dean = dean_http.get(f"/api/console/cards/{card_za}/notices").json()["notices"][0]
            n_zb_dean = dean_http.get(f"/api/console/cards/{card_zb}/notices").json()["notices"][0]
            self.assertTrue(n_za_dean["approvable"])
            self.assertIsNotNone(n_za_dean["rendering_hash"])
            self.assertTrue(n_zb_dean["approvable"])
            self.assertIsNotNone(n_zb_dean["rendering_hash"])

        # ── Live Chrome 159 DOM privacy + role-separation check ──
        # 1) dean-rivera on 6-person Zone A card: zero privacy leaks anywhere in DOM text or HTML.
        p_dean = self.browser.new_isolated_page()
        p_okafor = self.browser.new_isolated_page()
        p_ops = self.browser.new_isolated_page()
        try:
            p_dean.sign_in(self.base_url, "dean-rivera", card_id=card_za)
            p_dean.wait_for(
                "(document.querySelector('section.caseroom')?.innerText || '').includes('6 people in the bound audience') "
                "&& document.querySelector('section.ledgrid .lentry') !== null",
                desc="dean-rivera CaseRoom & Ledger on 6-person Zone A card",
            )
            dean_dom = p_dean.eval(
                """
                const main = document.querySelector('main.console');
                return {
                  text: main ? main.innerText : '',
                  html: main ? main.innerHTML : '',
                };
                """
            )
            self.assertIn("6 people in the bound audience", dean_dom["text"])
            self.assertIn("6 phones will ring.", dean_dom["text"])
            self.assertIn("Recipient identities are withheld from this seat", dean_dom["text"])
            for tok in forbidden_tokens:
                self.assertNotIn(tok, dean_dom["text"], f"Privacy leak in Chrome text: {tok!r}")
                self.assertNotIn(tok, dean_dom["html"], f"Privacy leak in Chrome HTML: {tok!r}")

            # 2) r-okafor (non-approver) on card_za: neither SignPanel nor RefusePanel mounts;
            # authority refusal sentence renders.
            p_okafor.sign_in(self.base_url, "r-okafor", card_id=card_za)
            p_okafor.wait_for(
                "document.querySelector('section.caseroom article.casenote') !== null",
                desc="r-okafor CaseRoom rendered on card_za",
            )
            okafor_dom = p_okafor.eval(
                """
                return {
                  caseroom: document.querySelector('section.caseroom')?.innerText || '',
                  actPanels: document.querySelectorAll('section.caseroom .theact').length,
                };
                """
            )
            self.assertEqual(okafor_dom["actPanels"], 0)
            self.assertIn(APPROVER_AUTHORITY_MESSAGE, okafor_dom["caseroom"])

            # 3) ops-lead on Zone A (SignPanel mounts) vs Zone B (SignPanel withheld +
            # indirect zone-scoping signal without naming seeds or zone-south/bldg-birch).
            p_ops.sign_in(self.base_url, "ops-lead", card_id=card_za)
            p_ops.wait_for(
                "document.querySelector('section.caseroom .theact:not(.refuseact) button.signhold') !== null",
                desc="ops-lead SignPanel mounted on Zone A card_za",
            )

            p_ops.goto(f"{self.base_url}/console?card={card_zb}")
            p_ops.wait_for(
                "document.querySelector('section.caseroom article.casenote') !== null",
                desc="ops-lead CaseRoom rendered on Zone B card_zb",
            )
            ops_zb_dom = p_ops.eval(
                """
                return {
                  caseroom: document.querySelector('section.caseroom')?.innerText || '',
                  actPanels: document.querySelectorAll('section.caseroom .theact').length,
                };
                """
            )
            self.assertEqual(ops_zb_dom["actPanels"], 0)
            self.assertIn(APPROVER_AUTHORITY_MESSAGE, ops_zb_dom["caseroom"])
            # Indirect zone-scoping refusal never names the seeds or zone IDs.
            for omitted_zone in ("zone-south", "zone-north", "bldg-birch", "space-o05-zone-b"):
                self.assertNotIn(omitted_zone, ops_zb_dom["caseroom"])

            # 4) dean-rivera CAN mount SignPanel and approve BOTH Zone A and Zone B (delivery OFF).
            p_dean.goto(f"{self.base_url}/console?card={card_zb}")
            p_dean.wait_for(
                "document.querySelector('section.caseroom .theact:not(.refuseact) button.signhold') !== null",
                desc="dean-rivera SignPanel mounted on Zone B card_zb",
            )
        finally:
            p_dean.close()
            p_okafor.close()
            p_ops.close()

        # Verify dean-rivera can lawfully approve both Zone A and Zone B via API (delivery OFF).
        with self._api_client("dean-rivera") as dean_http:
            for cid, nid, label in (
                (card_za, notice_za, "Zone A"),
                (card_zb, notice_zb, "Zone B"),
            ):
                n_cur = dean_http.get(f"/api/console/cards/{cid}/notices").json()["notices"][0]
                r_ap = dean_http.post(
                    f"/api/console/notices/{nid}/approve",
                    json={
                        "reason": f"Campus-wide approval on {label} (delivery disabled).",
                        "rendering_hash": n_cur["rendering_hash"],
                    },
                )
                self.assertEqual(r_ap.status_code, 200, f"{label}: {r_ap.text}")

        # Run a final quiescent beat (delivery & AI OFF) and assert zero deliveries,
        # zero AI runs, and byte-identical untouched control card.
        self._run_beat_no_delivery()
        self._assert_ai_and_delivery_off()
        self.assertEqual(
            self._snapshot_control_state(),
            self.control_baseline,
            "Untouched control card mutated during O05 suite!",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
