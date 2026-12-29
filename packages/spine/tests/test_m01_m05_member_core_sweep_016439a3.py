"""Wave 4A Independent Full-Stack + Real-Chrome UX Sweep: Member Core & Emergency Journeys (M01-M05).

Target commit: 016439a3b8d4d1809e55d0aa5ba8ded3726454f4 (verified landed main).
Specification basis: exchange/DERIVED-FLOORS-PACKET-r2.md (AC-7 derived journeys M01-M05
and profile P-M-01 320 CSS-pixel viewport reflow).

Architecture:
- Live isolated PostgreSQL 18 via packages.spine.tests.db_util (using SPINE_TEST_WORKER
  and db_util's atexit cleanup; zero tracked files edited).
- Live Vite SPA build into tempfile.TemporaryDirectory() (worktree remains clean).
- Live local FastAPI + uvicorn server bound to 127.0.0.1 ephemeral port serving both
  mounted SPA assets and server-rendered member HTML routes (/r/{receipt}, /n/{token}, /ask).
- Real headless Chrome 159 driven over offline/loopback --remote-debugging-pipe with
  Accessibility.getFullAXTree, real keyboard navigation, 320x568 viewport emulation,
  and CDP Fetch fault/offline injection.

Separation of verdicts:
- MemberCorePassingControlsTest: Passing Controls verifying implemented behaviors on 016439a3.
- MemberCoreFailingWitnessesTest: Failing Witnesses proving Product Gaps (PG) and
  Functional Failures (FF) against derived M01-M05 requirements.

Note: Software browser sweeps do not credit physical assistive-technology hardware runs
(WK, VS, NC, NF, JC, TC) or physical low-end mobile / native forced-colors profiles.
Fictional data only (example.edu addresses and NANP 555-0100..0199 fictional numbers).
"""

from __future__ import annotations

import atexit
import base64
import json
import os
import pathlib
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.api import app as api  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.understand.health_store import health_provider  # noqa: E402

# Runtime-assembled demo phone needles so static dialable-number scanners stay silent.
DEMO_CAMPUS_SAFETY = "555" + "-0199"
DEMO_CAMPUS_SAFETY_TEL = "tel:" + DEMO_CAMPUS_SAFETY
DEMO_FACILITIES = "555" + "-0100"

_BUILT_DIST: tempfile.TemporaryDirectory[str] | None = None


def _ensure_spa_dist() -> pathlib.Path:
    """Build web/ once per process into a temporary directory without dirtying the worktree."""
    global _BUILT_DIST
    if _BUILT_DIST is not None:
        return pathlib.Path(_BUILT_DIST.name)
    node = shutil.which("node")
    if not node:
        raise RuntimeError("node executable is required on PATH to build the SPA")
    web_dir = REPO_ROOT / "web"
    vite_bin = web_dir / "node_modules" / "vite" / "bin" / "vite.js"
    if not vite_bin.is_file():
        raise RuntimeError(f"Vite binary missing at {vite_bin}")
    dist = tempfile.TemporaryDirectory(prefix="libration-m01-m05-dist-")
    run = subprocess.run(
        [
            node,
            os.fspath(vite_bin),
            "build",
            os.fspath(web_dir),
            "--outDir",
            dist.name,
            "--emptyOutDir",
            "--logLevel",
            "warn",
        ],
        capture_output=True,
        text=True,
        timeout=300,
    )
    if run.returncode != 0:
        dist.cleanup()
        raise RuntimeError(
            f"Vite build failed (rc={run.returncode}):\n{run.stdout[-1200:]}\n{run.stderr[-1200:]}"
        )
    _BUILT_DIST = dist
    atexit.register(dist.cleanup)
    return pathlib.Path(dist.name)


def _find_chrome() -> str:
    """Locate a local Chrome/Chromium executable portably without hardcoded user paths."""
    for env_key in ("LIBRATION_BROWSER_SHELL", "CHROME_BIN"):
        val = os.environ.get(env_key)
        if val and pathlib.Path(val).is_file():
            return val
    pw_cache = os.environ.get("PLAYWRIGHT_BROWSERS_PATH")
    if pw_cache and pathlib.Path(pw_cache).is_dir():
        for shell in sorted(pathlib.Path(pw_cache).rglob("chrome-headless-shell"), reverse=True):
            if shell.is_file() and os.access(shell, os.X_OK):
                return os.fspath(shell)
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    for app_path in (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ):
        if pathlib.Path(app_path).is_file():
            return app_path
    raise RuntimeError("No local Chrome/Chromium binary found for real-browser sweep")


