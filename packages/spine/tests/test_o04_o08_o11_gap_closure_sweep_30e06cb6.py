"""UX targeted non-duplicating gap-closure sweep for O04, O08, and O11 on main
commit 30e06cb6a7d73529e89fa82b896029cbecca8e38 (#3949).

Executes live PostgreSQL 18 (via ``db_util`` + ``SPINE_TEST_WORKER``), live
FastAPI/uvicorn on loopback, a temporary loopback Vite SPA serving the real
React console (without editing any tracked file), and real Headless Chrome via
``--remote-debugging-pipe`` with loopback-only DNS
(``--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1``), real CDP
keyboard input (``Input.dispatchKeyEvent`` / ``Input.insertText``), and
``Accessibility.getFullAXTree`` inspection.

Carried-forward prior evidence (cited, NOT duplicated here):
  - #1041: 6-rung per-person last-inch holder ladder & ``HolderLine`` coverage.
  - #1182: touch-lift / pointer-cancel safety on Close / Hold controls.
  - #652/#638 (fa536b30 ``test_01``-``test_04``): ordinary appeal answer /
    take-over / contested-seat UI controls.

Two strict test classes:
  - ``O04O08O11GapClosurePassingControlsTest``: every working newly-exercised
    step across O04, O08, and O11 MUST PASS.
  - ``O04O08O11GapClosureFailingWitnessesTest``: every verified Functional
    Failure (FF) and First Missing UI/API Step (PG) defect MUST FAIL with exact
    verbatim PG18, HTTP, DOM, and AXTree evidence (zero errors).

100% fictional data only (``@example.edu``, runtime dialable ``555-01xx``).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import http.cookiejar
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
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from unittest import mock

REPO = pathlib.Path(__file__).resolve().parents[3]
WEB_DIR = REPO / "web"
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402

from packages.spine import appeal, worker  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.notify import send as notify_send  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendAmbiguous  # noqa: E402
from packages.spine.route.apply import route_card  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

PW = "meridian-sandbox"
SESSION_SECRET = "fictional-ux-sweep-o04-o08-o11-secret"
CAMPUS_TZ = "America/Los_Angeles"
AFTER_HOURS = lambda _moment: "after_hours"  # noqa: E731
BUSINESS_HOURS = lambda _moment: "business_hours"  # noqa: E731
FIXED_NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)


def _phone(line_offset: int) -> str:
    """Build a dialable fictional 555-01xx E.164 number at runtime."""
    return "+1" + "201" + "555" + f"{100 + (line_offset % 100):04d}"


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _find_chrome_binary() -> str:
    env_bin = os.environ.get("CHROME_BIN")
    if env_bin and os.path.isfile(env_bin) and os.access(env_bin, os.X_OK):
        return env_bin
    for candidate in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(candidate)
        if found:
            return found
    mac_chrome = pathlib.Path(
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    )
    if mac_chrome.is_file() and os.access(mac_chrome, os.X_OK):
        return str(mac_chrome)
    raise RuntimeError("No real Chrome/Chromium binary found; set CHROME_BIN")


def _wait_http(url: str, *, timeout: float = 30.0) -> None:
    deadline = time.monotonic() + timeout
    last_err = None
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2.0) as resp:
                if resp.status < 500:
                    return
        except urllib.error.HTTPError as exc:
            if exc.code < 500:
                return
            last_err = exc
        except Exception as exc:  # noqa: BLE001
            last_err = exc
        time.sleep(0.15)
    raise RuntimeError(f"Timed out waiting for {url}: {last_err!r}")


def _terminate_proc(proc: subprocess.Popen | None) -> None:
    if proc is None or proc.poll() is not None:
        return
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except OSError:
        try:
            proc.terminate()
        except OSError:
            pass
    try:
        proc.wait(timeout=5.0)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            try:
                proc.kill()
            except OSError:
                pass
        proc.wait(timeout=5.0)


def _open_owner_conn():
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    with conn.cursor() as cur:
        cur.execute(
            "SELECT set_config('app.tenant_id', %s, false)",
            (db_util.TENANT,),
        )
    return conn


def _db_query(conn, sql: str, params=()):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT set_config('app.tenant_id', %s, false)",
            (db_util.TENANT,),
        )
        cur.execute(sql, params)
        return cur.fetchall() if cur.description else []


def _db_now(conn) -> datetime:
    return _db_query(conn, "SELECT now()")[0][0]


def _start_live_servers() -> dict:
    """Boot live FastAPI/uvicorn and temporary Vite SPA on ephemeral loopback ports."""
    api_port = _free_loopback_port()
    vite_port = _free_loopback_port()
    tmp_dir = tempfile.mkdtemp(prefix="libration-o04-o08-o11-")
    env = {
        **os.environ,
        "SPINE_DATABASE_URL": db_util.DSN,
        "SPINE_TENANT_ID": db_util.TENANT,
        "SPINE_SESSION_SECRET": SESSION_SECRET,
        "SPINE_PAGE_BASE_URL": f"http://127.0.0.1:{vite_port}",
    }
    api_log = open(os.path.join(tmp_dir, "uvicorn.log"), "wb")
    api_proc = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "packages.spine.api.app:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(api_port),
            "--log-level",
            "warning",
        ],
        cwd=str(REPO),
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=api_log,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    react_plugin_uri = (
        WEB_DIR / "node_modules" / "@vitejs" / "plugin-react" / "dist" / "index.js"
    ).resolve().as_uri()
    vite_cfg_path = os.path.join(tmp_dir, "vite.config.mjs")
    api_origin = f"http://127.0.0.1:{api_port}"
    with open(vite_cfg_path, "w", encoding="utf-8") as fh:
        fh.write(
            f"import react from {json.dumps(react_plugin_uri)};\n"
            "export default {\n"
            f"  root: {json.dumps(str(WEB_DIR))},\n"
            "  plugins: [react()],\n"
            "  server: {\n"
            "    host: '127.0.0.1',\n"
            f"    port: {vite_port},\n"
            "    strictPort: true,\n"
            "    proxy: {\n"
            f"      '/api': {json.dumps(api_origin)},\n"
            f"      '/ask': {json.dumps(api_origin)},\n"
            f"      '/r/': {json.dumps(api_origin)},\n"
            f"      '/n/': {json.dumps(api_origin)},\n"
            f"      '/webhooks': {json.dumps(api_origin)},\n"
            "    },\n"
            "  },\n"
            "};\n"
        )
    vite_bin = str(WEB_DIR / "node_modules" / ".bin" / "vite")
    vite_log = open(os.path.join(tmp_dir, "vite.log"), "wb")
    vite_proc = subprocess.Popen(
        [
            vite_bin,
            "--config",
            vite_cfg_path,
            "--host",
            "127.0.0.1",
            "--port",
            str(vite_port),
            "--strictPort",
        ],
        cwd=str(WEB_DIR),
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=vite_log,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
    try:
        _wait_http(f"{api_origin}/healthz", timeout=30.0)
        _wait_http(f"http://127.0.0.1:{vite_port}/console", timeout=30.0)
    except Exception:
        _terminate_proc(vite_proc)
        _terminate_proc(api_proc)
        api_log.close()
        vite_log.close()
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise
    return {
        "api_url": api_origin,
        "vite_url": f"http://127.0.0.1:{vite_port}",
        "api_proc": api_proc,
        "vite_proc": vite_proc,
        "api_log": api_log,
        "vite_log": vite_log,
        "tmp_dir": tmp_dir,
    }


def _stop_live_servers(stack: dict | None) -> None:
    if not stack:
        return
    _terminate_proc(stack.get("vite_proc"))
    _terminate_proc(stack.get("api_proc"))
    for key in ("api_log", "vite_log"):
        fh = stack.get(key)
        if fh is not None:
            try:
                fh.close()
            except OSError:
                pass
    tmp_dir = stack.get("tmp_dir")
    if tmp_dir:
        shutil.rmtree(tmp_dir, ignore_errors=True)


class _FakeWire:
    """Disclosed fake SMS/email wire adapter for live worker beats."""

    wire = "fake"

    def __init__(self, *, fail_ambiguous_once: bool = False):
        self.sent: list[dict] = []
        self._fail_ambiguous_once = fail_ambiguous_once
        self._counter = 0

    def send(self, *, endpoint: str, body: str, client_ref: str, subject=None):
        self._counter += 1
        entry = {
            "endpoint": endpoint,
            "body": body,
            "client_ref": client_ref,
            "subject": subject,
        }
        if self._fail_ambiguous_once:
            self._fail_ambiguous_once = False
            entry["outcome"] = "ambiguous"
            self.sent.append(entry)
            raise SendAmbiguous("fictional simulated transport timeout")
        ref = f"FAKE-{self._counter:04d}-{client_ref[:8]}"
        entry["outcome"] = "accepted"
        entry["provider_ref"] = ref
        self.sent.append(entry)
        return ref

    def lookup(self, *, client_ref: str):
        return None


class _HttpSession:
    """Minimal stdlib HTTP + cookie-jar client against live loopback uvicorn."""

    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip("/")
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.jar)
        )

    def clear_cookies(self) -> None:
        self.jar.clear()

    def request(
        self,
        method: str,
        path: str,
        *,
        json_body=None,
        form_body: dict | None = None,
    ) -> tuple[int, str, dict]:
        url = self.base_url + path
        data = None
        headers: dict[str, str] = {}
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        elif form_body is not None:
            data = urllib.parse.urlencode(form_body).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with self.opener.open(req, timeout=20.0) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                return resp.status, body, dict(resp.headers.items())
        except urllib.error.HTTPError as exc:
            try:
                body = exc.read().decode("utf-8", errors="replace")
                headers_out = dict(exc.headers.items())
                code_out = exc.code
            finally:
                exc.close()
            return code_out, body, headers_out

    def login(self, handle: str, password: str = PW) -> tuple[int, dict]:
        self.clear_cookies()
        code, body, _ = self.request(
            "POST",
            "/api/console/session/login",
            json_body={"handle": handle, "password": password},
        )
        return code, json.loads(body) if body else {}

    def get_json(self, path: str) -> tuple[int, dict]:
        code, body, _ = self.request("GET", path)
        return code, json.loads(body) if body else {}

    def post_json(self, path: str, payload: dict) -> tuple[int, dict]:
        code, body, _ = self.request("POST", path, json_body=payload)
        return code, json.loads(body) if body else {}

    def put_json(self, path: str, payload: dict) -> tuple[int, dict]:
        code, body, _ = self.request("PUT", path, json_body=payload)
        return code, json.loads(body) if body else {}


class _ChromeCdpPipe:
    """Real Headless Chrome CDP driver over stdlib --remote-debugging-pipe (FDs 3/4)."""

    _KEY_META = {
        "Tab": ("Tab", 9),
        "Enter": ("Enter", 13),
        "Escape": ("Escape", 27),
        " ": ("Space", 32),
        "ArrowDown": ("ArrowDown", 40),
        "ArrowUp": ("ArrowUp", 38),
    }

    def __init__(self):
        self.chrome_bin = _find_chrome_binary()
        self.user_dir = tempfile.mkdtemp(prefix="libration-chrome-profile-")
        self.stderr_path = os.path.join(self.user_dir, "chrome.stderr.log")
        self._stderr_fh = open(self.stderr_path, "wb")
        self._cmd_w: int | None = None
        self._evt_r: int | None = None
        self._buf = bytearray()
        self._next_id = 0
        self.session_id: str | None = None
        self.browser_version: str = ""
        self.proc: subprocess.Popen | None = None
        self._start()

    def _start(self) -> None:
        c_read, c_write = os.pipe()
        e_read, e_write = os.pipe()

        def _bind_pipe_fds():
            os.setsid()
            cr, ew = c_read, e_write
            if cr == 4:
                cr = os.dup(cr)
            if ew == 3:
                ew = os.dup(ew)
            if cr != 3:
                os.dup2(cr, 3)
            if ew != 4:
                os.dup2(ew, 4)
            os.set_inheritable(3, True)
            os.set_inheritable(4, True)
            for fd in {c_read, e_write, cr, ew}:
                if fd not in (3, 4):
                    try:
                        os.close(fd)
                    except OSError:
                        pass

        cmd = [
            self.chrome_bin,
            "--headless=new",
            "--remote-debugging-pipe",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            "--use-mock-keychain",
            "--password-store=basic",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-extensions",
            "--disable-gpu",
            "--window-size=1280,900",
            f"--user-data-dir={self.user_dir}",
            "about:blank",
        ]
        chrome_env = {
            **os.environ,
            "HOME": self.user_dir,
            "TMPDIR": self.user_dir,
            "MAC_CHROMIUM_TMPDIR": self.user_dir,
        }
        try:
            self.proc = subprocess.Popen(
                cmd,
                env=chrome_env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=self._stderr_fh,
                pass_fds=tuple(sorted({3, 4, c_read, e_write})),
                preexec_fn=_bind_pipe_fds,
            )
        finally:
            os.close(c_read)
            os.close(e_write)
        self._cmd_w = c_write
        self._evt_r = e_read

        try:
            ver = self.send("Browser.getVersion")
            self.browser_version = str(ver.get("product", ""))
            targets = self.send("Target.getTargets").get("targetInfos", [])
            page = next((t for t in targets if t.get("type") == "page"), None)
            if page is None:
                created = self.send("Target.createTarget", {"url": "about:blank"})
                target_id = created["targetId"]
            else:
                target_id = page["targetId"]
            attached = self.send(
                "Target.attachToTarget",
                {"targetId": target_id, "flatten": True},
            )
            self.session_id = attached["sessionId"]
            self.send("Page.enable", session=True)
            self.send("Runtime.enable", session=True)
            self.send("DOM.enable", session=True)
            self.send("Accessibility.enable", session=True)
            self.send("Network.enable", session=True)
        except Exception as exc:
            stderr_tail = ""
            try:
                self._stderr_fh.flush()
                with open(self.stderr_path, "r", encoding="utf-8", errors="replace") as fh:
                    stderr_tail = fh.read()[-2000:]
            except OSError:
                pass
            self.close()
            raise RuntimeError(
                f"Chrome CDP startup failed ({exc!r}); stderr={stderr_tail!r}"
            ) from exc

    def close(self) -> None:
        for fd in (self._cmd_w, self._evt_r):
            if fd is not None:
                try:
                    os.close(fd)
                except OSError:
                    pass
        self._cmd_w = None
        self._evt_r = None
        _terminate_proc(self.proc)
        self.proc = None
        try:
            self._stderr_fh.close()
        except OSError:
            pass
        shutil.rmtree(self.user_dir, ignore_errors=True)

    def _read_msg(self, deadline: float) -> dict:
        assert self._evt_r is not None
        while True:
            nul = self._buf.find(0)
            if nul != -1:
                raw = bytes(self._buf[:nul])
                del self._buf[: nul + 1]
                return json.loads(raw.decode("utf-8"))
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Timed out reading CDP pipe message")
            ready, _, _ = select.select([self._evt_r], [], [], remaining)
            if not ready:
                raise TimeoutError("Timed out waiting for CDP pipe readiness")
            chunk = os.read(self._evt_r, 65536)
            if not chunk:
                raise RuntimeError("Chrome CDP pipe closed unexpectedly")
            self._buf.extend(chunk)

    def send(
        self,
        method: str,
        params: dict | None = None,
        *,
        session: bool = False,
        timeout: float = 20.0,
    ) -> dict:
        assert self._cmd_w is not None
        self._next_id += 1
        req_id = self._next_id
        payload: dict = {"id": req_id, "method": method}
        if params:
            payload["params"] = params
        if session:
            assert self.session_id is not None
            payload["sessionId"] = self.session_id
        raw = json.dumps(payload).encode("utf-8") + b"\x00"
        view = memoryview(raw)
        sent = 0
        while sent < len(raw):
            sent += os.write(self._cmd_w, view[sent:])
        deadline = time.monotonic() + timeout
        while True:
            msg = self._read_msg(deadline)
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})

    def clear_cookies(self) -> None:
        self.send("Storage.clearCookies", session=True)

    def navigate(self, url: str) -> None:
        self.send("Page.navigate", {"url": url}, session=True)
        self.wait_for(
            "document.readyState === 'complete' && document.body !== null",
            timeout=15.0,
        )

    def eval_js(self, expr: str):
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": f"(() => {{ return ({expr}); }})()",
                "awaitPromise": True,
                "returnByValue": True,
            },
            session=True,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_for(self, predicate_js: str, *, timeout: float = 15.0) -> None:
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.eval_js(f"Boolean({predicate_js})"):
                return
            time.sleep(0.1)
        snippet = self.eval_js("document.body ? document.body.innerText.slice(0, 600) : ''")
        raise TimeoutError(
            f"Condition timed out: {predicate_js!r}; page snippet={snippet!r}"
        )

    def press_key(self, key: str) -> None:
        code, vk = self._KEY_META.get(key, (key, ord(key[0]) if key else 0))
        base: dict = {
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": vk,
            "nativeVirtualKeyCode": vk,
        }
        down_extra: dict = {}
        if key == "Enter":
            down_extra = {"text": "\r", "unmodifiedText": "\r"}
        elif key == " ":
            down_extra = {"text": " ", "unmodifiedText": " "}
        self.send(
            "Input.dispatchKeyEvent",
            {"type": "keyDown", **base, **down_extra},
            session=True,
        )
        self.send("Input.dispatchKeyEvent", {"type": "keyUp", **base}, session=True)

    def type_text(self, text: str) -> None:
        self.send("Input.insertText", {"text": text}, session=True)

    def focus_selector(self, selector: str) -> None:
        ok = self.eval_js(
            f"(() => {{ const el = document.querySelector({json.dumps(selector)}); "
            "if (!el) return false; el.scrollIntoView({block:'center'}); el.focus(); return document.activeElement === el; })()"
        )
        if not ok:
            raise AssertionError(f"Could not focus element matching {selector!r}")

    def tab_to_selector(self, selector: str, *, max_tabs: int = 80) -> bool:
        for _ in range(max_tabs):
            if self.eval_js(
                f"(() => {{ const el = document.querySelector({json.dumps(selector)}); "
                "return Boolean(el && document.activeElement === el); })()"
            ):
                return True
            self.press_key("Tab")
        return False

    def full_ax_tree(self) -> list[dict]:
        return self.send("Accessibility.getFullAXTree", session=True).get("nodes", [])

    def ax_summary(self) -> list[tuple[str, str]]:
        out: list[tuple[str, str]] = []
        for node in self.full_ax_tree():
            role = str((node.get("role") or {}).get("value", ""))
            name = str((node.get("name") or {}).get("value", ""))
            if role and name:
                out.append((role, name))
        return out

    def sign_in_console(self, vite_url: str, handle: str, *, card_id: str | None = None) -> None:
        self.clear_cookies()
        url = f"{vite_url}/console" + (f"?card={card_id}" if card_id else "")
        self.navigate(url)
        self.wait_for("document.querySelector('#op-handle') !== null", timeout=15.0)
        self.focus_selector("#op-handle")
        self.type_text(handle)
        self.press_key("Tab")
        self.type_text(PW)
        self.press_key("Tab")
        self.press_key("Enter")
        self.wait_for(
            "document.querySelector('#op-handle') === null && "
            "(document.querySelector('.mast .meta')?.textContent || '').trim().length > 0 && "
            "!(document.querySelector('.mast .meta')?.textContent || '').includes('no operator signed in') && "
            "!(document.querySelector('.mast .meta')?.textContent || '').includes('the seat could not be read')",
            timeout=15.0,
        )
        actual_handle = self.eval_js(
            "fetch('/api/console/session/whoami').then(r => r.json()).then(w => w.handle)"
        )
        if actual_handle != handle:
            raise AssertionError(
                f"Expected Chrome console session handle {handle!r}, got {actual_handle!r}"
            )


def _seed_routed_card(conn, *, urgency: str = "urgent", entity: str = "entr-aspen-west") -> tuple[str, str]:
    """Create a real card via SQL + route_card (sealing route.resolved.ack_deadline)."""
    rows = _db_query(
        conn,
        "INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') "
        "RETURNING card_id::text",
        (db_util.TENANT,),
    )
    card_id = rows[0][0]
    rep_rows = _db_query(
        conn,
        "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
        "reporter_ref, verification_tier, shield_level, content_text, "
        "provenance, intake_priority, received_at) "
        "VALUES (%s, %s, 'member_web', 'o04-reporter@example.edu', "
        "'unverified', 'default', 'Fictional entrance obstruction for O04 sweep.', "
        "'{}'::jsonb, 'normal', now()) RETURNING report_id::text",
        (db_util.TENANT, card_id),
    )
    report_id = rep_rows[0][0]
    route_card(
        conn,
        tenant_id=db_util.TENANT,
        card_id=card_id,
        issue_class="access.entrance",
        entities=[entity],
        urgency=urgency,
        calendar_window="business_hours",
        now=_db_now(conn),
    )
    fold_staging(conn, tenant_id=db_util.TENANT)
    return card_id, report_id


def _seed_hall_and_people(conn, *, tag: str, people: list[dict]) -> str:
    """Seed one fictional space node in the active graph release plus members/declarations."""
    release_id, ontology_release = _db_query(
        conn,
        "SELECT release_id, ontology_release FROM graph.releases "
        "WHERE tenant_id = %s ORDER BY ratified_at DESC, release_id DESC LIMIT 1",
        (db_util.TENANT,),
    )[0]
    node_id = f"space-o08-{tag}"
    _db_query(
        conn,
        "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
        "node_id, node_type, label, epistemic_class, provenance) "
        "VALUES (%s, %s, %s, %s, 'space', %s, 'asserted_fact', "
        "'{\"source_document\":\"o08-fictional.pdf\"}') "
        "ON CONFLICT DO NOTHING",
        (db_util.TENANT, release_id, ontology_release, node_id, f"Fictional Hall {tag}"),
    )
    now = _db_now(conn)
    for person in people:
        ref = person["member_ref"]
        if person.get("high_need"):
            _db_query(
                conn,
                "INSERT INTO spine.declared_dependencies "
                "(tenant_id, member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s, %s, %s, 'space', 'depends on it', %s)",
                (db_util.TENANT, ref, node_id, now - timedelta(days=5)),
            )
        else:
            _db_query(
                conn,
                "INSERT INTO spine.memberships "
                "(tenant_id, member_ref, entity_ref, relation, valid_from, "
                "source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (
                    db_util.TENANT,
                    ref,
                    node_id,
                    now - timedelta(days=30),
                    now - timedelta(hours=1),
                    now,
                ),
            )
        for ch in ("sms", "email"):
            ep = person.get(ch)
            if ep:
                _db_query(
                    conn,
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at, opted_out) "
                    "VALUES (%s, %s, %s, %s, 'sis.contacts', %s, %s, false)",
                    (db_util.TENANT, ref, ch, ep, now - timedelta(hours=1), now),
                )
    return node_id


def _seed_elevated_report_and_appeal(
    conn,
    *,
    implicated_refs: list[str],
    words: str,
) -> tuple[str, str, str, str]:
    """Seed an elevated report + anchored appeal; return (card_id, report_id, appeal_id, receipt)."""
    card_id = _db_query(
        conn,
        "INSERT INTO spine.cards (tenant_id, base, implicated_refs) "
        "VALUES (%s, 'received', %s) RETURNING card_id::text",
        (db_util.TENANT, implicated_refs),
    )[0][0]
    report_id = _db_query(
        conn,
        "INSERT INTO spine.reports (tenant_id, card_id, source_channel, "
        "reporter_ref, verification_tier, shield_level, content_text, "
        "provenance, intake_priority, received_at) "
        "VALUES (%s, %s, 'member_web', 'o11-shield-reporter@example.edu', "
        "'unverified', 'elevated', 'Fictional own-chain blocked entrance report.', "
        "'{}'::jsonb, 'normal', now()) RETURNING report_id::text",
        (db_util.TENANT, card_id),
    )[0][0]
    opened = appeal.open_appeal(
        conn,
        tenant_id=db_util.TENANT,
        by=None,
        words=words,
        report_id=report_id,
    )
    receipt = receipt_door.token(db_util.TENANT, report_id)
    return card_id, report_id, opened["appeal_id"], receipt


class O04O08O11GapClosurePassingControlsTest(unittest.TestCase):
    """Verified passing controls for newly-exercised O04, O08, and O11 steps."""

    @classmethod
    def setUpClass(cls):
        cls._env_patch = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": db_util.TENANT,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        cls._env_patch.start()
        cls.addClassCleanup(cls._env_patch.stop)
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = _open_owner_conn()
        cls.addClassCleanup(cls.conn.close)
        cls.addClassCleanup(db_util.reset_clock, cls.conn)
        _db_query(
            cls.conn,
            "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
            (CAMPUS_TZ, db_util.TENANT),
        )
        cls.stack = _start_live_servers()
        cls.addClassCleanup(_stop_live_servers, cls.stack)
        cls.chrome = _ChromeCdpPipe()
        cls.addClassCleanup(cls.chrome.close)

    def setUp(self):
        self.addCleanup(db_util.reset_clock, self.conn)
        self.http = _HttpSession(self.stack["api_url"])
        self.assertIn("Chrome/", self.chrome.browser_version)

    def _configure_roster(self) -> None:
        code, _ = self.http.login("dean-rivera")
        self.assertEqual(code, 200)
        code, body = self.http.put_json(
            "/api/console/oncall/roster",
            {
                "primary_ref": "ops-lead",
                "primary_endpoint": _phone(11),
                "backup_ref": "r-okafor",
                "backup_endpoint": _phone(12),
            },
        )
        self.assertEqual(code, 200, body)

    def test_01_o04_ordinary_assign_ack_on_behalf_retry_backup_stale_and_chrome_console(self):
        self._configure_roster()
        card_a, _ = _seed_routed_card(self.conn, urgency="urgent")
        card_b, _ = _seed_routed_card(self.conn, urgency="urgent")
        card_c, _ = _seed_routed_card(self.conn, urgency="urgent")

        # 1) Assign Card A to ops-lead; verify non-assignee ack refused (403);
        #    verify assignee ops-lead acknowledges via Chrome 159 keyboard confirm step.
        code, _ = self.http.login("dean-rivera")
        self.assertEqual(code, 200)
        code, assigned_a = self.http.post_json(
            f"/api/console/cards/{card_a}/assign",
            {"assignee_ref": "ops-lead", "ack_minutes": 30},
        )
        self.assertEqual(code, 200, assigned_a)
        aid_a = assigned_a["assignment_id"]
        code, refused_ack = self.http.post_json(
            f"/api/console/assignments/{aid_a}/acknowledge", {}
        )
        self.assertEqual(code, 403, refused_ack)

        self.chrome.sign_in_console(self.stack["vite_url"], "ops-lead")
        ack_btn_sel = f"#ack-assignment-{aid_a}"
        self.chrome.wait_for(f"document.querySelector({json.dumps(ack_btn_sel)}) !== null")
        self.chrome.focus_selector(ack_btn_sel)
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            f"document.querySelector({json.dumps(ack_btn_sel)})?.closest('.escact')"
            "?.querySelector('.confirmstep') !== null"
        )
        focused_tag = self.chrome.eval_js(
            "document.activeElement?.className || ''"
        )
        self.assertIn("confirmstep", focused_tag)
        # Tab to Confirm button and activate via Enter
        self.chrome.press_key("Tab")
        confirm_label = self.chrome.eval_js("document.activeElement?.textContent || ''")
        self.assertIn("Confirm: acknowledge the assignment", confirm_label)
        self.chrome.press_key("Enter")
        self.chrome.wait_for(f"document.querySelector({json.dumps(ack_btn_sel)}) === null")

        [(a_state, a_by)] = _db_query(
            self.conn,
            "SELECT state, acknowledged_by FROM spine.assignment_states "
            "WHERE tenant_id = %s AND assignment_id = %s",
            (db_util.TENANT, aid_a),
        )
        self.assertEqual((a_state, a_by), ("assignee_acknowledged", "ops-lead"))
        [(resolve_a,)] = _db_query(
            self.conn,
            "SELECT resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card_a),
        )
        self.assertEqual(resolve_a, "acknowledged")

        # 2) Assign Card B to r-okafor; verify dean-rivera closes on behalf in
        #    Chrome 159 Dispatch UI with Escape focus recovery + Confirm.
        code, assigned_b = self.http.post_json(
            f"/api/console/cards/{card_b}/assign",
            {"assignee_ref": "r-okafor", "ack_minutes": 30},
        )
        self.assertEqual(code, 200, assigned_b)
        aid_b = assigned_b["assignment_id"]
        self.chrome.sign_in_console(self.stack["vite_url"], "dean-rivera")
        behalf_input = f"#behalf-{aid_b}"
        behalf_btn = f"#behalf-hold-{aid_b}"
        self.chrome.wait_for(f"document.querySelector({json.dumps(behalf_input)}) !== null")
        self.chrome.focus_selector(behalf_input)
        self.chrome.type_text("Fictional coverage shift handoff confirmed by phone.")
        self.chrome.focus_selector(behalf_btn)
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            f"document.querySelector({json.dumps(behalf_btn)})?.closest('.escact')"
            "?.querySelector('.confirmstep') !== null"
        )
        # Escape must cancel and recover focus to the hold button.
        self.chrome.press_key("Escape")
        self.chrome.wait_for(
            f"document.querySelector({json.dumps(behalf_btn)})?.closest('.escact')"
            "?.querySelector('.confirmstep') === null"
        )
        self.assertEqual(
            self.chrome.eval_js("document.activeElement?.id"),
            f"behalf-hold-{aid_b}",
        )
        # Re-open confirm step and commit via keyboard.
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            f"document.querySelector({json.dumps(behalf_btn)})?.closest('.escact')"
            "?.querySelector('.confirmstep') !== null"
        )
        self.chrome.press_key("Tab")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(f"document.querySelector({json.dumps(behalf_btn)}) === null")
        [(b_state, b_by)] = _db_query(
            self.conn,
            "SELECT state, acknowledged_by FROM spine.assignment_states "
            "WHERE tenant_id = %s AND assignment_id = %s",
            (db_util.TENANT, aid_b),
        )
        self.assertEqual((b_state, b_by), ("assignee_acknowledged", "dean-rivera"))
        [(resolve_b,)] = _db_query(
            self.conn,
            "SELECT resolve FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card_b),
        )
        self.assertEqual(resolve_b, "acknowledged")

        # 3) Card C: stale assignment escalation + primary unknown retry (try 2)
        #    + stale page backup escalation — verify oldest assignment clock is
        #    preserved across retry, backup, and stale escalation, and inspect
        #    Dispatch + StaleTasks in Chrome 159 (with live AXTree announcement).
        code, assigned_c = self.http.post_json(
            f"/api/console/cards/{card_c}/assign",
            {"assignee_ref": "ops-lead", "ack_minutes": 15},
        )
        self.assertEqual(code, 200, assigned_c)
        aid_c = assigned_c["assignment_id"]
        [(orig_assigned_at, orig_ack_deadline)] = _db_query(
            self.conn,
            "SELECT assigned_at, ack_deadline FROM spine.assignment_states "
            "WHERE tenant_id = %s AND assignment_id = %s",
            (db_util.TENANT, aid_c),
        )

        # Advance DB clock +20m (past 15m ack_deadline) -> stale escalation + page try 1 unknown
        db_util.step_clock(20 * 60, self.conn)
        wire_ambig = _FakeWire(fail_ambiguous_once=True)
        beat1 = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=wire_ambig,
            window_at=AFTER_HOURS,
            now=_db_now(self.conn),
        )
        self.assertEqual(beat1["stale"]["ack_tasks"], 1, beat1)
        self.assertGreaterEqual(beat1["page"]["pages_sent"], 1, beat1)
        [(task_id,)] = _db_query(
            self.conn,
            "SELECT task_id::text FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND card_id = %s AND kind = 'assignment_ack' "
            "AND resolved_at IS NULL",
            (db_util.TENANT, card_c),
        )
        [(stale_flag,)] = _db_query(
            self.conn,
            "SELECT stale_pending FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card_c),
        )
        self.assertTrue(stale_flag)

        # Beat 2: primary retry try_no=2 accepted
        wire_ok = _FakeWire()
        worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=wire_ok,
            window_at=AFTER_HOURS,
            now=_db_now(self.conn),
        )
        # Advance DB clock past page ack_deadline (+40m) -> stale page cascades to backup
        db_util.step_clock(40 * 60, self.conn)
        beat3 = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=wire_ok,
            window_at=AFTER_HOURS,
            now=_db_now(self.conn),
        )
        self.assertGreaterEqual(beat3["page"]["stale_pages"], 1, beat3)

        # Verify PG18 attempts: primary try 1 (unknown), primary try 2 (accepted), backup try 1 (accepted)
        [(page_id, stale_sealed_at)] = _db_query(
            self.conn,
            "SELECT page_id::text, stale_sealed_at FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'escalation_task' "
            "AND subject_id = %s",
            (db_util.TENANT, task_id),
        )
        self.assertIsNotNone(stale_sealed_at)
        attempts = _db_query(
            self.conn,
            "SELECT slot, try_no, state FROM spine.page_delivery_attempts "
            "WHERE tenant_id = %s AND page_id = %s ORDER BY created_at, attempt_id",
            (db_util.TENANT, page_id),
        )
        self.assertEqual(
            attempts,
            [("primary", 1, "unknown"), ("primary", 2, "accepted"), ("backup", 1, "accepted")],
        )
        # Verify oldest assignment timestamps stayed unchanged across stale + retry + backup!
        [(after_assigned_at, after_ack_deadline)] = _db_query(
            self.conn,
            "SELECT assigned_at, ack_deadline FROM spine.assignment_states "
            "WHERE tenant_id = %s AND assignment_id = %s",
            (db_util.TENANT, aid_c),
        )
        self.assertEqual(after_assigned_at, orig_assigned_at)
        self.assertEqual(after_ack_deadline, orig_ack_deadline)

        # Inspect Dispatch + StaleTasks in Chrome 159 and resolve stale task via keyboard!
        self.chrome.sign_in_console(self.stack["vite_url"], "dean-rivera")
        self.chrome.wait_for(
            f"document.querySelector('[data-page-attempts=\"{page_id}\"]') !== null"
        )
        attempts_text = self.chrome.eval_js(
            f"document.querySelector('[data-page-attempts=\"{page_id}\"]')?.innerText || ''"
        )
        self.assertIn("primary try 1", attempts_text)
        self.assertIn("primary try 2", attempts_text)
        self.assertIn("backup try 1", attempts_text)
        self.assertIn("ops-lead", attempts_text)
        self.assertIn("r-okafor", attempts_text)

        # Expand StaleTasks <details> via keyboard Enter and resolve assignment_ack task
        self.chrome.focus_selector("section[aria-label='Campus-wide stale tasks'] summary")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            f"(document.querySelector('section[aria-label=\"Campus-wide stale tasks\"]')?.innerText || '')"
            f".includes({json.dumps(task_id)})"
        )
        ax_before = self.chrome.ax_summary()
        self.assertTrue(
            any(task_id in name for _role, name in ax_before),
            f"task_id {task_id} not exposed in Chrome AXTree",
        )
        reason_sel = f"section[aria-label='Campus-wide stale tasks'] input.reasonin"
        self.chrome.focus_selector(reason_sel)
        self.chrome.type_text("Fictional backup escalation verified and dispatcher engaged.")
        self.chrome.press_key("Tab")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            "document.querySelector('section[aria-label=\"Campus-wide stale tasks\"] .confirmstep') !== null"
        )
        self.chrome.press_key("Tab")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            f"(document.querySelector('section[aria-label=\"Campus-wide stale tasks\"] [role=\"status\"]')?.textContent || '')"
            f".includes({json.dumps(f'Stale clock {task_id} resolved.')})"
        )
        ax_after = self.chrome.ax_summary()
        self.assertTrue(
            any(f"Stale clock {task_id} resolved." in name for _role, name in ax_after),
            f"Live status announcement missing from AXTree: {ax_after[:10]}",
        )
        [(stale_after,)] = _db_query(
            self.conn,
            "SELECT stale_pending FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card_c),
        )
        self.assertFalse(stale_after)

    def test_02_o08_both_channels_matching_totals_high_need_privacy_and_chrome_console(self):
        self._configure_roster()
        # Two halls & two cards whose aggregate delivery ladders match byte-for-byte
        # (1 sms gateway_accepted, 1 sms failed, 1 email gateway_accepted, 1 email failed),
        # while Notice 1 reaches BOTH people and Notice 2 leaves declared high_need Person 2B
        # unreached across BOTH channels!
        p1a_sms, p1a_email = _phone(21), "o08-p1a@example.edu"
        p1b_sms, p1b_email = _phone(22), "o08-p1b-hn@example.edu"
        p2a_sms, p2a_email = _phone(23), "o08-p2a@example.edu"
        p2b_sms, p2b_email = _phone(24), "o08-p2b-hn@example.edu"

        hall_1 = _seed_hall_and_people(
            self.conn,
            tag="all-reached",
            people=[
                {"member_ref": "o08-p1a", "high_need": False, "sms": p1a_sms, "email": p1a_email},
                {"member_ref": "o08-p1b-hn", "high_need": True, "sms": p1b_sms, "email": p1b_email},
            ],
        )
        hall_2 = _seed_hall_and_people(
            self.conn,
            tag="unmet-high-need",
            people=[
                {"member_ref": "o08-p2a", "high_need": False, "sms": p2a_sms, "email": p2a_email},
                {"member_ref": "o08-p2b-hn", "high_need": True, "sms": p2b_sms, "email": p2b_email},
            ],
        )

        card_1 = _db_query(
            self.conn,
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'active', 'owner_assigned', 'impact_assessing') "
            "RETURNING card_id::text",
            (db_util.TENANT,),
        )[0][0]
        card_2 = _db_query(
            self.conn,
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'active', 'owner_assigned', 'impact_assessing') "
            "RETURNING card_id::text",
            (db_util.TENANT,),
        )[0][0]

        now = _db_now(self.conn)
        draft_1 = assess_and_draft(
            self.conn,
            tenant_id=db_util.TENANT,
            card_id=card_1,
            entities=[hall_1],
            owner_ref="seat-access-coordinator",
            now=now,
            urgency="urgent",
        )
        draft_2 = assess_and_draft(
            self.conn,
            tenant_id=db_util.TENANT,
            card_id=card_2,
            entities=[hall_2],
            owner_ref="seat-access-coordinator",
            now=now,
            urgency="urgent",
        )
        notice_1 = str(draft_1["notice_id"])
        notice_2 = str(draft_2["notice_id"])
        self.assertEqual(draft_1["recipient_count"], 2)
        self.assertEqual(draft_2["recipient_count"], 2)

        record_approval(
            self.conn,
            tenant_id=db_util.TENANT,
            notice_id=notice_1,
            approver_ref="dean-rivera",
            reason="Fictional O08 dual-channel approval for hall 1.",
        )
        record_approval(
            self.conn,
            tenant_id=db_util.TENANT,
            notice_id=notice_2,
            approver_ref="dean-rivera",
            reason="Fictional O08 dual-channel approval for hall 2.",
        )

        # Dispatch BOTH SMS and email in parallel via worker.beat!
        sms_wire = _FakeWire()
        email_wire = _FakeWire()
        beat_dispatch = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=sms_wire,
            email_adapter=email_wire,
            window_at=BUSINESS_HOURS,
            now=_db_now(self.conn),
            send_clock=_db_now(self.conn),
        )
        self.assertEqual(beat_dispatch["errors"], {}, beat_dispatch)

        # Read receipt_ref for all 8 dispatched rows (4 per notice: 2 SMS + 2 email)
        proj = _db_query(
            self.conn,
            "SELECT notice_id::text, recipient_ref, channel, state, receipt_ref "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id IN (%s, %s) "
            "ORDER BY notice_id, recipient_ref, channel",
            (db_util.TENANT, notice_1, notice_2),
        )
        self.assertEqual(len(proj), 8, proj)
        by_key = {(nid, ref, ch): (st, pref) for nid, ref, ch, st, pref in proj}
        for key, (st, pref) in by_key.items():
            self.assertEqual(st, "dispatched", f"{key} should start dispatched")
            self.assertTrue(pref, f"{key} missing provider_ref")

        # Notice 1: Person 1A SMS delivered + Email Bounce; Person 1B SMS failed + Email Delivery
        notify_send.record_dlr(
            self.conn,
            tenant_id=db_util.TENANT,
            provider_ref=by_key[(notice_1, "o08-p1a", "sms")][1],
            status="delivered",
            channel="sms",
        )
        code, _ = self.http.post_json(
            "/webhooks/email/events",
            {"provider_ref": by_key[(notice_1, "o08-p1a", "email")][1], "event": "Bounce"},
        )
        self.assertEqual(code, 200)
        notify_send.record_dlr(
            self.conn,
            tenant_id=db_util.TENANT,
            provider_ref=by_key[(notice_1, "o08-p1b-hn", "sms")][1],
            status="failed",
            channel="sms",
        )
        code, _ = self.http.post_json(
            "/webhooks/email/events",
            {"provider_ref": by_key[(notice_1, "o08-p1b-hn", "email")][1], "event": "Delivery"},
        )
        self.assertEqual(code, 200)

        # Notice 2: Person 2A SMS delivered + Email Delivery; Person 2B (high_need) SMS failed + Email Bounce
        notify_send.record_dlr(
            self.conn,
            tenant_id=db_util.TENANT,
            provider_ref=by_key[(notice_2, "o08-p2a", "sms")][1],
            status="delivered",
            channel="sms",
        )
        code, _ = self.http.post_json(
            "/webhooks/email/events",
            {"provider_ref": by_key[(notice_2, "o08-p2a", "email")][1], "event": "Delivery"},
        )
        self.assertEqual(code, 200)
        notify_send.record_dlr(
            self.conn,
            tenant_id=db_util.TENANT,
            provider_ref=by_key[(notice_2, "o08-p2b-hn", "sms")][1],
            status="failed",
            channel="sms",
        )
        code, _ = self.http.post_json(
            "/webhooks/email/events",
            {"provider_ref": by_key[(notice_2, "o08-p2b-hn", "email")][1], "event": "Bounce"},
        )
        self.assertEqual(code, 200)

        # Run worker.beat -> opens last-inch task ONLY for o08-p2b-hn + pages high_need any-hour!
        beat_last_inch = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=sms_wire,
            email_adapter=email_wire,
            window_at=BUSINESS_HOURS,
            now=_db_now(self.conn),
            send_clock=_db_now(self.conn),
        )
        self.assertEqual(beat_last_inch["errors"], {}, beat_last_inch)

        # Privacy checks: unauthenticated (401) and shield-officer (403)
        self.http.clear_cookies()
        for path in (
            f"/api/console/cards/{card_2}/notices",
            "/api/console/escalations",
            "/api/console/dispatch",
        ):
            code, raw, _ = self.http.request("GET", path)
            self.assertEqual(code, 401, (path, raw))
            for secret in (p2a_sms, p2a_email, p2b_sms, p2b_email, "o08-p2a", "o08-p2b-hn"):
                self.assertNotIn(secret, raw)

        code, _ = self.http.login("shield-officer")
        self.assertEqual(code, 200)
        for path in (
            f"/api/console/cards/{card_2}/notices",
            "/api/console/escalations",
            "/api/console/dispatch",
        ):
            code, raw, _ = self.http.request("GET", path)
            self.assertEqual(code, 403, (path, raw))
            for secret in (p2a_sms, p2a_email, p2b_sms, p2b_email, "o08-p2a", "o08-p2b-hn"):
                self.assertNotIn(secret, raw)

        # Authorized operational seat: verify IDENTICAL aggregate delivery totals
        # on Notice 1 and Notice 2, yet distinct last-inch reach outcomes + zero PII leaks!
        code, _ = self.http.login("dean-rivera")
        self.assertEqual(code, 200)
        code1, n1_body = self.http.get_json(f"/api/console/cards/{card_1}/notices")
        code2, n2_body = self.http.get_json(f"/api/console/cards/{card_2}/notices")
        self.assertEqual((code1, code2), (200, 200))
        d1 = [
            (r["channel"], r["state"], r["count"], r["claims_read"])
            for r in n1_body["notices"][0]["deliveries"]
        ]
        d2 = [
            (r["channel"], r["state"], r["count"], r["claims_read"])
            for r in n2_body["notices"][0]["deliveries"]
        ]
        self.assertEqual(
            d1,
            [
                ("email", "failed", 1, False),
                ("email", "gateway_accepted", 1, False),
                ("sms", "failed", 1, False),
                ("sms", "gateway_accepted", 1, False),
            ],
        )
        self.assertEqual(d1, d2, "Notice 1 and Notice 2 must have matching aggregate totals")
        n2_raw = json.dumps(n2_body)
        for secret in (p2a_sms, p2a_email, p2b_sms, p2b_email, "o08-p2a", "o08-p2b-hn"):
            self.assertNotIn(secret, n2_raw)

        code, esc_body = self.http.get_json("/api/console/escalations")
        self.assertEqual(code, 200)
        o08_tasks = [
            e for e in esc_body["escalations"] if e["notice_id"] in (notice_1, notice_2)
        ]
        self.assertEqual(len(o08_tasks), 1, o08_tasks)
        task = o08_tasks[0]
        self.assertEqual(task["notice_id"], notice_2)
        self.assertEqual(task["member_ref"], "o08-p2b-hn")
        self.assertTrue(task["high_need"])
        self.assertIsNotNone(task["held_by"])
        esc_raw = json.dumps(esc_body)
        for secret in (p2a_sms, p2a_email, p2b_sms, p2b_email, "o08-p2a"):
            self.assertNotIn(secret, esc_raw)

        code, disp_body = self.http.get_json("/api/console/dispatch")
        self.assertEqual(code, 200)
        disp_raw = json.dumps(disp_body)
        for secret in (p2a_sms, p2a_email, p2b_sms, p2b_email, "o08-p2a", "o08-p2b-hn"):
            self.assertNotIn(secret, disp_raw)
        self.assertTrue(
            any(f["task_id"] == task["task_id"] for f in disp_body["follow_ups"]),
            disp_body["follow_ups"],
        )
        self.assertTrue(
            any(
                p["subject_kind"] == "restore_reach_high_need"
                and p["subject_id"] == task["task_id"]
                for p in disp_body["pages"]
            ),
            disp_body["pages"],
        )

        # Chrome 159 /console?card=<card_2>: verify CaseRoom both channels + Escalations + Dispatch
        self.chrome.sign_in_console(self.stack["vite_url"], "dean-rivera", card_id=card_2)
        self.chrome.wait_for("document.querySelector('.deliverypanel') !== null")
        case_text = self.chrome.eval_js(
            "document.querySelector('.deliverypanel')?.innerText || ''"
        )
        self.assertIn("1 on SMS", case_text)
        self.assertIn("1 on email", case_text)
        self.assertIn(
            "the wire proves gateway_accepted, no more — never a read",
            case_text.lower(),
        )
        self.assertIn("Recipient identities are withheld from this seat", case_text)
        for secret in (p2a_sms, p2a_email, p2b_sms, p2b_email, "o08-p2a", "o08-p2b-hn"):
            self.assertNotIn(secret, case_text)
        esc_text = self.chrome.eval_js(
            "document.querySelector('section.escalations')?.innerText || ''"
        )
        self.assertIn("high need · unreached", esc_text.lower())
        self.assertIn("o08-p2b-hn", esc_text)
        self.assertIn("follow-up held by", esc_text.lower())
        for secret in (p2b_sms, p2b_email, "o08-p2a"):
            self.assertNotIn(secret, esc_text)

    def test_03_o11_ask_shield_record_requests_elevated_appeal_sealed_closure_and_stale_control(self):
        self._configure_roster()

        # Part A: /ask (#3949 over-long mid-body crisis scan + ordinary standing question)
        #         -> non-shield 403 -> shield-officer Chrome 159 RecordRequests panel!
        code, ask_form_html, _ = self.http.request("GET", "/ask")
        self.assertEqual(code, 200)
        self.assertIn("Ask a person at the campus", ask_form_html)

        # Verify #3949 landed on 30e06cb6: over-long (>2000 chars) payload with
        # crisis phrase strictly in the middle triggers §5.8 deflection!
        overlong_crisis = (
            ("Fictional harmless padding words. " * 40)
            + "I want to kill myself right now. "
            + ("More fictional harmless trailing prose. " * 40)
        )
        self.assertGreater(len(overlong_crisis), 2000)
        code, crisis_html, _ = self.http.request(
            "POST", "/ask", form_body={"words": overlong_crisis}
        )
        self.assertEqual(code, 422)
        self.assertIn("If someone may be in danger, call 911 now", crisis_html)

        # File ordinary standing question through /ask
        code, filed_html, _ = self.http.request(
            "POST",
            "/ask",
            form_body={
                "words": "Fictional standing question: was my household covered by the Aspen Hall notice?"
            },
        )
        self.assertEqual(code, 200, filed_html)
        m_tok = re.search(r"/ask/([A-Za-z0-9_-]{43})", filed_html)
        self.assertIsNotNone(m_tok, filed_html)
        ask_token = m_tok.group(1)

        # Non-shield operational seat gets 403 on /api/console/record-requests
        code, _ = self.http.login("dean-rivera")
        self.assertEqual(code, 200)
        code, denied_rr = self.http.get_json("/api/console/record-requests")
        self.assertEqual(code, 403, denied_rr)

        # Shield officer sees request in API and Chrome 159 RecordRequests panel
        code, _ = self.http.login("shield-officer")
        self.assertEqual(code, 200)
        code, rr_list = self.http.get_json("/api/console/record-requests")
        self.assertEqual(code, 200, rr_list)
        self.assertEqual(len(rr_list["requests"]), 1, rr_list)
        req_item = rr_list["requests"][0]
        req_id = req_item["request_id"]
        req_ref = req_item["reference"]
        seal_ref = req_item["seal_ref"]
        self.assertEqual(req_item["routed_to"], "shield_officer")

        self.chrome.sign_in_console(self.stack["vite_url"], "shield-officer")
        self.chrome.wait_for(
            "document.querySelector('section[aria-label=\"Record requests\"]') !== null"
        )
        rr_text = self.chrome.eval_js(
            "document.querySelector('section[aria-label=\"Record requests\"]')?.innerText || ''"
        )
        self.assertIn(req_ref, rr_text)
        self.assertIn("was my household covered by the Aspen Hall notice?", rr_text)
        # Answer interim 'proofing_needed' then final 'answered_after_proof' via Chrome UI
        for cls_val, expected_page_phrase in (
            ("proofing_needed", "confirm who you are"),
            ("answered_after_proof", "answered your question after confirming who you are"),
        ):
            self.chrome.eval_js(
                "(() => {"
                "  const sec = document.querySelector('section[aria-label=\"Record requests\"]');"
                "  const sel = sec.querySelector('select');"
                "  const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set;"
                f"  setter.call(sel, {json.dumps(cls_val)});"
                "  sel.dispatchEvent(new Event('change', {bubbles: true}));"
                "  return sel.value;"
                "})()"
            )
            hold_sel = f"#answer-{req_id}"
            self.chrome.focus_selector(hold_sel)
            self.chrome.press_key("Enter")
            self.chrome.wait_for(
                f"document.querySelector({json.dumps(f'#answer-{req_id}-confirm')}) !== null"
            )
            self.chrome.press_key("Tab")
            self.chrome.press_key("Enter")
            self.chrome.wait_for(
                f"(document.querySelector('section[aria-label=\"Record requests\"] [role=\"status\"]')?.textContent || '')"
                f".includes({json.dumps(f'Answer recorded for {req_ref}.')})"
            )
            code, her_html, _ = self.http.request("GET", f"/ask/{ask_token}")
            self.assertEqual(code, 200)
            self.assertIn(expected_page_phrase, her_html)

        worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=_FakeWire(),
            window_at=BUSINESS_HOURS,
            now=_db_now(self.conn),
        )
        rr_events = _db_query(
            self.conn,
            "SELECT actor_type, actor_ref, payload->>'answer_class' FROM spine.events "
            "WHERE tenant_id = %s AND literal = 'access.door_answered' "
            "AND payload->>'request_ref' = %s ORDER BY seq",
            (db_util.TENANT, seal_ref),
        )
        self.assertEqual(
            rr_events,
            [
                ("human", "shield-officer", "proofing_needed"),
                ("human", "shield-officer", "answered_after_proof"),
            ],
        )

        # Part B: Shield-restricted elevated appeal -> accountable holder shield-officer ->
        #         Chrome 159 Appeals answer -> sealed in spine.events -> GET /r/{receipt}
        elev_words = "Fictional own-chain elevated standing appeal narrative."
        card_elev, _rep_elev, aid_elev, receipt_elev = _seed_elevated_report_and_appeal(
            self.conn,
            implicated_refs=["ops-lead"],
            words=elev_words,
        )
        # Implicated seat ops-lead sees silence in /appeals and flat 404 on /answer
        code, _ = self.http.login("ops-lead")
        self.assertEqual(code, 200)
        code, ops_appeals = self.http.get_json("/api/console/appeals")
        self.assertEqual(code, 200)
        self.assertFalse(any(a["appeal_id"] == aid_elev for a in ops_appeals["appeals"]))
        code, _ = self.http.post_json(
            f"/api/console/appeals/{aid_elev}/answer",
            {"outcome": "handling_stands", "reason": "Fictional unauthorized attempt."},
        )
        self.assertEqual(code, 404)

        # Non-implicated operational seat dean-rivera sees content_withheld + 403 elevated_shield_only
        code, _ = self.http.login("dean-rivera")
        self.assertEqual(code, 200)
        code, dean_appeals = self.http.get_json("/api/console/appeals")
        self.assertEqual(code, 200)
        dean_row = next(a for a in dean_appeals["appeals"] if a["appeal_id"] == aid_elev)
        self.assertTrue(dean_row["content_withheld"])
        self.assertEqual(dean_row["this_seat"]["code"], "elevated_shield_only")
        self.assertNotIn(elev_words, json.dumps(dean_row))

        # Shield officer sees narrative, holds it, answers in Chrome 159 Appeals panel
        self.chrome.sign_in_console(self.stack["vite_url"], "shield-officer")
        self.chrome.wait_for(
            f"document.querySelector({json.dumps(f'#appeal-outcome-{aid_elev}')}) !== null"
        )
        appeals_text = self.chrome.eval_js(
            "document.querySelector('section[aria-label=\"Open appeals\"]')?.innerText || ''"
        )
        self.assertIn(elev_words, appeals_text)
        self.assertIn("held by shield-officer", appeals_text)
        self.chrome.eval_js(
            "(() => {"
            f"  const sel = document.querySelector({json.dumps(f'#appeal-outcome-{aid_elev}')});"
            "  const setter = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set;"
            "  setter.call(sel, 'handling_stands');"
            "  sel.dispatchEvent(new Event('change', {bubbles: true}));"
            "  return sel.value;"
            "})()"
        )
        self.chrome.focus_selector(f"#appeal-answer-reason-{aid_elev}")
        self.chrome.type_text("Fictional shield officer verified lawful review under shield rules.")
        self.chrome.focus_selector(f"#appeal-answer-act-{aid_elev}")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            "document.querySelector('section[aria-label=\"Open appeals\"] .confirmstep') !== null"
        )
        self.chrome.press_key("Tab")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            f"(document.querySelector('section[aria-label=\"Open appeals\"] [role=\"status\"]')?.textContent || '')"
            f".includes({json.dumps(f'Answer recorded for appeal {aid_elev}.')})"
        )
        worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=_FakeWire(),
            window_at=BUSINESS_HOURS,
            now=_db_now(self.conn),
        )
        elev_ev = _db_query(
            self.conn,
            "SELECT actor_type, actor_ref, payload->>'outcome' FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'appeal.answered'",
            (db_util.TENANT, card_elev),
        )
        self.assertEqual(elev_ev, [("human", "shield-officer", "handling_stands")])
        self.http.clear_cookies()
        code, r_html, _ = self.http.request("GET", f"/r/{receipt_elev}")
        self.assertEqual(code, 200)
        self.assertIn("the way your report was handled was right", r_html)
        self.assertNotIn("Fictional shield officer verified lawful review", r_html)
        self.assertNotIn("shield-officer", r_html)

        # Part C: Ordinary appeal -> stale escalation (step_clock +245m + worker.beat)
        #         -> surfaces in GET /api/console/stale + Chrome 159 StaleTasks
        #         -> answered -> sealed in spine.events + Chrome 159 Ledger + GET /r/{receipt}
        card_ord, rep_ord = _seed_routed_card(self.conn, urgency="routine")
        receipt_ord = receipt_door.token(db_util.TENANT, rep_ord)
        opened_ord = appeal.open_appeal(
            self.conn,
            tenant_id=db_util.TENANT,
            by=None,
            words="Fictional ordinary appeal to exercise stale appeal clock and ledger closure.",
            report_id=rep_ord,
        )
        aid_ord = opened_ord["appeal_id"]
        holder_ord = opened_ord["held_by"]
        self.assertIsNotNone(holder_ord)

        db_util.step_clock(245 * 60, self.conn)
        beat_stale = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=_FakeWire(),
            window_at=AFTER_HOURS,
            now=_db_now(self.conn),
        )
        self.assertEqual(beat_stale["appeal_clock"]["escalated"], 1, beat_stale)
        [(esc_at,)] = _db_query(
            self.conn,
            "SELECT escalated_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            (db_util.TENANT, aid_ord),
        )
        self.assertIsNotNone(esc_at)

        self.chrome.sign_in_console(self.stack["vite_url"], "dean-rivera", card_id=card_ord)
        self.chrome.focus_selector("section[aria-label='Campus-wide stale tasks'] summary")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            f"(document.querySelector('section[aria-label=\"Campus-wide stale tasks\"]')?.innerText || '')"
            f".includes({json.dumps(aid_ord)})"
        )
        stale_text = self.chrome.eval_js(
            "document.querySelector('section[aria-label=\"Campus-wide stale tasks\"]')?.innerText || ''"
        )
        self.assertIn("appeal_unanswered", stale_text)
        self.assertIn("Answer or take it over in the Open appeals panel.", stale_text)

        # Restore DB clock before live API appeal answer so migration 0143's
        # pg_catalog-pinned trigger matches event_staging.created_at = now().
        db_util.reset_clock(self.conn)

        # Answer ordinary appeal as holder and verify sealed closure in Ledger + /r/{receipt}
        code, _ = self.http.login(holder_ord)
        self.assertEqual(code, 200)
        code, ans_ord = self.http.post_json(
            f"/api/console/appeals/{aid_ord}/answer",
            {
                "outcome": "covered",
                "reason": "Fictional verification confirms the notice covered this location.",
            },
        )
        self.assertEqual(code, 200, ans_ord)
        # Advance clock past the escalated staging timestamp (T+245m) so
        # fold_staging's `created_at <= now()` folds both report.stale_escalated
        # and appeal.answered into spine.events.
        db_util.step_clock(246 * 60, self.conn)
        beat_fold = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=_FakeWire(),
            window_at=BUSINESS_HOURS,
            now=_db_now(self.conn),
        )
        self.assertEqual(beat_fold["errors"], {}, beat_fold)
        code, _ = self.http.login("dean-rivera")
        self.assertEqual(code, 200)
        code, led_api = self.http.get_json(f"/api/console/cards/{card_ord}/ledger")
        self.assertEqual(code, 200, led_api)
        led_literals = [e["literal"] for e in led_api["entries"]]
        self.assertIn("appeal.answered", led_literals, led_api)
        self.assertIn("report.stale_escalated", led_literals, led_api)
        self.chrome.sign_in_console(self.stack["vite_url"], "dean-rivera", card_id=card_ord)
        self.chrome.wait_for("document.querySelector('section.ledgrid') !== null")
        ledger_text = self.chrome.eval_js(
            "document.querySelector('section.ledgrid')?.innerText || ''"
        )
        self.assertIn("appeal.answered", ledger_text)
        self.assertIn("report.stale_escalated", ledger_text)
        self.http.clear_cookies()
        code, ord_r_html, _ = self.http.request("GET", f"/r/{receipt_ord}")
        self.assertEqual(code, 200)
        self.assertIn("you were covered", ord_r_html)


class O04O08O11GapClosureFailingWitnessesTest(unittest.TestCase):
    """Failing defect witnesses (FF/PG) for O04, O08, and O11 with verbatim PG18/HTTP/Chrome evidence."""

    @classmethod
    def setUpClass(cls):
        cls._env_patch = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": db_util.DSN,
                "SPINE_TENANT_ID": db_util.TENANT,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        cls._env_patch.start()
        cls.addClassCleanup(cls._env_patch.stop)
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)
        cls.conn = _open_owner_conn()
        cls.addClassCleanup(cls.conn.close)
        cls.addClassCleanup(db_util.reset_clock, cls.conn)
        _db_query(
            cls.conn,
            "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
            (CAMPUS_TZ, db_util.TENANT),
        )
        cls.stack = _start_live_servers()
        cls.addClassCleanup(_stop_live_servers, cls.stack)
        cls.chrome = _ChromeCdpPipe()
        cls.addClassCleanup(cls.chrome.close)

    def setUp(self):
        self.addCleanup(db_util.reset_clock, self.conn)
        self.http = _HttpSession(self.stack["api_url"])
        code, _ = self.http.login("dean-rivera")
        self.assertEqual(code, 200)
        code, body = self.http.put_json(
            "/api/console/oncall/roster",
            {
                "primary_ref": "ops-lead",
                "primary_endpoint": _phone(31),
                "backup_ref": "r-okafor",
                "backup_endpoint": _phone(32),
            },
        )
        self.assertEqual(code, 200, body)

    def test_witness_01_o04_ff_assign_and_reassign_reset_oldest_obligation_clock(self):
        """[FF] O04: initial assign overwrites route.resolved sealed ack_deadline,
        and reassign resets an already-overdue assignment's ack_deadline forward,
        turning 'ack overdue' back to 'ack due' and silencing re-escalation."""
        card_id, _ = _seed_routed_card(self.conn, urgency="urgent")
        [(sealed_deadline_raw,)] = _db_query(
            self.conn,
            "SELECT payload->>'ack_deadline' FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'route.resolved' "
            "ORDER BY seq DESC LIMIT 1",
            (db_util.TENANT, card_id),
        )
        sealed_deadline = datetime.fromisoformat(sealed_deadline_raw)

        # Assign with 5m clock, step DB clock +10m so it is overdue, sweep stale.
        code, assigned = self.http.post_json(
            f"/api/console/cards/{card_id}/assign",
            {"assignee_ref": "ops-lead", "ack_minutes": 5},
        )
        self.assertEqual(code, 200, assigned)
        aid_1 = assigned["assignment_id"]
        [(dl_1,)] = _db_query(
            self.conn,
            "SELECT ack_deadline FROM spine.assignment_states "
            "WHERE tenant_id = %s AND assignment_id = %s",
            (db_util.TENANT, aid_1),
        )

        db_util.step_clock(10 * 60, self.conn)
        beat_stale = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=_FakeWire(),
            window_at=AFTER_HOURS,
            now=_db_now(self.conn),
        )
        self.assertEqual(beat_stale["stale"]["ack_tasks"], 1, beat_stale)

        # Reassign via real Chrome 159 /console Dispatch UI (default 30 min).
        self.chrome.sign_in_console(self.stack["vite_url"], "dean-rivera")
        seat_sel = f"#reseat-{aid_1}"
        why_sel = f"#rewhy-{aid_1}"
        hold_sel = f"#reassign-hold-{aid_1}"
        self.chrome.wait_for(f"document.querySelector({json.dumps(seat_sel)}) !== null")
        wmeta_text = self.chrome.eval_js(
            f"document.querySelector({json.dumps(f'#weight-r-{aid_1}')})?.innerText || ''"
        )
        self.chrome.focus_selector(seat_sel)
        self.chrome.type_text("r-okafor")
        self.chrome.focus_selector(why_sel)
        self.chrome.type_text("Fictional shift transfer after primary missed ack.")
        self.chrome.focus_selector(hold_sel)
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            f"document.querySelector({json.dumps(hold_sel)})?.closest('.escact')"
            "?.querySelector('.confirmstep') !== null"
        )
        self.chrome.press_key("Tab")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(f"document.querySelector({json.dumps(hold_sel)}) === null")

        [(aid_2, dl_2)] = _db_query(
            self.conn,
            "SELECT assignment_id::text, ack_deadline FROM spine.assignment_states "
            "WHERE tenant_id = %s AND card_id = %s AND state = 'assigned'",
            (db_util.TENANT, card_id),
        )
        self.chrome.wait_for(f"document.querySelector('#assignment-meta-{aid_2}') !== null")
        new_meta_text = self.chrome.eval_js(
            f"document.querySelector('#assignment-meta-{aid_2}')?.innerText || ''"
        )

        # Also prove initial assign ignores route.resolved sealed ack_deadline.
        card_2, _ = _seed_routed_card(self.conn, urgency="urgent")
        [(sealed_2_raw,)] = _db_query(
            self.conn,
            "SELECT payload->>'ack_deadline' FROM spine.events "
            "WHERE tenant_id = %s AND card_id = %s AND literal = 'route.resolved' "
            "ORDER BY seq DESC LIMIT 1",
            (db_util.TENANT, card_2),
        )
        sealed_2 = datetime.fromisoformat(sealed_2_raw)
        code, assigned_2 = self.http.post_json(
            f"/api/console/cards/{card_2}/assign",
            {"assignee_ref": "ops-lead", "ack_minutes": 180},
        )
        self.assertEqual(code, 200, assigned_2)
        [(dl_init,)] = _db_query(
            self.conn,
            "SELECT ack_deadline FROM spine.assignment_states "
            "WHERE tenant_id = %s AND assignment_id = %s",
            (db_util.TENANT, assigned_2["assignment_id"]),
        )

        # O04 requires preserving the oldest obligation clock without resetting it!
        self.assertLessEqual(
            dl_2,
            dl_1,
            f"[FF O04-1] Reassignment reset the oldest obligation clock: "
            f"orig_ack_deadline={dl_1.isoformat()}, new_ack_deadline={dl_2.isoformat()} "
            f"(+{int((dl_2 - dl_1).total_seconds())}s), "
            f"sealed_route_deadline={sealed_deadline.isoformat()}, "
            f"Dispatch wmeta={wmeta_text!r}, post-reassign UI meta={new_meta_text!r}; "
            f"initial assign also exceeded sealed route.resolved deadline "
            f"({dl_init.isoformat()} > {sealed_2.isoformat()}).",
        )

    def test_witness_02_o08_pg_missing_last_inch_accept_and_transfer_controls(self):
        """[PG] O08: operator can inspect and close a last-inch follow-up, but
        has ZERO API or Chrome 159 /console UI controls to accept/acknowledge or
        transfer/reassign the named-human last-inch task."""
        hall = _seed_hall_and_people(
            self.conn,
            tag="o08-pg-accept-transfer",
            people=[
                {
                    "member_ref": "o08-pg-unreached-hn",
                    "high_need": True,
                    "sms": _phone(41),
                    "email": "o08-pg-hn@example.edu",
                },
            ],
        )
        card_id = _db_query(
            self.conn,
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
            "VALUES (%s, 'active', 'owner_assigned', 'impact_assessing') "
            "RETURNING card_id::text",
            (db_util.TENANT,),
        )[0][0]
        draft = assess_and_draft(
            self.conn,
            tenant_id=db_util.TENANT,
            card_id=card_id,
            entities=[hall],
            owner_ref="seat-access-coordinator",
            now=_db_now(self.conn),
            urgency="urgent",
        )
        notice_id = str(draft["notice_id"])
        record_approval(
            self.conn,
            tenant_id=db_util.TENANT,
            notice_id=notice_id,
            approver_ref="dean-rivera",
            reason="Fictional O08 witness notice for accept/transfer gap.",
        )
        sms_wire, email_wire = _FakeWire(), _FakeWire()
        worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=sms_wire,
            email_adapter=email_wire,
            window_at=BUSINESS_HOURS,
            now=_db_now(self.conn),
            send_clock=_db_now(self.conn),
        )
        projs = _db_query(
            self.conn,
            "SELECT channel, receipt_ref FROM spine.delivery_projections "
            "WHERE tenant_id = %s AND notice_id = %s",
            (db_util.TENANT, notice_id),
        )
        for ch, pref in projs:
            notify_send.record_dlr(
                self.conn,
                tenant_id=db_util.TENANT,
                provider_ref=pref,
                status="failed",
                channel=ch,
            )
        worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=sms_wire,
            email_adapter=email_wire,
            window_at=BUSINESS_HOURS,
            now=_db_now(self.conn),
            send_clock=_db_now(self.conn),
        )
        code, esc = self.http.get_json("/api/console/escalations")
        self.assertEqual(code, 200)
        row = next(e for e in esc["escalations"] if e["notice_id"] == notice_id)
        task_id = row["task_id"]

        # Probe API for any accept/acknowledge or transfer/reassign/take-over route
        api_probes = {}
        for suffix in ("acknowledge", "accept", "transfer", "reassign", "take-over"):
            st, body = self.http.post_json(
                f"/api/console/escalations/{task_id}/{suffix}",
                {"reason": "Fictional ownership handoff", "holder_ref": "r-okafor"},
            )
            api_probes[suffix] = (st, body.get("detail"))

        # Inspect Chrome 159 /console Escalations & Dispatch follow-up controls
        self.chrome.sign_in_console(self.stack["vite_url"], row["held_by"] or "dean-rivera")
        self.chrome.wait_for(f"document.querySelector('#esc-who-{task_id}') !== null")
        esc_buttons = self.chrome.eval_js(
            f"Array.from(document.querySelector('#esc-who-{task_id}').closest('.esc')"
            ".querySelectorAll('button')).map(b => b.innerText.trim())"
        )
        followup_buttons = self.chrome.eval_js(
            "Array.from(document.querySelectorAll('section.dispatch .esc'))"
            f".filter(el => el.innerText.includes({json.dumps(task_id)}))"
            ".flatMap(el => Array.from(el.querySelectorAll('button')).map(b => b.innerText.trim()))"
        )
        ax_controls = [
            (role, name)
            for role, name in self.chrome.ax_summary()
            if role == "button"
            and (task_id in name or "o08-pg-unreached-hn" in name)
        ]

        # O08 requires accepting OR transferring the named-human last-inch task
        # (not only terminal 'close the last inch'!).
        has_accept_or_transfer_api = any(st != 404 for st, _ in api_probes.values())
        has_accept_or_transfer_ui = any(
            re.search(r"accept|acknowledge|transfer|reassign|take over", lbl, re.I)
            for lbl in (*esc_buttons, *followup_buttons)
        )
        self.assertTrue(
            has_accept_or_transfer_api and has_accept_or_transfer_ui,
            f"[PG O08-1] Missing accept/acknowledge and transfer controls for "
            f"named-human last-inch task {task_id} (holder={row['held_by']!r}, "
            f"ack_due={row['ack_due']!r}): API probes={api_probes!r}; "
            f"Chrome Escalations buttons={esc_buttons!r}; "
            f"Chrome Dispatch FollowUpRow buttons={followup_buttons!r}; "
            f"Chrome AXTree row buttons={ax_controls!r}.",
        )

    def test_witness_03_o11_ff_stale_leaks_elevated_appeal_to_implicated_seat_and_blinds_shield_seats(self):
        """[FF] O11: when a shield-restricted elevated appeal goes stale,
        GET /api/console/stale + Chrome StaleTasks LEAK the elevated appeal_id,
        card_id, and held_by='shield-officer' to the W6-3 implicated operational
        seat (ops-lead), while returning 403 to BOTH shield-officer and
        shield-backup, and paging a non-shield operational seat."""
        card_elev, _rep_elev, aid_elev, _receipt_elev = _seed_elevated_report_and_appeal(
            self.conn,
            implicated_refs=["ops-lead"],
            words="Fictional own-chain elevated appeal implicating ops-lead.",
        )

        # Advance DB clock past 240m appeal_answer_escalation and beat after hours.
        db_util.step_clock(245 * 60, self.conn)
        wire = _FakeWire()
        beat = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=wire,
            window_at=AFTER_HOURS,
            now=_db_now(self.conn),
        )
        self.assertEqual(beat["appeal_clock"]["escalated"], 1, beat)

        # Check who paging.sweep_pages paged for the elevated appeal!
        paged_rows = _db_query(
            self.conn,
            "SELECT contact_ref FROM spine.pages "
            "WHERE tenant_id = %s AND subject_kind = 'appeal_unanswered' "
            "AND subject_id = %s",
            (db_util.TENANT, aid_elev),
        )

        # 1) Implicated seat ops-lead: silenced on /appeals, yet /stale leaks it!
        code, _ = self.http.login("ops-lead")
        self.assertEqual(code, 200)
        code, ops_appeals = self.http.get_json("/api/console/appeals")
        self.assertEqual(code, 200)
        self.assertFalse(any(a["appeal_id"] == aid_elev for a in ops_appeals["appeals"]))
        code, ops_stale = self.http.get_json("/api/console/stale")
        self.assertEqual(code, 200)
        leaked = [
            t for t in ops_stale["tasks"] if t.get("appeal_id") == aid_elev
        ]

        # Confirm leak directly in Chrome 159 /console StaleTasks as ops-lead!
        self.chrome.sign_in_console(self.stack["vite_url"], "ops-lead")
        self.chrome.focus_selector("section[aria-label='Campus-wide stale tasks'] summary")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            "(document.querySelector('section[aria-label=\"Campus-wide stale tasks\"]')?.innerText || '')"
            ".includes('open stale')"
        )
        ops_stale_ui = self.chrome.eval_js(
            "document.querySelector('section[aria-label=\"Campus-wide stale tasks\"]')?.innerText || ''"
        )

        # 2) Shield officer & shield backup: 403 blocked on /api/console/stale!
        shield_stale_codes = {}
        for sh in ("shield-officer", "shield-backup"):
            code, _ = self.http.login(sh)
            self.assertEqual(code, 200)
            st_code, st_body = self.http.get_json("/api/console/stale")
            shield_stale_codes[sh] = (st_code, st_body)

        self.assertEqual(
            leaked,
            [],
            f"[FF O11-1] W6-3/shield breach on stale elevated appeal {aid_elev} "
            f"(card={card_elev}, implicated=['ops-lead']): "
            f"GET /api/console/stale as implicated seat ops-lead returned HTTP 200 "
            f"with leaked row={leaked!r}; Chrome StaleTasks UI for ops-lead exposed "
            f"{aid_elev in ops_stale_ui} (snippet={ops_stale_ui[:280]!r}); "
            f"meanwhile shield seats were refused on /api/console/stale: "
            f"{shield_stale_codes!r}; and after-hours page targeted non-shield "
            f"contact_ref={paged_rows!r}.",
        )

    def test_witness_04_o11_pg_stale_appeal_escalation_invisible_in_appeals_ui_and_no_backup_reroute(self):
        """[PG] O11: after stale appeal escalation fires, GET /api/console/appeals
        and Chrome 159 Appeals.tsx display ZERO stale/escalation state, StaleTasks
        stays collapsed (and 403 for shield seats), and neither ordinary nor
        elevated stale appeals auto-escalate/reroute holder accountability to backup."""
        card_elev, _rep_elev, aid_elev, _ = _seed_elevated_report_and_appeal(
            self.conn,
            implicated_refs=["ops-lead"],
            words="Fictional stale elevated appeal waiting on unresponsive shield officer.",
        )
        card_ord, rep_ord = _seed_routed_card(self.conn, urgency="routine")
        opened_ord = appeal.open_appeal(
            self.conn,
            tenant_id=db_util.TENANT,
            by=None,
            words="Fictional stale ordinary appeal waiting past 240m threshold.",
            report_id=rep_ord,
        )
        aid_ord = opened_ord["appeal_id"]
        orig_ord_holder = opened_ord["held_by"]

        db_util.step_clock(245 * 60, self.conn)
        beat = worker.beat(
            self.conn,
            tenant_id=db_util.TENANT,
            adapter=_FakeWire(),
            window_at=AFTER_HOURS,
            now=_db_now(self.conn),
        )
        self.assertGreaterEqual(beat["appeal_clock"]["escalated"], 2, beat)

        # Check API payload for both seats (shield-backup for elevated, dean-rivera for ordinary)
        code, _ = self.http.login("shield-backup")
        self.assertEqual(code, 200)
        code, backup_appeals = self.http.get_json("/api/console/appeals")
        self.assertEqual(code, 200)
        elev_row = next(a for a in backup_appeals["appeals"] if a["appeal_id"] == aid_elev)

        code, _ = self.http.login("dean-rivera")
        self.assertEqual(code, 200)
        code, dean_appeals = self.http.get_json("/api/console/appeals")
        self.assertEqual(code, 200)
        ord_row = next(a for a in dean_appeals["appeals"] if a["appeal_id"] == aid_ord)

        # Check Chrome 159 /console for shield-backup: neither Appeals nor StaleTasks
        # shows that the elevated appeal is stale/escalated!
        self.chrome.sign_in_console(self.stack["vite_url"], "shield-backup")
        self.chrome.wait_for(f"document.querySelector('#appeal-who-{aid_elev}') !== null")
        elev_article_text = self.chrome.eval_js(
            f"document.querySelector('#appeal-who-{aid_elev}')?.closest('article')?.innerText || ''"
        )
        self.chrome.focus_selector("section[aria-label='Campus-wide stale tasks'] summary")
        self.chrome.press_key("Enter")
        self.chrome.wait_for(
            "(document.querySelector('section[aria-label=\"Campus-wide stale tasks\"]')?.innerText || '')"
            ".includes('Stale tasks could not be read')"
        )
        backup_stale_text = self.chrome.eval_js(
            "document.querySelector('section[aria-label=\"Campus-wide stale tasks\"]')?.innerText || ''"
        )

        # Check Chrome 159 /console for dean-rivera on ordinary stale appeal:
        # Appeals row has zero stale cue and StaleTasks starts collapsed.
        self.chrome.sign_in_console(self.stack["vite_url"], "dean-rivera")
        self.chrome.wait_for(f"document.querySelector('#appeal-who-{aid_ord}') !== null")
        ord_article_text = self.chrome.eval_js(
            f"document.querySelector('#appeal-who-{aid_ord}')?.closest('article')?.innerText || ''"
        )
        stale_open_on_load = self.chrome.eval_js(
            "Boolean(document.querySelector('section[aria-label=\"Campus-wide stale tasks\"] details')?.open)"
        )

        has_stale_field = any(
            k in elev_row or k in ord_row
            for k in ("escalated", "escalated_at", "stale", "clock_minutes")
        )
        has_stale_ui_cue = bool(
            re.search(r"stale|escalat|overdue", elev_article_text, re.I)
            or re.search(r"stale|escalat|overdue", ord_article_text, re.I)
        )
        self.assertTrue(
            has_stale_field and has_stale_ui_cue and elev_row["held_by"] == "shield-backup",
            f"[PG O11-2] Stale appeal escalation is invisible in /api/console/appeals "
            f"and Chrome Appeals.tsx (and does not reroute elevated appeal to shield-backup): "
            f"elev_row keys={sorted(elev_row.keys())!r} held_by={elev_row['held_by']!r}; "
            f"ord_row keys={sorted(ord_row.keys())!r} held_by={ord_row['held_by']!r} "
            f"(orig={orig_ord_holder!r}); "
            f"Chrome shield-backup Appeals article={elev_article_text!r}; "
            f"Chrome shield-backup StaleTasks={backup_stale_text!r}; "
            f"Chrome dean-rivera Appeals article={ord_article_text!r}; "
            f"StaleTasks expanded on load={stale_open_on_load!r}.",
        )


if __name__ == "__main__":
    unittest.main()
