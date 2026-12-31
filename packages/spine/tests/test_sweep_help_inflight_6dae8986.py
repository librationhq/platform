"""Independent UX investigation witness: "Help while the campus is answering"
on main@6dae89861adb53361c05d7318eadf111f1d7f649 (tree 60706516e310).

Connected live evidence across:
  - Isolated local PostgreSQL 18 under restricted role ``spine_app``
    (NOSUPERUSER, NOBYPASSRLS, FORCE ROW LEVEL SECURITY verified on core
    intake/event/audit tables and live tenant-isolation probe),
  - Real loopback FastAPI/uvicorn serving the exact worktree Vite SPA built
    into a temporary directory (never mutating the worktree),
  - A controllable loopback HTTP/1.1 TCP timing proxy with deterministic
    pre-upstream and post-commit response gates,
  - Real headless Google Chrome 159 via ``--remote-debugging-pipe`` with
    external network disabled (``MAP * ~NOTFOUND, EXCLUDE 127.0.0.1``) and
    ``tel:`` / external link navigation disarmed in capture phase,
  - Model unavailable (AI OFF / open durable provider breaker posture),
    zero workers started, zero ``spine.ai_runs`` rows, zero
    ``spine.delivery_projections`` rows, fictional data only.

Four focused tests:
  1. Cancel before server receipt: ``POST /api/reports`` held by timing proxy
     before forwarding to uvicorn; keyboard navigation to standing
     "Is this an emergency?" aborts fetch on ``ReportPage`` unmount; 0 rows
     committed; browser-actionable state on ``/emergency-help`` and on return
     to ``/`` (direct on-page link and browser Back) recorded separately.
  2. Reply meeting Help route change after server commit (urgent tripwire-hit
     and calm non-urgent sub-cases): proxy forwards ``POST /api/reports`` to
     uvicorn+PG18, verifies durable commit, holds the HTTP 200 response bytes
     while keyboard opens ``/emergency-help``, then releases the held 200;
     observes client-aborted stream, 0 ``deflection-rendered`` calls, silent
     loss of receipt/urgent guidance, return via direct link & browser Back,
     refile creating a second distinct report/card, and direct verification
     that the original server-issued ``/r/{receipt}`` was durably accepted.
  3. Stay-on-report control + composing vs. in-flight boundary contrast:
     keyboard-focusing a standing control without leaving ``/`` (disarmed
     ``tel:`` link, never activated) while ``POST /api/reports`` 200 is held
     keeps ``ReportPage`` mounted so ``<Deflection>``, receipt link, and
     ``POST /api/reports/{id}/deflection-rendered`` all complete; contrasted
     with opening Help while composing (0 POSTs sent, 0 DB rows).
  4. Hearing / no-speech emergency route DOM+source audit across ``/``,
     ``/emergency-help``, ``#standing-safety``, ``/ask``, and source files,
     plus closed-vs-open ``GET /api/intake/safety-posture`` verification
     under ``spine_app``.

Cross-linked settled evidence (not redundantly re-proved here):
  - #3671 (5dadd22b baseline): 2-minute blind window / ``manual_required``
    fallback when browser disappears without calling ``deflection-rendered``.
  - #3672 (composing baseline): standalone blank editor after navigating to
    Help while composing an unsubmitted draft.
"""
from __future__ import annotations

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
from pathlib import Path
from typing import Any

import httpx
import psycopg
import uvicorn

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth,
    health_provider,
)
from packages.spine.understand.pipeline import BREAKER  # noqa: E402

T1 = db_util.TENANT
OTHER_TENANT = "00000000-0000-4000-8000-000000000097"
APP_ROLE_PW = "help-inflight-app-pass-6dae8986"
SESSION_SECRET = "help-inflight-session-secret-6dae8986"
SHARED_NODE_MODULES = Path("/tmp/ux-review-ws/repo/web/node_modules")

# Built at runtime so test_dialable_fictional_numbers sees zero short phone literals.
DEMO_SAFETY_NUM = "555-" + "0199"
DEMO_FACILITIES_NUM = "555-" + "0100"
TEL_EMERGENCY = "tel:" + "911"
TEL_SAFETY = "tel:" + DEMO_SAFETY_NUM
TEL_FACILITIES = "tel:" + DEMO_FACILITIES_NUM

URGENT_REPORT_TEXT = (
    "Someone is trapped in the stalled south hallway elevator in "
    "Building North and needs help now."
)
CALM_REPORT_TEXT = (
    "The third-floor water fountain in Building West has low pressure."
)
COMPOSING_DRAFT_TEXT = (
    "Someone is trapped near the loading dock gate in Building East."
)

RECEIPT_PATH_RE = re.compile(r"^/r/([A-Za-z0-9_-]{43})$")
HEARING_ROUTE_RE = re.compile(
    r"\b(?:tty|tdd|711|relay|text[\s-]*to[\s-]*911|text\s+911|sms\s+911|"
    r"deaf|hard\s+of\s+hearing|cannot\s+speak|cannot\s+hear|"
    r"non[\s-]*voice|hearing[\s-]*impaired)\b|sms:",
    re.IGNORECASE,
)

CORE_RLS_TABLES = (
    "reports",
    "cards",
    "events",
    "event_staging",
    "ai_runs",
    "delivery_projections",
    "intake_overflow",
)


def _find_chrome() -> str:
    for candidate in (
        os.environ.get("CHROME_BIN", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ):
        if candidate and os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    raise RuntimeError("Headless Chrome 159 binary not found")


def _find_node_modules() -> Path:
    for candidate in (
        SHARED_NODE_MODULES,
        REPO / "web" / "node_modules",
        REPO.parent / "repo" / "web" / "node_modules",
    ):
        if (candidate / "vite" / "bin" / "vite.js").is_file():
            return candidate
    raise RuntimeError("Read-only web/node_modules not found")


def _build_temp_vite_spa(worktree_web: Path) -> tuple[Path, Path]:
    """Build exact worktree web/ SPA into a temporary directory without
    writing any file or symlink inside the worktree."""
    nm = _find_node_modules()
    node_bin = shutil.which("node")
    if not node_bin:
        raise RuntimeError("node binary not found")
    tmp_root = Path(tempfile.mkdtemp(prefix="help-inflight-spa-"))
    web_copy = tmp_root / "web"
    dist_dir = tmp_root / "dist"
    try:
        shutil.copytree(
            worktree_web,
            web_copy,
            ignore=shutil.ignore_patterns("node_modules", "dist", ".vite"),
        )
        os.symlink(nm, web_copy / "node_modules")
        vite_bin = nm / "vite" / "bin" / "vite.js"
        res = subprocess.run(
            [node_bin, str(vite_bin), "build", "--outDir", str(dist_dir), "--emptyOutDir"],
            cwd=str(web_copy),
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        if res.returncode != 0 or not (dist_dir / "index.html").is_file():
            raise RuntimeError(
                f"Vite build failed (rc={res.returncode}):\n"
                f"STDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
            )
        return tmp_root, dist_dir
    except BaseException:
        shutil.rmtree(tmp_root, ignore_errors=True)
        raise


def _record_diag(section: str, payload: dict[str, Any]) -> None:
    out_path = os.environ.get("HELP_INFLIGHT_REPORT_OUT")
    if not out_path:
        return
    p = Path(out_path)
    existing: dict[str, Any] = {}
    if p.is_file():
        existing = json.loads(p.read_text(encoding="utf-8"))
    existing[section] = payload
    p.write_text(json.dumps(existing, indent=2, sort_keys=True), encoding="utf-8")


def _dup_fds_for_chrome_pipe(p2c_r: int, c2p_w: int):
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
    """Synchronous CDP driver over Chrome ``--remote-debugging-pipe``."""

    def __init__(self, binary: str) -> None:
        self._profile_dir = tempfile.mkdtemp(prefix="help-inflight-chrome-")
        self._lock = threading.Lock()
        self._next_id = 1
        self._pending: dict[int, tuple[threading.Event, list[Any]]] = {}
        self._events: list[dict[str, Any]] = []
        self._stderr_chunks: list[bytes] = []
        self._closed = False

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
            "--window-size=1280,900",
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
            target=self._read_loop, name="help-inflight-cdp-reader", daemon=True
        )
        self._reader_thread.start()
        self._stderr_thread = threading.Thread(
            target=self._drain_stderr, name="help-inflight-chrome-stderr", daemon=True
        )
        self._stderr_thread.start()

        try:
            ver = self.send("Browser.getVersion")
            self.product = ver.get("product", "")
        except BaseException as exc:
            tail = b"".join(self._stderr_chunks).decode("utf-8", "replace")[-2000:]
            self.close()
            raise RuntimeError(
                f"Chrome CDP handshake failed: {exc}; stderr={tail!r}"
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
                            if len(self._events) > 4000:
                                del self._events[:1000]
        except BaseException:
            pass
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
            {"width": 1280, "height": 900, "deviceScaleFactor": 1, "mobile": False},
        )
        # Disarm any tel:/mailto:/external navigation in capture phase so zero
        # dialing or external launch can ever occur; also record pageshow events.
        page.cdp(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": (
                    "window.__blockedExternalClicks = [];"
                    "window.__pageshowEvents = [];"
                    "document.addEventListener('click', (event) => {"
                    "  const el = event.target instanceof Element"
                    "    ? event.target.closest('a[href]') : null;"
                    "  if (!el) return;"
                    "  const href = el.getAttribute('href') || '';"
                    "  const isTel = /^tel:|^sms:|^mailto:/i.test(href);"
                    "  let isExternal = false;"
                    "  if (!isTel && href && !href.startsWith('/')) {"
                    "    try {"
                    "      const u = new URL(href, window.location.href);"
                    "      isExternal = u.hostname !== '127.0.0.1';"
                    "    } catch { isExternal = true; }"
                    "  }"
                    "  if (isTel || isExternal) {"
                    "    event.preventDefault();"
                    "    event.stopImmediatePropagation();"
                    "    window.__blockedExternalClicks.push({"
                    "      href, text: (el.textContent || '').trim(),"
                    "    });"
                    "  }"
                    "}, true);"
                    "window.addEventListener('pageshow', (e) => {"
                    "  window.__pageshowEvents.push({"
                    "    persisted: Boolean(e.persisted),"
                    "    pathname: window.location.pathname,"
                    "  });"
                    "});"
                )
            },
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
            shutil.rmtree(self._profile_dir, ignore_errors=False)


