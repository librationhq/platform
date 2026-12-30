"""Live PG18 + FastAPI + Chrome 159 baseline observation for M03/M04 dynamic screen-change,
enlarged-text, no-script, and model-unavailable help flows on pinned public main 5a8dad0c.

Standalone integration witness covering:
  - Case 1: Ordinary 3-line draft under dynamic short-phone orientation (320x568 <-> 568x320)
    and enlarged-text (16px <-> 32px) changes mid-draft, with delayed safety-posture
    postureLayoutHold verification, and while POST /api/reports is held in-flight.
  - Case 2: Urgent tripwire 3-line draft (emergency_redirect: true) under identical dynamic
    mid-draft and in-flight changes, measuring <main class="deflection"> across all 4
    viewport/text combinations, ai_runs == 0, redirect.deflection_sealed,
    redirect.contact_attempted, intercepted tel: activation, and zero client storage.
  - Case 3: No-script first view (Emulation.setScriptExecutionDisabled(true)) on GET / and
    GET /emergency-help across all 4 viewport/text combinations, including keyboard activation
    of /emergency-help without JavaScript.
  - Case 4: M04 Emergency Help under real PG18 spine.provider_health open circuit breaker +
    ANTHROPIC_API_KEY unset, comparing #standing-safety vs .intake-emergency-guidance
    navigation, measuring main[data-emergency-help] > p:last-child (8rem margin-top) across
    all 4 combinations, zero /api/ calls on direct /emergency-help, and missing-route probes
    (/help, /urgent, /safety, /emergency) with JS on and JS off.

Fictional data only; zero external network access; all tel:/mailto: activations intercepted;
disposable Chrome profile deleted on teardown.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import shutil
import signal
import socket
import subprocess
import tempfile
import threading
import time
import unittest

import httpx
import psycopg
import uvicorn

from packages.spine.api import app as api
from packages.spine.tests import db_util
from packages.spine.understand.health_store import DbProviderHealth, health_provider
from packages.spine.understand.pipeline import BREAKER

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
TENANT_ID = "00000000-0000-4000-8000-000000000001"
APP_ROLE_PASSWORD = "sweep-m03-m04-local-role-pw"

ORDINARY_DRAFT = (
    "Flickering corridor fixture outside room 108 in Building North\n"
    "Noticed during evening hall inspection near west staircase\n"
    "Maintenance replacement requested for Building West entry"
)
URGENT_TRIPWIRE_DRAFT = (
    "Heavy smoke pouring from basement stairwell in Building North\n"
    "Visible fire alarm flashing near the north corridor exit\n"
    "Need immediate emergency response at Building West doors"
)

VIEWPORT_MATRIX = (
    ("portrait_320x568_16px", 320, 568, 16),
    ("portrait_320x568_32px", 320, 568, 32),
    ("landscape_568x320_16px", 568, 320, 16),
    ("landscape_568x320_32px", 568, 320, 32),
)

_RECEIPT_RE = re.compile(r"/r/[A-Za-z0-9_-]{43}")
_OBS_LOCK = threading.Lock()


def _redact_receipt(text: str) -> str:
    return _RECEIPT_RE.sub("/r/<redacted>", text)


def _record_observation(key: str, data: dict) -> None:
    out_path = os.environ.get("SWEEP_OBSERVATIONS_OUT")
    if not out_path:
        return
    with _OBS_LOCK:
        path = pathlib.Path(out_path)
        existing: dict = {}
        if path.exists():
            try:
                existing = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                existing = {}
        existing[key] = data
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(existing, indent=2, sort_keys=True), encoding="utf-8")


def _find_chrome_binary() -> str:
    for candidate in (
        os.environ.get("CHROME_BIN"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
    ):
        if candidate and os.path.isfile(candidate):
            return candidate
    raise RuntimeError("Real headless Chrome binary not found on host")


class _PipeChrome:
    """Minimal real-Chrome CDP driver over --remote-debugging-pipe (zero network debug port)."""

    def __init__(self) -> None:
        self.profile_parent = tempfile.mkdtemp(prefix="libration-m03-m04-chrome-")
        self.user_data_dir = os.path.join(self.profile_parent, "profile")
        os.makedirs(self.user_data_dir, exist_ok=True)

        c2p_r, c2p_w = os.pipe()
        p2c_r, p2c_w = os.pipe()
        os.set_inheritable(p2c_r, True)
        os.set_inheritable(c2p_w, True)

        def _setup_fds() -> None:
            os.setsid()
            t_in = os.dup(p2c_r)
            t_out = os.dup(c2p_w)
            while t_in in (3, 4):
                nxt = os.dup(t_in)
                os.close(t_in)
                t_in = nxt
            while t_out in (3, 4):
                nxt = os.dup(t_out)
                os.close(t_out)
                t_out = nxt
            os.dup2(t_in, 3)
            os.dup2(t_out, 4)
            os.close(t_in)
            os.close(t_out)
            os.set_inheritable(3, True)
            os.set_inheritable(4, True)

        chrome_bin = _find_chrome_binary()
        args = [
            chrome_bin,
            "--headless=new",
            "--remote-debugging-pipe",
            f"--user-data-dir={self.user_data_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-sync",
            "--disable-extensions",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            "--metrics-recording-only",
            "--mute-audio",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost",
            "about:blank",
        ]
        self.proc = subprocess.Popen(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            pass_fds=(3, 4),
            preexec_fn=_setup_fds,
        )
        os.close(p2c_r)
        os.close(c2p_w)

        self._tx = os.fdopen(p2c_w, "wb", buffering=0)
        self._rx = os.fdopen(c2p_r, "rb", buffering=0)
        self._next_id = 0
        self._lock = threading.Lock()
        self._pending: dict[int, tuple[threading.Event, dict]] = {}
        self._events: list[dict] = []
        self._closed = False
        self._reader_thread = threading.Thread(target=self._read_loop, daemon=True)
        self._reader_thread.start()

        ver = self.send("Browser.getVersion")
        self.product = ver.get("product", "")

    def _read_loop(self) -> None:
        buf = bytearray()
        while not self._closed:
            try:
                chunk = os.read(self._rx.fileno(), 65536)
            except OSError:
                break
            if not chunk:
                break
            buf.extend(chunk)
            while True:
                idx = buf.find(b"\x00")
                if idx == -1:
                    break
                raw = bytes(buf[:idx])
                del buf[: idx + 1]
                if not raw:
                    continue
                msg = json.loads(raw.decode("utf-8"))
                msg_id = msg.get("id")
                with self._lock:
                    if msg_id is not None and msg_id in self._pending:
                        ev, box = self._pending.pop(msg_id)
                        box["msg"] = msg
                        ev.set()
                    else:
                        self._events.append(msg)

    def send(
        self,
        method: str,
        params: dict | None = None,
        session_id: str | None = None,
        timeout: float = 20.0,
    ) -> dict:
        with self._lock:
            self._next_id += 1
            msg_id = self._next_id
            ev = threading.Event()
            box: dict = {}
            self._pending[msg_id] = (ev, box)
        payload: dict = {"id": msg_id, "method": method}
        if params:
            payload["params"] = params
        if session_id:
            payload["sessionId"] = session_id
        encoded = json.dumps(payload).encode("utf-8") + b"\x00"
        self._tx.write(encoded)
        if not ev.wait(timeout):
            raise TimeoutError(f"CDP timeout on {method}")
        msg = box["msg"]
        if "error" in msg:
            raise RuntimeError(f"CDP error on {method}: {msg['error']}")
        return msg.get("result", {})

    def new_page(self, width: int = 320, height: int = 568, font_px: int = 16) -> tuple[str, str]:
        tid = self.send("Target.createTarget", {"url": "about:blank"})["targetId"]
        sid = self.send("Target.attachToTarget", {"targetId": tid, "flatten": True})["sessionId"]
        self.send("Page.enable", session_id=sid)
        self.send("Runtime.enable", session_id=sid)
        self.send("DOM.enable", session_id=sid)
        self.send("Network.enable", session_id=sid)
        self.send("Network.setCacheDisabled", {"cacheDisabled": True}, session_id=sid)
        self.send("Page.bringToFront", session_id=sid)
        self.set_viewport(sid, width, height)
        self.set_font_size(sid, font_px)
        # Install bubble-phase outbound tel:/mailto: interceptor so app listeners run while OS dialer never opens.
        self.send(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                window.__interceptedOutbound = [];
                document.addEventListener('click', (e) => {
                    const a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
                    if (!a) return;
                    const href = a.getAttribute('href') || '';
                    if (href.startsWith('tel:') || href.startsWith('mailto:')) {
                        window.__interceptedOutbound.push({
                            href,
                            text: (a.innerText || '').trim(),
                            inHeader: Boolean(a.closest('#standing-safety')),
                            inDeflection: Boolean(a.closest('.deflection')),
                            defaultPreventedBeforeInterceptor: e.defaultPrevented,
                        });
                        e.preventDefault();
                    }
                }, false);
                """
            },
            session_id=sid,
        )
        return tid, sid

    def set_viewport(self, sid: str, width: int, height: int) -> None:
        orientation_type = "portraitPrimary" if height >= width else "landscapePrimary"
        angle = 0 if height >= width else 90
        self.send(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": True,
                "screenWidth": width,
                "screenHeight": height,
                "screenOrientation": {"type": orientation_type, "angle": angle},
            },
            session_id=sid,
        )

    def set_font_size(self, sid: str, px: int) -> None:
        fixed_px = max(10, round(px * 13 / 16))
        self.send(
            "Page.setFontSizes",
            {"fontSizes": {"standard": px, "fixed": fixed_px}},
            session_id=sid,
        )

    def set_script_disabled(self, sid: str, disabled: bool) -> None:
        self.send(
            "Emulation.setScriptExecutionDisabled",
            {"value": disabled},
            session_id=sid,
        )

    def close_page(self, tid: str) -> None:
        try:
            self.send("Target.closeTarget", {"targetId": tid}, timeout=5.0)
        except Exception:
            pass

    def navigate(self, sid: str, url: str) -> None:
        self.send("Page.navigate", {"url": url}, session_id=sid)

    def eval_js(self, sid: str, expr: str, *, await_promise: bool = False):
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": expr,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
            session_id=sid,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_for(self, sid: str, expr: str, timeout: float = 12.0):
        deadline = time.monotonic() + timeout
        last_err = None
        while time.monotonic() < deadline:
            try:
                val = self.eval_js(sid, expr)
                if val:
                    return val
            except Exception as exc:
                last_err = exc
            time.sleep(0.05)
        raise TimeoutError(f"Timed out waiting for JS condition: {expr} (last_err={last_err})")

    def press_key(
        self,
        sid: str,
        key: str,
        code: str | None = None,
        vk: int | None = None,
        modifiers: int = 0,
    ) -> None:
        if code is None:
            code = key
        if vk is None:
            vk = {"Tab": 9, "Enter": 13, "Backspace": 8, "Escape": 27}.get(key, 0)
        base = {
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": vk,
            "modifiers": modifiers,
        }
        if key == "Enter":
            self.send(
                "Input.dispatchKeyEvent",
                {"type": "keyDown", "text": "\r", "unmodifiedText": "\r", **base},
                session_id=sid,
            )
        else:
            self.send("Input.dispatchKeyEvent", {"type": "rawKeyDown", **base}, session_id=sid)
        self.send("Input.dispatchKeyEvent", {"type": "keyUp", **base}, session_id=sid)

    def insert_text(self, sid: str, text: str) -> None:
        lines = text.split("\n")
        for idx, line in enumerate(lines):
            if line:
                self.send("Input.insertText", {"text": line}, session_id=sid)
            if idx < len(lines) - 1:
                self.press_key(sid, "Enter", "Enter", 13)

    def close(self) -> None:
        self._closed = True
        try:
            self._tx.close()
        except Exception:
            pass
        try:
            self._rx.close()
        except Exception:
            pass
        pgid = self.proc.pid
        try:
            os.killpg(pgid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        except OSError:
            try:
                self.proc.terminate()
            except Exception:
                pass
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            except OSError:
                try:
                    self.proc.kill()
                except Exception:
                    pass
            try:
                self.proc.wait(timeout=3)
            except Exception:
                pass
        try:
            os.killpg(pgid, signal.SIGKILL)
        except (ProcessLookupError, OSError):
            pass
        for _ in range(20):
            if not os.path.exists(self.profile_parent):
                break
            shutil.rmtree(self.profile_parent, ignore_errors=True)
            if not os.path.exists(self.profile_parent):
                break
            time.sleep(0.1)
        if os.path.exists(self.profile_parent):
            raise RuntimeError(
                f"Failed to remove disposable Chrome profile dir: {self.profile_parent}"
            )


class _LoopbackHoldProxy:
    """Loopback HTTP/1.1 proxy recording every request and offering programmable in-flight holds."""

    def __init__(self, upstream_host: str, upstream_port: int) -> None:
        self.upstream_host = upstream_host
        self.upstream_port = upstream_port
        self._lock = threading.Lock()
        self._records: list[dict] = []
        self._holds: list[dict] = []
        self._seq = 0
        self._stop = threading.Event()

        self._srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._srv.bind(("127.0.0.1", 0))
        self._srv.listen(64)
        self._srv.settimeout(0.2)
        self.port = self._srv.getsockname()[1]
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()

    def arm_hold(self, method: str, path: str) -> tuple[threading.Event, threading.Event]:
        """Hold the next matching request before returning upstream's reply to the browser."""
        reached = threading.Event()
        release = threading.Event()
        with self._lock:
            self._holds.append(
                {"method": method.upper(), "path": path, "reached": reached, "release": release}
            )
        return reached, release

    def snapshot_records(self) -> list[dict]:
        with self._lock:
            return [dict(r) for r in self._records]

    def reset_records(self) -> None:
        with self._lock:
            self._records.clear()

    def _accept_loop(self) -> None:
        while not self._stop.is_set():
            try:
                client, _ = self._srv.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            threading.Thread(target=self._handle_client, args=(client,), daemon=True).start()

    def _recv_http_message(self, sock: socket.socket) -> tuple[bytes, bytes]:
        data = bytearray()
        while b"\r\n\r\n" not in data:
            chunk = sock.recv(65536)
            if not chunk:
                break
            data.extend(chunk)
        sep = data.find(b"\r\n\r\n")
        if sep == -1:
            return bytes(data), b""
        head = bytes(data[:sep])
        body = bytearray(data[sep + 4 :])
        content_length = 0
        for line in head.split(b"\r\n")[1:]:
            if line.lower().startswith(b"content-length:"):
                content_length = int(line.split(b":", 1)[1].strip())
        while len(body) < content_length:
            chunk = sock.recv(65536)
            if not chunk:
                break
            body.extend(chunk)
        return head, bytes(body[:content_length])

    def _recv_upstream_response(self, sock: socket.socket) -> tuple[bytes, bytes]:
        data = bytearray()
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            data.extend(chunk)
        sep = data.find(b"\r\n\r\n")
        if sep == -1:
            return bytes(data), b""
        return bytes(data[:sep]), bytes(data[sep + 4 :])

    def _handle_client(self, client: socket.socket) -> None:
        try:
            client.settimeout(15.0)
            req_head, req_body = self._recv_http_message(client)
            if not req_head:
                return
            lines = req_head.split(b"\r\n")
            req_line = lines[0].decode("latin1")
            parts = req_line.split(" ")
            method = parts[0] if len(parts) >= 1 else ""
            raw_target = parts[1] if len(parts) >= 2 else ""
            path_only = raw_target.split("?", 1)[0]

            hold_spec = None
            with self._lock:
                self._seq += 1
                seq = self._seq
                for idx, item in enumerate(self._holds):
                    if item["method"] == method.upper() and item["path"] == path_only:
                        hold_spec = self._holds.pop(idx)
                        break

            # Hold BEFORE forwarding to upstream so DB writes and browser sending state align cleanly.
            if hold_spec is not None:
                hold_spec["reached"].set()
                hold_spec["release"].wait(timeout=30.0)

            fwd_lines = [lines[0]]
            for hdr in lines[1:]:
                if hdr.lower().startswith(b"connection:"):
                    continue
                fwd_lines.append(hdr)
            fwd_lines.append(b"Connection: close")
            fwd_req = b"\r\n".join(fwd_lines) + b"\r\n\r\n" + req_body

            with socket.create_connection((self.upstream_host, self.upstream_port), timeout=15.0) as up:
                up.sendall(fwd_req)
                resp_head, resp_body = self._recv_upstream_response(up)

            resp_lines = resp_head.split(b"\r\n")
            status_line = resp_lines[0].decode("latin1") if resp_lines else ""
            status_parts = status_line.split(" ")
            status_code = int(status_parts[1]) if len(status_parts) >= 2 and status_parts[1].isdigit() else 0
            cache_control = None
            out_lines = [resp_lines[0]] if resp_lines else []
            for hdr in resp_lines[1:]:
                low = hdr.lower()
                if low.startswith(b"cache-control:"):
                    cache_control = hdr.split(b":", 1)[1].strip().decode("latin1")
                if low.startswith(b"connection:"):
                    continue
                out_lines.append(hdr)
            out_lines.append(b"Connection: close")

            with self._lock:
                self._records.append(
                    {
                        "seq": seq,
                        "method": method,
                        "path": _redact_receipt(path_only),
                        "status": status_code,
                        "cache_control": cache_control,
                        "held": hold_spec is not None,
                    }
                )
            client.sendall(b"\r\n".join(out_lines) + b"\r\n\r\n" + resp_body)
        finally:
            try:
                client.close()
            except Exception:
                pass

    def close(self) -> None:
        self._stop.set()
        with self._lock:
            for item in self._holds:
                item["release"].set()
            self._holds.clear()
        try:
            self._srv.close()
        except Exception:
            pass
        self._thread.join(timeout=3)


class _ScreenChangeRuntime:
    """Isolated PG18 (spine_app role) + live FastAPI/web_dist + loopback hold proxy + Chrome 159."""

    def __init__(self) -> None:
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

        db_util.start_db()
        self.owner_conn = psycopg.connect(db_util.DSN, autocommit=True)
        with self.owner_conn.cursor() as cur:
            cur.execute(f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_ROLE_PASSWORD}'")

        self.app_dsn = (
            f"postgresql://spine_app:{APP_ROLE_PASSWORD}@127.0.0.1:{db_util.PORT}/postgres"
        )
        os.environ["SPINE_DATABASE_URL"] = self.app_dsn
        os.environ["SPINE_TENANT_ID"] = TENANT_ID
        os.environ["SPINE_SESSION_SECRET"] = "sweep-m03-m04-fixed-local-secret"

        self.app_conn = psycopg.connect(self.app_dsn, autocommit=True)
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,))

        dist_dir = REPO_ROOT / "web" / "dist"
        if not (dist_dir / "index.html").is_file():
            raise RuntimeError(f"Expected prebuilt SPA at {dist_dir / 'index.html'}")
        self._orig_routes = list(api.app.routes)
        self._orig_handlers = dict(api.app.exception_handlers)
        self._mounted_here = False
        if api._mounted_console_index(api.app) is None:
            api.mount_console(api.app, dist_dir)
            self._mounted_here = True

        self._api_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._api_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._api_sock.bind(("127.0.0.1", 0))
        self._api_sock.listen(32)
        self.api_port = self._api_sock.getsockname()[1]

        self.proxy = _LoopbackHoldProxy("127.0.0.1", self.api_port)
        self.base_url = f"http://127.0.0.1:{self.proxy.port}"
        os.environ["SPINE_PAGE_BASE_URL"] = self.base_url

        cfg = uvicorn.Config(api.app, host="127.0.0.1", port=self.api_port, log_level="warning")
        self._server = uvicorn.Server(cfg)
        self._srv_thread = threading.Thread(
            target=self._server.run,
            kwargs={"sockets": [self._api_sock]},
            daemon=True,
        )
        self._srv_thread.start()
        for _ in range(100):
            try:
                with socket.create_connection(("127.0.0.1", self.api_port), timeout=0.2):
                    break
            except OSError:
                time.sleep(0.05)
        else:
            raise RuntimeError("Local FastAPI uvicorn server did not start")

        self.http = httpx.Client(base_url=f"http://127.0.0.1:{self.api_port}", timeout=10.0)
        self.chrome = _PipeChrome()
        self.profile_parent = self.chrome.profile_parent

    def verify_spine_app_and_rls(self, case: unittest.TestCase) -> dict:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT current_user, rolsuper, rolbypassrls FROM pg_roles WHERE rolname = current_user")
            current_role, rolsuper, rolbypassrls = cur.fetchone()
            case.assertEqual(current_role, "spine_app")
            case.assertFalse(rolsuper)
            case.assertFalse(rolbypassrls)
            tables: dict[str, dict] = {}
            for table in ("reports", "cards", "events", "ai_runs", "event_staging"):
                cur.execute(
                    "SELECT c.relrowsecurity, c.relforcerowsecurity "
                    "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname = 'spine' AND c.relname = %s",
                    (table,),
                )
                rls_on, force_on = cur.fetchone()
                case.assertTrue(rls_on, f"RLS must be enabled on spine.{table}")
                case.assertTrue(force_on, f"FORCE ROW LEVEL SECURITY required on spine.{table}")
                tables[f"spine.{table}"] = {"rls": rls_on, "force_rls": force_on}
        return {"runtime_role": current_role, "rolsuper": rolsuper, "rolbypassrls": rolbypassrls, "tables": tables}

    def open_provider_breaker(self) -> dict:
        provider = health_provider(self.owner_conn)
        breaker = DbProviderHealth(db_util.DSN, provider=provider)
        samples = max(BREAKER["min_samples"], 5)
        for _ in range(samples):
            breaker.record(ok=False)
        is_open = breaker.is_open
        return {"provider": provider, "samples_recorded": samples, "is_open": is_open}

    def db_emergency_state(self) -> dict:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,))
            cur.execute("SELECT count(*) FROM spine.ai_runs WHERE tenant_id = %s", (TENANT_ID,))
            ai_runs = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.reports WHERE tenant_id = %s", (TENANT_ID,))
            reports = cur.fetchone()[0]
            cur.execute(
                "SELECT base, overlay FROM spine.cards WHERE tenant_id = %s ORDER BY created_at, card_id",
                (TENANT_ID,),
            )
            cards = [{"base": row[0], "overlay": row[1]} for row in cur.fetchall()]
            cur.execute(
                "SELECT literal, count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal IN ('redirect.deflection_sealed', 'redirect.contact_attempted') "
                "GROUP BY literal",
                (TENANT_ID,),
            )
            staged = {row[0]: row[1] for row in cur.fetchall()}
        return {
            "ai_runs": ai_runs,
            "report_count": reports,
            "cards": cards,
            "deflection_sealed_count": staged.get("redirect.deflection_sealed", 0),
            "contact_attempted_count": staged.get("redirect.contact_attempted", 0),
        }

    def close(self) -> None:
        try:
            self.chrome.close()
        finally:
            self.proxy.close()
            self._server.should_exit = True
            self._srv_thread.join(timeout=5)
            self._api_sock.close()
            if self._mounted_here:
                api.app.routes[:] = self._orig_routes
                api.app.exception_handlers.clear()
                api.app.exception_handlers.update(self._orig_handlers)
                api.app.middleware_stack = None
            self.http.close()
            self.app_conn.close()
            try:
                with self.owner_conn.cursor() as cur:
                    cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
            finally:
                self.owner_conn.close()
                db_util.stop_db()
            for key, old in self._saved_env.items():
                if old is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = old


