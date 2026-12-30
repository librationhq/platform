"""Independent bounded #1182 baseline on pinned main@22635aeb:
two-seat on-call handover under real PostgreSQL notice-lock contention
(Experiment A) and simulated local DB clock correction (Experiment B).

Runs against:
  - real PostgreSQL 18 via `db_util.start_db()`/`stop_db()` (`SPINE_TEST_WORKER=5851`),
    runtime role `spine_app` (`NOSUPERUSER NOBYPASSRLS`) under `FORCE ROW LEVEL SECURITY`;
  - live loopback FastAPI/uvicorn serving built `web/dist` + live console API;
  - real headless Google Chrome 159 over loopback CDP (non-loopback hosts blocked);
  - separate-process `verifier/verify_libration_export.py` with OpenSSL 3.5.9,
    local self-contained RFC-3161 TSA, pinned `--ca`, and pinned `--head`.

Fictional register only (`@example.edu`, `+12015550171`..`+12015550179`, zero
personal names). Zero OS clock changes; local PostgreSQL `db_util.step_clock`
is used ONLY in Experiment B (explicitly labeled SIMULATED) and always reset
via `db_util.reset_clock`.
"""
from __future__ import annotations

import base64
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import json
import logging
import os
import pathlib
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock
from urllib.parse import urlparse
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import httpx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify import owed  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.provider import SendRefused  # noqa: E402
from packages.spine.notify.restore_reach import open_restore_reach_tasks  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card,
    checkpoint_tenant,
    local_tsa_signer,
)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OPENSSL_3_BIN = "/opt/homebrew/opt/openssl@3.5/bin/openssl"
VERIFIER_PATH = REPO / "verifier" / "verify_libration_export.py"

APP_LOGIN = "inv1182_backup_app"
APP_PASSWORD = "inv1182-backup-fictional"
SEAT_PASSWORD = "meridian-sandbox"
SESSION_SECRET = "inv1182-backup-lock-baseline-secret"
CAMPUS_TZ = "America/Los_Angeles"

# Isolated synthetic tenants (one per scenario so roster/role state never leaks).
TENANT_A = "00000000-0000-4000-8000-00000000118a"
TENANT_B1A = "00000000-0000-4000-8000-00000000118b"
TENANT_B1B = "00000000-0000-4000-8000-00000000118c"
TENANT_B2 = "00000000-0000-4000-8000-00000000118d"

# Fictional NANP numbers strictly in +12015550171..+12015550179.
PHONE_MEMBER_A1 = "+12015550171"
PHONE_MEMBER_A2 = "+12015550172"
PHONE_MEMBER_B1A = "+12015550173"
PHONE_ROSTER_PRIMARY = "+12015550174"
PHONE_ROSTER_BACKUP = "+12015550175"
PHONE_MEMBER_B1B = "+12015550176"
PHONE_MEMBER_B2 = "+12015550177"
PHONE_ROSTER_PRIMARY_B = "+12015550178"
PHONE_ROSTER_BACKUP_B = "+12015550179"

BASE_FIXTURE_NOW = datetime(2026, 8, 14, 14, 0, tzinfo=timezone.utc)


def _daytime(_moment):
    return "business_hours"


def _parse_iso(value: str | datetime) -> datetime:
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(value)


def _iso(value: datetime | None) -> str | None:
    return None if value is None else value.astimezone(timezone.utc).isoformat()


class _FakeSmsRefusingWire:
    """In-process fake SMS seam (zero network calls): refuses named member
    numbers so real dispatch opens restore-reach tasks immediately."""

    wire = "fake"

    def __init__(self, refuse_endpoints: set[str]):
        self.refuse_endpoints = set(refuse_endpoints)
        self.sent: list[str] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        if endpoint in self.refuse_endpoints:
            raise SendRefused("fictional local SMS seam refused this endpoint")
        return f"SM-FAKE-{str(client_ref)[:12]}"

    def lookup(self, *, client_ref):
        return None


class _FakeEmailWire:
    """In-process fake email seam (zero network calls)."""

    wire = "fake"

    def __init__(self):
        self.sent: list[str] = []

    def send(self, *, endpoint, subject, body, client_ref):
        self.sent.append(endpoint)
        return f"SES-FAKE-{str(client_ref)[:12]}"

    def lookup(self, *, client_ref):
        return None


class _LogCaptureHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.records: list[tuple[str, str]] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append((record.levelname, record.getMessage()))


class _LoopbackWebSocket:
    """Minimal stdlib RFC-6455 client strictly pinned to loopback CDP."""

    def __init__(self, ws_url: str, timeout: float = 20.0):
        parsed = urlparse(ws_url)
        if parsed.scheme != "ws" or parsed.hostname not in ("127.0.0.1", "localhost"):
            raise ValueError(f"Refusing non-loopback WebSocket URL: {ws_url!r}")
        port = parsed.port or 80
        path = parsed.path + (f"?{parsed.query}" if parsed.query else "")
        self.sock = socket.create_connection((parsed.hostname, port), timeout=timeout)
        self.sock.settimeout(timeout)
        self._buf = bytearray()
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {parsed.hostname}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))
        while b"\r\n\r\n" not in self._buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("WebSocket handshake closed before headers")
            self._buf.extend(chunk)
        sep = self._buf.index(b"\r\n\r\n")
        header_bytes = bytes(self._buf[:sep])
        del self._buf[:sep + 4]
        status_line = header_bytes.split(b"\r\n", 1)[0]
        if b" 101 " not in status_line:
            raise RuntimeError(f"WebSocket upgrade failed: {status_line!r}")

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise EOFError("WebSocket closed unexpectedly")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def send_text(self, text: str) -> None:
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])
        n = len(payload)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", n))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", n))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _send_pong(self, payload: bytes) -> None:
        mask = os.urandom(4)
        header = bytearray([0x8A, 0x80 | len(payload)])
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def recv_text(self) -> str:
        fragments: list[bytes] = []
        while True:
            b1, b2 = self._read_exact(2)
            fin = bool(b1 & 0x80)
            opcode = b1 & 0x0F
            masked = bool(b2 & 0x80)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._read_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._read_exact(8))[0]
            mask_key = self._read_exact(4) if masked else None
            data = self._read_exact(length)
            if mask_key is not None:
                data = bytes(b ^ mask_key[i % 4] for i, b in enumerate(data))
            if opcode == 0x9:  # ping
                self._send_pong(data)
                continue
            if opcode == 0xA:  # pong
                continue
            if opcode == 0x8:  # close
                raise EOFError("WebSocket closed by remote peer")
            if opcode in (0x1, 0x0):
                fragments.append(data)
                if fin:
                    return b"".join(fragments).decode("utf-8")

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


class _HeadlessChrome:
    """Real headless Google Chrome 159 driver over loopback CDP with non-loopback
    host resolution blocked."""

    def __init__(self):
        self._profile = tempfile.mkdtemp(prefix="inv1182-chrome-")
        self._stderr_file = open(
            os.path.join(self._profile, "chrome-stderr.log"), "wb"
        )
        cmd = [
            CHROME_BIN,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--metrics-recording-only",
            "--mute-audio",
            "--window-size=1280,1100",
            f"--user-data-dir={self._profile}",
            "--remote-debugging-port=0",
            "--remote-debugging-address=127.0.0.1",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost",
            "about:blank",
        ]
        self.proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=self._stderr_file,
            stdin=subprocess.DEVNULL,
        )
        self._ws: _LoopbackWebSocket | None = None
        self._next_id = 0
        self.version_info: dict = {}
        try:
            port = self._wait_for_devtools_port()
            self.version_info = self._http_json(f"http://127.0.0.1:{port}/json/version")
            targets = self._http_json(f"http://127.0.0.1:{port}/json/list")
            page_ws = next(
                t["webSocketDebuggerUrl"]
                for t in targets
                if t.get("type") == "page" and t.get("webSocketDebuggerUrl")
            )
            self._ws = _LoopbackWebSocket(page_ws)
            self.send("Page.enable")
            self.send("Runtime.enable")
            self.send("DOM.enable")
        except Exception:
            self.close()
            raise

    def _wait_for_devtools_port(self, timeout: float = 20.0) -> int:
        port_file = os.path.join(self._profile, "DevToolsActivePort")
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(f"Chrome exited early with code {self.proc.returncode}")
            if os.path.isfile(port_file):
                text = pathlib.Path(port_file).read_text(encoding="utf-8", errors="replace")
                lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
                if lines and lines[0].isdigit():
                    return int(lines[0])
            time.sleep(0.05)
        raise TimeoutError("Timed out waiting for Chrome DevToolsActivePort")

    @staticmethod
    def _http_json(url: str):
        with urllib.request.urlopen(url, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def send(self, method: str, params: dict | None = None) -> dict:
        assert self._ws is not None
        self._next_id += 1
        req_id = self._next_id
        payload = {"id": req_id, "method": method}
        if params:
            payload["params"] = params
        self._ws.send_text(json.dumps(payload))
        while True:
            raw = self._ws.recv_text()
            msg = json.loads(raw)
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})

    def navigate(self, url: str) -> None:
        self.send("Page.navigate", {"url": url})

    def eval_js(self, expr: str):
        res = self.send(
            "Runtime.evaluate",
            {"expression": expr, "awaitPromise": True, "returnByValue": True},
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_for(self, js_expr: str, *, timeout: float = 15.0, desc: str = ""):
        deadline = time.monotonic() + timeout
        last = None
        while time.monotonic() < deadline:
            last = self.eval_js(js_expr)
            if last:
                return last
            time.sleep(0.05)
        body = self.eval_js("document.body ? document.body.innerText.slice(0, 1200) : ''")
        raise AssertionError(
            f"Timed out waiting for {desc or js_expr!r} (last={last!r}); body={body!r}"
        )

    def clear_cookies(self) -> None:
        self.send("Network.clearBrowserCookies")

    def sign_in(self, base_url: str, handle: str, password: str) -> None:
        self.clear_cookies()
        self.navigate(f"{base_url}/console")
        self.wait_for(
            "Boolean(document.getElementById('op-handle') && document.getElementById('op-password'))",
            desc="sign-in form",
        )
        self.eval_js(
            f"""(() => {{
                const setVal = (id, val) => {{
                    const el = document.getElementById(id);
                    const setter = Object.getOwnPropertyDescriptor(
                        window.HTMLInputElement.prototype, 'value'
                    ).set;
                    setter.call(el, val);
                    el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                }};
                setVal('op-handle', {json.dumps(handle)});
                setVal('op-password', {json.dumps(password)});
            }})()"""
        )
        self.wait_for(
            "Boolean(document.querySelector('form button[type=\"submit\"]:not(:disabled)'))",
            desc="enabled sign-in submit",
        )
        self.eval_js("document.querySelector('form button[type=\"submit\"]').click()")
        self.wait_for(
            f"""Boolean(
                document.body &&
                document.body.innerText.includes({json.dumps(handle)}) &&
                document.querySelector('section[aria-label=\"Unreached — the last inch\"]') &&
                document.querySelector('section[aria-label=\"Dispatch — pages, assignments and follow-ups\"]')
            )""",
            desc=f"signed-in console panels for {handle}",
        )

    def snapshot_panels(self) -> dict:
        return self.eval_js(
            """(() => {
                const esc = document.querySelector('section[aria-label="Unreached — the last inch"]');
                const disp = document.querySelector('section[aria-label="Dispatch — pages, assignments and follow-ups"]');
                const escRows = esc ? Array.from(esc.querySelectorAll('.esc')).map((row) => ({
                    kick: row.querySelector('.esckick')?.textContent?.trim() || null,
                    who: row.querySelector('.escwho')?.textContent?.trim() || null,
                    why: row.querySelector('.escwhy')?.textContent?.trim() || null,
                    holder: row.querySelector('.escholder')?.textContent?.trim() || null,
                    hasCloseBtn: Boolean(row.querySelector('button.signhold')),
                    closeBtnText: row.querySelector('button.signhold')?.textContent?.trim() || null,
                })) : [];
                const dispRows = disp ? Array.from(disp.querySelectorAll('.esc')).map((row) => ({
                    kick: row.querySelector('.esckick')?.textContent?.trim() || null,
                    who: row.querySelector('.escwho')?.textContent?.trim() || null,
                    meta: row.querySelector('.escmeta')?.textContent?.trim() || null,
                })) : [];
                return {
                    escCalm: esc?.querySelector('.esccalm')?.textContent?.trim() || null,
                    escRefused: esc?.querySelector('.escrefused')?.textContent?.trim() || null,
                    escRows,
                    dispCalm: disp?.querySelector('.esccalm')?.textContent?.trim() || null,
                    dispRefused: disp?.querySelector('.escrefused')?.textContent?.trim() || null,
                    dispRows,
                };
            })()"""
        )

    def hold_close_escalation(self, task_id: str, reason: str) -> dict:
        """Drive the real 900ms pointer-hold Close ceremony on Escalations.tsx."""
        self.wait_for(
            f"Boolean(document.getElementById('walk-{task_id}') && document.getElementById('close-{task_id}'))",
            desc=f"escalation row controls for {task_id}",
        )
        self.eval_js(
            f"""(() => {{
                const input = document.getElementById({json.dumps(f'walk-{task_id}')});
                const setter = Object.getOwnPropertyDescriptor(
                    window.HTMLInputElement.prototype, 'value'
                ).set;
                setter.call(input, {json.dumps(reason)});
                input.dispatchEvent(new Event('input', {{ bubbles: true }}));
                const btn = document.getElementById({json.dumps(f'close-{task_id}')});
                btn.scrollIntoView({{ block: 'center' }});
            }})()"""
        )
        self.wait_for(
            f"!document.getElementById({json.dumps(f'close-{task_id}')}).disabled",
            desc=f"enabled close button for {task_id}",
        )
        rect = self.eval_js(
            f"""(() => {{
                const r = document.getElementById({json.dumps(f'close-{task_id}')}).getBoundingClientRect();
                return {{ x: r.left + r.width / 2, y: r.top + r.height / 2, width: r.width, height: r.height }};
            }})()"""
        )
        cx, cy = float(rect["x"]), float(rect["y"])
        self.send("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": cx, "y": cy})
        self.send(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": cx, "y": cy, "button": "left", "buttons": 1, "clickCount": 1},
        )
        time.sleep(0.25)
        during_holding = bool(
            self.eval_js(
                f"Boolean(document.getElementById({json.dumps(f'close-{task_id}')})?.classList.contains('holding'))"
            )
        )
        time.sleep(0.85)  # total hold ~1100ms > HOLD_MS (900ms)
        self.send(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": cx, "y": cy, "button": "left", "buttons": 0, "clickCount": 1},
        )
        self.wait_for(
            f"!document.getElementById({json.dumps(f'close-{task_id}')})",
            desc=f"closed row removed for {task_id}",
        )
        return {"during_holding_class": during_holding, "click_point": {"x": cx, "y": cy}}

    def close(self) -> None:
        if self._ws is not None:
            try:
                self.send("Browser.close")
            except Exception:
                pass
            self._ws.close()
            self._ws = None
        if self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(timeout=5)
        try:
            self._stderr_file.close()
        except Exception:
            pass
        shutil.rmtree(self._profile, ignore_errors=True)