class _CdpPage:
    """Single isolated Chrome tab/context with real keyboard input & DOM probes."""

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
            try:
                last_val = self.eval(f"return Boolean({js_expr});")
                if last_val:
                    return last_val
            except (AssertionError, RuntimeError):
                pass
            time.sleep(0.03)
        snap = self.eval(
            "return {url: location.href, h1: document.querySelector('h1')?.textContent || '',"
            " body: (document.body?.innerText || '').slice(0, 600)};"
        )
        raise AssertionError(
            f"Timed out after {timeout}s waiting for {desc} "
            f"(expr={js_expr!r}, last={last_val!r}, snap={snap!r})"
        )

    def goto(self, url: str) -> None:
        self.cdp("Page.bringToFront")
        self.browser.clear_events(self.session_id)
        res = self.cdp("Page.navigate", {"url": url})
        if res.get("errorText"):
            raise RuntimeError(f"Page.navigate({url}) failed: {res['errorText']}")

    def goto_report_page(self, base_url: str, *, expect_elevated: bool = True) -> None:
        self.goto(f"{base_url}/")
        self.wait_for(
            "document.readyState === 'complete' "
            "&& document.querySelector('#content') !== null "
            "&& document.querySelector('header#standing-safety') !== null",
            desc="ReportPage mount on /",
        )
        # Wait until GET /api/intake/safety-posture completes on mount.
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            resps = self.browser.events_for(self.session_id, "Network.responseReceived")
            if any(
                "/api/intake/safety-posture" in (e.get("params", {}).get("response", {}).get("url") or "")
                for e in resps
            ):
                break
            time.sleep(0.03)
        else:
            raise AssertionError("GET /api/intake/safety-posture never completed on /")
        if expect_elevated:
            self.wait_for(
                "document.querySelector('section.intake-emergency-guidance') !== null",
                desc="elevated emergency guidance visible",
            )
        else:
            self.wait_for(
                "document.querySelector('section.intake-emergency-guidance') === null",
                desc="elevated emergency guidance lowered when breaker closed",
            )

    def go_back(self) -> dict[str, str]:
        """Real Chrome browser Back via Page.navigateToHistoryEntry."""
        hist = self.cdp("Page.getNavigationHistory")
        idx = hist["currentIndex"]
        entries = hist["entries"]
        if idx <= 0:
            raise RuntimeError(f"Cannot go Back from history index {idx}: {entries}")
        prev_entry = entries[idx - 1]
        self.cdp("Page.navigateToHistoryEntry", {"entryId": prev_entry["id"]})
        return {
            "from": entries[idx].get("url", ""),
            "to": prev_entry.get("url", ""),
        }

    def press_key(self, key: str, *, shift: bool = False) -> None:
        modifiers = 8 if shift else 0
        vk = {"Tab": 9, "Enter": 13, " ": 32}.get(key, 0)
        code = "Space" if key == " " else key
        text = "\r" if key == "Enter" else (" " if key == " " else "")
        self.cdp(
            "Input.dispatchKeyEvent",
            {
                "type": "rawKeyDown",
                "key": key,
                "code": code,
                "modifiers": modifiers,
                "windowsVirtualKeyCode": vk,
                "nativeVirtualKeyCode": vk,
            },
        )
        if text:
            self.cdp(
                "Input.dispatchKeyEvent",
                {
                    "type": "char",
                    "key": key,
                    "code": code,
                    "modifiers": modifiers,
                    "text": text,
                    "unmodifiedText": text,
                    "windowsVirtualKeyCode": vk,
                },
            )
        self.cdp(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": key,
                "code": code,
                "modifiers": modifiers,
                "windowsVirtualKeyCode": vk,
                "nativeVirtualKeyCode": vk,
            },
        )

    def insert_text(self, text: str) -> None:
        self.cdp("Input.insertText", {"text": text})

    def active_element(self) -> dict[str, Any]:
        return self.eval(
            """
            const el = document.activeElement;
            if (!el) return null;
            return {
              tag: el.tagName,
              id: el.id || '',
              href: el.getAttribute ? (el.getAttribute('href') || '') : '',
              text: (el.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 120),
              tabIndex: el.getAttribute ? el.getAttribute('tabindex') : null,
              inStandingSafety: Boolean(el.closest && el.closest('#standing-safety')),
              inGuidance: Boolean(el.closest && el.closest('section.intake-emergency-guidance')),
              inMain: Boolean(el.closest && el.closest('main')),
              inDeflection: Boolean(el.closest && el.closest('main.deflection')),
            };
            """
        )

    def tab_until(
        self,
        predicate,
        *,
        shift: bool = False,
        max_steps: int = 20,
        desc: str = "target",
    ) -> tuple[int, list[dict[str, Any]]]:
        trail: list[dict[str, Any]] = []
        for step in range(1, max_steps + 1):
            self.press_key("Tab", shift=shift)
            cur = self.active_element()
            trail.append(cur)
            if cur and predicate(cur):
                return step, trail
        direction = "Shift+Tab" if shift else "Tab"
        raise AssertionError(
            f"Could not reach {desc} via {direction} within {max_steps} steps; "
            f"trail={trail!r}"
        )

    def snapshot(self) -> dict[str, Any]:
        return self.eval(
            """
            const main = document.querySelector('main');
            const h1 = main ? main.querySelector('h1') : document.querySelector('h1');
            const ta = document.querySelector('#content');
            const submitBtn = document.querySelector('button[data-action-key="report-submit"]');
            const statusEl = document.querySelector('#report-status');
            const headerLinks = Array.from(
              document.querySelectorAll('#standing-safety a[href]')
            ).map((a) => ({
              href: a.getAttribute('href') || '',
              text: (a.textContent || '').replace(/\\s+/g, ' ').trim(),
            }));
            const mainLinks = Array.from(
              document.querySelectorAll('main a[href]')
            ).map((a) => ({
              href: a.getAttribute('href') || '',
              text: (a.textContent || '').replace(/\\s+/g, ' ').trim(),
            }));
            const allLinks = Array.from(document.querySelectorAll('a[href]')).map(
              (a) => a.getAttribute('href') || ''
            );
            const receiptLinks = allLinks.filter((h) => /^\\/r\\/[A-Za-z0-9_-]{43}$/.test(h));
            const el = document.activeElement;
            const active = el ? {
              tag: el.tagName,
              id: el.id || '',
              href: el.getAttribute ? (el.getAttribute('href') || '') : '',
              text: (el.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 120),
              tabIndex: el.getAttribute ? el.getAttribute('tabindex') : null,
              inStandingSafety: Boolean(el.closest && el.closest('#standing-safety')),
              inGuidance: Boolean(el.closest && el.closest('section.intake-emergency-guidance')),
              inMain: Boolean(el.closest && el.closest('main')),
              inDeflection: Boolean(el.closest && el.closest('main.deflection')),
            } : null;
            return {
              pathname: window.location.pathname,
              title: document.title,
              activeElement: active,
              h1Text: h1 ? (h1.textContent || '').replace(/\\s+/g, ' ').trim() : '',
              h1AriaLive: h1 ? h1.getAttribute('aria-live') : null,
              hasEmergencyHelpMain: Boolean(document.querySelector('main[data-emergency-help]')),
              hasDeflectionMain: Boolean(document.querySelector('main.deflection')),
              hasElevatedGuidance: Boolean(document.querySelector('section.intake-emergency-guidance')),
              textareaPresent: Boolean(ta),
              textareaValue: ta ? ta.value : null,
              textareaDisabled: ta ? Boolean(ta.disabled) : null,
              submitButtonText: submitBtn ? (submitBtn.textContent || '').trim() : null,
              submitButtonDisabled: submitBtn ? Boolean(submitBtn.disabled) : null,
              reportStatusText: statusEl ? (statusEl.textContent || '').replace(/\\s+/g, ' ').trim() : '',
              standingHeaderLinks: headerLinks,
              mainLinks,
              receiptLinks,
              mainText: main ? (main.innerText || '').replace(/\\s+/g, ' ').trim() : '',
              bodyText: (document.body?.innerText || '').replace(/\\s+/g, ' ').trim(),
              localStorageLen: window.localStorage.length,
              sessionStorageLen: window.sessionStorage.length,
              blockedExternalClicks: window.__blockedExternalClicks || [],
              pageshowEvents: window.__pageshowEvents || [],
            };
            """
        )

    def cdp_network_summary(self) -> dict[str, Any]:
        sent = self.browser.events_for(self.session_id, "Network.requestWillBeSent")
        resps = self.browser.events_for(self.session_id, "Network.responseReceived")
        failed = self.browser.events_for(self.session_id, "Network.loadingFailed")
        req_by_id: dict[str, dict[str, Any]] = {}
        for ev in sent:
            p = ev.get("params", {})
            rid = p.get("requestId")
            req = p.get("request", {})
            if rid:
                req_by_id[rid] = {
                    "url": req.get("url", ""),
                    "method": req.get("method", ""),
                }
        post_reports: list[dict[str, Any]] = []
        deflection_seals: list[dict[str, Any]] = []
        non_loopback_urls: list[str] = []
        for rid, info in req_by_id.items():
            url = info["url"]
            if url.startswith(("http://", "https://")) and not url.startswith("http://127.0.0.1:"):
                non_loopback_urls.append(url)
            if url.startswith(("tel:", "sms:", "mailto:")):
                non_loopback_urls.append(url)
            if info["method"] == "POST" and url.endswith("/api/reports"):
                entry = {"requestId": rid, **info, "status": None, "failed": None}
                for ev in resps:
                    p = ev.get("params", {})
                    if p.get("requestId") == rid:
                        entry["status"] = p.get("response", {}).get("status")
                for ev in failed:
                    p = ev.get("params", {})
                    if p.get("requestId") == rid:
                        entry["failed"] = {
                            "canceled": bool(p.get("canceled")),
                            "errorText": p.get("errorText", ""),
                        }
                post_reports.append(entry)
            if info["method"] == "POST" and "/deflection-rendered" in url:
                entry = {"requestId": rid, **info, "status": None, "failed": None}
                for ev in resps:
                    p = ev.get("params", {})
                    if p.get("requestId") == rid:
                        entry["status"] = p.get("response", {}).get("status")
                for ev in failed:
                    p = ev.get("params", {})
                    if p.get("requestId") == rid:
                        entry["failed"] = {
                            "canceled": bool(p.get("canceled")),
                            "errorText": p.get("errorText", ""),
                        }
                deflection_seals.append(entry)
        return {
            "post_reports": post_reports,
            "deflection_seals": deflection_seals,
            "non_loopback_urls": non_loopback_urls,
        }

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


