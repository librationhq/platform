"""Independent live witness for UX M07 & O11 ("the next person who can answer")
on issue #3671, pinned strictly to main@d32a9ca9f3a584b1ee9c68adbe7fa5739f7caf60.

Exercises through ordinary public product entry points against:
  - Isolated Docker PG18 container `m07-o11-next-person-pg18` with 177/177 migrations,
    runtime role `spine_app` (`rolsuper=f`, `rolbypassrls=f`), FORCE RLS verified
    across all non-global tables + live unset-tenant fail-closed probe.
  - Loopback `uvicorn` running strictly as `spine_app`, mounting the built Vite SPA
    from `/tmp/ux-review-ws/m07-o11-next-person-probes/dist` via
    `packages.spine.api.app.mount_console`, zero external calls, zero AI runs.
  - Isolated headless Chrome 159 CDP `BrowserContext`s per actor (zero-cookie member
    context + separate operator contexts for `r-okafor`, `dean-rivera`, `ops-lead`,
    and `shield-officer`).
  - Fictional Meridian Ridge campus data ONLY (`@example.edu`, `+12015550101..0103`),
    zero new authority or access granted to any operator.
"""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import unittest
from urllib.parse import urlparse

import httpx
import psycopg

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from db import apply_harness, bootstrap
from packages.spine import appeal, escalation, page_delivery, paging, pii, window
from packages.spine.api import receipt_door
from packages.spine.store import fold
from packages.spine.tests import db_util

CONTAINER_NAME = "m07-o11-next-person-pg18"
PG_IMAGE = db_util.IMAGE
TENANT_ID = "00000000-0000-4000-8000-000000000001"
SANDBOX_PW = "meridian-sandbox"
PROBE_DIR = Path("/tmp/ux-review-ws/m07-o11-next-person-probes")
DIST_DIR = PROBE_DIR / "dist"
EVIDENCE_PATH = PROBE_DIR / "evidence.json"

OP1_HANDLE = "r-okafor"          # seeded campus-wide on_call (zone IS NULL)
OP2_HANDLE = "dean-rivera"       # seeded campus-wide approver (zone IS NULL)
OP3_HANDLE = "ops-lead"          # seeded non-campus-wide zoned approver (4 zones, no zone IS NULL)
SHIELD_HANDLE = "shield-officer" # seeded shield_officer (Ruling 140 contrast)


def _find_docker() -> str:
    for candidate in (
        shutil.which("docker"),
        "/Applications/Docker.app/Contents/Resources/bin/docker",
        "/usr/local/bin/docker",
        "/opt/homebrew/bin/docker",
    ):
        if candidate and Path(candidate).is_file():
            return candidate
    raise RuntimeError("docker binary not found")


def _find_chrome() -> str:
    for candidate in (
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
    ):
        if candidate and Path(candidate).is_file():
            return candidate
    raise RuntimeError("Chrome binary not found")


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _run_cmd(args: list[str], *, stdin: bytes | None = None,
             check: bool = True, timeout: int = 120) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        args, input=stdin, capture_output=True, timeout=timeout, check=False
    )
    if check and proc.returncode != 0:
        raise RuntimeError(
            f"command failed ({proc.returncode}): {' '.join(args[:6])}\n"
            f"stdout: {proc.stdout.decode('utf-8', 'replace')[:600]}\n"
            f"stderr: {proc.stderr.decode('utf-8', 'replace')[:600]}"
        )
    return proc