_GEOMETRY_JS = """(() => {
    const r = (el) => {
        if (!el) return null;
        const b = el.getBoundingClientRect();
        const cs = window.getComputedStyle(el);
        const w = window.innerWidth;
        const h = window.innerHeight;
        return {
            top: Math.round(b.top * 100) / 100,
            left: Math.round(b.left * 100) / 100,
            bottom: Math.round(b.bottom * 100) / 100,
            right: Math.round(b.right * 100) / 100,
            width: Math.round(b.width * 100) / 100,
            height: Math.round(b.height * 100) / 100,
            fontPx: parseFloat(cs.fontSize) || null,
            marginTopPx: parseFloat(cs.marginTop) || 0,
            inViewport: b.width > 0 && b.height > 0 && b.top >= -0.5 && b.bottom <= h + 0.5 && b.left >= -0.5 && b.right <= w + 0.5,
            clippedX: b.left < -0.5 || b.right > w + 0.5,
            belowFold: b.bottom > h + 0.5,
            aboveFold: b.top < -0.5,
        };
    };
    const vv = window.visualViewport;
    const htmlCs = window.getComputedStyle(document.documentElement);
    const bodyCs = window.getComputedStyle(document.body);
    const ta = document.querySelector('#content');
    const hold = document.querySelector('[data-posture-layout-hold]');
    const header = document.querySelector('#standing-safety');
    const headerSafety = header ? header.querySelector('.safety-line') : null;
    const header911 = header ? header.querySelector('a[href="tel:911"]') : null;
    const headerCampus = header ? header.querySelector('a[href="tel:555-0199"]') : null;
    const headerHelp = header ? header.querySelector('a[href="/emergency-help"]') : null;

    const intakeGuidance = document.querySelector('section.intake-emergency-guidance');
    const main = document.querySelector('main');
    const mainH1 = main ? main.querySelector('h1') : null;
    const main911Links = main ? [...main.querySelectorAll('a[href="tel:911"]')] : [];
    const mainCampusLinks = main ? [...main.querySelectorAll('a[href="tel:555-0199"]')] : [];
    const mainFacLinks = main ? [...main.querySelectorAll('a[href="tel:555-0100"]')] : [];
    const deflection = document.querySelector('main.deflection');
    const helpMain = document.querySelector('main[data-emergency-help]');
    const helpLastP = helpMain ? helpMain.querySelector(':scope > p:last-child') : null;
    const helpBackLink = helpLastP ? helpLastP.querySelector('a') : null;
    const fallbackMain = document.querySelector('main[data-standing-safety-fallback]');

    // Overlap check among visible interactive links/buttons.
    const interactives = [...document.querySelectorAll('a[href], button:not(:disabled), textarea')]
        .filter((el) => {
            const b = el.getBoundingClientRect();
            return b.width > 0 && b.height > 0 && !el.closest('[data-urgent-announcement]');
        })
        .map((el) => ({
            label: (el.tagName + ':' + (el.getAttribute('href') || el.id || (el.innerText || '').trim().slice(0, 24))),
            b: el.getBoundingClientRect(),
            el,
        }));
    const overlaps = [];
    for (let i = 0; i < interactives.length; i++) {
        for (let j = i + 1; j < interactives.length; j++) {
            const a = interactives[i];
            const c = interactives[j];
            if (a.el.contains(c.el) || c.el.contains(a.el)) continue;
            const ox = Math.min(a.b.right, c.b.right) - Math.max(a.b.left, c.b.left);
            const oy = Math.min(a.b.bottom, c.b.bottom) - Math.max(a.b.top, c.b.top);
            if (ox > 1 && oy > 1) {
                overlaps.push([a.label, c.label, Math.round(ox), Math.round(oy)]);
            }
        }
    }

    const ae = document.activeElement;
    const val = ta ? ta.value : null;
    const lines = val !== null ? val.split('\\n') : [];
    const headerRect = r(headerSafety);
    const h911 = r(header911);
    const hCampus = r(headerCampus);
    const hHelp = r(headerHelp);
    const mH1 = r(mainH1);
    const m911 = main911Links.map(r);
    const mCampus = mainCampusLinks.map(r);
    const mFac = mainFacLinks.map(r);

    const standingContactsVisible = Boolean(
        headerRect && headerRect.inViewport &&
        h911 && h911.inViewport &&
        hCampus && hCampus.inViewport &&
        hHelp && hHelp.inViewport
    );
    const mainContactsVisible = Boolean(
        mH1 && mH1.inViewport &&
        m911.length > 0 && m911.some((x) => x.inViewport) &&
        mCampus.length > 0 && mCampus.some((x) => x.inViewport)
    );

    return {
        pathname: location.pathname,
        title: document.title,
        viewport: {
            innerWidth: window.innerWidth,
            innerHeight: window.innerHeight,
            vvWidth: vv ? Math.round(vv.width) : null,
            vvHeight: vv ? Math.round(vv.height) : null,
            scrollX: Math.round(window.scrollX),
            scrollY: Math.round(window.scrollY),
            docScrollWidth: document.documentElement.scrollWidth,
            docClientWidth: document.documentElement.clientWidth,
            docScrollHeight: document.documentElement.scrollHeight,
            horizontalOverflowPx: Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth),
        },
        fontsPx: {
            html: parseFloat(htmlCs.fontSize) || null,
            body: parseFloat(bodyCs.fontSize) || null,
            content: ta ? (parseFloat(window.getComputedStyle(ta).fontSize) || null) : null,
            standingSafety: headerSafety ? (parseFloat(window.getComputedStyle(headerSafety).fontSize) || null) : null,
            standing911: header911 ? (parseFloat(window.getComputedStyle(header911).fontSize) || null) : null,
            mainH1: mainH1 ? (parseFloat(window.getComputedStyle(mainH1).fontSize) || null) : null,
        },
        activeElement: ae ? {
            tag: ae.tagName,
            id: ae.id || '',
            href: ae.getAttribute('href') || '',
            actionKey: ae.getAttribute('data-action-key') || '',
            text: (ae.innerText || '').trim().slice(0, 80),
            inHeader: Boolean(ae.closest('#standing-safety')),
            inIntakeGuidance: Boolean(ae.closest('.intake-emergency-guidance')),
            inDeflection: Boolean(ae.closest('.deflection')),
            inEmergencyHelp: Boolean(ae.closest('main[data-emergency-help]')),
            inMain: Boolean(ae.closest('main')),
        } : null,
        draftState: ta ? {
            charLength: val.length,
            lineCount: lines.length,
            selectionStart: ta.selectionStart,
            selectionEnd: ta.selectionEnd,
            disabled: ta.disabled,
            rect: r(ta),
        } : null,
        postureLayoutHold: {
            present: hold !== null,
            styleHeight: hold ? hold.style.height : null,
            rectHeight: hold ? Math.round(hold.getBoundingClientRect().height * 100) / 100 : 0,
        },
        intakeGuidancePresent: intakeGuidance !== null,
        intakeGuidanceRect: r(intakeGuidance),
        deflectionPresent: deflection !== null,
        emergencyHelpPresent: helpMain !== null,
        fallbackPresent: fallbackMain !== null,
        mainH1Text: mainH1 ? mainH1.innerText.trim() : null,
        statusText: document.querySelector('#report-status') ? document.querySelector('#report-status').innerText.trim() : null,
        receiptLinkCount: document.querySelectorAll('a[href^="/r/"]').length,
        hasNoScriptLine: (document.body.innerText || '').includes('This page works without scripts.'),
        standing: {
            safetyLine: headerRect,
            tel911: h911,
            telCampus: hCampus,
            helpLink: hHelp,
            simultaneousVisible: standingContactsVisible,
        },
        mainGeometry: {
            h1: mH1,
            tel911List: m911,
            telCampusList: mCampus,
            telFacilitiesList: mFac,
            simultaneousUrgentAndContactsVisible: mainContactsVisible,
            allMainTelVisible: m911.concat(mCampus, mFac).length > 0 && m911.concat(mCampus, mFac).every((x) => x.inViewport),
            deflectionReceiptLink: deflection ? r(deflection.querySelector('a[href^="/r/"]')) : null,
            helpLastParagraph: r(helpLastP),
            helpBackLink: r(helpBackLink),
        },
        overlaps,
    };
})()"""