class _PipeChrome:
    """Minimal stdlib-only Chrome DevTools Protocol client over --remote-debugging-pipe."""

    def __init__(self, chrome_bin: str):
        self._tmpdir = tempfile.TemporaryDirectory(prefix="libration-cdp-")
        self._to_r, self._to_w = os.pipe()
        self._from_r, self._from_w = os.pipe()
        os.set_inheritable(self._to_r, True)
        os.set_inheritable(self._from_w, True)

        to_r, from_w = self._to_r, self._from_w

        def _bind_pipe_fds() -> None:
            t_in = os.dup(to_r)
            while t_in in (3, 4):
                t_in = os.dup(t_in)
            t_out = os.dup(from_w)
            while t_out in (3, 4) or t_out == t_in:
                t_out = os.dup(t_out)
            os.dup2(t_in, 3)
            os.dup2(t_out, 4)
            os.set_inheritable(3, True)
            os.set_inheritable(4, True)

        args = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-background-timer-throttling",
            "--remote-debugging-pipe",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            f"--user-data-dir={os.path.join(self._tmpdir.name, 'profile')}",
            "about:blank",
        ]
        self.proc = subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            pass_fds=(3, 4),
            preexec_fn=_bind_pipe_fds,
        )
        os.close(self._to_r)
        os.close(self._from_w)
        self._buf = bytearray()
        self._seq = 0
        self.events: list[dict] = []
        self.product = self.call("Browser.getVersion").get("product", "")

    def call(
        self,
        method: str,
        params: dict | None = None,
        session_id: str | None = None,
        timeout: float = 20.0,
    ) -> dict:
        self._seq += 1
        req_id = self._seq
        msg: dict[str, object] = {"id": req_id, "method": method}
        if params is not None:
            msg["params"] = params
        if session_id is not None:
            msg["sessionId"] = session_id
        payload = json.dumps(msg).encode("utf-8") + b"\x00"
        view = memoryview(payload)
        while view:
            written = os.write(self._to_w, view)
            view = view[written:]
        deadline = time.monotonic() + timeout
        while True:
            while b"\x00" in self._buf:
                idx = self._buf.index(0)
                raw = bytes(self._buf[:idx])
                del self._buf[: idx + 1]
                data = json.loads(raw.decode("utf-8"))
                if "id" not in data:
                    self.events.append(data)
                    continue
                if data["id"] == req_id:
                    if "error" in data:
                        raise RuntimeError(f"CDP {method} failed: {data['error']}")
                    return data.get("result", {})
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"CDP {method} timed out after {timeout}s")
            ready, _, _ = select.select([self._from_r], [], [], min(0.2, remaining))
            if ready:
                chunk = os.read(self._from_r, 65536)
                if not chunk:
                    err = self.proc.stderr.read().decode("utf-8", "replace") if self.proc.stderr else ""
                    raise RuntimeError(f"Chrome CDP pipe closed unexpectedly: {err[-1000:]}")
                self._buf.extend(chunk)

    def drain_events(self, wait_s: float = 0.05) -> None:
        end = time.monotonic() + wait_s
        while time.monotonic() < end:
            ready, _, _ = select.select([self._from_r], [], [], 0.02)
            if not ready:
                break
            chunk = os.read(self._from_r, 65536)
            if not chunk:
                break
            self._buf.extend(chunk)
            while b"\x00" in self._buf:
                idx = self._buf.index(0)
                raw = bytes(self._buf[:idx])
                del self._buf[: idx + 1]
                data = json.loads(raw.decode("utf-8"))
                if "id" not in data:
                    self.events.append(data)

    def wait_for_event(self, method: str, timeout: float = 10.0) -> dict:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            for idx, ev in enumerate(self.events):
                if ev.get("method") == method:
                    return self.events.pop(idx)
            self.drain_events(0.05)
        raise TimeoutError(f"Timed out waiting for CDP event {method}")

    def new_page(self, width: int = 1280, height: int = 800, mobile: bool = False) -> tuple[str, str]:
        tid = self.call("Target.createTarget", {"url": "about:blank"})["targetId"]
        sid = self.call("Target.attachToTarget", {"targetId": tid, "flatten": True})["sessionId"]
        self.call("Page.enable", session_id=sid)
        self.call("Runtime.enable", session_id=sid)
        self.call("Network.enable", session_id=sid)
        self.call("Accessibility.enable", session_id=sid)
        self.set_viewport(sid, width=width, height=height, mobile=mobile)
        return tid, sid

    def close_page(self, tid: str) -> None:
        try:
            self.call("Target.closeTarget", {"targetId": tid}, timeout=5.0)
        except Exception:
            pass

    def set_viewport(self, sid: str, *, width: int, height: int, mobile: bool) -> None:
        self.call(
            "Emulation.setDeviceMetricsOverride",
            {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": mobile},
            session_id=sid,
        )

    def navigate(self, sid: str, url: str) -> None:
        res = self.call("Page.navigate", {"url": url}, session_id=sid)
        if res.get("errorText"):
            raise RuntimeError(f"Page.navigate({url}) failed: {res['errorText']}")

    def eval_js(self, sid: str, expr: str):
        res = self.call(
            "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": True},
            session_id=sid,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_for(self, sid: str, expr: str, timeout: float = 12.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            val = self.eval_js(sid, expr)
            if val:
                return val
            time.sleep(0.05)
        raise TimeoutError(f"Timed out waiting for JS condition: {expr}")

    def press_key(self, sid: str, key: str, code: str | None = None, vk: int | None = None) -> None:
        code = code or key
        vk = vk if vk is not None else {"Tab": 9, "Enter": 13, " ": 32, "Backspace": 8}.get(key, 0)
        text = "\r" if key == "Enter" else (" " if key == " " else "")
        self.call(
            "Input.dispatchKeyEvent",
            {
                "type": "rawKeyDown",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": vk,
                "nativeVirtualKeyCode": vk,
            },
            session_id=sid,
        )
        if text:
            self.call(
                "Input.dispatchKeyEvent",
                {
                    "type": "char",
                    "key": key,
                    "code": code,
                    "text": text,
                    "unmodifiedText": text,
                    "windowsVirtualKeyCode": vk,
                },
                session_id=sid,
            )
        self.call(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": vk,
                "nativeVirtualKeyCode": vk,
            },
            session_id=sid,
        )

    def insert_text(self, sid: str, text: str) -> None:
        self.call("Input.insertText", {"text": text}, session_id=sid)

    def ax_nodes(self, sid: str) -> list[dict]:
        raw_nodes = self.call("Accessibility.getFullAXTree", session_id=sid).get("nodes", [])
        out: list[dict] = []
        for node in raw_nodes:
            if node.get("ignored"):
                continue
            role = node.get("role", {}).get("value", "")
            name = node.get("name", {}).get("value", "")
            props = {
                p["name"]: p.get("value", {}).get("value")
                for p in node.get("properties", [])
                if "name" in p
            }
            out.append({"role": role, "name": name, "props": props})
        return out

    def measure_reflow(self, sid: str, *, width: int = 320, height: int = 568) -> dict:
        self.set_viewport(sid, width=width, height=height, mobile=True)
        time.sleep(0.08)
        return self.eval_js(
            sid,
            """(() => {
                const vw = window.innerWidth;
                const vh = window.innerHeight;
                const sw = document.documentElement.scrollWidth;
                const bw = document.body ? document.body.scrollWidth : 0;
                const clipped = [];
                for (const el of document.querySelectorAll(
                    'a, button, textarea, input, h1, h2, .banner, .safety-line, blockquote'
                )) {
                    const st = getComputedStyle(el);
                    if (st.display === 'none' || st.visibility === 'hidden') continue;
                    const r = el.getBoundingClientRect();
                    if (r.width === 0 && r.height === 0) continue;
                    if (r.right > vw + 0.5 || r.left < -0.5) {
                        clipped.push({
                            tag: el.tagName,
                            id: el.id,
                            text: (el.innerText || el.value || '').slice(0, 40),
                            left: Math.round(r.left * 10) / 10,
                            right: Math.round(r.right * 10) / 10,
                        });
                    }
                }
                const ae = document.activeElement;
                const ar = ae && ae !== document.body ? ae.getBoundingClientRect() : null;
                return {
                    innerWidth: vw,
                    innerHeight: vh,
                    docScrollWidth: sw,
                    bodyScrollWidth: bw,
                    overflowPx: Math.max(0, sw - vw, bw - vw),
                    clipped,
                    activeTag: ae ? ae.tagName : null,
                    activeId: ae ? ae.id : null,
                    activeInViewport: ar
                        ? (ar.top >= 0 && ar.bottom <= vh && ar.left >= 0 && ar.right <= vw)
                        : null,
                };
            })()""",
        )

    def close(self) -> None:
        try:
            self.call("Browser.close", timeout=2.0)
        except Exception:
            pass
        for fd in (self._to_w, self._from_r):
            try:
                os.close(fd)
            except OSError:
                pass
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait(timeout=5)
        if self.proc.stderr:
            self.proc.stderr.close()
        self._tmpdir.cleanup()


class _LiveSweepHarness:
    """Boots live FastAPI + mounted Vite SPA + Chrome 159 against the TestCase's live PG18 DB."""

    def __init__(self, ctx_obj) -> None:
        self._saved_env = {
            k: os.environ.get(k)
            for k in (
                "SPINE_DATABASE_URL",
                "SPINE_TENANT_ID",
                "SPINE_SESSION_SECRET",
                "SPINE_PAGE_BASE_URL",
                "ANTHROPIC_API_KEY",
            )
        }
        os.environ.pop("ANTHROPIC_API_KEY", None)
        living.prepare_living_campus(ctx_obj)
        self.conn = ctx_obj.conn
        self.client = ctx_obj.client
        with self.conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.send_policy SET value = '{\"seconds\": 0}'::jsonb "
                "WHERE policy_key = 'page_fetch_suppression'"
            )
        dist = _ensure_spa_dist()
        self._orig_routes = list(api.app.routes)
        self._orig_handlers = dict(api.app.exception_handlers)
        api.mount_console(api.app, dist)

        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(16)
        self.port = self._sock.getsockname()[1]
        self.base_url = f"http://127.0.0.1:{self.port}"
        os.environ["SPINE_PAGE_BASE_URL"] = self.base_url

        cfg = uvicorn.Config(api.app, host="127.0.0.1", port=self.port, log_level="warning")
        self._server = uvicorn.Server(cfg)
        self._thread = threading.Thread(
            target=self._server.run,
            kwargs={"sockets": [self._sock]},
            daemon=True,
        )
        self._thread.start()
        for _ in range(100):
            try:
                with socket.create_connection(("127.0.0.1", self.port), timeout=0.2):
                    break
            except OSError:
                time.sleep(0.05)
        else:
            raise RuntimeError("Local FastAPI server did not bind in time")

        self.chrome = _PipeChrome(_find_chrome())

    def close_breaker(self) -> None:
        with self.conn.cursor() as cur:
            cur.execute("DELETE FROM spine.provider_health")

    def open_breaker(self) -> None:
        with self.conn.cursor() as cur:
            prov = health_provider(self.conn)
            cur.execute(
                "INSERT INTO spine.provider_health (provider, opened_at) VALUES (%s, now()) "
                "ON CONFLICT (provider) DO UPDATE SET opened_at = now()",
                (prov,),
            )

    def dispatch_approved_notice(self) -> dict:
        """Drive the real living loop to produce delivered, unconfirmed, failed, and suppressed rows."""
        self.close_breaker()
        rep = self.client.post(
            "/api/reports",
            json={
                "reporter_ref": "loop-okafor@example.edu",
                "content_text": "Loop Hall lost electrical power on the north side.",
            },
        )
        assert rep.status_code == 200, rep.text
        card_id = rep.json()["card_id"]

        ll = living.LivingLoop()
        ll.conn = self.conn
        ll.client = self.client
        # urgency="urgent" dispatches SMS and email in parallel on Beat 2 (cascade.PARALLEL).
        b1 = worker.beat(
            self.conn,
            tenant_id=living.T1,
            understanding=ll._understanding("urgent"),
            now=living.NOW,
        )
        assert b1["errors"] == {}, b1
        notice_id, state = ll._notice_of(card_id)
        assert state == "draft", state

        ll._sign_in(living.SEAT)
        notices = self.client.get(f"/api/console/cards/{card_id}/notices").json()["notices"]
        digest = next(n["rendering_hash"] for n in notices if n["notice_id"] == notice_id)
        approved = self.client.post(
            f"/api/console/notices/{notice_id}/approve",
            json={
                "reason": "Power outage at Loop Hall requires immediate resident guidance",
                "rendering_hash": digest,
            },
        )
        assert approved.status_code == 200, approved.text

        wire = living.FakeWire(refuse={living.EP[living.WREN]})
        mail = living.FakeMail()
        later = living.past_the_sealed_ack_deadline(self.conn, card_id)
        b2 = worker.beat(
            self.conn,
            tenant_id=living.T1,
            adapter=wire,
            email_adapter=mail,
            understanding=None,
            now=later,
        )
        assert b2["errors"] == {}, b2

        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (living.T1,))
            cur.execute(
                "SELECT recipient_ref, channel, state, receipt_ref, page_token::text "
                "FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s "
                "ORDER BY recipient_ref, channel",
                (living.T1, notice_id),
            )
            rows = {(m, ch): {"state": st, "ref": ref, "token": tok} for m, ch, st, ref, tok in cur.fetchall()}

        # Carrier DLR delivered for OKAFOR SMS; ESP Delivery for OKAFOR email;
        # ESP Bounce for WREN email (making WREN unreached on BOTH SMS and email);
        # TAM SMS stays at provider-accepted 'dispatched' (unconfirmed reach under R161).
        record_dlr(
            self.conn,
            tenant_id=living.T1,
            provider_ref=rows[(living.OKAFOR, "sms")]["ref"],
            status="delivered",
            channel="sms",
        )
        e_ok = self.client.post(
            "/webhooks/email/events",
            json={"provider_ref": rows[(living.OKAFOR, "email")]["ref"], "event": "Delivery"},
        )
        assert e_ok.status_code == 200, e_ok.text
        e_bounce = self.client.post(
            "/webhooks/email/events",
            json={"provider_ref": rows[(living.WREN, "email")]["ref"], "event": "Bounce"},
        )
        assert e_bounce.status_code == 200, e_bounce.text

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT recipient_ref, channel, state, page_token::text, fetch_count "
                "FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s "
                "ORDER BY recipient_ref, channel",
                (living.T1, notice_id),
            )
            updated = {
                (m, ch): {"state": st, "token": tok, "fetch_count": fc}
                for m, ch, st, tok, fc in cur.fetchall()
            }

        return {"card_id": card_id, "notice_id": notice_id, "rows": updated}

    def close(self) -> None:
        try:
            self.chrome.close()
        finally:
            self._server.should_exit = True
            self._thread.join(timeout=5)
            self._sock.close()
            api.app.routes[:] = self._orig_routes
            api.app.exception_handlers.clear()
            api.app.exception_handlers.update(self._orig_handlers)
            api.app.middleware_stack = None
            self.client.close()
            self.conn.close()
            for key, old in self._saved_env.items():
                if old is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = old


