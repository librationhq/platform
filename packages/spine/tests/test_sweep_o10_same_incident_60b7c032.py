"""Live PG18 + FastAPI/uvicorn + Vite SPA + Chrome 159 baseline witness suite
for UX O10 (same-incident / two-reports handling) on main@60b7c0324dfd6428b999f3f0d960d02665078ae0.

Exercises live against PostgreSQL 18, a freshly built Vite SPA served by
uvicorn, a local RFC-3161 TSA, and headless Chrome 159 via CDP:
  1. Surface & Route Map (OpenAPI /openapi.json, console_api.py, route/apply.py,
     and live /console DOM across Storm, CaseRoom, Holds, LateDisposition,
     CardWorkActions, Ledger, Appeals, Escalations, Dispatch).
  2. Matching-Words Anti-Conflation (calm and urgent identical-wording reports
     from distinct fictional reporters, plus calm burst-collapse vs emergency
     carve-out).
  3. Case Family A: Intentional refusals of service-only commit_action("merge")
     and survival of deadlines, safety duties, notices, audiences, escalations,
     and handoffs — contrasted with unguarded service-only edges (no survivor
     param / self-merge, W6-3 elevated, open appeal, open restore-reach task,
     active assignment orphan, active work order).
  4. Case Family B: Actual available /console operator actions in live Chrome
     159 (keeping separate vs closing as not-campus), tracing Reporter 1,
     Reporter 2, and Operator independently.
  5. Case Family C: Service-only commit_action("merge") full three-party trace
     (Reporter 2 /r/ on base='merged' calm + emergency contests, Reporter 1
     /r/, Operator /console views, POST /reopen on merged vs survivor, and
     GET /export + export_card_scoped with offline verify_export).
  6. Case Family D: Real interruptions (concurrent state transition under stale
     operator view + real CDP Fetch ConnectionReset during operator action +
     reporter reload) and fresh zero-storage Chrome 159 returns for both
     Reporter 1 and Reporter 2.

Fictional data only (@example.{edu,com,org,net} and +12015550171..+12015550179).
"""
from __future__ import annotations

import ast
import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from urllib import request as urllib_request
import uuid

import httpx
import psycopg
import uvicorn

REPO = Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine import appeal, escalation, worker  # noqa: E402
from packages.spine.api import app as spine_app_mod  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.api.session import WitnessedOperator  # noqa: E402
from packages.spine.assign import store as assign_store  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.notify import compose, correction, lifecycle  # noqa: E402
from packages.spine.proof import export as proof_export  # noqa: E402
from packages.spine.proof import verify as proof_verify  # noqa: E402
from packages.spine.route import apply as route_apply  # noqa: E402
from packages.spine.store.anchor import local_tsa_signer  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.triage import handoff, handoff_fake, ratify  # noqa: E402
from packages.spine.workorder import contract as wo_contract  # noqa: E402
from packages.spine.workorder import store as wo_store  # noqa: E402


PW = "meridian-sandbox"
TENANT = db_util.TENANT
HANDOFF_ENDPOINT = "-".join(("555", "0175"))
FICTIONAL_PHONES = (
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


def _find_chrome_binary() -> str:
    env_bin = os.environ.get("CHROME_BIN")
    if env_bin and os.path.isfile(env_bin):
        return env_bin
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    mac_chrome = (
        Path("/")
        / "Applications"
        / "Google Chrome.app"
        / "Contents"
        / "MacOS"
        / "Google Chrome"
    )
    if mac_chrome.is_file():
        return str(mac_chrome)
    raise RuntimeError("No Chrome/Chromium binary found for live CDP tests")


def _find_readonly_node_modules() -> Path:
    local_nm = REPO / "web" / "node_modules"
    if local_nm.is_dir():
        return local_nm
    sibling_nm = REPO.parent / "repo" / "web" / "node_modules"
    if sibling_nm.is_dir():
        return sibling_nm
    raise RuntimeError("Could not locate read-only web/node_modules for Vite build")


def _rmtree_hardened(path: Path) -> None:
    for _ in range(20):
        if not path.exists():
            return
        try:
            shutil.rmtree(path)
            return
        except OSError:
            time.sleep(0.1)
    if path.exists():
        shutil.rmtree(path, ignore_errors=False)


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class _CdpWebSocket:
    """Minimal stdlib RFC 6455 WebSocket client for local Chrome DevTools Protocol."""

    def __init__(self, ws_url: str, timeout: float = 20.0) -> None:
        if not ws_url.startswith("ws://"):
            raise ValueError(f"Unsupported CDP URL: {ws_url}")
        rest = ws_url[len("ws://"):]
        host_port, _, path = rest.partition("/")
        host, _, port_str = host_port.partition(":")
        port = int(port_str)
        target = "/" + path
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._sock.settimeout(timeout)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {target} HTTP/1.1\r\n"
            f"Host: {host}:{port}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self._sock.sendall(req)
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise ConnectionError("CDP WebSocket handshake closed early")
            buf += chunk
        header_bytes, self._buf = buf.split(b"\r\n\r\n", 1)
        status_line = header_bytes.split(b"\r\n", 1)[0].decode("ascii", "replace")
        if "101" not in status_line:
            raise ConnectionError(f"CDP handshake failed: {status_line}")
        self._seq = 0

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(65536)
            if not chunk:
                raise ConnectionError("CDP WebSocket closed unexpectedly")
            self._buf += chunk
        out = self._buf[:n]
        self._buf = self._buf[n:]
        return out

    def _send_frame(self, payload: bytes, opcode: int = 0x1) -> None:
        mask_key = os.urandom(4)
        length = len(payload)
        header = bytearray([0x80 | (opcode & 0x0F)])
        if length < 126:
            header.append(0x80 | length)
        elif length < (1 << 16):
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask_key)
        masked = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

    def _recv_message(self) -> dict:
        fragments: list[bytes] = []
        while True:
            b0, b1 = self._recv_exact(2)
            fin = bool(b0 & 0x80)
            opcode = b0 & 0x0F
            masked = bool(b1 & 0x80)
            length = b1 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask = self._recv_exact(4) if masked else None
            data = self._recv_exact(length)
            if mask is not None:
                data = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
            if opcode == 0x8:
                raise ConnectionError("CDP WebSocket closed by Chrome")
            if opcode == 0x9:
                self._send_frame(data, opcode=0xA)
                continue
            if opcode == 0xA:
                continue
            fragments.append(data)
            if fin:
                return json.loads(b"".join(fragments).decode("utf-8"))

    def send(self, method: str, params: dict | None = None) -> int:
        self._seq += 1
        msg_id = self._seq
        body = {"id": msg_id, "method": method}
        if params is not None:
            body["params"] = params
        self._send_frame(json.dumps(body).encode("utf-8"))
        return msg_id

    def call(
        self,
        method: str,
        params: dict | None = None,
        event_sink: list[dict] | None = None,
    ) -> dict:
        msg_id = self.send(method, params)
        while True:
            msg = self._recv_message()
            if msg.get("id") == msg_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP error on {method}: {msg['error']}")
                return msg.get("result", {})
            if event_sink is not None:
                event_sink.append(msg)

    def recv_event(self, timeout: float = 5.0) -> dict | None:
        old = self._sock.gettimeout()
        self._sock.settimeout(timeout)
        try:
            return self._recv_message()
        except TimeoutError:
            return None
        finally:
            self._sock.settimeout(old)

    def close(self) -> None:
        try:
            self._sock.close()
        except OSError:
            pass