def _measure_geometry(chrome: _PipeChrome, sid: str) -> dict:
    snap = chrome.eval_js(sid, _GEOMETRY_JS)
    if snap.get("activeElement") and snap["activeElement"].get("href"):
        snap["activeElement"]["href"] = _redact_receipt(snap["activeElement"]["href"])
    return snap


def _measure_client_storage(chrome: _PipeChrome, sid: str) -> dict:
    return chrome.eval_js(
        sid,
        """(async () => {
            let idbCount = 0;
            if (typeof indexedDB !== 'undefined' && typeof indexedDB.databases === 'function') {
                const dbs = await indexedDB.databases();
                idbCount = Array.isArray(dbs) ? dbs.length : 0;
            }
            let cacheCount = 0;
            if (typeof caches !== 'undefined' && typeof caches.keys === 'function') {
                const keys = await caches.keys();
                cacheCount = Array.isArray(keys) ? keys.length : 0;
            }
            return {
                localStorageLen: window.localStorage.length,
                sessionStorageLen: window.sessionStorage.length,
                cookieLen: document.cookie.length,
                indexedDbCount: idbCount,
                cacheApiCount: cacheCount,
            };
        })()""",
        await_promise=True,
    )


def _assert_zero_client_storage(case: unittest.TestCase, chrome: _PipeChrome, sid: str) -> dict:
    st = _measure_client_storage(chrome, sid)
    case.assertEqual(st["localStorageLen"], 0)
    case.assertEqual(st["sessionStorageLen"], 0)
    case.assertEqual(st["cookieLen"], 0)
    case.assertEqual(st["indexedDbCount"], 0)
    case.assertEqual(st["cacheApiCount"], 0)
    return st