class _LiveConsoleServer:
    """In-process loopback uvicorn server hosting real FastAPI + built `web/dist`."""

    def __init__(self, asgi_app):
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        self.port = sock.getsockname()[1]
        sock.close()
        self.base_url = f"http://127.0.0.1:{self.port}"
        config = uvicorn.Config(
            asgi_app,
            host="127.0.0.1",
            port=self.port,
            log_level="warning",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(
            target=self._server.run, name="inv1182-uvicorn", daemon=True
        )
        self._thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if self._server.started:
                return
            time.sleep(0.05)
        raise TimeoutError("Timed out waiting for uvicorn console server")

    def close(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10)


class Sweep1182BackupLockBaseline(unittest.TestCase):
    """Empirical baseline on pinned main@22635aeb for #1182 follow-up:
      - Experiment A: lock-blocked handover (`FOR NO KEY UPDATE`), public reads,
        Chrome 159 rendering, uncontended & lock-contended Close, and separate-
        process `verify_libration_export.py` GREEN export audit.
      - Experiment B: SIMULATED local PostgreSQL DB clock correction (Sub-cases
        B1-a, B1-b, and B2) via `db_util.step_clock` with guaranteed reset.
    """

    @classmethod
    def setUpClass(cls):
        cls._env_patch = mock.patch.dict(os.environ)
        cls._env_patch.start()
        cls.addClassCleanup(cls._env_patch.stop)

        # Ensure OpenSSL 3.5.9 is first on PATH for local TSA creation/signing
        # while verify_libration_export.py also receives --openssl explicitly.
        openssl_dir = str(pathlib.Path(OPENSSL_3_BIN).parent)
        os.environ["PATH"] = f"{openssl_dir}:{os.environ.get('PATH', '')}"

        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        cls.owner_conn = psycopg.connect(
            db_util.DSN, autocommit=True, application_name="inv1182-owner"
        )
        cls.addClassCleanup(cls.owner_conn.close)

        with cls.owner_conn.cursor() as cur:
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind = 'edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
            cur.execute(
                f"CREATE ROLE {APP_LOGIN} LOGIN PASSWORD '{APP_PASSWORD}' "
                "NOSUPERUSER NOBYPASSRLS"
            )
            cur.execute(f"GRANT spine_app TO {APP_LOGIN}")
        cls.addClassCleanup(cls._drop_app_login)

        cls.app_dsn = (
            f"postgresql://{APP_LOGIN}:{APP_PASSWORD}@127.0.0.1:{db_util.PORT}/postgres"
            "?options=-c%20role%3Dspine_app"
        )
        os.environ["SPINE_DATABASE_URL"] = cls.app_dsn
        os.environ["SPINE_TENANT_ID"] = TENANT_A
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET

        from packages.spine.api.app import app as fastapi_app

        cls.server = _LiveConsoleServer(fastapi_app)
        cls.addClassCleanup(cls.server.close)

        cls.tsa_dir = tempfile.mkdtemp(prefix="inv1182-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir, name="Baseline Backup TSA")
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        cls.trusted_ca_pem = pathlib.Path(cls.ca_path).read_bytes()

        cls.chrome = _HeadlessChrome()
        cls.addClassCleanup(cls.chrome.close)

    @classmethod
    def _drop_app_login(cls):
        try:
            with psycopg.connect(db_util.DSN, autocommit=True) as c:
                c.execute(
                    "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                    "WHERE usename = %s",
                    (APP_LOGIN,),
                )
                c.execute(f"DROP ROLE IF EXISTS {APP_LOGIN}")
        except Exception:
            pass

    def _app_conn(
        self, tenant_id: str, *, app_name: str, autocommit: bool = True
    ) -> psycopg.Connection:
        conn = psycopg.connect(
            self.app_dsn, autocommit=autocommit, application_name=app_name
        )
        self.addCleanup(conn.close)
        if autocommit:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        else:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            conn.commit()
        return conn

    def _clock_ts(self) -> datetime:
        """Wall-clock `pg_catalog.clock_timestamp()` from PostgreSQL."""
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT pg_catalog.clock_timestamp()")
            return cur.fetchone()[0]

    def _db_now(self, conn: psycopg.Connection | None = None) -> datetime:
        """Active session `now()` (reflects `test_clock.now()` when stepped)."""
        target = conn or self.owner_conn
        with target.cursor() as cur:
            cur.execute("SELECT now()")
            return cur.fetchone()[0]

    def _seed_campus(self, tenant_id: str, slug: str, display_name: str, space_id: str) -> str:
        release_id = f"{slug}-graph/v1"
        with self.owner_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic, timezone) VALUES (%s, %s, %s, true, %s)",
                (tenant_id, slug, display_name, CAMPUS_TZ),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s, 'graph', 'baseline-fixture', "
                "'2026-12-30', %s) ON CONFLICT DO NOTHING",
                (release_id, f"synthetic campus {slug}"),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s, %s, %s, %s)",
                (
                    tenant_id,
                    release_id,
                    self.ontology,
                    json.dumps({"source": "synthetic baseline", "ingestion_run": slug}),
                ),
            )
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s, %s, %s, %s, 'space', %s, "
                "'asserted_fact', '{\"source_document\":\"baseline.pdf\"}')",
                (tenant_id, release_id, self.ontology, space_id, f"Baseline Hall {slug}"),
            )
        return release_id

    def _seed_operator(
        self, tenant_id: str, handle: str, display_name: str, *, role: str | None = None
    ) -> None:
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                "password_hash, active) VALUES (%s, %s, %s, "
                "crypt(%s, gen_salt('bf')), true)",
                (tenant_id, handle, display_name, SEAT_PASSWORD),
            )
            if role is not None:
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, "
                    "zone, granted_by) VALUES (%s, %s, %s, NULL, 'baseline:seed')",
                    (tenant_id, handle, role),
                )

    def _set_operator_active(self, tenant_id: str, handle: str, active: bool) -> None:
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "UPDATE spine.operators SET active = %s "
                "WHERE tenant_id = %s AND handle = %s",
                (active, tenant_id, handle),
            )

    def _seed_member(self, tenant_id: str, space_id: str, member_ref: str, sms: str) -> None:
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, "
                "relation, valid_from, source, as_of, mirrored_at) "
                "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                (
                    tenant_id,
                    member_ref,
                    space_id,
                    BASE_FIXTURE_NOW - timedelta(days=30),
                    BASE_FIXTURE_NOW - timedelta(hours=1),
                    BASE_FIXTURE_NOW,
                ),
            )
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, "
                "endpoint, source, as_of, mirrored_at, opted_out) "
                "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s, false)",
                (
                    tenant_id,
                    member_ref,
                    sms,
                    BASE_FIXTURE_NOW - timedelta(hours=1),
                    BASE_FIXTURE_NOW,
                ),
            )

    def _create_card(self, tenant_id: str) -> str:
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'triaged', 'none', 'none') RETURNING card_id::text",
                (tenant_id,),
            )
            return cur.fetchone()[0]

    @contextmanager
    def _signed_client(self, tenant_id: str, handle: str):
        os.environ["SPINE_TENANT_ID"] = tenant_id
        with httpx.Client(base_url=self.server.base_url, timeout=30.0) as client:
            r = client.post(
                "/api/console/session/login",
                json={"handle": handle, "password": SEAT_PASSWORD},
            )
            self.assertEqual(r.status_code, 200, f"login failed for {handle}: {r.text}")
            yield client

    def _set_roster(
        self,
        tenant_id: str,
        by_handle: str,
        primary_ref: str,
        primary_ep: str,
        backup_ref: str,
        backup_ep: str,
    ) -> dict:
        with self._signed_client(tenant_id, by_handle) as client:
            r = client.put(
                "/api/console/oncall/roster",
                json={
                    "primary_ref": primary_ref,
                    "primary_endpoint": primary_ep,
                    "backup_ref": backup_ref,
                    "backup_endpoint": backup_ep,
                },
            )
            self.assertEqual(r.status_code, 200, r.text)
            return r.json()

    def _approve_notice(
        self,
        conn: psycopg.Connection,
        tenant_id: str,
        card_id: str,
        space_id: str,
        approver_handle: str,
        owner_ref: str,
        *,
        urgency: str = "urgent",
    ) -> str:
        drafted = assess_and_draft(
            conn,
            tenant_id=tenant_id,
            card_id=card_id,
            entities=[space_id],
            owner_ref=owner_ref,
            now=BASE_FIXTURE_NOW,
            urgency=urgency,
        )
        notice_id = str(drafted["notice_id"])
        with self._signed_client(tenant_id, approver_handle) as client:
            nr = client.get(f"/api/console/cards/{card_id}/notices")
            self.assertEqual(nr.status_code, 200, nr.text)
            digest = next(
                n["rendering_hash"]
                for n in nr.json()["notices"]
                if n["notice_id"] == notice_id
            )
            ar = client.post(
                f"/api/console/notices/{notice_id}/approve",
                json={
                    "reason": "approved baseline outage guidance for affected space",
                    "rendering_hash": digest,
                },
            )
            self.assertEqual(ar.status_code, 200, ar.text)
        return notice_id

    def _holdings(self, tenant_id: str, task_id: str) -> list[dict]:
        cols = (
            "holding_id",
            "holder_ref",
            "basis",
            "assigned_at",
            "ack_window_minutes",
            "window_source",
            "ack_deadline",
            "acked_at",
            "acked_by",
            "ended_at",
            "ended_reason",
            "from_holding",
        )
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT holding_id::text, holder_ref, basis, assigned_at, "
                "ack_window_minutes, window_source, ack_deadline, acked_at, "
                "acked_by, ended_at, ended_reason, from_holding::text "
                "FROM spine.last_inch_holders "
                "WHERE tenant_id = %s AND task_id = %s "
                "ORDER BY (from_holding IS NOT NULL), assigned_at, holding_id",
                (tenant_id, task_id),
            )
            rows = cur.fetchall()
        # Reorder along the actual from_holding chain when timestamps move backward.
        by_id = {r[0]: dict(zip(cols, r)) for r in rows}
        ordered: list[dict] = []
        seen: set[str] = set()
        roots = [d for d in by_id.values() if d["from_holding"] is None]
        for root in roots:
            cur_row = root
            while cur_row is not None and cur_row["holding_id"] not in seen:
                ordered.append(cur_row)
                seen.add(cur_row["holding_id"])
                nxt = next(
                    (
                        d
                        for d in by_id.values()
                        if d["from_holding"] == cur_row["holding_id"]
                    ),
                    None,
                )
                cur_row = nxt
        for d in by_id.values():
            if d["holding_id"] not in seen:
                ordered.append(d)
        return ordered

    def _task_row(self, tenant_id: str, task_id: str) -> dict:
        cols = (
            "task_id",
            "notice_id",
            "member_ref",
            "reason",
            "high_need",
            "opened_at",
            "resolved_at",
            "resolved_by",
            "resolved_reason",
        )
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            cur.execute(
                "SELECT task_id::text, notice_id::text, member_ref, reason, "
                "high_need, opened_at, resolved_at, resolved_by, resolved_reason "
                "FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND task_id = %s",
                (tenant_id, task_id),
            )
            row = cur.fetchone()
            self.assertIsNotNone(row, f"task {task_id} not found")
            return dict(zip(cols, row))

    def _wait_for_blocked_backend(
        self,
        *,
        blocker_pid: int,
        app_name: str | None = None,
        query_fragment: str | None = None,
        timeout: float = 15.0,
    ) -> dict:
        """Poll `pg_stat_activity` + `pg_locks` to confirm a backend is genuinely
        blocked waiting on `blocker_pid` and return its exact `xact_start`."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            with self.owner_conn.cursor() as cur:
                cur.execute(
                    "SELECT a.pid, a.usename, a.application_name, a.state, "
                    "a.wait_event_type, a.wait_event, a.xact_start, "
                    "a.query_start, a.query, pg_blocking_pids(a.pid) "
                    "FROM pg_stat_activity a "
                    "WHERE a.pid <> pg_backend_pid() "
                    "  AND a.wait_event_type = 'Lock' "
                    "  AND %s = ANY(pg_blocking_pids(a.pid))",
                    (blocker_pid,),
                )
                candidates = cur.fetchall()
                for row in candidates:
                    (
                        pid,
                        usename,
                        aname,
                        state,
                        wet,
                        we,
                        xact_start,
                        query_start,
                        query,
                        blockers,
                    ) = row
                    if app_name is not None and aname != app_name:
                        continue
                    if query_fragment is not None and query_fragment not in (query or ""):
                        continue
                    cur.execute(
                        "SELECT locktype, mode, granted, relation::regclass::text "
                        "FROM pg_locks WHERE pid = %s ORDER BY granted, locktype, mode",
                        (pid,),
                    )
                    locks = [
                        {
                            "locktype": lt,
                            "mode": mode,
                            "granted": granted,
                            "relation": rel,
                        }
                        for lt, mode, granted, rel in cur.fetchall()
                    ]
                    if any(not lk["granted"] for lk in locks):
                        return {
                            "pid": pid,
                            "usename": usename,
                            "application_name": aname,
                            "state": state,
                            "wait_event_type": wet,
                            "wait_event": we,
                            "xact_start": xact_start,
                            "query_start": query_start,
                            "query": query,
                            "blocking_pids": list(blockers),
                            "locks": locks,
                        }
            time.sleep(0.03)
        raise TimeoutError(
            f"Timed out waiting for backend blocked by pid={blocker_pid} "
            f"(app_name={app_name!r}, query_fragment={query_fragment!r})"
        )

    def test_01_experiment_a_lock_blocked_handover_close_and_export(self):
        """Experiment A: two-seat on-call roster (`roster-primary` -> `roster-backup`),
        holder departs, real worker handover (`open_restore_reach_tasks` /
        `owed.hold_unheld`) genuinely blocked on notice `FOR NO KEY UPDATE` lock,
        all public reads + Chrome 159 panels observed during the wait and after
        release, uncontended and lock-contended `Close`, and separate-process
        `verify_libration_export.py` GREEN verification."""
        # 1. Verify runtime role (`spine_app`, NOSUPERUSER NOBYPASSRLS) and
        #    FORCE ROW LEVEL SECURITY on the four target tables.
        app_conn = self._app_conn(TENANT_A, app_name="exp-a-main")
        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, "
                "(SELECT rolsuper FROM pg_roles WHERE rolname = current_user), "
                "(SELECT rolbypassrls FROM pg_roles WHERE rolname = current_user)"
            )
            role_name, is_super, bypass_rls = cur.fetchone()
        self.assertEqual((role_name, is_super, bypass_rls), ("spine_app", False, False))

        with self.owner_conn.cursor() as cur:
            cur.execute(
                "SELECT c.relname, c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = 'spine' "
                "  AND c.relname = ANY(%s) ORDER BY c.relname",
                (["events", "last_inch_holders", "notices", "restore_reach_tasks"],),
            )
            rls_rows = cur.fetchall()
        self.assertEqual(
            rls_rows,
            [
                ("events", True, True),
                ("last_inch_holders", True, True),
                ("notices", True, True),
                ("restore_reach_tasks", True, True),
            ],
        )

        # Verify built web/dist console SPA is actually served at /console.
        with httpx.Client(base_url=self.server.base_url, timeout=10.0) as raw:
            spa = raw.get("/console")
            self.assertEqual(spa.status_code, 200)
            self.assertIn('<div id="root"', spa.text)

        # 2. Seed isolated campus TA, two-seat roster, unassigned Card A, Notice A.
        space_a = "space-exp-a-1"
        self._seed_campus(TENANT_A, "backup-lock-a", "Backup Lock Campus A", space_a)
        self._seed_operator(TENANT_A, "roster-primary", "Roster Primary Seat")
        self._seed_operator(TENANT_A, "roster-backup", "Roster Backup Seat")
        self._seed_operator(
            TENANT_A, "approver-a", "Campus Approver Seat", role="approver"
        )
        self._set_roster(
            TENANT_A,
            "approver-a",
            "roster-primary",
            PHONE_ROSTER_PRIMARY,
            "roster-backup",
            PHONE_ROSTER_BACKUP,
        )
        self._seed_member(TENANT_A, space_a, "member-lock-1", PHONE_MEMBER_A1)
        card_a = self._create_card(TENANT_A)
        notice_a = self._approve_notice(
            app_conn, TENANT_A, card_a, space_a, "approver-a", owner_ref="duty-seat-a"
        )

        # Run real worker beat with local fake SMS seam refusing member-lock-1.
        beat_out = worker.beat(
            app_conn,
            tenant_id=TENANT_A,
            adapter=_FakeSmsRefusingWire({PHONE_MEMBER_A1}),
            email_adapter=_FakeEmailWire(),
            window_at=_daytime,
            now=BASE_FIXTURE_NOW,
            send_clock=self._db_now(app_conn),
        )
        for organ in ("dispatch", "last_inch", "chain"):
            self.assertNotIn(organ, beat_out["errors"], beat_out["errors"])

        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "SELECT task_id::text FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND notice_id = %s AND member_ref = 'member-lock-1'",
                (TENANT_A, notice_a),
            )
            task_1 = cur.fetchone()[0]
        t1_row = self._task_row(TENANT_A, task_1)
        h1_list = self._holdings(TENANT_A, task_1)
        self.assertEqual(len(h1_list), 1)
        h1 = h1_list[0]
        self.assertEqual(h1["holder_ref"], "roster-primary")
        self.assertEqual(h1["basis"], "on_call_contact")
        self.assertIsNone(h1["ended_at"])

        # Confirm restore_reach.opened is already folded into spine.events.
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "SELECT seq, recorded_at, payload FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'restore_reach.opened' "
                "  AND payload->>'task_id' = %s",
                (TENANT_A, card_a, task_1),
            )
            opened_ev = cur.fetchone()
        self.assertIsNotNone(opened_ev, "restore_reach.opened was not folded")
        opened_seq, opened_recorded_at, opened_payload = opened_ev
        self.assertEqual(opened_payload["holder"], "roster-primary")
        self.assertEqual(opened_payload["basis"], "on_call_contact")
        self.assertEqual(_parse_iso(opened_payload["ack_deadline"]), h1["ack_deadline"])

        # 3. Depart roster-primary (`active = false`), leaving roster-backup active.
        self._set_operator_active(TENANT_A, "roster-primary", False)

        # 4. Controlled lock-contention harness: hold real FOR NO KEY UPDATE on notice_a.
        lock_conn = self._app_conn(
            TENANT_A, app_name="exp-a-lock-holder", autocommit=False
        )
        with lock_conn.cursor() as cur:
            cur.execute("SELECT pg_backend_pid()")
            lock_pid = cur.fetchone()[0]
            cur.execute(
                "SELECT notice_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s FOR NO KEY UPDATE",
                (TENANT_A, notice_a),
            )
            self.assertEqual(str(cur.fetchone()[0]), notice_a)

        # Launch real worker handover in a concurrent thread (`open_restore_reach_tasks`
        # calls `owed.hold_unheld` first under the notice lock).
        worker_conn = self._app_conn(
            TENANT_A, app_name="exp-a-worker", autocommit=True
        )
        worker_exc: list[BaseException] = []
        worker_done = threading.Event()

        def _run_worker():
            try:
                open_restore_reach_tasks(
                    worker_conn, tenant_id=TENANT_A, notice_id=notice_a
                )
            except BaseException as exc:  # pragma: no cover - surfaced below
                worker_exc.append(exc)
            finally:
                worker_done.set()

        worker_thread = threading.Thread(target=_run_worker, name="exp-a-worker-thr")
        worker_thread.start()

        try:
            # Prove via pg_stat_activity + pg_locks that exp-a-worker is genuinely
            # blocked waiting on exp-a-lock-holder's notice lock.
            blocked_info = self._wait_for_blocked_backend(
                blocker_pid=lock_pid, app_name="exp-a-worker"
            )
            t_worker_tx_start = blocked_info["xact_start"]
            self.assertIn(lock_pid, blocked_info["blocking_pids"])
            self.assertIn("FOR NO KEY UPDATE", blocked_info["query"])

            # Wait genuine real elapsed time (zero OS clock change, zero step_clock)
            # so T_worker_tx_start < T_nobody_read_start is indisputable.
            time.sleep(1.5)

            # 5. While worker is blocked on notice_a, perform ALL public operator
            #    reads as roster-backup + inspect real headless Chrome 159 panels.
            os.environ["SPINE_TENANT_ID"] = TENANT_A
            read_windows: dict[str, dict] = {}
            t_nobody_read_start = self._clock_ts()

            with self._signed_client(TENANT_A, "roster-backup") as bclient:
                # (a) GET /api/console/escalations
                s0 = self._clock_ts()
                r_esc = bclient.get("/api/console/escalations")
                e0 = self._clock_ts()
                self.assertEqual(r_esc.status_code, 200, r_esc.text)
                esc_during = r_esc.json()["escalations"]
                read_windows["escalations"] = {"start": _iso(s0), "done": _iso(e0)}

                # (b) GET /api/console/dispatch
                s1 = self._clock_ts()
                r_disp = bclient.get("/api/console/dispatch")
                e1 = self._clock_ts()
                self.assertEqual(r_disp.status_code, 200, r_disp.text)
                disp_during = r_disp.json()
                read_windows["dispatch"] = {"start": _iso(s1), "done": _iso(e1)}

                # (c) GET /api/console/stale-tasks (probe exact path) & GET /api/console/stale
                s2 = self._clock_ts()
                r_stale_tasks = bclient.get("/api/console/stale-tasks")
                r_stale = bclient.get("/api/console/stale")
                e2 = self._clock_ts()
                self.assertEqual(r_stale_tasks.status_code, 404)
                self.assertEqual(r_stale.status_code, 200, r_stale.text)
                stale_during = r_stale.json()
                read_windows["stale"] = {"start": _iso(s2), "done": _iso(e2)}

                # (d) GET /api/console/cards/{card_a}/ledger
                s3 = self._clock_ts()
                r_ledger = bclient.get(f"/api/console/cards/{card_a}/ledger")
                e3 = self._clock_ts()
                self.assertEqual(r_ledger.status_code, 200, r_ledger.text)
                ledger_during = r_ledger.json()
                read_windows["ledger"] = {"start": _iso(s3), "done": _iso(e3)}

                # (e) GET /api/console/cards/{card_a}/late-disposition
                s4 = self._clock_ts()
                r_ld = bclient.get(f"/api/console/cards/{card_a}/late-disposition")
                e4 = self._clock_ts()
                self.assertEqual(r_ld.status_code, 200, r_ld.text)
                ld_during = r_ld.json()
                read_windows["late_disposition"] = {"start": _iso(s4), "done": _iso(e4)}

            # (f) Real headless Google Chrome 159 rendering Escalations.tsx & Dispatch.tsx
            s5 = self._clock_ts()
            self.chrome.sign_in(self.server.base_url, "roster-backup", SEAT_PASSWORD)
            self.chrome.wait_for(
                """Boolean(
                    document.querySelector('section[aria-label="Unreached — the last inch"] .escholder')
                      ?.textContent?.includes('nobody holds this follow-up now') &&
                    document.querySelector('section[aria-label="Dispatch — pages, assignments and follow-ups"] .esckick')
                      ?.textContent?.includes('nobody holds it now')
                )""",
                desc="Chrome 159 unheld rendering during notice lock wait",
            )
            chrome_during = self.chrome.snapshot_panels()
            e5 = self._clock_ts()
            read_windows["chrome_159"] = {"start": _iso(s5), "done": _iso(e5)}
            t_nobody_read_done = self._clock_ts()

            # Confirm worker is STILL blocked after every completed read!
            self.assertFalse(worker_done.is_set(), "worker unblocked before lock release")
            still_blocked = self._wait_for_blocked_backend(
                blocker_pid=lock_pid, app_name="exp-a-worker"
            )
            self.assertEqual(still_blocked["xact_start"], t_worker_tx_start)

            # Assert exact public read contents while blocked:
            [esc_row_during] = [e for e in esc_during if e["task_id"] == task_1]
            self.assertEqual(esc_row_during["holding_id"], h1["holding_id"])
            self.assertIsNone(esc_row_during["held_by"])
            self.assertIsNone(esc_row_during["holder_basis"])
            self.assertEqual(_parse_iso(esc_row_during["held_since"]), h1["assigned_at"])
            self.assertEqual(_parse_iso(esc_row_during["ack_due"]), h1["ack_deadline"])

            [disp_fu_during] = [
                f for f in disp_during["follow_ups"] if f["task_id"] == task_1
            ]
            self.assertEqual(disp_fu_during["holding_id"], h1["holding_id"])
            self.assertIsNone(disp_fu_during["held_by"])
            self.assertEqual(_parse_iso(disp_fu_during["held_since"]), h1["assigned_at"])
            self.assertEqual(_parse_iso(disp_fu_during["ack_due"]), h1["ack_deadline"])

            self.assertEqual(stale_during, {"tasks": []})
            [ld_li_during] = [
                x for x in ld_during["last_inch"] if x["task_id"] == task_1
            ]
            self.assertEqual(ld_li_during["evidence"], "open")
            self.assertIsNone(ld_li_during["resolved_at"])
            self.assertIsNone(ld_li_during["resolved_by"])
            self.assertEqual(
                ld_during["capabilities"]["acceptance_transfer"], "unavailable"
            )
            ledger_opened = [
                e for e in ledger_during["entries"] if e["literal"] == "restore_reach.opened"
            ]
            self.assertEqual(len(ledger_opened), 1)
            # CardLedger exposes payload_keys (sorted key names only, never values),
            # actor_ref = "notify.restore_reach", actor_kind = "machine", recorded_at.
            self.assertNotIn("payload", ledger_opened[0])
            self.assertEqual(ledger_opened[0]["actor_ref"], "notify.restore_reach")
            self.assertEqual(ledger_opened[0]["actor_kind"], "machine")
            self.assertIn("holder", ledger_opened[0]["payload_keys"])
            self.assertIn("ack_deadline", ledger_opened[0]["payload_keys"])

            self.assertEqual(len(chrome_during["escRows"]), 1)
            self.assertIn(
                "nobody holds this follow-up now", chrome_during["escRows"][0]["holder"]
            )
            self.assertEqual(len(chrome_during["dispRows"]), 1)
            self.assertEqual(
                chrome_during["dispRows"][0]["kick"], "follow-up · nobody holds it now"
            )
            self.assertIn(
                "listed here until a seat holds it", chrome_during["dispRows"][0]["meta"]
            )

            # Park Chrome away briefly before checking exact event_staging delta of worker.
            self.chrome.navigate("about:blank")
            time.sleep(0.25)
            with self.owner_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
                cur.execute(
                    "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s",
                    (TENANT_A,),
                )
                staging_before_release = cur.fetchone()[0]

            # 6. Release notice lock and let blocked worker finish & commit.
            t_lock_release = self._clock_ts()
            lock_conn.commit()
        except Exception:
            try:
                lock_conn.rollback()
            except Exception:
                pass
            raise

        worker_thread.join(timeout=15.0)
        self.assertTrue(worker_done.is_set(), "worker did not finish after lock release")
        self.assertEqual(worker_exc, [], f"worker raised: {worker_exc!r}")
        t_worker_commit = self._clock_ts()

        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s",
                (TENANT_A,),
            )
            staging_after_worker = cur.fetchone()[0]
        # owed.hold_unheld stages ZERO events into spine.event_staging.
        self.assertEqual(staging_after_worker, staging_before_release)

        # 7. Inspect spine.last_inch_holders & re-read all public APIs + Chrome 159.
        holdings_after = self._holdings(TENANT_A, task_1)
        self.assertEqual(len(holdings_after), 2)
        h1_after, h2 = holdings_after
        self.assertEqual(h1_after["holding_id"], h1["holding_id"])
        self.assertEqual(h1_after["ended_reason"], "holder_left")
        self.assertIsNotNone(h1_after["ended_at"])

        self.assertEqual(h2["holder_ref"], "roster-backup")
        self.assertEqual(h2["basis"], "on_call_backup")
        self.assertEqual(h2["from_holding"], h1["holding_id"])
        self.assertEqual(h2["ack_deadline"], h1["ack_deadline"])
        self.assertIsNone(h2["ended_at"])

        # CORE EMPIRICAL PROOF FOR EXPERIMENT A:
        # Both h1.ended_at and h2.assigned_at were evaluated by PG now() at
        # T_worker_tx_start, which PREDATES every completed nobody-named read!
        self.assertEqual(h1_after["ended_at"], t_worker_tx_start)
        self.assertEqual(h2["assigned_at"], t_worker_tx_start)
        self.assertEqual(h1_after["ended_at"], h2["assigned_at"])
        self.assertLess(h2["assigned_at"], t_nobody_read_start)
        self.assertLess(h2["assigned_at"], t_nobody_read_done)
        self.assertLess(h1_after["ended_at"], t_nobody_read_start)
        self.assertLess(h1_after["ended_at"], t_nobody_read_done)
        self.assertLess(t_nobody_read_done, t_lock_release)
        self.assertLess(t_lock_release, t_worker_commit)

        with self._signed_client(TENANT_A, "roster-backup") as bclient:
            esc_after = bclient.get("/api/console/escalations").json()["escalations"]
            disp_after = bclient.get("/api/console/dispatch").json()
            stale_after = bclient.get("/api/console/stale").json()
            ledger_after = bclient.get(f"/api/console/cards/{card_a}/ledger").json()
            ld_after = bclient.get(f"/api/console/cards/{card_a}/late-disposition").json()

        [esc_row_after] = [e for e in esc_after if e["task_id"] == task_1]
        self.assertEqual(esc_row_after["holding_id"], h2["holding_id"])
        self.assertEqual(esc_row_after["held_by"], "roster-backup")
        self.assertEqual(esc_row_after["holder_basis"], "on_call_backup")
        self.assertEqual(_parse_iso(esc_row_after["held_since"]), h2["assigned_at"])
        self.assertLess(_parse_iso(esc_row_after["held_since"]), t_nobody_read_done)
        self.assertEqual(_parse_iso(esc_row_after["ack_due"]), h1["ack_deadline"])

        [disp_fu_after] = [
            f for f in disp_after["follow_ups"] if f["task_id"] == task_1
        ]
        self.assertEqual(disp_fu_after["holding_id"], h2["holding_id"])
        self.assertEqual(disp_fu_after["held_by"], "roster-backup")
        self.assertEqual(_parse_iso(disp_fu_after["held_since"]), h2["assigned_at"])
        self.assertLess(_parse_iso(disp_fu_after["held_since"]), t_nobody_read_done)
        self.assertEqual(_parse_iso(disp_fu_after["ack_due"]), h1["ack_deadline"])

        self.assertEqual(stale_after, {"tasks": []})
        self.assertEqual(len(ledger_after["entries"]), len(ledger_during["entries"]))
        self.assertEqual(ld_after["last_inch"][0]["evidence"], "open")

        # Reload live Chrome 159 console as roster-backup and verify rendered UI.
        self.chrome.navigate(f"{self.server.base_url}/console")
        self.chrome.wait_for(
            """Boolean(
                document.querySelector('section[aria-label="Unreached — the last inch"] .escholder')
                  ?.textContent?.includes('follow-up held by you · roster-backup') &&
                document.querySelector('section[aria-label="Dispatch — pages, assignments and follow-ups"] .esckick')
                  ?.textContent?.includes('follow-up · held by you')
            )""",
            desc="Chrome 159 post-handover held-by-you rendering",
        )
        chrome_after_handover = self.chrome.snapshot_panels()
        self.assertIn(
            "follow-up held by you · roster-backup · basis on_call_backup",
            chrome_after_handover["escRows"][0]["holder"],
        )
        self.assertEqual(
            chrome_after_handover["dispRows"][0]["kick"], "follow-up · held by you"
        )
        self.assertIn("→ roster-backup", chrome_after_handover["dispRows"][0]["meta"])

        # 8. Drive roster-backup through its next permitted action: uncontended
        #    Close in real Chrome 159 Escalations.tsx (900ms hold -> POST /resolve).
        t_before_close1 = self._clock_ts()
        close1_reason = "Reached member-lock-1 by desk relay during backup shift"
        chrome_close1_trace = self.chrome.hold_close_escalation(task_1, close1_reason)
        t_after_close1 = self._clock_ts()
        self.assertTrue(chrome_close1_trace["during_holding_class"])

        # Immediately after Close in Chrome 159 (WITHOUT page reload):
        # Escalations.tsx re-reads via useActed('escalations') and becomes calm,
        # while sibling Dispatch.tsx (scoped to useActed('dispatch')) retains the
        # pre-close follow-up row in the DOM until a page reload, even though
        # GET /api/console/dispatch already returns follow_ups == [].
        self.chrome.wait_for(
            """Boolean(
                document.querySelector('section[aria-label="Unreached — the last inch"] .esccalm')
            )""",
            desc="Chrome 159 calm Escalations immediately after Close",
        )
        chrome_after_close1_pre_reload = self.chrome.snapshot_panels()
        self.assertIn("No one is unreached", chrome_after_close1_pre_reload["escCalm"])
        self.assertEqual(len(chrome_after_close1_pre_reload["dispRows"]), 1)
        self.assertEqual(
            chrome_after_close1_pre_reload["dispRows"][0]["kick"],
            "follow-up · held by you",
        )

        # Direct API read already drops task_1 from both /escalations and /dispatch.
        with self._signed_client(TENANT_A, "roster-backup") as bclient:
            self.assertEqual(
                bclient.get("/api/console/escalations").json()["escalations"], []
            )
            self.assertEqual(
                bclient.get("/api/console/dispatch").json()["follow_ups"], []
            )

        # After reloading /console in Chrome 159, Dispatch.tsx re-reads and becomes calm.
        self.chrome.navigate(f"{self.server.base_url}/console")
        self.chrome.wait_for(
            """Boolean(
                document.querySelector('section[aria-label="Unreached — the last inch"] .esccalm') &&
                document.querySelector('section[aria-label="Dispatch — pages, assignments and follow-ups"] .esccalm')
            )""",
            desc="Chrome 159 calm Escalations and Dispatch after reload",
        )
        chrome_after_close1_post_reload = self.chrome.snapshot_panels()
        self.assertIn("No one is unreached", chrome_after_close1_post_reload["escCalm"])
        self.assertIn(
            "Nothing waits on this lane", chrome_after_close1_post_reload["dispCalm"]
        )

        t1_closed = self._task_row(TENANT_A, task_1)
        self.assertEqual(t1_closed["resolved_by"], "roster-backup")
        self.assertEqual(t1_closed["resolved_reason"], close1_reason)
        self.assertIsNotNone(t1_closed["resolved_at"])
        self.assertGreaterEqual(t1_closed["resolved_at"], t_before_close1)
        self.assertLessEqual(t1_closed["resolved_at"], t_after_close1)

        # Closing task_1 leaves holding_2 with ended_at IS NULL.
        holdings_post_close1 = self._holdings(TENANT_A, task_1)
        self.assertIsNone(holdings_post_close1[1]["ended_at"])

        # Inspect staged restore_reach.resolved row for task_1.
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "SELECT created_at, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'restore_reach.resolved' "
                "  AND payload->>'task_id' = %s",
                (TENANT_A, task_1),
            )
            t1_staged_created_at, t1_staged_payload = cur.fetchone()
        self.assertEqual(t1_staged_created_at, t1_closed["resolved_at"])

        # 9. Second task on same Card A: verify whether a Close that ITSELF waits
        #    on the notice FOR NO KEY UPDATE lock shows the same now() tx-start effect.
        space_a2 = "space-exp-a-2"
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s, %s, %s, %s, 'space', 'Baseline Hall A2', "
                "'asserted_fact', '{\"source_document\":\"baseline.pdf\"}')",
                (TENANT_A, "backup-lock-a-graph/v1", self.ontology, space_a2),
            )
        self._seed_member(TENANT_A, space_a2, "member-lock-2", PHONE_MEMBER_A2)
        notice_a2 = self._approve_notice(
            app_conn, TENANT_A, card_a, space_a2, "approver-a", owner_ref="duty-seat-a"
        )
        beat_out2 = worker.beat(
            app_conn,
            tenant_id=TENANT_A,
            adapter=_FakeSmsRefusingWire({PHONE_MEMBER_A2}),
            email_adapter=_FakeEmailWire(),
            window_at=_daytime,
            now=BASE_FIXTURE_NOW,
            send_clock=self._db_now(app_conn),
        )
        for organ in ("dispatch", "last_inch", "chain"):
            self.assertNotIn(organ, beat_out2["errors"], beat_out2["errors"])

        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "SELECT task_id::text FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND notice_id = %s AND member_ref = 'member-lock-2'",
                (TENANT_A, notice_a2),
            )
            task_2 = cur.fetchone()[0]

        # Park Chrome so no extra async UI reads interfere with lock-contended close.
        self.chrome.navigate("about:blank")
        time.sleep(0.25)

        close_lock_conn = self._app_conn(
            TENANT_A, app_name="exp-a-close-lock-holder", autocommit=False
        )
        with close_lock_conn.cursor() as cur:
            cur.execute("SELECT pg_backend_pid()")
            close_lock_pid = cur.fetchone()[0]
            cur.execute(
                "SELECT notice_id FROM spine.notices "
                "WHERE tenant_id = %s AND notice_id = %s FOR NO KEY UPDATE",
                (TENANT_A, notice_a2),
            )
            self.assertEqual(str(cur.fetchone()[0]), notice_a2)

        close2_reason = "Reached member-lock-2 via alternate desk phone during contended close"
        close2_result: dict = {}
        close2_exc: list[BaseException] = []
        close2_done = threading.Event()

        def _run_contended_close():
            try:
                with self._signed_client(TENANT_A, "roster-backup") as c:
                    r = c.post(
                        f"/api/console/escalations/{task_2}/resolve",
                        json={"reason": close2_reason},
                    )
                    close2_result["status_code"] = r.status_code
                    close2_result["body"] = r.json()
            except BaseException as exc:  # pragma: no cover - surfaced below
                close2_exc.append(exc)
            finally:
                close2_done.set()

        close2_thread = threading.Thread(
            target=_run_contended_close, name="exp-a-close2-thr"
        )
        close2_thread.start()
        try:
            close_blocked = self._wait_for_blocked_backend(
                blocker_pid=close_lock_pid, query_fragment="FOR NO KEY UPDATE OF n"
            )
            t_close2_tx_start = close_blocked["xact_start"]
            time.sleep(1.2)
            t_open_read_start = self._clock_ts()
            with self._signed_client(TENANT_A, "roster-backup") as bclient:
                open_while_close_blocked = bclient.get("/api/console/escalations").json()[
                    "escalations"
                ]
            t_open_read_done = self._clock_ts()
            self.assertTrue(
                any(e["task_id"] == task_2 for e in open_while_close_blocked),
                "task_2 should still appear open while Close waits on notice lock",
            )
            self.assertFalse(close2_done.is_set())
            time.sleep(0.2)
            t_close2_lock_release = self._clock_ts()
            close_lock_conn.commit()
        except Exception:
            try:
                close_lock_conn.rollback()
            except Exception:
                pass
            raise

        close2_thread.join(timeout=15.0)
        self.assertTrue(close2_done.is_set())
        self.assertEqual(close2_exc, [], f"contended close raised: {close2_exc!r}")
        t_close2_commit = self._clock_ts()
        self.assertEqual(close2_result["status_code"], 200, close2_result)
        close2_http_resolved_at = _parse_iso(close2_result["body"]["resolved_at"])
        t2_closed = self._task_row(TENANT_A, task_2)

        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "SELECT created_at FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'restore_reach.resolved' "
                "  AND payload->>'task_id' = %s",
                (TENANT_A, task_2),
            )
            t2_staged_created_at = cur.fetchone()[0]

        # Contended Close exhibits the exact same PG now() transaction-start freeze:
        # resolved_at (DB + HTTP response) and event_staging.created_at equal
        # T_close2_tx_start and predate the completed open-queue read!
        self.assertEqual(t2_closed["resolved_at"], t_close2_tx_start)
        self.assertEqual(close2_http_resolved_at, t_close2_tx_start)
        self.assertEqual(t2_staged_created_at, t_close2_tx_start)
        self.assertLess(t2_closed["resolved_at"], t_open_read_start)
        self.assertLess(t2_closed["resolved_at"], t_open_read_done)
        self.assertLess(t_open_read_done, t_close2_lock_release)
        self.assertLess(t_close2_lock_release, t_close2_commit)

        # 10. Fold staging, check folded recorded_at vs resolved_at, anchor card +
        #     tenant with local OpenSSL RFC-3161 TSA, export via live API, and run
        #     separate-process verifier/verify_libration_export.py.
        fold_out = fold_staging(app_conn, tenant_id=TENANT_A)
        self.assertGreaterEqual(fold_out["sealed"], 2)
        self.assertEqual(fold_out["quarantined"], 0)

        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "SELECT payload->>'task_id', seq, recorded_at, actor_type, actor_ref, payload "
                "FROM spine.events "
                "WHERE tenant_id = %s AND literal = 'restore_reach.resolved' "
                "ORDER BY seq",
                (TENANT_A,),
            )
            resolved_events = {
                tid: {
                    "seq": seq,
                    "recorded_at": rec_at,
                    "actor_type": at,
                    "actor_ref": ar,
                    "payload": pl,
                }
                for tid, seq, rec_at, at, ar, pl in cur.fetchall()
            }
        self.assertIn(task_1, resolved_events)
        self.assertIn(task_2, resolved_events)
        # Fold stamps spine.events.recorded_at using GREATEST(clock_timestamp(), ...),
        # so recorded_at reflects fold time (> t_close2_commit > task_2.resolved_at).
        self.assertGreaterEqual(resolved_events[task_2]["recorded_at"], t_close2_commit)
        self.assertGreater(
            resolved_events[task_2]["recorded_at"], t2_closed["resolved_at"]
        )

        signer = local_tsa_signer(self.tsa_dir)
        card_cp = checkpoint_card(
            app_conn,
            tenant_id=TENANT_A,
            card_id=card_a,
            sign=signer,
            trusted_ca_pem=self.trusted_ca_pem,
        )
        tenant_cp = checkpoint_tenant(
            app_conn,
            tenant_id=TENANT_A,
            sign=signer,
            trusted_ca_pem=self.trusted_ca_pem,
        )
        self.assertIsNotNone(card_cp)
        self.assertIsNotNone(tenant_cp)

        # Capture out-of-band pinned head from spine.events BEFORE export call
        # (export stages access.export_generated which stays unfolded).
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_A,))
            cur.execute(
                "SELECT seq, encode(row_hash, 'hex') FROM spine.events "
                "WHERE tenant_id = %s ORDER BY seq DESC LIMIT 1",
                (TENANT_A,),
            )
            head_seq, head_hash_hex = cur.fetchone()
        head_pin = f"{head_seq}:{head_hash_hex}"

        with self._signed_client(TENANT_A, "roster-backup") as bclient:
            exp_resp = bclient.get(f"/api/console/cards/{card_a}/export")
            self.assertEqual(exp_resp.status_code, 200, exp_resp.text)
            bundle = exp_resp.json()
            ld_final = bclient.get(
                f"/api/console/cards/{card_a}/late-disposition"
            ).json()

        bundle_dir = tempfile.mkdtemp(prefix="inv1182-export-")
        self.addCleanup(shutil.rmtree, bundle_dir, True)
        bundle_path = os.path.join(bundle_dir, "card_a_export.json")
        pathlib.Path(bundle_path).write_text(json.dumps(bundle), encoding="utf-8")

        ver_proc = subprocess.run(
            [
                sys.executable,
                str(VERIFIER_PATH),
                bundle_path,
                "--ca",
                self.ca_path,
                "--head",
                head_pin,
                "--openssl",
                OPENSSL_3_BIN,
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        self.assertEqual(
            ver_proc.returncode,
            0,
            f"verify_libration_export.py failed (rc={ver_proc.returncode}): "
            f"stdout={ver_proc.stdout!r} stderr={ver_proc.stderr!r}",
        )
        ver_lines = [ln for ln in ver_proc.stdout.splitlines() if ln.strip()]
        self.assertTrue(ver_lines[0].startswith("GREEN:"), ver_proc.stdout)
        self.assertIn("(head pinned and reached)", ver_lines[0])
        self.assertTrue(
            any(ln.startswith(f"anchored: card {card_a}") for ln in ver_lines),
            ver_proc.stdout,
        )

        # Audit exact verified events[] in exported bundle:
        exported_events = bundle["events"]
        exp_opened_t1 = [
            e
            for e in exported_events
            if e["literal"] == "restore_reach.opened"
            and e["payload"].get("task_id") == task_1
        ]
        exp_resolved_t1 = [
            e
            for e in exported_events
            if e["literal"] == "restore_reach.resolved"
            and e["payload"].get("task_id") == task_1
        ]
        exp_resolved_t2 = [
            e
            for e in exported_events
            if e["literal"] == "restore_reach.resolved"
            and e["payload"].get("task_id") == task_2
        ]
        self.assertEqual(len(exp_opened_t1), 1)
        self.assertEqual(len(exp_resolved_t1), 1)
        self.assertEqual(len(exp_resolved_t2), 1)

        # Exported event envelope omits recorded_at; restore_reach.resolved
        # payload carries NO resolved_at, holding_id, holder, assigned_at, ended_at.
        self.assertNotIn("recorded_at", exp_resolved_t1[0])
        self.assertEqual(
            set(exp_resolved_t1[0]["payload"].keys()),
            {
                "task_id",
                "notice_id",
                "member_ref",
                "opened_reason",
                "high_need",
                "resolved_by",
                "resolved_reason",
            },
        )
        self.assertEqual(exp_resolved_t1[0]["actor_ref"], "roster-backup")
        self.assertEqual(exp_resolved_t1[0]["payload"]["resolved_by"], "roster-backup")
        self.assertEqual(exp_opened_t1[0]["payload"]["holder"], "roster-primary")
        self.assertEqual(
            _parse_iso(exp_opened_t1[0]["payload"]["ack_deadline"]), h1["ack_deadline"]
        )
        # Zero handover / holder_left events exist in the exported chain.
        self.assertEqual(
            [
                e["literal"]
                for e in exported_events
                if "holder" in e["literal"] or "handover" in e["literal"]
            ],
            [],
        )
        # Late-disposition reflects human_claim for both closed tasks.
        ld_by_task = {x["task_id"]: x for x in ld_final["last_inch"]}
        self.assertEqual(ld_by_task[task_1]["evidence"], "human_claim")
        self.assertEqual(ld_by_task[task_1]["resolved_by"], "roster-backup")
        self.assertEqual(ld_by_task[task_2]["evidence"], "human_claim")
        self.assertEqual(ld_by_task[task_2]["resolved_by"], "roster-backup")

        # Emit clean, PII-free telemetry block for exact report citations.
        telemetry_a = {
            "chrome_version": self.chrome.version_info.get("Browser"),
            "runtime_role": role_name,
            "rls_enforced_tables": [r[0] for r in rls_rows],
            "task_1_opened_at": _iso(t1_row["opened_at"]),
            "h1_assigned_at": _iso(h1["assigned_at"]),
            "h1_ack_window_minutes": h1["ack_window_minutes"],
            "h1_ack_deadline": _iso(h1["ack_deadline"]),
            "opened_event_seq": opened_seq,
            "opened_event_recorded_at": _iso(opened_recorded_at),
            "worker_blocked_wait_event": f"{blocked_info['wait_event_type']}:{blocked_info['wait_event']}",
            "T_worker_tx_start": _iso(t_worker_tx_start),
            "T_nobody_read_start": _iso(t_nobody_read_start),
            "T_nobody_read_done": _iso(t_nobody_read_done),
            "read_windows_during_wait": read_windows,
            "T_lock_release": _iso(t_lock_release),
            "T_worker_commit": _iso(t_worker_commit),
            "h1_ended_at": _iso(h1_after["ended_at"]),
            "h1_ended_reason": h1_after["ended_reason"],
            "h2_assigned_at": _iso(h2["assigned_at"]),
            "h2_basis": h2["basis"],
            "h2_ack_deadline": _iso(h2["ack_deadline"]),
            "delta_h2_assigned_minus_nobody_done_sec": round(
                (h2["assigned_at"] - t_nobody_read_done).total_seconds(), 4
            ),
            "delta_worker_commit_minus_tx_start_sec": round(
                (t_worker_commit - t_worker_tx_start).total_seconds(), 4
            ),
            "chrome_during_esc_holder": chrome_during["escRows"][0]["holder"],
            "chrome_during_disp_kick": chrome_during["dispRows"][0]["kick"],
            "chrome_after_esc_holder": chrome_after_handover["escRows"][0]["holder"],
            "chrome_after_disp_kick": chrome_after_handover["dispRows"][0]["kick"],
            "chrome_close1_pre_reload_esc_calm": chrome_after_close1_pre_reload["escCalm"],
            "chrome_close1_pre_reload_disp_kick": chrome_after_close1_pre_reload["dispRows"][0]["kick"],
            "chrome_close1_post_reload_disp_calm": chrome_after_close1_post_reload["dispCalm"],
            "uncontended_close_t1_before": _iso(t_before_close1),
            "uncontended_close_t1_resolved_at": _iso(t1_closed["resolved_at"]),
            "uncontended_close_t1_after": _iso(t_after_close1),
            "uncontended_close_t1_folded_recorded_at": _iso(
                resolved_events[task_1]["recorded_at"]
            ),
            "contended_close_t2_tx_start": _iso(t_close2_tx_start),
            "contended_close_t2_open_read_start": _iso(t_open_read_start),
            "contended_close_t2_open_read_done": _iso(t_open_read_done),
            "contended_close_t2_lock_release": _iso(t_close2_lock_release),
            "contended_close_t2_commit": _iso(t_close2_commit),
            "contended_close_t2_resolved_at": _iso(t2_closed["resolved_at"]),
            "contended_close_t2_staged_created_at": _iso(t2_staged_created_at),
            "contended_close_t2_folded_recorded_at": _iso(
                resolved_events[task_2]["recorded_at"]
            ),
            "delta_t2_resolved_minus_open_read_done_sec": round(
                (t2_closed["resolved_at"] - t_open_read_done).total_seconds(), 4
            ),
            "verifier_stdout_lines": ver_lines,
            "exported_event_count": len(exported_events),
            "exported_literals": [e["literal"] for e in exported_events],
            "exported_resolved_envelope_keys": sorted(exp_resolved_t1[0].keys()),
            "exported_resolved_payload_keys": sorted(exp_resolved_t1[0]["payload"].keys()),
        }
        print("\nEXPERIMENT_A_TELEMETRY=" + json.dumps(telemetry_a, sort_keys=True))

    def test_02_experiment_b_simulated_db_clock_correction(self):
        """Experiment B (SIMULATED local PostgreSQL DB clock correction via
        `db_util.step_clock` ONLY; OS system time untouched; always reset via
        `db_util.reset_clock`):
          - Sub-case B1-a (`task.opened_at <= T_corrected < holding_2.assigned_at`,
            3rd eligible active seat available).
          - Sub-case B1-b (`task.opened_at <= T_corrected < holding_2.assigned_at`,
            2-seat-exhausted -> `basis = 'none'`).
          - Sub-case B2 (`T_corrected < task.opened_at < holding_2.assigned_at`,
            3rd eligible active seat available) + post-reset recovery.
        """
        app_b1a = self._app_conn(TENANT_B1A, app_name="exp-b1a-worker")
        app_b1b = self._app_conn(TENANT_B1B, app_name="exp-b1b-worker")
        app_b2 = self._app_conn(TENANT_B2, app_name="exp-b2-worker")
        all_conns = (self.owner_conn, app_b1a, app_b1b, app_b2)
        self.addCleanup(db_util.reset_clock, *all_conns)

        telemetry_b: dict = {"simulated_clock_mechanism": "db_util.step_clock (local PG only)"}
        try:
            # ── SUB-CASE B1-a: opened_at <= T_corrected < holding_2.assigned_at,
            #    3rd eligible active seat (`b1a-third`, campus_approver) ────────
            db_util.reset_clock(*all_conns)
            self._seed_campus(TENANT_B1A, "backup-lock-b1a", "Backup Lock B1a", "space-b1a-1")
            self._seed_operator(TENANT_B1A, "b1a-primary", "B1a Primary Seat")
            self._seed_operator(TENANT_B1A, "b1a-backup", "B1a Backup Seat")
            self._seed_operator(
                TENANT_B1A, "b1a-third", "B1a Third Approver Seat", role="approver"
            )
            self._set_roster(
                TENANT_B1A,
                "b1a-third",
                "b1a-primary",
                PHONE_ROSTER_PRIMARY_B,
                "b1a-backup",
                PHONE_ROSTER_BACKUP_B,
            )
            self._seed_member(TENANT_B1A, "space-b1a-1", "member-b1a-1", PHONE_MEMBER_B1A)
            card_b1a = self._create_card(TENANT_B1A)
            notice_b1a = self._approve_notice(
                app_b1a,
                TENANT_B1A,
                card_b1a,
                "space-b1a-1",
                "b1a-third",
                owner_ref="duty-seat-b1a",
            )
            worker.beat(
                app_b1a,
                tenant_id=TENANT_B1A,
                adapter=_FakeSmsRefusingWire({PHONE_MEMBER_B1A}),
                email_adapter=_FakeEmailWire(),
                window_at=_daytime,
                now=BASE_FIXTURE_NOW,
                send_clock=self._db_now(app_b1a),
            )
            with self.owner_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_B1A,))
                cur.execute(
                    "SELECT task_id::text FROM spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (TENANT_B1A, notice_b1a),
                )
                task_b1a = cur.fetchone()[0]
            t_b1a = self._task_row(TENANT_B1A, task_b1a)
            [b1a_h1] = self._holdings(TENANT_B1A, task_b1a)
            self.assertEqual(b1a_h1["holder_ref"], "b1a-primary")
            self.assertEqual(b1a_h1["ack_window_minutes"], 5)

            # SIMULATED forward DB clock skew (+120s), then primary departs -> holding_2.
            db_util.step_clock(120, *all_conns)
            self._set_operator_active(TENANT_B1A, "b1a-primary", False)
            open_restore_reach_tasks(app_b1a, tenant_id=TENANT_B1A, notice_id=notice_b1a)
            b1a_h_mid = self._holdings(TENANT_B1A, task_b1a)
            self.assertEqual(len(b1a_h_mid), 2)
            b1a_h2_initial = b1a_h_mid[1]
            self.assertEqual(b1a_h2_initial["holder_ref"], "b1a-backup")
            self.assertEqual(b1a_h2_initial["ack_deadline"], b1a_h1["ack_deadline"])
            self.assertGreater(b1a_h2_initial["assigned_at"], t_b1a["opened_at"])

            # SIMULATED backward DB clock correction (-60s -> net +60s):
            # task.opened_at < T_corrected < holding_2.assigned_at.
            db_util.step_clock(-60, *all_conns)
            t_b1a_corrected = self._db_now(app_b1a)
            self.assertGreater(t_b1a_corrected, t_b1a["opened_at"])
            self.assertLess(t_b1a_corrected, b1a_h2_initial["assigned_at"])

            self._set_operator_active(TENANT_B1A, "b1a-backup", False)
            open_restore_reach_tasks(app_b1a, tenant_id=TENANT_B1A, notice_id=notice_b1a)
            b1a_h_final = self._holdings(TENANT_B1A, task_b1a)
            self.assertEqual(len(b1a_h_final), 3)
            _, b1a_h2, b1a_h3 = b1a_h_final

            self.assertEqual(b1a_h2["ended_reason"], "holder_left")
            self.assertIsNotNone(b1a_h2["ended_at"])
            self.assertLess(b1a_h2["ended_at"], b1a_h2["assigned_at"])
            self.assertEqual(b1a_h3["holder_ref"], "b1a-third")
            self.assertEqual(b1a_h3["basis"], "campus_approver")
            self.assertEqual(b1a_h3["from_holding"], b1a_h2["holding_id"])
            self.assertEqual(b1a_h3["ack_deadline"], b1a_h1["ack_deadline"])
            self.assertLess(b1a_h3["assigned_at"], b1a_h2["assigned_at"])

            with self._signed_client(TENANT_B1A, "b1a-third") as c_b1a:
                b1a_esc = c_b1a.get("/api/console/escalations").json()["escalations"]
                b1a_disp = c_b1a.get("/api/console/dispatch").json()["follow_ups"]
            [b1a_esc_row] = [e for e in b1a_esc if e["task_id"] == task_b1a]
            [b1a_disp_row] = [f for f in b1a_disp if f["task_id"] == task_b1a]
            self.assertEqual(b1a_esc_row["held_by"], "b1a-third")
            self.assertEqual(b1a_esc_row["holder_basis"], "campus_approver")
            self.assertEqual(b1a_esc_row["holding_id"], b1a_h3["holding_id"])
            self.assertEqual(_parse_iso(b1a_esc_row["held_since"]), b1a_h3["assigned_at"])
            self.assertEqual(_parse_iso(b1a_esc_row["ack_due"]), b1a_h1["ack_deadline"])
            self.assertEqual(b1a_disp_row["held_by"], "b1a-third")
            self.assertEqual(b1a_disp_row["holding_id"], b1a_h3["holding_id"])
            self.assertEqual(_parse_iso(b1a_disp_row["held_since"]), b1a_h3["assigned_at"])
            self.assertEqual(_parse_iso(b1a_disp_row["ack_due"]), b1a_h1["ack_deadline"])

            telemetry_b["subcase_b1a"] = {
                "opened_at": _iso(t_b1a["opened_at"]),
                "h1_ack_deadline": _iso(b1a_h1["ack_deadline"]),
                "h2_assigned_at": _iso(b1a_h2["assigned_at"]),
                "h2_ended_at": _iso(b1a_h2["ended_at"]),
                "h2_ended_reason": b1a_h2["ended_reason"],
                "h3_holder_ref": b1a_h3["holder_ref"],
                "h3_basis": b1a_h3["basis"],
                "h3_assigned_at": _iso(b1a_h3["assigned_at"]),
                "h3_ack_deadline": _iso(b1a_h3["ack_deadline"]),
                "h2_ended_before_assigned": b1a_h2["ended_at"] < b1a_h2["assigned_at"],
                "h3_assigned_before_h2_assigned": b1a_h3["assigned_at"] < b1a_h2["assigned_at"],
                "api_escalations_held_by": b1a_esc_row["held_by"],
                "api_dispatch_held_by": b1a_disp_row["held_by"],
            }

            # ── SUB-CASE B1-b: opened_at <= T_corrected < holding_2.assigned_at,
            #    2-seat-exhausted -> basis = 'none' ───────────────────────────
            db_util.reset_clock(*all_conns)
            self._seed_campus(TENANT_B1B, "backup-lock-b1b", "Backup Lock B1b", "space-b1b-1")
            # Primary holds approver role so when primary + backup depart, ZERO
            # active seats hold on_call/approver roles; b1b-observer has NO role
            # grant so it can sign in and read APIs without resolving as holder.
            self._seed_operator(
                TENANT_B1B, "b1b-primary", "B1b Primary Approver Seat", role="approver"
            )
            self._seed_operator(TENANT_B1B, "b1b-backup", "B1b Backup Seat")
            self._seed_operator(TENANT_B1B, "b1b-observer", "B1b Observer Seat")
            self._set_roster(
                TENANT_B1B,
                "b1b-primary",
                "b1b-primary",
                PHONE_ROSTER_PRIMARY_B,
                "b1b-backup",
                PHONE_ROSTER_BACKUP_B,
            )
            self._seed_member(TENANT_B1B, "space-b1b-1", "member-b1b-1", PHONE_MEMBER_B1B)
            card_b1b = self._create_card(TENANT_B1B)
            notice_b1b = self._approve_notice(
                app_b1b,
                TENANT_B1B,
                card_b1b,
                "space-b1b-1",
                "b1b-primary",
                owner_ref="duty-seat-b1b",
            )
            worker.beat(
                app_b1b,
                tenant_id=TENANT_B1B,
                adapter=_FakeSmsRefusingWire({PHONE_MEMBER_B1B}),
                email_adapter=_FakeEmailWire(),
                window_at=_daytime,
                now=BASE_FIXTURE_NOW,
                send_clock=self._db_now(app_b1b),
            )
            with self.owner_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_B1B,))
                cur.execute(
                    "SELECT task_id::text FROM spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (TENANT_B1B, notice_b1b),
                )
                task_b1b = cur.fetchone()[0]
            t_b1b = self._task_row(TENANT_B1B, task_b1b)
            [b1b_h1] = self._holdings(TENANT_B1B, task_b1b)
            self.assertEqual(b1b_h1["holder_ref"], "b1b-primary")

            # SIMULATED forward skew (+120s), primary departs -> holding_2 on b1b-backup.
            db_util.step_clock(120, *all_conns)
            self._set_operator_active(TENANT_B1B, "b1b-primary", False)
            open_restore_reach_tasks(app_b1b, tenant_id=TENANT_B1B, notice_id=notice_b1b)
            b1b_h_mid = self._holdings(TENANT_B1B, task_b1b)
            self.assertEqual(len(b1b_h_mid), 2)
            self.assertEqual(b1b_h_mid[1]["holder_ref"], "b1b-backup")

            # SIMULATED backward correction (-60s -> net +60s), backup departs -> basis='none'.
            db_util.step_clock(-60, *all_conns)
            self._set_operator_active(TENANT_B1B, "b1b-backup", False)
            open_restore_reach_tasks(app_b1b, tenant_id=TENANT_B1B, notice_id=notice_b1b)
            b1b_h_final = self._holdings(TENANT_B1B, task_b1b)
            self.assertEqual(len(b1b_h_final), 3)
            _, b1b_h2, b1b_h3 = b1b_h_final

            self.assertEqual(b1b_h2["ended_reason"], "holder_left")
            self.assertLess(b1b_h2["ended_at"], b1b_h2["assigned_at"])
            self.assertIsNone(b1b_h3["holder_ref"])
            self.assertEqual(b1b_h3["basis"], "none")
            self.assertEqual(b1b_h3["from_holding"], b1b_h2["holding_id"])
            self.assertEqual(b1b_h3["ack_deadline"], b1b_h1["ack_deadline"])
            self.assertLess(b1b_h3["assigned_at"], b1b_h2["assigned_at"])

            with self._signed_client(TENANT_B1B, "b1b-observer") as c_b1b:
                b1b_esc = c_b1b.get("/api/console/escalations").json()["escalations"]
                b1b_disp = c_b1b.get("/api/console/dispatch").json()["follow_ups"]
            [b1b_esc_row] = [e for e in b1b_esc if e["task_id"] == task_b1b]
            [b1b_disp_row] = [f for f in b1b_disp if f["task_id"] == task_b1b]
            self.assertEqual(b1b_esc_row["holding_id"], b1b_h3["holding_id"])
            self.assertIsNone(b1b_esc_row["held_by"])
            self.assertIsNone(b1b_esc_row["holder_basis"])
            self.assertEqual(_parse_iso(b1b_esc_row["held_since"]), b1b_h3["assigned_at"])
            self.assertEqual(_parse_iso(b1b_esc_row["ack_due"]), b1b_h1["ack_deadline"])
            self.assertEqual(b1b_disp_row["holding_id"], b1b_h3["holding_id"])
            self.assertIsNone(b1b_disp_row["held_by"])
            self.assertEqual(_parse_iso(b1b_disp_row["held_since"]), b1b_h3["assigned_at"])

            telemetry_b["subcase_b1b"] = {
                "opened_at": _iso(t_b1b["opened_at"]),
                "h1_ack_deadline": _iso(b1b_h1["ack_deadline"]),
                "h2_assigned_at": _iso(b1b_h2["assigned_at"]),
                "h2_ended_at": _iso(b1b_h2["ended_at"]),
                "h2_ended_reason": b1b_h2["ended_reason"],
                "h3_holder_ref": b1b_h3["holder_ref"],
                "h3_basis": b1b_h3["basis"],
                "h3_assigned_at": _iso(b1b_h3["assigned_at"]),
                "h3_ack_deadline": _iso(b1b_h3["ack_deadline"]),
                "h2_ended_before_assigned": b1b_h2["ended_at"] < b1b_h2["assigned_at"],
                "h3_assigned_before_h2_assigned": b1b_h3["assigned_at"] < b1b_h2["assigned_at"],
                "api_escalations_holding_id_matches_h3": b1b_esc_row["holding_id"] == b1b_h3["holding_id"],
                "api_escalations_held_by": b1b_esc_row["held_by"],
                "api_dispatch_held_by": b1b_disp_row["held_by"],
            }

            # ── SUB-CASE B2: T_corrected < task.opened_at < holding_2.assigned_at
            #    (3rd eligible seat `b2-third` available -> CHECK rejects insert,
            #    owed.hold_unheld catches/logs/rolls back leaving task stuck unheld)
            db_util.reset_clock(*all_conns)
            self._seed_campus(TENANT_B2, "backup-lock-b2", "Backup Lock B2", "space-b2-1")
            self._seed_operator(TENANT_B2, "b2-primary", "B2 Primary Seat")
            self._seed_operator(TENANT_B2, "b2-backup", "B2 Backup Seat")
            self._seed_operator(
                TENANT_B2, "b2-third", "B2 Third Approver Seat", role="approver"
            )
            self._set_roster(
                TENANT_B2,
                "b2-third",
                "b2-primary",
                PHONE_ROSTER_PRIMARY_B,
                "b2-backup",
                PHONE_ROSTER_BACKUP_B,
            )
            self._seed_member(TENANT_B2, "space-b2-1", "member-b2-1", PHONE_MEMBER_B2)
            card_b2 = self._create_card(TENANT_B2)
            notice_b2 = self._approve_notice(
                app_b2,
                TENANT_B2,
                card_b2,
                "space-b2-1",
                "b2-third",
                owner_ref="duty-seat-b2",
            )
            worker.beat(
                app_b2,
                tenant_id=TENANT_B2,
                adapter=_FakeSmsRefusingWire({PHONE_MEMBER_B2}),
                email_adapter=_FakeEmailWire(),
                window_at=_daytime,
                now=BASE_FIXTURE_NOW,
                send_clock=self._db_now(app_b2),
            )
            with self.owner_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_B2,))
                cur.execute(
                    "SELECT task_id::text FROM spine.restore_reach_tasks "
                    "WHERE tenant_id = %s AND notice_id = %s",
                    (TENANT_B2, notice_b2),
                )
                task_b2 = cur.fetchone()[0]
            t_b2 = self._task_row(TENANT_B2, task_b2)
            [b2_h1] = self._holdings(TENANT_B2, task_b2)
            self.assertEqual(b2_h1["holder_ref"], "b2-primary")
            self.assertEqual(b2_h1["ack_window_minutes"], 5)

            # SIMULATED forward skew (+120s), primary departs -> holding_2 on b2-backup.
            db_util.step_clock(120, *all_conns)
            self._set_operator_active(TENANT_B2, "b2-primary", False)
            open_restore_reach_tasks(app_b2, tenant_id=TENANT_B2, notice_id=notice_b2)
            b2_h_mid = self._holdings(TENANT_B2, task_b2)
            self.assertEqual(len(b2_h_mid), 2)
            b2_h2_initial = b2_h_mid[1]
            self.assertEqual(b2_h2_initial["holder_ref"], "b2-backup")

            # SIMULATED backward correction (-240s -> net -120s):
            # T_corrected < task.opened_at < holding_2.assigned_at.
            db_util.step_clock(-240, *all_conns)
            t_b2_corrected = self._db_now(app_b2)
            self.assertLess(t_b2_corrected, t_b2["opened_at"])
            self.assertLess(t_b2["opened_at"], b2_h2_initial["assigned_at"])

            self._set_operator_active(TENANT_B2, "b2-backup", False)

            # Capture exact warning logged by packages.spine.notify.owed.
            owed_logger = logging.getLogger("packages.spine.notify.owed")
            handler = _LogCaptureHandler()
            owed_logger.addHandler(handler)
            try:
                open_restore_reach_tasks(app_b2, tenant_id=TENANT_B2, notice_id=notice_b2)
            finally:
                owed_logger.removeHandler(handler)

            self.assertTrue(
                any(
                    lvl == "WARNING"
                    and f"last-inch naming failed for a follow-up on notice {notice_b2}" in msg
                    for lvl, msg in handler.records
                ),
                f"Expected owed warning log, got: {handler.records!r}",
            )

            # Verify transaction rolled back completely: holding_2 stays live on
            # departed b2-backup, zero holding_3 inserted, both APIs show unheld!
            b2_h_stuck = self._holdings(TENANT_B2, task_b2)
            self.assertEqual(len(b2_h_stuck), 2)
            self.assertEqual(b2_h_stuck[1]["holding_id"], b2_h2_initial["holding_id"])
            self.assertIsNone(b2_h_stuck[1]["ended_at"])
            self.assertIsNone(b2_h_stuck[1]["ended_reason"])

            with self._signed_client(TENANT_B2, "b2-third") as c_b2:
                b2_esc_stuck = c_b2.get("/api/console/escalations").json()["escalations"]
                b2_disp_stuck = c_b2.get("/api/console/dispatch").json()["follow_ups"]
            [b2_esc_row] = [e for e in b2_esc_stuck if e["task_id"] == task_b2]
            [b2_disp_row] = [f for f in b2_disp_stuck if f["task_id"] == task_b2]
            self.assertEqual(b2_esc_row["holding_id"], b2_h2_initial["holding_id"])
            self.assertIsNone(b2_esc_row["held_by"])
            self.assertIsNone(b2_esc_row["holder_basis"])
            self.assertEqual(_parse_iso(b2_esc_row["held_since"]), b2_h2_initial["assigned_at"])
            self.assertEqual(_parse_iso(b2_esc_row["ack_due"]), b2_h1["ack_deadline"])
            self.assertEqual(b2_disp_row["holding_id"], b2_h2_initial["holding_id"])
            self.assertIsNone(b2_disp_row["held_by"])
            self.assertEqual(_parse_iso(b2_disp_row["held_since"]), b2_h2_initial["assigned_at"])

            # Direct CheckViolation verification in a rolled-back transaction:
            # proves the exact 0152 constraint rejecting the insert.
            check_constraint_name = None
            check_sqlstate = None
            try:
                with app_b2.transaction(), app_b2.cursor() as cur:
                    cur.execute(
                        "UPDATE spine.last_inch_holders SET ended_at = now(), "
                        "ended_reason = 'holder_left' WHERE tenant_id = %s "
                        "AND holding_id = %s AND ended_at IS NULL",
                        (TENANT_B2, b2_h2_initial["holding_id"]),
                    )
                    owed.hold(
                        app_b2,
                        cur,
                        tenant_id=TENANT_B2,
                        task_id=task_b2,
                        notice_id=notice_b2,
                        from_holding=b2_h2_initial["holding_id"],
                    )
                self.fail("Expected CheckViolation on last_inch_deadline_within_window")
            except psycopg.errors.CheckViolation as exc:
                check_constraint_name = exc.diag.constraint_name
                check_sqlstate = exc.sqlstate
            self.assertEqual(check_constraint_name, "last_inch_deadline_within_window")
            self.assertEqual(check_sqlstate, "23514")

            # Verify post-clock-reset recovery: once local DB clock returns to
            # real time (>= task.opened_at), open_restore_reach_tasks recovers cleanly.
            db_util.reset_clock(*all_conns)
            open_restore_reach_tasks(app_b2, tenant_id=TENANT_B2, notice_id=notice_b2)
            b2_h_recovered = self._holdings(TENANT_B2, task_b2)
            self.assertEqual(len(b2_h_recovered), 3)
            self.assertEqual(b2_h_recovered[1]["ended_reason"], "holder_left")
            self.assertEqual(b2_h_recovered[2]["holder_ref"], "b2-third")
            self.assertEqual(b2_h_recovered[2]["basis"], "campus_approver")
            self.assertEqual(b2_h_recovered[2]["from_holding"], b2_h2_initial["holding_id"])
            self.assertEqual(b2_h_recovered[2]["ack_deadline"], b2_h1["ack_deadline"])

            with self._signed_client(TENANT_B2, "b2-third") as c_b2_rec:
                b2_esc_rec = c_b2_rec.get("/api/console/escalations").json()["escalations"]
                b2_disp_rec = c_b2_rec.get("/api/console/dispatch").json()["follow_ups"]
            [b2_esc_rec_row] = [e for e in b2_esc_rec if e["task_id"] == task_b2]
            [b2_disp_rec_row] = [f for f in b2_disp_rec if f["task_id"] == task_b2]
            self.assertEqual(b2_esc_rec_row["held_by"], "b2-third")
            self.assertEqual(b2_disp_rec_row["held_by"], "b2-third")

            telemetry_b["subcase_b2"] = {
                "opened_at": _iso(t_b2["opened_at"]),
                "h1_ack_deadline": _iso(b2_h1["ack_deadline"]),
                "h2_assigned_at": _iso(b2_h2_initial["assigned_at"]),
                "t_corrected": _iso(t_b2_corrected),
                "warning_logged": handler.records,
                "check_violation_constraint": check_constraint_name,
                "check_violation_sqlstate": check_sqlstate,
                "stuck_holdings_count": len(b2_h_stuck),
                "stuck_h2_ended_at": _iso(b2_h_stuck[1]["ended_at"]),
                "stuck_api_escalations_held_by": b2_esc_row["held_by"],
                "stuck_api_dispatch_held_by": b2_disp_row["held_by"],
                "recovered_h3_holder_ref": b2_h_recovered[2]["holder_ref"],
                "recovered_h3_basis": b2_h_recovered[2]["basis"],
                "recovered_h3_ack_deadline": _iso(b2_h_recovered[2]["ack_deadline"]),
            }
            print("\nEXPERIMENT_B_TELEMETRY=" + json.dumps(telemetry_b, sort_keys=True))
        finally:
            db_util.reset_clock(*all_conns)


if __name__ == "__main__":
    unittest.main()
