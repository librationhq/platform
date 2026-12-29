"""Independent live full-stack + real-Chrome UX sweep for Operator Closure
journeys O09 (harm correction), O10 (merge without losing obligations), and
O12 (resolve and prove) on landed main commit eacd3624.

Exercises live Docker PostgreSQL 18 (via ``db_util``), live loopback FastAPI
(serving a fresh Vite build into a temporary directory), real local RFC-3161
TSA proof anchoring and offline verification, and real headless Google Chrome
via offline/loopback ``--remote-debugging-pipe`` with real keyboard input,
``Accessibility.getFullAXTree``, and 320px CSS viewport reflow checks.

Structure:
- ``OperatorClosureO09O10O12PassingControlsTest`` proves passing backend API,
  store, proof-verification, and Chrome console behaviors across O09, O10,
  and O12 (every control must PASS).
- ``OperatorClosureO09O10O12FailingWitnessesTest`` encodes normative AC-7
  requirements from ``exchange/DERIVED-FLOORS-PACKET-r2.md`` for O09, O10,
  and O12 and fails with exact live Chrome DOM, AXTree, focus, reflow, and
  API-vs-UI evidence for every Product Gap (PG) and Functional Failure (FF).

Fictional data only: RFC-2606 ``@example.edu`` addresses and dialable fictional
NANP 555-01xx endpoints. Automated software sweeps never credit physical AT
hardware runs (WK/VS/NC/NF/JC/TC) or physical operator profiles (P-O-01..06).
"""
from __future__ import annotations

import atexit
import fcntl
import http.cookiejar
import json
import os
import pathlib
import queue
import re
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

from packages.spine import worker  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    confession_reach,
    confession_told_first,
)
from packages.spine.notify.correction import (  # noqa: E402
    reopen_for_correction,
)
from packages.spine.notify.provider import SendRefused  # noqa: E402
from packages.spine.notify.send import record_dlr  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card,
    export_card_scoped,
    parse_export_bytes,
    read_export,
    write_export,
)
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.route.apply import ActionRefused, commit_action  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth,
    health_provider,
)
from packages.spine.window import assemble_window  # noqa: E402

T1 = db_util.TENANT
RELEASE = "o09-o10-o12-sweep/v1"
NOW = datetime.now(timezone.utc) - timedelta(minutes=10)
CAMPUS_TZ = "America/Los_Angeles"

APPROVER_SEAT = "dean-rivera"
NON_APPROVER_SEAT = "r-okafor"
SANDBOX_PW = "meridian-sandbox"

HALL = "space-closure-hall"
ENTRY = "space-closure-entry"
DESK = "seat-closure-desk"
DESK_CTRL = "seat-closure-controls"

WREN = "closure-wren"
OKAFOR = "closure-okafor"
NADIA = "closure-nadia"
TAM = "closure-tam"

ENDPOINTS = {
    WREN: "+12015550171",
    OKAFOR: "+12015550172",
    NADIA: "+12015550173",
    TAM: "+12015550174",
}
EMAILS = {ref: f"{ref}@example.edu" for ref in ENDPOINTS}
REPORTER_EMAIL = "closure-wren@example.edu"

_SHARED_VITE_TMP: tempfile.TemporaryDirectory | None = None
_SHARED_VITE_DIST: pathlib.Path | None = None