def _active_summary(chrome: _PipeChrome, sid: str) -> dict | None:
    cur = chrome.eval_js(
        sid,
        """(() => {
            const a = document.activeElement;
            if (!a) return null;
            return {
                tag: a.tagName,
                id: a.id || '',
                href: a.getAttribute('href') || '',
                actionKey: a.getAttribute('data-action-key') || '',
                text: (a.innerText || '').trim().slice(0, 60),
                inHeader: Boolean(a.closest('#standing-safety')),
                inDeflection: Boolean(a.closest('.deflection')),
                inMain: Boolean(a.closest('main')),
            };
        })()""",
    )
    if cur and cur.get("href"):
        cur["href"] = _redact_receipt(cur["href"])
    return cur


def _tab_order_from_top(chrome: _PipeChrome, sid: str, max_tabs: int = 32) -> list[dict]:
    """Reset sequential focus navigation starting point to document top and walk real keyboard Tab stops."""
    chrome.eval_js(
        sid,
        """(() => {
            window.__tabSeenNodes = [];
            if (document.activeElement && document.activeElement.blur) {
                document.activeElement.blur();
            }
            const prevTabIndex = document.body.getAttribute('tabindex');
            document.body.setAttribute('tabindex', '-1');
            document.body.focus({ preventScroll: true });
            if (prevTabIndex === null) {
                document.body.removeAttribute('tabindex');
            } else {
                document.body.setAttribute('tabindex', prevTabIndex);
            }
        })()""",
    )
    order: list[dict] = []
    for _ in range(max_tabs):
        chrome.press_key(sid, "Tab")
        step = chrome.eval_js(
            sid,
            """(() => {
                const a = document.activeElement;
                if (!a || a === document.body || a === document.documentElement) return {done: true};
                if (window.__tabSeenNodes.includes(a)) return {done: true, wrapped: true};
                window.__tabSeenNodes.push(a);
                return {
                    done: false,
                    item: {
                        tag: a.tagName,
                        id: a.id || '',
                        href: a.getAttribute('href') || '',
                        actionKey: a.getAttribute('data-action-key') || '',
                        text: (a.innerText || '').trim().slice(0, 60),
                        inHeader: Boolean(a.closest('#standing-safety')),
                        inDeflection: Boolean(a.closest('.deflection')),
                        inMain: Boolean(a.closest('main')),
                        inH1: Boolean(a.closest('h1')),
                    },
                };
            })()""",
        )
        if not step or step.get("done"):
            break
        item = step["item"]
        if item.get("href"):
            item["href"] = _redact_receipt(item["href"])
        order.append(item)
    return order