class _LocalSmsReceiver:
    """Disconnected in-memory SMS seam receiver (wire='fake', zero network)."""

    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[dict[str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        ref = f"local-fake-{len(self.sent) + 1}"
        self.sent.append({
            "endpoint": endpoint,
            "body": body,
            "client_ref": client_ref,
            "provider_ref": ref,
        })
        return ref


class _CDPWebSocket:
    """Minimal RFC-6455 loopback WebSocket client for Chrome DevTools Protocol."""

    def __init__(self, ws_url: str, timeout: float = 30.0) -> None:
        parsed = urlparse(ws_url)
        host = parsed.hostname or "127.0.0.1"
        port = parsed.port or 80
        path = parsed.path or "/"
        if parsed.query:
            path = f"{path}?{parsed.query}"
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._sock.settimeout(timeout)
        self._buf = bytearray()
        self._next_id = 0
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self._sock.sendall(req)
        while b"\r\n\r\n" not in self._buf:
            chunk = self._sock.recv(65536)
            if not chunk:
                raise ConnectionError("CDP WebSocket closed during handshake")
            self._buf.extend(chunk)
        header_end = self._buf.index(b"\r\n\r\n")
        header_bytes = bytes(self._buf[:header_end])
        del self._buf[:header_end + 4]
        status_line = header_bytes.split(b"\r\n", 1)[0].decode("ascii", "replace")
        if "101" not in status_line:
            raise ConnectionError(f"CDP handshake failed: {status_line}")
        expected_accept = base64.b64encode(
            hashlib.sha1(
                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")
            ).digest()
        ).decode("ascii")
        if expected_accept.encode("ascii") not in header_bytes:
            raise ConnectionError("CDP Sec-WebSocket-Accept mismatch")

    def _read_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(65536)
            if not chunk:
                raise ConnectionError("CDP WebSocket EOF")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        header = bytearray([0x80 | (opcode & 0x0F)])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        mask = os.urandom(4)
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

    def _recv_text(self) -> str:
        chunks: list[bytes] = []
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
            mask = self._read_exact(4) if masked else b""
            data = self._read_exact(length)
            if masked:
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
            if opcode == 0x9:  # ping -> pong
                self._send_frame(0xA, data)
                continue
            if opcode == 0xA:  # pong
                continue
            if opcode == 0x8:  # close
                raise ConnectionError("CDP WebSocket closed by browser")
            chunks.append(data)
            if fin:
                return b"".join(chunks).decode("utf-8")

    def call(self, method: str, params: dict | None = None,
             session_id: str | None = None) -> dict:
        self._next_id += 1
        msg_id = self._next_id
        frame: dict = {"id": msg_id, "method": method, "params": params or {}}
        if session_id is not None:
            frame["sessionId"] = session_id
        self._send_frame(0x1, json.dumps(frame).encode("utf-8"))
        while True:
            raw = self._recv_text()
            msg = json.loads(raw)
            if msg.get("id") != msg_id:
                continue
            if "error" in msg:
                raise RuntimeError(f"CDP {method} failed: {msg['error']}")
            return msg.get("result", {})

    def close(self) -> None:
        try:
            self._send_frame(0x8, b"")
        except OSError:
            pass
        try:
            self._sock.close()
        except OSError:
            pass


class _BrowserActor:
    """One isolated Chrome 159 CDP BrowserContext + page session."""

    def __init__(self, ws: _CDPWebSocket, name: str) -> None:
        self.ws = ws
        self.name = name
        ctx = ws.call("Target.createBrowserContext", {"disposeOnDetach": True})
        self.context_id: str = ctx["browserContextId"]
        tgt = ws.call("Target.createTarget", {
            "url": "about:blank",
            "browserContextId": self.context_id,
        })
        self.target_id: str = tgt["targetId"]
        attached = ws.call("Target.attachToTarget", {
            "targetId": self.target_id,
            "flatten": True,
        })
        self.session_id: str = attached["sessionId"]
        self.ws.call("Page.enable", {}, self.session_id)
        self.ws.call("Runtime.enable", {}, self.session_id)
        self.ws.call("Network.enable", {}, self.session_id)

    def eval_js(self, expr: str):
        res = self.ws.call(
            "Runtime.evaluate",
            {
                "expression": expr,
                "returnByValue": True,
                "awaitPromise": True,
            },
            self.session_id,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(
                f"[{self.name}] JS error: {res['exceptionDetails']}"
            )
        return res.get("result", {}).get("value")

    def wait_for(self, expr: str, *, timeout: float = 15.0,
                 label: str = "condition"):
        deadline = time.monotonic() + timeout
        last_val = None
        while time.monotonic() < deadline:
            last_val = self.eval_js(expr)
            if last_val:
                return last_val
            time.sleep(0.1)
        snippet = self.eval_js(
            "document.body ? document.body.innerText.slice(0, 1200) : ''"
        )
        raise TimeoutError(
            f"[{self.name}] timed out waiting for {label} "
            f"(last={last_val!r}); body={snippet!r}"
        )

    def navigate(self, url: str) -> None:
        self.ws.call("Page.navigate", {"url": url}, self.session_id)
        self.wait_for(
            "document.readyState === 'complete'",
            timeout=15.0,
            label=f"load {url}",
        )

    def cookies(self) -> list[dict]:
        res = self.ws.call("Network.getCookies", {}, self.session_id)
        return list(res.get("cookies", []))

    def set_react_value(self, selector: str, value: str) -> None:
        ok = self.eval_js(
            f"""(() => {{
                const el = document.querySelector({json.dumps(selector)});
                if (!el) return false;
                const proto = el.tagName === 'TEXTAREA'
                    ? HTMLTextAreaElement.prototype
                    : el.tagName === 'SELECT'
                        ? HTMLSelectElement.prototype
                        : HTMLInputElement.prototype;
                const desc = Object.getOwnPropertyDescriptor(proto, 'value');
                desc.set.call(el, {json.dumps(value)});
                const evName = el.tagName === 'SELECT' ? 'change' : 'input';
                el.dispatchEvent(new Event(evName, {{ bubbles: true }}));
                return el.value === {json.dumps(value)};
            }})()"""
        )
        if not ok:
            raise RuntimeError(
                f"[{self.name}] set_react_value failed for {selector!r}"
            )

    def press_enter(self) -> None:
        for ev in (
            {
                "type": "rawKeyDown",
                "key": "Enter",
                "code": "Enter",
                "windowsVirtualKeyCode": 13,
                "nativeVirtualKeyCode": 13,
            },
            {
                "type": "char",
                "text": "\r",
                "unmodifiedText": "\r",
                "key": "Enter",
                "code": "Enter",
                "windowsVirtualKeyCode": 13,
            },
            {
                "type": "keyUp",
                "key": "Enter",
                "code": "Enter",
                "windowsVirtualKeyCode": 13,
                "nativeVirtualKeyCode": 13,
            },
        ):
            self.ws.call("Input.dispatchKeyEvent", ev, self.session_id)

    def confirm_hold_button(self, button_selector: str) -> None:
        """Exercise the accessible Issue 961 two-step confirm ceremony via real
        keyboard Enter on the hold button and Confirm button in Chrome 159."""
        self.wait_for(
            f"""(() => {{
                const b = document.querySelector({json.dumps(button_selector)});
                return Boolean(b && !b.disabled);
            }})()""",
            timeout=10.0,
            label=f"enabled hold button {button_selector}",
        )
        btn_id = self.eval_js(
            f"""(() => {{
                const b = document.querySelector({json.dumps(button_selector)});
                if (!b) return null;
                b.scrollIntoView({{ block: 'center' }});
                b.focus();
                return document.activeElement === b ? b.id : null;
            }})()"""
        )
        if not btn_id:
            raise RuntimeError(
                f"[{self.name}] could not focus hold button {button_selector}"
            )
        self.press_enter()
        confirm_id = f"{btn_id}-confirm"
        self.wait_for(
            f"""(() => {{
                const c = document.getElementById({json.dumps(confirm_id)});
                return Boolean(c && !c.disabled);
            }})()""",
            timeout=10.0,
            label=f"confirm button #{confirm_id}",
        )
        time.sleep(0.55)
        focused_confirm = self.eval_js(
            f"""(() => {{
                const c = document.getElementById({json.dumps(confirm_id)});
                if (!c) return false;
                c.scrollIntoView({{ block: 'center' }});
                c.focus();
                return document.activeElement === c;
            }})()"""
        )
        if not focused_confirm:
            raise RuntimeError(
                f"[{self.name}] could not focus confirm button #{confirm_id}"
            )
        self.press_enter()

    def sign_in_console(self, base_url: str, handle: str, password: str,
                        expected_display: str) -> None:
        self.navigate(f"{base_url}/console")
        self.wait_for(
            "Boolean(document.querySelector('#op-handle'))",
            timeout=15.0,
            label="sign-in form",
        )
        self.set_react_value("#op-handle", handle)
        self.set_react_value("#op-password", password)
        self.wait_for(
            "Boolean(document.querySelector('section.signin button[type=\"submit\"]:not([disabled])'))",
            timeout=10.0,
            label="enabled sign-in submit",
        )
        self.eval_js(
            "document.querySelector('section.signin button[type=\"submit\"]').click()"
        )
        self.wait_for(
            f"""(() => {{
                const m = document.querySelector('header.mast .meta');
                return Boolean(m && m.textContent && m.textContent.includes({json.dumps(expected_display)}));
            }})()""",
            timeout=15.0,
            label=f"masthead containing {expected_display!r}",
        )

    def fetch_json(self, path: str, *, method: str = "GET",
                   body: dict | None = None) -> dict:
        """Issue an authenticated same-origin fetch from inside this actor's
        isolated Chrome 159 BrowserContext so cookies stay strictly scoped."""
        init: dict = {"method": method, "credentials": "same-origin"}
        if body is not None:
            init["headers"] = {"Content-Type": "application/json"}
            init["body"] = json.dumps(body)
        return self.eval_js(
            f"""(async () => {{
                const r = await fetch({json.dumps(path)}, {json.dumps(init)});
                const text = await r.text();
                let data = null;
                try {{ data = JSON.parse(text); }} catch {{ data = text; }}
                return {{ status: r.status, data }};
            }})()"""
        )

    def snapshot_console_panels(self, *, expand_stale: bool = True) -> dict:
        if expand_stale:
            self.eval_js(
                """(() => {
                    const sec = document.querySelector('section[aria-label="Campus-wide stale tasks"]');
                    const det = sec && sec.querySelector('details');
                    if (det && !det.open) {
                        const sum = det.querySelector('summary');
                        if (sum) sum.click();
                    }
                    return Boolean(det && det.open);
                })()"""
            )
            self.wait_for(
                """(() => {
                    const sec = document.querySelector('section[aria-label="Campus-wide stale tasks"]');
                    if (!sec) return false;
                    const low = (sec.innerText || '').toLowerCase();
                    return low.includes('no open stale tasks')
                        || low.includes('open stale')
                        || low.includes('stale tasks could not be read');
                })()""",
                timeout=10.0,
                label="StaleTasks settled",
            )
        return self.eval_js(
            """(() => {
                const grab = (sel) => {
                    const el = document.querySelector(sel);
                    return el ? el.innerText.trim() : null;
                };
                return {
                    masthead: grab('header.mast .meta'),
                    appeals: grab('section[aria-label="Open appeals"]'),
                    stale_tasks: grab('section[aria-label="Campus-wide stale tasks"]'),
                    queue: grab('section[aria-label="The queue — Screen 2, storm"]'),
                    dispatch: grab('section.dispatch'),
                    escalations: grab('section[aria-label="Unreached — the last inch"]'),
                };
            })()"""
        )

    def dispose(self) -> None:
        try:
            self.ws.call("Target.disposeBrowserContext",
                         {"browserContextId": self.context_id})
        except Exception:
            pass


class TestRehearseM07O11NextPersonD32a9ca9(unittest.TestCase):
    """End-to-end live exercise of M07 & O11 on green main@d32a9ca9."""

    docker_bin: str = ""
    pg_port: int = 0
    api_port: int = 0
    base_url: str = ""
    admin_dsn: str = ""
    app_dsn: str = ""
    app_password: str = ""
    uvicorn_proc: subprocess.Popen | None = None
    chrome_proc: subprocess.Popen | None = None
    chrome_dir: Path | None = None
    cdp_ws: _CDPWebSocket | None = None
    actors: dict[str, _BrowserActor] = {}
    evidence: dict = {}

    @classmethod
    def setUpClass(cls) -> None:
        cls.evidence = {
            "commit": "d32a9ca9f3a584b1ee9c68adbe7fa5739f7caf60",
            "container": CONTAINER_NAME,
            "tenant_id": TENANT_ID,
            "constructed_steps": [],
        }
        cls.actors = {}
        cls.docker_bin = _find_docker()
        chrome_bin = _find_chrome()
        if not (DIST_DIR / "index.html").is_file():
            raise RuntimeError(f"built Vite SPA missing at {DIST_DIR}")

        cls.pg_port = _free_port()
        cls.api_port = _free_port()
        cls.base_url = f"http://127.0.0.1:{cls.api_port}"
        cls.app_password = f"spineapp_{secrets.token_hex(12)}"
        cls.admin_dsn = f"postgresql://postgres:scratch@127.0.0.1:{cls.pg_port}/spine"
        cls.app_dsn = (
            f"postgresql://spine_app:{cls.app_password}@127.0.0.1:{cls.pg_port}/spine"
        )

        # 1. Start isolated Docker PG18 container
        _run_cmd([cls.docker_bin, "rm", "-f", "-v", CONTAINER_NAME],
                 check=False, timeout=30)
        _run_cmd([
            cls.docker_bin, "run", "-d", "--name", CONTAINER_NAME,
            "-p", f"127.0.0.1:{cls.pg_port}:5432",
            "-e", "POSTGRES_PASSWORD=scratch",
            "-e", "POSTGRES_DB=spine",
            PG_IMAGE,
            "-c", "max_connections=150",
        ], timeout=60)

        try:
            cls._wait_for_pg()
            cls._apply_all_migrations()
            cls._configure_spine_app_login()
            cls._start_uvicorn()
            cls._start_chrome(chrome_bin)
        except Exception:
            cls.tearDownClass()
            raise

    @classmethod
    def _psql(cls, sql: str | bytes, *, user: str = "postgres") -> str:
        raw = sql.encode("utf-8") if isinstance(sql, str) else sql
        proc = _run_cmd([
            cls.docker_bin, "exec", "-i", CONTAINER_NAME,
            "psql", "-U", user, "-d", "spine",
            "-v", "ON_ERROR_STOP=1", "-qtA", "-f", "-",
        ], stdin=raw, timeout=120)
        return proc.stdout.decode("utf-8").strip()

    @classmethod
    def _wait_for_pg(cls) -> None:
        deadline = time.monotonic() + 45.0
        while time.monotonic() < deadline:
            try:
                with psycopg.connect(cls.admin_dsn, autocommit=True) as conn:
                    with conn.cursor() as cur:
                        cur.execute("SELECT 1")
                        if cur.fetchone() == (1,):
                            return
            except psycopg.Error:
                time.sleep(0.25)
        raise RuntimeError("PG18 container did not accept connections within 45s")

    @classmethod
    def _apply_all_migrations(cls) -> None:
        migrations = sorted((REPO_ROOT / "db" / "migrations").glob("[0-9]*.sql"))
        captured = bootstrap.capture(migrations, ledger_mode="reconciled")
        prior45 = None
        for m in captured.migrations:
            if m.version == "0046" and captured.bridge is not None:
                bridge = captured.bridge
                proc = _run_cmd([
                    cls.docker_bin, "exec", "-i", CONTAINER_NAME,
                    "psql", "-U", "postgres", "-d", "spine",
                    "-v", "ON_ERROR_STOP=1", "-qtA", "-f", "-",
                ], stdin=bridge.source, timeout=120)
                bridge.checked_notice(proc.stderr)
                receipt = bridge.committed_receipt(proc.stdout)
                prior45 = receipt["prior45_sha"]
            if m.version == "0047":
                cls._psql(bootstrap.PRE47)
            cls._psql(m.source)
            if m.version == "0046" and prior45 is not None:
                cls._psql(bootstrap.ledger_guard(prior45))
            cls._psql(
                "SET app.tenant_id = '';"
                f"UPDATE spine.schema_migrations SET file_sha256 = '{m.sha}' "
                f"WHERE version = '{m.version}';"
            )
        cls.evidence["migrations_applied"] = len(captured.migrations)

    @classmethod
    def _configure_spine_app_login(cls) -> None:
        with psycopg.connect(cls.admin_dsn, autocommit=True) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    f"ALTER ROLE spine_app LOGIN PASSWORD '{cls.app_password}'"
                )

    @classmethod
    def _start_uvicorn(cls) -> None:
        launcher = (
            "from pathlib import Path\n"
            "import uvicorn\n"
            "from packages.spine.api.app import app, mount_console\n"
            f"mount_console(app, Path({json.dumps(str(DIST_DIR))}))\n"
            f"uvicorn.run(app, host='127.0.0.1', port={cls.api_port}, "
            "log_level='warning')\n"
        )
        env = os.environ.copy()
        env["PYTHONPATH"] = str(REPO_ROOT)
        env["SPINE_DATABASE_URL"] = cls.app_dsn
        env["SPINE_TENANT_ID"] = TENANT_ID
        env["SPINE_SESSION_SECRET"] = secrets.token_hex(32)
        env["SPINE_RECEIPT_KEY"] = secrets.token_hex(32)
        for unset_key in (
            "SPINE_OIDC_ISSUER", "SPINE_OIDC_CLIENT_ID",
            "SPINE_OIDC_CLIENT_SECRET", "SPINE_OIDC_REQUIRED",
            "SPINE_RECEIPT_KEY_ACCEPTED",
        ):
            env.pop(unset_key, None)
        cls.uvicorn_proc = subprocess.Popen(
            [sys.executable, "-B", "-c", launcher],
            cwd=str(REPO_ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            if cls.uvicorn_proc.poll() is not None:
                out, err = cls.uvicorn_proc.communicate(timeout=5)
                raise RuntimeError(
                    f"uvicorn exited early ({cls.uvicorn_proc.returncode}): "
                    f"{out.decode('utf-8', 'replace')[:400]} "
                    f"{err.decode('utf-8', 'replace')[:800]}"
                )
            try:
                r = httpx.get(f"{cls.base_url}/healthz", timeout=2.0)
                if r.status_code == 200:
                    return
            except httpx.HTTPError:
                time.sleep(0.15)
        raise RuntimeError("uvicorn did not answer /healthz within 20s")

    @classmethod
    def _start_chrome(cls, chrome_bin: str) -> None:
        cls.chrome_dir = Path(tempfile.mkdtemp(prefix="m07-o11-chrome-"))
        cmd = [
            chrome_bin,
            "--headless=new",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--disable-extensions",
            "--disable-background-networking",
            "--disable-sync",
            "--metrics-recording-only",
            "--use-mock-keychain",
            "--password-store=basic",
            "--remote-debugging-address=127.0.0.1",
            "--remote-debugging-port=0",
            f"--user-data-dir={cls.chrome_dir}",
            "about:blank",
        ]
        cls.chrome_proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        active_port = cls.chrome_dir / "DevToolsActivePort"
        deadline = time.monotonic() + 20.0
        ws_url = None
        while time.monotonic() < deadline:
            if cls.chrome_proc.poll() is not None:
                err = cls.chrome_proc.stderr.read().decode("utf-8", "replace")
                raise RuntimeError(f"Chrome exited early: {err[:600]}")
            if active_port.is_file():
                lines = active_port.read_text(encoding="utf-8").splitlines()
                if len(lines) >= 2 and lines[0].isdigit():
                    ws_url = f"ws://127.0.0.1:{lines[0]}{lines[1]}"
                    break
            time.sleep(0.1)
        if ws_url is None:
            raise RuntimeError("Chrome did not publish DevToolsActivePort")
        cls.cdp_ws = _CDPWebSocket(ws_url, timeout=30.0)
        version = cls.cdp_ws.call("Browser.getVersion")
        cls.evidence["chrome_version"] = version.get("product")
        for actor_name in ("member", "op1", "op2", "op3", "shield"):
            cls.actors[actor_name] = _BrowserActor(cls.cdp_ws, actor_name)

    @classmethod
    def tearDownClass(cls) -> None:
        try:
            PROBE_DIR.mkdir(parents=True, exist_ok=True)
            EVIDENCE_PATH.write_text(
                json.dumps(cls.evidence, indent=2, sort_keys=True, default=str),
                encoding="utf-8",
            )
        except Exception:
            pass
        for actor in cls.actors.values():
            actor.dispose()
        cls.actors = {}
        if cls.cdp_ws is not None:
            try:
                cls.cdp_ws.call("Browser.close")
            except Exception:
                pass
            cls.cdp_ws.close()
            cls.cdp_ws = None
        if cls.chrome_proc is not None:
            try:
                cls.chrome_proc.terminate()
                cls.chrome_proc.wait(timeout=5)
            except Exception:
                try:
                    cls.chrome_proc.kill()
                    cls.chrome_proc.wait(timeout=5)
                except Exception:
                    pass
            finally:
                if cls.chrome_proc.stderr is not None:
                    cls.chrome_proc.stderr.close()
            cls.chrome_proc = None
        if cls.chrome_dir is not None and cls.chrome_dir.exists():
            shutil.rmtree(cls.chrome_dir, ignore_errors=True)
            cls.chrome_dir = None
        if cls.uvicorn_proc is not None:
            try:
                cls.uvicorn_proc.terminate()
                cls.uvicorn_proc.wait(timeout=5)
            except Exception:
                try:
                    cls.uvicorn_proc.kill()
                    cls.uvicorn_proc.wait(timeout=5)
                except Exception:
                    pass
            finally:
                if cls.uvicorn_proc.stdout is not None:
                    cls.uvicorn_proc.stdout.close()
                if cls.uvicorn_proc.stderr is not None:
                    cls.uvicorn_proc.stderr.close()
            cls.uvicorn_proc = None
        if cls.docker_bin:
            _run_cmd([cls.docker_bin, "rm", "-f", "-v", CONTAINER_NAME],
                     check=False, timeout=30)

    def _app_conn(self, *, set_tenant: bool = True) -> psycopg.Connection:
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        if set_tenant:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (TENANT_ID,))
        return conn

    def _submit_ordinary_report(self, *, reporter_ref: str,
                                content_text: str) -> dict:
        r = httpx.post(
            f"{self.base_url}/api/reports",
            json={"content_text": content_text, "reporter_ref": reporter_ref},
            timeout=10.0,
        )
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        self.assertEqual(data["disposition"], "admitted")
        self.assertFalse(data["emergency_redirect"])
        self.assertIsNotNone(data["receipt"])
        self.assertEqual(len(data["receipt"]), 43)
        return data

    def _member_read_receipt_http(self, receipt: str) -> httpx.Response:
        return httpx.get(
            f"{self.base_url}/r/{receipt}",
            follow_redirects=False,
            timeout=10.0,
        )

    def _member_submit_challenge_in_chrome(self, receipt: str,
                                           words: str) -> dict:
        member = self.actors["member"]
        member.navigate(f"{self.base_url}/r/{receipt}")
        self.assertEqual(member.cookies(), [])
        member.wait_for(
            "Boolean(document.querySelector('form textarea#why'))",
            timeout=10.0,
            label="receipt contest form",
        )
        member.eval_js(
            f"""(() => {{
                const ta = document.querySelector('form textarea#why');
                ta.value = {json.dumps(words)};
                return ta.value.length;
            }})()"""
        )
        prev_marker = secrets.token_hex(6)
        member.eval_js(f"window.__preSubmit = {json.dumps(prev_marker)};")
        member.eval_js(
            "document.querySelector('form button[type=\"submit\"]').click()"
        )
        member.wait_for(
            f"document.readyState === 'complete' && window.__preSubmit !== {json.dumps(prev_marker)}",
            timeout=15.0,
            label="receipt form POST navigation",
        )
        self.assertEqual(member.cookies(), [])
        return self._member_inspect_receipt_dom()

    def _member_inspect_receipt_dom(self) -> dict:
        member = self.actors["member"]
        return member.eval_js(
            """(() => {
                const ul = document.querySelector('ul[aria-labelledby="contests"]');
                const items = ul
                    ? Array.from(ul.querySelectorAll('li')).map((li) => li.innerText.trim())
                    : [];
                const paras = Array.from(document.querySelectorAll('p')).map(
                    (p) => p.innerText.trim()
                );
                return {
                    url: window.location.pathname,
                    title: document.title,
                    body_text: document.body.innerText.trim(),
                    html: document.documentElement.outerHTML,
                    has_contest_list: Boolean(ul),
                    contest_list_label: document.getElementById('contests')
                        ? document.getElementById('contests').innerText.trim()
                        : null,
                    contest_items: items,
                    paragraphs: paras,
                    has_form: Boolean(document.querySelector('form textarea#why')),
                };
            })()"""
        )

    def _fetch_appeal_db_state(self, card_id: str) -> dict:
        with self._app_conn() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve, overlay, stale_pending, prior_terminal "
                "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (TENANT_ID, card_id),
            )
            card_row = cur.fetchone()
            cur.execute(
                "SELECT appeal_id::text, state, routed_to, answer_class, "
                "answered_by, concerns, created_at "
                "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at, appeal_id",
                (TENANT_ID, card_id),
            )
            appeals = [
                {
                    "appeal_id": r[0],
                    "state": r[1],
                    "routed_to": r[2],
                    "answer_class": r[3],
                    "answered_by": r[4],
                    "concerns": r[5],
                    "created_at": r[6].isoformat(),
                }
                for r in cur.fetchall()
            ]
            cur.execute(
                "SELECT appeal_id::text, started_at, escalated_at, "
                "clock_minutes, clock_version "
                "FROM spine.appeal_clocks WHERE tenant_id = %s "
                "AND appeal_id = ANY(%s::uuid[]) ORDER BY started_at, appeal_id",
                (TENANT_ID, [a["appeal_id"] for a in appeals]),
            )
            clocks = [
                {
                    "appeal_id": r[0],
                    "started_at": r[1].isoformat(),
                    "escalated_at": r[2].isoformat() if r[2] else None,
                    "clock_minutes": int(r[3]) if r[3] is not None else None,
                    "clock_version": r[4],
                }
                for r in cur.fetchall()
            ]
            cur.execute(
                "SELECT staging_seq, literal, payload, folded, created_at "
                "FROM spine.event_staging WHERE tenant_id = %s "
                "AND card_id = %s ORDER BY created_at, staging_seq",
                (TENANT_ID, card_id),
            )
            staged = [
                {
                    "staging_seq": r[0],
                    "literal": r[1],
                    "payload": r[2],
                    "folded": r[3],
                    "created_at": r[4].isoformat(),
                }
                for r in cur.fetchall()
            ]
        return {
            "card": {
                "base": card_row[0],
                "resolve": card_row[1],
                "overlay": card_row[2],
                "stale_pending": card_row[3],
                "prior_terminal": card_row[4],
            } if card_row else None,
            "appeals": appeals,
            "clocks": clocks,
            "staged": staged,
        }

    # ── TEST 1: PG18 stack, role, FORCE RLS, unset-tenant fail-closed, seats ──
    def test_01_pg18_rls_spine_app_and_seeded_seats_verified(self) -> None:
        with psycopg.connect(self.admin_dsn, autocommit=True) as admin_conn:
            with admin_conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.schema_migrations")
                mig_count = cur.fetchone()[0]
                self.assertEqual(mig_count, 177)

                cur.execute(
                    "SELECT rolsuper, rolbypassrls, rolcanlogin "
                    "FROM pg_roles WHERE rolname = 'spine_app'"
                )
                role_row = cur.fetchone()
                self.assertEqual(role_row, (False, False, True))

                cur.execute(
                    "SELECT n.nspname || '.' || c.relname "
                    "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE c.relkind = 'm' AND n.nspname NOT LIKE 'pg\\_%' "
                    "AND n.nspname <> 'information_schema'"
                )
                self.assertEqual(cur.fetchall(), [])

                cur.execute(
                    "SELECT n.nspname || '.' || c.relname, c.relrowsecurity, "
                    "c.relforcerowsecurity, "
                    "(SELECT count(*) FROM pg_policies p "
                    " WHERE p.schemaname = n.nspname AND p.tablename = c.relname) "
                    "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname NOT LIKE 'pg\\_%' "
                    "AND n.nspname <> 'information_schema' "
                    "AND c.relkind IN ('r', 'p') "
                    "ORDER BY 1"
                )
                non_global_tables = []
                rls_violations = []
                for tbl, rls, force_rls, npol in cur.fetchall():
                    if tbl in apply_harness.GLOBALS:
                        continue
                    non_global_tables.append(tbl)
                    if not (rls and force_rls and npol >= 1):
                        rls_violations.append((tbl, rls, force_rls, npol))
                self.assertGreater(len(non_global_tables), 0)
                self.assertEqual(rls_violations, [])

        # Live unset-tenant fail-closed check strictly as spine_app
        with self._app_conn(set_tenant=False) as unset_conn:
            with unset_conn.cursor() as cur:
                cur.execute("SELECT current_user")
                self.assertEqual(cur.fetchone()[0], "spine_app")
                cur.execute("SELECT count(*) FROM spine.operators")
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute("SELECT count(*) FROM spine.appeals")
                self.assertEqual(cur.fetchone()[0], 0)
                with self.assertRaises(psycopg.errors.InsufficientPrivilege) as ctx:
                    cur.execute(
                        "INSERT INTO spine.cards (tenant_id) VALUES (%s)",
                        (TENANT_ID,),
                    )
                self.assertIn("row-level security policy", str(ctx.exception))

        # Verify exact seeded Meridian Ridge seats (no extra grants!)
        with self._app_conn() as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT handle, display_name, active FROM spine.operators "
                "WHERE tenant_id = %s ORDER BY handle",
                (TENANT_ID,),
            )
            operators = cur.fetchall()
            cur.execute(
                "SELECT handle, role, zone FROM spine.operator_roles "
                "WHERE tenant_id = %s ORDER BY handle, role, zone NULLS FIRST",
                (TENANT_ID,),
            )
            roles_rows = cur.fetchall()
            cur.execute("SELECT count(*) FROM spine.ai_runs")
            ai_runs = cur.fetchone()[0]

        self.assertEqual(ai_runs, 0)
        self.assertEqual(
            [o[0] for o in operators],
            ["dean-rivera", "ops-lead", "r-okafor", "shield-backup", "shield-officer"],
        )
        self.assertTrue(all(o[2] for o in operators))
        expected_roles = [
            ("dean-rivera", "approver", None),
            ("ops-lead", "approver", "bldg-aspen"),
            ("ops-lead", "approver", "bldg-cedar"),
            ("ops-lead", "approver", "floor-aspen-2"),
            ("ops-lead", "approver", "zone-north"),
            ("r-okafor", "on_call", None),
            ("shield-backup", "shield_backup", None),
            ("shield-officer", "shield_officer", None),
        ]
        self.assertEqual(roles_rows, expected_roles)

        # Verify loopback uvicorn serves the built Vite SPA on /console
        spa_resp = httpx.get(f"{self.base_url}/console", timeout=10.0)
        self.assertEqual(spa_resp.status_code, 200)
        self.assertIn("<div id=\"root\">", spa_resp.text)

        self.evidence["stack_verification"] = {
            "migrations_count": mig_count,
            "spine_app_role": {
                "rolsuper": False,
                "rolbypassrls": False,
                "rolcanlogin": True,
            },
            "force_rls_non_global_tables_verified": len(non_global_tables),
            "unset_tenant_fail_closed": True,
            "seeded_operators": [
                {"handle": h, "display_name": d, "active": a}
                for h, d, a in operators
            ],
            "seeded_operator_roles": [
                {"handle": h, "role": r, "zone": z}
                for h, r, z in roles_rows
            ],
        }

    # ── TEST 2: Primary M07 & O11 journey (Challenge 1 -> Answer 1 -> Challenge 2
    #            unheld -> Op3 ops-lead discovers, takes over, answers -> Member
    #            reads BOTH answers on same private receipt page) ────────────────
    def test_02_challenge1_answer1_challenge2_unheld_op3_takeover_answer_dual_receipt(
        self,
    ) -> None:
        # Sign in all 4 operator actors in separate isolated Chrome 159 BrowserContexts
        op1 = self.actors["op1"]
        op2 = self.actors["op2"]
        op3 = self.actors["op3"]
        shield = self.actors["shield"]
        member = self.actors["member"]

        op1.sign_in_console(self.base_url, OP1_HANDLE, SANDBOX_PW, "R. Okafor")
        op2.sign_in_console(self.base_url, OP2_HANDLE, SANDBOX_PW, "Dean Rivera")
        op3.sign_in_console(self.base_url, OP3_HANDLE, SANDBOX_PW, "Operations Lead")
        shield.sign_in_console(
            self.base_url, SHIELD_HANDLE, SANDBOX_PW, "Shield Officer"
        )

        # 1. Member files ordinary fictional report A via POST /api/reports
        rep = self._submit_ordinary_report(
            reporter_ref="meridian-member-a@example.edu",
            content_text=(
                "The exterior walkway lamp near Cedar Library south bench "
                "flickered off last evening."
            ),
        )
        card_id = rep["card_id"]
        report_id = rep["report_id"]
        receipt = rep["receipt"]

        # 2. Op1 (r-okafor) finds the card in Queue on /console and closes it as
        #    closed_not_campus through live CardWorkActions UI in Chrome 159
        op1.navigate(f"{self.base_url}/console")
        open_link_sel = f'a[href="/console?card={card_id}"]'
        op1.wait_for(
            f"Boolean(document.querySelector({json.dumps(open_link_sel)}))",
            timeout=15.0,
            label="Op1 queue Open card link",
        )
        op1.eval_js(
            f"document.querySelector({json.dumps(open_link_sel)}).click()"
        )
        op1.wait_for(
            "Boolean(document.querySelector('input[id$=\"-cwa-not-campus-reason\"]'))",
            timeout=15.0,
            label="CardWorkActions not-campus input",
        )
        op1.set_react_value(
            'input[id$="-cwa-not-campus-reason"]',
            "Fixture A initial disposition: municipal sidewalk lamp outside campus boundary.",
        )
        op1.confirm_hold_button('button[id$="-cwa-not-campus-act"]')
        op1.wait_for(
            f"""(() => {{
                const sec = document.querySelector('section[aria-label="Card work actions"]');
                return Boolean(sec && sec.innerText.includes({json.dumps(f'Card {card_id} closed as not campus.')}));
            }})()""",
            timeout=15.0,
            label="CardWorkActions not-campus confirmation",
        )
        db_after_close = self._fetch_appeal_db_state(card_id)
        self.assertEqual(db_after_close["card"]["base"], "closed_not_campus")
        self.assertTrue(any(
            s["literal"] == "report.dispositioned"
            and s["payload"].get("_actor") == {"type": "human", "ref": OP1_HANDLE}
            for s in db_after_close["staged"]
        ))

        # 3. Member opens /r/{receipt} in zero-cookie Chrome 159 & files Challenge 1
        http_before = self._member_read_receipt_http(receipt)
        self.assertEqual(http_before.status_code, 200)
        self.assertEqual(http_before.headers.get("referrer-policy"), "no-referrer")
        self.assertEqual(
            http_before.headers.get("x-content-type-options"), "nosniff"
        )
        self.assertEqual(http_before.headers.get("cache-control"), "no-store")
        self.assertIn(receipt_door.SEATED["not_campus"], http_before.text)

        ch1_words = (
            "Challenge one: this lamp sits inside the Cedar Library courtyard "
            "owned by Meridian Ridge, not the city sidewalk."
        )
        dom_after_ch1 = self._member_submit_challenge_in_chrome(receipt, ch1_words)
        self.assertIn(appeal.HELD, dom_after_ch1["body_text"])
        self.assertNotIn(OP2_HANDLE, dom_after_ch1["html"])
        self.assertNotIn(OP1_HANDLE, dom_after_ch1["html"])

        db_after_ch1 = self._fetch_appeal_db_state(card_id)
        self.assertEqual(len(db_after_ch1["appeals"]), 1)
        ch1_id = db_after_ch1["appeals"][0]["appeal_id"]
        self.assertEqual(db_after_ch1["appeals"][0]["state"], "routed")
        self.assertEqual(db_after_ch1["appeals"][0]["routed_to"], OP2_HANDLE)
        self.assertEqual(len(db_after_ch1["clocks"]), 1)
        self.assertIsNone(db_after_ch1["clocks"][0]["escalated_at"])

        # 4. Op2 (dean-rivera) answers Challenge 1 (`handling_stands`) via live Chrome UI
        op2.navigate(f"{self.base_url}/console")
        op2.wait_for(
            f"Boolean(document.querySelector('#appeal-outcome-{ch1_id}'))",
            timeout=15.0,
            label="Op2 Challenge 1 answer form",
        )
        op2.set_react_value(f"#appeal-outcome-{ch1_id}", "handling_stands")
        op2.set_react_value(
            f"#appeal-answer-reason-{ch1_id}",
            "Checked parcel line map; this fixture pole belongs to municipal right of way.",
        )
        op2.confirm_hold_button(f"#appeal-answer-act-{ch1_id}")
        op2.wait_for(
            f"""(() => {{
                const sec = document.querySelector('section[aria-label="Open appeals"]');
                return Boolean(sec && sec.innerText.includes({json.dumps(f'Answer recorded for appeal {ch1_id}.')}));
            }})()""",
            timeout=15.0,
            label="Op2 Challenge 1 answer confirmation",
        )
        db_after_ans1 = self._fetch_appeal_db_state(card_id)
        self.assertEqual(db_after_ans1["appeals"][0]["state"], "answered")
        self.assertEqual(
            db_after_ans1["appeals"][0]["answer_class"], "handling_stands"
        )
        self.assertEqual(db_after_ans1["appeals"][0]["answered_by"], OP2_HANDLE)
        self.assertEqual(db_after_ans1["card"]["base"], "closed_not_campus")

        # 5. Member reads Answer 1 on same /r/{receipt}, then files Challenge 2
        member.navigate(f"{self.base_url}/r/{receipt}")
        dom_ans1 = self._member_inspect_receipt_dom()
        expected_ans1_sentence = (
            f"{appeal.HELD} "
            f"{appeal.ANSWERED.format(outcome=appeal.OUTCOME_WORDS['handling_stands'])} "
            f"{appeal.WHY_NOT['handling_stands']}"
        )
        self.assertIn(expected_ans1_sentence, dom_ans1["body_text"])
        self.assertTrue(dom_ans1["has_form"])

        ch2_words = (
            "Challenge two: facilities asset plaque MR-204 is riveted to that "
            "lamp post, proving Meridian Ridge maintains it."
        )
        dom_after_ch2 = self._member_submit_challenge_in_chrome(receipt, ch2_words)
        self.assertTrue(dom_after_ch2["has_contest_list"])
        self.assertEqual(dom_after_ch2["contest_list_label"], receipt_door.CONTEST_LIST)
        self.assertEqual(len(dom_after_ch2["contest_items"]), 2)
        self.assertIn(f"Contest 1: {expected_ans1_sentence}",
                      dom_after_ch2["contest_items"][0])
        self.assertEqual(
            dom_after_ch2["contest_items"][1],
            f"Contest 2: {appeal.UNHELD} {receipt_door.NOT_SEATED}",
        )
        self.assertNotIn(appeal.HELD, dom_after_ch2["contest_items"][1])

        # Verify Challenge 2 PG18 state (both campus-wide seats contested -> unheld!)
        db_after_ch2 = self._fetch_appeal_db_state(card_id)
        self.assertEqual(len(db_after_ch2["appeals"]), 2)
        ch2_row = db_after_ch2["appeals"][1]
        ch2_id = ch2_row["appeal_id"]
        self.assertEqual(ch2_row["state"], "opened")
        self.assertIsNone(ch2_row["routed_to"])
        self.assertEqual(len(db_after_ch2["clocks"]), 2)
        ch2_clock = next(c for c in db_after_ch2["clocks"] if c["appeal_id"] == ch2_id)
        self.assertIsNone(ch2_clock["escalated_at"])
        ch2_staged = [
            s for s in db_after_ch2["staged"]
            if s["payload"].get("appeal_id") == ch2_id
        ]
        self.assertEqual([s["literal"] for s in ch2_staged], ["appeal.opened"])

        # 6. Discovery check across ALL /console views (API + Chrome 159 DOM)
        #    for Op1 (r-okafor), Op2 (dean-rivera), Shield (shield-officer), Op3 (ops-lead)
        discovery: dict = {}
        for label, actor, handle in (
            ("op1_r_okafor", op1, OP1_HANDLE),
            ("op2_dean_rivera", op2, OP2_HANDLE),
            ("shield_officer", shield, SHIELD_HANDLE),
            ("op3_ops_lead", op3, OP3_HANDLE),
        ):
            actor.navigate(f"{self.base_url}/console")
            actor.wait_for(
                f"""(() => {{
                    const sec = document.querySelector('section[aria-label="Open appeals"]');
                    return Boolean(sec && sec.innerText.includes({json.dumps(ch2_id)}));
                }})()""",
                timeout=15.0,
                label=f"{label} sees Challenge 2 in Open appeals",
            )
            api_views = {
                "appeals": actor.fetch_json("/api/console/appeals"),
                "stale": actor.fetch_json("/api/console/stale"),
                "queue": actor.fetch_json("/api/console/queue"),
                "dispatch": actor.fetch_json("/api/console/dispatch"),
                "escalations": actor.fetch_json("/api/console/escalations"),
            }
            dom_views = actor.snapshot_console_panels(expand_stale=True)
            has_takeover_btn = actor.eval_js(
                f"Boolean(document.querySelector('#appeal-takeover-act-{ch2_id}'))"
            )
            has_answer_btn = actor.eval_js(
                f"Boolean(document.querySelector('#appeal-answer-act-{ch2_id}'))"
            )
            has_card_link_in_appeals = actor.eval_js(
                f"""(() => {{
                    const sec = document.querySelector('section[aria-label="Open appeals"]');
                    return Boolean(sec && sec.querySelector('a[href*="{card_id}"]'));
                }})()"""
            )
            discovery[label] = {
                "handle": handle,
                "api_views": api_views,
                "dom_views": dom_views,
                "has_takeover_btn": has_takeover_btn,
                "has_answer_btn": has_answer_btn,
                "has_card_link_in_appeals": has_card_link_in_appeals,
            }

        # Verify Op1 & Op2 are barred as contested (UI + API)
        for key in ("op1_r_okafor", "op2_dean_rivera"):
            app_resp = discovery[key]["api_views"]["appeals"]
            self.assertEqual(app_resp["status"], 200)
            row = app_resp["data"]["appeals"][0]
            self.assertIsNone(row["held_by"])
            self.assertEqual(row["this_seat"]["code"], "contested")
            self.assertFalse(row["this_seat"]["may_take_over"])
            self.assertFalse(row["this_seat"]["may_answer"])
            self.assertFalse(discovery[key]["has_takeover_btn"])
            self.assertFalse(discovery[key]["has_answer_btn"])
            self.assertIn(appeal.CONTESTED, discovery[key]["dom_views"]["appeals"])
            self.assertEqual(discovery[key]["api_views"]["stale"]["data"]["tasks"], [])
            self.assertEqual(discovery[key]["api_views"]["queue"]["data"]["rows"], [])
            self.assertEqual(discovery[key]["api_views"]["dispatch"]["data"]["pages"], [])

        op1_takeover_refusal = op1.fetch_json(
            f"/api/console/appeals/{ch2_id}/take-over",
            method="POST",
            body={"reason": "Contested Op1 probe"},
        )
        self.assertEqual(op1_takeover_refusal["status"], 403)
        self.assertEqual(op1_takeover_refusal["data"]["detail"]["code"], "contested")

        op2_takeover_refusal = op2.fetch_json(
            f"/api/console/appeals/{ch2_id}/take-over",
            method="POST",
            body={"reason": "Contested Op2 probe"},
        )
        self.assertEqual(op2_takeover_refusal["status"], 403)
        self.assertEqual(op2_takeover_refusal["data"]["detail"]["code"], "contested")

        # Verify shield-officer contrast (Ruling 140)
        sh_app = discovery["shield_officer"]["api_views"]["appeals"]["data"]["appeals"][0]
        self.assertEqual(sh_app["this_seat"]["code"], "shield_seat")
        self.assertFalse(sh_app["this_seat"]["may_take_over"])
        self.assertFalse(sh_app["this_seat"]["may_answer"])
        self.assertIn(appeal.SHIELD_SEAT, discovery["shield_officer"]["dom_views"]["appeals"])
        for view_key in ("stale", "queue", "dispatch", "escalations"):
            self.assertEqual(
                discovery["shield_officer"]["api_views"][view_key]["status"], 403
            )
            self.assertEqual(
                discovery["shield_officer"]["api_views"][view_key]["data"]["detail"]["code"],
                "shield_seat",
            )
        shield_takeover_refusal = shield.fetch_json(
            f"/api/console/appeals/{ch2_id}/take-over",
            method="POST",
            body={"reason": "Shield contrast probe"},
        )
        self.assertEqual(shield_takeover_refusal["status"], 403)
        self.assertEqual(shield_takeover_refusal["data"]["detail"]["code"], "shield_seat")

        # Verify Op3 (ops-lead, seeded non-campus-wide zoned approver) discovers unheld Challenge 2!
        op3_row = discovery["op3_ops_lead"]["api_views"]["appeals"]["data"]["appeals"][0]
        self.assertEqual(op3_row["appeal_id"], ch2_id)
        self.assertEqual(op3_row["state"], "opened")
        self.assertIsNone(op3_row["held_by"])
        self.assertEqual(op3_row["this_seat"]["code"], "not_held")
        self.assertEqual(op3_row["this_seat"]["message"], appeal.NOT_HELD)
        self.assertTrue(op3_row["this_seat"]["may_take_over"])
        self.assertFalse(op3_row["this_seat"]["may_answer"])
        self.assertTrue(discovery["op3_ops_lead"]["has_takeover_btn"])
        self.assertFalse(discovery["op3_ops_lead"]["has_answer_btn"])
        self.assertFalse(discovery["op3_ops_lead"]["has_card_link_in_appeals"])
        self.assertIn("OPEN APPEAL · NOBODY HOLDS IT",
                      discovery["op3_ops_lead"]["dom_views"]["appeals"])
        self.assertIn("Hold to take over this appeal",
                      discovery["op3_ops_lead"]["dom_views"]["appeals"])
        self.assertNotIn(appeal.NOT_HELD,
                         discovery["op3_ops_lead"]["dom_views"]["appeals"])

        # Direct answer BEFORE take-over must fail 403 not_held
        op3_direct_ans = op3.fetch_json(
            f"/api/console/appeals/{ch2_id}/answer",
            method="POST",
            body={"outcome": "handling_stands", "reason": "Before take-over probe"},
        )
        self.assertEqual(op3_direct_ans["status"], 403)
        self.assertEqual(op3_direct_ans["data"]["detail"]["code"], "not_held")
        self.assertIsNone(op3_direct_ans["data"]["detail"]["held_by"])
        self.assertTrue(op3_direct_ans["data"]["detail"]["may_take_over"])

        # 7. Op3 (ops-lead) takes over Challenge 2 via live Chrome 159 Appeals UI!
        op3.set_react_value(
            f"#appeal-takeover-reason-{ch2_id}",
            "Taking over unheld second challenge because both campus-wide seats are contested.",
        )
        op3.confirm_hold_button(f"#appeal-takeover-act-{ch2_id}")
        op3.wait_for(
            f"""(() => {{
                const sec = document.querySelector('section[aria-label="Open appeals"]');
                return Boolean(
                    sec
                    && sec.innerText.includes({json.dumps(f'Took over appeal {ch2_id}.')})
                    && document.querySelector('#appeal-outcome-{ch2_id}')
                );
            }})()""",
            timeout=15.0,
            label="Op3 Challenge 2 takeover confirmation and AnswerAct",
        )
        op3_dom_after_takeover = op3.eval_js(
            "document.querySelector('section[aria-label=\"Open appeals\"]').innerText.trim()"
        )
        self.assertIn("OPEN APPEAL · HELD BY YOU", op3_dom_after_takeover)
        self.assertIn(f"held by {OP3_HANDLE}", op3_dom_after_takeover)

        db_after_takeover = self._fetch_appeal_db_state(card_id)
        self.assertEqual(db_after_takeover["appeals"][1]["state"], "routed")
        self.assertEqual(db_after_takeover["appeals"][1]["routed_to"], OP3_HANDLE)
        takeover_events = [
            s for s in db_after_takeover["staged"]
            if s["literal"] == "appeal.routed"
            and s["payload"].get("appeal_id") == ch2_id
        ]
        self.assertEqual(len(takeover_events), 1)
        self.assertEqual(takeover_events[0]["payload"]["to"], OP3_HANDLE)
        self.assertIsNone(takeover_events[0]["payload"]["from"])
        self.assertEqual(
            takeover_events[0]["payload"]["_actor"],
            {"type": "human", "ref": OP3_HANDLE},
        )

        # Member receipt now shows Contest 2 as held (never naming ops-lead)
        member.navigate(f"{self.base_url}/r/{receipt}")
        dom_ch2_held = self._member_inspect_receipt_dom()
        self.assertEqual(
            dom_ch2_held["contest_items"][1],
            f"Contest 2: {appeal.HELD} {receipt_door.NOT_SEATED}",
        )
        self.assertNotIn(OP3_HANDLE, dom_ch2_held["html"])

        # 8. Op3 (ops-lead) answers Challenge 2 (`handling_stands`) via live Chrome 159 UI!
        op3_answer_reason = (
            "Verified with facilities asset registry: plaque MR-204 was retired "
            "when the walkway parcel transferred to municipal lighting."
        )
        op3.set_react_value(f"#appeal-outcome-{ch2_id}", "handling_stands")
        op3.set_react_value(f"#appeal-answer-reason-{ch2_id}", op3_answer_reason)
        op3.confirm_hold_button(f"#appeal-answer-act-{ch2_id}")
        op3.wait_for(
            f"""(() => {{
                const sec = document.querySelector('section[aria-label="Open appeals"]');
                return Boolean(
                    sec
                    && sec.innerText.includes({json.dumps(f'Answer recorded for appeal {ch2_id}.')})
                    && sec.innerText.includes('No open appeals.')
                );
            }})()""",
            timeout=15.0,
            label="Op3 Challenge 2 answer confirmation",
        )
        op3_dom_after_answer = op3.eval_js(
            "document.querySelector('section[aria-label=\"Open appeals\"]').innerText.trim()"
        )

        db_after_ans2 = self._fetch_appeal_db_state(card_id)
        self.assertEqual(db_after_ans2["appeals"][1]["state"], "answered")
        self.assertEqual(
            db_after_ans2["appeals"][1]["answer_class"], "handling_stands"
        )
        self.assertEqual(db_after_ans2["appeals"][1]["answered_by"], OP3_HANDLE)
        ans2_events = [
            s for s in db_after_ans2["staged"]
            if s["literal"] == "appeal.answered"
            and s["payload"].get("appeal_id") == ch2_id
        ]
        self.assertEqual(len(ans2_events), 1)
        self.assertEqual(ans2_events[0]["payload"]["outcome"], "handling_stands")
        self.assertEqual(
            ans2_events[0]["payload"]["_actor"],
            {"type": "human", "ref": OP3_HANDLE},
        )
        with self._app_conn() as conn:
            fold_report = fold.fold_staging(conn, tenant_id=TENANT_ID)
        self.assertEqual(fold_report["quarantined"], 0)
        self.assertGreaterEqual(fold_report["sealed"], 8)
        ledger_resp = op3.fetch_json(f"/api/console/cards/{card_id}/ledger")
        self.assertEqual(ledger_resp["status"], 200)
        ledger_literals = [e["literal"] for e in ledger_resp["data"]["entries"]]
        for want_lit in (
            "report.received",
            "report.dispositioned",
            "appeal.opened",
            "appeal.routed",
            "appeal.answered",
        ):
            self.assertIn(want_lit, ledger_literals)

        # 9. Member loads SAME private receipt page in zero-cookie Chrome 159 ->
        #    reads BOTH Answer 1 AND Answer 2!
        http_final = self._member_read_receipt_http(receipt)
        self.assertEqual(http_final.status_code, 200)
        final_headers = {
            "referrer-policy": http_final.headers.get("referrer-policy"),
            "x-content-type-options": http_final.headers.get("x-content-type-options"),
            "cache-control": http_final.headers.get("cache-control"),
            "content-type": http_final.headers.get("content-type"),
        }
        self.assertEqual(final_headers["referrer-policy"], "no-referrer")
        self.assertEqual(final_headers["x-content-type-options"], "nosniff")
        self.assertEqual(final_headers["cache-control"], "no-store")

        member.navigate(f"{self.base_url}/r/{receipt}")
        self.assertEqual(member.cookies(), [])
        dom_final = self._member_inspect_receipt_dom()
        self.assertTrue(dom_final["has_contest_list"])
        self.assertEqual(dom_final["contest_list_label"], receipt_door.CONTEST_LIST)
        self.assertEqual(len(dom_final["contest_items"]), 2)
        self.assertEqual(
            dom_final["contest_items"][0],
            f"Contest 1: {expected_ans1_sentence} {receipt_door.NOT_SEATED}",
        )
        self.assertEqual(
            dom_final["contest_items"][1],
            f"Contest 2: {expected_ans1_sentence} {receipt_door.NOT_SEATED}",
        )
        for forbidden in (
            OP1_HANDLE, OP2_HANDLE, OP3_HANDLE,
            "parcel line map", "plaque MR-204",
            card_id, report_id, ch1_id, ch2_id,
        ):
            self.assertNotIn(forbidden, dom_final["html"])

        self.evidence["fixture_a_primary"] = {
            "card_id": card_id,
            "report_id": report_id,
            "challenge1_id": ch1_id,
            "challenge2_id": ch2_id,
            "db_after_challenge2_opened": db_after_ch2,
            "member_dom_while_ch2_unheld": {
                "contest_items": dom_after_ch2["contest_items"],
                "body_text": dom_after_ch2["body_text"],
            },
            "discovery_before_takeover": {
                k: {
                    "handle": v["handle"],
                    "appeals_status": v["api_views"]["appeals"]["status"],
                    "appeals_this_seat": v["api_views"]["appeals"]["data"]["appeals"][0]["this_seat"],
                    "stale_status": v["api_views"]["stale"]["status"],
                    "stale_count": len(v["api_views"]["stale"]["data"].get("tasks", []))
                    if isinstance(v["api_views"]["stale"]["data"], dict) else None,
                    "queue_status": v["api_views"]["queue"]["status"],
                    "dispatch_status": v["api_views"]["dispatch"]["status"],
                    "escalations_status": v["api_views"]["escalations"]["status"],
                    "has_takeover_btn": v["has_takeover_btn"],
                    "has_answer_btn": v["has_answer_btn"],
                    "has_card_link_in_appeals": v["has_card_link_in_appeals"],
                    "appeals_dom": v["dom_views"]["appeals"],
                }
                for k, v in discovery.items()
            },
            "direct_refusals_before_takeover": {
                "op1_takeover": op1_takeover_refusal,
                "op2_takeover": op2_takeover_refusal,
                "shield_takeover": shield_takeover_refusal,
                "op3_answer_before_takeover": op3_direct_ans,
            },
            "op3_dom_after_takeover": op3_dom_after_takeover,
            "op3_dom_after_answer": op3_dom_after_answer,
            "member_dom_ch2_held": dom_ch2_held["contest_items"],
            "db_after_answer2": db_after_ans2,
            "fold_report_after_answer2": fold_report,
            "ledger_entry_count": len(ledger_resp["data"]["entries"]),
            "ledger_entries_summary": [
                {
                    "seq": e["seq"],
                    "literal": e["literal"],
                    "actor_type": e["actor_type"],
                    "actor_ref": e["actor_ref"],
                }
                for e in ledger_resp["data"]["entries"]
            ],
            "member_final_receipt_headers": final_headers,
            "member_final_receipt_dom": {
                "contest_list_label": dom_final["contest_list_label"],
                "contest_items": dom_final["contest_items"],
                "body_text": dom_final["body_text"],
            },
        }

    # ── TEST 3: Clean Fixture B — `handling_was_wrong` reopen boundary & distinct
    #            dual answers (Answer 1 = handling_stands, Answer 2 = handling_was_wrong)
    def test_03_fixture_b_handling_was_wrong_reopen_boundary_and_distinct_dual_answers(
        self,
    ) -> None:
        op1 = self.actors["op1"]
        op2 = self.actors["op2"]
        op3 = self.actors["op3"]
        member = self.actors["member"]

        rep = self._submit_ordinary_report(
            reporter_ref="meridian-member-b@example.edu",
            content_text=(
                "The handrail bolts on the east terrace stairs of Aspen Hall "
                "are loose near the lower landing."
            ),
        )
        card_id = rep["card_id"]
        receipt = rep["receipt"]

        # Op1 closes closed_not_campus via ordinary console route
        r_close = op1.fetch_json(
            f"/api/console/cards/{card_id}/not-campus",
            method="POST",
            body={"reason": "Fixture B initial disposition: outside campus scope."},
        )
        self.assertEqual(r_close["status"], 200)

        # Member files Challenge 1 -> routed to Op2 (dean-rivera)
        self._member_submit_challenge_in_chrome(
            receipt,
            "Fixture B challenge one: east terrace stairs are part of Aspen Hall.",
        )
        db1 = self._fetch_appeal_db_state(card_id)
        ch1_id = db1["appeals"][0]["appeal_id"]
        self.assertEqual(db1["appeals"][0]["routed_to"], OP2_HANDLE)

        # Op2 answers Challenge 1 (`handling_stands`)
        r_ans1 = op2.fetch_json(
            f"/api/console/appeals/{ch1_id}/answer",
            method="POST",
            body={
                "outcome": "handling_stands",
                "reason": "Fixture B review one: terrace classified off-campus.",
            },
        )
        self.assertEqual(r_ans1["status"], 200)

        # Member files Challenge 2 -> unheld (both campus-wide seats contested)
        self._member_submit_challenge_in_chrome(
            receipt,
            "Fixture B challenge two: Aspen Hall site plan marks east terrace as campus property.",
        )
        db2 = self._fetch_appeal_db_state(card_id)
        ch2_id = db2["appeals"][1]["appeal_id"]
        self.assertEqual(db2["appeals"][1]["state"], "opened")
        self.assertIsNone(db2["appeals"][1]["routed_to"])

        # Op3 (ops-lead) takes over Challenge 2
        r_to = op3.fetch_json(
            f"/api/console/appeals/{ch2_id}/take-over",
            method="POST",
            body={"reason": "Fixture B takeover by eligible third seat ops-lead."},
        )
        self.assertEqual(r_to["status"], 200)

        # Check UI caveat and API 409 refusal when attempting `handling_was_wrong` while still closed
        op3.navigate(f"{self.base_url}/console")
        op3.wait_for(
            f"Boolean(document.querySelector('#appeal-outcome-{ch2_id}'))",
            timeout=15.0,
            label="Fixture B Op3 answer form",
        )
        op3.set_react_value(f"#appeal-outcome-{ch2_id}", "handling_was_wrong")
        caveat_text = op3.wait_for(
            f"""(() => {{
                const el = document.getElementById({json.dumps(f'appeal-caveat-{ch2_id}')});
                return el ? el.innerText.trim() : null;
            }})()""",
            timeout=10.0,
            label="handling_was_wrong caveat",
        )
        self.assertIn("reopened for correction first from the card", caveat_text)

        refused_closed = op3.fetch_json(
            f"/api/console/appeals/{ch2_id}/answer",
            method="POST",
            body={
                "outcome": "handling_was_wrong",
                "reason": "Confirmed Aspen Hall east terrace is campus property.",
            },
        )
        self.assertEqual(refused_closed["status"], 409)
        self.assertEqual(
            refused_closed["data"]["detail"], appeal.HANDLING_STILL_CLOSED
        )

        # Open /console?card=<card_id> as Op3 in Chrome 159 and verify whether ANY
        # UI button exists to reopen a closed card!
        op3.navigate(f"{self.base_url}/console?card={card_id}")
        op3.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Card work actions\"]'))",
            timeout=15.0,
            label="Fixture B card page loaded",
        )
        card_page_reopen_controls = op3.eval_js(
            """(() => {
                const btns = Array.from(document.querySelectorAll('button, a'));
                return btns
                    .map((b) => (b.innerText || '').trim())
                    .filter((t) => /reopen/i.test(t));
            })()"""
        )
        self.assertEqual(card_page_reopen_controls, [])

        # Reopen via the ordinary public backend route POST /api/console/cards/{id}/reopen
        r_reopen = op3.fetch_json(
            f"/api/console/cards/{card_id}/reopen",
            method="POST",
            body={"reason": "Site plan confirms Aspen Hall east terrace is campus property."},
        )
        self.assertEqual(r_reopen["status"], 200)
        self.assertEqual(r_reopen["data"]["base"], "reopened_for_correction")
        self.assertEqual(r_reopen["data"]["prior_terminal"], "closed_not_campus")
        self.assertEqual(r_reopen["data"]["reopened_by"], OP3_HANDLE)

        # Now Op3 answers Challenge 2 (`handling_was_wrong`) via live Chrome 159 Appeals UI!
        op3.navigate(f"{self.base_url}/console")
        op3.wait_for(
            f"Boolean(document.querySelector('#appeal-outcome-{ch2_id}'))",
            timeout=15.0,
            label="Fixture B Op3 answer form after reopen",
        )
        op3.set_react_value(f"#appeal-outcome-{ch2_id}", "handling_was_wrong")
        op3.set_react_value(
            f"#appeal-answer-reason-{ch2_id}",
            "Card reopened for correction; Aspen Hall east terrace is campus property.",
        )
        op3.confirm_hold_button(f"#appeal-answer-act-{ch2_id}")
        op3.wait_for(
            f"""(() => {{
                const sec = document.querySelector('section[aria-label="Open appeals"]');
                return Boolean(sec && sec.innerText.includes({json.dumps(f'Answer recorded for appeal {ch2_id}.')}));
            }})()""",
            timeout=15.0,
            label="Fixture B handling_was_wrong confirmation",
        )

        # Member reads BOTH distinct answers on the SAME private receipt page!
        member.navigate(f"{self.base_url}/r/{receipt}")
        self.assertEqual(member.cookies(), [])
        dom_b = self._member_inspect_receipt_dom()
        expected_1 = (
            f"{appeal.HELD} "
            f"{appeal.ANSWERED.format(outcome=appeal.OUTCOME_WORDS['handling_stands'])} "
            f"{appeal.WHY_NOT['handling_stands']}"
        )
        expected_2 = (
            f"{appeal.HELD} "
            f"{appeal.ANSWERED.format(outcome=appeal.OUTCOME_WORDS['handling_was_wrong'])} "
            f"{appeal.WHY_NOT['handling_was_wrong']}"
        )
        self.assertTrue(dom_b["has_contest_list"])
        self.assertEqual(len(dom_b["contest_items"]), 2)
        self.assertEqual(
            dom_b["contest_items"][0],
            f"Contest 1: {expected_1} {receipt_door.NOT_SEATED}",
        )
        self.assertEqual(
            dom_b["contest_items"][1],
            f"Contest 2: {expected_2} {receipt_door.NOT_SEATED}",
        )
        self.assertIn(receipt_door.DRAFTS["reopened"], dom_b["body_text"])
        self.assertIn(receipt_door.NO_NEED_TO_REPORT_AGAIN, dom_b["body_text"])

        self.evidence["fixture_b_handling_was_wrong"] = {
            "card_id": card_id,
            "challenge1_id": ch1_id,
            "challenge2_id": ch2_id,
            "ui_caveat_text": caveat_text,
            "refused_while_closed": refused_closed,
            "card_page_reopen_ui_controls": card_page_reopen_controls,
            "api_reopen_response": r_reopen,
            "member_dual_distinct_contest_items": dom_b["contest_items"],
            "member_body_text": dom_b["body_text"],
        }

    # ── TEST 4: Visibility vs. Actual Page vs. Human Acknowledgment on Overdue
    #            Unheld Challenge 2 (Fixtures C & D) ────────────────────────────
    def test_04_visibility_vs_actual_page_vs_human_acknowledgment(self) -> None:
        op1 = self.actors["op1"]
        op2 = self.actors["op2"]
        op3 = self.actors["op3"]

        def _make_unheld_challenge2(tag: str) -> tuple[str, str]:
            rep = self._submit_ordinary_report(
                reporter_ref=f"meridian-member-{tag}@example.edu",
                content_text=(
                    f"Fixture {tag}: bicycle rack bolt near Cedar Hall west entry "
                    "is loose and wobbling."
                ),
            )
            cid = rep["card_id"]
            rec = rep["receipt"]
            r_c = op1.fetch_json(
                f"/api/console/cards/{cid}/not-campus",
                method="POST",
                body={"reason": f"Fixture {tag} initial not-campus decision."},
            )
            self.assertEqual(r_c["status"], 200)
            self._member_submit_challenge_in_chrome(
                rec, f"Fixture {tag} challenge one: rack is on campus concrete pad."
            )
            c1 = self._fetch_appeal_db_state(cid)["appeals"][0]["appeal_id"]
            r_a1 = op2.fetch_json(
                f"/api/console/appeals/{c1}/answer",
                method="POST",
                body={
                    "outcome": "handling_stands",
                    "reason": f"Fixture {tag} review one: upheld not-campus.",
                },
            )
            self.assertEqual(r_a1["status"], 200)
            self._member_submit_challenge_in_chrome(
                rec, f"Fixture {tag} challenge two: campus map lists rack C-12."
            )
            db_s = self._fetch_appeal_db_state(cid)
            c2 = db_s["appeals"][1]["appeal_id"]
            self.assertEqual(db_s["appeals"][1]["state"], "opened")
            self.assertIsNone(db_s["appeals"][1]["routed_to"])
            return cid, c2

        # ── 4A: Unconfigured campus default (no timezone, no oncall_contacts/roster)
        card_c, ch2_c = _make_unheld_challenge2("c")

        with self._app_conn() as conn:
            # Verify default window assembly is unconfigured when timezone IS NULL
            default_win, default_win_reason = window.assemble_window(
                conn, tenant_id=TENANT_ID
            )
            self.assertIsNone(default_win)
            self.assertIn("no timezone", default_win_reason)

            # CONSTRUCTED STEP: backdate spine.appeal_clocks.started_at by 245 min
            # (permitted by 0142 trigger moving earlier) to simulate >240m overdue clock
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.appeal_clocks "
                    "SET started_at = now() - interval '245 minutes' "
                    "WHERE tenant_id = %s AND appeal_id = %s",
                    (TENANT_ID, ch2_c),
                )
            self.evidence["constructed_steps"].append(
                f"Backdated spine.appeal_clocks.started_at by 245 minutes for "
                f"Fixture C appeal {ch2_c} to exercise overdue >240m escalation."
            )

            sweep_clk_c = escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_ID)
            self.assertEqual(sweep_clk_c, {"escalated": 1})

            # Before any oncall_contacts / roster is set: paging reports unconfigured
            page_unconf = paging.sweep_pages(
                conn, tenant_id=TENANT_ID, window_at=lambda _dt: "after_hours"
            )
            self.assertEqual(page_unconf.get("unconfigured"), "oncall_contact")
            self.assertEqual(page_unconf.get("pages_sent"), 0)

        # Verify StaleTasks visibility in API + Chrome 159 DOM for Op3 (ops-lead)
        op3.navigate(f"{self.base_url}/console")
        stale_api_c = op3.fetch_json("/api/console/stale")
        self.assertEqual(stale_api_c["status"], 200)
        stale_rows_c = stale_api_c["data"]["tasks"]
        self.assertEqual(len(stale_rows_c), 1)
        self.assertIsNone(stale_rows_c[0]["task_id"])
        self.assertEqual(stale_rows_c[0]["kind"], "appeal_unanswered")
        self.assertEqual(stale_rows_c[0]["appeal_id"], ch2_c)
        self.assertIsNone(stale_rows_c[0]["held_by"])

        op3_panels_stale = op3.snapshot_console_panels(expand_stale=True)
        self.assertIn("OPEN APPEAL ESCALATION · HANDLE IN OPEN APPEALS",
                      op3_panels_stale["stale_tasks"])
        self.assertIn(ch2_c, op3_panels_stale["stale_tasks"])
        self.assertIn("unheld", op3_panels_stale["stale_tasks"])
        self.assertIn(
            "This escalated appeal has no stale task to resolve here. "
            "Answer or take it over in the Open appeals panel.",
            op3_panels_stale["stale_tasks"],
        )

        # ── 4B: Campus configures timezone + on-call roster naming ONLY the two
        #         campus-wide seats (primary=r-okafor, backup=dean-rivera) ─────
        with self._app_conn() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.tenants SET timezone = 'America/New_York' "
                "WHERE tenant_id = %s",
                (TENANT_ID,),
            )
        self.evidence["constructed_steps"].append(
            "Set spine.tenants.timezone = 'America/New_York' on Meridian Ridge so "
            "window.assemble_window evaluates business_hours vs after_hours."
        )

        r_roster_1 = op1.fetch_json(
            "/api/console/oncall/roster",
            method="PUT",
            body={
                "primary_ref": OP1_HANDLE,
                "primary_endpoint": "+12015550101",
                "backup_ref": OP2_HANDLE,
                "backup_endpoint": "+12015550102",
            },
        )
        self.assertEqual(r_roster_1["status"], 200)
        self.assertEqual(r_roster_1["data"]["primary"]["seat_ref"], OP1_HANDLE)
        self.assertEqual(r_roster_1["data"]["backup"]["seat_ref"], OP2_HANDLE)

        receiver_4b = _LocalSmsReceiver()
        with self._app_conn() as conn:
            win_fn, win_err = window.assemble_window(conn, tenant_id=TENANT_ID)
            self.assertIsNone(win_err)
            self.assertIsNotNone(win_fn)

            # During business hours (Wed 15:00 UTC = 10:00 EST): 0 appeal pages!
            bh_utc = datetime(2026, 12, 30, 15, 0, tzinfo=timezone.utc)
            self.assertEqual(win_fn(bh_utc), "business_hours")
            page_bh = paging.sweep_pages(
                conn, tenant_id=TENANT_ID, window_at=win_fn, now=bh_utc
            )
            self.assertEqual(page_bh.get("reason"), "window_open")
            self.assertEqual(page_bh.get("pages_sent"), 0)

            # After hours (Wed 07:00 UTC = 02:00 EST): page row written to ops-lead!
            ah_utc = datetime(2026, 12, 30, 7, 0, tzinfo=timezone.utc)
            self.assertEqual(win_fn(ah_utc), "after_hours")
            page_ah = paging.sweep_pages(
                conn, tenant_id=TENANT_ID, window_at=win_fn, now=ah_utc
            )
            self.assertEqual(page_ah["pages_sent"], 1)

            # Run page_delivery.beat with disconnected local SMS receiver seam!
            delivery_4b = page_delivery.beat(
                conn, tenant_id=TENANT_ID, wire=receiver_4b
            )
            self.assertEqual(delivery_4b["sent"], 0)
            self.assertEqual(delivery_4b["manual"], 1)
            self.assertEqual(receiver_4b.sent, [])

            with conn.cursor() as cur:
                cur.execute(
                    "SELECT p.page_id::text, p.subject_kind, p.subject_id::text, "
                    "p.contact_ref, p.channel, p.acked_at, p.acked_by, "
                    "d.phase, d.sealed_cascade, d.manual_required_at "
                    "FROM spine.pages p LEFT JOIN spine.page_deliveries d "
                    "ON d.tenant_id = p.tenant_id AND d.page_id = p.page_id "
                    "WHERE p.tenant_id = %s AND p.subject_id = %s",
                    (TENANT_ID, ch2_c),
                )
                page_c_row = cur.fetchone()
                cur.execute(
                    "SELECT count(*) FROM spine.page_delivery_attempts "
                    "WHERE tenant_id = %s AND page_id = %s",
                    (TENANT_ID, page_c_row[0]),
                )
                attempts_c = cur.fetchone()[0]

        page_c_id = page_c_row[0]
        self.assertEqual(page_c_row[1], "appeal_unanswered")
        self.assertEqual(page_c_row[3], OP3_HANDLE)  # ops-lead!
        self.assertEqual(page_c_row[4], "seam")
        self.assertIsNone(page_c_row[5])             # acked_at is NULL
        self.assertEqual(page_c_row[7], "manual_required")
        self.assertEqual(page_c_row[8], "none_configured")
        self.assertIsNotNone(page_c_row[9])
        self.assertEqual(attempts_c, 0)

        # Verify Dispatch visibility & acknowledgment boundaries in Chrome 159 + API
        op3.navigate(f"{self.base_url}/console")
        op3.wait_for(
            f"""(() => {{
                const d = document.querySelector('section.dispatch');
                return Boolean(
                    d && d.querySelector({json.dumps(f'[data-page-attempts="{page_c_id}"]')})
                );
            }})()""",
            timeout=15.0,
            label="Op3 Dispatch shows appeal_unanswered page",
        )
        op3_dispatch_dom = op3.eval_js(
            "document.querySelector('section.dispatch').innerText.trim()"
        )
        self.assertIn("appeal_unanswered", op3_dispatch_dom)
        self.assertIn(ch2_c, op3_dispatch_dom)
        self.assertIn(OP3_HANDLE, op3_dispatch_dom)
        self.assertIn(
            "no delivery attempt recorded — a page row alone sends nothing",
            op3_dispatch_dom,
        )
        self.assertIn("Manual path required.", op3_dispatch_dom)

        # Contested Op1 & Op2 cannot acknowledge this appeal page (403)
        ack_op1 = op1.fetch_json(
            f"/api/console/pages/{page_c_id}/acknowledge", method="POST", body={}
        )
        ack_op2 = op2.fetch_json(
            f"/api/console/pages/{page_c_id}/acknowledge", method="POST", body={}
        )
        self.assertEqual(ack_op1["status"], 403)
        self.assertEqual(ack_op2["status"], 403)

        # Op3 (ops-lead) CAN acknowledge the page, AND acknowledging the page:
        #   (a) does NOT answer Challenge 2 (stays open/unheld in Appeals & StaleTasks)
        #   (b) does NOT poison ops-lead as contested (#2232 _is_appeal_page_coord_sql)
        ack_op3 = op3.fetch_json(
            f"/api/console/pages/{page_c_id}/acknowledge", method="POST", body={}
        )
        self.assertEqual(ack_op3["status"], 200)

        appeals_after_ack = op3.fetch_json("/api/console/appeals")["data"]["appeals"]
        c_row_after_ack = next(a for a in appeals_after_ack if a["appeal_id"] == ch2_c)
        self.assertIsNone(c_row_after_ack["held_by"])
        self.assertTrue(c_row_after_ack["this_seat"]["may_take_over"])
        self.assertEqual(c_row_after_ack["this_seat"]["code"], "not_held")

        # ── 4C: Contrast — Fixture D where Challenge 2 opens unheld, escalates,
        #         and the campus roster DOES list ops-lead as backup (+12015550103)
        #         (no new operator_roles granted — ops-lead already pageable!) ──
        card_d, ch2_d = _make_unheld_challenge2("d")
        with self._app_conn() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.appeal_clocks "
                    "SET started_at = now() - interval '245 minutes' "
                    "WHERE tenant_id = %s AND appeal_id = %s",
                    (TENANT_ID, ch2_d),
                )
            self.evidence["constructed_steps"].append(
                f"Backdated spine.appeal_clocks.started_at by 245 minutes for "
                f"Fixture D appeal {ch2_d} to exercise overdue >240m escalation."
            )
            sweep_clk_d = escalation.sweep_appeal_clocks(conn, tenant_id=TENANT_ID)
            self.assertEqual(sweep_clk_d, {"escalated": 1})

        # Update on-call roster (still zero operator_roles changes!) to include ops-lead as backup
        r_roster_2 = op1.fetch_json(
            "/api/console/oncall/roster",
            method="PUT",
            body={
                "primary_ref": OP1_HANDLE,
                "primary_endpoint": "+12015550101",
                "backup_ref": OP3_HANDLE,
                "backup_endpoint": "+12015550103",
            },
        )
        self.assertEqual(r_roster_2["status"], 200)

        receiver_4c = _LocalSmsReceiver()
        with self._app_conn() as conn:
            win_fn, _ = window.assemble_window(conn, tenant_id=TENANT_ID)
            ah_utc = datetime(2026, 12, 30, 7, 0, tzinfo=timezone.utc)
            page_d = paging.sweep_pages(
                conn, tenant_id=TENANT_ID, window_at=win_fn, now=ah_utc
            )
            self.assertEqual(page_d["pages_sent"], 1)

            delivery_4c = page_delivery.beat(
                conn, tenant_id=TENANT_ID, wire=receiver_4c
            )
            self.assertEqual(delivery_4c["sent"], 1)
            self.assertEqual(delivery_4c["accepted"], 1)
            self.assertEqual(len(receiver_4c.sent), 1)
            self.assertEqual(receiver_4c.sent[0]["endpoint"], "+12015550103")

            with conn.cursor() as cur:
                cur.execute(
                    "SELECT p.page_id::text, p.contact_ref, p.acked_at, p.acked_by, "
                    "a.slot, a.try_no, a.state, a.wire "
                    "FROM spine.pages p JOIN spine.page_delivery_attempts a "
                    "ON a.tenant_id = p.tenant_id AND a.page_id = p.page_id "
                    "WHERE p.tenant_id = %s AND p.subject_id = %s",
                    (TENANT_ID, ch2_d),
                )
                page_d_row = cur.fetchone()

        self.assertEqual(page_d_row[1], OP3_HANDLE)
        self.assertIsNone(page_d_row[2])  # accepted by fake wire != human ack!
        self.assertIsNone(page_d_row[3])
        self.assertEqual(page_d_row[4], "backup")
        self.assertEqual(page_d_row[5], 1)
        self.assertEqual(page_d_row[6], "accepted")
        self.assertEqual(page_d_row[7], "fake")

        self.evidence["paging_visibility_vs_page_vs_ack"] = {
            "fixture_c_two_campus_wide_on_roster": {
                "card_id": card_c,
                "challenge2_id": ch2_c,
                "default_window_reason": default_win_reason,
                "unconfigured_sweep_pages": page_unconf,
                "sweep_appeal_clocks": sweep_clk_c,
                "stale_tasks_api_row": stale_rows_c[0],
                "stale_tasks_dom": op3_panels_stale["stale_tasks"],
                "business_hours_sweep_pages": page_bh,
                "after_hours_sweep_pages": page_ah,
                "page_row": {
                    "page_id": page_c_id,
                    "subject_kind": page_c_row[1],
                    "contact_ref": page_c_row[3],
                    "channel": page_c_row[4],
                    "acked_at": page_c_row[5],
                    "delivery_phase": page_c_row[7],
                    "sealed_cascade": page_c_row[8],
                    "attempts_count": attempts_c,
                },
                "page_delivery_beat": delivery_4b,
                "local_sms_receiver_sent": receiver_4b.sent,
                "dispatch_dom": op3_dispatch_dom,
                "ack_refusal_op1": ack_op1,
                "ack_refusal_op2": ack_op2,
                "ack_op3": ack_op3,
                "op3_still_eligible_after_page_ack": c_row_after_ack["this_seat"],
            },
            "fixture_d_ops_lead_as_roster_backup": {
                "card_id": card_d,
                "challenge2_id": ch2_d,
                "after_hours_sweep_pages": page_d,
                "page_delivery_beat": delivery_4c,
                "local_sms_receiver_sent": receiver_4c.sent,
                "page_and_attempt_row": {
                    "page_id": page_d_row[0],
                    "contact_ref": page_d_row[1],
                    "acked_at": page_d_row[2],
                    "slot": page_d_row[4],
                    "try_no": page_d_row[5],
                    "attempt_state": page_d_row[6],
                    "wire": page_d_row[7],
                },
            },
        }

    # ── TEST 5: Zero AI runs, zero new role authority, zero real PII ──────────
    def test_05_zero_ai_runs_no_new_authority_and_fictional_pii_clean(self) -> None:
        with self._app_conn() as conn, conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.ai_runs")
            ai_count = cur.fetchone()[0]
            cur.execute(
                "SELECT count(*) FROM spine.operator_roles WHERE tenant_id = %s",
                (TENANT_ID,),
            )
            role_count = cur.fetchone()[0]
        self.assertEqual(ai_count, 0)
        self.assertEqual(role_count, 8)
        self.assertEqual(
            pii.non_fictional_pii(Path(__file__).read_text(encoding="utf-8")), []
        )
        self.evidence["final_invariants"] = {
            "ai_runs_count": ai_count,
            "operator_roles_count_unchanged": role_count,
            "witness_file_non_fictional_pii": [],
        }


if __name__ == "__main__":
    unittest.main()