def _ensure_vite_dist() -> pathlib.Path:
    """Build the Vite SPA once per process into a TemporaryDirectory cleaned up
    at exit so multiple TestCase classes can mount against a live dist tree."""
    global _SHARED_VITE_TMP, _SHARED_VITE_DIST
    if _SHARED_VITE_DIST is not None and (_SHARED_VITE_DIST / "index.html").is_file():
        return _SHARED_VITE_DIST
    tmp = tempfile.TemporaryDirectory(prefix="libration-o09-o10-o12-dist-")
    out_dir = pathlib.Path(tmp.name) / "dist"
    web_dir = REPO / "web"
    vite_bin = web_dir / "node_modules" / ".bin" / "vite"
    if not vite_bin.exists():
        tmp.cleanup()
        raise RuntimeError(f"Vite binary missing at {vite_bin}")
    proc = subprocess.run(
        [str(vite_bin), "build", "--outDir", str(out_dir), "--emptyOutDir"],
        cwd=str(web_dir),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if proc.returncode != 0:
        tmp.cleanup()
        raise RuntimeError(
            f"Vite build failed ({proc.returncode}):\n{proc.stdout}\n{proc.stderr}"
        )
    if not (out_dir / "index.html").is_file():
        tmp.cleanup()
        raise RuntimeError(f"Vite build did not emit {out_dir / 'index.html'}")
    _SHARED_VITE_TMP = tmp
    _SHARED_VITE_DIST = out_dir
    atexit.register(tmp.cleanup)
    return out_dir


def _scripted_prompt(
    conn, card_id, step, card_so_far, *, taxonomy_release=None,
    graph_release=None,
) -> str:
    return f"prompt for {step}"


def _make_mind(leaf: str, entity_ref: str, issue_desc: str, *, urgency: str = "elevated"):
    def _call(step: str) -> dict:
        base = {"rationale": "closure sweep fixture", "confidence": 0.92}
        return {
            "u1": {
                **base,
                "campus_relevant": True,
                "emergency_like": False,
                "person_implicating": False,
            },
            "u2": {**base, "leaf": leaf},
            "u3": {
                **base,
                "graph_release_ref": RELEASE,
                "candidates": [
                    {"entity_ref": entity_ref, "rank": 1, "score": 0.96},
                ],
            },
            "u4": {
                **base,
                "urgency": urgency,
                "safety_adjacent": False,
                "person_implicating": False,
            },
            "u5": {**base},
            "u6": {**base},
            "u7": {**base, "issue_description": issue_desc},
            "u8": {**base},
        }[step]

    return _call


class _FakeSmsWire:
    wire = "fake"

    def __init__(self, refuse=()):
        self.refuse = set(refuse)
        self.sent: list[dict] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if endpoint in self.refuse:
            raise SendRefused("carrier refused fictional endpoint")
        ref = f"SM-{client_ref[:8]}-{len(self.sent) + 1}"
        self.sent.append({"endpoint": endpoint, "body": body, "ref": ref})
        return ref


class _FakeEmailWire:
    wire = "fake"

    def __init__(self, refuse=()):
        self.refuse = set(refuse)
        self.sent: list[dict] = []

    def send(
        self, *, endpoint: str, subject: str, body: str, client_ref: str,
    ) -> str:
        if endpoint in self.refuse:
            raise SendRefused("mail relay refused fictional endpoint")
        ref = f"EM-{client_ref[:8]}-{len(self.sent) + 1}"
        self.sent.append({"endpoint": endpoint, "subject": subject, "body": body, "ref": ref})
        return ref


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
        self._stderr_thread = threading.Thread(target=self._drain_stderr, daemon=True)
        self._stderr_thread.start()
        self._reader_thread = threading.Thread(target=self._read_loop, daemon=True)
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
            extra = f" (reader_err={self._reader_err!r})" if self._reader_err else ""
            raise TimeoutError(f"CDP command timed out: {method}{extra}") from exc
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
    viewport emulation (320px reflow), and ``Accessibility.getFullAXTree``."""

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

    def set_viewport(self, width: int, height: int) -> None:
        self.call(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": False,
            },
        )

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
        self, js_predicate: str, *, timeout: float = 12.0, desc: str = "",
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
        got = self.eval(f"document.querySelector({json.dumps(selector)})?.value")
        if got != value:
            raise AssertionError(f"Expected {selector} value {value!r}, got {got!r}")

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
            raise AssertionError(f"Could not select option {value!r} on {selector}")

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

    def ax_status_texts(self) -> list[str]:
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
            if role in ("status", "alert") or props.get("live") in ("polite", "assertive"):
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


def _seed_campus(conn) -> None:
    """Seed one fictional campus graph with Hall (electric_power, building_controls),
    Entry (access.entrance for reporter ride-back), four fictional residents,
    and one declared high-need dependency."""
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        cur.execute(
            "SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1"
        )
        ontology = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.releases (release_id, kind, ratified_by, "
            "ratified_at, note) VALUES (%s, 'graph', 'founder (closure sweep)', "
            "'2026-08-13', 'fictional closure sweep campus')",
            (RELEASE,),
        )
        cur.execute(
            "INSERT INTO spine.graph_releases (tenant_id, release_id, "
            "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
            (
                T1,
                RELEASE,
                ontology,
                '{"source":"synthetic fixture","ingestion_run":"o09-o10-o12"}',
            ),
        )
        for node, kind, label in (
            (HALL, "space", "Closure Hall"),
            (ENTRY, "space", "West Entry"),
            (DESK, "duty_seat", "Closure Facilities Desk"),
            (DESK_CTRL, "duty_seat", "Closure Controls Desk"),
        ):
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}')",
                (T1, RELEASE, ontology, node, kind, label),
            )
        for src, dst, leaf in (
            (HALL, DESK, "utility.electric_power"),
            (HALL, DESK_CTRL, "utility.building_controls"),
            (ENTRY, DESK, "access.entrance"),
        ):
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s, %s, %s, 'route_to', %s, %s, 'asserted_fact', "
                "'{\"source_document\":\"plan.pdf\"}', %s::jsonb)",
                (T1, RELEASE, ontology, src, dst, json.dumps({"issue_class": leaf})),
            )
        for ref in (WREN, OKAFOR, NADIA, TAM):
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s, %s, %s, 'residence', %s, "
                "'sis.housing', %s, %s)",
                (T1, ref, HALL, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                (T1, ref, ENDPOINTS[ref], NOW - timedelta(hours=1), NOW),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at, opted_out) VALUES "
                "(%s, %s, 'email', %s, 'sis.contacts', %s, %s, %s)",
                (T1, ref, EMAILS[ref], NOW - timedelta(hours=1), NOW, ref == NADIA),
            )
        # Map OKAFOR to ENTRY as well so SMS reports about ENTRY match OKAFOR.
        cur.execute(
            "INSERT INTO spine.memberships (tenant_id, member_ref, "
            "entity_ref, relation, valid_from, source, as_of, mirrored_at) "
            "VALUES (%s, %s, %s, 'role', %s, 'sis.roles', %s, %s)",
            (T1, OKAFOR, ENTRY, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
        )
        cur.execute(
            "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, "
            "target_ref, target_kind, relation, placed_at) "
            "VALUES (%s, %s, %s, 'space', 'depends on power', %s)",
            (T1, WREN, HALL, NOW - timedelta(days=5)),
        )
        cur.execute(
            "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
            (CAMPUS_TZ, T1),
        )


class _ClosureStackMixin:
    """Shared live-stack helpers (subclasses must still invoke ``db_util.start_db``
    directly inside their own ``setUpClass`` per ``test_suite_integrity.py``)."""

    @classmethod
    def _boot_live_stack(cls) -> None:
        db_util.start_db()
        cls._saved_env = {
            k: os.environ.get(k)
            for k in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "o09-o10-o12-sweep-session-secret"

        dist_dir = _ensure_vite_dist()
        from packages.spine.api import app as app_mod

        if app_mod._mounted_console_index(app_mod.app) is None:
            app_mod.mount_console(app_mod.app, dist_dir)

        cls._tmp = tempfile.TemporaryDirectory(prefix="libration-o09-o10-o12-run-")
        tmp_root = pathlib.Path(cls._tmp.name)

        cls.tsa_dir = tmp_root / "tsa"
        cls.tsa_dir.mkdir(parents=True, exist_ok=True)
        _generate_local_tsa(str(cls.tsa_dir))
        cls.trusted_ca = (cls.tsa_dir / "ca.crt").read_bytes()
        cls.tsa_signer = staticmethod(local_tsa_signer(str(cls.tsa_dir)))

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        _seed_campus(cls.conn)

        chrome_bin = _find_chrome_binary()
        profile_dir = tmp_root / "chrome-profile"
        profile_dir.mkdir(parents=True, exist_ok=True)
        cls.browser = _CdpPipeBrowser(chrome_bin, profile_dir)
        cls.chrome_version = cls.browser.version()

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
                with urllib.request.urlopen(f"{cls.base_url}/healthz", timeout=2) as resp:
                    if resp.status == 200:
                        break
            except Exception:  # noqa: BLE001
                time.sleep(0.05)
        else:
            raise RuntimeError("Loopback FastAPI server did not become ready")

        cls.api = _HttpApiClient(cls.base_url)
        # Seed Nadia's SMS STOP through the real inbound SMS webhook.
        code, body = cls.api.post(
            "/webhooks/sms/inbound",
            {"from_number": ENDPOINTS[NADIA], "body": "STOP"},
        )
        if code != 200 or not isinstance(body, dict) or body.get("disposition") != "consent":
            raise RuntimeError(f"Failed to seed Nadia STOP: {code} {body}")

        win, unconfigured = assemble_window(cls.conn, tenant_id=T1)
        if unconfigured is not None:
            raise RuntimeError(f"Campus window unconfigured: {unconfigured}")
        cls.window = staticmethod(win)

    @classmethod
    def _shutdown_live_stack(cls) -> None:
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

    def setUp(self):
        self.api.clear_cookies()
        self.page = self.browser.open_page()
        self.page.clear_cookies()

    def tearDown(self):
        if hasattr(self, "page"):
            self.page.close()

    def _q(self, sql: str, *params):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(sql, params)
            return cur.fetchall()

    def _card_tuple(self, card_id: str) -> tuple[str, str, str, str]:
        [(base, resolve, protect, overlay)] = self._q(
            "SELECT base, resolve, protect, overlay FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            T1,
            card_id,
        )
        return (base, resolve, protect, overlay)

    def _beat(
        self,
        *,
        mind=None,
        sms=None,
        email=None,
        with_tsa: bool = False,
        now: datetime | None = None,
    ) -> dict:
        understanding = None
        if mind is not None:
            provider = health_provider(self.conn)
            understanding = worker.Understanding(
                call=lambda step, prompt, on_progress: mind(step),
                prompts_for=_scripted_prompt,
                model_for=lambda step: ("stub-model", "v0"),
                taxonomy_release="issue-taxonomy/v0",
                window_at=self.window,
                health=DbProviderHealth(
                    lambda: psycopg.connect(db_util.DSN, autocommit=True),
                    provider=provider,
                ),
            )
        kwargs: dict = {
            "tenant_id": T1,
            "adapter": sms if sms is not None else _FakeSmsWire(),
            "email_adapter": email if email is not None else _FakeEmailWire(),
            "understanding": understanding,
            "window_at": self.window,
            "now": now or datetime.now(timezone.utc),
        }
        if with_tsa:
            kwargs["sign"] = self.tsa_signer
            kwargs["trusted_ca_pem"] = self.trusted_ca
        out = worker.beat(self.conn, **kwargs)
        self.assertEqual(out.get("errors"), {}, f"worker.beat errors: {out}")
        return out

    def _submit_web_report(self, text: str) -> str:
        code, body = self.api.post(
            "/api/reports",
            {"reporter_ref": REPORTER_EMAIL, "content_text": text},
        )
        self.assertEqual(code, 200, f"report submit failed: {code} {body}")
        card_id = body["card_id"]
        self.assertTrue(card_id, body)
        return card_id

    def _submit_sms_report(self, phone: str, text: str) -> str:
        code, body = self.api.post(
            "/webhooks/sms/inbound",
            {"from_number": phone, "body": text},
        )
        self.assertEqual(code, 200, f"SMS report submit failed: {code} {body}")
        self.assertEqual(body.get("disposition"), "admitted", body)
        [(card_id,)] = self._q(
            "SELECT card_id::text FROM spine.reports "
            "WHERE tenant_id = %s AND content_text = %s "
            "ORDER BY received_at DESC LIMIT 1",
            T1,
            text,
        )
        return card_id

    def _console_sign_in(self, handle: str = APPROVER_SEAT, card_id: str | None = None) -> None:
        url = f"{self.base_url}/console"
        if card_id:
            url += f"?card={card_id}"
        self.page.navigate(url)
        self.page.wait_for(
            "Boolean(document.querySelector('input[autocomplete=\"username\"]'))",
            desc="SignIn handle input",
        )
        self.page.clear_and_type('input[autocomplete="username"]', handle)
        self.page.clear_and_type('input[autocomplete="current-password"]', SANDBOX_PW)
        self.page.press_enter()
        self.page.wait_for(
            """(() => {
                const m = document.querySelector('header.mast .meta');
                return Boolean(m && m.textContent && !/signed out|loading/i.test(m.textContent));
            })()""",
            desc=f"signed-in masthead for {handle}",
        )

    def _open_card_signed_in(self, card_id: str, handle: str = APPROVER_SEAT) -> None:
        self._console_sign_in(handle, card_id=card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('section.holds[aria-label=\"What holds this card open\"]'))",
            desc=f"Holds panel for {card_id}",
        )
        self.page.wait_for(
            "Boolean(document.querySelector('section.ledgrid'))",
            desc=f"Ledger panel for {card_id}",
        )

    def _keyboard_confirm_button_by_text(self, button_substring: str, confirm_substring: str) -> None:
        """Focus a hold-to-sign trigger by text, press Enter to open inline
        ``.confirmstep``, Tab to the confirm button, and press Enter."""
        found = self.page.eval(
            f"""(() => {{
                const needle = {json.dumps(button_substring)}.toLowerCase();
                const btn = Array.from(document.querySelectorAll('button.signhold'))
                    .find(b => !b.disabled && (b.innerText || '').toLowerCase().includes(needle));
                if (!btn) return null;
                btn.scrollIntoView({{ block: 'center' }});
                btn.focus();
                return btn.innerText.trim();
            }})()"""
        )
        self.assertIsNotNone(found, f"Could not find armed button matching {button_substring!r}")
        self.page.press_enter()
        self.page.wait_for(
            "Boolean(document.querySelector('.confirmstep'))",
            desc=f"confirmstep for {button_substring}",
        )
        for _ in range(4):
            ae = self.page.active_element()
            if ae.get("tag") == "BUTTON" and confirm_substring.lower() in ae.get("text", "").lower():
                break
            self.page.press_tab()
        ae = self.page.active_element()
        self.assertEqual(ae.get("tag"), "BUTTON", f"Did not land on confirm button: {ae}")
        self.assertIn(
            confirm_substring.lower(),
            ae.get("text", "").lower(),
            f"Unexpected confirm button: {ae}",
        )
        self.page.press_enter()

    def _walk_active_dispatched_card(
        self,
        *,
        text: str,
        leaf: str = "utility.electric_power",
        entity_ref: str = HALL,
        sms_via: str | None = None,
        resolve_notice: bool = False,
        mark_work_done: bool = False,
        with_tsa: bool = False,
    ) -> dict:
        """Create a real card through intake -> beat (understand/route/draft) ->
        approve notice -> beat (dispatch) -> optional assign/ack/work_done."""
        if sms_via is not None:
            card_id = self._submit_sms_report(sms_via, text)
        else:
            card_id = self._submit_web_report(text)
        mind = _make_mind(leaf, entity_ref, f"Closure sweep issue: {leaf}")
        self._beat(mind=mind, with_tsa=with_tsa)
        self.api.sign_in(APPROVER_SEAT)
        code, notices_body = self.api.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(code, 200, f"notices read failed: {code} {notices_body}")
        notice = notices_body["notices"][0]
        notice_id = notice["notice_id"]
        code, app_body = self.api.post(
            f"/api/console/notices/{notice_id}/approve",
            {
                "reason": "Approved to inform affected campus members.",
                "rendering_hash": notice["rendering_hash"],
            },
        )
        self.assertEqual(code, 200, f"notice approve failed: {code} {app_body}")
        sms_wire = _FakeSmsWire()
        email_wire = _FakeEmailWire()
        self._beat(sms=sms_wire, email=email_wire, with_tsa=with_tsa)
        # Ensure notice is folded into events so corrections/exports see it.
        self._beat(with_tsa=with_tsa)
        if resolve_notice:
            code, res_body = self.api.post(
                f"/api/console/notices/{notice_id}/resolve",
                {"reason": "Initial notice ended cleanly."},
            )
            self.assertEqual(code, 200, f"notice resolve failed: {code} {res_body}")
            self._beat(with_tsa=with_tsa)
        wo_id = None
        if mark_work_done:
            code, asg = self.api.post(
                f"/api/console/cards/{card_id}/assign",
                {"assignee_ref": APPROVER_SEAT, "ack_minutes": 30},
            )
            self.assertEqual(code, 200, f"assign failed: {code} {asg}")
            code, ack = self.api.post(
                f"/api/console/assignments/{asg['assignment_id']}/acknowledge",
                {},
            )
            self.assertEqual(code, 200, f"ack failed: {code} {ack}")
            [(wo_id,)] = self._q(
                "SELECT wo_id::text FROM spine.work_orders "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at DESC LIMIT 1",
                T1,
                card_id,
            )
            code, closed = self.api.post(
                f"/api/console/work-orders/{wo_id}/close",
                {"cause": "done", "note": "Work verified complete by crew."},
            )
            self.assertEqual(code, 200, f"wo close failed: {code} {closed}")
            self._beat(with_tsa=with_tsa)
        # Find the folded notice.approved event id for correction linkage.
        ev_rows = self._q(
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'notice.approved' "
            "ORDER BY seq DESC LIMIT 1",
            T1,
            card_id,
        )
        approved_event_id = ev_rows[0][0] if ev_rows else None
        return {
            "card_id": card_id,
            "notice_id": notice_id,
            "approved_event_id": approved_event_id,
            "wo_id": wo_id,
        }

    def _stage_and_authorize_confession(
        self,
        *,
        card_id: str,
        corrects_event_id: str,
        corrects_notice_id: str,
        harmed: list[str],
        reason: str = "Earlier outage guidance misstated safe exit corridor.",
        dispatch_confession: bool = True,
        resolve_confession: bool = False,
        with_tsa: bool = False,
    ) -> dict:
        self.api.sign_in(APPROVER_SEAT)
        code, staged = self.api.post(
            f"/api/console/cards/{card_id}/corrections",
            {
                "reason": reason,
                "corrects_event_id": corrects_event_id,
                "corrects_notice_id": corrects_notice_id,
                "harmed_recipients": harmed,
            },
        )
        self.assertEqual(code, 200, f"corrections POST failed: {code} {staged}")
        self.assertEqual(staged["staged"], True)
        self.assertEqual(staged["harm_correction"], True)

        # Fold so correction.issued enters spine.events.
        self._beat(with_tsa=with_tsa)
        [(corr_event_id,)] = self._q(
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
            "ORDER BY seq DESC LIMIT 1",
            T1,
            card_id,
        )
        expiry = (datetime.now(timezone.utc) + timedelta(hours=12)).isoformat()
        code, conf = self.api.post(
            f"/api/console/cards/{card_id}/confessions",
            {"correction_event_id": corr_event_id, "expiry": expiry},
        )
        self.assertEqual(code, 200, f"confessions POST failed: {code} {conf}")
        conf_notice_id = conf["notice_id"]

        if dispatch_confession:
            # Refuse Nadia's email too (she already has SMS STOP) so Nadia
            # reliably opens a restore_reach last-inch task while Okafor reaches.
            sms_wire = _FakeSmsWire()
            email_wire = _FakeEmailWire(refuse=[EMAILS[NADIA]])
            self._beat(sms=sms_wire, email=email_wire, with_tsa=with_tsa)
            # Advance Okafor's SMS projection to gateway_accepted if at dispatched.
            proj_rows = self._q(
                "SELECT receipt_ref, state FROM spine.delivery_projections "
                "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s "
                "AND channel = 'sms'",
                T1,
                conf_notice_id,
                OKAFOR,
            )
            if proj_rows and proj_rows[0][1] == "dispatched" and proj_rows[0][0]:
                record_dlr(
                    self.conn,
                    tenant_id=T1,
                    provider_ref=proj_rows[0][0],
                    status="delivered",
                    channel="sms",
                )
            # Second beat runs restore_reach sweep + folds events.
            self._beat(sms=sms_wire, email=email_wire, with_tsa=with_tsa)

        if resolve_confession:
            code, res_body = self.api.post(
                f"/api/console/notices/{conf_notice_id}/resolve",
                {"reason": "Confession window ended; last-inch obligations remain tracked."},
            )
            self.assertEqual(code, 200, f"confession resolve failed: {code} {res_body}")
            self._beat(with_tsa=with_tsa)

        return {
            "correction_event_id": corr_event_id,
            "confession_notice_id": conf_notice_id,
            "confession_response": conf,
        }


class OperatorClosureO09O10O12PassingControlsTest(_ClosureStackMixin, unittest.TestCase):
    """Passing controls proving every verified working backend API, store,
    proof-verification, and Chrome 159 console behavior across O09, O10, O12."""

    @classmethod
    def setUpClass(cls):
        cls._boot_live_stack()

    @classmethod
    def tearDownClass(cls):
        cls._shutdown_live_stack()
        db_util.stop_db()

    def test_o09_control_api_harm_correction_confession_holds_and_console_readouts(self):
        """O09 control: API correction -> pre-fold refusal -> fold -> confession
        -> double-confess & discharge refusals -> HR-2 told-first tracking ->
        Chrome CaseRoom/Holds/Escalations rendering -> keyboard last-inch close
        -> API reopen-for-correction."""
        info = self._walk_active_dispatched_card(
            text="O09 control: corridor power failed in Closure Hall.",
            with_tsa=True,
        )
        card_id = info["card_id"]
        notice_id = info["notice_id"]
        approved_event_id = info["approved_event_id"]
        self.assertIsNotNone(approved_event_id)

        self.api.sign_in(APPROVER_SEAT)
        # 1) Stage harm correction naming two harmed people (Okafor & Nadia).
        code, staged = self.api.post(
            f"/api/console/cards/{card_id}/corrections",
            {
                "reason": "Initial guidance named the wrong exit stairwell.",
                "corrects_event_id": approved_event_id,
                "corrects_notice_id": notice_id,
                "harmed_recipients": [OKAFOR, NADIA],
            },
        )
        self.assertEqual(code, 200, staged)
        self.assertEqual(staged, {"staged": True, "harm_correction": True, "issued_by": APPROVER_SEAT})

        # 2) Pre-fold guard: holds immediately reports correction_not_sealed,
        #    and confessions refuses 404 for any unfolded / unknown event id.
        code, holds_pre = self.api.get(f"/api/console/cards/{card_id}/holds")
        self.assertEqual(code, 200, holds_pre)
        self.assertEqual(
            [(h["reason"], h["people"]) for h in holds_pre["correction_holds"]],
            [("correction_not_sealed", 2)],
            holds_pre,
        )
        code, pre_conf = self.api.post(
            f"/api/console/cards/{card_id}/confessions",
            {
                "correction_event_id": approved_event_id,
                "expiry": (datetime.now(timezone.utc) + timedelta(hours=6)).isoformat(),
            },
        )
        self.assertEqual(code, 404, pre_conf)

        # 3) Fold correction into chain; holds moves to awaiting_confession.
        self._beat(with_tsa=True)
        [(corr_event_id,)] = self._q(
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'correction.issued' "
            "ORDER BY seq DESC LIMIT 1",
            T1,
            card_id,
        )
        code, holds_folded = self.api.get(f"/api/console/cards/{card_id}/holds")
        self.assertEqual(code, 200, holds_folded)
        self.assertEqual(
            [(h["reason"], h["people"], h["correction_event_id"]) for h in holds_folded["correction_holds"]],
            [("awaiting_confession", 2, corr_event_id)],
            holds_folded,
        )

        # 4) Authorize confession send via POST /cards/{id}/confessions.
        expiry = (datetime.now(timezone.utc) + timedelta(hours=12)).isoformat()
        code, conf = self.api.post(
            f"/api/console/cards/{card_id}/confessions",
            {"correction_event_id": corr_event_id, "expiry": expiry},
        )
        self.assertEqual(code, 200, conf)
        conf_id = conf["notice_id"]
        self.assertEqual(conf["state"], "approved")
        self.assertEqual(conf["approved_by"], APPROVER_SEAT)
        self.assertEqual(conf["authorized_by"], APPROVER_SEAT)

        # 5) Safety guards: second confession refuses 409; discharging the
        #    harm-correction audience slot refuses 409.
        code, dup_conf = self.api.post(
            f"/api/console/cards/{card_id}/confessions",
            {"correction_event_id": corr_event_id, "expiry": expiry},
        )
        self.assertEqual(code, 409, dup_conf)
        self.assertIn("ALREADY been confessed", str(dup_conf))
        [(conf_slot,)] = self._q(
            "SELECT audience_idx FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
            T1,
            conf_id,
        )
        code, dis_ref = self.api.post(
            f"/api/console/cards/{card_id}/audiences/{conf_slot}/discharge",
            {"reason": "Attempting unlawful discharge of harm correction slot."},
        )
        self.assertEqual(code, 409, dis_ref)

        # 6) GET /notices exposes confession metadata & signed_artifact words.
        code, notices_data = self.api.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(code, 200, notices_data)
        conf_notice = next(n for n in notices_data["notices"] if n["notice_id"] == conf_id)
        self.assertTrue(conf_notice["harm_correction"])
        self.assertEqual(conf_notice["confession"]["correction_event_id"], corr_event_id)
        self.assertEqual(conf_notice["words"]["source"], "signed_artifact")
        self.assertTrue(conf_notice["words"]["body"], conf_notice["words"])

        # 7) Dispatch confession: Okafor reaches via SMS, Nadia is STOP-suppressed
        #    + email refused -> restore_reach task opens for Nadia.
        sms_wire = _FakeSmsWire()
        email_wire = _FakeEmailWire(refuse=[EMAILS[NADIA]])
        self._beat(sms=sms_wire, email=email_wire, with_tsa=True)
        proj = self._q(
            "SELECT receipt_ref, state FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s AND channel = 'sms'",
            T1,
            conf_id,
            OKAFOR,
        )
        if proj and proj[0][1] == "dispatched" and proj[0][0]:
            record_dlr(
                self.conn,
                tenant_id=T1,
                provider_ref=proj[0][0],
                status="delivered",
                channel="sms",
            )
        self._beat(sms=sms_wire, email=email_wire, with_tsa=True)

        reach = confession_reach(self.conn, tenant_id=T1, notice_id=conf_id)
        self.assertEqual(reach["harmed"][OKAFOR]["outcome"], "reached", reach)
        self.assertNotEqual(reach["harmed"][NADIA]["outcome"], "reached", reach)

        tf_before = confession_told_first(self.conn, tenant_id=T1, notice_id=conf_id)
        self.assertEqual(tf_before, {"told_first": False, "holding": {"last_inch_open": 1}})

        # Resolve the confession notice: HR-2 correction_holds MUST persist!
        code, res_conf = self.api.post(
            f"/api/console/notices/{conf_id}/resolve",
            {"reason": "Confession notice ended; verifying harmed reach hold persists."},
        )
        self.assertEqual(code, 200, res_conf)
        self._beat(with_tsa=True)
        code, holds_after = self.api.get(f"/api/console/cards/{card_id}/holds")
        self.assertEqual(code, 200, holds_after)
        self.assertEqual(
            [(h["reason"], h["people"]) for h in holds_after["correction_holds"]],
            [("last_inch_open", 1)],
            holds_after,
        )

        # 8) Live Chrome 159 verification: CaseRoom, Holds, and Escalations
        #    surface the harm correction, honest delivery ladder, last_inch_open
        #    hold, and Nadia's unreached harm-correction last-inch task.
        self._open_card_signed_in(card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('.caseroom .confession'))",
            desc="CaseRoom confession linkage",
        )
        caseroom_text = self.page.eval("document.querySelector('.caseroom')?.innerText || ''")
        self.assertIn("harm correction", caseroom_text.lower())
        self.assertIn(corr_event_id, caseroom_text)
        self.assertIn("never a read", caseroom_text.lower())
        self.assertNotIn("confirmed_read", caseroom_text.lower())

        holds_text = self.page.eval(
            "document.querySelector('section.holds[aria-label=\"What holds this card open\"]')?.innerText || ''"
        )
        self.assertIn("correction · blocks closure", holds_text.lower())
        self.assertIn("last_inch_open", holds_text)
        self.assertIn("1 harmed", holds_text)

        esc_text = self.page.eval("document.querySelector('section.escalations')?.innerText || ''")
        self.assertIn(NADIA, esc_text)
        self.assertIn("a harm correction: this person is owed an apology", esc_text)

        # Close Nadia's harm-correction last-inch task via real keyboard input.
        [(task_id,)] = self._q(
            "SELECT task_id::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s AND resolved_at IS NULL",
            T1,
            conf_id,
            NADIA,
        )
        self.page.clear_and_type(
            f"#walk-{task_id}",
            "Spoke directly with Nadia in person and gave corrected exit guidance.",
        )
        # Focus this exact task's close button (multiple unreached rows may exist).
        ok_focus = self.page.eval(
            f"""(() => {{
                const btn = document.querySelector('#close-{task_id}');
                if (!btn || btn.disabled) return false;
                btn.scrollIntoView({{ block: 'center' }});
                btn.focus();
                return document.activeElement === btn;
            }})()"""
        )
        self.assertTrue(ok_focus, f"Could not focus #close-{task_id}")
        self.page.press_enter()
        self.page.wait_for(
            f"Boolean(document.querySelector('#close-{task_id}-confirm'))",
            desc=f"confirm step for #close-{task_id}",
        )
        for _ in range(4):
            ae = self.page.active_element()
            if ae.get("id") == f"close-{task_id}-confirm":
                break
            self.page.press_tab()
        self.assertEqual(self.page.active_element().get("id"), f"close-{task_id}-confirm")
        self.page.press_enter()
        self.page.wait_for(
            f"!document.querySelector('#walk-{task_id}')",
            desc="Nadia harm-correction task closed in Escalations",
        )
        tf_after = confession_told_first(self.conn, tenant_id=T1, notice_id=conf_id)
        self.assertEqual(tf_after, {"told_first": True, "holding": {}})
        code, holds_clear = self.api.get(f"/api/console/cards/{card_id}/holds")
        self.assertEqual(code, 200, holds_clear)
        self.assertEqual(holds_clear["correction_holds"], [], holds_clear)

        # 9) Reopen-for-correction API control on a closed card.
        closed_card = self._submit_web_report("O09 reopen control: off-campus street lamp out.")
        self._beat(mind=_make_mind("utility.lighting", HALL, "Off-campus lamp"), with_tsa=True)
        # Create a fresh received card and close it early as not-campus, then reopen.
        nc_card = self._submit_web_report("O09 reopen control: city sidewalk meter broken.")
        code, nc_res = self.api.post(
            f"/api/console/cards/{nc_card}/not-campus",
            {"reason": "City sidewalk outside campus boundary."},
        )
        self.assertEqual(code, 200, nc_res)
        self.assertEqual(self._card_tuple(nc_card)[0], "closed_not_campus")
        code, reopen_res = self.api.post(
            f"/api/console/cards/{nc_card}/reopen",
            {"reason": "Post-closure review found campus ramp was affected."},
        )
        self.assertEqual(code, 200, reopen_res)
        self.assertEqual(reopen_res["base"], "reopened_for_correction")
        self.assertEqual(reopen_res["prior_terminal"], "closed_not_campus")
        self.assertTrue(closed_card)

    def test_o10_control_statespec_protects_open_obligations_and_emergency_holds_on_merge(self):
        """O10 control: statespec/store refuses merge whenever audience
        obligations, live notices, emergency holds, or open stale escalations
        stand; a clean pre-resolved card merges to base='merged' with sealed
        card.merged visible in Chrome Ledger and reopen refused."""
        # 1) Predecessor card with active notice + unserved audience obligation.
        active_info = self._walk_active_dispatched_card(
            text="O10 control: predecessor card with live notice and open obligation.",
            with_tsa=False,
        )
        pred_active = active_info["card_id"]
        with self.assertRaises(ActionRefused):
            commit_action(
                self.conn,
                T1,
                pred_active,
                "merge",
                lambda _before: {"_actor": {"type": "human", "ref": APPROVER_SEAT}},
            )
        self.assertEqual(self._card_tuple(pred_active)[0], "active")

        # 2) Emergency card with active overlay='engaged' refuses merge.
        code, em_body = self.api.post(
            "/api/reports",
            {
                "reporter_ref": REPORTER_EMAIL,
                "content_text": "O10 control: fire alarm and smoke in Closure Hall now!",
            },
        )
        self.assertEqual(code, 200, em_body)
        pred_emergency = em_body["card_id"]
        self.assertEqual(self._card_tuple(pred_emergency)[3], "engaged")
        with self.assertRaises(ActionRefused):
            commit_action(
                self.conn,
                T1,
                pred_emergency,
                "merge",
                lambda _before: {"_actor": {"type": "human", "ref": APPROVER_SEAT}},
            )
        self.assertEqual(self._card_tuple(pred_emergency)[0], "received")
        self.assertEqual(self._card_tuple(pred_emergency)[3], "engaged")

        # 3) Clean pre-resolved predecessor (zero obligations, overlay=none,
        #    no open tasks) merges cleanly and seals card.merged.
        clean_pred = self._submit_web_report("O10 control: duplicate report ready to merge.")
        survivor = self._submit_web_report("O10 control: survivor card for duplicate report.")
        after = commit_action(
            self.conn,
            T1,
            clean_pred,
            "merge",
            lambda _before: {
                "survivor_card_id": survivor,
                "reason": "Duplicate intake consolidated into survivor.",
                "_actor": {"type": "human", "ref": APPROVER_SEAT},
            },
        )
        self.assertEqual(after.base.value, "merged")
        self._beat(with_tsa=True)

        # Reopen refuses a merged card (per §5.9: reopen through survivor).
        with self.assertRaises(ValueError) as ctx:
            reopen_for_correction(
                self.conn,
                tenant_id=T1,
                card_id=clean_pred,
                actor_ref=APPROVER_SEAT,
                reason="Checking merged reopen refusal.",
            )
        self.assertIn("survivor", str(ctx.exception))
        self.api.sign_in(APPROVER_SEAT)
        code, r_body = self.api.post(
            f"/api/console/cards/{clean_pred}/reopen",
            {"reason": "Checking HTTP 409 reopen refusal on merged card."},
        )
        self.assertEqual(code, 409, r_body)

        # Chrome Ledger displays the sealed card.merged entry cleanly.
        self._open_card_signed_in(clean_pred)
        ledger_text = self.page.eval("document.querySelector('section.ledgrid')?.innerText || ''")
        self.assertIn("card.merged", ledger_text)
        self.assertIn("chain verified", ledger_text.lower())

    def test_o12_control_attestation_resolve_discharge_refusals_terminal_and_export_verify(self):
        """O12 control: discharge refusal while notice live, attestation weakening
        refusal without override, keyboard attestation with live AXTree status +
        focus recovery, terminal refusal while protect incomplete, keyboard
        notice resolution & audience discharge, proof sealing -> resolved,
        GET /export + standalone verify_export GREEN, and 320px reflow check."""
        info = self._walk_active_dispatched_card(
            text="O12 control: electrical distribution tripped in Closure Hall.",
            leaf="utility.electric_power",
            entity_ref=HALL,
            resolve_notice=False,
            mark_work_done=True,
            with_tsa=True,
        )
        card_a = info["card_id"]
        notice_a = info["notice_id"]
        self.assertEqual(self._card_tuple(card_a)[:3], ("active", "work_done", "guiding"))

        self.api.sign_in(APPROVER_SEAT)
        # 1) Discharge refuses 409 while notice_a is still in flight.
        code, dis_ref = self.api.post(
            f"/api/console/cards/{card_a}/audiences/0/discharge",
            {"reason": "Trying to discharge while notice is live."},
        )
        self.assertEqual(code, 409, dis_ref)

        # 2) Attesting affected_sample leaf without override_reason refuses 409.
        code, att_ref = self.api.post(
            f"/api/console/cards/{card_a}/attest-verification",
            {
                "reason_code": "affected_people_unreachable",
                "evidence": "Breaker voltage verified normal on panel 2.",
            },
        )
        self.assertEqual(code, 409, att_ref)

        # 3) Late-disposition and holds APIs report accurate open obligations.
        code, holds_open = self.api.get(f"/api/console/cards/{card_a}/holds")
        self.assertEqual(code, 200, holds_open)
        self.assertEqual(len(holds_open["unserved"]), 1, holds_open)
        self.assertEqual(holds_open["in_flight"][0]["notice_id"], notice_a, holds_open)
        code, late_disp = self.api.get(f"/api/console/cards/{card_a}/late-disposition")
        self.assertEqual(code, 200, late_disp)
        self.assertEqual(late_disp["base"], "active")
        self.assertTrue(late_disp["applicable"])
        self.assertEqual(len(late_disp["audiences"]), 1)

        # 4) Complete verification attestation via pure keyboard in Chrome 159.
        self._open_card_signed_in(card_a)
        # Holds accurately withholds discharge button while notice is live.
        holds_text_live = self.page.eval(
            "document.querySelector('section.holds[aria-label=\"What holds this card open\"]')?.innerText || ''"
        )
        self.assertIn("a notice is standing to these people", holds_text_live.lower())
        self.assertNotIn("Hold to discharge the obligation", holds_text_live)

        # Attest verification in CardWorkActions via keyboard.
        self.page.select_option(
            'section[aria-label="Card work actions"] select[id$="-cwa-attest-code"]',
            "affected_people_unreachable",
        )
        self.page.clear_and_type(
            'section[aria-label="Card work actions"] input[id$="-cwa-attest-evidence"]',
            "Panel 2 load tested at 120V with facilities lead witnessing.",
        )
        self.page.clear_and_type(
            'section[aria-label="Card work actions"] input[id$="-cwa-attest-override"]',
            "Affected residents out of building during overnight restoration.",
        )
        self._keyboard_confirm_button_by_text(
            "Hold to attest verification",
            "Confirm: attest verification",
        )
        self.page.wait_for(
            f"""(() => {{
                const s = document.querySelector('section[aria-label="Card work actions"] p[role="status"]');
                return Boolean(s && (s.innerText || '').includes('Verification attested for card {card_a}'));
            }})()""",
            desc="CardWorkActions live attestation confirmation",
        )
        ae = self.page.active_element()
        self.assertEqual(ae.get("role"), "status", f"Expected focus on status node: {ae}")
        self.assertIn(f"Verification attested for card {card_a}.", ae.get("text", ""))
        ax_statuses = self.page.ax_status_texts()
        self.assertTrue(
            any(f"Verification attested for card {card_a}." in t for t in ax_statuses),
            f"Missing attestation status in AXTree: {ax_statuses}",
        )
        self.assertEqual(self._card_tuple(card_a)[:3], ("active", "verified_resolved", "guiding"))

        # 5) Terminal refusal while protect='guiding' and notice_active stands:
        #    worker.beat MUST NOT move card_a to resolved_pending_proof or resolved!
        self._beat(with_tsa=True)
        self.assertEqual(self._card_tuple(card_a)[:3], ("active", "verified_resolved", "guiding"))

        # 6) Resolve the active notice via keyboard in Chrome Holds.tsx.
        self.page.clear_and_type(
            f"#hold-notice-{notice_a}",
            "Electrical power restored across Closure Hall; notice ended.",
        )
        self._keyboard_confirm_button_by_text(
            "Hold to resolve the notice",
            "Confirm: resolve the notice",
        )
        self.page.wait_for(
            """(() => {
                const h = document.querySelector('section.holds[aria-label="What holds this card open"]');
                return Boolean(h && (h.innerText || '').includes('Nothing holds this card open'));
            })()""",
            desc="Holds clear after resolving notice",
        )
        self.assertEqual(self._card_tuple(card_a)[:3], ("active", "verified_resolved", "protect_complete"))
        [(aud_status,)] = self._q(
            "SELECT status FROM spine.audiences WHERE tenant_id = %s AND card_id = %s AND audience_idx = 0",
            T1,
            card_a,
        )
        self.assertEqual(aud_status, "served")

        # 7) Proof sealing + terminalization to base='resolved'.
        self._beat(with_tsa=True)
        self._beat(with_tsa=True)
        self.assertEqual(self._card_tuple(card_a)[0], "resolved")
        fin_rows = self._q(
            "SELECT event_id::text FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'card.proof_finalized'",
            T1,
            card_a,
        )
        self.assertTrue(fin_rows, "card.proof_finalized not sealed")

        # 8) Obtain sealed export via HTTP GET /api/console/cards/{id}/export,
        #    write to file, and verify OFFLINE with standalone verify_export().
        code, bundle = self.api.get(f"/api/console/cards/{card_a}/export")
        self.assertEqual(code, 200, f"export GET failed: {code}")
        with tempfile.TemporaryDirectory(prefix="libration-o12-export-") as exp_dir:
            exp_path = os.path.join(exp_dir, f"libration-proof-{card_a}.json")
            write_export(exp_path, bundle)
            loaded = read_export(exp_path)
            verdict = verify_export(loaded, trusted_ca_pem=self.trusted_ca)
        self.assertTrue(verdict.ok, f"standalone verify_export failed: {verdict}")
        self.assertIsNone(verdict.failed_layer, verdict)

        # Confirm access.export_generated staged for the export read.
        exp_audit = self._q(
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'access.export_generated'",
            T1,
            card_a,
        )[0][0]
        self.assertGreaterEqual(exp_audit, 1)

        # Reload card_a in Chrome 159 and verify Ledger export anchor + ChainHead.
        self.page.navigate(f"{self.base_url}/console?card={card_a}")
        self.page.wait_for(
            "Boolean(document.querySelector('a.sealbtn[download]'))",
            desc="Ledger Export sealed proof anchor",
        )
        export_link = self.page.eval(
            """(() => {
                const a = document.querySelector('a.sealbtn[download]');
                return a ? { href: a.getAttribute('href'), download: a.getAttribute('download'), text: a.innerText } : null;
            })()"""
        )
        self.assertEqual(export_link["href"], f"/api/console/cards/{card_a}/export")
        self.assertEqual(export_link["download"], f"libration-proof-{card_a}.json")
        self.assertIn("Export sealed proof", export_link["text"])

        # 9) Card B: unserved audience discharge branch (rejected draft leaves
        #    audience 0 unserved -> terminalization refuses -> keyboard discharge
        #    in Chrome -> protect_complete -> resolved).
        card_b = self._submit_web_report("O12 control B: BMS sensor drift in Closure Hall.")
        self._beat(
            mind=_make_mind("utility.building_controls", HALL, "BMS sensor drift"),
            with_tsa=True,
        )
        code, nb_data = self.api.get(f"/api/console/cards/{card_b}/notices")
        self.assertEqual(code, 200, nb_data)
        draft_b = nb_data["notices"][0]["notice_id"]
        code, rej = self.api.post(
            f"/api/console/notices/{draft_b}/reject",
            {"reason": "Draft rejected; sensor recalibrated without resident disruption."},
        )
        self.assertEqual(code, 200, rej)
        # Assign, acknowledge, close work order, and attest (operator_attestation leaf).
        code, asg_b = self.api.post(
            f"/api/console/cards/{card_b}/assign",
            {"assignee_ref": APPROVER_SEAT, "ack_minutes": 30},
        )
        self.assertEqual(code, 200, asg_b)
        code, ack_b = self.api.post(
            f"/api/console/assignments/{asg_b['assignment_id']}/acknowledge",
            {},
        )
        self.assertEqual(code, 200, ack_b)
        [(wo_b,)] = self._q(
            "SELECT wo_id::text FROM spine.work_orders "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at DESC LIMIT 1",
            T1,
            card_b,
        )
        code, wo_close_b = self.api.post(
            f"/api/console/work-orders/{wo_b}/close",
            {"cause": "done", "note": "Sensor recalibrated."},
        )
        self.assertEqual(code, 200, wo_close_b)
        code, att_b = self.api.post(
            f"/api/console/cards/{card_b}/attest-verification",
            {
                "reason_code": "effect_requires_instrumented_or_regulated_test",
                "evidence": "Calibrated sensor matched reference probe within 0.1C.",
            },
        )
        self.assertEqual(code, 200, att_b)
        self._beat(with_tsa=True)
        # Terminalization MUST refuse while audience 0 remains unserved.
        self.assertEqual(self._card_tuple(card_b)[0], "active")

        self.page.navigate(f"{self.base_url}/console?card={card_b}")
        self.page.wait_for(
            f"Boolean(document.querySelector('#hold-aud-{card_b}-0'))",
            desc="Holds discharge input for unserved audience 0",
        )
        self.page.clear_and_type(
            f"#hold-aud-{card_b}-0",
            "No resident disruption occurred; sensor recalibrated offline.",
        )
        self._keyboard_confirm_button_by_text(
            "Hold to discharge the obligation",
            "Confirm: discharge the obligation",
        )
        self.page.wait_for(
            """(() => {
                const h = document.querySelector('section.holds[aria-label="What holds this card open"]');
                return Boolean(h && (h.innerText || '').includes('Nothing holds this card open'));
            })()""",
            desc="Holds clear after audience discharge",
        )
        [(aud_b_status,)] = self._q(
            "SELECT status FROM spine.audiences WHERE tenant_id = %s AND card_id = %s AND audience_idx = 0",
            T1,
            card_b,
        )
        self.assertEqual(aud_b_status, "discharged")
        self.assertEqual(self._card_tuple(card_b)[2], "protect_complete")
        self._beat(with_tsa=True)
        self._beat(with_tsa=True)
        self.assertEqual(self._card_tuple(card_b)[0], "resolved")

    def test_o12_control_reporter_ride_back_gate_keyboard_approval_no_reopen_and_yes_closure(self):
        """O12 control: SMS-reported reporter_ride_back leaf refuses operator
        attestation while reporter can be asked; keyboard ride-back approval in
        Chrome announces in AXTree; worker dispatches ask; Holds displays
        ride_back hold; reporter NO reopens work_done -> in_progress; second
        fix + second ask + reporter YES seals verification.confirmed -> resolved."""
        info = self._walk_active_dispatched_card(
            text="O12 ride-back control: West Entry power door latch stuck.",
            leaf="access.entrance",
            entity_ref=ENTRY,
            sms_via=ENDPOINTS[OKAFOR],
            resolve_notice=True,
            mark_work_done=True,
            with_tsa=True,
        )
        card_id = info["card_id"]
        self.assertEqual(self._card_tuple(card_id)[:3], ("active", "work_done", "protect_complete"))

        # Answer any stale clocks before verification.
        self.api.sign_in(APPROVER_SEAT)
        code, stale = self.api.get("/api/console/stale")
        self.assertEqual(code, 200, stale)
        for task in stale.get("tasks", []):
            if task["card_id"] == card_id:
                c2, _ = self.api.post(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    {"reason": "Assigned and completed promptly."},
                )
                self.assertEqual(c2, 200)

        # 1) Attestation MUST refuse 409 while reporter can be asked.
        code, att_ref = self.api.post(
            f"/api/console/cards/{card_id}/attest-verification",
            {
                "reason_code": "affected_people_unreachable",
                "evidence": "Door cycled three times by technician.",
                "override_reason": "Attempting bypass while reporter is reachable.",
            },
        )
        self.assertEqual(code, 409, att_ref)

        # 2) Approve reporter ride-back via keyboard in Chrome CardWorkActions.
        self._open_card_signed_in(card_id)
        self.page.clear_and_type(
            'section[aria-label="Card work actions"] input[id$="-cwa-ride-back-reason"]',
            "West Entry latch repaired; asking reporter to confirm door opens.",
        )
        self._keyboard_confirm_button_by_text(
            "Hold to approve ride-back",
            "Confirm: approve ride-back",
        )
        self.page.wait_for(
            f"""(() => {{
                const s = document.querySelector('section[aria-label="Card work actions"] p[role="status"]');
                return Boolean(s && (s.innerText || '').includes('Reporter ride-back ask approved for card {card_id}'));
            }})()""",
            desc="CardWorkActions live ride-back approval status",
        )
        ax_statuses = self.page.ax_status_texts()
        self.assertTrue(
            any(f"Reporter ride-back ask approved for card {card_id}." in t for t in ax_statuses),
            f"Missing ride-back status in AXTree: {ax_statuses}",
        )

        # 3) Dispatch ride-back ask via worker.beat and verify Holds renders it.
        sms_wire = _FakeSmsWire()
        self._beat(sms=sms_wire, with_tsa=True)
        code, holds_rb = self.api.get(f"/api/console/cards/{card_id}/holds")
        self.assertEqual(code, 200, holds_rb)
        self.assertEqual(len(holds_rb["ride_back"]), 1, holds_rb)
        self.assertEqual(holds_rb["ride_back"][0]["state"], "sent", holds_rb)

        self.page.navigate(f"{self.base_url}/console?card={card_id}")
        self.page.wait_for(
            """(() => {
                const h = document.querySelector('section.holds[aria-label="What holds this card open"]');
                return Boolean(h && (h.innerText || '').toLowerCase().includes('ride-back ask · blocks attestation'));
            })()""",
            desc="Holds ride-back ask row",
        )

        # Attestation STILL refuses 409 while ride-back ask is open.
        code, att_ref2 = self.api.post(
            f"/api/console/cards/{card_id}/attest-verification",
            {
                "reason_code": "affected_people_unreachable",
                "evidence": "Door checked again.",
                "override_reason": "Attempting bypass during open ride-back ask.",
            },
        )
        self.assertEqual(code, 409, att_ref2)

        # 4) Reporter answers NO -> verification.negative seals, card reopens to in_progress.
        [(tok1,)] = self._q(
            "SELECT page_token FROM spine.ride_back_asks "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at DESC LIMIT 1",
            T1,
            card_id,
        )
        code, no_html = self.api.post(f"/n/{tok1}/no")
        self.assertEqual(code, 200, no_html)
        self.assertEqual(self._card_tuple(card_id)[:2], ("active", "in_progress"))

        # 5) Second repair -> work_done -> second ride-back ask -> reporter YES -> resolved!
        commit_action(self.conn, T1, card_id, "resolve_work_done", None)
        self.assertEqual(self._card_tuple(card_id)[:2], ("active", "work_done"))
        code, rb2 = self.api.post(
            f"/api/console/cards/{card_id}/ride-back",
            {"reason": "Replaced striker plate; asking reporter to re-verify."},
        )
        self.assertEqual(code, 200, rb2)
        self._beat(sms=_FakeSmsWire(), with_tsa=True)
        [(tok2,)] = self._q(
            "SELECT page_token FROM spine.ride_back_asks "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at DESC LIMIT 1",
            T1,
            card_id,
        )
        code, yes_html = self.api.post(f"/n/{tok2}/yes")
        self.assertEqual(code, 200, yes_html)
        self.assertEqual(self._card_tuple(card_id)[:2], ("active", "verified_resolved"))

        self._beat(with_tsa=True)
        self._beat(with_tsa=True)
        self.assertEqual(self._card_tuple(card_id)[0], "resolved")
        code, bundle = self.api.get(f"/api/console/cards/{card_id}/export")
        self.assertEqual(code, 200)
        verdict = verify_export(parse_export_bytes(json.dumps(bundle)), trusted_ca_pem=self.trusted_ca)
        self.assertTrue(verdict.ok, verdict)


class OperatorClosureO09O10O12FailingWitnessesTest(_ClosureStackMixin, unittest.TestCase):
    """Failing witnesses pinning every verified Product Gap (PG) and Functional
    Failure (FF) observed live across O09, O10, and O12 on commit eacd3624."""

    @classmethod
    def setUpClass(cls):
        cls._boot_live_stack()

    @classmethod
    def tearDownClass(cls):
        cls._shutdown_live_stack()
        db_util.stop_db()

    def test_o09_pg1_first_missing_ui_step_no_harm_correction_confession_or_reopen_controls_in_console(self):
        """O09-PG1 [PG]: /console exposes zero UI controls to identify harmed
        recipients, issue a harm correction (POST /corrections), authorize a
        confession with expiry (POST /confessions), or reopen a closed card
        for correction (POST /reopen); even a live awaiting_confession hold in
        Holds renders read-only with zero action buttons."""
        info = self._walk_active_dispatched_card(
            text="O09-PG1: Closure Hall backup lighting notice.",
            with_tsa=True,
        )
        card_id = info["card_id"]
        self.api.sign_in(APPROVER_SEAT)
        code, _ = self.api.post(
            f"/api/console/cards/{card_id}/corrections",
            {
                "reason": "Wrong hallway listed in first notice.",
                "corrects_event_id": info["approved_event_id"],
                "corrects_notice_id": info["notice_id"],
                "harmed_recipients": [OKAFOR, NADIA],
            },
        )
        self.assertEqual(code, 200)
        self._beat(with_tsa=True)

        self._open_card_signed_in(card_id)
        self.page.wait_for(
            """(() => {
                const h = document.querySelector('section.holds[aria-label="What holds this card open"]');
                return Boolean(h && (h.innerText || '').includes('awaiting_confession'));
            })()""",
            desc="awaiting_confession hold visible",
        )

        ui_audit = self.page.eval(
            """(() => {
                const buttons = Array.from(document.querySelectorAll('button'))
                    .map(b => (b.innerText || '').trim().replace(/\\s+/g, ' '));
                const corrButtons = buttons.filter(t => /correct|confess|apolog|harmed|reopen/i.test(t));
                const corrHoldCard = Array.from(document.querySelectorAll('section.holds .esccard'))
                    .find(c => (c.innerText || '').includes('awaiting_confession'));
                const corrHoldButtons = corrHoldCard
                    ? Array.from(corrHoldCard.querySelectorAll('button, input, select')).length
                    : -1;
                const corrHoldText = corrHoldCard ? corrHoldCard.innerText.trim() : '';
                return { corrButtons, corrHoldButtons, corrHoldText };
            })()"""
        )

        # Static verification of console source wiring for the three O09 write routes.
        console_dir = REPO / "web" / "src" / "console"
        src_text = "\n".join(
            p.read_text(encoding="utf-8")
            for p in sorted(console_dir.glob("*.ts*"))
            if ".test." not in p.name
        )
        wired_routes = {
            "corrections": "/corrections" in src_text,
            "confessions": "/confessions" in src_text,
            "reopen": "/reopen" in src_text,
        }

        self.assertTrue(
            all(wired_routes.values()) and len(ui_audit["corrButtons"]) >= 2 and ui_audit["corrHoldButtons"] > 0,
            "O09-PG1 [PG] First missing UI step in O09: /console provides zero "
            "operator controls to identify harmed recipients, stage a harm "
            "correction (POST /cards/{id}/corrections), authorize a confession "
            "(POST /cards/{id}/confessions), or reopen a closed card for "
            f"correction (POST /cards/{{id}}/reopen). wired_routes={wired_routes}, "
            f"matching_chrome_buttons={ui_audit['corrButtons']!r}, "
            f"awaiting_confession_card_interactive_controls={ui_audit['corrHoldButtons']}, "
            f"rendered_hold_card={ui_audit['corrHoldText']!r}",
        )

    def test_o09_ff1_caseroom_drops_signed_corrected_content_on_harm_correction_notice(self):
        """O09-FF1 [FF]: GET /api/console/cards/{id}/notices serves the signed
        confession text in words.body (source='signed_artifact'), yet CaseRoom.tsx
        traps .draftwell inside SignPanel (which canOfferSign suppresses for all
        harm_correction and approved/active/resolved notices), hiding 100% of
        both the original harmed guidance and the corrected content in Chrome."""
        info = self._walk_active_dispatched_card(
            text="O09-FF1: Closure Hall main power restoration guidance.",
            with_tsa=True,
        )
        card_id = info["card_id"]
        conf_info = self._stage_and_authorize_confession(
            card_id=card_id,
            corrects_event_id=info["approved_event_id"],
            corrects_notice_id=info["notice_id"],
            harmed=[OKAFOR, NADIA],
            dispatch_confession=True,
            resolve_confession=False,
            with_tsa=True,
        )
        conf_id = conf_info["confession_notice_id"]

        # Confirm backend API actually serves signed words for BOTH notices.
        self.api.sign_in(APPROVER_SEAT)
        code, api_notices = self.api.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(code, 200, api_notices)
        orig_api = next(n for n in api_notices["notices"] if n["notice_id"] == info["notice_id"])
        conf_api = next(n for n in api_notices["notices"] if n["notice_id"] == conf_id)
        self.assertEqual(orig_api["words"]["source"], "signed_artifact")
        self.assertEqual(conf_api["words"]["source"], "signed_artifact")
        orig_body = orig_api["words"]["body"]
        conf_body = conf_api["words"]["body"]
        self.assertTrue(orig_body and conf_body, (orig_api["words"], conf_api["words"]))

        # Inspect rendered CaseRoom in live Chrome 159.
        self._open_card_signed_in(card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('.caseroom .confession'))",
            desc="CaseRoom with confession notice",
        )
        dom_probe = self.page.eval(
            f"""(() => {{
                const room = document.querySelector('.caseroom');
                const text = room ? room.innerText : '';
                const wells = room ? room.querySelectorAll('.draftwell').length : 0;
                const origSnippet = {json.dumps(orig_body[:60])};
                const confSnippet = {json.dumps(conf_body[:60])};
                return {{
                    wells,
                    hasOrigBody: text.includes(origSnippet),
                    hasConfBody: text.includes(confSnippet),
                    caseroomText: text.slice(0, 1200),
                }};
            }})()"""
        )

        self.assertTrue(
            dom_probe["wells"] >= 2 and dom_probe["hasOrigBody"] and dom_probe["hasConfBody"],
            "O09-FF1 [FF] CaseRoom.tsx drops signed notice words on approved and "
            "harm_correction notices because .draftwell is only rendered inside "
            "SignPanel (suppressed by canOfferSign for harm_correction and all "
            f"non-draft states). API returned signed_artifact words for original "
            f"({len(orig_body)} chars, head={orig_body[:60]!r}) and confession "
            f"({len(conf_body)} chars, head={conf_body[:60]!r}), yet live Chrome "
            f"rendered draftwells={dom_probe['wells']}, "
            f"hasOrigBody={dom_probe['hasOrigBody']}, "
            f"hasConfBody={dom_probe['hasConfBody']}. "
            f"rendered_caseroom={dom_probe['caseroomText']!r}",
        )

    def test_o09_pg2_outward_explanation_guard_unbuilt_and_told_first_progress_absent(self):
        """O09-PG2 [PG]: While harmed person Nadia is still unreached
        (confession_told_first=False, holding={'last_inch_open': 1}), no outward
        explanation surface/guard exists in OpenAPI (D-031 unbuilt), GET /notices
        omits all harmed-person-first / told_first progress fields, and CaseRoom
        renders no outward-explanation guard status while claiming 'The correction
        reaches the same audience' even for a 2-of-4 harmed subset."""
        info = self._walk_active_dispatched_card(
            text="O09-PG2: Closure Hall power restoration notice.",
            with_tsa=True,
        )
        card_id = info["card_id"]
        conf_info = self._stage_and_authorize_confession(
            card_id=card_id,
            corrects_event_id=info["approved_event_id"],
            corrects_notice_id=info["notice_id"],
            harmed=[OKAFOR, NADIA],
            dispatch_confession=True,
            resolve_confession=True,
            with_tsa=True,
        )
        conf_id = conf_info["confession_notice_id"]

        tf = confession_told_first(self.conn, tenant_id=T1, notice_id=conf_id)
        self.assertEqual(tf, {"told_first": False, "holding": {"last_inch_open": 1}})

        self.api.sign_in(APPROVER_SEAT)
        code, openapi = self.api.get("/openapi.json")
        self.assertEqual(code, 200)
        outward_paths = [
            p for p in openapi.get("paths", {})
            if re.search(r"outward|explain|explanation|statement|public", p, re.I)
        ]

        code, notices_data = self.api.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(code, 200, notices_data)
        orig_n = next(n for n in notices_data["notices"] if n["notice_id"] == info["notice_id"])
        conf_n = next(n for n in notices_data["notices"] if n["notice_id"] == conf_id)
        conf_keys = sorted(conf_n.keys())
        told_first_api_keys = [
            k for k in conf_keys
            if any(tok in k.lower() for tok in ("told", "outward", "explain", "harmed", "progress", "guard"))
        ]

        self._open_card_signed_in(card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('.caseroom .confession'))",
            desc="CaseRoom confession block",
        )
        confession_line = self.page.eval(
            "document.querySelector('.caseroom .confession')?.innerText || ''"
        )
        caseroom_text = self.page.eval("document.querySelector('.caseroom')?.innerText || ''")
        has_guard_copy = bool(
            re.search(r"outward|explanation|told first|harmed.*first|blocked until", caseroom_text, re.I)
        )

        self.assertTrue(
            len(outward_paths) > 0 and len(told_first_api_keys) > 0 and has_guard_copy,
            "O09-PG2 [PG] Outward-explanation guard & harmed-person-first "
            "progress absent from API and CaseRoom while confession_told_first="
            f"{tf!r} (original_audience={orig_n['recipient_count']}, "
            f"harmed_subset={conf_n['recipient_count']}). "
            f"outward_openapi_paths={outward_paths!r}, "
            f"confession_notice_keys={conf_keys!r}, "
            f"told_first_api_keys={told_first_api_keys!r}, "
            f"caseroom_has_guard_copy={has_guard_copy}, "
            f"rendered_confession_line={confession_line!r}",
        )

    def test_o09_ff2_escalations_resolve_harm_correction_drops_focus_and_leaves_holds_stale(self):
        """O09-FF2 [FF]: Closing Nadia's harm-correction last-inch task via
        keyboard in Escalations.tsx drops Chrome focus to BODY, emits zero live
        AXTree confirmation announcement, and leaves Holds.tsx right below it
        rendering stale 'last_inch_open · 1 harmed' until a full page reload."""
        info = self._walk_active_dispatched_card(
            text="O09-FF2: Closure Hall guidance needing harm correction.",
            with_tsa=True,
        )
        card_id = info["card_id"]
        conf_info = self._stage_and_authorize_confession(
            card_id=card_id,
            corrects_event_id=info["approved_event_id"],
            corrects_notice_id=info["notice_id"],
            harmed=[OKAFOR, NADIA],
            dispatch_confession=True,
            resolve_confession=True,
            with_tsa=True,
        )
        conf_id = conf_info["confession_notice_id"]
        [(task_id,)] = self._q(
            "SELECT task_id::text FROM spine.restore_reach_tasks "
            "WHERE tenant_id = %s AND notice_id = %s AND member_ref = %s AND resolved_at IS NULL",
            T1,
            conf_id,
            NADIA,
        )

        self._open_card_signed_in(card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('section.holds[aria-label=\"What holds this card open\"]')?.innerText.includes('last_inch_open'))",
            desc="Holds showing last_inch_open before closing last inch",
        )
        self.page.clear_and_type(
            f"#walk-{task_id}",
            "Reached Nadia directly and delivered corrected guidance.",
        )
        ok_focus = self.page.eval(
            f"""(() => {{
                const btn = document.querySelector('#close-{task_id}');
                if (!btn || btn.disabled) return false;
                btn.scrollIntoView({{ block: 'center' }});
                btn.focus();
                return document.activeElement === btn;
            }})()"""
        )
        self.assertTrue(ok_focus, f"Could not focus #close-{task_id}")
        self.page.press_enter()
        self.page.wait_for(
            f"Boolean(document.querySelector('#close-{task_id}-confirm'))",
            desc=f"confirm step for #close-{task_id}",
        )
        for _ in range(4):
            ae = self.page.active_element()
            if ae.get("id") == f"close-{task_id}-confirm":
                break
            self.page.press_tab()
        self.assertEqual(self.page.active_element().get("id"), f"close-{task_id}-confirm")
        self.page.press_enter()
        self.page.wait_for(
            f"!document.querySelector('#walk-{task_id}')",
            desc="Escalations refreshed after closing Nadia's harm-correction task",
        )
        # Allow any sibling effect microtasks to settle.
        time.sleep(0.35)

        ae = self.page.active_element()
        ax_statuses = self.page.ax_status_texts()
        esc_live = [
            t for t in ax_statuses
            if re.search(r"last inch|unreached|closed|resolved|nadia", t, re.I)
        ]
        holds_dom_after = self.page.eval(
            "document.querySelector('section.holds[aria-label=\"What holds this card open\"]')?.innerText || ''"
        )
        # Verify DB/API truth IS already clear while Holds DOM stays stale!
        self.api.sign_in(APPROVER_SEAT)
        code, holds_api = self.api.get(f"/api/console/cards/{card_id}/holds")
        self.assertEqual(code, 200)
        self.assertEqual(holds_api["correction_holds"], [], holds_api)

        self.assertTrue(
            ae.get("tag") != "BODY"
            and len(esc_live) > 0
            and "last_inch_open" not in holds_dom_after,
            "O09-FF2 [FF] Closing Nadia's harm-correction last-inch task in "
            "Escalations.tsx dropped Chrome focus to BODY, emitted zero live "
            "AXTree confirmation announcement, and left sibling Holds.tsx stale "
            "(Escalations never triggers holds:<cardId>). "
            f"activeElement={ae!r}, esc_ax_live={esc_live!r}, "
            f"all_ax_status_nodes={ax_statuses!r}, "
            f"api_correction_holds={holds_api['correction_holds']!r}, "
            f"stale_holds_dom={holds_dom_after!r}",
        )

    def test_o10_pg1_first_missing_backend_step_no_card_merge_obligation_transfer_api_or_service(self):
        """O10-PG1 [PG]: OpenAPI has zero merge endpoints, packages/spine has
        zero service functions to merge a predecessor into a survivor while
        transferring audience obligations, emergency holds, and oldest clocks,
        and export_card_scoped explicitly refuses card.merged-linked cards."""
        self.api.sign_in(APPROVER_SEAT)
        code, openapi = self.api.get("/openapi.json")
        self.assertEqual(code, 200)
        merge_paths = [
            p for p in openapi.get("paths", {})
            if re.search(r"(^|/)merge(/|$)|card[-_]?merge", p, re.I)
        ]

        # Verify card.merged-linked card is explicitly refused by export_card_scoped.
        pred = self._submit_web_report("O10-PG1 predecessor card for scoped export check.")
        surv = self._submit_web_report("O10-PG1 survivor card for scoped export check.")
        commit_action(
            self.conn,
            T1,
            pred,
            "merge",
            lambda _before: {
                "survivor_card_id": surv,
                "_actor": {"type": "human", "ref": APPROVER_SEAT},
            },
        )
        self._beat(with_tsa=True)
        scoped_err = None
        try:
            export_card_scoped(self.conn, tenant_id=T1, card_id=pred)
        except ValueError as exc:
            scoped_err = str(exc)

        # Static audit of production packages/spine for any merge performer.
        spine_dir = REPO / "packages" / "spine"
        merge_callers = []
        for py in sorted(spine_dir.rglob("*.py")):
            if "tests" in py.parts:
                continue
            txt = py.read_text(encoding="utf-8")
            if re.search(r"commit_action\([^)]*['\"]merge['\"]|def\s+merge_card", txt):
                merge_callers.append(str(py.relative_to(REPO)))

        self.assertTrue(
            len(merge_paths) > 0 and len(merge_callers) > 0 and scoped_err is None,
            "O10-PG1 [PG] First missing backend API/service step in O10: no "
            "HTTP endpoint and no production service exists to merge a "
            "predecessor card into a survivor while transferring audience "
            "obligations, open holds, active emergency protections, and oldest "
            f"obligation clocks. openapi_merge_paths={merge_paths!r}, "
            f"production_merge_callers={merge_callers!r}, "
            f"export_card_scoped_refusal={scoped_err!r}",
        )

    def test_o10_pg2_first_missing_ui_step_no_merge_predecessor_survivor_or_focus_recovery_ui(self):
        """O10-PG2 [PG]: /console exposes zero merge UI, zero predecessor/survivor
        inspection or obligation-transfer preview, and on a merged card Ledger
        strips the card.merged payload (lexicon maps 'event:card.merged' to null)
        leaving zero survivor card ID and zero survivor navigation/focus recovery."""
        pred = self._submit_web_report("O10-PG2 predecessor duplicate card.")
        surv = self._submit_web_report("O10-PG2 survivor card.")

        # Pre-merge inspection in Chrome 159.
        self._open_card_signed_in(pred)
        pre_merge_buttons = self.page.eval(
            """(() => Array.from(document.querySelectorAll('button, a'))
                .map(el => (el.innerText || '').trim().replace(/\\s+/g, ' '))
                .filter(t => /\\bmerge\\b|survivor|predecessor|duplicate/i.test(t)))()"""
        )

        # Merge predecessor in store, fold, and inspect merged card in Chrome 159.
        commit_action(
            self.conn,
            T1,
            pred,
            "merge",
            lambda _before: {
                "survivor_card_id": surv,
                "reason": "Duplicate consolidated.",
                "_actor": {"type": "human", "ref": APPROVER_SEAT},
            },
        )
        self._beat(with_tsa=True)

        self.page.navigate(f"{self.base_url}/console?card={pred}")
        self.page.wait_for(
            "Boolean(document.querySelector('section.ledgrid')?.innerText.includes('card.merged'))",
            desc="Merged card Ledger entry",
        )
        merged_dom = self.page.eval(
            f"""(() => {{
                const workspaceSelectors = [
                    '.caseroom',
                    'section.holds[aria-label="What holds this card open"]',
                    'section[aria-label="Late disposition facts"]',
                    'section[aria-label="Card work actions"]',
                    'section.ledgrid',
                ];
                const wsText = workspaceSelectors
                    .map(s => document.querySelector(s)?.innerText || '')
                    .join('\\n');
                const wsLinks = workspaceSelectors
                    .flatMap(s => Array.from(document.querySelectorAll(s + ' a')))
                    .map(a => a.getAttribute('href') || '');
                const ledgerText = (document.querySelector('section.ledgrid')?.innerText || '').slice(0, 900);
                return {{
                    showsSurvivorId: wsText.includes({json.dumps(surv)}),
                    linksToSurvivor: wsLinks.some(h => h.includes({json.dumps(surv)})),
                    showsMergingOperator: ledgerText.includes({json.dumps(APPROVER_SEAT)}),
                    showsUnclassifiedActor: ledgerText.includes('act of unclassified'),
                    ledgerText,
                }};
            }})()"""
        )

        self.assertTrue(
            len(pre_merge_buttons) > 0
            and merged_dom["showsSurvivorId"]
            and merged_dom["linksToSurvivor"]
            and merged_dom["showsMergingOperator"],
            "O10-PG2 [PG] First missing UI step in O10: /console has zero merge "
            "or predecessor/survivor comparison controls, and opening a merged "
            "card renders bare machine literal 'card.merged' with payload "
            "stripped AND hides the merging operator as 'act of unclassified' "
            "— omitting the survivor card ID and offering zero focus recovery "
            f"or link to survivor {surv}. "
            f"pre_merge_controls={pre_merge_buttons!r}, "
            f"showsSurvivorId={merged_dom['showsSurvivorId']}, "
            f"linksToSurvivor={merged_dom['linksToSurvivor']}, "
            f"showsMergingOperator={merged_dom['showsMergingOperator']}, "
            f"showsUnclassifiedActor={merged_dom['showsUnclassifiedActor']}, "
            f"merged_ledger_dom={merged_dom['ledgerText']!r}",
        )

    def test_o12_pg1_missing_verification_protect_and_disposition_readout_in_console(self):
        """O12-PG1 [PG]: On a resolved card (base='resolved',
        resolve='verified_resolved', protect='protect_complete' via weakened
        operator_attestation), /console renders neither the resolve/protect track
        states nor the honest verification disposition (class, reason_code,
        evidence, override_reason), while CardWorkActions keeps mounting all 5
        active-card operational act forms on the already-resolved card."""
        info = self._walk_active_dispatched_card(
            text="O12-PG1: Closure Hall electrical outage resolved via attestation.",
            leaf="utility.electric_power",
            entity_ref=HALL,
            resolve_notice=True,
            mark_work_done=True,
            with_tsa=True,
        )
        card_id = info["card_id"]
        self.api.sign_in(APPROVER_SEAT)
        code, att = self.api.post(
            f"/api/console/cards/{card_id}/attest-verification",
            {
                "reason_code": "affected_people_unreachable",
                "evidence": "Voltage verified steady across main panel 3.",
                "override_reason": "Building empty during weekend maintenance window.",
            },
        )
        self.assertEqual(code, 200, att)
        self._beat(with_tsa=True)
        self._beat(with_tsa=True)
        self.assertEqual(
            self._card_tuple(card_id)[:3],
            ("resolved", "verified_resolved", "protect_complete"),
        )

        self._open_card_signed_in(card_id)
        self.page.wait_for(
            "Boolean(document.querySelector('section.ledgrid')?.innerText.includes('card.proof_finalized'))",
            desc="Ledger showing card.proof_finalized",
        )
        probe = self.page.eval(
            """(() => {
                const readoutText = [
                    '.caseroom',
                    'section.holds[aria-label="What holds this card open"]',
                    'section[aria-label="Late disposition facts"]',
                    'section.ledgrid',
                    'section.storm',
                ].map(s => document.querySelector(s)?.innerText || '').join('\\n');
                const cwaButtons = Array.from(
                    document.querySelectorAll('section[aria-label="Card work actions"] button.signhold')
                ).map(b => (b.innerText || '').split('\\n')[0].trim());
                return {
                    hasVerifiedResolved: /verified_resolved|verified resolved/i.test(readoutText),
                    hasProtectComplete: /protect_complete|protect complete/i.test(readoutText),
                    hasOperatorAttestation: /operator_attestation/i.test(readoutText),
                    hasReasonCodeText: readoutText.includes('Voltage verified steady across main panel 3.'),
                    hasOverrideReason: readoutText.includes('Building empty during weekend maintenance window.'),
                    resolvedCardVisibleWithoutDetails: /\\bresolved\\b/i.test(
                        (document.querySelector('.caseroom')?.innerText || '')
                        + ' '
                        + (document.querySelector('section.holds[aria-label="What holds this card open"]')?.innerText || '')
                    ),
                    cwaButtons,
                };
            })()"""
        )

        self.assertTrue(
            probe["hasVerifiedResolved"]
            and probe["hasProtectComplete"]
            and probe["hasOperatorAttestation"]
            and probe["hasReasonCodeText"]
            and probe["hasOverrideReason"]
            and len(probe["cwaButtons"]) == 0,
            "O12-PG1 [PG] /console omits verification/protect track state and "
            "honest verification disposition on a resolved card (base='resolved', "
            "resolve='verified_resolved', protect='protect_complete'), and "
            "CardWorkActions still mounts all 5 active-card operational act "
            f"forms on the already-resolved card. chrome_probe={probe!r}",
        )

    def test_o12_ff1_holds_resolve_drops_focus_emits_no_live_announcement_and_leaves_siblings_stale(self):
        """O12-FF1 [FF]: Completing keyboard 'Hold to resolve the notice' in
        Holds.tsx unmounts the holds section (setData(null)), dropping Chrome
        focus to BODY with zero live AXTree confirmation announcement, AND leaves
        CaseRoom (still showing IN EFFECT / notice_active), LateDisposition
        (still showing 1 owed audience, 1 notice in flight), and Ledger stale."""
        info = self._walk_active_dispatched_card(
            text="O12-FF1: Closure Hall power alert ready to resolve in Holds.",
            leaf="utility.electric_power",
            entity_ref=HALL,
            resolve_notice=False,
            mark_work_done=True,
            with_tsa=True,
        )
        card_id = info["card_id"]
        notice_id = info["notice_id"]

        self._open_card_signed_in(card_id)
        # Wait for LateDisposition details to mount and expand it so its stale
        # counts remain visible after Holds resolves the notice.
        self.page.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Late disposition facts\"] details'))",
            desc="LateDisposition details mounted",
        )
        self.page.eval(
            """(() => {
                const d = document.querySelector('section[aria-label="Late disposition facts"] details');
                if (d) d.open = true;
            })()"""
        )
        self.page.wait_for(
            f"Boolean(document.querySelector('#hold-notice-{notice_id}'))",
            desc="Holds resolve input mounted",
        )
        self.page.clear_and_type(
            f"#hold-notice-{notice_id}",
            "Outage cleared; resolving active notice via Holds keyboard flow.",
        )
        self._keyboard_confirm_button_by_text(
            "Hold to resolve the notice",
            "Confirm: resolve the notice",
        )
        self.page.wait_for(
            """(() => {
                const h = document.querySelector('section.holds[aria-label="What holds this card open"]');
                return Boolean(h && (h.innerText || '').includes('Nothing holds this card open'));
            })()""",
            desc="Holds re-rendered calm after resolve",
        )
        time.sleep(0.35)

        ae = self.page.active_element()
        ax_statuses = self.page.ax_status_texts()
        holds_live = [
            t for t in ax_statuses
            if re.search(r"nothing holds|notice.*resolved|resolved.*notice|obligation|cleared", t, re.I)
        ]
        caseroom_kicker = self.page.eval(
            "document.querySelector('.caseroom .notekick')?.innerText || ''"
        )
        late_disp_text = self.page.eval(
            "document.querySelector('section[aria-label=\"Late disposition facts\"]')?.innerText || ''"
        )
        # Verify DB is genuinely notice_resolved & protect_complete while siblings stayed stale!
        [(db_nstate,)] = self._q(
            "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
            T1,
            notice_id,
        )
        self.assertEqual(db_nstate, "notice_resolved")
        self.assertEqual(self._card_tuple(card_id)[2], "protect_complete")

        self.assertTrue(
            ae.get("tag") != "BODY"
            and len(holds_live) > 0
            and "in effect" not in caseroom_kicker.lower()
            and "1 notices in flight" not in late_disp_text,
            "O12-FF1 [FF] After keyboard 'Hold to resolve the notice' in "
            "Holds.tsx (HTTP 200; DB notice='notice_resolved', "
            "protect='protect_complete'), Chrome focus dropped to BODY, zero "
            "live AXTree confirmation announcement was emitted, and sibling "
            "panels stayed stale (CaseRoom never notified, LateDisposition "
            "never subscribed to useActed). "
            f"activeElement={ae!r}, holds_ax_live={holds_live!r}, "
            f"all_ax_status_nodes={ax_statuses!r}, "
            f"stale_caseroom_kicker={caseroom_kicker!r}, "
            f"stale_late_disposition_contains_in_flight={'1 notices in flight' in late_disp_text}",
        )

    def test_o12_ff2_ledger_export_anchor_silent_403_refusal_and_stale_after_verification(self):
        """O12-FF2 [FF]: When GET /api/console/cards/{id}/export refuses HTTP 403
        (bulk person-data export over blast_radius_cap requiring two-person
        dual-control authorization, which the console route cannot even accept),
        Ledger.tsx still mounts the raw <a download> 'Export sealed proof' link
        whose keyboard activation in Chrome 159 produces ZERO error/refusal
        announcement in DOM or AXTree (silent failure) — AND Ledger.tsx never
        subscribes to useActed so newly sealed verification/resolution events
        remain missing until manual reload."""
        info = self._walk_active_dispatched_card(
            text="O12-FF2: Closure Hall card testing Ledger export 403 silence.",
            leaf="utility.building_controls",
            entity_ref=HALL,
            resolve_notice=True,
            mark_work_done=True,
            with_tsa=True,
        )
        card_id = info["card_id"]
        self.api.sign_in(APPROVER_SEAT)
        # Temporarily tighten blast_radius_cap to 1 so GET /export returns its
        # real HTTP 403 dual-control refusal; restore unconditionally in finally.
        [(orig_cap,)] = self._q(
            "SELECT value FROM spine.send_policy WHERE policy_key = 'blast_radius_cap'"
        )
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.send_policy SET value = '{\"cap\": 1}'::jsonb "
                    "WHERE policy_key = 'blast_radius_cap'"
                )
            code, exp_ref = self.api.get(f"/api/console/cards/{card_id}/export")
            self.assertEqual(code, 403, f"Expected 403 bulk-export refusal, got {code} {exp_ref}")

            self._open_card_signed_in(card_id)
            self.page.wait_for(
                "Boolean(document.querySelector('a.sealbtn[download]'))",
                desc="Ledger Export sealed proof anchor rendered despite HTTP 403 refusal",
            )
            self.page.focus_selector("a.sealbtn[download]")
            self.page.press_enter()
            time.sleep(0.5)

            ax_statuses_after_export = self.page.ax_status_texts()
            export_err_statuses = [
                t for t in ax_statuses_after_export
                if re.search(r"export|403|refused|dual-control|bulk|cannot|failed", t, re.I)
            ]
            ledger_has_refusal = self.page.eval(
                "Boolean(document.querySelector('section.ledgrid .refused, section.ledgrid .escrefused, section.ledgrid .breakage'))"
            )
        finally:
            with self.conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.send_policy SET value = %s::jsonb "
                    "WHERE policy_key = 'blast_radius_cap'",
                    (json.dumps(orig_cap),),
                )

        ledger_src = (REPO / "web" / "src" / "console" / "Ledger.tsx").read_text(encoding="utf-8")
        ledger_uses_acted = "useActed" in ledger_src
        api_src = (REPO / "packages" / "spine" / "api" / "console_api.py").read_text(encoding="utf-8")
        export_route_accepts_dc = "dual_control_request_id" in api_src[
            api_src.index("def console_card_export"):api_src.index("def console_card_export") + 4500
        ]

        self.assertTrue(
            len(export_err_statuses) > 0
            and ledger_has_refusal
            and ledger_uses_acted
            and export_route_accepts_dc,
            "O12-FF2 [FF] When GET /api/console/cards/{id}/export refuses HTTP "
            f"403 ({exp_ref!r}), Ledger.tsx still renders a raw <a download> "
            "'Export sealed proof' anchor whose keyboard Enter activation in "
            "Chrome 159 produces ZERO error/refusal announcement in DOM or "
            "AXTree (silent failure), console_card_export exposes no "
            "dual_control_request_id parameter/UI to satisfy the 403, AND "
            "Ledger.tsx never subscribes to useActed so verification/resolution "
            "acts leave Ledger stale until manual reload. "
            f"export_http_status={code}, "
            f"export_err_ax_statuses={export_err_statuses!r}, "
            f"all_ax_status_nodes={ax_statuses_after_export!r}, "
            f"ledger_has_refusal_element={ledger_has_refusal}, "
            f"export_route_accepts_dual_control={export_route_accepts_dc}, "
            f"ledger_subscribes_to_useActed={ledger_uses_acted}",
        )

    def test_o09_o12_ff3_console_320px_reflow_clips_interactive_controls_under_overflow_hidden(self):
        """O09-O12-FF3 [FF]: At 320x800 CSS pixels in real Chrome 159,
        .surface { overflow: hidden } (console-shell.css:70) keeps
        documentElement.scrollWidth=320 while silently clipping sections and
        interactive controls (input.reasonin right=374px, button.fill.signhold
        right=342px, a.ghost right=374px) 22-72px past the 320px viewport edge
        with zero horizontal scroll access (WCAG 1.4.10 Reflow failure)."""
        info = self._walk_active_dispatched_card(
            text="O09-O12-FF3: Closure Hall 320px reflow clipping witness.",
            leaf="utility.electric_power",
            entity_ref=HALL,
            resolve_notice=False,
            mark_work_done=True,
            with_tsa=True,
        )
        card_id = info["card_id"]
        self._open_card_signed_in(card_id)
        self.page.set_viewport(320, 800)
        time.sleep(0.25)

        metrics = self.page.eval(
            """(() => {
                const vw = window.innerWidth;
                const docSw = document.documentElement.scrollWidth;
                const bodySw = document.body ? document.body.scrollWidth : 0;
                const surf = document.querySelector('.surface');
                const surfOverflow = surf ? getComputedStyle(surf).overflowX : '';
                const offenders = [];
                for (const el of document.querySelectorAll('section, button, input, select, a')) {
                    const r = el.getBoundingClientRect();
                    if (r.width > 0 && r.height > 0 && r.right > vw + 1) {
                        offenders.push({
                            tag: el.tagName,
                            cls: typeof el.className === 'string' ? el.className : '',
                            right: Math.round(r.right),
                            width: Math.round(r.width),
                            text: (el.innerText || '').trim().slice(0, 60),
                        });
                        if (offenders.length >= 10) break;
                    }
                }
                return { vw, docSw, bodySw, surfOverflow, offenders };
            })()"""
        )

        self.assertEqual(
            metrics["offenders"],
            [],
            "O09-O12-FF3 [FF] At 320x800 CSS pixels in Chrome 159 on "
            f"/console?card={card_id}, .surface overflow-x={metrics['surfOverflow']!r} "
            f"masks documentElement.scrollWidth={metrics['docSw']}px while "
            f"silently clipping {len(metrics['offenders'])}+ console sections "
            f"and interactive controls past the {metrics['vw']}px viewport "
            f"edge with no horizontal scroll recovery: "
            f"clipped_controls={metrics['offenders']!r}",
        )


if __name__ == "__main__":
    unittest.main()