def _tab_to(chrome: _PipeChrome, sid: str, predicate_js: str, max_tabs: int = 24) -> list[dict]:
    trail: list[dict] = []
    for _ in range(max_tabs):
        chrome.press_key(sid, "Tab")
        cur = _active_summary(chrome, sid)
        if cur:
            trail.append(cur)
        if chrome.eval_js(sid, predicate_js):
            return trail
    raise AssertionError(f"Tab did not reach target ({predicate_js}); trail={trail}")


def _set_last_line_selection(chrome: _PipeChrome, sid: str) -> tuple[int, int]:
    """Focus #content and select the last two words on the 3rd (last) line."""
    res = chrome.eval_js(
        sid,
        """(() => {
            const ta = document.querySelector('#content');
            const v = ta.value;
            const lastNl = v.lastIndexOf('\\n');
            const start = lastNl + 1;
            const end = v.length;
            ta.focus();
            ta.setSelectionRange(start, end);
            return [ta.selectionStart, ta.selectionEnd];
        })()""",
    )
    return int(res[0]), int(res[1])


class Case1OrdinaryDraftDynamicScreenChangeTest(unittest.TestCase):
    """Case 1: Ordinary 3-line draft under mid-draft and in-flight dynamic viewport/text changes."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rt = _ScreenChangeRuntime()

    @classmethod
    def tearDownClass(cls) -> None:
        profile_parent = cls.rt.profile_parent
        cls.rt.close()
        assert not os.path.exists(profile_parent), f"Disposable Chrome profile dir leaked: {profile_parent}"

    def test_case1_ordinary_draft_mid_draft_posture_hold_and_in_flight(self) -> None:
        rls = self.rt.verify_spine_app_and_rls(self)
        c = self.rt.chrome

        # ── Part A: Normal fast safety-posture, mid-draft dynamic changes, then in-flight POST hold ──
        tid, sid = c.new_page(width=320, height=568, font_px=16)
        self.addCleanup(c.close_page, tid)
        c.navigate(sid, f"{self.rt.base_url}/")
        c.wait_for(sid, "document.querySelector('main h1')?.textContent === 'Report a campus issue'")
        c.wait_for(sid, "document.querySelector('section.intake-emergency-guidance') === null")
        time.sleep(0.08)

        _tab_to(c, sid, "document.activeElement?.id === 'content'")
        c.insert_text(sid, ORDINARY_DRAFT)
        sel_start, sel_end = _set_last_line_selection(c, sid)
        self.assertGreater(sel_end, sel_start)

        mid_draft_steps: dict[str, dict] = {}
        for label, w, h, fpx in (
            ("initial_320x568_16px", 320, 568, 16),
            ("rotate_568x320_16px", 568, 320, 16),
            ("rotate_back_320x568_16px", 320, 568, 16),
            ("enlarge_320x568_32px", 320, 568, 32),
            ("enlarge_rotate_568x320_32px", 568, 320, 32),
            ("enlarge_back_320x568_32px", 320, 568, 32),
        ):
            c.set_viewport(sid, w, h)
            c.set_font_size(sid, fpx)
            time.sleep(0.1)
            snap = _measure_geometry(c, sid)
            mid_draft_steps[label] = snap
            self.assertEqual(snap["fontsPx"]["html"], float(fpx))
            self.assertEqual(snap["fontsPx"]["content"], float(fpx))
            self.assertEqual(snap["activeElement"]["id"], "content")
            self.assertEqual(snap["draftState"]["charLength"], len(ORDINARY_DRAFT))
            self.assertEqual(snap["draftState"]["lineCount"], 3)
            self.assertEqual(snap["draftState"]["selectionStart"], sel_start)
            self.assertEqual(snap["draftState"]["selectionEnd"], sel_end)
            self.assertEqual(snap["viewport"]["horizontalOverflowPx"], 0)

        # Next Tab from #content at 320x568 32px must land on Send report.
        c.press_key(sid, "Tab")
        next_tab_mid_draft = _active_summary(c, sid)
        self.assertEqual(next_tab_mid_draft["actionKey"], "report-submit")

        # Hold POST /api/reports in-flight while changing orientation & font size dynamically.
        reached, release = self.rt.proxy.arm_hold("POST", "/api/reports")
        c.press_key(sid, "Enter")
        self.assertTrue(reached.wait(timeout=8.0), "POST /api/reports never reached proxy hold")
        c.wait_for(sid, "(document.querySelector('#report-status')?.innerText || '').includes('Not yet received.')")

        in_flight_steps: dict[str, dict] = {}
        try:
            for label, w, h, fpx in (
                ("inflight_320x568_32px", 320, 568, 32),
                ("inflight_568x320_32px", 568, 320, 32),
                ("inflight_568x320_16px", 568, 320, 16),
                ("inflight_320x568_32px_final", 320, 568, 32),
            ):
                c.set_viewport(sid, w, h)
                c.set_font_size(sid, fpx)
                time.sleep(0.1)
                snap = _measure_geometry(c, sid)
                in_flight_steps[label] = snap
                self.assertIn("Not yet received.", snap["statusText"] or "")
                self.assertTrue(snap["draftState"]["disabled"])
                self.assertEqual(snap["draftState"]["charLength"], len(ORDINARY_DRAFT))
                self.assertEqual(snap["viewport"]["horizontalOverflowPx"], 0)
        finally:
            release.set()

        # Wait for ordinary admitted outcome to render.
        c.wait_for(sid, "document.querySelector('#report-status .banner--ok a[href^=\"/r/\"]') !== null")
        time.sleep(0.1)
        post_reply_320_32 = _measure_geometry(c, sid)
        self.assertEqual(post_reply_320_32["activeElement"]["id"], "report-status")
        self.assertEqual(post_reply_320_32["receiptLinkCount"], 1)
        self.assertIn("Received. Your report is on the record.", post_reply_320_32["statusText"] or "")
        self.assertEqual(post_reply_320_32["viewport"]["horizontalOverflowPx"], 0)

        c.press_key(sid, "Tab")
        next_tab_post_reply = _active_summary(c, sid)
        self.assertTrue((next_tab_post_reply["href"] or "").startswith("/r/"))

        storage_part_a = _assert_zero_client_storage(self, c, sid)

        # ── Part B: Delayed safety-posture settling mid-draft -> exercise real postureLayoutHold ──
        tid2, sid2 = c.new_page(width=320, height=568, font_px=16)
        self.addCleanup(c.close_page, tid2)
        p_reached, p_release = self.rt.proxy.arm_hold("GET", "/api/intake/safety-posture")
        c.navigate(sid2, f"{self.rt.base_url}/")
        self.assertTrue(p_reached.wait(timeout=8.0), "GET /api/intake/safety-posture did not reach hold")
        c.wait_for(sid2, "document.querySelector('section.intake-emergency-guidance') !== null")

        # Focus #content, enter 3-line draft, select last line WHILE elevated guidance is shown.
        _tab_to(c, sid2, "document.activeElement?.id === 'content'")
        c.insert_text(sid2, ORDINARY_DRAFT)
        sel2_start, sel2_end = _set_last_line_selection(c, sid2)
        before_lower = _measure_geometry(c, sid2)
        self.assertTrue(before_lower["intakeGuidancePresent"])
        self.assertFalse(before_lower["postureLayoutHold"]["present"])

        # Release safety-posture (elevate_safety_line: false) -> postureLayoutHold spacer engages.
        p_release.set()
        c.wait_for(sid2, "document.querySelector('section.intake-emergency-guidance') === null")
        time.sleep(0.12)

        posture_hold_steps: dict[str, dict] = {}
        c.eval_js(
            sid2,
            "window.__resizeCount = 0; window.addEventListener('resize', () => { window.__resizeCount++; });",
        )
        for label, w, h, fpx in (
            ("after_lower_320x568_16px", 320, 568, 16),
            ("hold_rotate_568x320_16px", 568, 320, 16),
            ("hold_enlarge_568x320_32px", 568, 320, 32),
            ("hold_back_320x568_32px", 320, 568, 32),
        ):
            c.set_viewport(sid2, w, h)
            c.set_font_size(sid2, fpx)
            time.sleep(0.15)
            snap = _measure_geometry(c, sid2)
            snap["visibilityState"] = c.eval_js(sid2, "document.visibilityState")
            snap["resizeEventsSeen"] = c.eval_js(sid2, "window.__resizeCount")
            snap["mainWidth"] = c.eval_js(sid2, "document.querySelector('main')?.getBoundingClientRect().width || 0")
            posture_hold_steps[label] = snap
            self.assertEqual(snap["visibilityState"], "visible")
            self.assertEqual(snap["activeElement"]["id"], "content")
            self.assertEqual(snap["draftState"]["selectionStart"], sel2_start)
            self.assertEqual(snap["draftState"]["selectionEnd"], sel2_end)
            self.assertTrue(snap["postureLayoutHold"]["present"])
            self.assertGreater(snap["postureLayoutHold"]["rectHeight"], 0)
            self.assertEqual(snap["viewport"]["horizontalOverflowPx"], 0)

        h_portrait_16 = posture_hold_steps["after_lower_320x568_16px"]["postureLayoutHold"]["rectHeight"]
        h_landscape_16 = posture_hold_steps["hold_rotate_568x320_16px"]["postureLayoutHold"]["rectHeight"]
        h_landscape_32 = posture_hold_steps["hold_enlarge_568x320_32px"]["postureLayoutHold"]["rectHeight"]
        h_portrait_32 = posture_hold_steps["hold_back_320x568_32px"]["postureLayoutHold"]["rectHeight"]
        self.assertLess(h_landscape_16, h_portrait_16, "Rotating 320->568 must shrink postureLayoutHold")
        self.assertAlmostEqual(h_landscape_32, h_portrait_16, delta=1.0, msg="Enlarging 16->32 caps hold at initialPx")
        self.assertAlmostEqual(h_portrait_32, h_portrait_16, delta=1.0, msg="320x568 32px caps hold at initialPx")

        storage_part_b = _assert_zero_client_storage(self, c, sid2)

        _record_observation(
            "case1_ordinary_draft_screen_change",
            {
                "chrome_product": c.product,
                "rls": rls,
                "draft_structure": {
                    "line_count": 3,
                    "char_length": len(ORDINARY_DRAFT),
                    "last_line_selection": [sel_start, sel_end],
                },
                "mid_draft_steps": mid_draft_steps,
                "next_tab_mid_draft": next_tab_mid_draft,
                "in_flight_steps": in_flight_steps,
                "post_reply_320_32": post_reply_320_32,
                "next_tab_post_reply": next_tab_post_reply,
                "storage_part_a": storage_part_a,
                "posture_hold_before_lower": before_lower,
                "posture_hold_steps": posture_hold_steps,
                "storage_part_b": storage_part_b,
            },
        )


class Case2UrgentTripwireDynamicScreenChangeTest(unittest.TestCase):
    """Case 2: Urgent tripwire 3-line draft under dynamic screen/text changes + deflection matrix."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rt = _ScreenChangeRuntime()

    @classmethod
    def tearDownClass(cls) -> None:
        profile_parent = cls.rt.profile_parent
        cls.rt.close()
        assert not os.path.exists(profile_parent), f"Disposable Chrome profile dir leaked: {profile_parent}"

    def test_case2_urgent_tripwire_dynamic_changes_and_deflection_matrix(self) -> None:
        rls = self.rt.verify_spine_app_and_rls(self)
        c = self.rt.chrome

        tid, sid = c.new_page(width=320, height=568, font_px=16)
        self.addCleanup(c.close_page, tid)
        c.navigate(sid, f"{self.rt.base_url}/")
        c.wait_for(sid, "document.querySelector('main h1')?.textContent === 'Report a campus issue'")
        c.wait_for(sid, "document.querySelector('section.intake-emergency-guidance') === null")

        _tab_to(c, sid, "document.activeElement?.id === 'content'")
        c.insert_text(sid, URGENT_TRIPWIRE_DRAFT)
        sel_start, sel_end = _set_last_line_selection(c, sid)

        mid_draft: dict[str, dict] = {}
        for label, w, h, fpx in (
            ("mid_320x568_16px", 320, 568, 16),
            ("mid_568x320_16px", 568, 320, 16),
            ("mid_320x568_32px", 320, 568, 32),
            ("mid_568x320_32px", 568, 320, 32),
        ):
            c.set_viewport(sid, w, h)
            c.set_font_size(sid, fpx)
            time.sleep(0.1)
            snap = _measure_geometry(c, sid)
            mid_draft[label] = snap
            self.assertEqual(snap["activeElement"]["id"], "content")
            self.assertEqual(snap["draftState"]["selectionStart"], sel_start)
            self.assertEqual(snap["draftState"]["selectionEnd"], sel_end)
            self.assertEqual(snap["viewport"]["horizontalOverflowPx"], 0)

        # Submit with POST /api/reports held in-flight while changing orientation & font size.
        c.set_viewport(sid, 320, 568)
        c.set_font_size(sid, 16)
        _tab_to(c, sid, "document.activeElement?.getAttribute('data-action-key') === 'report-submit'")

        reached, release = self.rt.proxy.arm_hold("POST", "/api/reports")
        c.press_key(sid, "Enter")
        self.assertTrue(reached.wait(timeout=8.0), "Urgent POST /api/reports never hit proxy hold")
        c.wait_for(sid, "(document.querySelector('#report-status')?.innerText || '').includes('Not yet received.')")

        in_flight: dict[str, dict] = {}
        try:
            for label, w, h, fpx in (
                ("inflight_320x568_32px", 320, 568, 32),
                ("inflight_568x320_32px", 568, 320, 32),
                ("inflight_320x568_16px", 320, 568, 16),
            ):
                c.set_viewport(sid, w, h)
                c.set_font_size(sid, fpx)
                time.sleep(0.08)
                snap = _measure_geometry(c, sid)
                in_flight[label] = snap
                self.assertIn("Not yet received.", snap["statusText"] or "")
        finally:
            release.set()

        # Wait for <main class="deflection"> and server render-confirmation seal.
        c.wait_for(sid, "document.querySelector('main.deflection h1') !== null")
        c.wait_for(sid, "(document.querySelector('main.deflection')?.innerText || '').includes('This guidance was recorded.')")
        time.sleep(0.1)

        initial_focus_on_deflection = _active_summary(c, sid)
        self.assertEqual(initial_focus_on_deflection["tag"], "H1")
        self.assertTrue(initial_focus_on_deflection["inDeflection"])

        # Next Tab from deflection H1 must land on tel:911 inside deflection.
        c.press_key(sid, "Tab")
        next_tab_after_h1 = _active_summary(c, sid)
        self.assertEqual(next_tab_after_h1["href"], "tel:911")
        self.assertTrue(next_tab_after_h1["inDeflection"])

        # Record DB state BEFORE intercepted tel: activation.
        db_before_tel = self.rt.db_emergency_state()
        self.assertEqual(db_before_tel["ai_runs"], 0)
        self.assertEqual(db_before_tel["report_count"], 1)
        self.assertEqual(db_before_tel["deflection_sealed_count"], 1)
        self.assertEqual(db_before_tel["contact_attempted_count"], 1)
        self.assertEqual(db_before_tel["cards"][0]["overlay"], "contact_attempted")

        # Activate tel:911 via real keyboard Enter (intercepted locally; zero live call).
        proxy_count_before_tel = len(self.rt.proxy.snapshot_records())
        c.press_key(sid, "Enter")
        time.sleep(0.15)
        intercepted = c.eval_js(sid, "window.__interceptedOutbound")
        self.assertEqual(len(intercepted), 1)
        self.assertEqual(intercepted[0]["href"], "tel:911")
        self.assertTrue(intercepted[0]["inDeflection"])

        proxy_count_after_tel = len(self.rt.proxy.snapshot_records())
        db_after_tel = self.rt.db_emergency_state()
        self.assertEqual(db_after_tel["ai_runs"], 0)
        self.assertEqual(db_after_tel["deflection_sealed_count"], 1)
        self.assertEqual(db_after_tel["contact_attempted_count"], 1)

        # Measure <main class="deflection"> geometry & Tab order across all 4 viewport/font combinations.
        matrix: dict[str, dict] = {}
        for label, w, h, fpx in VIEWPORT_MATRIX:
            c.set_viewport(sid, w, h)
            c.set_font_size(sid, fpx)
            c.eval_js(sid, "window.scrollTo(0, 0)")
            time.sleep(0.1)
            geom = _measure_geometry(c, sid)
            tab_order = _tab_order_from_top(c, sid)
            matrix[label] = {"geometry": geom, "tab_order": tab_order}
            self.assertEqual(geom["fontsPx"]["html"], float(fpx))
            self.assertTrue(geom["deflectionPresent"])

        storage = _assert_zero_client_storage(self, c, sid)

        _record_observation(
            "case2_urgent_tripwire_deflection",
            {
                "rls": rls,
                "draft_structure": {
                    "line_count": 3,
                    "char_length": len(URGENT_TRIPWIRE_DRAFT),
                    "last_line_selection": [sel_start, sel_end],
                },
                "mid_draft": mid_draft,
                "in_flight": in_flight,
                "initial_focus_on_deflection": initial_focus_on_deflection,
                "next_tab_after_h1": next_tab_after_h1,
                "db_before_tel": db_before_tel,
                "db_after_tel": db_after_tel,
                "intercepted_outbound": intercepted,
                "extra_http_requests_on_tel_activation": proxy_count_after_tel - proxy_count_before_tel,
                "deflection_matrix": matrix,
                "storage": storage,
            },
        )