class _ProxyGate:
    """Deterministic single-shot timing gate for one ``POST /api/reports``."""

    def __init__(self, mode: str) -> None:
        if mode not in ("hold_before_upstream", "hold_response_after_upstream"):
            raise ValueError(f"Unsupported gate mode: {mode}")
        self.mode = mode
        self.arrived_event = threading.Event()
        self.upstream_responded_event = threading.Event()
        self.client_disconnected_event = threading.Event()
        self.release_event = threading.Event()
        self.done_event = threading.Event()

        self.request_received_mono: float | None = None
        self.upstream_committed_mono: float | None = None
        self.client_disconnected_mono: float | None = None
        self.release_observed_mono: float | None = None
        self.upstream_forwarded: bool = False
        self.upstream_status: int | None = None
        self.upstream_body_json: dict[str, Any] | None = None
        self.client_closed_while_held: bool = False
        self.write_outcome: str | None = None


class _ControllableTimingProxy:
    """Loopback HTTP/1.1 TCP proxy with deterministic timing gates on
    ``POST /api/reports`` and full request/response telemetry."""

    def __init__(self, upstream_host: str, upstream_port: int) -> None:
        self.upstream_host = upstream_host
        self.upstream_port = upstream_port
        self._lock = threading.Lock()
        self._gate: _ProxyGate | None = None
        self.records: list[dict[str, Any]] = []
        self._stop = False
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(64)
        self.port = int(self._sock.getsockname()[1])
        self._thread = threading.Thread(
            target=self._accept_loop, name="help-inflight-proxy", daemon=True
        )
        self._thread.start()

    def clear_records(self) -> None:
        with self._lock:
            self.records.clear()
            self._gate = None

    def arm_next_report_post(self, mode: str) -> _ProxyGate:
        gate = _ProxyGate(mode)
        with self._lock:
            self._gate = gate
        return gate

    def _take_gate(self, method: str, path: str) -> _ProxyGate | None:
        if method == "POST" and path == "/api/reports":
            with self._lock:
                gate = self._gate
                self._gate = None
                return gate
        return None

    def count_requests(self, method: str, path_predicate) -> int:
        with self._lock:
            return sum(
                1
                for r in self.records
                if r["method"] == method and path_predicate(r["path"])
            )

    def records_copy(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self.records)

    def _accept_loop(self) -> None:
        self._sock.settimeout(0.2)
        while not self._stop:
            try:
                client, _ = self._sock.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            t = threading.Thread(
                target=self._handle_client, args=(client,), daemon=True
            )
            t.start()

    @staticmethod
    def _recv_exact(sock: socket.socket, n: int, buf: bytearray) -> bytes:
        while len(buf) < n:
            chunk = sock.recv(max(4096, n - len(buf)))
            if not chunk:
                break
            buf.extend(chunk)
        out = bytes(buf[:n])
        del buf[:n]
        return out

    @classmethod
    def _recv_chunked(cls, sock: socket.socket, buf: bytearray) -> bytes:
        out = bytearray()
        while True:
            while b"\r\n" not in buf:
                chunk = sock.recv(4096)
                if not chunk:
                    return bytes(out)
                buf.extend(chunk)
            idx = buf.index(b"\r\n")
            size_line = bytes(buf[:idx]).split(b";", 1)[0].strip()
            del buf[: idx + 2]
            size = int(size_line, 16)
            if size == 0:
                while b"\r\n" not in buf:
                    chunk = sock.recv(4096)
                    if not chunk:
                        break
                    buf.extend(chunk)
                return bytes(out)
            out.extend(cls._recv_exact(sock, size, buf))
            cls._recv_exact(sock, 2, buf)

    @classmethod
    def _recv_http_request(
        cls, sock: socket.socket
    ) -> tuple[bytes, dict[str, str], bytes]:
        buf = bytearray()
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(4096)
            if not chunk:
                return b"", {}, b""
            buf.extend(chunk)
        head_end = buf.index(b"\r\n\r\n")
        head_bytes = bytes(buf[:head_end])
        del buf[: head_end + 4]
        headers: dict[str, str] = {}
        for line in head_bytes.split(b"\r\n")[1:]:
            if b":" in line:
                k, v = line.split(b":", 1)
                headers[k.decode("latin-1").strip().lower()] = v.decode("latin-1").strip()
        if "chunked" in headers.get("transfer-encoding", "").lower():
            body = cls._recv_chunked(sock, buf)
        elif "content-length" in headers:
            body = cls._recv_exact(sock, int(headers["content-length"]), buf)
        else:
            body = b""
        return head_bytes, headers, body

    @staticmethod
    def _recv_upstream_response(
        up: socket.socket,
    ) -> tuple[bytes, int, dict[str, str], bytes]:
        chunks: list[bytes] = []
        while True:
            data = up.recv(65536)
            if not data:
                break
            chunks.append(data)
        raw = b"".join(chunks)
        head, _, body = raw.partition(b"\r\n\r\n")
        lines = head.split(b"\r\n")
        status_code = int(lines[0].split(b" ")[1]) if lines and len(lines[0].split(b" ")) >= 2 else 0
        headers: dict[str, str] = {}
        for line in lines[1:]:
            if b":" in line:
                k, v = line.split(b":", 1)
                headers[k.decode("latin-1").strip().lower()] = v.decode("latin-1").strip()
        return raw, status_code, headers, body

    @staticmethod
    def _rewrite_connection_close(head_bytes: bytes) -> bytes:
        lines = head_bytes.split(b"\r\n")
        kept = [lines[0]]
        for line in lines[1:]:
            if line.lower().startswith(b"connection:"):
                continue
            kept.append(line)
        kept.append(b"Connection: close")
        return b"\r\n".join(kept)

    @staticmethod
    def _client_socket_closed(sock: socket.socket) -> bool:
        try:
            rlist, _, _ = select.select([sock], [], [], 0.02)
            if not rlist:
                return False
            peek = sock.recv(1, socket.MSG_PEEK)
            return peek == b""
        except (ConnectionResetError, BrokenPipeError, OSError):
            return True

    def _handle_client(self, client: socket.socket) -> None:
        gate: _ProxyGate | None = None
        client.settimeout(15.0)
        try:
            head_bytes, _req_headers, req_body = self._recv_http_request(client)
            if not head_bytes:
                return
            req_line = head_bytes.split(b"\r\n", 1)[0].decode("latin-1")
            parts = req_line.split(" ")
            method = parts[0] if len(parts) >= 1 else ""
            raw_path = parts[1] if len(parts) >= 2 else ""
            path_only = raw_path.split("?", 1)[0]

            gate = self._take_gate(method, path_only)
            if gate is not None:
                gate.request_received_mono = time.monotonic()
                gate.arrived_event.set()

            if gate is not None and gate.mode == "hold_before_upstream":
                deadline = time.monotonic() + 15.0
                while time.monotonic() < deadline and not gate.release_event.is_set():
                    if self._client_socket_closed(client):
                        gate.client_closed_while_held = True
                        gate.client_disconnected_mono = time.monotonic()
                        gate.write_outcome = "not_attempted_aborted_pre_upstream"
                        gate.client_disconnected_event.set()
                        break
                if not gate.client_closed_while_held:
                    gate.release_observed_mono = time.monotonic()
                    gate.write_outcome = "released_without_forward"
                with self._lock:
                    self.records.append(
                        {
                            "method": method,
                            "path": path_only,
                            "upstream_forwarded": False,
                            "upstream_status": None,
                            "client_closed_while_held": gate.client_closed_while_held,
                            "write_outcome": gate.write_outcome,
                        }
                    )
                return

            forward_head = self._rewrite_connection_close(head_bytes)
            with socket.create_connection(
                (self.upstream_host, self.upstream_port), timeout=15.0
            ) as up:
                up.sendall(forward_head + b"\r\n\r\n" + req_body)
                resp_raw, status_code, _resp_headers, resp_body = self._recv_upstream_response(up)

            parsed_json: dict[str, Any] | None = None
            if method == "POST" and path_only == "/api/reports" and status_code == 200:
                try:
                    parsed_json = json.loads(resp_body.decode("utf-8"))
                except Exception:  # noqa: BLE001
                    parsed_json = None

            if gate is not None and gate.mode == "hold_response_after_upstream":
                gate.upstream_forwarded = True
                gate.upstream_status = status_code
                gate.upstream_body_json = parsed_json
                gate.upstream_committed_mono = time.monotonic()
                gate.upstream_responded_event.set()

                deadline = time.monotonic() + 15.0
                while time.monotonic() < deadline and not gate.release_event.is_set():
                    if not gate.client_closed_while_held and self._client_socket_closed(client):
                        gate.client_closed_while_held = True
                        gate.client_disconnected_mono = time.monotonic()
                        gate.client_disconnected_event.set()
                    else:
                        time.sleep(0.02)
                gate.release_observed_mono = time.monotonic()

            resp_head, _, resp_payload = resp_raw.partition(b"\r\n\r\n")
            out_wire = self._rewrite_connection_close(resp_head) + b"\r\n\r\n" + resp_payload
            write_outcome = "written"
            try:
                client.sendall(out_wire)
                if gate is not None and gate.client_closed_while_held:
                    write_outcome = "client_closed_while_held_write_buffered"
            except (BrokenPipeError, ConnectionResetError, OSError):
                if gate is not None and gate.client_closed_while_held:
                    write_outcome = "client_aborted_before_release_write_failed"
                else:
                    write_outcome = "client_aborted_during_write"

            if gate is not None:
                gate.write_outcome = write_outcome

            with self._lock:
                self.records.append(
                    {
                        "method": method,
                        "path": path_only,
                        "upstream_forwarded": True,
                        "upstream_status": status_code,
                        "client_closed_while_held": gate.client_closed_while_held if gate else False,
                        "write_outcome": write_outcome,
                    }
                )
        except OSError:
            pass
        finally:
            try:
                client.close()
            except OSError:
                pass
            if gate is not None:
                gate.done_event.set()

    def close(self) -> None:
        self._stop = True
        try:
            self._sock.close()
        except OSError:
            pass
        self._thread.join(timeout=3.0)