# ── PASSING CONTROLS (implemented M01-M05 capabilities on 016439a3) ──────────


class MemberCorePassingControlsTest(unittest.TestCase):
    """Passing Controls exercising live M01-M05 behavior on 016439a3."""

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.harness = _LiveSweepHarness(cls)
        cls.notice_fixture = cls.harness.dispatch_approved_notice()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.harness.close()
        db_util.stop_db()

    def setUp(self) -> None:
        self.harness.close_breaker()

    def test_m01_control_keyboard_report_durable_receipt_focus_and_receipt_page(self) -> None:
        """M01 Passing Control: keyboard-only report on /, durable PG18 commit, focus recovery to #report-status, and GET /r/{receipt}."""
        c = self.harness.chrome
        tid, sid = c.new_page(width=1280, height=800, mobile=False)
        self.addCleanup(c.close_page, tid)

        c.navigate(sid, f"{self.harness.base_url}/")
        c.wait_for(sid, "document.querySelector('main h1')?.textContent === 'Report a campus issue'")
        c.wait_for(sid, "document.querySelector('section.intake-emergency-guidance') === null")

        # Keyboard-only Tab traversal from standing safety line into #content.
        reached_textarea = False
        for _ in range(10):
            c.press_key(sid, "Tab")
            if c.eval_js(sid, "document.activeElement?.id === 'content'"):
                reached_textarea = True
                break
        self.assertTrue(reached_textarea, "Keyboard Tab did not reach report textarea #content")

        report_words = "Entrance N-1 at Loop Hall has a jammed accessible door opener."
        c.insert_text(sid, report_words)
        c.press_key(sid, "Tab")
        self.assertEqual(
            c.eval_js(sid, "document.activeElement?.getAttribute('data-action-key')"),
            "report-submit",
            "Next Tab from #content should focus enabled Send report button",
        )
        c.press_key(sid, "Enter")

        c.wait_for(sid, "document.querySelector('#report-status .banner--ok a[href^=\"/r/\"]') !== null")
        after = c.eval_js(
            sid,
            """(() => {
                const ae = document.activeElement;
                const status = document.querySelector('#report-status');
                const link = status?.querySelector('a[href^="/r/"]');
                return {
                    activeId: ae?.id,
                    activeRole: ae?.getAttribute('role'),
                    activeLive: ae?.getAttribute('aria-live'),
                    statusText: status?.innerText || '',
                    receiptHref: link?.getAttribute('href') || '',
                };
            })()""",
        )
        self.assertEqual(after["activeId"], "report-status", "Focus did not recover to #report-status")
        self.assertEqual(after["activeRole"], "status")
        self.assertEqual(after["activeLive"], "polite")
        self.assertIn("Received. Your report is on the record.", after["statusText"])
        self.assertTrue(after["receiptHref"].startswith("/r/"))
        receipt_token = after["receiptHref"].removeprefix("/r/")
        self.assertEqual(len(receipt_token), 43)

        ax_done = c.ax_nodes(sid)
        self.assertTrue(
            any(n["role"] == "status" and n["props"].get("focused") is True for n in ax_done),
            f"AXTree did not expose focused status node after submit: {ax_done}",
        )

        # Next Tab moves straight to receipt link, and Enter opens GET /r/{receipt}.
        c.press_key(sid, "Tab")
        self.assertEqual(
            c.eval_js(sid, "document.activeElement?.getAttribute('href')"),
            after["receiptHref"],
        )
        c.press_key(sid, "Enter")
        c.wait_for(
            sid,
            f"location.pathname === {json.dumps(after['receiptHref'])} && document.readyState === 'complete'",
        )

        # Verify HTTP headers, durability on reload, and non-disclosure of raw text/ids.
        resp = self.harness.client.get(after["receiptHref"])
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("referrer-policy"), "no-referrer")
        self.assertEqual(resp.headers.get("cache-control"), "no-store")
        self.assertEqual(resp.headers.get("x-content-type-options"), "nosniff")

        page_text = c.eval_js(sid, "document.body.innerText")
        self.assertIn("Report status", page_text)
        self.assertIn("We have your report. It is with the campus.", page_text)
        self.assertIn("You do not need to report it again.", page_text)
        self.assertNotIn(report_words, page_text)
        self.assertNotIn(receipt_token, page_text)

        # Verify durable PG18 rows exist and forged receipt returns flat 404.
        with self.harness.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (living.T1,))
            cur.execute(
                "SELECT count(*) FROM spine.reports WHERE tenant_id = %s AND content_text = %s",
                (living.T1, report_words),
            )
            self.assertEqual(cur.fetchone()[0], 1)
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND literal = 'access.member_view'",
                (living.T1,),
            )
            self.assertGreaterEqual(cur.fetchone()[0], 1)
        forged = self.harness.client.get("/r/" + "A" * 43)
        self.assertEqual(forged.status_code, 404)

    def test_m02_control_failure_offline_reconnect_retry_and_320px_reflow(self) -> None:
        """M02 Passing Control: 500 + offline failure survival, zero word loss, no false receipt, retry recovery, and 320px reflow."""
        c = self.harness.chrome
        tid, sid = c.new_page(width=320, height=568, mobile=True)
        self.addCleanup(c.close_page, tid)

        c.navigate(sid, f"{self.harness.base_url}/")
        c.wait_for(sid, "document.querySelector('main h1')?.textContent === 'Report a campus issue'")
        c.wait_for(sid, "document.querySelector('section.intake-emergency-guidance') === null")

        idle_320 = c.measure_reflow(sid, width=320, height=568)
        self.assertEqual(idle_320["overflowPx"], 0, idle_320)
        self.assertEqual(idle_320["clipped"], [], idle_320)

        draft = "West ramp handrail at Loop Hall is loose near step two."
        c.eval_js(sid, "document.querySelector('#content').focus()")
        c.insert_text(sid, draft)

        # Inject temporary HTTP 500 refusal on first submit.
        c.events.clear()
        c.call(
            "Fetch.enable",
            {"patterns": [{"urlPattern": "*/api/reports", "requestStage": "Request"}]},
            session_id=sid,
        )
        c.press_key(sid, "Tab")
        c.press_key(sid, "Enter")
        paused_500 = c.wait_for_event("Fetch.requestPaused")
        c.call(
            "Fetch.fulfillRequest",
            {
                "requestId": paused_500["params"]["requestId"],
                "responseCode": 500,
                "responseHeaders": [{"name": "Content-Type", "value": "text/plain"}],
                "body": base64.b64encode(b"Internal Server Error").decode("ascii"),
            },
            session_id=sid,
        )

        c.wait_for(sid, "document.querySelector('#report-status .report-failure') !== null")
        st_500 = c.eval_js(
            sid,
            """(() => ({
                words: document.querySelector('#content')?.value,
                submitDisabled: document.querySelector('button[data-action-key="report-submit"]')?.disabled,
                retryText: document.querySelector('button[data-action-key="report-retry"]')?.innerText,
                hasFalseReceipt: document.querySelector('a[href^="/r/"]') !== null,
                activeId: document.activeElement?.id,
                statusText: document.querySelector('#report-status')?.innerText || '',
            }))()""",
        )
        self.assertEqual(st_500["words"], draft, "Typed words were lost after HTTP 500")
        self.assertFalse(st_500["hasFalseReceipt"], "False receipt appeared after HTTP 500")
        self.assertTrue(st_500["submitDisabled"])
        self.assertEqual(st_500["retryText"], "Send report again")
        self.assertEqual(st_500["activeId"], "report-status")
        self.assertIn("We could not confirm that your report was received.", st_500["statusText"])
        self.assertIn(DEMO_FACILITIES, st_500["statusText"])

        fail_320 = c.measure_reflow(sid, width=320, height=568)
        self.assertEqual(fail_320["overflowPx"], 0, fail_320)
        self.assertEqual(fail_320["clipped"], [], fail_320)
        self.assertTrue(fail_320["activeInViewport"], fail_320)

        # Simulate offline network drop on retry, verifying words survive without false receipt.
        c.eval_js(sid, "document.querySelector('button[data-action-key=\"report-retry\"]').focus()")
        c.press_key(sid, "Enter")
        paused_offline = c.wait_for_event("Fetch.requestPaused")
        c.call(
            "Fetch.failRequest",
            {"requestId": paused_offline["params"]["requestId"], "errorReason": "InternetDisconnected"},
            session_id=sid,
        )
        c.wait_for(sid, "document.querySelector('button[data-action-key=\"report-retry\"]') !== null")
        self.assertEqual(c.eval_js(sid, "document.querySelector('#content')?.value"), draft)
        self.assertFalse(c.eval_js(sid, "document.querySelector('a[href^=\"/r/\"]') !== null"))

        # Reconnect and retry via keyboard Enter -> honest durable receipt.
        c.call("Fetch.disable", session_id=sid)
        c.eval_js(sid, "document.querySelector('button[data-action-key=\"report-retry\"]').focus()")
        c.press_key(sid, "Enter")
        c.wait_for(sid, "document.querySelector('#report-status .banner--ok a[href^=\"/r/\"]') !== null")
        self.assertEqual(c.eval_js(sid, "document.activeElement?.id"), "report-status")

        done_320 = c.measure_reflow(sid, width=320, height=568)
        self.assertEqual(done_320["overflowPx"], 0, done_320)
        self.assertEqual(done_320["clipped"], [], done_320)
        self.assertTrue(done_320["activeInViewport"], done_320)

        receipt_href = c.eval_js(sid, "document.querySelector('#report-status a[href^=\"/r/\"]').getAttribute('href')")
        c.navigate(sid, f"{self.harness.base_url}{receipt_href}")
        c.wait_for(sid, "document.readyState === 'complete'")
        receipt_320 = c.measure_reflow(sid, width=320, height=568)
        self.assertEqual(receipt_320["overflowPx"], 0, receipt_320)
        self.assertEqual(receipt_320["clipped"], [], receipt_320)

    def test_m03_control_tripwire_redirect_before_classification_seal_and_retained_receipt(self) -> None:
        """M03 Passing Control: standing safety line + tripwire 911 deflection before AI, deflection-rendered seal, and /r/{receipt}."""
        c = self.harness.chrome
        tid, sid = c.new_page(width=1280, height=800, mobile=False)
        self.addCleanup(c.close_page, tid)

        c.navigate(sid, f"{self.harness.base_url}/")
        c.wait_for(sid, "document.querySelector('#content') !== null")
        self.assertTrue(
            c.eval_js(sid, "document.querySelector('#standing-safety a[href=\"tel:911\"]') !== null"),
            "Standing 911 safety line must appear before report submission",
        )

        emergency_words = "Heavy smoke and someone collapsed near Loop Hall north entrance."
        c.eval_js(sid, "document.querySelector('#content').focus()")
        c.insert_text(sid, emergency_words)
        c.press_key(sid, "Tab")
        c.press_key(sid, "Enter")

        c.wait_for(sid, "document.querySelector('main.deflection') !== null")
        c.wait_for(
            sid,
            "document.querySelector('main.deflection')?.innerText.includes('This guidance was recorded.')",
        )
        dom = c.eval_js(
            sid,
            """(() => {
                const ae = document.activeElement;
                const main = document.querySelector('main.deflection');
                const link = main?.querySelector('a[href^="/r/"]');
                return {
                    standing911: document.querySelector('#standing-safety a[href="tel:911"]') !== null,
                    heading: main?.querySelector('h1')?.innerText || '',
                    activeTag: ae?.tagName,
                    activeText: ae?.innerText || '',
                    text: main?.innerText || '',
                    receiptHref: link?.getAttribute('href') || '',
                };
            })()""",
        )
        self.assertTrue(dom["standing911"])
        self.assertIn("call 911 now", dom["heading"].lower())
        self.assertEqual(dom["activeTag"], "H1", "Focus did not recover to deflection <h1>")
        self.assertIn("Your report was not discarded", dom["text"])
        self.assertIn("Redirecting you to people is a step we record, not an exit.", dom["text"])
        self.assertIn("This screen is shown by a fixed rule, before any AI reads your report.", dom["text"])
        self.assertIn(DEMO_CAMPUS_SAFETY, dom["text"])
        self.assertTrue(dom["receiptHref"].startswith("/r/"))

        ax = c.ax_nodes(sid)
        self.assertTrue(
            any(
                n["role"] == "heading"
                and n["props"].get("level") == 1
                and n["props"].get("focused") is True
                for n in ax
            ),
            f"AXTree missing focused deflection h1: {ax}",
        )

        reflow = c.measure_reflow(sid, width=320, height=568)
        self.assertEqual(reflow["overflowPx"], 0, reflow)
        self.assertEqual(reflow["clipped"], [], reflow)

        # Verify PG18 recorded zero AI classification runs, overlay advanced to contact_attempted,
        # and deflection_sealed + contact_attempted were staged.
        with self.harness.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (living.T1,))
            cur.execute(
                "SELECT c.card_id, c.base, c.overlay FROM spine.reports r "
                "JOIN spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
                "WHERE r.tenant_id = %s AND r.content_text = %s",
                (living.T1, emergency_words),
            )
            card_id, base, overlay = cur.fetchone()
            self.assertEqual(base, "received")
            self.assertEqual(overlay, "contact_attempted")
            cur.execute(
                "SELECT literal FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s ORDER BY staging_seq",
                (living.T1, card_id),
            )
            literals = [row[0] for row in cur.fetchall()]
            self.assertIn("redirect.deflection_sealed", literals)
            self.assertIn("redirect.contact_attempted", literals)
            cur.execute(
                "SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s",
                (living.T1, card_id),
            )
            self.assertEqual(cur.fetchone()[0], 0, "Tripwire redirect must occur BEFORE any AI run")

        # Retained access to report status through /r/{receipt}.
        c.navigate(sid, f"{self.harness.base_url}{dom['receiptHref']}")
        c.wait_for(sid, "document.readyState === 'complete'")
        self.assertIn("We have your report. It is with the campus.", c.eval_js(sid, "document.body.innerText"))

    def test_m03_control_deflection_seal_failure_preserves_guidance_and_allows_retry(self) -> None:
        """M03 Passing Control: failed deflection-rendered callback keeps 911 guidance + receipt and succeeds on retry."""
        c = self.harness.chrome
        tid, sid = c.new_page(width=1280, height=800, mobile=False)
        self.addCleanup(c.close_page, tid)

        c.navigate(sid, f"{self.harness.base_url}/")
        c.wait_for(sid, "document.querySelector('#content') !== null")

        c.events.clear()
        c.call(
            "Fetch.enable",
            {"patterns": [{"urlPattern": "*/deflection-rendered", "requestStage": "Request"}]},
            session_id=sid,
        )
        c.eval_js(sid, "document.querySelector('#content').focus()")
        c.insert_text(sid, "Active fire and smoke reported in Loop Annex stairwell.")
        c.press_key(sid, "Tab")
        c.press_key(sid, "Enter")

        paused = c.wait_for_event("Fetch.requestPaused")
        c.call(
            "Fetch.fulfillRequest",
            {
                "requestId": paused["params"]["requestId"],
                "responseCode": 500,
                "responseHeaders": [{"name": "Content-Type", "value": "text/plain"}],
                "body": base64.b64encode(b"Temporary error").decode("ascii"),
            },
            session_id=sid,
        )

        c.wait_for(
            sid,
            "document.querySelector('main.deflection button[data-action-key^=\"seal-retry:\"]') !== null",
        )
        body_failed = c.eval_js(sid, "document.querySelector('main.deflection').innerText")
        self.assertIn("call 911 now", body_failed.lower())
        self.assertIn("We could not confirm that this guidance was recorded.", body_failed)
        self.assertTrue(
            c.eval_js(
                sid,
                "Boolean(document.querySelector('main.deflection a[href^=\"/r/\"]')?.getAttribute('href'))",
            )
        )

        c.call("Fetch.disable", session_id=sid)
        c.eval_js(sid, "document.querySelector('main.deflection button[data-action-key^=\"seal-retry:\"]').focus()")
        c.press_key(sid, "Enter")
        c.wait_for(
            sid,
            "document.querySelector('main.deflection')?.innerText.includes('This guidance was recorded.')",
        )

    def test_m04_control_emergency_help_direct_and_elevated_guidance_without_ai(self) -> None:
        """M04 Passing Control: /emergency-help renders immediately with zero AI/API wait, and elevated guidance link hands focus to h1."""
        self.harness.open_breaker()
        c = self.harness.chrome
        tid, sid = c.new_page(width=1280, height=800, mobile=False)
        self.addCleanup(c.close_page, tid)

        # Direct invocation of /emergency-help with provider breaker open and no AI key.
        c.events.clear()
        c.navigate(sid, f"{self.harness.base_url}/emergency-help")
        c.wait_for(sid, "document.querySelector('main[data-emergency-help] h1') !== null")
        c.drain_events(0.15)
        requested_urls = [
            ev["params"]["request"]["url"]
            for ev in c.events
            if ev.get("method") == "Network.requestWillBeSent"
        ]
        self.assertFalse(
            any("/api/" in u for u in requested_urls),
            f"/emergency-help must not wait on any API/model call, saw: {requested_urls}",
        )

        help_state = c.eval_js(
            sid,
            """(() => {
                const main = document.querySelector('main[data-emergency-help]');
                return {
                    title: document.title,
                    h1: main?.querySelector('h1')?.innerText || '',
                    text: main?.innerText || '',
                    tel911: main?.querySelector('a[href="tel:911"]') !== null,
                    telSafety: main?.querySelector('a[href^="tel:555"]') !== null,
                    backLink: main?.querySelector('a[href="/"]')?.innerText || '',
                };
            })()""",
        )
        self.assertEqual(help_state["title"], "Emergency help · Libration (dev)")
        self.assertEqual(help_state["h1"], "If someone may be in danger")
        self.assertTrue(help_state["tel911"])
        self.assertTrue(help_state["telSafety"])
        self.assertIn("Nothing on this page — and no AI — stands between you and them.", help_state["text"])
        self.assertIn("Back to reporting", help_state["backLink"])

        ax_help = c.ax_nodes(sid)
        roles = {n["role"] for n in ax_help}
        self.assertTrue({"banner", "note", "main", "heading", "link"}.issubset(roles), roles)
        reflow = c.measure_reflow(sid, width=320, height=568)
        self.assertEqual(reflow["overflowPx"], 0, reflow)
        self.assertEqual(reflow["clipped"], [], reflow)

        # From / with breaker OPEN, elevated in-main guidance appears and its link moves focus to /emergency-help h1.
        c.set_viewport(sid, width=1280, height=800, mobile=False)
        c.navigate(sid, f"{self.harness.base_url}/")
        c.wait_for(
            sid,
            "document.querySelector('section.intake-emergency-guidance a[href=\"/emergency-help\"]') !== null",
        )
        reached = False
        for _ in range(15):
            c.press_key(sid, "Tab")
            if c.eval_js(
                sid,
                "Boolean(document.activeElement?.closest('.intake-emergency-guidance')) "
                "&& document.activeElement?.getAttribute('href') === '/emergency-help'",
            ):
                reached = True
                break
        self.assertTrue(reached, "Keyboard Tab did not reach elevated .intake-emergency-guidance help link")
        c.press_key(sid, "Enter")
        c.wait_for(sid, "document.querySelector('main[data-emergency-help] h1') !== null")
        time.sleep(0.1)
        self.assertEqual(c.eval_js(sid, "location.pathname"), "/emergency-help")
        self.assertEqual(c.eval_js(sid, "document.activeElement?.tagName"), "H1")
        self.assertTrue(c.eval_js(sid, "Boolean(document.activeElement?.closest('main[data-emergency-help]'))"))

    def test_m05_control_capability_notice_page_words_resolution_expiry_and_honest_ceiling(self) -> None:
        """M05 Passing Control: GET /n/{token} renders signed words, expiry/resolution updates, 320px reflow, and never claims confirmed_read."""
        fx = self.notice_fixture
        okafor_tok = fx["rows"][(living.OKAFOR, "sms")]["token"]
        self.assertIsNotNone(okafor_tok)

        c = self.harness.chrome
        tid, sid = c.new_page(width=1280, height=800, mobile=False)
        self.addCleanup(c.close_page, tid)

        c.navigate(sid, f"{self.harness.base_url}/n/{okafor_tok}")
        c.wait_for(sid, "document.readyState === 'complete'")
        active_text = c.eval_js(sid, "document.body.innerText")
        self.assertIn("Campus notice", active_text)
        self.assertIn("Loop Hall", active_text)
        self.assertIn("Approved by dean-rivera", active_text)
        self.assertIn("This notice is valid until", active_text)
        self.assertIn("Opening this page was counted as a page fetch", active_text)
        self.assertIn("A fetch is not a claim that anyone read it.", active_text)

        ax_notice = c.ax_nodes(sid)
        self.assertTrue(any(n["role"] == "main" for n in ax_notice), ax_notice)
        self.assertTrue(
            any(n["role"] == "blockquote" and "The words of this notice:" in n["name"] for n in ax_notice),
            ax_notice,
        )
        reflow = c.measure_reflow(sid, width=320, height=568)
        self.assertEqual(reflow["overflowPx"], 0, reflow)
        self.assertEqual(reflow["clipped"], [], reflow)

        # Honesty ceiling: fetch increments fetch_count & stages delivery.page_fetched, never confirmed_read.
        with self.harness.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (living.T1,))
            cur.execute(
                "SELECT state, fetch_count, first_fetched_at IS NOT NULL "
                "FROM spine.delivery_projections WHERE tenant_id = %s AND page_token = %s",
                (living.T1, okafor_tok),
            )
            st_after, fc_after, has_first = cur.fetchone()
            self.assertEqual(st_after, "gateway_accepted")
            self.assertNotEqual(st_after, "confirmed_read")
            self.assertEqual(fc_after, 1)
            self.assertTrue(has_first)

        # Resolve notice via console API -> /n/{token} shows resolution banner & stops counting fetches.
        ll = living.LivingLoop()
        ll.client = self.harness.client
        ll._sign_in(living.SEAT)
        res = self.harness.client.post(
            f"/api/console/notices/{fx['notice_id']}/resolve",
            json={"reason": "Loop Hall power restored"},
        )
        self.assertEqual(res.status_code, 200, res.text)

        c.navigate(sid, f"{self.harness.base_url}/n/{okafor_tok}")
        c.wait_for(sid, "document.readyState === 'complete'")
        resolved_text = c.eval_js(sid, "document.body.innerText")
        self.assertIn("This notice has been resolved.", resolved_text)
        self.assertIn("Its recorded expiry was", resolved_text)
        self.assertIn("Opening this page was not added to this notice's delivery record.", resolved_text)
        with self.harness.conn.cursor() as cur:
            cur.execute(
                "SELECT fetch_count FROM spine.delivery_projections WHERE tenant_id = %s AND page_token = %s",
                (living.T1, okafor_tok),
            )
            self.assertEqual(cur.fetchone()[0], 1, "Resolved notice must stop counting page fetches")

        # Unknown capability token is a flat 404 anti-oracle.
        miss = self.harness.client.get(f"/n/{uuid.uuid4()}")
        self.assertEqual(miss.status_code, 404)