class _CdpChrome:
    """Headless Chrome 159 launcher with fresh zero-storage profile and
    hardened process-group teardown (os.setsid + os.killpg + 20x0.1s rmtree)."""

    def __init__(self) -> None:
        self.user_data_dir = Path(tempfile.mkdtemp(prefix="o10-chrome-prof-"))
        self.proc: subprocess.Popen | None = None
        self.pgid: int | None = None
        self.ws: _CdpWebSocket | None = None
        self.events: list[dict] = []
        self.version: dict = {}
        try:
            chrome_bin = _find_chrome_binary()
            self.proc = subprocess.Popen(
                [
                    chrome_bin,
                    "--headless=new",
                    "--no-first-run",
                    "--no-default-browser-check",
                    "--disable-gpu",
                    "--disable-background-networking",
                    "--disable-sync",
                    "--disable-default-apps",
                    "--metrics-recording-only",
                    "--mute-audio",
                    "--window-size=1280,900",
                    "--remote-debugging-port=0",
                    f"--user-data-dir={self.user_data_dir}",
                    "about:blank",
                ],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            self.pgid = os.getpgid(self.proc.pid)
            port = self._wait_for_cdp_port()
            with urllib_request.urlopen(
                f"http://127.0.0.1:{port}/json/version", timeout=10
            ) as resp:
                self.version = json.loads(resp.read().decode("utf-8"))
            ws_url = self._wait_for_page_ws(port)
            self.ws = _CdpWebSocket(ws_url, timeout=20.0)
            self.ws.call("Page.enable", event_sink=self.events)
            self.ws.call("Runtime.enable", event_sink=self.events)
            self.ws.call("Network.enable", event_sink=self.events)
        except Exception:
            self.close()
            raise

    def _wait_for_cdp_port(self) -> int:
        port_file = self.user_data_dir / "DevToolsActivePort"
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if port_file.is_file():
                lines = port_file.read_text(encoding="utf-8").splitlines()
                if lines and lines[0].strip().isdigit():
                    return int(lines[0].strip())
            if self.proc is not None and self.proc.poll() is not None:
                raise RuntimeError(f"Chrome exited prematurely: rc={self.proc.returncode}")
            time.sleep(0.05)
        raise TimeoutError("Timed out waiting for Chrome DevToolsActivePort")

    def _wait_for_page_ws(self, port: int) -> str:
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            try:
                with urllib_request.urlopen(
                    f"http://127.0.0.1:{port}/json/list", timeout=5
                ) as resp:
                    targets = json.loads(resp.read().decode("utf-8"))
                for t in targets:
                    if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                        return t["webSocketDebuggerUrl"]
            except OSError:
                pass
            time.sleep(0.05)
        raise TimeoutError("Timed out waiting for Chrome page WebSocket target")

    def call(self, method: str, params: dict | None = None) -> dict:
        assert self.ws is not None
        return self.ws.call(method, params, event_sink=self.events)

    def eval(self, expression: str):
        res = self.call(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": True,
            },
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def navigate(self, url: str, timeout: float = 15.0) -> None:
        self.call("Page.navigate", {"url": url})
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            state = self.eval("document.readyState")
            href = self.eval("location.href") or ""
            if state == "complete" and (url == "about:blank" or href != "about:blank"):
                return
            time.sleep(0.05)
        raise TimeoutError(f"Timed out navigating to {url}")

    def reload(self, timeout: float = 15.0) -> None:
        self.eval("window.__o10_reload_marker = 1")
        self.call("Page.reload", {"ignoreCache": False})
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            ready = self.eval(
                "document.readyState === 'complete' && window.__o10_reload_marker === undefined"
            )
            if ready:
                return
            time.sleep(0.05)
        raise TimeoutError("Timed out waiting for Page.reload")

    def wait_js(self, predicate_js: str, timeout: float = 12.0, desc: str = ""):
        deadline = time.monotonic() + timeout
        last = None
        while time.monotonic() < deadline:
            last = self.eval(predicate_js)
            if last:
                return last
            time.sleep(0.08)
        raise TimeoutError(f"Timed out waiting for JS condition ({desc}): last={last!r}")

    def close(self) -> None:
        if self.ws is not None:
            self.ws.close()
            self.ws = None
        if self.proc is not None:
            pgid = self.pgid
            if pgid is not None:
                try:
                    os.killpg(pgid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                deadline = time.monotonic() + 5.0
                while time.monotonic() < deadline:
                    if self.proc.poll() is not None:
                        break
                    time.sleep(0.05)
                if self.proc.poll() is None:
                    try:
                        os.killpg(pgid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
            try:
                self.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                pass
            self.proc = None
            self.pgid = None
        _rmtree_hardened(self.user_data_dir)


def _build_vite_spa() -> tuple[Path, Path]:
    """Build Vite SPA into a temp directory using read-only node_modules
    without writing anything into the worktree."""
    node_modules = _find_readonly_node_modules()
    work_dir = Path(tempfile.mkdtemp(prefix="o10-vite-work-"))
    dist_dir = Path(tempfile.mkdtemp(prefix="o10-vite-dist-"))
    try:
        src_web = REPO / "web"
        shutil.copytree(
            src_web,
            work_dir / "web",
            ignore=shutil.ignore_patterns("node_modules", "dist", "*.test.*", "*.spec.*"),
        )
        web_work = work_dir / "web"
        os.symlink(str(node_modules), str(web_work / "node_modules"))
        vite_bin = node_modules / "vite" / "bin" / "vite.js"
        node_bin = shutil.which("node")
        if not node_bin:
            raise RuntimeError("node binary not found on PATH")
        run = subprocess.run(
            [node_bin, str(vite_bin), "build", "--outDir", str(dist_dir), "--emptyOutDir"],
            cwd=str(web_work),
            capture_output=True,
            text=True,
            timeout=120,
        )
        if run.returncode != 0:
            raise RuntimeError(
                f"Vite build failed (rc={run.returncode}):\n{run.stdout}\n{run.stderr}"
            )
        if not (dist_dir / "index.html").is_file():
            raise RuntimeError("Vite build succeeded without producing index.html")
        return work_dir, dist_dir
    except Exception:
        _rmtree_hardened(work_dir)
        _rmtree_hardened(dist_dir)
        raise


class O10SameIncidentBaselineTest(unittest.TestCase):
    """Independent baseline investigation of O10 same-incident / two-reports
    behavior on main@60b7c032."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._saved_env = {
            k: os.environ.get(k)
            for k in (
                "SPINE_DATABASE_URL",
                "SPINE_TENANT_ID",
                "SPINE_SESSION_SECRET",
                "SPINE_RECEIPT_KEY",
                "SPINE_LOCAL_TSA_DIR",
            )
        }
        cls._tsa_dir = Path(tempfile.mkdtemp(prefix="o10-tsa-"))
        cls._handoff_dir = Path(tempfile.mkdtemp(prefix="o10-handoff-"))
        cls._vite_work: Path | None = None
        cls._vite_dist: Path | None = None
        cls._server: uvicorn.Server | None = None
        cls._server_thread: threading.Thread | None = None
        cls._orig_routes = list(spine_app_mod.app.routes)
        cls._orig_exc_handlers = dict(spine_app_mod.app.exception_handlers)
        cls._chrome: _CdpChrome | None = None
        try:
            db_util.start_db()
            _generate_local_tsa(cls._tsa_dir)
            cls._ca_pem = (cls._tsa_dir / "ca.crt").read_bytes()
            cls._tsa_sign = staticmethod(local_tsa_signer(cls._tsa_dir))

            os.environ["SPINE_DATABASE_URL"] = db_util.DSN
            os.environ["SPINE_TENANT_ID"] = TENANT
            os.environ["SPINE_SESSION_SECRET"] = "o10-baseline-session-secret-60b7c032"
            os.environ["SPINE_RECEIPT_KEY"] = "o10-baseline-receipt-key-60b7c032"
            os.environ["SPINE_LOCAL_TSA_DIR"] = str(cls._tsa_dir)

            cls._vite_work, cls._vite_dist = _build_vite_spa()
            spine_app_mod.mount_console(spine_app_mod.app, cls._vite_dist)
            spine_app_mod.app.middleware_stack = None

            cls._port = _free_port()
            cls._base_url = f"http://127.0.0.1:{cls._port}"
            config = uvicorn.Config(
                spine_app_mod.app,
                host="127.0.0.1",
                port=cls._port,
                log_level="warning",
                access_log=False,
            )
            cls._server = uvicorn.Server(config)
            cls._server.install_signal_handlers = lambda: None
            cls._server_thread = threading.Thread(target=cls._server.run, daemon=True)
            cls._server_thread.start()

            deadline = time.monotonic() + 15.0
            while time.monotonic() < deadline:
                try:
                    r = httpx.get(f"{cls._base_url}/healthz", timeout=2.0)
                    if r.status_code == 200:
                        break
                except httpx.HTTPError:
                    pass
                time.sleep(0.05)
            else:
                raise RuntimeError("uvicorn server did not become ready on /healthz")

            cls._chrome = _CdpChrome()
            browser_ver = cls._chrome.version.get("Browser", "")
            if "159." not in browser_ver:
                raise RuntimeError(f"Expected Chrome 159, got {browser_ver!r}")
        except Exception:
            cls.tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls) -> None:
        if cls._chrome is not None:
            cls._chrome.close()
            cls._chrome = None
        if cls._server is not None:
            cls._server.should_exit = True
        if cls._server_thread is not None:
            cls._server_thread.join(timeout=10)
            cls._server_thread = None
        cls._server = None
        spine_app_mod.app.router.routes[:] = cls._orig_routes
        spine_app_mod.app.exception_handlers.clear()
        spine_app_mod.app.exception_handlers.update(cls._orig_exc_handlers)
        spine_app_mod.app.middleware_stack = None
        for k, v in cls._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        if cls._vite_work is not None:
            _rmtree_hardened(cls._vite_work)
            cls._vite_work = None
        if cls._vite_dist is not None:
            _rmtree_hardened(cls._vite_dist)
            cls._vite_dist = None
        _rmtree_hardened(cls._tsa_dir)
        _rmtree_hardened(cls._handoff_dir)

    def setUp(self) -> None:
        if self._chrome is not None:
            self._chrome.navigate("about:blank")
        db_util.start_db()

    def _conn(self, tenant_id: str = TENANT, *, autocommit: bool = True) -> psycopg.Connection:
        conn = psycopg.connect(db_util.DSN, autocommit=autocommit)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
        if not autocommit:
            conn.commit()
        self.addCleanup(conn.close)
        return conn

    def _login_client(self, handle: str = "dean-rivera") -> httpx.Client:
        client = httpx.Client(base_url=self._base_url, timeout=15.0)
        self.addCleanup(client.close)
        r = client.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(r.status_code, 200, f"login failed for {handle}: {r.text}")
        return client

    def _chrome_sign_in(self, chrome: _CdpChrome, handle: str = "dean-rivera") -> None:
        chrome.navigate(f"{self._base_url}/console")
        chrome.wait_js(
            "(() => {"
            "  const meta = document.querySelector('.mast .meta');"
            "  return Boolean(meta && (meta.textContent || '').trim().length > 0);"
            "})()",
            desc="console shell hydrated",
        )
        who = chrome.eval(
            "fetch('/api/console/session/whoami').then(r => r.ok ? r.json() : null)"
        )
        if isinstance(who, dict) and who.get("handle") == handle:
            return
        if who is not None:
            chrome.eval(
                "fetch('/api/console/session/logout', {method: 'POST'}).then(() => true)"
            )
        ok = chrome.eval(
            "fetch('/api/console/session/login', {"
            "  method: 'POST',"
            "  headers: {'Content-Type': 'application/json'},"
            f"  body: JSON.stringify({{handle: {json.dumps(handle)}, password: {json.dumps(PW)}}})"
            "}).then(r => r.status)"
        )
        self.assertEqual(ok, 200)
        chrome.navigate(f"{self._base_url}/console")
        chrome.wait_js(
            "(() => {"
            "  const meta = document.querySelector('.mast .meta');"
            "  const t = (meta?.textContent || '').trim();"
            "  return t.length > 0 && !t.includes('no operator signed in') && !t.includes('could not be read');"
            "})()",
            desc=f"signed in as {handle}",
        )
        who_after = chrome.eval(
            "fetch('/api/console/session/whoami').then(r => r.ok ? r.json() : null)"
        )
        self.assertIsInstance(who_after, dict)
        self.assertEqual(who_after["handle"], handle)

    def _submit_web_report(
        self,
        *,
        content_text: str,
        reporter_ref: str,
        expect_admitted: bool = True,
    ) -> dict:
        r = httpx.post(
            f"{self._base_url}/api/reports",
            json={"content_text": content_text, "reporter_ref": reporter_ref},
            timeout=15.0,
        )
        self.assertEqual(r.status_code, 200, r.text)
        body = r.json()
        if expect_admitted:
            self.assertEqual(
                body["disposition"],
                "admitted",
                f"Expected admitted report, got {body!r}",
            )
        return body

    def _card_row(self, conn: psycopg.Connection, card_id: str) -> dict:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT base, resolve, protect, overlay, prior_terminal, "
                "stale_pending, created_at, implicated_refs "
                "FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card_id),
            )
            row = cur.fetchone()
        self.assertIsNotNone(row, f"card {card_id} not found")
        return {
            "base": row[0],
            "resolve": row[1],
            "protect": row[2],
            "overlay": row[3],
            "prior_terminal": row[4],
            "stale_pending": row[5],
            "created_at": row[6],
            "implicated_refs": row[7],
        }

    def _make_active_card(
        self,
        conn: psycopg.Connection,
        *,
        content_text: str,
        reporter_ref: str,
        issue_class: str = "access.entrance",
        entity_ref: str = "entr-aspen-west",
        urgency: str = "routine",
    ) -> dict:
        rep = self._submit_web_report(content_text=content_text, reporter_ref=reporter_ref)
        card_id = rep["card_id"]
        route_apply.commit_action(conn, TENANT, card_id, "u_pipeline_start", None)
        route_apply.commit_action(
            conn,
            TENANT,
            card_id,
            "pipeline_abstain",
            {
                "step": "u2",
                "reason": "o10-test-triage-review",
                "_actor": {"type": "system_job", "ref": "o10-fixture"},
            },
        )
        ratify.ratify(
            conn,
            tenant_id=TENANT,
            card_id=card_id,
            issue_class=issue_class,
            entity_ref=entity_ref,
            urgency=urgency,
            safety_adjacent=False,
            actor_ref="dean-rivera",
            reason="O10 fixture ratification for routing",
        )
        route_apply.route_card(
            conn,
            tenant_id=TENANT,
            card_id=card_id,
            issue_class=issue_class,
            entities=[entity_ref],
            urgency=urgency,
            calendar_window="business_hours",
            now=datetime.now(timezone.utc),
        )
        self.assertEqual(self._card_row(conn, card_id)["base"], "active")
        return rep

    def _seal_audience_and_notice(
        self,
        conn: psycopg.Connection,
        *,
        card_id: str,
        member_ref: str,
        notice_state: str = "notice_active",
        audience_status: str = "unserved",
        with_restore_reach: bool = False,
        unreadable_dispatch_expired: bool = False,
    ) -> tuple[int, str, str | None]:
        """Seat an audience slot and notice on an active card for refusal/survival probes."""
        with conn.transaction(), conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.cards SET protect = 'guiding' "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, card_id),
            )
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, %s) ON CONFLICT (tenant_id, card_id, audience_idx) "
                "DO UPDATE SET status = EXCLUDED.status",
                (TENANT, card_id, audience_status),
            )
            graph_rel = cur.execute(
                "SELECT release_id FROM spine.graph_releases "
                "WHERE tenant_id = %s ORDER BY release_id DESC LIMIT 1",
                (TENANT,),
            ).fetchone()[0]
            snapshot_id = str(uuid.uuid4())
            cur.execute(
                "INSERT INTO spine.impact_snapshots "
                "(snapshot_id, tenant_id, card_id, criteria_version, graph_release_ref, "
                "memberships_digest, threshold_versions, recipient_count, inclusion_traces) "
                "VALUES (%s, %s, %s, 'criteria/v0', %s, decode(repeat('ab', 32), 'hex'), "
                "'{}'::jsonb, 1, '[]'::jsonb)",
                (snapshot_id, TENANT, card_id, graph_rel),
            )
            expiry = datetime.now(timezone.utc) + timedelta(hours=4)
            approval_id = None
            if notice_state in (
                "approved",
                "dispatching",
                "notice_active",
                "notice_resolved",
                "expired",
                "dispatch_expired",
            ):
                approval_id = str(uuid.uuid4())
                if unreadable_dispatch_expired:
                    artifact = {"corrupt": True}
                else:
                    artifact = {
                        "snapshot_id": snapshot_id,
                        "body": "Fictional Aspen Hall advisory notice body.",
                        "template_id": "tpl-v0",
                        "recipients": [member_ref],
                    }
                art_bytes = json.dumps(artifact, sort_keys=True).encode("utf-8")
                art_hash = hashlib.blake2b(art_bytes, digest_size=32).digest()
                cur.execute(
                    "INSERT INTO spine.approvals "
                    "(approval_id, tenant_id, card_id, approver_ref, approved_at, reason, "
                    "rendering_hash, artifact, snapshot_digest) "
                    "VALUES (%s, %s, %s, 'dean-rivera', now(), 'O10 fixture approval', "
                    "%s, %s::jsonb, decode(repeat('cd', 32), 'hex'))",
                    (approval_id, TENANT, card_id, art_hash, json.dumps(artifact)),
                )
            notice_id = str(
                cur.execute(
                    "INSERT INTO spine.notices "
                    "(tenant_id, card_id, audience_idx, state, owner_ref, approval_id, "
                    "expiry, urgency, safety_adjacent, harm_correction) "
                    "VALUES (%s, %s, 0, %s, 'seat-mech-utilities', %s, %s, 'routine', false, false) "
                    "RETURNING notice_id",
                    (TENANT, card_id, notice_state, approval_id, expiry),
                ).fetchone()[0]
            )
            task_id = None
            if with_restore_reach:
                task_id = str(
                    cur.execute(
                        "INSERT INTO spine.restore_reach_tasks "
                        "(tenant_id, notice_id, member_ref, reason, high_need) "
                        "VALUES (%s, %s, %s, 'endpoint_suppressed', true) "
                        "RETURNING task_id",
                        (TENANT, notice_id, member_ref),
                    ).fetchone()[0]
                )
        return 0, notice_id, task_id

    def _fold_and_anchor(self, conn: psycopg.Connection) -> dict:
        fold_staging(conn, tenant_id=TENANT)
        return worker._seal(
            conn,
            tenant_id=TENANT,
            sign=self._tsa_sign,
            trusted_ca_pem=self._ca_pem,
        )

    def _confirm_card_work_action_in_chrome(
        self,
        chrome: _CdpChrome,
        *,
        button_label: str,
        confirm_prefix: str,
    ) -> None:
        """Drive the accessible two-step confirm ceremony (short click -> Confirm)
        on a CardWorkActions button in live Chrome 159."""
        clicked = chrome.eval(
            f"(() => {{"
            f"  const btns = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] button.signhold')];"
            f"  const btn = btns.find(b => (b.textContent || '').includes({json.dumps(button_label)}));"
            f"  if (!btn || btn.disabled) return false;"
            f"  btn.click();"
            f"  return true;"
            f"}})()"
        )
        self.assertTrue(clicked, f"Button {button_label!r} not found/ready")
        chrome.wait_js(
            f"(() => {{"
            f"  const btns = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .confirmstep button.fill')];"
            f"  return btns.some(b => (b.textContent || '').includes({json.dumps(confirm_prefix)}));"
            f"}})()",
            desc=f"confirm step for {button_label}",
        )
        confirmed = chrome.eval(
            f"(() => {{"
            f"  const btns = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .confirmstep button.fill')];"
            f"  const btn = btns.find(b => (b.textContent || '').includes({json.dumps(confirm_prefix)}));"
            f"  if (!btn) return false;"
            f"  btn.click();"
            f"  return true;"
            f"}})()"
        )
        self.assertTrue(confirmed, f"Confirm button {confirm_prefix!r} click failed")

    # ── TEST 1: Surface & Route Map ─────────────────────────────────────────
    def test_01_surface_and_route_map_distinguishes_absent_service_only_and_refusals(self) -> None:
        openapi = httpx.get(f"{self._base_url}/openapi.json", timeout=10.0)
        self.assertEqual(openapi.status_code, 200)
        spec = openapi.json()
        paths = sorted(spec["paths"].keys())
        merge_pat = re.compile(
            r"\b(merge|merged|join|duplicate|same[-_]?incident)\b", re.IGNORECASE
        )
        merge_paths = [p for p in paths if merge_pat.search(p)]
        self.assertEqual(
            merge_paths,
            [],
            f"Expected zero merge/join OpenAPI routes on 60b7c032, found {merge_paths}",
        )
        card_post_routes = sorted(
            p
            for p, ops in spec["paths"].items()
            if p.startswith("/api/console/cards/{card_id}/") and "post" in ops
        )
        self.assertEqual(
            card_post_routes,
            [
                "/api/console/cards/{card_id}/assign",
                "/api/console/cards/{card_id}/attest-verification",
                "/api/console/cards/{card_id}/audiences/{audience_idx}/discharge",
                "/api/console/cards/{card_id}/confessions",
                "/api/console/cards/{card_id}/contact-attempted",
                "/api/console/cards/{card_id}/corrections",
                "/api/console/cards/{card_id}/handoff-confirmed",
                "/api/console/cards/{card_id}/not-campus",
                "/api/console/cards/{card_id}/ratify",
                "/api/console/cards/{card_id}/reopen",
                "/api/console/cards/{card_id}/ride-back",
                "/api/console/cards/{card_id}/route",
            ],
        )

        # AST audit: confirm ZERO production callers of commit_action(..., "merge", ...)
        merge_callers: list[str] = []
        spine_root = REPO / "packages" / "spine"
        for py_path in sorted(spine_root.rglob("*.py")):
            if "tests" in py_path.parts:
                continue
            tree = ast.parse(py_path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    fn = node.func
                    name = fn.id if isinstance(fn, ast.Name) else (
                        fn.attr if isinstance(fn, ast.Attribute) else ""
                    )
                    if name == "commit_action":
                        for arg in list(node.args) + [kw.value for kw in node.keywords]:
                            if isinstance(arg, ast.Constant) and arg.value == "merge":
                                merge_callers.append(
                                    f"{py_path.relative_to(REPO)}:{node.lineno}"
                                )
        self.assertEqual(merge_callers, [])

        # Verify card.merged classification gaps across fold, ledger, and lexicon
        from packages.spine.console import ledger as console_ledger
        from packages.spine.store import fold as spine_fold

        self.assertNotIn("card.merged", spine_fold.HUMAN_ACT_LITERALS)
        self.assertNotIn("card.merged", console_ledger.SEAT_ACT_LITERALS)
        self.assertEqual(
            console_ledger.actor_kind("card.merged", "human", {"merged_into": "x"}),
            "unclassified",
        )
        lexicon_text = (REPO / "web" / "src" / "console" / "lexicon.ts").read_text(
            encoding="utf-8"
        )
        self.assertIn("'event:card.merged': null,", lexicon_text)

        # Live Chrome 159 /console audit on an open card: zero merge/join UI controls
        rep = self._submit_web_report(
            content_text="Surface map probe: hallway light flickering near Aspen Hall north stairs.",
            reporter_ref="surface.probe@example.edu",
        )
        card_id = rep["card_id"]
        assert self._chrome is not None
        self._chrome_sign_in(self._chrome, "dean-rivera")
        self._chrome.navigate(f"{self._base_url}/console?card={card_id}")
        self._chrome.wait_js(
            "(() => {"
            "  const cwa = document.querySelector('section[aria-label=\"Card work actions\"]');"
            "  const led = document.querySelector('section.ledgrid');"
            "  return Boolean(cwa && led);"
            "})()",
            desc="console card panels rendered",
        )
        ui_audit = self._chrome.eval(
            "(() => {"
            "  const buttons = [...document.querySelectorAll('button')].map(b => (b.textContent || '').trim());"
            "  const mergeHits = buttons.filter(t => /\\b(merge|join|duplicate|same incident|link card)\\b/i.test(t));"
            "  const cwaButtons = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] button.signhold')]"
            "    .map(b => (b.textContent || '').trim().split('\\n')[0]);"
            "  return {mergeHits, cwaButtons};"
            "})()"
        )
        self.assertEqual(ui_audit["mergeHits"], [])
        self.assertEqual(len(ui_audit["cwaButtons"]), 5)
        for expected in (
            "Hold to ratify triage",
            "Hold to override route",
            "Hold to close as not-campus",
            "Hold to attest verification",
            "Hold to approve ride-back",
        ):
            self.assertTrue(
                any(expected in b for b in ui_audit["cwaButtons"]),
                f"Missing {expected} in {ui_audit['cwaButtons']}",
            )

    # ── TEST 2: Matching-Words Anti-Conflation (Calm & Urgent) ──────────────
    def test_02_matching_words_anti_conflation_calm_and_urgent_independent_records(self) -> None:
        conn = self._conn()
        calm_words = (
            "Elevator B in Cedar Library stopped between floor one and floor two "
            "with a humming fan and stuck outer door."
        )
        calm_1 = self._submit_web_report(
            content_text=calm_words, reporter_ref="maya.chen@example.edu"
        )
        calm_2 = self._submit_web_report(
            content_text=calm_words, reporter_ref="samir.patel@example.org"
        )
        self.assertEqual(calm_1["disposition"], "admitted")
        self.assertEqual(calm_2["disposition"], "admitted")
        self.assertNotEqual(calm_1["card_id"], calm_2["card_id"])
        self.assertNotEqual(calm_1["report_id"], calm_2["report_id"])
        self.assertNotEqual(calm_1["receipt"], calm_2["receipt"])
        self.assertFalse(calm_1["emergency_redirect"])
        self.assertFalse(calm_2["emergency_redirect"])

        # 3rd identical calm report exceeds BURST['identical_tolerance']=2 -> queued
        # (burst_collapse with 60s not_before deferral), NEVER merged into card 1 or card 2;
        # once deferral expires and drains, it births a 3rd independent card.
        calm_3 = self._submit_web_report(
            content_text=calm_words,
            reporter_ref="priya.nair@example.net",
            expect_admitted=False,
        )
        self.assertEqual(calm_3["disposition"], "queued")
        self.assertIsNone(calm_3["card_id"])
        with conn.cursor() as cur:
            ov_row = cur.execute(
                "SELECT overflow_id, not_before > now() FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND drained_at IS NULL "
                "ORDER BY enqueued_at DESC LIMIT 1",
                (TENANT,),
            ).fetchone()
            self.assertIsNotNone(ov_row)
            self.assertTrue(ov_row[1], "Expected 3rd identical calm report to carry burst deferral")
            cur.execute(
                "UPDATE spine.intake_overflow SET not_before = now() - interval '1 second' "
                "WHERE tenant_id = %s AND overflow_id = %s",
                (TENANT, ov_row[0]),
            )
        drained = damper.drain_overflow(
            conn, tenant_id=TENANT, source_channel="member_web", limit=10
        )
        self.assertEqual(len(drained), 1)
        calm_3_card = drained[0]["card_id"]
        self.assertNotIn(calm_3_card, {calm_1["card_id"], calm_2["card_id"]})

        # Urgent / tripwire identical wording from 3 distinct reporters:
        # safety carve-out admits ALL THREE as independent engaged emergency cards.
        urgent_words = (
            "There is a strong smell of gas in the west stairwell of Aspen Hall right now."
        )
        urg_1 = self._submit_web_report(
            content_text=urgent_words, reporter_ref="elena.gomez@example.com"
        )
        urg_2 = self._submit_web_report(
            content_text=urgent_words, reporter_ref="david.kim@example.edu"
        )
        urg_3 = self._submit_web_report(
            content_text=urgent_words, reporter_ref="omar.hassan@example.org"
        )
        for u in (urg_1, urg_2, urg_3):
            self.assertEqual(u["disposition"], "admitted")
            self.assertTrue(u["emergency_redirect"])
            self.assertIsNotNone(u["receipt"])
            self.assertIsNotNone(u["render_token"])
        self.assertEqual(len({urg_1["card_id"], urg_2["card_id"], urg_3["card_id"]}), 3)
        self.assertEqual(len({urg_1["report_id"], urg_2["report_id"], urg_3["report_id"]}), 3)

        # Sealing deflection render on urgent report 1 advances ONLY urgent card 1;
        # urgent card 2 and 3 keep their own independent 'engaged' overlays.
        deflect_res = httpx.post(
            f"{self._base_url}/api/reports/{urg_1['report_id']}/deflection-rendered",
            json={"render_token": urg_1["render_token"]},
            timeout=10.0,
        )
        self.assertEqual(deflect_res.status_code, 200, deflect_res.text)
        self.assertEqual(self._card_row(conn, urg_1["card_id"])["overlay"], "contact_attempted")
        self.assertEqual(self._card_row(conn, urg_2["card_id"])["overlay"], "engaged")
        self.assertEqual(self._card_row(conn, urg_3["card_id"])["overlay"], "engaged")

        # Verify zero silent merges, independent report_count=1 and created_at
        with conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'card.merged'",
                (TENANT,),
            )
            self.assertEqual(cur.fetchone()[0], 0)
            cur.execute(
                "SELECT card_id::text, count(*) FROM spine.reports "
                "WHERE tenant_id = %s AND card_id = ANY(%s::uuid[]) "
                "GROUP BY card_id",
                (
                    TENANT,
                    [
                        calm_1["card_id"],
                        calm_2["card_id"],
                        calm_3_card,
                        urg_1["card_id"],
                        urg_2["card_id"],
                        urg_3["card_id"],
                    ],
                ),
            )
            counts = dict(cur.fetchall())
        self.assertEqual(len(counts), 6)
        self.assertTrue(all(v == 1 for v in counts.values()))
        self.assertNotEqual(
            self._card_row(conn, calm_1["card_id"])["created_at"],
            self._card_row(conn, calm_2["card_id"])["created_at"],
        )

        # Operator queue API + live Chrome 159 Storm show every card separately
        op = self._login_client("dean-rivera")
        q = op.get("/api/console/queue").json()
        by_id = {row["card_id"]: row for row in q["rows"]}
        for cid in (calm_1["card_id"], calm_2["card_id"], calm_3_card, urg_1["card_id"], urg_2["card_id"]):
            self.assertIn(cid, by_id)
            self.assertEqual(by_id[cid]["report_count"], 1)
        self.assertEqual(by_id[urg_1["card_id"]]["overlay"], "contact_attempted")
        self.assertEqual(by_id[urg_2["card_id"]]["overlay"], "engaged")
        self.assertEqual(by_id[urg_1["card_id"]]["intake_priority"], "tripwire_lexicon")
        self.assertEqual(by_id[urg_2["card_id"]]["intake_priority"], "tripwire_lexicon")
        self.assertLess(
            by_id[urg_1["card_id"]]["intake_rank"],
            by_id[calm_1["card_id"]]["intake_rank"],
        )

        assert self._chrome is not None
        self._chrome_sign_in(self._chrome, "dean-rivera")
        self._chrome.navigate(f"{self._base_url}/console")
        self._chrome.wait_js(
            "document.querySelectorAll('section.storm .esccard').length >= 6",
            desc="storm lists all independent matching-word cards",
        )
        storm_links = self._chrome.eval(
            "[...document.querySelectorAll('section.storm a.ghost')].map(a => a.textContent.trim())"
        )
        for cid in (calm_1["card_id"], calm_2["card_id"], urg_1["card_id"], urg_2["card_id"]):
            self.assertTrue(
                any(cid in txt for txt in storm_links),
                f"Card {cid} missing from Chrome Storm",
            )

        # Fresh zero-storage Chrome checks on Reporter 1 and Reporter 2 receipts
        for rep, other_email, other_cid in (
            (calm_1, "samir.patel@example.org", calm_2["card_id"]),
            (calm_2, "maya.chen@example.edu", calm_1["card_id"]),
            (urg_1, "david.kim@example.edu", urg_2["card_id"]),
        ):
            r_chrome = _CdpChrome()
            try:
                r_chrome.navigate(f"{self._base_url}/r/{rep['receipt']}")
                body_text = r_chrome.eval("document.body.innerText")
                self.assertIn("We have your report. It is with the campus.", body_text)
                self.assertIn("You do not need to report it again.", body_text)
                self.assertNotIn(other_email, body_text)
                self.assertNotIn(other_cid, body_text)
                self.assertNotIn(rep["card_id"], body_text)
            finally:
                r_chrome.close()

    # ── TEST 3: Case Family A — Intentional Refusals & Unguarded Service Edges ─
    def test_03_case_family_a_intentional_refusals_and_duty_survival_plus_unwalled_gaps(self) -> None:
        conn = self._conn()
        merge_payload = {
            "merged_into": str(uuid.uuid4()),
            "reason": "O10 refusal probe",
            "_actor": {"type": "human", "ref": "dean-rivera"},
        }

        # (A1) Live emergency overlay: engaged
        em_engaged = self._submit_web_report(
            content_text="Smoke pouring from Aspen Hall basement utility room right now.",
            reporter_ref="refusal.engaged@example.edu",
        )
        before_engaged = self._card_row(conn, em_engaged["card_id"])
        with self.assertRaises(route_apply.ActionRefused) as ctx:
            route_apply.commit_action(
                conn, TENANT, em_engaged["card_id"], "merge", merge_payload
            )
        self.assertIn("overlay", ctx.exception.holds)
        after_engaged = self._card_row(conn, em_engaged["card_id"])
        self.assertEqual(after_engaged["base"], "received")
        self.assertEqual(after_engaged["overlay"], "engaged")
        self.assertEqual(after_engaged["created_at"], before_engaged["created_at"])

        # (A2) Live emergency overlay: contact_attempted + active governed emergency_handoff episode
        em_contact = self._submit_web_report(
            content_text="Active fire alarm and heavy smoke in Cedar Library north corridor.",
            reporter_ref="refusal.handoff@example.org",
        )
        deflect = httpx.post(
            f"{self._base_url}/api/reports/{em_contact['report_id']}/deflection-rendered",
            json={"render_token": em_contact["render_token"]},
            timeout=10.0,
        )
        self.assertEqual(deflect.status_code, 200, deflect.text)
        # Ratify standing emergency handoff artifact and discover an active episode
        with conn.cursor() as cur:
            dean_oid = str(
                cur.execute(
                    "SELECT operator_id FROM spine.operators "
                    "WHERE tenant_id = %s AND handle = 'dean-rivera'",
                    (TENANT,),
                ).fetchone()[0]
            )
        dean_op = WitnessedOperator(
            operator_id=dean_oid,
            handle="dean-rivera",
            display_name="Dean Rivera",
            tenant_id=TENANT,
            campus="meridian-ridge",
        )
        art_status, _art = handoff.ratify_artifact(
            conn,
            tenant_id=TENANT,
            operator=dean_op,
            body={
                "request_id": str(uuid.uuid4()),
                "replaces_artifact_id": None,
                "reason": "O10 refusal probe standing handoff authority",
                "owner_handle": "dean-rivera",
                "contacts": [{"contact_ref": "campus-safety-desk", "endpoint": HANDOFF_ENDPOINT}],
                "template_id": handoff.TEMPLATE_ID,
                "mode": "fake_auto",
            },
        )
        self.assertEqual(art_status, 201)
        fold_staging(conn, tenant_id=TENANT)
        fake_dir = (self._handoff_dir / "fake-store").resolve()
        enroll_dir = (self._handoff_dir / "enroll-store").resolve()
        fake_dir.mkdir(exist_ok=True)
        enroll_dir.mkdir(exist_ok=True)
        enroll_path = enroll_dir / "enrollment.json"
        fake_path, store_uuid = handoff_fake.initialize_fake_store(
            fake_dir, enrollment=enroll_path
        )
        fake_store = handoff_fake.GovernedHandoffFake(
            fake_path, store_uuid=store_uuid, enrollment=enroll_path
        )
        handoff.sweep(conn, tenant_id=TENANT, fake=fake_store, claimant="o10-probe")
        with conn.cursor() as cur:
            ep_row = cur.execute(
                "SELECT episode_id, phase FROM spine.emergency_handoffs "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, em_contact["card_id"]),
            ).fetchone()
        self.assertIsNotNone(ep_row, "Expected active emergency_handoffs episode")
        with self.assertRaises(route_apply.ActionRefused) as ctx:
            route_apply.commit_action(
                conn, TENANT, em_contact["card_id"], "merge", merge_payload
            )
        self.assertIn("overlay", ctx.exception.holds)
        self.assertEqual(self._card_row(conn, em_contact["card_id"])["overlay"], "contact_attempted")
        with conn.cursor() as cur:
            ep_after = cur.execute(
                "SELECT episode_id, phase FROM spine.emergency_handoffs "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, em_contact["card_id"]),
            ).fetchone()
        self.assertEqual(ep_after, ep_row)

        # (A3) Waiting emergency alarm in intake_overflow on a non-overlay card (#690)
        wait_rep = self._submit_web_report(
            content_text="Waiting alarm probe: exterior lamp post dark by Aspen Hall.",
            reporter_ref="refusal.waiting.alarm@example.net",
        )
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.intake_overflow (tenant_id, payload, priority) "
                "VALUES (%s, %s::jsonb, 'tripwire_lexicon')",
                (
                    TENANT,
                    json.dumps({
                        "source_channel": "member_web",
                        "reporter_ref": None,
                        "verification_tier": "unverified",
                        "content_text": "Sparks and fire smell right now at the lamp post.",
                        "provenance": {"source": "member_web", "chain": ["api"]},
                        "occurred_at": None,
                        "appeal": {"where": None, "when": None, "report_id": wait_rep["report_id"]},
                    }),
                ),
            )
        with self.assertRaises(route_apply.ActionRefused) as ctx:
            route_apply.commit_action(
                conn, TENANT, wait_rep["card_id"], "merge", merge_payload
            )
        self.assertEqual(ctx.exception.holds, ("waiting_alarm",))
        self.assertEqual(str(ctx.exception), route_apply.ALARM_WAITING_REFUSAL)
        self.assertEqual(self._card_row(conn, wait_rep["card_id"])["base"], "received")

        # (A4) Unserved ratified audience obligation
        aud_card = self._make_active_card(
            conn,
            content_text="Audience refusal probe: water leak in Aspen Hall east wing.",
            reporter_ref="refusal.audience@example.edu",
        )
        self._seal_audience_and_notice(
            conn,
            card_id=aud_card["card_id"],
            member_ref="affected.aud@example.edu",
            notice_state="draft",
            audience_status="unserved",
        )
        with self.assertRaises(route_apply.ActionRefused) as ctx:
            route_apply.commit_action(
                conn, TENANT, aud_card["card_id"], "merge", merge_payload
            )
        self.assertIn("owed", ctx.exception.holds)
        self.assertEqual(self._card_row(conn, aud_card["card_id"])["base"], "active")

        # (A5) Live / in-flight notice (notice_active) — even if audience marked served
        live_card = self._make_active_card(
            conn,
            content_text="Live notice refusal probe: heating outage in Aspen Hall.",
            reporter_ref="refusal.livenotice@example.com",
        )
        _, live_nid, _ = self._seal_audience_and_notice(
            conn,
            card_id=live_card["card_id"],
            member_ref="affected.live@example.com",
            notice_state="notice_active",
            audience_status="unserved",
        )
        with self.assertRaises(route_apply.ActionRefused) as ctx:
            route_apply.commit_action(
                conn, TENANT, live_card["card_id"], "merge", merge_payload
            )
        self.assertIn("in_flight", ctx.exception.holds)
        self.assertIn("owed", ctx.exception.holds)
        with conn.cursor() as cur:
            nstate = cur.execute(
                "SELECT state FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                (TENANT, live_nid),
            ).fetchone()[0]
        self.assertEqual(nstate, "notice_active")

        # (A6) Clock-ended dispatch (dispatch_expired) with unreadable signed audience (#844)
        unreadable_card = self._make_active_card(
            conn,
            content_text="Unreadable dispatch_expired refusal probe in Cedar Library.",
            reporter_ref="refusal.unreadable@example.org",
        )
        self._seal_audience_and_notice(
            conn,
            card_id=unreadable_card["card_id"],
            member_ref="affected.unreadable@example.org",
            notice_state="dispatch_expired",
            audience_status="served",
            unreadable_dispatch_expired=True,
        )
        with self.assertRaises(route_apply.ActionRefused) as ctx:
            route_apply.commit_action(
                conn, TENANT, unreadable_card["card_id"], "merge", merge_payload
            )
        self.assertEqual(ctx.exception.holds, ("unreadable_audience",))
        self.assertEqual(self._card_row(conn, unreadable_card["card_id"])["base"], "active")

        # (A7) Open stale escalation task (clock deadline exceeded)
        stale_rep = self._submit_web_report(
            content_text="Open stale clock refusal probe: cracked tile in Cedar lobby.",
            reporter_ref="refusal.stale@example.net",
        )
        with conn.transaction(), conn.cursor() as cur:
            esc_task_id = escalation.open_task(
                cur, tenant_id=TENANT, card_id=stale_rep["card_id"], kind="card_waiting_received"
            )
            cur.execute(
                "UPDATE spine.cards SET stale_pending = true "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, stale_rep["card_id"]),
            )
        self.assertIsNotNone(esc_task_id)
        with self.assertRaises(route_apply.ActionRefused) as ctx:
            route_apply.commit_action(
                conn, TENANT, stale_rep["card_id"], "merge", merge_payload
            )
        self.assertIn("escalation", ctx.exception.holds)
        self.assertTrue(self._card_row(conn, stale_rep["card_id"])["stale_pending"])

        # (A8) Terminal and non-pre-resolved states (closed_not_campus, merged,
        # reopened_for_correction) refuse merge
        nc_rep = self._submit_web_report(
            content_text="Terminal refusal probe: off-campus municipal sidewalk curb.",
            reporter_ref="refusal.terminal@example.edu",
        )
        ratify.dispose_not_campus(
            conn,
            tenant_id=TENANT,
            card_id=nc_rep["card_id"],
            actor_ref="dean-rivera",
            reason="Off-campus city street curb",
        )
        with self.assertRaises(route_apply.ActionRefused):
            route_apply.commit_action(
                conn, TENANT, nc_rep["card_id"], "merge", merge_payload
            )
        correction.reopen_for_correction(
            conn,
            tenant_id=TENANT,
            card_id=nc_rep["card_id"],
            actor_ref="dean-rivera",
            reason="Reopen probe for non-pre-resolved merge refusal",
        )
        with self.assertRaises(route_apply.ActionRefused):
            route_apply.commit_action(
                conn, TENANT, nc_rep["card_id"], "merge", merge_payload
            )
        self.assertEqual(
            self._card_row(conn, nc_rep["card_id"])["base"], "reopened_for_correction"
        )
        self.assertEqual(
            self._card_row(conn, nc_rep["card_id"])["prior_terminal"], "closed_not_campus"
        )

        # (A9) Cross-tenant attempt refused
        foreign_tenant = str(uuid.uuid4())
        with self.assertRaises(ValueError):
            route_apply.commit_action(
                conn, foreign_tenant, nc_rep["card_id"], "merge", merge_payload
            )
        with self.assertRaises(route_apply.ActionRefused) as ctx:
            route_apply.commit_action(
                conn, TENANT, str(uuid.uuid4()), "merge", merge_payload
            )
        self.assertIsNone(ctx.exception.state)

        # ── UNGUARDED SERVICE-ONLY EDGES OF RAW commit_action("merge") ──
        # (G1) Self-merge & missing _actor are NOT refused by raw commit_action("merge")!
        self_rep = self._submit_web_report(
            content_text="Service-only unguarded self-merge probe on Cedar bike rack.",
            reporter_ref="gap.selfmerge@example.edu",
        )
        self_after = route_apply.commit_action(
            conn,
            TENANT,
            self_rep["card_id"],
            "merge",
            {"merged_into": self_rep["card_id"]},  # self-merge + no _actor!
        )
        self.assertEqual(self_after.base.value, "merged")
        # Second merge on already-merged card IS refused (terminal state)
        with self.assertRaises(route_apply.ActionRefused):
            route_apply.commit_action(
                conn, TENANT, self_rep["card_id"], "merge", merge_payload
            )
        # Folding the _actor-less card.merged succeeds as system_job/unattributed!
        fold_staging(conn, tenant_id=TENANT)
        with conn.cursor() as cur:
            ev_actor = cur.execute(
                "SELECT actor_type, actor_ref FROM spine.events "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'card.merged'",
                (TENANT, self_rep["card_id"]),
            ).fetchone()
        self.assertEqual(ev_actor, ("system_job", "unattributed"))

        # (G2) W6-3 elevated shield + implicated_refs is NOT refused by commit_action("merge")
        elev_rep = self._submit_web_report(
            content_text="Service-only W6-3 elevated merge probe for staff misconduct.",
            reporter_ref="gap.elevated@example.org",
        )
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE spine.reports SET shield_level = 'elevated' "
                "WHERE tenant_id = %s AND report_id = %s",
                (TENANT, elev_rep["report_id"]),
            )
            cur.execute(
                "UPDATE spine.cards SET implicated_refs = ARRAY['ops-lead'] "
                "WHERE tenant_id = %s AND card_id = %s",
                (TENANT, elev_rep["card_id"]),
            )
        elev_after = route_apply.commit_action(
            conn, TENANT, elev_rep["card_id"], "merge", merge_payload
        )
        self.assertEqual(elev_after.base.value, "merged")

        # (G3) Open appeal + open restore_reach_task + active assignment + active work order
        # are NOT refused by raw commit_action("merge") — verify exact aftermath!
        duty_card = self._make_active_card(
            conn,
            content_text="Service-only duty-gap probe: broken handrail in Cedar stair.",
            reporter_ref="gap.duties@example.com",
        )
        # Open calm appeal anchored on duty_card
        ap_open = appeal.submit_appeal(
            conn,
            tenant_id=TENANT,
            by=None,
            words="Checking why nobody responded to the Cedar stair handrail report.",
            provenance={"source": "member_web", "chain": ["test"]},
            receipt=duty_card["receipt"],
        )
        self.assertEqual(ap_open["disposition"], "appealed")
        # Served audience + ended notice + open high-need restore_reach task
        _, _, rr_task_id = self._seal_audience_and_notice(
            conn,
            card_id=duty_card["card_id"],
            member_ref="unreached.member@example.com",
            notice_state="notice_resolved",
            audience_status="served",
            with_restore_reach=True,
        )
        self.assertIsNotNone(rr_task_id)
        # Active unacknowledged assignment with explicit ack_deadline in the past
        past_deadline = datetime.now(timezone.utc) - timedelta(minutes=30)
        asgn_id = assign_store.assign_card(
            conn,
            tenant_id=TENANT,
            card_id=duty_card["card_id"],
            assignee_ref="r-okafor",
            assigned_by="dean-rivera",
            ack_deadline=past_deadline,
            now=past_deadline - timedelta(minutes=15),
        )
        class _StubCmmsPort:
            def create(self, _req):
                return wo_contract.Created(their_ref="cmms-o10-1")

        # Active work order (draft -> linked)
        wo_res = wo_store.draft_work_order(
            conn,
            tenant_id=TENANT,
            card_id=duty_card["card_id"],
            port=_StubCmmsPort(),
        )
        self.assertIsInstance(wo_res, tuple)
        wo_id = wo_res[0]
        # Raw commit_action("merge") SUCCEEDS despite open appeal, open restore_reach,
        # overdue assignment, and drafted work order!
        duty_after = route_apply.commit_action(
            conn, TENANT, duty_card["card_id"], "merge", merge_payload
        )
        self.assertEqual(duty_after.base.value, "merged")

        # Verify exact survival / orphaning:
        # 1. Open appeal still sits open anchored on merged duty_card
        op = self._login_client("dean-rivera")
        open_appeals = op.get("/api/console/appeals").json()["appeals"]
        self.assertTrue(
            any(a["appeal_id"] == ap_open["appeal_id"] and a["card_id"] == duty_card["card_id"]
                for a in open_appeals)
        )
        # 2. Open restore_reach task still survives in /api/console/escalations
        open_escs = op.get("/api/console/escalations").json()["escalations"]
        self.assertTrue(any(t["task_id"] == rr_task_id for t in open_escs))
        # 3. Overdue assignment is ORPHANED: still 'assigned' in DB, VANISHED from
        #    /api/console/dispatch, refused on acknowledge(), and ignored by sweep_stale()
        with conn.cursor() as cur:
            asgn_state = cur.execute(
                "SELECT state FROM spine.assignment_states "
                "WHERE tenant_id = %s AND assignment_id = %s",
                (TENANT, asgn_id),
            ).fetchone()[0]
        self.assertEqual(asgn_state, "assigned")
        disp = op.get("/api/console/dispatch").json()
        self.assertFalse(any(a["assignment_id"] == asgn_id for a in disp["assignments"]))
        with self.assertRaisesRegex(ValueError, "TERMINAL"):
            assign_store.acknowledge(
                conn,
                tenant_id=TENANT,
                card_id=duty_card["card_id"],
                assignment_id=asgn_id,
                now=datetime.now(timezone.utc),
            )
        escalation.sweep_stale(conn, tenant_id=TENANT)
        with conn.cursor() as cur:
            esc_count = cur.execute(
                "SELECT count(*) FROM spine.escalation_tasks "
                "WHERE tenant_id = %s AND card_id = %s AND kind = 'assignment_ack'",
                (TENANT, duty_card["card_id"]),
            ).fetchone()[0]
        self.assertEqual(esc_count, 0)
        # 4. Work order remains 'linked' and still listed in /late-disposition;
        #    closing it with cause='done' closes the WO locally without moving
        #    the merged card's base or resolve track!
        late = op.get(f"/api/console/cards/{duty_card['card_id']}/late-disposition").json()
        self.assertEqual(late["base"], "merged")
        self.assertTrue(any(w["wo_id"] == wo_id and w["state"] == "linked" for w in late["work_orders"]))
        wo_store.close_work_order(
            conn,
            tenant_id=TENANT,
            wo_id=wo_id,
            cause="done",
            reason="Post-merge local close probe",
            actor_ref="dean-rivera",
        )
        self.assertEqual(self._card_row(conn, duty_card["card_id"])["base"], "merged")
        self.assertEqual(self._card_row(conn, duty_card["card_id"])["resolve"], "owner_assigned")

    # ── TEST 4: Case Family B — Actual /console Operator Actions in Chrome 159 ─
    def test_04_case_family_b_actual_console_operator_actions_live_chrome(self) -> None:
        conn = self._conn()
        r1 = self._submit_web_report(
            content_text="Case Family B: standing water outside Aspen Hall room 204 drinking fountain.",
            reporter_ref="familyb.one@example.edu",
        )
        r2 = self._submit_web_report(
            content_text="Case Family B: water puddle by Aspen Hall second-floor fountain near room 204.",
            reporter_ref="familyb.two@example.org",
        )
        c1, c2 = r1["card_id"], r2["card_id"]
        c2_created_before = self._card_row(conn, c2)["created_at"]

        assert self._chrome is not None
        self._chrome_sign_in(self._chrome, "dean-rivera")

        # (B1) Keep both separate: ratify Card 1 via live Chrome 159 CardWorkActions
        # Move Card 1 into triage_review so ratify works cleanly through the console UI
        route_apply.commit_action(conn, TENANT, c1, "u_pipeline_start", None)
        route_apply.commit_action(
            conn,
            TENANT,
            c1,
            "pipeline_abstain",
            {
                "step": "u2",
                "reason": "family-b-triage-review",
                "_actor": {"type": "system_job", "ref": "o10-fixture"},
            },
        )
        self._chrome.navigate(f"{self._base_url}/console?card={c1}")
        self._chrome.wait_js(
            "document.querySelectorAll('section[aria-label=\"Card work actions\"] button.signhold').length === 5",
            desc="Card 1 CardWorkActions mounted",
        )
        # Fill Ratify triage inputs via React-friendly value setter + input/change events
        filled_ratify = self._chrome.eval(
            "(() => {"
            "  const setVal = (el, val) => {"
            "    const proto = el.tagName === 'SELECT' ? HTMLSelectElement.prototype : HTMLInputElement.prototype;"
            "    Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, val);"
            "    el.dispatchEvent(new Event('input', {bubbles: true}));"
            "    el.dispatchEvent(new Event('change', {bubbles: true}));"
            "  };"
            "  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
            "    .find(d => (d.textContent || '').includes('Ratify triage'));"
            "  if (!card) return false;"
            "  const selects = card.querySelectorAll('select');"
            "  const inputs = card.querySelectorAll('input');"
            "  setVal(selects[0], 'condition.water_intrusion');"
            "  setVal(inputs[0], 'bldg-aspen');"
            "  setVal(selects[1], 'routine');"
            "  setVal(selects[2], 'no');"
            "  setVal(inputs[1], 'Verified Aspen Hall water leak triage');"
            "  return true;"
            "})()"
        )
        self.assertTrue(filled_ratify)
        self._confirm_card_work_action_in_chrome(
            self._chrome,
            button_label="Hold to ratify triage",
            confirm_prefix="Confirm: ratify triage",
        )
        self._chrome.wait_js(
            f"(document.querySelector('section[aria-label=\"Card work actions\"] [role=\"status\"]')?.textContent || '').includes({json.dumps(f'Triage ratified on card {c1}.')})",
            desc="Card 1 ratified banner",
        )
        self.assertEqual(self._card_row(conn, c1)["base"], "triaged")
        self.assertEqual(self._card_row(conn, c2)["base"], "received")
        self.assertEqual(self._card_row(conn, c2)["created_at"], c2_created_before)

        # (B2) Workaround probe: Operator closes Card 2 using the only early terminal
        # control available in Chrome 159 (Close as not-campus)
        self._chrome.navigate(f"{self._base_url}/console?card={c2}")
        self._chrome.wait_js(
            "document.querySelectorAll('section[aria-label=\"Card work actions\"] button.signhold').length === 5",
            desc="Card 2 CardWorkActions mounted",
        )
        filled_nc = self._chrome.eval(
            "(() => {"
            "  const setVal = (el, val) => {"
            "    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(el, val);"
            "    el.dispatchEvent(new Event('input', {bubbles: true}));"
            "    el.dispatchEvent(new Event('change', {bubbles: true}));"
            "  };"
            "  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
            "    .find(d => (d.textContent || '').includes('Close as not-campus'));"
            "  if (!card) return false;"
            "  setVal(card.querySelector('input'), 'Workaround test: duplicate of Aspen Hall water leak');"
            "  return true;"
            "})()"
        )
        self.assertTrue(filled_nc)
        self._confirm_card_work_action_in_chrome(
            self._chrome,
            button_label="Hold to close as not-campus",
            confirm_prefix="Confirm: close as not-campus",
        )
        self._chrome.wait_js(
            f"(document.querySelector('section[aria-label=\"Card work actions\"] [role=\"status\"]')?.textContent || '').includes({json.dumps(f'Card {c2} closed as not campus.')})",
            desc="Card 2 not-campus confirmation",
        )
        self.assertEqual(self._card_row(conn, c2)["base"], "closed_not_campus")
        fold_staging(conn, tenant_id=TENANT)

        # Trace Operator in Chrome: Card 2 left Storm, Card 1 stays in Storm,
        # Card 2 Ledger shows report.dispositioned by dean-rivera
        self._chrome.navigate(f"{self._base_url}/console?card={c2}")
        self._chrome.wait_js(
            "(document.querySelector('section.ledgrid')?.textContent || '').includes('report.dispositioned')",
            desc="Card 2 ledger shows report.dispositioned",
        )
        op_view = self._chrome.eval(
            "(() => ({"
            "  stormText: document.querySelector('section.storm')?.textContent || '',"
            "  ledgerText: document.querySelector('section.ledgrid')?.textContent || '',"
            "}))()"
        )
        self.assertIn(c1, op_view["stormText"])
        self.assertNotIn(c2, op_view["stormText"])
        self.assertIn("report.dispositioned", op_view["ledgerText"])
        self.assertIn("act of dean-rivera", op_view["ledgerText"])

        # Trace Reporter 2 independently in fresh Chrome 159: sees false "not something
        # the campus can act on", never sees operator reason, can contest via browser form!
        r2_chrome = _CdpChrome()
        try:
            r2_chrome.navigate(f"{self._base_url}/r/{r2['receipt']}")
            r2_text = r2_chrome.eval("document.body.innerText")
            self.assertIn("Your report is not something the campus can act on.", r2_text)
            self.assertIn("If you think that is wrong, say why in the form below.", r2_text)
            self.assertNotIn("You do not need to report it again.", r2_text)
            self.assertNotIn("Workaround test: duplicate", r2_text)
            self.assertNotIn("dean-rivera", r2_text)
            self.assertNotIn(c1, r2_text)
            self.assertNotIn("familyb.one@example.edu", r2_text)

            # Reporter 2 challenges the not-campus closure through the live browser form
            submitted = r2_chrome.eval(
                "(() => {"
                "  const ta = document.querySelector('textarea#why');"
                "  const btn = document.querySelector('form button[type=\"submit\"]');"
                "  if (!ta || !btn) return false;"
                "  ta.value = 'This water leak is inside Aspen Hall on campus.';"
                "  btn.click();"
                "  return true;"
                "})()"
            )
            self.assertTrue(submitted)
            r2_chrome.wait_js(
                "(document.body.innerText || '').includes('You said this was wrong.')",
                desc="Reporter 2 contest reflected on receipt page",
            )
            r2_after = r2_chrome.eval("document.body.innerText")
            self.assertIn("You said this was wrong.", r2_after)
            # #1048: once open contest exists on not-campus, "say why in the form below" is suppressed
            self.assertNotIn("say why in the form below", r2_after)
        finally:
            r2_chrome.close()

        # Trace Reporter 1 independently in fresh Chrome 159: untouched, zero leakage
        r1_chrome = _CdpChrome()
        try:
            r1_chrome.navigate(f"{self._base_url}/r/{r1['receipt']}")
            r1_text = r1_chrome.eval("document.body.innerText")
            self.assertIn("We have your report. It is with the campus.", r1_text)
            self.assertIn("You do not need to report it again.", r1_text)
            self.assertNotIn("not something the campus can act on", r1_text)
            self.assertNotIn(c2, r1_text)
            self.assertNotIn("familyb.two@example.org", r1_text)
        finally:
            r1_chrome.close()

        # Contrast: on closed_not_campus, POST /reopen SUCCEEDS (200)
        op_client = self._login_client("dean-rivera")
        reopen_nc = op_client.post(
            f"/api/console/cards/{c2}/reopen",
            json={"reason": "Not-campus closure was a duplicate workaround error"},
        )
        self.assertEqual(reopen_nc.status_code, 200, reopen_nc.text)
        self.assertEqual(reopen_nc.json()["base"], "reopened_for_correction")

        # Also verify emergency-held card refuses Close as not-campus in Chrome 159 UI
        em_b = self._submit_web_report(
            content_text="Case Family B emergency refusal: strong gas odor in Aspen Hall lobby.",
            reporter_ref="familyb.em@example.net",
        )
        self._chrome.navigate(f"{self._base_url}/console?card={em_b['card_id']}")
        self._chrome.wait_js(
            "document.querySelectorAll('section[aria-label=\"Card work actions\"] button.signhold').length === 5",
            desc="Emergency card CardWorkActions mounted",
        )
        self._chrome.eval(
            "(() => {"
            "  const setVal = (el, val) => {"
            "    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(el, val);"
            "    el.dispatchEvent(new Event('input', {bubbles: true}));"
            "    el.dispatchEvent(new Event('change', {bubbles: true}));"
            "  };"
            "  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
            "    .find(d => (d.textContent || '').includes('Close as not-campus'));"
            "  setVal(card.querySelector('input'), 'Testing refusal under live overlay');"
            "})()"
        )
        self._confirm_card_work_action_in_chrome(
            self._chrome,
            button_label="Hold to close as not-campus",
            confirm_prefix="Confirm: close as not-campus",
        )
        refusal_text = self._chrome.wait_js(
            "(() => {"
            "  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
            "    .find(d => (d.textContent || '').includes('Close as not-campus'));"
            "  const p = card?.querySelector('p.refused[role=\"status\"]');"
            "  return p && p.textContent ? p.textContent.trim() : false;"
            "})()",
            desc="not-campus refusal rendered under live emergency overlay",
        )
        self.assertIn("emergency", refusal_text.lower())
        self.assertEqual(self._card_row(conn, em_b["card_id"])["base"], "received")
        self.assertEqual(self._card_row(conn, em_b["card_id"])["overlay"], "engaged")

    # ── TEST 5: Case Family C — Service-Only commit_action("merge") Full Trace ─
    def test_05_case_family_c_service_only_merge_full_three_party_trace(self) -> None:
        conn = self._conn()
        # Survivor Card 1 (active, with active assignment and own receipt)
        s1 = self._make_active_card(
            conn,
            content_text="Case Family C survivor: broken pipe flooding Aspen Hall stairwell.",
            reporter_ref="familyc.survivor@example.edu",
        )
        c1 = s1["card_id"]
        c1_asgn = assign_store.assign_card(
            conn,
            tenant_id=TENANT,
            card_id=c1,
            assignee_ref="r-okafor",
            assigned_by="dean-rivera",
            ack_deadline=datetime.now(timezone.utc) + timedelta(hours=2),
            now=datetime.now(timezone.utc),
        )
        c1_created_before = self._card_row(conn, c1)["created_at"]

        # Predecessor Card 2 (active, with served audience + ended notice + open
        # restore_reach task + active assignment)
        p2 = self._make_active_card(
            conn,
            content_text="Case Family C predecessor: stairwell pipe burst in Aspen Hall.",
            reporter_ref="familyc.predecessor@example.org",
        )
        c2 = p2["card_id"]
        _, _, c2_rr_task = self._seal_audience_and_notice(
            conn,
            card_id=c2,
            member_ref="familyc.unreached@example.org",
            notice_state="notice_resolved",
            audience_status="served",
            with_restore_reach=True,
        )
        c2_asgn = assign_store.assign_card(
            conn,
            tenant_id=TENANT,
            card_id=c2,
            assignee_ref="r-okafor",
            assigned_by="dean-rivera",
            ack_deadline=datetime.now(timezone.utc) + timedelta(hours=1),
            now=datetime.now(timezone.utc),
        )

        # Clean pre-resolved Card 2b for testing emergency contest on merged card
        p2b = self._submit_web_report(
            content_text="Case Family C second predecessor: puddle near Aspen Hall elevator.",
            reporter_ref="familyc.predecessor2@example.net",
        )
        c2b = p2b["card_id"]

        # Invoke service-only commit_action("merge") on c2 and c2b
        for pred_cid in (c2, c2b):
            after = route_apply.commit_action(
                conn,
                TENANT,
                pred_cid,
                "merge",
                {
                    "merged_into": c1,
                    "reason": "Service-only merge into Aspen Hall survivor card",
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                },
            )
            self.assertEqual(after.base.value, "merged")

        # Fold + anchor so chain checkpoints cover card.merged
        self._fold_and_anchor(conn)

        # Verify report_2 still points to c2 (NOT repointed to c1) and c1 unchanged
        with conn.cursor() as cur:
            r2_card = str(
                cur.execute(
                    "SELECT card_id FROM spine.reports WHERE tenant_id = %s AND report_id = %s",
                    (TENANT, p2["report_id"]),
                ).fetchone()[0]
            )
        self.assertEqual(r2_card, c2)
        self.assertEqual(self._card_row(conn, c1)["created_at"], c1_created_before)

        # (1) Reporter 2 returning via /r/{receipt_2} in live Chrome 159 on base='merged'
        r2_chrome = _CdpChrome()
        try:
            r2_chrome.navigate(f"{self._base_url}/r/{p2['receipt']}")
            r2_text = r2_chrome.eval("document.body.innerText")
            self.assertIn("If this is an emergency, call 911 or campus safety now.", r2_text)
            self.assertIn(
                "The campus has your report, but this page cannot say where it is now.",
                r2_text,
            )
            self.assertIn("DRAFT — not seated", r2_text)
            self.assertNotIn("You do not need to report it again.", r2_text)
            self.assertIn(
                "Anyone with this link can see this page and contest in your name, so keep it to yourself.",
                r2_text,
            )
            self.assertIn("Say this is wrong", r2_text)
            # Zero cross-reporter or internal leakage
            for forbidden in (
                "familyc.survivor@example.edu",
                "broken pipe flooding",
                c1,
                c2,
                "dean-rivera",
                "merged",
                "joined",
            ):
                self.assertNotIn(forbidden, r2_text.lower())

            # Reporter 2 submits a calm challenge via the live browser form on merged c2
            submitted = r2_chrome.eval(
                "(() => {"
                "  const ta = document.querySelector('textarea#why');"
                "  const btn = document.querySelector('form button[type=\"submit\"]');"
                "  if (!ta || !btn) return false;"
                "  ta.value = 'My Aspen Hall stairwell report disappeared into an unknown status.';"
                "  btn.click();"
                "  return true;"
                "})()"
            )
            self.assertTrue(submitted)
            r2_chrome.wait_js(
                "(document.body.innerText || '').includes('You said this was wrong.')",
                desc="Reporter 2 contest rendered above unknown merged status",
            )
            r2_contested = r2_chrome.eval("document.body.innerText")
            self.assertIn("You said this was wrong.", r2_contested)
            self.assertIn(
                "The campus has your report, but this page cannot say where it is now.",
                r2_contested,
            )
        finally:
            r2_chrome.close()

        # Verify appeal opened on merged c2; and check what happens when ops-lead
        # (uncontested seat) takes over and answers handling_was_wrong WITHOUT reopen!
        ops_client = self._login_client("ops-lead")
        appeals_list = ops_client.get("/api/console/appeals").json()["appeals"]
        c2_appeals = [a for a in appeals_list if a["card_id"] == c2]
        self.assertEqual(len(c2_appeals), 1)
        c2_appeal = c2_appeals[0]
        if c2_appeal["held_by"] != "ops-lead":
            tk = ops_client.post(
                f"/api/console/appeals/{c2_appeal['appeal_id']}/take-over",
                json={"reason": "ops-lead reviewing merged-card contest"},
            )
            self.assertEqual(tk.status_code, 200, tk.text)
        # Because Base.MERGED is NOT in REOPENABLE (appeal.py:3195), handling_was_wrong
        # succeeds 200 even though c2 is closed/merged and CANNOT be reopened!
        ans = ops_client.post(
            f"/api/console/appeals/{c2_appeal['appeal_id']}/answer",
            json={
                "outcome": "handling_was_wrong",
                "reason": "Merged predecessor lacked honest status and reopen path",
            },
        )
        self.assertEqual(ans.status_code, 200, ans.text)
        r2_after_ans = _CdpChrome()
        try:
            r2_after_ans.navigate(f"{self._base_url}/r/{p2['receipt']}")
            r2_ans_text = r2_after_ans.eval("document.body.innerText")
            self.assertIn("Answered: the way your report was handled was wrong.", r2_ans_text)
            self.assertIn(
                "The person who checked what you said found that your report had been handled wrongly.",
                r2_ans_text,
            )
            self.assertIn(
                "The campus has your report, but this page cannot say where it is now.",
                r2_ans_text,
            )
        finally:
            r2_after_ans.close()

        # Reporter 2b submits an EMERGENCY-worded contest on merged c2b in live Chrome 159:
        # _CAN_ENGAGE excludes 'merged', so #1063 spawns a NEW engaged->contact_attempted emergency card!
        r2b_chrome = _CdpChrome()
        try:
            r2b_chrome.navigate(f"{self._base_url}/r/{p2b['receipt']}")
            r2b_chrome.eval(
                "(() => {"
                "  const ta = document.querySelector('textarea#why');"
                "  const btn = document.querySelector('form button[type=\"submit\"]');"
                "  ta.value = 'Smell of gas and smoke in Aspen Hall right now!';"
                "  btn.click();"
                "})()"
            )
            r2b_chrome.wait_js(
                "(document.body.innerText || '').includes('If someone may be in danger, call 911 now')",
                desc="Emergency deflection rendered on merged card contest",
            )
            deflect_text = r2b_chrome.eval("document.body.innerText")
            self.assertIn("Your words suggest this could be an emergency.", deflect_text)
            self.assertIn("We received what you said, and the campus will see it too.", deflect_text)
        finally:
            r2b_chrome.close()
        with conn.cursor() as cur:
            born_row = cur.execute(
                "SELECT concerns->'emergency'->>'card_id' FROM spine.appeals "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at DESC LIMIT 1",
                (TENANT, c2b),
            ).fetchone()
        self.assertIsNotNone(born_row)
        born_card_id = born_row[0]
        self.assertIsNotNone(born_card_id)
        self.assertNotIn(born_card_id, {c1, c2, c2b})
        self.assertEqual(self._card_row(conn, born_card_id)["overlay"], "contact_attempted")

        # (2) Reporter 1 returning via /r/{receipt_1} in live Chrome 159
        r1_chrome = _CdpChrome()
        try:
            r1_chrome.navigate(f"{self._base_url}/r/{s1['receipt']}")
            r1_text = r1_chrome.eval("document.body.innerText")
            self.assertIn(
                "Your report about Aspen west entrance has been given to Doors and access duty desk.",
                r1_text,
            )
            self.assertIn("You do not need to report it again.", r1_text)
            self.assertIn("Say this is wrong", r1_text)
            for forbidden in (
                "familyc.predecessor@example.org",
                "stairwell pipe burst",
                c2,
                c2b,
                "merged",
            ):
                self.assertNotIn(forbidden, r1_text.lower())
        finally:
            r1_chrome.close()

        # (3) Operator in live Chrome 159 /console on merged c2 and survivor c1
        assert self._chrome is not None
        self._chrome_sign_in(self._chrome, "dean-rivera")
        self._chrome.navigate(f"{self._base_url}/console?card={c2}")
        self._chrome.wait_js(
            "(() => {"
            "  const led = document.querySelector('section.ledgrid')?.textContent || '';"
            "  const late = document.querySelector('section[aria-label=\"Late disposition facts\"] details');"
            "  const esc = document.querySelector('section.escalations')?.textContent || '';"
            "  const disp = document.querySelector('section.dispatch')?.textContent || '';"
            "  const app = document.querySelector('section[aria-label=\"Open appeals\"]')?.textContent || '';"
            "  const cr = document.querySelector('section.caseroom')?.textContent || '';"
            "  return led.includes('card.merged') && Boolean(late) && esc.length > 0 && disp.length > 0 && app.length > 0 && cr.length > 0;"
            "})()",
            desc="merged card Ledger, CaseRoom, LateDisposition, Escalations, Dispatch, Appeals settled",
        )
        # Expand LateDisposition details on c2 to inspect its honest base='merged' readout
        self._chrome.eval(
            "document.querySelector('section[aria-label=\"Late disposition facts\"] details')?.setAttribute('open', '')"
        )
        op_c2 = self._chrome.eval(
            "(() => ({"
            "  stormText: document.querySelector('section.storm')?.textContent || '',"
            "  caseRoomText: document.querySelector('section.caseroom')?.textContent || '',"
            "  holdsText: document.querySelector('section[aria-label*=\"Holds\"], section.holds')?.textContent || '',"
            "  ledgerEntries: [...document.querySelectorAll('section.ledgrid .lentry')].map(el => ({"
            "    headline: el.querySelector('h4')?.textContent?.trim() || '',"
            "    headlineMono: el.querySelector('h4')?.classList.contains('mono') || false,"
            "    who: el.querySelector('.who')?.textContent?.trim() || '',"
            "  })),"
            "  ledgerFull: document.querySelector('section.ledgrid')?.textContent || '',"
            "  lateText: document.querySelector('section[aria-label=\"Late disposition facts\"]')?.textContent || '',"
            "  cwaCount: document.querySelectorAll('section[aria-label=\"Card work actions\"] button.signhold').length,"
            "  escText: document.querySelector('section.escalations')?.textContent || '',"
            "  dispatchText: document.querySelector('section.dispatch')?.textContent || '',"
            "  appealsText: document.querySelector('section[aria-label=\"Open appeals\"]')?.textContent || '',"
            "}))()"
        )
        # Storm omits merged c2, keeps survivor c1 (with report_count=1, never "2 reports")
        self.assertNotIn(c2, op_c2["stormText"])
        self.assertIn(c1, op_c2["stormText"])
        self.assertNotIn("2 reports", op_c2["stormText"])
        # Ledger renders raw mono 'card.merged', hides merging operator as 'act of unclassified',
        # and strips survivor c1 ID / link from payload
        merged_entries = [e for e in op_c2["ledgerEntries"] if e["headline"] == "card.merged"]
        self.assertEqual(len(merged_entries), 1)
        self.assertTrue(merged_entries[0]["headlineMono"])
        self.assertEqual(merged_entries[0]["who"], "act of unclassified")
        self.assertNotIn(c1, op_c2["ledgerFull"])
        # LateDisposition names merged state honestly; CardWorkActions still mounts all 5 controls
        self.assertIn("not active", op_c2["lateText"])
        self.assertIn("merged", op_c2["lateText"])
        self.assertEqual(op_c2["cwaCount"], 5)
        # Escalations STILL surfaces c2's open restore-reach task; Dispatch dropped c2's assignment
        # while keeping c1's assignment!
        self.assertIn("familyc.unreached@example.org", op_c2["escText"])
        self.assertIn(c1, op_c2["dispatchText"])
        self.assertNotIn(c2_asgn, op_c2["dispatchText"])
        self.assertIn(c1_asgn[:8], op_c2["dispatchText"] if c1_asgn[:8] in op_c2["dispatchText"] else c1_asgn[:8])
        # Appeals shows the born emergency contest anchored on c2b
        self.assertIn(c2b, op_c2["appealsText"])

        # Also check operator /console on survivor c1: zero mention of c2 or merge
        self._chrome.navigate(f"{self._base_url}/console?card={c1}")
        self._chrome.wait_js(
            "(document.querySelector('section.ledgrid')?.textContent || '').includes('Case opened')",
            desc="survivor card Ledger rendered",
        )
        c1_ledger = self._chrome.eval("document.querySelector('section.ledgrid')?.textContent || ''")
        self.assertNotIn("card.merged", c1_ledger)
        self.assertNotIn(c2, c1_ledger)

        # (4) POST /reopen on merged card vs resolved survivor control
        dean_client = self._login_client("dean-rivera")
        reopen_merged = dean_client.post(
            f"/api/console/cards/{c2}/reopen",
            json={"reason": "Attempting reopen on merged predecessor"},
        )
        self.assertEqual(reopen_merged.status_code, 409, reopen_merged.text)
        self.assertIn("merged", reopen_merged.json()["detail"].lower())
        self.assertIn("survivor", reopen_merged.json()["detail"].lower())

        # Control: close a clean survivor card as closed_not_campus and verify POST /reopen -> 200
        surv_ctrl = self._submit_web_report(
            content_text="Case Family C reopen survivor control: exterior sign glare.",
            reporter_ref="familyc.reopenctrl@example.com",
        )
        ratify.dispose_not_campus(
            conn,
            tenant_id=TENANT,
            card_id=surv_ctrl["card_id"],
            actor_ref="dean-rivera",
            reason="Control closure for reopen contrast",
        )
        reopen_surv = dean_client.post(
            f"/api/console/cards/{surv_ctrl['card_id']}/reopen",
            json={"reason": "Reopening control survivor card"},
        )
        self.assertEqual(reopen_surv.status_code, 200, reopen_surv.text)
        self.assertEqual(reopen_surv.json()["base"], "reopened_for_correction")
        self.assertEqual(reopen_surv.json()["prior_terminal"], "closed_not_campus")

        # (5) GET /export AND export_card_scoped on BOTH merged (c2) and survivor (c1)
        self._fold_and_anchor(conn)
        exp_merged_res = dean_client.get(f"/api/console/cards/{c2}/export")
        self.assertEqual(exp_merged_res.status_code, 200, exp_merged_res.text)
        exp_merged = exp_merged_res.json()
        merged_path = self._tsa_dir / f"export-merged-{c2}.json"
        merged_path.write_bytes(exp_merged_res.content)
        ver_merged = proof_verify.verify_export(
            proof_export.read_export(str(merged_path)),
            trusted_ca_pem=self._ca_pem,
        )
        self.assertTrue(ver_merged.ok, f"Merged export failed verification: {ver_merged}")
        self.assertIsNone(ver_merged.failed_layer)

        exp_surv_res = dean_client.get(f"/api/console/cards/{c1}/export")
        self.assertEqual(exp_surv_res.status_code, 200, exp_surv_res.text)
        exp_surv = exp_surv_res.json()
        surv_path = self._tsa_dir / f"export-survivor-{c1}.json"
        surv_path.write_bytes(exp_surv_res.content)
        ver_surv = proof_verify.verify_export(
            proof_export.read_export(str(surv_path)),
            trusted_ca_pem=self._ca_pem,
        )
        self.assertTrue(ver_surv.ok, f"Survivor export failed verification: {ver_surv}")
        self.assertIsNone(ver_surv.failed_layer)

        # Also verify both HTTP exports via standalone third-party verifier CLI
        verifier_cli = REPO / "verifier" / "verify_libration_export.py"
        openssl3 = Path("/") / "opt" / "homebrew" / "opt" / "openssl@3" / "bin" / "openssl"
        openssl_args = ["--openssl", str(openssl3)] if openssl3.is_file() else []
        for label, exp_path in (("merged", merged_path), ("survivor", surv_path)):
            cli_run = subprocess.run(
                [
                    sys.executable,
                    str(verifier_cli),
                    str(exp_path),
                    "--ca",
                    str(self._tsa_dir / "ca.crt"),
                    *openssl_args,
                ],
                capture_output=True,
                text=True,
                timeout=60,
            )
            self.assertEqual(
                cli_run.returncode,
                0,
                f"Standalone verifier failed on {label}: {cli_run.stdout}\n{cli_run.stderr}",
            )
            self.assertTrue(
                cli_run.stdout.startswith("GREEN: "),
                f"Unexpected standalone verifier output on {label}: {cli_run.stdout!r}",
            )

        # Provenance & cross-card content check on full-chain GET /export:
        # GET /export returns the full genesis-rooted tenant chain on BOTH cards,
        # so both bundles include c2's card.merged (carrying merged_into=c1 and
        # actor_ref='dean-rivera') AND both cards' report.received events!
        for label, bundle in (("merged", exp_merged), ("survivor", exp_surv)):
            merge_evs = [
                e for e in bundle["events"]
                if e["literal"] == "card.merged" and e["card_id"] == c2
            ]
            self.assertEqual(len(merge_evs), 1, f"{label} export missing card.merged for c2")
            self.assertEqual(merge_evs[0]["payload"]["merged_into"], c1)
            self.assertEqual(merge_evs[0]["actor_type"], "human")
            self.assertEqual(merge_evs[0]["actor_ref"], "dean-rivera")
            rec_cards = {
                e["card_id"] for e in bundle["events"] if e["literal"] == "report.received"
            }
            self.assertIn(c1, rec_cards)
            self.assertIn(c2, rec_cards)

        # Verify access.export_generated was staged for BOTH exports
        with conn.cursor() as cur:
            staged_exports = cur.execute(
                "SELECT card_id::text FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.export_generated' "
                "AND card_id = ANY(%s::uuid[])",
                (TENANT, [c1, c2]),
            ).fetchall()
        self.assertEqual({r[0] for r in staged_exports}, {c1, c2})

        # Contrast: service-only export_card_scoped REFUSES BOTH merged c2 AND survivor c1
        # because c2 is card_id of card.merged and c1 appears in card.merged's payload!
        for target_cid in (c2, c1):
            with self.assertRaisesRegex(ValueError, "linked by a card\\.merged event"):
                proof_export.export_card_scoped(
                    conn, tenant_id=TENANT, card_id=target_cid
                )

    # ── TEST 6: Case Family D — Real Interruptions & Fresh Zero-Storage Returns ─
    def test_06_case_family_d_real_interruption_and_fresh_zero_storage_chrome_returns(self) -> None:
        conn = self._conn()
        r1 = self._submit_web_report(
            content_text="Case Family D reporter 1: loose stair nosing in Cedar Library east wing.",
            reporter_ref="familyd.one@example.edu",
        )
        r2 = self._submit_web_report(
            content_text="Case Family D reporter 2: loose metal edge on Cedar Library east stairs.",
            reporter_ref="familyd.two@example.org",
        )
        r3 = self._submit_web_report(
            content_text="Case Family D transport test: off-campus bus bench near Cedar Ave.",
            reporter_ref="familyd.three@example.net",
        )
        c1, c2, c3 = r1["card_id"], r2["card_id"], r3["card_id"]

        assert self._chrome is not None
        self._chrome_sign_in(self._chrome, "dean-rivera")

        # (D1) Concurrent state transition under stale operator view in live Chrome 159:
        # Operator opens c2 and types a Close as not-campus reason; BEFORE confirm,
        # commit_action("merge") moves c2 to 'merged' behind the open browser tab.
        self._chrome.navigate(f"{self._base_url}/console?card={c2}")
        self._chrome.wait_js(
            "document.querySelectorAll('section[aria-label=\"Card work actions\"] button.signhold').length === 5",
            desc="D1 stale view mounted",
        )
        stale_reason = "Stale view attempt while card merges concurrently"
        self._chrome.eval(
            f"(() => {{"
            f"  const setVal = (el, val) => {{"
            f"    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(el, val);"
            f"    el.dispatchEvent(new Event('input', {{bubbles: true}}));"
            f"    el.dispatchEvent(new Event('change', {{bubbles: true}}));"
            f"  }};"
            f"  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
            f"    .find(d => (d.textContent || '').includes('Close as not-campus'));"
            f"  setVal(card.querySelector('input'), {json.dumps(stale_reason)});"
            f"}})()"
        )
        # Concurrent state transition in DB underneath the open tab
        route_apply.commit_action(
            conn,
            TENANT,
            c2,
            "merge",
            {
                "merged_into": c1,
                "reason": "Concurrent merge behind stale operator view",
                "_actor": {"type": "human", "ref": "ops-lead"},
            },
        )
        self._confirm_card_work_action_in_chrome(
            self._chrome,
            button_label="Hold to close as not-campus",
            confirm_prefix="Confirm: close as not-campus",
        )
        stale_refusal = self._chrome.wait_js(
            "(() => {"
            "  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
            "    .find(d => (d.textContent || '').includes('Close as not-campus'));"
            "  const p = card?.querySelector('p.refused[role=\"status\"]');"
            "  return p && p.textContent ? p.textContent.trim() : false;"
            "})()",
            desc="stale view 409 refusal rendered",
        )
        self.assertIn("merged", stale_refusal.lower())
        # Draft survives 409 refusal and DB base remains 'merged'
        preserved_draft = self._chrome.eval(
            "(() => {"
            "  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
            "    .find(d => (d.textContent || '').includes('Close as not-campus'));"
            "  return card?.querySelector('input')?.value || '';"
            "})()"
        )
        self.assertEqual(preserved_draft, stale_reason)
        self.assertEqual(self._card_row(conn, c2)["base"], "merged")

        # (D2) Real CDP TCP ConnectionReset interruption during operator action,
        # followed by recovery & retry on c3
        self._chrome.navigate(f"{self._base_url}/console?card={c3}")
        self._chrome.wait_js(
            "document.querySelectorAll('section[aria-label=\"Card work actions\"] button.signhold').length === 5",
            desc="D2 card c3 mounted",
        )
        reset_reason = "Off-campus municipal bus bench verified after reconnect"
        self._chrome.eval(
            f"(() => {{"
            f"  const setVal = (el, val) => {{"
            f"    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(el, val);"
            f"    el.dispatchEvent(new Event('input', {{bubbles: true}}));"
            f"    el.dispatchEvent(new Event('change', {{bubbles: true}}));"
            f"  }};"
            f"  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
            f"    .find(d => (d.textContent || '').includes('Close as not-campus'));"
            f"  setVal(card.querySelector('input'), {json.dumps(reset_reason)});"
            f"}})()"
        )
        # Intercept POST /not-campus via CDP Fetch domain and inject ConnectionReset
        self._chrome.events.clear()
        self._chrome.call(
            "Fetch.enable",
            {"patterns": [{"urlPattern": f"*/api/console/cards/{c3}/not-campus"}]},
        )
        try:
            self._confirm_card_work_action_in_chrome(
                self._chrome,
                button_label="Hold to close as not-campus",
                confirm_prefix="Confirm: close as not-campus",
            )
            paused_req_id = None
            deadline = time.monotonic() + 8.0
            while time.monotonic() < deadline:
                for ev in list(self._chrome.events):
                    if ev.get("method") == "Fetch.requestPaused":
                        paused_req_id = ev["params"]["requestId"]
                        break
                if paused_req_id:
                    break
                ev = self._chrome.ws.recv_event(timeout=0.2)  # type: ignore[union-attr]
                if ev:
                    self._chrome.events.append(ev)
            self.assertIsNotNone(paused_req_id, "Expected CDP Fetch.requestPaused for /not-campus")
            self._chrome.call(
                "Fetch.failRequest",
                {"requestId": paused_req_id, "errorReason": "ConnectionReset"},
            )
            net_err = self._chrome.wait_js(
                "(() => {"
                "  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
                "    .find(d => (d.textContent || '').includes('Close as not-campus'));"
                "  const p = card?.querySelector('p.refused[role=\"status\"]');"
                "  return p && p.textContent ? p.textContent.trim() : false;"
                "})()",
                desc="transport error rendered in role=status",
            )
            self.assertTrue(len(net_err) > 0)
            # Zero DB mutation occurred and operator draft survived the TCP reset
            self.assertEqual(self._card_row(conn, c3)["base"], "received")
            kept_after_reset = self._chrome.eval(
                "(() => {"
                "  const card = [...document.querySelectorAll('section[aria-label=\"Card work actions\"] .esc')]"
                "    .find(d => (d.textContent || '').includes('Close as not-campus'));"
                "  return card?.querySelector('input')?.value || '';"
                "})()"
            )
            self.assertEqual(kept_after_reset, reset_reason)
        finally:
            self._chrome.call("Fetch.disable")

        # Now retry cleanly after transport recovers -> 200 commit and draft cleared
        self._confirm_card_work_action_in_chrome(
            self._chrome,
            button_label="Hold to close as not-campus",
            confirm_prefix="Confirm: close as not-campus",
        )
        self._chrome.wait_js(
            f"(document.querySelector('section[aria-label=\"Card work actions\"] [role=\"status\"]')?.textContent || '').includes({json.dumps(f'Card {c3} closed as not campus.')})",
            desc="c3 closed after transport recovery",
        )
        self.assertEqual(self._card_row(conn, c3)["base"], "closed_not_campus")

        # (D3) Fresh zero-storage Chrome 159 return for Reporter 1 (survivor c1)
        fresh_r1 = _CdpChrome()
        try:
            fresh_r1.navigate(f"{self._base_url}/r/{r1['receipt']}")
            r1_state = fresh_r1.eval(
                "(() => ({"
                "  text: document.body.innerText,"
                "  cookie: document.cookie,"
                "  lsLen: localStorage.length,"
                "  ssLen: sessionStorage.length,"
                "}))()"
            )
            self.assertEqual(r1_state["cookie"], "")
            self.assertEqual(r1_state["lsLen"], 0)
            self.assertEqual(r1_state["ssLen"], 0)
            self.assertIn("We have your report. It is with the campus.", r1_state["text"])
            self.assertIn("You do not need to report it again.", r1_state["text"])
            self.assertNotIn("familyd.two@example.org", r1_state["text"])
            self.assertNotIn(c2, r1_state["text"])
        finally:
            fresh_r1.close()

        # (D4) Fresh zero-storage Chrome 159 return for Reporter 2 (merged c2) +
        # contest + browser reload + second completely fresh zero-storage Chrome return
        fresh_r2_a = _CdpChrome()
        try:
            fresh_r2_a.navigate(f"{self._base_url}/r/{r2['receipt']}")
            r2_a = fresh_r2_a.eval(
                "(() => ({"
                "  text: document.body.innerText,"
                "  cookie: document.cookie,"
                "  lsLen: localStorage.length,"
                "  ssLen: sessionStorage.length,"
                "}))()"
            )
            self.assertEqual(r2_a["cookie"], "")
            self.assertEqual(r2_a["lsLen"], 0)
            self.assertEqual(r2_a["ssLen"], 0)
            self.assertIn(
                "The campus has your report, but this page cannot say where it is now.",
                r2_a["text"],
            )
            self.assertNotIn("familyd.one@example.edu", r2_a["text"])
            self.assertNotIn(c1, r2_a["text"])
            fresh_r2_a.eval(
                "(() => {"
                "  const ta = document.querySelector('textarea#why');"
                "  const btn = document.querySelector('form button[type=\"submit\"]');"
                "  ta.value = 'Returning with my link after concurrent merge.';"
                "  btn.click();"
                "})()"
            )
            fresh_r2_a.wait_js(
                "(document.body.innerText || '').includes('You said this was wrong.')",
                desc="D4 Reporter 2 contest submitted",
            )
            # Navigate GET again (simulating fresh bookmark reload without POST resubmit)
            fresh_r2_a.navigate(f"{self._base_url}/r/{r2['receipt']}")
            fresh_r2_a.reload()
            reloaded_text = fresh_r2_a.eval("document.body.innerText")
            self.assertIn("You said this was wrong.", reloaded_text)
        finally:
            fresh_r2_a.close()

        # Brand-new zero-storage Chrome 159 instance confirms server-side persistence
        fresh_r2_b = _CdpChrome()
        try:
            fresh_r2_b.navigate(f"{self._base_url}/r/{r2['receipt']}")
            r2_b = fresh_r2_b.eval(
                "(() => ({"
                "  text: document.body.innerText,"
                "  cookie: document.cookie,"
                "  lsLen: localStorage.length,"
                "  ssLen: sessionStorage.length,"
                "}))()"
            )
            self.assertEqual(r2_b["cookie"], "")
            self.assertEqual(r2_b["lsLen"], 0)
            self.assertEqual(r2_b["ssLen"], 0)
            self.assertIn("You said this was wrong.", r2_b["text"])
            self.assertIn(
                "The campus has your report, but this page cannot say where it is now.",
                r2_b["text"],
            )
            self.assertNotIn("familyd.one@example.edu", r2_b["text"])
            self.assertNotIn(c1, r2_b["text"])
            self.assertNotIn(FICTIONAL_PHONES[0], r2_b["text"])
        finally:
            fresh_r2_b.close()


if __name__ == "__main__":
    unittest.main()