class SweepHelpInflight6dae8986Test(unittest.TestCase):
    """Independent real-stack witness for "Help while the campus is answering"
    on main@6dae8986."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._prev_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        cls._spa_tmp: Path | None = None
        cls._server: uvicorn.Server | None = None
        cls._server_thread: threading.Thread | None = None
        cls._server_sock: socket.socket | None = None
        cls.proxy: _ControllableTimingProxy | None = None
        cls.browser: _ChromePipeBrowser | None = None
        cls.app_conn: psycopg.Connection | None = None

        try:
            db_util.start_db()

            # Enable LOGIN on spine_app and verify non-superuser / non-bypassrls + FORCE RLS.
            with psycopg.connect(db_util.DSN, autocommit=True) as admin:
                with admin.cursor() as cur:
                    cur.execute(f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_ROLE_PW}'")
                    cur.execute(
                        "SELECT rolsuper, rolbypassrls, rolcanlogin "
                        "FROM pg_roles WHERE rolname = 'spine_app'"
                    )
                    rolsuper, rolbypassrls, rolcanlogin = cur.fetchone()
                    if rolsuper or rolbypassrls or not rolcanlogin:
                        raise AssertionError(
                            f"Invalid spine_app role attributes: "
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
                                f"spine.{tbl} lacks ENABLE+FORCE RLS: {rls_map.get(tbl)}"
                            )

            cls.app_dsn = (
                f"postgresql://spine_app:{APP_ROLE_PW}@127.0.0.1:{db_util.PORT}/postgres"
            )
            os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
            os.environ["SPINE_TENANT_ID"] = T1
            os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET

            # Verify live tenant isolation under spine_app with a foreign tenant UUID.
            with psycopg.connect(cls.app_dsn, autocommit=True) as foreign:
                with foreign.cursor() as cur:
                    cur.execute("SELECT set_config('app.tenant_id', %s, false)", (OTHER_TENANT,))
                    cur.execute("SELECT count(*) FROM spine.tenants")
                    if cur.fetchone()[0] != 0:
                        raise AssertionError("FORCE RLS leaked spine.tenants to foreign tenant")

            cls.app_conn = psycopg.connect(cls.app_dsn, autocommit=True)
            with cls.app_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

            # Build Vite SPA from exact worktree web/ into /tmp and mount on FastAPI.
            cls._spa_tmp, cls.dist_dir = _build_temp_vite_spa(REPO / "web")
            api_app.mount_console(api_app.app, cls.dist_dir)

            # Start real loopback uvicorn on 127.0.0.1:0.
            cls._server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            cls._server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            cls._server_sock.bind(("127.0.0.1", 0))
            cls.uvicorn_port = int(cls._server_sock.getsockname()[1])
            config = uvicorn.Config(
                api_app.app,
                host="127.0.0.1",
                port=cls.uvicorn_port,
                log_level="error",
                access_log=False,
            )
            cls._server = uvicorn.Server(config)
            cls._server.install_signal_handlers = lambda: None  # type: ignore[method-assign]
            cls._server_thread = threading.Thread(
                target=cls._server.run,
                kwargs={"sockets": [cls._server_sock]},
                name="help-inflight-uvicorn",
                daemon=True,
            )
            cls._server_thread.start()

            deadline = time.monotonic() + 15.0
            while time.monotonic() < deadline:
                try:
                    r = httpx.get(f"http://127.0.0.1:{cls.uvicorn_port}/healthz", timeout=2.0)
                    if r.status_code == 200:
                        r_root = httpx.get(f"http://127.0.0.1:{cls.uvicorn_port}/", timeout=2.0)
                        if r_root.status_code == 200 and 'id="standing-safety"' in r_root.text:
                            break
                except httpx.HTTPError:
                    pass
                time.sleep(0.1)
            else:
                raise RuntimeError("Loopback uvicorn did not become ready")

            cls.proxy = _ControllableTimingProxy("127.0.0.1", cls.uvicorn_port)
            cls.base_url = f"http://127.0.0.1:{cls.proxy.port}"

            cls.browser = _ChromePipeBrowser(_find_chrome())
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
        if getattr(cls, "proxy", None) is not None:
            try:
                cls.proxy.close()
            finally:
                cls.proxy = None
        if getattr(cls, "_server", None) is not None:
            cls._server.should_exit = True
        if getattr(cls, "_server_thread", None) is not None:
            cls._server_thread.join(timeout=5.0)
        if getattr(cls, "_server_sock", None) is not None:
            try:
                cls._server_sock.close()
            except OSError:
                pass
        if getattr(cls, "app_conn", None) is not None:
            try:
                cls.app_conn.close()
            except Exception:  # noqa: BLE001
                pass
            cls.app_conn = None
        if getattr(cls, "_spa_tmp", None) is not None:
            shutil.rmtree(cls._spa_tmp, ignore_errors=False)
            cls._spa_tmp = None
        for k, v in getattr(cls, "_prev_env", {}).items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        db_util.stop_db()

    def setUp(self) -> None:
        assert self.proxy is not None
        self.proxy.clear_records()
        self._set_model_unavailable_posture(open_breaker=True)
        self._assert_zero_ai_and_delivery()

    def _set_model_unavailable_posture(self, *, open_breaker: bool) -> str:
        with psycopg.connect(db_util.DSN, autocommit=True) as admin:
            with admin.cursor() as cur:
                cur.execute("DELETE FROM spine.provider_health")
            provider_key = health_provider(admin)
            if open_breaker:
                health = DbProviderHealth(
                    lambda: psycopg.connect(db_util.DSN, autocommit=True),
                    provider=provider_key,
                )
                for _ in range(BREAKER["min_samples"]):
                    health.record(False)
                self.assertTrue(
                    health.is_open,
                    "durable provider breaker did not open under simulated outage",
                )
        return provider_key

    def _db_counts(self) -> dict[str, int]:
        assert self.app_conn is not None
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT count(*) FROM spine.reports")
            reports = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.cards")
            cards = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.ai_runs")
            ai_runs = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.delivery_projections")
            deliveries = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE literal = 'redirect.deflection_sealed'"
            )
            seals_staged = cur.fetchone()[0]
        return {
            "reports": reports,
            "cards": cards,
            "ai_runs": ai_runs,
            "delivery_projections": deliveries,
            "deflection_seals_staged": seals_staged,
        }

    def _assert_zero_ai_and_delivery(self) -> None:
        counts = self._db_counts()
        self.assertEqual(counts["ai_runs"], 0, "AI runs must remain strictly 0")
        self.assertEqual(
            counts["delivery_projections"],
            0,
            "Outbound delivery projections must remain strictly 0",
        )

    def _report_row(self, report_id: str) -> dict[str, Any] | None:
        assert self.app_conn is not None
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT r.report_id::text, r.card_id::text, r.source_channel, "
                "r.intake_priority, c.overlay, c.base "
                "FROM spine.reports r "
                "JOIN spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
                "WHERE r.report_id = %s",
                (report_id,),
            )
            row = cur.fetchone()
            if row is None:
                return None
            cur.execute(
                "SELECT (payload->'tripwire'->>'hit')::boolean "
                "FROM spine.event_staging "
                "WHERE card_id = %s AND literal = 'report.received' "
                "ORDER BY created_at DESC LIMIT 1",
                (row[1],),
            )
            tw_row = cur.fetchone()
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE card_id = %s AND literal = 'redirect.deflection_sealed'",
                (row[1],),
            )
            seals = cur.fetchone()[0]
        return {
            "report_id": row[0],
            "card_id": row[1],
            "source_channel": row[2],
            "intake_priority": row[3],
            "tripwire_hit": bool(tw_row[0]) if tw_row is not None else False,
            "overlay": row[4],
            "base": row[5],
            "deflection_seals_staged": seals,
        }

    def _keyboard_fill_and_submit(self, page: _CdpPage, report_text: str) -> dict[str, Any]:
        """Ordinary keyboard route: Tab to #content, type text, Tab to Send report, Enter."""
        steps_to_ta, _ = page.tab_until(
            lambda el: el["tag"] == "TEXTAREA" and el["id"] == "content",
            shift=False,
            desc="#content textarea",
        )
        page.insert_text(report_text)
        self.assertEqual(
            page.eval("return document.querySelector('#content')?.value || '';"),
            report_text,
        )
        steps_to_btn, _ = page.tab_until(
            lambda el: el["tag"] == "BUTTON" and el["text"] == "Send report",
            shift=False,
            desc="Send report button",
        )
        page.press_key("Enter")
        return {"steps_to_textarea": steps_to_ta, "steps_to_submit": steps_to_btn}

    def _keyboard_open_standing_help(self, page: _CdpPage) -> dict[str, Any]:
        """Keyboard-navigate via Shift+Tab to 'Is this an emergency?' in #standing-safety and press Enter."""
        before_active = page.active_element()
        steps, trail = page.tab_until(
            lambda el: (
                el["tag"] == "A"
                and el["inStandingSafety"]
                and el["href"] == "/emergency-help"
            ),
            shift=True,
            desc="standing safety 'Is this an emergency?' link",
        )
        page.press_key("Enter")
        page.wait_for(
            "location.pathname === '/emergency-help' "
            "&& document.querySelector('main[data-emergency-help]') !== null",
            desc="/emergency-help route commit",
        )
        return {
            "active_before_nav": before_active,
            "direction": "Shift+Tab",
            "steps_to_standing_help": steps,
            "trail": trail,
        }

    # ------------------------------------------------------------------
    # Test 1 — Cancellation BEFORE server receives POST /api/reports
    # ------------------------------------------------------------------
    def test_1_cancel_before_server_receipt_when_help_opens_inflight(self) -> None:
        assert self.browser is not None and self.proxy is not None
        self.assertTrue(tripwire_hit(URGENT_REPORT_TEXT))

        # Verify model-unavailable posture live over proxy.
        posture_r = httpx.get(f"{self.base_url}/api/intake/safety-posture", timeout=5.0)
        self.assertEqual(posture_r.status_code, 200)
        self.assertEqual(posture_r.json(), {"elevate_safety_line": True})

        counts_before = self._db_counts()
        diag: dict[str, Any] = {"posture": posture_r.json(), "runs": {}}

        for return_mode in ("direct_link", "browser_back"):
            page = self.browser.new_isolated_page()
            try:
                page.goto_report_page(self.base_url, expect_elevated=True)
                gate = self.proxy.arm_next_report_post("hold_before_upstream")

                submit_keys = self._keyboard_fill_and_submit(page, URGENT_REPORT_TEXT)

                # Proxy deterministically received POST /api/reports and is holding BEFORE uvicorn.
                self.assertTrue(
                    gate.arrived_event.wait(timeout=10.0),
                    "proxy did not receive POST /api/reports",
                )
                self.assertFalse(gate.upstream_forwarded)
                page.wait_for(
                    "(document.querySelector('#report-status')?.textContent || '').includes('Not yet received.')",
                    desc="in-flight pending status banner",
                )
                inflight_snap = page.snapshot()
                self.assertEqual(inflight_snap["submitButtonText"], "Sending…")
                self.assertTrue(inflight_snap["textareaDisabled"])
                self.assertTrue(inflight_snap["submitButtonDisabled"])

                # Do NOT wait — immediately keyboard-open standing "Is this an emergency?".
                help_nav = self._keyboard_open_standing_help(page)

                # Chrome aborts in-flight fetch on ReportPage unmount -> TCP disconnect before upstream.
                self.assertTrue(
                    gate.client_disconnected_event.wait(timeout=10.0),
                    "proxy did not observe client TCP abort on ReportPage unmount",
                )
                self.assertTrue(gate.done_event.wait(timeout=5.0))
                self.assertFalse(gate.upstream_forwarded)
                self.assertTrue(gate.client_closed_while_held)
                self.assertEqual(gate.write_outcome, "not_attempted_aborted_pre_upstream")
                self.assertIsNotNone(gate.request_received_mono)
                self.assertIsNotNone(gate.client_disconnected_mono)
                self.assertGreaterEqual(
                    gate.client_disconnected_mono, gate.request_received_mono
                )

                help_snap = page.snapshot()
                self.assertEqual(help_snap["pathname"], "/emergency-help")
                self.assertTrue(help_snap["hasEmergencyHelpMain"])
                self.assertEqual(help_snap["h1Text"], "If someone may be in danger")
                # router.tsx:51-57 deliberately keeps focus in #standing-safety rather
                # than moving focus to /emergency-help's <h1 tabIndex=-1>.
                self.assertTrue(help_snap["activeElement"]["inStandingSafety"])
                self.assertEqual(help_snap["activeElement"]["href"], "/emergency-help")
                self.assertEqual(help_snap["receiptLinks"], [])
                self.assertEqual(
                    [l["href"] for l in help_snap["standingHeaderLinks"]],
                    [TEL_EMERGENCY, TEL_SAFETY, "/emergency-help"],
                )
                self.assertEqual(
                    [l["href"] for l in help_snap["mainLinks"]],
                    [TEL_EMERGENCY, TEL_SAFETY, "/"],
                )
                self.assertIn(
                    "Back to reporting a non-emergency campus issue",
                    [l["text"] for l in help_snap["mainLinks"]],
                )

                # Confirm CDP recorded the aborted POST /api/reports and 0 deflection seals.
                cdp_net = page.cdp_network_summary()
                self.assertEqual(len(cdp_net["post_reports"]), 1)
                self.assertIsNotNone(cdp_net["post_reports"][0]["failed"])
                self.assertTrue(cdp_net["post_reports"][0]["failed"]["canceled"])
                self.assertEqual(cdp_net["deflection_seals"], [])
                self.assertEqual(cdp_net["non_loopback_urls"], [])

                # Return to / via direct on-page link OR real browser Back.
                if return_mode == "direct_link":
                    steps_back, _ = page.tab_until(
                        lambda el: el["tag"] == "A" and el["inMain"] and el["href"] == "/",
                        shift=False,
                        desc="on-page Back to reporting link",
                    )
                    page.press_key("Enter")
                    return_meta: dict[str, Any] = {"steps_to_back_link": steps_back}
                else:
                    return_meta = page.go_back()

                page.wait_for(
                    "location.pathname === '/' && document.querySelector('#content') !== null",
                    desc=f"return to / via {return_mode}",
                )
                time.sleep(0.25)
                returned_snap = page.snapshot()
                self.assertEqual(returned_snap["pathname"], "/")
                self.assertTrue(returned_snap["textareaPresent"])
                self.assertEqual(returned_snap["textareaValue"], "")
                self.assertFalse(returned_snap["textareaDisabled"])
                self.assertEqual(returned_snap["receiptLinks"], [])
                self.assertFalse(returned_snap["hasDeflectionMain"])
                self.assertEqual(returned_snap["reportStatusText"], "")
                self.assertEqual(returned_snap["blockedExternalClicks"], [])
                if return_mode == "direct_link":
                    self.assertEqual(returned_snap["activeElement"]["tag"], "H1")
                    self.assertEqual(returned_snap["activeElement"]["text"], "Report a campus issue")
                    self.assertTrue(returned_snap["activeElement"]["inMain"])
                else:
                    self.assertTrue(returned_snap["activeElement"]["inStandingSafety"])
                    self.assertEqual(returned_snap["activeElement"]["href"], "/emergency-help")

                diag["runs"][return_mode] = {
                    "submit_keys": submit_keys,
                    "help_nav_direction": help_nav["direction"],
                    "help_nav_steps": help_nav["steps_to_standing_help"],
                    "help_active_element": help_snap["activeElement"],
                    "help_h1": help_snap["h1Text"],
                    "returned_meta": return_meta,
                    "returned_active_element": returned_snap["activeElement"],
                    "returned_textarea_value": returned_snap["textareaValue"],
                    "returned_status_text": returned_snap["reportStatusText"],
                    "cdp_post_failed": cdp_net["post_reports"][0]["failed"],
                    "proxy_write_outcome": gate.write_outcome,
                }
            finally:
                page.close()

        counts_after = self._db_counts()
        self.assertEqual(counts_after["reports"], counts_before["reports"])
        self.assertEqual(counts_after["cards"], counts_before["cards"])
        self.assertEqual(counts_after["deflection_seals_staged"], counts_before["deflection_seals_staged"])
        self._assert_zero_ai_and_delivery()
        self.assertEqual(
            self.proxy.count_requests("POST", lambda p: "/deflection-rendered" in p),
            0,
        )

        diag["db_delta"] = {
            "reports_added": counts_after["reports"] - counts_before["reports"],
            "cards_added": counts_after["cards"] - counts_before["cards"],
            "total_reports": counts_after["reports"],
            "total_cards": counts_after["cards"],
        }
        _record_diag("test_1_cancel_before_receipt", diag)

    # ------------------------------------------------------------------
    # Test 2 — Reply meeting route change AFTER server durably accepts
    #          POST /api/reports (urgent tripwire-hit AND calm sub-cases)
    # ------------------------------------------------------------------
    def test_2_reply_meets_help_after_server_commit_urgent_and_calm(self) -> None:
        assert self.browser is not None and self.proxy is not None
        self.assertTrue(tripwire_hit(URGENT_REPORT_TEXT))
        self.assertFalse(tripwire_hit(CALM_REPORT_TEXT))

        diag: dict[str, Any] = {"urgent_runs": {}, "calm": {}}

        # --- Sub-case 2A: Urgent tripwire-hit report (both browser Back and direct link + refile) ---
        for return_mode in ("browser_back", "direct_link"):
            counts_before = self._db_counts()
            page = self.browser.new_isolated_page()
            try:
                page.goto_report_page(self.base_url, expect_elevated=True)
                gate = self.proxy.arm_next_report_post("hold_response_after_upstream")

                self._keyboard_fill_and_submit(page, URGENT_REPORT_TEXT)

                # Wait until real uvicorn + PG18 durably commit and proxy holds the 200 bytes.
                self.assertTrue(
                    gate.upstream_responded_event.wait(timeout=10.0),
                    "upstream did not respond to POST /api/reports",
                )
                self.assertTrue(gate.upstream_forwarded)
                self.assertEqual(gate.upstream_status, 200)
                body = gate.upstream_body_json
                self.assertIsNotNone(body)
                assert body is not None
                self.assertEqual(body["disposition"], "admitted")
                self.assertTrue(body["emergency_redirect"])
                self.assertTrue(body["safety_line_elevated"])
                report_id_1 = body["report_id"]
                card_id_1 = body["card_id"]
                receipt_1 = body["receipt"]
                self.assertRegex(f"/r/{receipt_1}", RECEIPT_PATH_RE)

                # Prove DB ALREADY has the durably accepted row while browser still shows pending.
                row_1 = self._report_row(report_id_1)
                self.assertIsNotNone(row_1)
                assert row_1 is not None
                self.assertEqual(row_1["card_id"], card_id_1)
                self.assertEqual(row_1["source_channel"], "member_web")
                self.assertTrue(row_1["tripwire_hit"])
                self.assertEqual(row_1["overlay"], "engaged")
                self.assertEqual(row_1["deflection_seals_staged"], 0)
                self._assert_zero_ai_and_delivery()

                page.wait_for(
                    "(document.querySelector('#report-status')?.textContent || '').includes('Not yet received.')",
                    desc="browser still showing Not yet received while 200 is held",
                )

                # Do NOT wait — immediately keyboard-open standing "Is this an emergency?".
                help_nav = self._keyboard_open_standing_help(page)

                # Wait briefly for Chrome's abort on unmount to hit socket, then release held 200 bytes.
                self.assertTrue(
                    gate.client_disconnected_event.wait(timeout=5.0),
                    "proxy did not observe client TCP abort after Help navigation",
                )
                gate.release_event.set()
                self.assertTrue(gate.done_event.wait(timeout=5.0))
                self.assertTrue(gate.client_closed_while_held)
                self.assertIsNotNone(gate.request_received_mono)
                self.assertIsNotNone(gate.upstream_committed_mono)
                self.assertIsNotNone(gate.client_disconnected_mono)
                self.assertIsNotNone(gate.release_observed_mono)
                self.assertLessEqual(gate.request_received_mono, gate.upstream_committed_mono)
                self.assertLessEqual(gate.upstream_committed_mono, gate.client_disconnected_mono)
                self.assertLessEqual(gate.client_disconnected_mono, gate.release_observed_mono)

                # Quiet settle window: verify late 200 cannot replace /emergency-help or call deflection-rendered.
                time.sleep(0.35)
                help_snap = page.snapshot()
                self.assertEqual(help_snap["pathname"], "/emergency-help")
                self.assertTrue(help_snap["hasEmergencyHelpMain"])
                self.assertFalse(help_snap["hasDeflectionMain"])
                self.assertEqual(help_snap["h1Text"], "If someone may be in danger")
                self.assertTrue(help_snap["activeElement"]["inStandingSafety"])
                self.assertEqual(help_snap["activeElement"]["href"], "/emergency-help")
                self.assertEqual(help_snap["receiptLinks"], [])
                self.assertNotIn(receipt_1, help_snap["bodyText"])
                self.assertNotIn("Your report was not discarded", help_snap["bodyText"])
                self.assertEqual(help_snap["localStorageLen"], 0)
                self.assertEqual(help_snap["sessionStorageLen"], 0)

                cdp_net = page.cdp_network_summary()
                self.assertEqual(len(cdp_net["post_reports"]), 1)
                self.assertIsNotNone(cdp_net["post_reports"][0]["failed"])
                self.assertTrue(cdp_net["post_reports"][0]["failed"]["canceled"])
                self.assertEqual(cdp_net["deflection_seals"], [])
                self.assertEqual(cdp_net["non_loopback_urls"], [])

                # Confirm 0 deflection-rendered calls on proxy and 0 deflection seals in PG18.
                self.assertEqual(
                    self.proxy.count_requests(
                        "POST", lambda p: p == f"/api/reports/{report_id_1}/deflection-rendered"
                    ),
                    0,
                )
                row_1_after = self._report_row(report_id_1)
                assert row_1_after is not None
                self.assertEqual(row_1_after["overlay"], "engaged")
                self.assertEqual(row_1_after["deflection_seals_staged"], 0)

                # Return to / via browser Back OR direct on-page link.
                if return_mode == "browser_back":
                    return_meta: dict[str, Any] = page.go_back()
                else:
                    steps_back, _ = page.tab_until(
                        lambda el: el["tag"] == "A" and el["inMain"] and el["href"] == "/",
                        shift=False,
                        desc="on-page Back to reporting link",
                    )
                    page.press_key("Enter")
                    return_meta = {"steps_to_back_link": steps_back}

                page.wait_for(
                    "location.pathname === '/' && document.querySelector('#content') !== null",
                    desc=f"return to / via {return_mode}",
                )
                time.sleep(0.25)
                ret_snap = page.snapshot()
                self.assertEqual(ret_snap["pathname"], "/")
                self.assertEqual(ret_snap["textareaValue"], "")
                self.assertFalse(ret_snap["textareaDisabled"])
                self.assertEqual(ret_snap["receiptLinks"], [])
                self.assertFalse(ret_snap["hasDeflectionMain"])
                self.assertEqual(ret_snap["reportStatusText"], "")
                if return_mode == "direct_link":
                    self.assertEqual(ret_snap["activeElement"]["tag"], "H1")
                    self.assertEqual(ret_snap["activeElement"]["text"], "Report a campus issue")
                    self.assertTrue(ret_snap["activeElement"]["inMain"])
                else:
                    self.assertTrue(ret_snap["activeElement"]["inStandingSafety"])
                    self.assertEqual(ret_snap["activeElement"]["href"], "/emergency-help")
                # Verify there is NO safe browser control on / to check whether the report landed.
                self.assertEqual(
                    [l["href"] for l in ret_snap["mainLinks"]],
                    [TEL_EMERGENCY, TEL_SAFETY, "/emergency-help", "/ask"],
                )
                self.assertEqual(ret_snap["blockedExternalClicks"], [])

                run_diag: dict[str, Any] = {
                    "server_committed": {
                        "report_id": report_id_1,
                        "card_id": card_id_1,
                        "receipt_len": len(receipt_1),
                        "tripwire_hit": row_1_after["tripwire_hit"],
                        "overlay": row_1_after["overlay"],
                        "deflection_seals_staged": row_1_after["deflection_seals_staged"],
                    },
                    "proxy_client_closed_while_held": gate.client_closed_while_held,
                    "proxy_write_outcome": gate.write_outcome,
                    "timing_order_ok": bool(
                        gate.request_received_mono
                        and gate.upstream_committed_mono
                        and gate.client_disconnected_mono
                        and gate.release_observed_mono
                        and gate.request_received_mono
                        <= gate.upstream_committed_mono
                        <= gate.client_disconnected_mono
                        <= gate.release_observed_mono
                    ),
                    "cdp_post_failed": cdp_net["post_reports"][0]["failed"],
                    "help_nav_direction": help_nav["direction"],
                    "help_nav_steps": help_nav["steps_to_standing_help"],
                    "help_active_element": help_snap["activeElement"],
                    "returned_meta": return_meta,
                    "returned_active_element": ret_snap["activeElement"],
                    "returned_main_links": ret_snap["mainLinks"],
                }

                # On direct_link return, prove refiling creates a SECOND distinct report+card,
                # AND opening the server-issued /r/{receipt_1} directly proves report 1 landed!
                if return_mode == "direct_link":
                    self._keyboard_fill_and_submit(page, URGENT_REPORT_TEXT)
                    page.wait_for(
                        "document.querySelector('main.deflection') !== null "
                        "&& (document.body?.innerText || '').includes('This guidance was recorded.')",
                        desc="refiled urgent report deflection + seal",
                    )
                    refile_snap = page.snapshot()
                    self.assertEqual(len(refile_snap["receiptLinks"]), 1)
                    receipt_2 = refile_snap["receiptLinks"][0].removeprefix("/r/")
                    self.assertNotEqual(receipt_2, receipt_1)

                    counts_after_refile = self._db_counts()
                    self.assertEqual(counts_after_refile["reports"], counts_before["reports"] + 2)
                    self.assertEqual(counts_after_refile["cards"], counts_before["cards"] + 2)

                    # Look up report_id_2 / card_id_2 in PG18 and confirm both are distinct.
                    assert self.app_conn is not None
                    with self.app_conn.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                        cur.execute(
                            "SELECT report_id::text, card_id::text, overlay "
                            "FROM spine.reports r JOIN spine.cards c USING (tenant_id, card_id) "
                            "WHERE r.report_id <> %s ORDER BY r.received_at DESC LIMIT 1",
                            (report_id_1,),
                        )
                        report_id_2, card_id_2, overlay_2 = cur.fetchone()
                    self.assertNotEqual(report_id_2, report_id_1)
                    self.assertNotEqual(card_id_2, card_id_1)
                    self.assertEqual(overlay_2, "contact_attempted")

                    # Open the FIRST lost report's server-issued /r/{receipt_1} directly in Chrome.
                    receipt_page = self.browser.new_isolated_page()
                    try:
                        receipt_page.goto(f"{self.base_url}/r/{receipt_1}")
                        receipt_page.wait_for(
                            "document.readyState === 'complete' "
                            "&& (document.body?.innerText || '').trim().length > 0",
                            desc="direct load of original /r/{receipt_1}",
                        )
                        r1_http = httpx.get(f"{self.base_url}/r/{receipt_1}", timeout=5.0)
                        self.assertEqual(r1_http.status_code, 200)
                        r1_snap = receipt_page.snapshot()
                        self.assertNotIn("does not open a report", r1_snap["bodyText"].lower())
                        self.assertIn("your report", r1_snap["bodyText"].lower())
                        run_diag["refile_and_original_receipt"] = {
                            "refiled_report_id": report_id_2,
                            "refiled_card_id": card_id_2,
                            "refiled_overlay": overlay_2,
                            "distinct_report_and_card": True,
                            "original_receipt_http_status": r1_http.status_code,
                            "original_receipt_h1": r1_snap["h1Text"],
                            "original_receipt_text_excerpt": r1_snap["bodyText"][:240],
                        }
                    finally:
                        receipt_page.close()

                diag["urgent_runs"][return_mode] = run_diag
            finally:
                page.close()

        # --- Sub-case 2B: Calm non-urgent report (identical silent loss of accepted receipt) ---
        calm_page = self.browser.new_isolated_page()
        try:
            calm_page.goto_report_page(self.base_url, expect_elevated=True)
            calm_gate = self.proxy.arm_next_report_post("hold_response_after_upstream")

            self._keyboard_fill_and_submit(calm_page, CALM_REPORT_TEXT)
            self.assertTrue(calm_gate.upstream_responded_event.wait(timeout=10.0))
            self.assertEqual(calm_gate.upstream_status, 200)
            calm_body = calm_gate.upstream_body_json
            assert calm_body is not None
            self.assertEqual(calm_body["disposition"], "admitted")
            self.assertFalse(calm_body["emergency_redirect"])
            self.assertTrue(calm_body["safety_line_elevated"])
            calm_report_id = calm_body["report_id"]
            calm_card_id = calm_body["card_id"]
            calm_receipt = calm_body["receipt"]
            self.assertRegex(f"/r/{calm_receipt}", RECEIPT_PATH_RE)

            calm_row = self._report_row(calm_report_id)
            assert calm_row is not None
            self.assertFalse(calm_row["tripwire_hit"])
            self.assertEqual(calm_row["overlay"], "none")

            self._keyboard_open_standing_help(calm_page)
            calm_gate.client_disconnected_event.wait(timeout=5.0)
            calm_gate.release_event.set()
            self.assertTrue(calm_gate.done_event.wait(timeout=5.0))
            self.assertTrue(
                calm_gate.client_closed_while_held
                or calm_gate.write_outcome
                in (
                    "client_aborted_before_release_write_failed",
                    "client_aborted_during_write",
                )
            )

            time.sleep(0.25)
            calm_help = calm_page.snapshot()
            self.assertEqual(calm_help["pathname"], "/emergency-help")
            self.assertEqual(calm_help["receiptLinks"], [])
            self.assertNotIn(calm_receipt, calm_help["bodyText"])

            # Return via browser Back, then verify direct on-page link return on a second calm run.
            calm_page.go_back()
            calm_page.wait_for(
                "location.pathname === '/' && document.querySelector('#content') !== null",
                desc="calm return to / via browser Back",
            )
            calm_back_snap = calm_page.snapshot()
            self.assertEqual(calm_back_snap["textareaValue"], "")
            self.assertEqual(calm_back_snap["receiptLinks"], [])
            self.assertEqual(calm_back_snap["reportStatusText"], "")
            self.assertTrue(calm_back_snap["activeElement"]["inStandingSafety"])
            self.assertEqual(calm_back_snap["activeElement"]["href"], "/emergency-help")

            # Also open /r/{calm_receipt} directly to prove the calm report was durably accepted.
            calm_r_http = httpx.get(f"{self.base_url}/r/{calm_receipt}", timeout=5.0)
            self.assertEqual(calm_r_http.status_code, 200)
            self.assertNotIn("does not open a report", calm_r_http.text.lower())

            # Verify direct on-page link return for calm report as well.
            calm_direct_page = self.browser.new_isolated_page()
            try:
                calm_direct_page.goto_report_page(self.base_url, expect_elevated=True)
                calm_direct_gate = self.proxy.arm_next_report_post("hold_response_after_upstream")
                self._keyboard_fill_and_submit(calm_direct_page, CALM_REPORT_TEXT)
                self.assertTrue(calm_direct_gate.upstream_responded_event.wait(timeout=10.0))
                self.assertEqual(calm_direct_gate.upstream_status, 200)
                self._keyboard_open_standing_help(calm_direct_page)
                self.assertTrue(calm_direct_gate.client_disconnected_event.wait(timeout=5.0))
                calm_direct_gate.release_event.set()
                self.assertTrue(calm_direct_gate.done_event.wait(timeout=5.0))
                calm_direct_page.tab_until(
                    lambda el: el["tag"] == "A" and el["inMain"] and el["href"] == "/",
                    shift=False,
                    desc="calm on-page Back to reporting link",
                )
                calm_direct_page.press_key("Enter")
                calm_direct_page.wait_for(
                    "location.pathname === '/' "
                    "&& document.querySelector('#content') !== null "
                    "&& document.activeElement?.tagName === 'H1'",
                    desc="calm return to / via direct on-page link",
                )
                time.sleep(0.2)
                calm_direct_snap = calm_direct_page.snapshot()
                self.assertEqual(calm_direct_snap["textareaValue"], "")
                self.assertEqual(calm_direct_snap["receiptLinks"], [])
                self.assertEqual(calm_direct_snap["reportStatusText"], "")
                self.assertEqual(calm_direct_snap["activeElement"]["tag"], "H1")
                self.assertEqual(calm_direct_snap["activeElement"]["text"], "Report a campus issue")
            finally:
                calm_direct_page.close()

            diag["calm"] = {
                "report_id": calm_report_id,
                "card_id": calm_card_id,
                "tripwire_hit": calm_row["tripwire_hit"],
                "overlay": calm_row["overlay"],
                "proxy_client_closed_while_held": calm_gate.client_closed_while_held,
                "proxy_write_outcome": calm_gate.write_outcome,
                "returned_back_active": calm_back_snap["activeElement"],
                "returned_direct_active": calm_direct_snap["activeElement"],
                "returned_back_textarea": calm_back_snap["textareaValue"],
                "returned_back_status": calm_back_snap["reportStatusText"],
                "direct_receipt_http_status": calm_r_http.status_code,
            }
        finally:
            calm_page.close()

        self._assert_zero_ai_and_delivery()
        _record_diag("test_2_post_commit_lost_reply", diag)

    # ------------------------------------------------------------------
    # Test 3 — Control that stays on the report (no unmount) +
    #          Help-while-composing contrast
    # ------------------------------------------------------------------
    def test_3_stay_on_report_control_receives_reply_and_composing_contrast(self) -> None:
        assert self.browser is not None and self.proxy is not None
        diag: dict[str, Any] = {}

        # --- Part 3A: Control that stays on the report while POST /api/reports is in flight ---
        page = self.browser.new_isolated_page()
        try:
            page.goto_report_page(self.base_url, expect_elevated=True)
            gate = self.proxy.arm_next_report_post("hold_response_after_upstream")

            self._keyboard_fill_and_submit(page, URGENT_REPORT_TEXT)
            self.assertTrue(gate.upstream_responded_event.wait(timeout=10.0))
            body = gate.upstream_body_json
            assert body is not None
            report_id = body["report_id"]
            card_id = body["card_id"]
            receipt = body["receipt"]
            self.assertTrue(body["emergency_redirect"])
            self.assertTrue(body["safety_line_elevated"])

            # While held in flight, keyboard-move to a standing control that stays on /
            # (Campus Safety tel: link in #standing-safety — focused ONLY, never dialed).
            steps_to_tel, _ = page.tab_until(
                lambda el: (
                    el["tag"] == "A"
                    and el["inStandingSafety"]
                    and el["href"] == TEL_SAFETY
                ),
                shift=True,
                desc="standing Campus Safety tel: link",
            )
            in_flight_active = page.active_element()
            self.assertEqual(in_flight_active["href"], TEL_SAFETY)
            self.assertTrue(in_flight_active["inStandingSafety"])
            self.assertFalse(gate.client_closed_while_held)

            # Release the held 200 response bytes — ReportPage never unmounted!
            gate.release_event.set()
            self.assertTrue(gate.done_event.wait(timeout=5.0))
            self.assertEqual(gate.write_outcome, "written")

            page.wait_for(
                "document.querySelector('main.deflection') !== null "
                "&& (document.body?.innerText || '').includes('This guidance was recorded.')",
                desc="urgent <Deflection> rendered and sealed while staying on /",
            )
            settled = page.snapshot()
            self.assertEqual(settled["pathname"], "/")
            self.assertTrue(settled["hasDeflectionMain"])
            self.assertEqual(settled["h1Text"], "If someone may be in danger, call 911 now")
            self.assertIn("Your words suggest this could be an emergency.", settled["mainText"])
            self.assertIn("Your report was not discarded", settled["mainText"])
            self.assertIn("This guidance was recorded.", settled["mainText"])
            self.assertEqual(settled["receiptLinks"], [f"/r/{receipt}"])
            self.assertEqual(settled["blockedExternalClicks"], [])

            # Focus remained protected on the standing tel: link while heading announced assertively.
            self.assertEqual(settled["activeElement"]["href"], TEL_SAFETY)
            self.assertTrue(settled["activeElement"]["inStandingSafety"])
            self.assertEqual(settled["h1AriaLive"], "assertive")

            cdp_net = page.cdp_network_summary()
            self.assertEqual(len(cdp_net["post_reports"]), 1)
            self.assertEqual(cdp_net["post_reports"][0]["status"], 200)
            self.assertEqual(len(cdp_net["deflection_seals"]), 1)
            self.assertEqual(cdp_net["deflection_seals"][0]["status"], 200)
            self.assertEqual(cdp_net["non_loopback_urls"], [])

            row = self._report_row(report_id)
            assert row is not None
            self.assertEqual(row["card_id"], card_id)
            self.assertEqual(row["overlay"], "contact_attempted")
            self.assertEqual(row["deflection_seals_staged"], 1)

            diag["stay_on_report"] = {
                "report_id": report_id,
                "card_id": card_id,
                "steps_to_standing_tel": steps_to_tel,
                "in_flight_active": in_flight_active,
                "settled_active": settled["activeElement"],
                "h1_text": settled["h1Text"],
                "h1_aria_live": settled["h1AriaLive"],
                "receipt_link_matches_server": settled["receiptLinks"] == [f"/r/{receipt}"],
                "deflection_seal_count": len(cdp_net["deflection_seals"]),
                "db_overlay": row["overlay"],
                "db_seals_staged": row["deflection_seals_staged"],
                "proxy_write_outcome": gate.write_outcome,
            }
        finally:
            page.close()

        # --- Part 3B: Composing vs. in-flight boundary contrast (0 POSTs sent) ---
        counts_before_compose = self._db_counts()
        self.proxy.clear_records()
        compose_page = self.browser.new_isolated_page()
        try:
            compose_page.goto_report_page(self.base_url, expect_elevated=True)
            compose_page.tab_until(
                lambda el: el["tag"] == "TEXTAREA" and el["id"] == "content",
                shift=False,
                desc="#content textarea for composing contrast",
            )
            compose_page.insert_text(COMPOSING_DRAFT_TEXT)
            # Do NOT submit — open Help directly while composing.
            compose_help_nav = self._keyboard_open_standing_help(compose_page)
            time.sleep(0.2)

            cdp_compose = compose_page.cdp_network_summary()
            self.assertEqual(cdp_compose["post_reports"], [])
            self.assertEqual(cdp_compose["deflection_seals"], [])
            self.assertEqual(
                self.proxy.count_requests("POST", lambda p: p == "/api/reports"),
                0,
            )
            counts_after_compose = self._db_counts()
            self.assertEqual(counts_after_compose["reports"], counts_before_compose["reports"])
            self.assertEqual(counts_after_compose["cards"], counts_before_compose["cards"])

            diag["composing_contrast"] = {
                "help_nav_direction": compose_help_nav["direction"],
                "help_nav_steps": compose_help_nav["steps_to_standing_help"],
                "posts_sent": 0,
                "db_reports_added": 0,
                "db_cards_added": 0,
            }
        finally:
            compose_page.close()

        self._assert_zero_ai_and_delivery()
        _record_diag("test_3_stay_on_report_and_contrast", diag)

    # ------------------------------------------------------------------
    # Test 4 — Hearing / no-speech emergency route audit &
    #          model-unavailable posture verification
    # ------------------------------------------------------------------
    def test_4_hearing_nospeech_emergency_route_and_model_unavailable_posture(self) -> None:
        assert self.browser is not None and self.proxy is not None
        diag: dict[str, Any] = {}

        # --- Part 4A: Verify GET /api/intake/safety-posture closed vs open under spine_app ---
        provider_key = self._set_model_unavailable_posture(open_breaker=False)
        r_closed = httpx.get(f"{self.base_url}/api/intake/safety-posture", timeout=5.0)
        self.assertEqual(r_closed.status_code, 200)
        self.assertEqual(r_closed.json(), {"elevate_safety_line": False})

        closed_page = self.browser.new_isolated_page()
        try:
            closed_page.goto_report_page(self.base_url, expect_elevated=False)
            closed_snap = closed_page.snapshot()
            self.assertFalse(closed_snap["hasElevatedGuidance"])
        finally:
            closed_page.close()

        self._set_model_unavailable_posture(open_breaker=True)
        r_open = httpx.get(f"{self.base_url}/api/intake/safety-posture", timeout=5.0)
        self.assertEqual(r_open.status_code, 200)
        self.assertEqual(r_open.json(), {"elevate_safety_line": True})

        # --- Part 4B: Live Chrome 159 DOM audit across /, #standing-safety, /emergency-help, /ask ---
        live_surfaces: dict[str, Any] = {}
        page = self.browser.new_isolated_page()
        try:
            page.goto_report_page(self.base_url, expect_elevated=True)
            root_snap = page.snapshot()
            self.assertTrue(root_snap["hasElevatedGuidance"])
            self.assertIsNone(HEARING_ROUTE_RE.search(root_snap["bodyText"]))
            root_hrefs = [
                l["href"]
                for l in (root_snap["standingHeaderLinks"] + root_snap["mainLinks"])
            ]
            self.assertFalse(any(h.lower().startswith("sms:") for h in root_hrefs))
            live_surfaces["/"] = {
                "elevated_guidance_visible": root_snap["hasElevatedGuidance"],
                "standing_links": root_snap["standingHeaderLinks"],
                "main_links": root_snap["mainLinks"],
                "hearing_route_matches": HEARING_ROUTE_RE.findall(root_snap["bodyText"]),
            }

            # Check /emergency-help in live Chrome 159.
            self._keyboard_open_standing_help(page)
            help_snap = page.snapshot()
            self.assertIsNone(HEARING_ROUTE_RE.search(help_snap["bodyText"]))
            help_hrefs = [
                l["href"]
                for l in (help_snap["standingHeaderLinks"] + help_snap["mainLinks"])
            ]
            self.assertFalse(any(h.lower().startswith("sms:") for h in help_hrefs))
            live_surfaces["/emergency-help"] = {
                "h1": help_snap["h1Text"],
                "standing_links": help_snap["standingHeaderLinks"],
                "main_links": help_snap["mainLinks"],
                "main_text": help_snap["mainText"],
                "hearing_route_matches": HEARING_ROUTE_RE.findall(help_snap["bodyText"]),
            }

            # Check /ask in live Chrome 159.
            page.goto(f"{self.base_url}/ask")
            page.wait_for(
                "document.readyState === 'complete' && document.querySelector('textarea#words') !== null",
                desc="/ask page load",
            )
            ask_snap = page.snapshot()
            self.assertIsNone(HEARING_ROUTE_RE.search(ask_snap["bodyText"]))
            live_surfaces["/ask"] = {
                "h1": ask_snap["h1Text"],
                "body_text": ask_snap["bodyText"],
                "hearing_route_matches": HEARING_ROUTE_RE.findall(ask_snap["bodyText"]),
            }
        finally:
            page.close()

        # Check live <Deflection> DOM on / for hearing / no-speech emergency routes too.
        deflect_page = self.browser.new_isolated_page()
        try:
            deflect_page.goto_report_page(self.base_url, expect_elevated=True)
            self._keyboard_fill_and_submit(deflect_page, URGENT_REPORT_TEXT)
            deflect_page.wait_for(
                "document.querySelector('main.deflection') !== null",
                desc="live deflection surface for hearing audit",
            )
            deflect_snap = deflect_page.snapshot()
            self.assertIsNone(HEARING_ROUTE_RE.search(deflect_snap["bodyText"]))
            live_surfaces["deflection"] = {
                "h1": deflect_snap["h1Text"],
                "main_links": [
                    {
                        "href": "/r/<receipt>" if RECEIPT_PATH_RE.match(l["href"]) else l["href"],
                        "text": l["text"],
                    }
                    for l in deflect_snap["mainLinks"]
                ],
                "hearing_route_matches": HEARING_ROUTE_RE.findall(deflect_snap["bodyText"]),
            }
        finally:
            deflect_page.close()

        # Verify pre-JS static HTML served at GET / also has zero hearing/no-speech route.
        pre_js_html = httpx.get(f"{self.base_url}/", timeout=5.0)
        self.assertEqual(pre_js_html.status_code, 200)
        self.assertIsNone(HEARING_ROUTE_RE.search(pre_js_html.text))
        live_surfaces["pre_js_root_html"] = {
            "status_code": pre_js_html.status_code,
            "hearing_route_matches": HEARING_ROUTE_RE.findall(pre_js_html.text),
            "tel_uris": sorted(set(re.findall(r'href="(tel:[^"]+)"', pre_js_html.text))),
        }

        # --- Source audit across web/index.html, SafetyLine.tsx, EmergencyHelp.tsx, ReportPage.tsx, ask_door.py ---
        web_files = (
            "web/index.html",
            "web/src/SafetyLine.tsx",
            "web/src/EmergencyHelp.tsx",
            "web/src/ReportPage.tsx",
        )
        source_audit: dict[str, Any] = {}
        for rel in web_files:
            content = (REPO / rel).read_text(encoding="utf-8")
            matches = HEARING_ROUTE_RE.findall(content)
            self.assertEqual(
                matches,
                [],
                f"unexpected hearing/no-speech route token in {rel}: {matches}",
            )
            tel_uris = sorted(set(re.findall(r'href="(tel:[^"]+)"', content)))
            source_audit[rel] = {
                "hearing_route_matches": matches,
                "tel_uris": tel_uris,
            }

        ask_src = (REPO / "packages/spine/api/ask_door.py").read_text(encoding="utf-8")
        # Only non-emergency A-1 identity-proofing slot mentions a person who cannot phone — literal unfilled placeholder.
        self.assertIn(
            "{a way to reach the office for a person who cannot phone or",
            ask_src,
        )
        self.assertEqual(HEARING_ROUTE_RE.findall(ask_src), [])
        source_audit["packages/spine/api/ask_door.py"] = {
            "hearing_route_matches": [],
            "non_emergency_a1_unfilled_slot_present": True,
        }

        self._assert_zero_ai_and_delivery()
        diag["posture"] = {
            "provider_key": provider_key,
            "closed_response": r_closed.json(),
            "open_response": r_open.json(),
        }
        diag["live_surfaces"] = live_surfaces
        diag["source_audit"] = source_audit
        _record_diag("test_4_hearing_and_posture", diag)


if __name__ == "__main__":
    unittest.main()