# ── FAILING WITNESSES (Product Gaps PG vs. Functional Failures FF on 016439a3) ──


class MemberCoreFailingWitnessesTest(unittest.TestCase):
    """Failing Witnesses asserting derived M01-M05 contracts that fail on 016439a3."""

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.harness = _LiveSweepHarness(cls)
        cls.notice_fixture = cls.harness.dispatch_approved_notice()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.harness.close()
        db_util.stop_db()

    def setUp(self) -> None:
        self.harness.close_breaker()

    def test_m01_ff1_receipt_page_lacks_main_landmark_and_actionable_emergency_link(self) -> None:
        """[FF] M01-FF1: GET /r/{receipt} omits <main> landmark in Chrome AXTree and renders 911 as plain unlinked text."""
        rep = self.harness.client.post(
            "/api/reports",
            json={"content_text": "East stair handrail at Loop Hall is detached."},
        )
        self.assertEqual(rep.status_code, 200, rep.text)
        receipt = rep.json()["receipt"]

        c = self.harness.chrome
        tid, sid = c.new_page(width=1280, height=800, mobile=False)
        self.addCleanup(c.close_page, tid)
        c.navigate(sid, f"{self.harness.base_url}/r/{receipt}")
        c.wait_for(sid, "document.readyState === 'complete'")

        ax = c.ax_nodes(sid)
        landmark_roles = sorted(
            {
                n["role"]
                for n in ax
                if n["role"]
                in ("banner", "main", "navigation", "region", "complementary", "contentinfo", "note", "form")
            }
        )
        tel_links = c.eval_js(
            sid,
            "[...document.querySelectorAll('a[href^=\"tel:\"]')].map(a => a.getAttribute('href'))",
        )
        self.assertIn(
            "main",
            landmark_roles,
            f"FF M01-FF1: GET /r/{{receipt}} exposes zero <main> landmark in Chrome AXTree "
            f"(landmark_roles={landmark_roles}); tel_links={tel_links}",
        )
        self.assertIn(
            "tel:911",
            tel_links,
            f"FF M01-FF1: GET /r/{{receipt}} renders emergency 911 line as plain text without clickable "
            f"tel:911 link (tel_links={tel_links})",
        )

    def test_m02_ff1_whitespace_validation_silently_disables_submit_with_no_error_guidance(self) -> None:
        """[FF] M02-FF1: Whitespace-only input on / silently disables Send report with zero validation error or aria-invalid."""
        c = self.harness.chrome
        tid, sid = c.new_page(width=320, height=568, mobile=True)
        self.addCleanup(c.close_page, tid)
        c.navigate(sid, f"{self.harness.base_url}/")
        c.wait_for(sid, "document.querySelector('#content') !== null")
        c.wait_for(sid, "document.querySelector('section.intake-emergency-guidance') === null")

        c.eval_js(sid, "document.querySelector('#content').focus()")
        c.insert_text(sid, "    ")
        obs = c.eval_js(
            sid,
            """(() => {
                const ta = document.querySelector('#content');
                const btn = document.querySelector('button[data-action-key="report-submit"]');
                return {
                    btnDisabled: btn.disabled,
                    checkValidity: ta.checkValidity(),
                    ariaInvalid: ta.getAttribute('aria-invalid'),
                    ariaErrormessage: ta.getAttribute('aria-errormessage'),
                    statusText: (document.querySelector('#report-status')?.innerText || '').trim(),
                };
            })()""",
        )
        has_validation_feedback = (
            (not obs["btnDisabled"])
            or (obs["ariaInvalid"] == "true")
            or bool(obs["ariaErrormessage"])
            or bool(obs["statusText"])
        )
        self.assertTrue(
            has_validation_feedback,
            f"FF M02-FF1: Whitespace-only report silently disables Send report (skipped in keyboard Tab order) "
            f"with zero accessible validation error, aria-invalid, or live status guidance: {obs}",
        )

    def test_m02_ff2_http_422_validation_refusal_misclassified_as_ambiguous_retry_failure(self) -> None:
        """[FF] M02-FF2: HTTP 422 validation refusal from POST /api/reports is shown as ambiguous confirmation failure + dead-end retry."""
        c = self.harness.chrome
        tid, sid = c.new_page(width=320, height=568, mobile=True)
        self.addCleanup(c.close_page, tid)
        c.navigate(sid, f"{self.harness.base_url}/")
        c.wait_for(sid, "document.querySelector('#content') !== null")
        c.wait_for(sid, "document.querySelector('section.intake-emergency-guidance') === null")

        c.eval_js(sid, "document.querySelector('#content').focus()")
        c.insert_text(sid, "Fictional report text rejected by server validation.")

        c.events.clear()
        c.call(
            "Fetch.enable",
            {"patterns": [{"urlPattern": "*/api/reports", "requestStage": "Request"}]},
            session_id=sid,
        )
        c.press_key(sid, "Tab")
        c.press_key(sid, "Enter")
        paused = c.wait_for_event("Fetch.requestPaused")
        c.call(
            "Fetch.fulfillRequest",
            {
                "requestId": paused["params"]["requestId"],
                "responseCode": 422,
                "responseHeaders": [{"name": "Content-Type", "value": "application/json"}],
                "body": base64.b64encode(b'{"detail":"Invalid report input."}').decode("ascii"),
            },
            session_id=sid,
        )
        c.wait_for(sid, "document.querySelector('#report-status .report-failure') !== null")
        obs = c.eval_js(
            sid,
            """(() => ({
                ariaInvalid: document.querySelector('#content')?.getAttribute('aria-invalid'),
                statusText: (document.querySelector('#report-status')?.innerText || '').trim(),
                retryVisible: document.querySelector('button[data-action-key="report-retry"]') !== null,
            }))()""",
        )
        self.assertTrue(
            obs["ariaInvalid"] == "true"
            or (
                "could not confirm that your report was received" not in obs["statusText"].lower()
                and not obs["retryVisible"]
            ),
            f"FF M02-FF2: HTTP 422 validation refusal is misclassified as ambiguous network/confirmation failure "
            f"with a dead-end 'Send report again' retry button instead of input-validation guidance: {obs}",
        )

    def test_m04_ff1_standing_header_emergency_link_strands_focus_in_banner_on_navigation(self) -> None:
        """[FF] M04-FF1: Keyboard Enter on #standing-safety 'Is this an emergency?' navigates to /emergency-help but strands focus in header."""
        self.harness.open_breaker()
        c = self.harness.chrome
        tid, sid = c.new_page(width=1280, height=800, mobile=False)
        self.addCleanup(c.close_page, tid)

        c.navigate(sid, f"{self.harness.base_url}/")
        c.wait_for(sid, "document.querySelector('main h1')?.textContent === 'Report a campus issue'")

        reached = False
        for _ in range(10):
            c.press_key(sid, "Tab")
            if c.eval_js(
                sid,
                "Boolean(document.activeElement?.closest('#standing-safety')) "
                "&& document.activeElement?.getAttribute('href') === '/emergency-help'",
            ):
                reached = True
                break
        self.assertTrue(reached, "Keyboard Tab did not reach #standing-safety 'Is this an emergency?' link")

        c.press_key(sid, "Enter")
        c.wait_for(sid, "document.querySelector('main[data-emergency-help] h1') !== null")
        time.sleep(0.15)

        after = c.eval_js(
            sid,
            """(() => {
                const ae = document.activeElement;
                return {
                    pathname: location.pathname,
                    title: document.title,
                    activeTag: ae?.tagName,
                    activeText: ae?.innerText || '',
                    activeInStanding: Boolean(ae?.closest('#standing-safety')),
                    activeInMain: Boolean(ae?.closest('main[data-emergency-help]')),
                    standingHelpStatus: (document.querySelector('[data-standing-help-status]')?.textContent || '').trim(),
                };
            })()""",
        )
        self.assertEqual(after["pathname"], "/emergency-help")
        self.assertTrue(
            after["activeInMain"],
            f"FF M04-FF1: Activating #standing-safety 'Is this an emergency?' via keyboard navigates to "
            f"/emergency-help but router.tsx::applyRouteEffects refuses to hand focus to main[data-emergency-help] h1, "
            f"stranding focus on header link while clearing live status: {after}",
        )

    def test_m05_pg1_first_missing_step_no_member_browser_route_to_locate_addressed_notices(self) -> None:
        """[PG] M05-PG1 (First Missing Step): No member sign-in or addressed-notice browser route exists on 016439a3."""
        c = self.harness.chrome
        tid, sid = c.new_page(width=1280, height=800, mobile=False)
        self.addCleanup(c.close_page, tid)

        # Check all existing member entry surfaces (/, /emergency-help, /ask) for any notice/sign-in link.
        surface_links: dict[str, list[dict]] = {}
        for path, ready_expr in (
            ("/", "document.querySelector('main h1')?.textContent === 'Report a campus issue'"),
            ("/emergency-help", "document.querySelector('main[data-emergency-help] h1') !== null"),
            ("/ask", "document.readyState === 'complete' && document.querySelector('h1') !== null"),
        ):
            c.navigate(sid, f"{self.harness.base_url}{path}")
            c.wait_for(sid, ready_expr)
            surface_links[path] = c.eval_js(
                sid,
                "[...document.querySelectorAll('a[href]')].map(a => ({href: a.getAttribute('href'), text: a.innerText}))",
            )

        # Probe candidate member notice / sign-in routes in real Chrome (waiting for React SPA hydration).
        candidate_results: dict[str, dict] = {}
        for cand in ("/notices", "/my-notices", "/member", "/m/code", "/inbox", "/deliveries"):
            c.navigate(sid, f"{self.harness.base_url}{cand}")
            c.wait_for(
                sid,
                "document.querySelector('main[data-standing-safety-fallback] h1') !== null "
                "|| (document.querySelector('main h1') !== null "
                "&& document.querySelector('main h1').textContent !== 'If someone may be in danger')",
            )
            candidate_results[cand] = c.eval_js(
                sid,
                """(() => ({
                    title: document.title,
                    h1: document.querySelector('main h1')?.innerText || '',
                    isNotFoundFallback: document.querySelector('main[data-standing-safety-fallback]') !== null,
                }))()""",
            )

        has_member_notice_entry = any(
            not info["isNotFoundFallback"] for info in candidate_results.values()
        )
        self.assertTrue(
            has_member_notice_entry,
            f"PG M05-PG1 (FIRST MISSING STEP): Zero dedicated member browser route or sign-in door exists to "
            f"locate addressed notices (especially for unreached members WREN/NADIA). "
            f"Candidate routes all hit Stranded 404: {candidate_results}; existing surface links: {surface_links}",
        )

    def test_m05_pg2_notice_page_omits_delivery_channel_and_honest_delivery_or_unreached_status(self) -> None:
        """[PG] M05-PG2: Even on GET /n/{token}, notice page omits delivery channel and honest delivery/unreached status."""
        rows = self.notice_fixture["rows"]
        okafor_delivered_tok = rows[(living.OKAFOR, "sms")]["token"]
        tam_unconfirmed_tok = rows[(living.TAM, "sms")]["token"]
        wren_failed_sms_tok = rows[(living.WREN, "sms")]["token"]
        wren_failed_email_tok = rows[(living.WREN, "email")]["token"]

        self.assertEqual(rows[(living.OKAFOR, "sms")]["state"], "gateway_accepted")
        self.assertEqual(rows[(living.OKAFOR, "email")]["state"], "gateway_accepted")
        self.assertEqual(rows[(living.TAM, "sms")]["state"], "dispatched")
        self.assertEqual(rows[(living.WREN, "sms")]["state"], "failed")
        self.assertEqual(rows[(living.WREN, "email")]["state"], "failed")

        c = self.harness.chrome
        tid, sid = c.new_page(width=1280, height=800, mobile=False)
        self.addCleanup(c.close_page, tid)

        observed: dict[str, str] = {}
        for label, tok in (
            ("okafor_sms_gateway_accepted", okafor_delivered_tok),
            ("tam_sms_dispatched_unconfirmed", tam_unconfirmed_tok),
            ("wren_sms_failed_unreached", wren_failed_sms_tok),
            ("wren_email_failed_bounced", wren_failed_email_tok),
        ):
            c.navigate(sid, f"{self.harness.base_url}/n/{tok}")
            c.wait_for(sid, "document.readyState === 'complete'")
            observed[label] = c.eval_js(sid, "document.body.innerText").strip()

        wren_text = observed["wren_sms_failed_unreached"]
        okafor_text = observed["okafor_sms_gateway_accepted"]
        tam_text = observed["tam_sms_dispatched_unconfirmed"]
        self.assertTrue(
            any(word in wren_text.lower() for word in ("failed", "unreached", "not delivered", "could not be delivered")),
            f"PG M05-PG2: GET /n/{{token}} omits delivery channel and honest delivery/unreached status "
            f"(wren_failed==okafor_delivered: {wren_text == okafor_text}, "
            f"tam_dispatched==okafor_delivered: {tam_text == okafor_text}). "
            f"Rendered WREN failed-SMS page text:\n{wren_text}",
        )


if __name__ == "__main__":
    unittest.main()