class Case3NoScriptFirstViewTest(unittest.TestCase):
    """Case 3: No-script first view on GET / and GET /emergency-help across all 4 combinations."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rt = _ScreenChangeRuntime()

    @classmethod
    def tearDownClass(cls) -> None:
        profile_parent = cls.rt.profile_parent
        cls.rt.close()
        assert not os.path.exists(profile_parent), f"Disposable Chrome profile dir leaked: {profile_parent}"

    def test_case3_noscript_root_and_emergency_help_matrix(self) -> None:
        c = self.rt.chrome
        tid, sid = c.new_page(width=320, height=568, font_px=16)
        self.addCleanup(c.close_page, tid)
        c.set_script_disabled(sid, True)

        self.rt.proxy.reset_records()
        c.navigate(sid, f"{self.rt.base_url}/")
        c.wait_for(sid, "document.readyState === 'complete' && document.querySelector('main h1') !== null")
        time.sleep(0.1)

        root_proxy = self.rt.proxy.snapshot_records()
        root_api_calls = [r for r in root_proxy if r["path"].startswith("/api/")]
        self.assertEqual(len(root_api_calls), 0)

        root_matrix: dict[str, dict] = {}
        for label, w, h, fpx in VIEWPORT_MATRIX:
            c.set_viewport(sid, w, h)
            c.set_font_size(sid, fpx)
            c.eval_js(sid, "window.scrollTo(0, 0)")
            time.sleep(0.08)
            geom = _measure_geometry(c, sid)
            tab_order = _tab_order_from_top(c, sid)
            root_matrix[label] = {"geometry": geom, "tab_order": tab_order}
            self.assertEqual(geom["fontsPx"]["html"], float(fpx))
            self.assertTrue(geom["hasNoScriptLine"])
            self.assertEqual(geom["mainH1Text"], "If someone may be in danger")
            self.assertGreaterEqual(len(geom["mainGeometry"]["tel911List"]), 1)
            self.assertGreaterEqual(len(geom["mainGeometry"]["telCampusList"]), 1)
            self.assertGreaterEqual(len(geom["mainGeometry"]["telFacilitiesList"]), 1)

        # Activate /emergency-help link from GET / WITHOUT JavaScript via keyboard Enter.
        self.rt.proxy.reset_records()
        c.set_viewport(sid, 320, 568)
        c.set_font_size(sid, 16)
        c.eval_js(sid, "document.body.focus()")
        _tab_to(c, sid, "document.activeElement?.getAttribute('href') === '/emergency-help'")
        c.press_key(sid, "Enter")
        c.wait_for(sid, "location.pathname === '/emergency-help' && document.readyState === 'complete'")
        time.sleep(0.08)

        help_proxy = self.rt.proxy.snapshot_records()
        help_gets = [r for r in help_proxy if r["method"] == "GET" and r["path"] == "/emergency-help"]
        self.assertEqual(len(help_gets), 1)
        self.assertEqual(help_gets[0]["status"], 200)
        self.assertEqual([r for r in help_proxy if r["path"].startswith("/api/")], [])

        help_landmarks = c.eval_js(
            sid,
            """(() => ({
                headerCount: document.querySelectorAll('header').length,
                mainCount: document.querySelectorAll('main').length,
                hasDataEmergencyHelp: document.querySelector('main[data-emergency-help]') !== null,
                h1Text: document.querySelector('main h1')?.innerText?.trim() || null,
                hasBackToReportLink: document.querySelector('a[href="/"]') !== null,
                hasSelfEmergencyHelpLink: document.querySelector('a[href="/emergency-help"]') !== null,
            }))()""",
        )

        help_matrix: dict[str, dict] = {}
        for label, w, h, fpx in VIEWPORT_MATRIX:
            c.set_viewport(sid, w, h)
            c.set_font_size(sid, fpx)
            c.eval_js(sid, "window.scrollTo(0, 0)")
            time.sleep(0.08)
            geom = _measure_geometry(c, sid)
            tab_order = _tab_order_from_top(c, sid)
            help_matrix[label] = {"geometry": geom, "tab_order": tab_order}
            self.assertEqual(geom["fontsPx"]["html"], float(fpx))
            self.assertTrue(geom["hasNoScriptLine"])

        storage = _assert_zero_client_storage(self, c, sid)

        _record_observation(
            "case3_noscript_first_view",
            {
                "root_http_records": [r for r in root_proxy if not r["path"].startswith("/assets/")],
                "root_matrix": root_matrix,
                "help_http_records": [r for r in help_proxy if not r["path"].startswith("/assets/")],
                "help_landmarks": help_landmarks,
                "help_matrix": help_matrix,
                "storage": storage,
            },
        )


class Case4ModelUnavailableHelpAndMissingRoutesTest(unittest.TestCase):
    """Case 4: Open PG18 provider breaker + M04 Help paths + missing routes (JS on & JS off)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rt = _ScreenChangeRuntime()

    @classmethod
    def tearDownClass(cls) -> None:
        profile_parent = cls.rt.profile_parent
        cls.rt.close()
        assert not os.path.exists(profile_parent), f"Disposable Chrome profile dir leaked: {profile_parent}"

    def test_case4_open_breaker_help_paths_and_missing_routes(self) -> None:
        rls = self.rt.verify_spine_app_and_rls(self)
        breaker_info = self.rt.open_provider_breaker()
        self.assertTrue(breaker_info["is_open"])

        posture_resp = self.rt.http.get("/api/intake/safety-posture")
        self.assertEqual(posture_resp.status_code, 200)
        self.assertEqual(posture_resp.json(), {"elevate_safety_line": True})

        c = self.rt.chrome

        # ── Part A: GET / with breaker OPEN at 320x568 32px + mid-draft screen change ──
        tid, sid = c.new_page(width=320, height=568, font_px=32)
        self.addCleanup(c.close_page, tid)
        c.navigate(sid, f"{self.rt.base_url}/")
        c.wait_for(sid, "document.querySelector('section.intake-emergency-guidance') !== null")
        time.sleep(0.25)  # wait past POSTURE_EXPOSURE_MS to confirm guidance stays elevated

        _tab_to(c, sid, "document.activeElement?.id === 'content'")
        c.insert_text(sid, ORDINARY_DRAFT)
        sel_start, sel_end = _set_last_line_selection(c, sid)

        breaker_mid_draft: dict[str, dict] = {}
        for label, w, h, fpx in (
            ("breaker_320x568_32px", 320, 568, 32),
            ("breaker_568x320_32px", 568, 320, 32),
            ("breaker_back_320x568_32px", 320, 568, 32),
        ):
            c.set_viewport(sid, w, h)
            c.set_font_size(sid, fpx)
            time.sleep(0.1)
            snap = _measure_geometry(c, sid)
            breaker_mid_draft[label] = snap
            self.assertTrue(snap["intakeGuidancePresent"])
            self.assertFalse(snap["postureLayoutHold"]["present"])
            self.assertEqual(snap["activeElement"]["id"], "content")
            self.assertEqual(snap["draftState"]["selectionStart"], sel_start)
            self.assertEqual(snap["draftState"]["selectionEnd"], sel_end)

        # ── Part B1: Activate #standing-safety -> /emergency-help (M04-FF1 comparison) ──
        c.eval_js(sid, "document.body.focus()")
        _tab_to(
            c,
            sid,
            "document.activeElement?.getAttribute('href') === '/emergency-help' "
            "&& Boolean(document.activeElement?.closest('#standing-safety'))",
        )
        c.press_key(sid, "Enter")
        c.wait_for(sid, "location.pathname === '/emergency-help' && document.querySelector('main[data-emergency-help]') !== null")
        time.sleep(0.1)
        after_standing_nav = _measure_geometry(c, sid)
        c.press_key(sid, "Tab")
        next_tab_after_standing_nav = _active_summary(c, sid)

        # ── Part B2: Fresh GET / -> activate .intake-emergency-guidance -> /emergency-help ──
        tid2, sid2 = c.new_page(width=320, height=568, font_px=32)
        self.addCleanup(c.close_page, tid2)
        c.navigate(sid2, f"{self.rt.base_url}/")
        c.wait_for(sid2, "document.querySelector('section.intake-emergency-guidance a[href=\"/emergency-help\"]') !== null")
        time.sleep(0.15)
        c.eval_js(sid2, "document.body.focus()")
        _tab_to(
            c,
            sid2,
            "document.activeElement?.getAttribute('href') === '/emergency-help' "
            "&& Boolean(document.activeElement?.closest('.intake-emergency-guidance'))",
        )
        c.press_key(sid2, "Enter")
        c.wait_for(sid2, "location.pathname === '/emergency-help' && document.querySelector('main[data-emergency-help]') !== null")
        time.sleep(0.1)
        after_intake_guidance_nav = _measure_geometry(c, sid2)
        c.press_key(sid2, "Tab")
        next_tab_after_intake_guidance_nav = _active_summary(c, sid2)

        # ── Part C: Direct GET /emergency-help across all 4 combinations + 0 /api/ calls ──
        tid3, sid3 = c.new_page(width=320, height=568, font_px=16)
        self.addCleanup(c.close_page, tid3)
        self.rt.proxy.reset_records()
        c.navigate(sid3, f"{self.rt.base_url}/emergency-help")
        c.wait_for(sid3, "document.querySelector('main[data-emergency-help] h1') !== null")
        time.sleep(0.15)

        direct_help_proxy = self.rt.proxy.snapshot_records()
        direct_help_api_calls = [r for r in direct_help_proxy if r["path"].startswith("/api/")]
        self.assertEqual(len(direct_help_api_calls), 0)

        direct_help_matrix: dict[str, dict] = {}
        for label, w, h, fpx in VIEWPORT_MATRIX:
            c.set_viewport(sid3, w, h)
            c.set_font_size(sid3, fpx)
            c.eval_js(sid3, "window.scrollTo(0, 0)")
            time.sleep(0.1)
            geom = _measure_geometry(c, sid3)
            tab_order = _tab_order_from_top(c, sid3)
            direct_help_matrix[label] = {"geometry": geom, "tab_order": tab_order}
            self.assertEqual(geom["fontsPx"]["html"], float(fpx))
            self.assertTrue(geom["emergencyHelpPresent"])
            expected_margin = float(fpx * 8)  # 8rem
            self.assertAlmostEqual(
                geom["mainGeometry"]["helpLastParagraph"]["marginTopPx"],
                expected_margin,
                delta=1.0,
            )

        storage_help = _assert_zero_client_storage(self, c, sid3)

        # ── Part D: Missing routes (/help, /urgent, /safety, /emergency) with JS ON and JS OFF ──
        missing_js_on: dict[str, dict] = {}
        missing_js_off: dict[str, dict] = {}
        for path in ("/help", "/urgent", "/safety", "/emergency"):
            # JS ON
            tid_on, sid_on = c.new_page(width=320, height=568, font_px=32)
            try:
                self.rt.proxy.reset_records()
                c.navigate(sid_on, f"{self.rt.base_url}{path}")
                c.wait_for(sid_on, "document.querySelector('main[data-standing-safety-fallback] h1') !== null")
                time.sleep(0.08)
                recs = self.rt.proxy.snapshot_records()
                http_rec = next((r for r in recs if r["method"] == "GET" and r["path"] == path), None)
                api_recs = [r for r in recs if r["path"].startswith("/api/")]
                geom = _measure_geometry(c, sid_on)
                tabs = _tab_order_from_top(c, sid_on)
                self.assertEqual(http_rec["status"], 200)
                self.assertEqual(len(api_recs), 0)
                self.assertTrue(geom["fallbackPresent"])
                self.assertEqual(geom["mainH1Text"], "That page does not exist")
                missing_js_on[path] = {
                    "http_status": http_rec["status"],
                    "api_calls": len(api_recs),
                    "geometry": geom,
                    "tab_order": tabs,
                }
            finally:
                c.close_page(tid_on)

            # JS OFF
            tid_off, sid_off = c.new_page(width=320, height=568, font_px=32)
            try:
                c.set_script_disabled(sid_off, True)
                self.rt.proxy.reset_records()
                c.navigate(sid_off, f"{self.rt.base_url}{path}")
                c.wait_for(sid_off, "document.readyState === 'complete' && document.querySelector('main h1') !== null")
                time.sleep(0.08)
                recs = self.rt.proxy.snapshot_records()
                http_rec = next((r for r in recs if r["method"] == "GET" and r["path"] == path), None)
                api_recs = [r for r in recs if r["path"].startswith("/api/")]
                geom = _measure_geometry(c, sid_off)
                tabs = _tab_order_from_top(c, sid_off)
                self.assertEqual(http_rec["status"], 200)
                self.assertEqual(len(api_recs), 0)
                self.assertTrue(geom["hasNoScriptLine"])
                self.assertEqual(geom["mainH1Text"], "If someone may be in danger")
                missing_js_off[path] = {
                    "http_status": http_rec["status"],
                    "api_calls": len(api_recs),
                    "geometry": geom,
                    "tab_order": tabs,
                }
            finally:
                c.close_page(tid_off)

        _record_observation(
            "case4_model_unavailable_help_and_missing_routes",
            {
                "rls": rls,
                "breaker": breaker_info,
                "breaker_mid_draft": breaker_mid_draft,
                "nav_from_standing_safety": {
                    "geometry": after_standing_nav,
                    "next_tab": next_tab_after_standing_nav,
                },
                "nav_from_intake_guidance": {
                    "geometry": after_intake_guidance_nav,
                    "next_tab": next_tab_after_intake_guidance_nav,
                },
                "direct_help_api_calls": len(direct_help_api_calls),
                "direct_help_matrix": direct_help_matrix,
                "storage_help": storage_help,
                "missing_routes_js_on": missing_js_on,
                "missing_routes_js_off": missing_js_off,
            },
        )


if __name__ == "__main__":
    unittest.main()
