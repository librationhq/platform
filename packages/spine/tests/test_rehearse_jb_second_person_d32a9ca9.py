"""Standalone live-stack Journey B rehearsal witness on green main@d32a9ca9:
"the second person on the same notice" (issue #3671 Journey B exercise).

Runtime stack (zero mocks on product code, zero AI/SMS/Email config):
  - Isolated Docker PG18 container `jb-second-person-pg18`
    (`pgvector/pgvector:pg18@sha256:38681dc6eaf55308e2a4c6de392d131652dcfac70e1263e35cd9b5ea3fe9782`)
    with all 177/177 migrations applied, runtime role `spine_app` verified
    `rolsuper=f`/`rolbypassrls=f`, FORCE RLS verified on every non-global table,
    and live unset-tenant fail-closed check.
  - Loopback `uvicorn` connecting strictly as `spine_app`, mounting the built
    Vite SPA at `/tmp/ux-review-ws/jb-second-person-probes/dist` via
    `packages.spine.api.app.mount_console`, with zero AI/SMS/Email config
    (`0` `spine.ai_runs`, `0` `spine.delivery_projections`).
  - Two separate isolated headless Chrome 159 CDP browser contexts (separate
    cookies/storage per operator seat; macOS `--use-mock-keychain` and
    `--password-store=basic`).
  - Fictional Meridian Ridge campus data ONLY, 64-character unbroken
    identifiers (`member_ref`, `assignee_ref`, `owner_ref`) exercising
    post-#4034 `overflow-wrap: anywhere`, accessible names, and focus.

Explicitly marks constructed fixture setup steps, unsupported paths (no
per-duty transfer/take-over route or UI exists on d32a9ca9), and records
complete 4-way traces across:
  1. Row Order A: Seat 1 types unsent reason on Row 1; Seat 2 resolves Row 2.
  2. Row Order B: Seat 1 types unsent reason on Row 2; Seat 2 resolves Row 1.
  3. Transfer / Reassign: verify absence of per-duty transfer route/UI; exercise
     actual supported card-assignment reassign (`POST /api/console/assignments/
     {id}/reassign`) via Seat 2 UI while Seat 1 holds an unsent reason on Row 1,
     and trace exact effect on `spine.last_inch_holders`, `Dispatch`,
     `Escalations`, and `owed.hold_unheld`.
  4. Accessible names, keyboard focus, and 64-char unbroken reference wrapping
     at `320x568` and `1280x900` via CDP AXTree (`Accessibility.getPartialAXTree`).
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import pathlib
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402

from db import bootstrap  # noqa: E402
from packages.spine.console.escalation_read import read_escalations  # noqa: E402
from packages.spine.notify import owed  # noqa: E402
from packages.spine.pii import non_fictional_pii  # noqa: E402
from packages.spine.tenancy import TenancyContextError, assert_session_tenant  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_migrations import GLOBAL_TABLES  # noqa: E402

TENANT = db_util.TENANT  # Meridian Ridge (0001 seed)
CONTAINER_NAME = "jb-second-person-pg18"
APP_ROLE = "spine_app"
APP_PASSWORD = "jb-second-person-app-pw"
OPERATOR_PASSWORD = "meridian-sandbox"
DIST_DIR = pathlib.Path("/tmp/ux-review-ws/jb-second-person-probes/dist")
EXPECTED_REASON_COPY = (
    "The notice expired before dispatch finished. The record does not "
    "confirm reach for this person. A human must check the last inch."
)

# 64-character unbroken ASCII identifiers (no spaces, no hyphens, no 10-digit
# runs, zero real PII) to exercise post-#4034 `overflow-wrap: anywhere` and
# AXTree accessible names live on d32a9ca9.
SEAT1_HANDLE = "meridianridgeoperatorseat01northtowerdeskcoordinatoralphaaccount"
SEAT2_HANDLE = "meridianridgeoperatorseat02southtowerdeskcoordinatorbravoaccount"
SEAT3_HANDLE = "meridianridgeoperatorseat03westtowerdeskcoordinatorcharlieacct03"
SEAT1_DISPLAY = "Morgan Reyes"
SEAT2_DISPLAY = "Tessa Lin"
SEAT3_DISPLAY = "Caleb Sato"
OWNER_REF = "meridianridgedutyseatcampusaccessibilitycoordinatornorthquadrant"

MEMBER_A1 = "meridianridgeresident01northtowerwingalphasuite14baccessnotice01"
MEMBER_A2 = "meridianridgeresident02northtowerwingbravosuite22caccessnotice02"
MEMBER_B1 = "meridianridgeresident03southtowerwingalphasuite31daccessnotice03"
MEMBER_B2 = "meridianridgeresident04southtowerwingbravosuite44eaccessnotice04"
MEMBER_C1 = "meridianridgeresident05westtowerwingalphasuite51faccessnotice05a"
MEMBER_C2 = "meridianridgeresident06westtowerwingbravosuite62gaccessnotice06b"

ALL_LONG_REFS = (
    SEAT1_HANDLE, SEAT2_HANDLE, SEAT3_HANDLE,
    OWNER_REF,
    MEMBER_A1, MEMBER_A2, MEMBER_B1, MEMBER_B2, MEMBER_C1, MEMBER_C2,
)


def _find_docker() -> str:
    found = shutil.which("docker")
    if found:
        return found
    mac_path = "/Applications/Docker.app/Contents/Resources/bin/docker"
    if os.path.isfile(mac_path):
        return mac_path
    raise RuntimeError("docker binary not found")


def _find_chrome() -> str:
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chrome"),
    ]
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    raise RuntimeError("Chrome 159 binary not found")


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


def _http_json(url: str, *, method: str = "GET", timeout: float = 10.0) -> tuple[int, dict | list]:
    req = urllib.request.Request(url, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


class _CDPClient:
    """Minimal stdlib RFC-6455 WebSocket client for Chrome DevTools Protocol."""

    def __init__(self, ws_url: str, *, timeout: float = 20.0):
        if not ws_url.startswith("ws://"):
            raise ValueError(f"unexpected ws_url: {ws_url!r}")
        rest = ws_url[len("ws://"):]
        hostport, _, path = rest.partition("/")
        host, _, port_str = hostport.partition(":")
        self._sock = socket.create_connection((host, int(port_str)), timeout=timeout)
        self._sock.settimeout(timeout)
        self._buf = bytearray()
        self._next_id = 0
        self.events: list[dict] = []
        self._handshake(hostport, "/" + path)

    def _handshake(self, hostport: str, path: str) -> None:
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {hostport}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
        self._sock.sendall(req)
        header_end = -1
        while header_end == -1:
            chunk = self._sock.recv(4096)
            if not chunk:
                raise RuntimeError("CDP WebSocket handshake closed early")
            self._buf.extend(chunk)
            header_end = self._buf.find(b"\r\n\r\n")
        raw_headers = bytes(self._buf[:header_end]).decode("latin-1")
        del self._buf[:header_end + 4]
        status_line = raw_headers.splitlines()[0]
        if " 101 " not in status_line:
            raise RuntimeError(f"CDP WebSocket handshake refused: {status_line}")
        expected_accept = base64.b64encode(
            hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")).digest()
        ).decode("ascii")
        if expected_accept not in raw_headers:
            raise RuntimeError("CDP WebSocket Sec-WebSocket-Accept mismatch")

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise RuntimeError("CDP WebSocket closed unexpectedly")
            self._buf.extend(chunk)
        out = bytes(self._buf[:n])
        del self._buf[:n]
        return out

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        mask = os.urandom(4)
        length = len(payload)
        header = bytearray([0x80 | opcode])
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(payload))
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
            mask_key = self._recv_exact(4) if masked else b""
            data = self._recv_exact(length)
            if masked:
                data = bytes(b ^ mask_key[i & 3] for i, b in enumerate(data))
            if opcode == 0x9:  # ping
                self._send_frame(0xA, data)
                continue
            if opcode == 0xA:  # pong
                continue
            if opcode == 0x8:  # close
                raise RuntimeError("CDP WebSocket received close frame")
            fragments.append(data)
            if fin:
                return json.loads(b"".join(fragments).decode("utf-8"))

    def send(self, method: str, params: dict | None = None) -> dict:
        self._next_id += 1
        req_id = self._next_id
        body = {"id": req_id, "method": method, "params": params or {}}
        self._send_frame(0x1, json.dumps(body).encode("utf-8"))
        while True:
            msg = self._recv_message()
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} error: {msg['error']}")
                return msg.get("result", {})
            if "method" in msg:
                self.events.append(msg)

    def drain_events(self, duration: float = 0.25) -> list[dict]:
        deadline = time.monotonic() + duration
        orig_timeout = self._sock.gettimeout()
        try:
            while time.monotonic() < deadline:
                rem = max(0.02, deadline - time.monotonic())
                self._sock.settimeout(min(0.05, rem))
                try:
                    msg = self._recv_message()
                except TimeoutError:
                    continue
                except socket.timeout:
                    continue
                if "method" in msg:
                    self.events.append(msg)
        finally:
            self._sock.settimeout(orig_timeout)
        return list(self.events)

    def clear_events(self) -> None:
        self.events.clear()

    def eval_js(self, expr: str):
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": expr,
                "returnByValue": True,
                "awaitPromise": True,
            },
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS evaluation exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_js(self, expr: str, *, timeout: float = 12.0, desc: str = "condition"):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            val = self.eval_js(expr)
            if val:
                return val
            time.sleep(0.05)
        raise TimeoutError(f"Timed out waiting for {desc}")

    def set_viewport(self, width: int, height: int) -> None:
        self.send(
            "Emulation.setDeviceMetricsOverride",
            {
                "width": width,
                "height": height,
                "deviceScaleFactor": 1,
                "mobile": width <= 480,
            },
        )

    def focus_selector(self, selector: str) -> None:
        ok = self.eval_js(
            f"(() => {{ const el = document.querySelector({json.dumps(selector)}); "
            f"if (!el) return false; el.scrollIntoView({{block:'center'}}); el.focus(); "
            f"return document.activeElement === el; }})()"
        )
        if not ok:
            raise RuntimeError(f"failed to focus selector {selector!r}")

    def insert_text(self, text: str) -> None:
        self.send("Input.insertText", {"text": text})

    def press_key(self, key: str) -> None:
        spec = {
            "Tab": ("Tab", 9, ""),
            "Enter": ("Enter", 13, "\r"),
            "Escape": ("Escape", 27, ""),
        }[key]
        code, vk, text = spec
        down = {
            "type": "keyDown" if text else "rawKeyDown",
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": vk,
            "nativeVirtualKeyCode": vk,
        }
        if text:
            down["text"] = text
            down["unmodifiedText"] = text
        self.send("Input.dispatchKeyEvent", down)
        self.send(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": vk,
                "nativeVirtualKeyCode": vk,
            },
        )

    def ax_node_for_selector(self, selector: str) -> dict:
        res = self.send(
            "Runtime.evaluate",
            {
                "expression": f"document.querySelector({json.dumps(selector)})",
                "returnByValue": False,
            },
        )
        obj_id = res.get("result", {}).get("objectId")
        if not obj_id:
            raise RuntimeError(f"AX lookup failed: selector not found: {selector!r}")
        desc = self.send("DOM.describeNode", {"objectId": obj_id})
        backend_id = desc["node"]["backendNodeId"]
        partial = self.send(
            "Accessibility.getPartialAXTree",
            {"backendNodeId": backend_id, "fetchRelatives": False},
        )
        nodes = partial.get("nodes", [])
        target = next((n for n in nodes if n.get("backendDOMNodeId") == backend_id), None)
        if target is None and nodes:
            target = nodes[0]
        if target is None:
            raise RuntimeError(f"AX tree returned no node for {selector!r}")
        props = {
            p["name"]: p.get("value", {}).get("value")
            for p in target.get("properties", [])
        }
        return {
            "role": target.get("role", {}).get("value"),
            "name": target.get("name", {}).get("value", ""),
            "description": target.get("description", {}).get("value", ""),
            "ignored": bool(target.get("ignored", False)),
            "focused": bool(props.get("focused", False)),
            "disabled": bool(props.get("disabled", False)),
        }

    def close(self) -> None:
        try:
            self._sock.close()
        except OSError:
            pass


class RehearseJourneyBSecondPersonD32A9CA9(unittest.TestCase):
    """Live PG18 + spine_app uvicorn + two isolated Chrome 159 CDP contexts
    rehearsal of Journey B ("the second person on the same notice") on d32a9ca9."""

    docker_bin: str
    pg_port: int
    api_port: int
    cdp_port: int
    admin_dsn: str
    app_dsn: str
    base_url: str
    owner_conn: psycopg.Connection
    uvicorn_proc: subprocess.Popen
    chrome_proc: subprocess.Popen
    chrome_profile_dir: tempfile.TemporaryDirectory
    browser_cdp: _CDPClient
    seat1_ctx_id: str
    seat2_ctx_id: str
    seat1_target_id: str
    seat2_target_id: str
    seat1_helper_target_id: str
    seat1: _CDPClient
    seat2: _CDPClient
    chrome_version: str
    findings: dict

    @classmethod
    def setUpClass(cls) -> None:
        cls.findings = {
            "pin": "d32a9ca9f3a584b1ee9c68adbe7fa5739f7caf60",
            "constructed_fixture_steps": [
                "Seeded 3 fictional Meridian Ridge normal operator seats (64-char unbroken handles, non-shield) into spine.operators.",
                "Inserted active/owner_assigned spine.cards, served spine.audiences, and dispatch_expired spine.notices directly in PG18 so zero spine.ai_runs and zero spine.delivery_projections are created.",
                "Assigned each fixture card via real POST /api/console/cards/{card_id}/assign.",
                "Inserted two ordinary open spine.restore_reach_tasks (high_need=false, reason='dispatch_expired', staggered opened_at) and invoked real packages.spine.notify.owed.hold() under the notice lock to write live spine.last_inch_holders rows.",
            ],
            "unsupported_paths": [],
            "scenarios": {},
        }
        if not (DIST_DIR / "index.html").is_file():
            raise RuntimeError(f"Built Vite SPA missing at {DIST_DIR}")

        cls.docker_bin = _find_docker()
        chrome_bin = _find_chrome()
        cls.pg_port = _free_port()
        cls.api_port = _free_port()
        cls.cdp_port = _free_port()
        cls.admin_dsn = f"postgresql://postgres:test@127.0.0.1:{cls.pg_port}/postgres"
        cls.app_dsn = f"postgresql://{APP_ROLE}:{APP_PASSWORD}@127.0.0.1:{cls.pg_port}/postgres"
        cls.base_url = f"http://127.0.0.1:{cls.api_port}"

        # 1. Start isolated Docker PG18 container named jb-second-person-pg18.
        subprocess.run(
            [cls.docker_bin, "rm", "-f", "-v", CONTAINER_NAME],
            capture_output=True,
            timeout=60,
        )
        run_res = subprocess.run(
            [
                cls.docker_bin, "run", "-d",
                "--name", CONTAINER_NAME,
                "-e", "POSTGRES_PASSWORD=test",
                "-p", f"127.0.0.1:{cls.pg_port}:5432",
                db_util.IMAGE,
                "-c", "max_connections=150",
            ],
            capture_output=True,
            timeout=120,
        )
        if run_res.returncode != 0:
            raise RuntimeError(
                "failed to start PG18 container: " + run_res.stderr.decode("utf-8", "replace")
            )
        cls.addClassCleanup(cls._remove_pg_container)

        # Wait for PG18 readiness and apply all 177/177 migrations via official bootstrap harness.
        cls._wait_pg_ready()
        orig_run = db_util._run
        if shutil.which("docker") is None:
            def _docker_run(*args: str, stdin: bytes | None = None, timeout: int = 120):
                patched = (cls.docker_bin, *args[1:]) if args and args[0] == "docker" else args
                return subprocess.run(patched, input=stdin, capture_output=True, timeout=timeout)
            db_util._run = _docker_run
        try:
            captured = bootstrap.capture(db_util.MIGRATIONS, ledger_mode="placeholder")
            db_util._initialize_container(CONTAINER_NAME, captured)
        finally:
            db_util._run = orig_run

        cls.owner_conn = psycopg.connect(cls.admin_dsn, autocommit=True)
        cls.addClassCleanup(cls.owner_conn.close)
        with cls.owner_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
            cur.execute(
                sql.SQL("ALTER ROLE {} LOGIN PASSWORD {}").format(
                    sql.Identifier(APP_ROLE), sql.Literal(APP_PASSWORD)
                )
            )
            for handle, display in (
                (SEAT1_HANDLE, SEAT1_DISPLAY),
                (SEAT2_HANDLE, SEAT2_DISPLAY),
                (SEAT3_HANDLE, SEAT3_DISPLAY),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, password_hash) "
                    "VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
                    (TENANT, handle, display, OPERATOR_PASSWORD),
                )

        # 2. Launch loopback uvicorn connecting strictly as spine_app, zero AI/SMS/Email config.
        clean_env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": os.environ.get("HOME", "/tmp"),
            "PYTHONPATH": str(REPO),
            "SPINE_DATABASE_URL": cls.app_dsn,
            "SPINE_TENANT_ID": TENANT,
            "SPINE_SESSION_SECRET": "jb-second-person-rehearsal-session-secret-d32a9ca9",
        }
        server_code = (
            "import pathlib, uvicorn; "
            "from packages.spine.api.app import app, mount_console; "
            f"mount_console(app, pathlib.Path({str(DIST_DIR)!r})); "
            f"uvicorn.run(app, host='127.0.0.1', port={cls.api_port}, log_level='warning')"
        )
        cls.uvicorn_proc = subprocess.Popen(
            [sys.executable, "-B", "-c", server_code],
            env=clean_env,
            cwd=str(REPO),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        cls.addClassCleanup(cls._stop_uvicorn)
        cls._wait_http_ready(f"{cls.base_url}/console")

        # 3. Launch headless Chrome 159 with macOS mock keychain + basic password store.
        cls.chrome_profile_dir = tempfile.TemporaryDirectory(prefix="jb-second-person-chrome-")
        cls.addClassCleanup(cls.chrome_profile_dir.cleanup)
        cls.chrome_proc = subprocess.Popen(
            [
                chrome_bin,
                "--headless=new",
                f"--remote-debugging-port={cls.cdp_port}",
                "--remote-allow-origins=*",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-gpu",
                "--disable-background-timer-throttling",
                "--disable-renderer-backgrounding",
                "--use-mock-keychain",
                "--password-store=basic",
                f"--user-data-dir={cls.chrome_profile_dir.name}",
                "about:blank",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        cls.addClassCleanup(cls._stop_chrome)
        version_info = cls._wait_cdp_ready()
        cls.chrome_version = str(version_info.get("Browser", ""))
        browser_ws = version_info["webSocketDebuggerUrl"]
        cls.browser_cdp = _CDPClient(browser_ws)
        cls.addClassCleanup(cls.browser_cdp.close)

        # Create TWO separate isolated browser contexts (Seat 1 & Seat 2).
        cls.seat1_ctx_id = cls.browser_cdp.send(
            "Target.createBrowserContext", {"disposeOnDetach": True}
        )["browserContextId"]
        cls.seat2_ctx_id = cls.browser_cdp.send(
            "Target.createBrowserContext", {"disposeOnDetach": True}
        )["browserContextId"]

        cls.seat1_target_id = cls.browser_cdp.send(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": cls.seat1_ctx_id},
        )["targetId"]
        cls.seat1_helper_target_id = cls.browser_cdp.send(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": cls.seat1_ctx_id},
        )["targetId"]
        cls.seat2_target_id = cls.browser_cdp.send(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": cls.seat2_ctx_id},
        )["targetId"]

        cls.seat1 = cls._connect_page(cls.seat1_target_id)
        cls.addClassCleanup(cls.seat1.close)
        cls.seat2 = cls._connect_page(cls.seat2_target_id)
        cls.addClassCleanup(cls.seat2.close)

        # Sign in Seat 1 and Seat 2 through the real /console UI in separate contexts.
        cls._sign_in_seat(cls.seat1, SEAT1_HANDLE, SEAT1_DISPLAY, OPERATOR_PASSWORD)
        cls._sign_in_seat(cls.seat2, SEAT2_HANDLE, SEAT2_DISPLAY, OPERATOR_PASSWORD)

    @classmethod
    def _wait_pg_ready(cls) -> None:
        deadline = time.monotonic() + 60.0
        while time.monotonic() < deadline:
            r = subprocess.run(
                [cls.docker_bin, "exec", CONTAINER_NAME, "pg_isready", "-h", "127.0.0.1", "-U", "postgres"],
                capture_output=True,
                timeout=15,
            )
            if r.returncode == 0:
                return
            time.sleep(0.25)
        raise RuntimeError("jb-second-person-pg18 never became ready")

    @classmethod
    def _wait_http_ready(cls, url: str) -> None:
        deadline = time.monotonic() + 30.0
        while time.monotonic() < deadline:
            if cls.uvicorn_proc.poll() is not None:
                err = cls.uvicorn_proc.stderr.read().decode("utf-8", "replace")
                raise RuntimeError(f"uvicorn exited early ({cls.uvicorn_proc.returncode}): {err}")
            try:
                with urllib.request.urlopen(url, timeout=2.0) as resp:
                    if resp.status == 200:
                        return
            except (urllib.error.URLError, OSError):
                time.sleep(0.1)
        raise RuntimeError("uvicorn never became ready on loopback")

    @classmethod
    def _wait_cdp_ready(cls) -> dict:
        deadline = time.monotonic() + 30.0
        url = f"http://127.0.0.1:{cls.cdp_port}/json/version"
        while time.monotonic() < deadline:
            if cls.chrome_proc.poll() is not None:
                err = cls.chrome_proc.stderr.read().decode("utf-8", "replace")
                raise RuntimeError(f"Chrome exited early ({cls.chrome_proc.returncode}): {err}")
            try:
                status, data = _http_json(url, timeout=2.0)
                if status == 200 and isinstance(data, dict) and "webSocketDebuggerUrl" in data:
                    return data
            except (urllib.error.URLError, OSError):
                time.sleep(0.1)
        raise RuntimeError("Chrome CDP never became ready")

    @classmethod
    def _connect_page(cls, target_id: str) -> _CDPClient:
        ws_url = f"ws://127.0.0.1:{cls.cdp_port}/devtools/page/{target_id}"
        cdp = _CDPClient(ws_url)
        cdp.send("Page.enable")
        cdp.send("Runtime.enable")
        cdp.send("DOM.enable")
        cdp.send("Accessibility.enable")
        cdp.send("Network.enable")
        cdp.set_viewport(1280, 900)
        return cdp

    @classmethod
    def _sign_in_seat(cls, cdp: _CDPClient, handle: str, display_name: str, password: str) -> None:
        cdp.send("Page.navigate", {"url": f"{cls.base_url}/console"})
        cdp.wait_js("document.querySelector('#op-handle') !== null", desc="sign-in form")
        cdp.focus_selector("#op-handle")
        cdp.insert_text(handle)
        cdp.focus_selector("#op-password")
        cdp.insert_text(password)
        cdp.eval_js("document.querySelector('section.signin button[type=\"submit\"]').click()")
        cdp.wait_js(
            f"document.querySelector('.mast .meta')?.textContent?.includes({json.dumps(display_name)}) === true",
            desc=f"signed-in masthead for {display_name}",
        )

    @classmethod
    def _stop_chrome(cls) -> None:
        if getattr(cls, "chrome_proc", None) and cls.chrome_proc.poll() is None:
            cls.chrome_proc.terminate()
            try:
                cls.chrome_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                cls.chrome_proc.kill()
                cls.chrome_proc.wait(timeout=5)
        if getattr(cls, "chrome_proc", None) and cls.chrome_proc.stderr:
            cls.chrome_proc.stderr.close()

    @classmethod
    def _stop_uvicorn(cls) -> None:
        if getattr(cls, "uvicorn_proc", None) and cls.uvicorn_proc.poll() is None:
            cls.uvicorn_proc.terminate()
            try:
                cls.uvicorn_proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                cls.uvicorn_proc.kill()
                cls.uvicorn_proc.wait(timeout=5)
        if getattr(cls, "uvicorn_proc", None):
            if cls.uvicorn_proc.stdout:
                cls.uvicorn_proc.stdout.close()
            if cls.uvicorn_proc.stderr:
                cls.uvicorn_proc.stderr.close()

    @classmethod
    def _remove_pg_container(cls) -> None:
        subprocess.run(
            [cls.docker_bin, "rm", "-f", "-v", CONTAINER_NAME],
            capture_output=True,
            timeout=60,
        )

    # ── DB and Browser Helpers ──────────────────────────────────────────────
    def _open_app_conn(self, *, set_tenant: bool = True) -> psycopg.Connection:
        conn = psycopg.connect(self.app_dsn, autocommit=True)
        self.addCleanup(conn.close)
        if set_tenant:
            with conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT,))
        return conn

    def _create_expired_notice_fixture(
        self,
        *,
        member_row1: str,
        member_row2: str,
        assign_to: str = SEAT1_HANDLE,
    ) -> dict:
        """Constructed fixture setup (explicitly marked):
        1. Create an active/owner_assigned card, served audience, and
           dispatch_expired notice (zero delivery_projections, zero ai_runs).
        2. Assign the card to `assign_to` via real POST /api/console/cards/{id}/assign
           from Seat 2's session.
        3. Insert two ordinary open restore_reach_tasks (high_need=false,
           reason='dispatch_expired', staggered opened_at so Row 1 sorts first).
        4. Invoke real `owed.hold()` under the notice lock for each duty.
        """
        app_conn = self._open_app_conn(set_tenant=True)
        now = datetime.now(timezone.utc)
        with app_conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.cards (tenant_id, base, resolve, protect) "
                "VALUES (%s, 'active', 'owner_assigned', 'none') "
                "RETURNING card_id::text",
                (TENANT,),
            )
            card_id = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.audiences (tenant_id, card_id, audience_idx, status) "
                "VALUES (%s, %s, 0, 'served')",
                (TENANT, card_id),
            )
            cur.execute(
                "INSERT INTO spine.notices "
                "(tenant_id, card_id, audience_idx, state, owner_ref, expiry, urgency, harm_correction) "
                "VALUES (%s, %s, 0, 'dispatch_expired', %s, %s, 'urgent', false) "
                "RETURNING notice_id::text",
                (TENANT, card_id, OWNER_REF, now - timedelta(minutes=18)),
            )
            notice_id = cur.fetchone()[0]

        # Real HTTP API call from Seat 2 browser context to assign card to Seat 1.
        assign_res = self._browser_fetch(
            self.seat2,
            f"/api/console/cards/{card_id}/assign",
            method="POST",
            body={"assignee_ref": assign_to, "ack_minutes": 30},
        )
        self.assertEqual(assign_res["status"], 200, assign_res)
        assignment_id = assign_res["json"]["assignment_id"]

        # Insert two ordinary open restore_reach_tasks and run real owed.hold().
        tasks = []
        for idx, (member_ref, mins_ago) in enumerate(((member_row1, 12), (member_row2, 6)), start=1):
            with app_conn.transaction():
                with app_conn.cursor() as cur:
                    cur.execute(
                        "SELECT notice_id FROM spine.notices "
                        "WHERE tenant_id = %s AND notice_id = %s FOR NO KEY UPDATE",
                        (TENANT, notice_id),
                    )
                    cur.fetchone()
                    cur.execute(
                        "INSERT INTO spine.restore_reach_tasks "
                        "(tenant_id, notice_id, member_ref, reason, high_need, opened_at) "
                        "VALUES (%s, %s, %s, 'dispatch_expired', false, %s) "
                        "RETURNING task_id::text",
                        (TENANT, notice_id, member_ref, now - timedelta(minutes=mins_ago)),
                    )
                    task_id = cur.fetchone()[0]
                    holding = owed.hold(
                        app_conn, cur,
                        tenant_id=TENANT, task_id=task_id, notice_id=notice_id,
                    )
            tasks.append({"slot": idx, "task_id": task_id, "member_ref": member_ref, "holding": holding})

        return {
            "card_id": card_id,
            "notice_id": notice_id,
            "assignment_id": assignment_id,
            "row1": tasks[0],
            "row2": tasks[1],
        }

    def _cleanup_open_fixture(self, fixture: dict, *, close_tasks: tuple[str, ...]) -> None:
        """Close leftover open duties & unacked assignments through real APIs so
        the next scenario starts with a clean 2-row queue for 1 expired notice."""
        for task_id in close_tasks:
            r = self._browser_fetch(
                self.seat2,
                f"/api/console/escalations/{task_id}/resolve",
                method="POST",
                body={"reason": "Scenario teardown closure via real resolve route"},
            )
            self.assertEqual(r["status"], 200, r)
        # Acknowledge any open assignment on this card so Dispatch starts clean.
        disp = self._browser_fetch(self.seat1, "/api/console/dispatch")
        self.assertEqual(disp["status"], 200, disp)
        for a in disp["json"]["assignments"]:
            if a["card_id"] == fixture["card_id"]:
                if a["assignee_ref"] == SEAT1_HANDLE:
                    ack = self._browser_fetch(
                        self.seat1,
                        f"/api/console/assignments/{a['assignment_id']}/acknowledge",
                        method="POST",
                        body={},
                    )
                else:
                    ack = self._browser_fetch(
                        self.seat2,
                        f"/api/console/assignments/{a['assignment_id']}/acknowledge-on-behalf",
                        method="POST",
                        body={"reason": "Scenario teardown closure via real on-behalf route"},
                    )
                self.assertEqual(ack["status"], 200, ack)

    def _browser_fetch(
        self, cdp: _CDPClient, path: str, *, method: str = "GET", body: dict | None = None
    ) -> dict:
        opts = {"method": method, "headers": {"Content-Type": "application/json"}}
        if body is not None:
            opts["body"] = json.dumps(body)
        return cdp.eval_js(
            f"(async () => {{ "
            f"const r = await fetch({json.dumps(path)}, {json.dumps(opts)}); "
            f"const text = await r.text(); "
            f"let parsed = null; try {{ parsed = JSON.parse(text); }} catch {{}} "
            f"return {{ status: r.status, text, json: parsed }}; "
            f"}})()"
        )

    def _reload_and_wait_escalations(self, cdp: _CDPClient, expected_rows: int) -> None:
        cdp.eval_js("window.__jb_before_reload = 1")
        cdp.send("Page.reload")
        cdp.wait_js(
            f"(() => {{ "
            f"if (window.__jb_before_reload !== undefined) return false; "
            f"const sec = document.querySelector('section.escalations'); "
            f"if (!sec) return false; "
            f"const rows = sec.querySelectorAll('.esc'); "
            f"return rows.length === {expected_rows}; "
            f"}})()",
            desc=f"escalations rendered with {expected_rows} row(s)",
        )
        # Also wait for Dispatch panel to materialize.
        cdp.wait_js(
            "window.__jb_before_reload === undefined && document.querySelector('section.dispatch') !== null",
            desc="dispatch materialized",
        )

    def _snapshot_escalations_dom(self, cdp: _CDPClient) -> dict:
        return cdp.eval_js(
            """(() => {
              const sec = document.querySelector('section.escalations');
              const disp = document.querySelector('section.dispatch');
              const heading = sec?.querySelector('.escwhat')?.textContent?.trim() ?? null;
              const rows = [...(sec?.querySelectorAll('.esc') ?? [])].map((row, idx) => {
                const who = row.querySelector('.escwho');
                const why = row.querySelector('.escwhy');
                const meta = row.querySelector('.escmeta:not(.escholder)');
                const holder = row.querySelector('.escholder');
                const input = row.querySelector('input.reasonin');
                const holdBtn = row.querySelector('button.signhold');
                const confirmStep = row.querySelector('.confirmstep');
                const refused = row.querySelector('.refused');
                return {
                  dom_index: idx,
                  is_high: row.classList.contains('high'),
                  kicker: row.querySelector('.esckick')?.textContent?.trim() ?? null,
                  who_id: who?.id ?? null,
                  member_ref: who?.textContent?.trim() ?? null,
                  why: why?.textContent?.trim() ?? null,
                  meta_id: meta?.id ?? null,
                  meta_text: meta?.textContent?.trim() ?? null,
                  holder_text: holder?.textContent?.trim() ?? null,
                  input_id: input?.id ?? null,
                  input_value: input?.value ?? null,
                  hold_btn_id: holdBtn?.id ?? null,
                  hold_btn_disabled: holdBtn ? holdBtn.disabled : null,
                  confirm_open: confirmStep !== null,
                  refused_text: refused?.textContent?.trim() ?? null,
                };
              });
              const liveRegions = [...document.querySelectorAll('[aria-live], [role="status"], [role="alert"]')]
                .map((el) => ({
                  tag: el.tagName,
                  cls: el.className,
                  role: el.getAttribute('role'),
                  aria_live: el.getAttribute('aria-live'),
                  text: el.textContent?.trim() ?? '',
                }));
              const escButtons = [...(sec?.querySelectorAll('button') ?? [])].map((b) => b.textContent?.trim() ?? '');
              const dispButtons = [...(disp?.querySelectorAll('button') ?? [])].map((b) => b.textContent?.trim() ?? '');
              const refreshButtons = [...escButtons, ...dispButtons].filter((t) => /refresh|reload/i.test(t));
              const active = document.activeElement;
              return {
                heading,
                rows,
                live_regions: liveRegions,
                refresh_buttons: refreshButtons,
                active_element: active ? {
                  tag: active.tagName,
                  id: active.id || null,
                  cls: active.className || null,
                  role: active.getAttribute('role'),
                } : null,
              };
            })()"""
        )

    def _measure_layout_and_wrapping(self, cdp: _CDPClient, width: int, height: int) -> dict:
        cdp.set_viewport(width, height)
        time.sleep(0.1)
        return cdp.eval_js(
            """(() => {
              const surface = document.querySelector('.console .surface');
              const room = document.querySelector('.console .room');
              const esc = document.querySelector('.console .escalations');
              const escCard = document.querySelector('.console .escalations .esccard');
              const disp = document.querySelector('.console .dispatch');
              const dispCards = [...document.querySelectorAll('.console .dispatch .esccard')];
              const ov = (el) => el ? Math.max(0, Math.ceil(el.scrollWidth - el.clientWidth)) : null;
              const surfaceRect = surface ? surface.getBoundingClientRect() : null;
              const checkSelector = (sel) => [...document.querySelectorAll(sel)].map((el) => {
                const cs = getComputedStyle(el);
                const r = el.getBoundingClientRect();
                const card = el.closest('.esccard');
                const cr = card ? card.getBoundingClientRect() : surfaceRect;
                return {
                  id: el.id || null,
                  overflow_wrap: cs.overflowWrap,
                  right_clip_px: cr ? Math.max(0, Math.ceil(r.right - cr.right)) : 0,
                  height_px: Math.round(r.height),
                  width_px: Math.round(r.width),
                };
              });
              return {
                viewport: { width: window.innerWidth, height: window.innerHeight },
                doc_overflow_px: Math.max(0, Math.ceil(document.documentElement.scrollWidth - document.documentElement.clientWidth)),
                surface_overflow_px: ov(surface),
                room_overflow_px: ov(room),
                escalations_overflow_px: ov(esc),
                escalations_card_overflow_px: ov(escCard),
                dispatch_overflow_px: ov(disp),
                dispatch_cards_max_overflow_px: dispCards.length ? Math.max(...dispCards.map(ov)) : 0,
                esc_who: checkSelector('.console .escalations .escwho'),
                disp_who: checkSelector('.console .dispatch .escwho'),
                esc_meta_mono: checkSelector('.console .escalations .escmeta .mono'),
                disp_meta_mono: checkSelector('.console .dispatch .escmeta .mono'),
                disp_behalf_label: checkSelector('.console .dispatch .reasonlabel[for^="behalf-"]'),
                esc_signhold_small: checkSelector('.console .escalations .signhold > small'),
                disp_signhold_small: checkSelector('.console .dispatch .signhold > small'),
                esc_confirm_small: checkSelector('.console .escalations .confirmstep > small'),
                disp_confirm_small: checkSelector('.console .dispatch .confirmstep > small'),
              };
            })()"""
        )

    def _passive_visibility_return(self, cdp: _CDPClient, target_id: str, helper_target_id: str) -> dict:
        """Simulate operator leaving Seat 1's tab and passively returning, and
        record every console network request sent during the return."""
        cdp.clear_events()
        self.browser_cdp.send("Target.activateTarget", {"targetId": helper_target_id})
        time.sleep(0.1)
        self.browser_cdp.send("Target.activateTarget", {"targetId": target_id})
        # Also dispatch real visibilitychange + focus on Seat 1's window/document
        # so headless Chrome's static visibilityState definitely fires ConsoleShell's look().
        cdp.eval_js(
            "(() => { "
            "document.dispatchEvent(new Event('visibilitychange')); "
            "window.dispatchEvent(new Event('focus')); "
            "return document.visibilityState; "
            "})()"
        )
        events = cdp.drain_events(0.5)
        urls = [
            ev["params"]["request"]["url"]
            for ev in events
            if ev.get("method") == "Network.requestWillBeSent"
            and "/api/console/" in ev.get("params", {}).get("request", {}).get("url", "")
        ]
        return {
            "console_requests": urls,
            "whoami_count": sum(1 for u in urls if u.endswith("/api/console/session/whoami")),
            "escalations_count": sum(1 for u in urls if u.endswith("/api/console/escalations")),
            "dispatch_count": sum(1 for u in urls if u.endswith("/api/console/dispatch")),
        }

    def _tab_walk_from_top(self, cdp: _CDPClient, max_steps: int = 12) -> list[dict]:
        """Reset focus to document.body and perform real CDP Tab key walks."""
        cdp.eval_js("(() => { if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); document.body.focus(); })()")
        stops = []
        for step in range(1, max_steps + 1):
            cdp.press_key("Tab")
            time.sleep(0.03)
            active = cdp.eval_js(
                "(() => { const a = document.activeElement; return a ? {"
                "tag: a.tagName, id: a.id || null, cls: a.className || null, "
                "role: a.getAttribute('role'), text: (a.textContent || '').trim().slice(0, 80)"
                "} : null; })()"
            )
            stops.append({"step": step, **active})
        return stops

    def _pg_task_and_holder_trace(self, notice_id: str, card_id: str) -> dict:
        app_conn = self._open_app_conn(set_tenant=True)
        with app_conn.cursor() as cur:
            cur.execute(
                "SELECT task_id::text, member_ref, reason, high_need, "
                "opened_at::text, resolved_at::text, resolved_by, resolved_reason "
                "FROM spine.restore_reach_tasks "
                "WHERE tenant_id = %s AND notice_id = %s "
                "ORDER BY opened_at ASC, member_ref",
                (TENANT, notice_id),
            )
            tasks = [
                {
                    "task_id": r[0], "member_ref": r[1], "reason": r[2],
                    "high_need": r[3], "opened_at": r[4], "resolved_at": r[5],
                    "resolved_by": r[6], "resolved_reason": r[7],
                }
                for r in cur.fetchall()
            ]
            cur.execute(
                "SELECT h.holding_id::text, h.task_id::text, h.holder_ref, h.basis, "
                "h.ended_at::text, h.ended_reason, h.from_holding::text, h.ack_deadline::text "
                "FROM spine.last_inch_holders h "
                "JOIN spine.restore_reach_tasks t ON t.tenant_id = h.tenant_id AND t.task_id = h.task_id "
                "WHERE h.tenant_id = %s AND t.notice_id = %s "
                "ORDER BY t.opened_at ASC, h.assigned_at ASC",
                (TENANT, notice_id),
            )
            holders = [
                {
                    "holding_id": r[0], "task_id": r[1], "holder_ref": r[2], "basis": r[3],
                    "ended_at": r[4], "ended_reason": r[5], "from_holding": r[6], "ack_deadline": r[7],
                }
                for r in cur.fetchall()
            ]
            cur.execute(
                "SELECT literal, payload FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY created_at ASC, staging_seq ASC",
                (TENANT, card_id),
            )
            staged = [{"literal": r[0], "payload": r[1]} for r in cur.fetchall()]
            cur.execute(
                "SELECT assignment_id::text, state, assignee_ref, assigned_by, acknowledged_by "
                "FROM spine.assignment_states "
                "WHERE tenant_id = %s AND card_id = %s "
                "ORDER BY assigned_at ASC, assignment_id ASC",
                (TENANT, card_id),
            )
            assignments = [
                {
                    "assignment_id": r[0], "state": r[1], "assignee_ref": r[2],
                    "assigned_by": r[3], "acknowledged_by": r[4],
                }
                for r in cur.fetchall()
            ]
        return {
            "restore_reach_tasks": tasks,
            "last_inch_holders": holders,
            "event_staging": staged,
            "assignment_states": assignments,
        }

    # ── Tests ───────────────────────────────────────────────────────────────

    def test_01_runtime_stack_rls_and_zero_ai_delivery_invariants(self) -> None:
        """Verify 177/177 migrations, spine_app non-superuser/nobypassrls,
        FORCE RLS on all non-global tables, unset-tenant fail-closed check,
        zero AI/delivery rows, isolated Chrome 159 contexts, and fictional PII."""
        # 1. Verify all 64-char fictional refs are unbroken and zero non-fictional PII.
        for ref in ALL_LONG_REFS:
            self.assertEqual(len(ref), 64, f"expected 64-char ref, got {len(ref)}: {ref!r}")
            self.assertNotIn(" ", ref)
            self.assertNotIn("-", ref)
            self.assertEqual(non_fictional_pii(ref), [], f"PII hit on {ref!r}")

        # 2. Verify 177/177 migrations and spine_app role attributes.
        with self.owner_conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.schema_migrations")
            mig_count = cur.fetchone()[0]
            self.assertEqual(mig_count, 177)
            self.assertEqual(len(db_util.MIGRATIONS), 177)

            cur.execute(
                "SELECT rolname, rolsuper, rolbypassrls, rolcanlogin "
                "FROM pg_roles WHERE rolname = %s",
                (APP_ROLE,),
            )
            role_row = cur.fetchone()
            self.assertEqual(role_row, ("spine_app", False, False, True))

            # 3. Verify FORCE RLS across ALL non-global tables.
            cur.execute(
                "SELECT format('%I.%I', n.nspname, c.relname), "
                "       c.relrowsecurity, c.relforcerowsecurity "
                "FROM pg_class c "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE c.relkind IN ('r', 'p') "
                "  AND n.nspname NOT IN ('pg_catalog', 'information_schema') "
                "  AND n.nspname NOT LIKE 'pg\\_%' "
                "ORDER BY 1"
            )
            all_tables = cur.fetchall()
            non_global = [(t, rls, force) for t, rls, force in all_tables if t not in GLOBAL_TABLES]
            self.assertGreater(len(non_global), 40)
            missing_rls = [t for t, rls, force in non_global if not (rls and force)]
            self.assertEqual(missing_rls, [], f"non-global tables without FORCE RLS: {missing_rls}")

            # 4. Zero AI runs & zero delivery projections.
            cur.execute("SELECT count(*) FROM spine.ai_runs")
            ai_count = cur.fetchone()[0]
            cur.execute("SELECT count(*) FROM spine.delivery_projections")
            deliv_count = cur.fetchone()[0]
            self.assertEqual(ai_count, 0)
            self.assertEqual(deliv_count, 0)

        # 5. Live unset-tenant fail-closed check as spine_app.
        unset_conn = self._open_app_conn(set_tenant=False)
        with unset_conn.cursor() as cur:
            cur.execute("SELECT current_user")
            self.assertEqual(cur.fetchone()[0], "spine_app")
            cur.execute("SELECT count(*) FROM spine.operators")
            self.assertEqual(cur.fetchone()[0], 0, "unset tenant leaked spine.operators rows under spine_app")
            with self.assertRaises(TenancyContextError):
                assert_session_tenant(cur, TENANT)
        with self.assertRaises(TenancyContextError):
            read_escalations(unset_conn, tenant_id=TENANT)

        # 6. Verify Chrome 159 and two separate isolated operator browser contexts.
        self.assertIn("159.", self.chrome_version)
        who1 = self._browser_fetch(self.seat1, "/api/console/session/whoami")
        who2 = self._browser_fetch(self.seat2, "/api/console/session/whoami")
        self.assertEqual(who1["status"], 200)
        self.assertEqual(who2["status"], 200)
        self.assertEqual(who1["json"]["handle"], SEAT1_HANDLE)
        self.assertEqual(who2["json"]["handle"], SEAT2_HANDLE)

        self.findings["runtime_stack"] = {
            "migrations": mig_count,
            "role": {"name": "spine_app", "rolsuper": False, "rolbypassrls": False, "rolcanlogin": True},
            "non_global_tables_force_rls": len(non_global),
            "unset_tenant_operators_visible": 0,
            "unset_tenant_assert_raised": "TenancyContextError",
            "ai_runs": ai_count,
            "delivery_projections": deliv_count,
            "chrome_version": self.chrome_version,
            "seat1_handle": who1["json"]["handle"],
            "seat2_handle": who2["json"]["handle"],
        }

    def test_02_order_a_seat1_types_row1_seat2_resolves_row2(self) -> None:
        """Row Order A: Seat 1 starts an unsent reason on Row 1 while Seat 2
        resolves Row 2 on the same dispatch_expired notice."""
        fx = self._create_expired_notice_fixture(member_row1=MEMBER_A1, member_row2=MEMBER_A2)
        t1 = fx["row1"]["task_id"]
        t2 = fx["row2"]["task_id"]
        try:
            # Seat 1 loads /console and verifies both ordinary duties at 320x568 and 1280x900.
            self._reload_and_wait_escalations(self.seat1, expected_rows=2)
            wrap_320 = self._measure_layout_and_wrapping(self.seat1, 320, 568)
            wrap_1280 = self._measure_layout_and_wrapping(self.seat1, 1280, 900)
            self.assertEqual(wrap_320["escalations_overflow_px"], 0)
            self.assertEqual(wrap_320["escalations_card_overflow_px"], 0)
            self.assertEqual(wrap_320["surface_overflow_px"], 0)
            self.assertEqual(wrap_1280["surface_overflow_px"], 0)

            dom_initial = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual(dom_initial["heading"], "2 unreached · a named human is owed")
            self.assertEqual([r["member_ref"] for r in dom_initial["rows"]], [MEMBER_A1, MEMBER_A2])
            self.assertEqual([r["input_id"] for r in dom_initial["rows"]], [f"walk-{t1}", f"walk-{t2}"])
            self.assertEqual([r["hold_btn_id"] for r in dom_initial["rows"]], [f"close-{t1}", f"close-{t2}"])
            self.assertEqual([r["is_high"] for r in dom_initial["rows"]], [False, False])
            self.assertEqual([r["why"] for r in dom_initial["rows"]], [EXPECTED_REASON_COPY, EXPECTED_REASON_COPY])
            self.assertIn(f"follow-up held by you · {SEAT1_HANDLE}", dom_initial["rows"][0]["holder_text"])
            self.assertEqual(dom_initial["refresh_buttons"], [])

            ax_before = {
                "row1_input": self.seat1.ax_node_for_selector(f"#walk-{t1}"),
                "row1_hold": self.seat1.ax_node_for_selector(f"#close-{t1}"),
                "row2_input": self.seat1.ax_node_for_selector(f"#walk-{t2}"),
                "row2_hold": self.seat1.ax_node_for_selector(f"#close-{t2}"),
            }
            self.assertIn(MEMBER_A1, ax_before["row1_input"]["name"])
            self.assertIn(MEMBER_A2, ax_before["row2_input"]["name"])

            # Seat 1 starts typing an unsent reason on Row 1 (do NOT submit).
            draft_a1 = "Called north tower front desk for resident one on Order A"
            self.seat1.focus_selector(f"#walk-{t1}")
            self.seat1.insert_text(draft_a1)
            dom_typed = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual(dom_typed["rows"][0]["input_value"], draft_a1)
            self.assertFalse(dom_typed["rows"][0]["hold_btn_disabled"])
            self.assertTrue(dom_typed["rows"][1]["hold_btn_disabled"])
            self.assertEqual(dom_typed["active_element"]["id"], f"walk-{t1}")

            # Seat 2 resolves Row 2 through the actual supported UI two-press ceremony.
            self._reload_and_wait_escalations(self.seat2, expected_rows=2)
            seat2_reason = "Reached resident two via south desk relay on Order A"
            self.seat2.clear_events()
            self.seat2.focus_selector(f"#walk-{t2}")
            self.seat2.insert_text(seat2_reason)
            self.seat2.press_key("Tab")
            self.assertEqual(
                self.seat2.eval_js("document.activeElement?.id"),
                f"close-{t2}",
            )
            self.seat2.press_key("Enter")
            self.seat2.wait_js(f"document.querySelector('#close-{t2}-confirm') !== null", desc="seat2 confirmstep")
            ax_seat2_confirm = self.seat2.ax_node_for_selector(f"#close-{t2}-confirm")
            self.assertIn(MEMBER_A2, ax_seat2_confirm["name"])
            self.seat2.press_key("Tab")
            self.assertEqual(
                self.seat2.eval_js("document.activeElement?.id"),
                f"close-{t2}-confirm",
            )
            self.seat2.press_key("Enter")
            self.seat2.wait_js(
                "document.querySelectorAll('section.escalations .esc').length === 1",
                desc="seat2 escalations refreshed to 1 row",
            )
            seat2_events = self.seat2.drain_events(0.3)
            resolve_responses = [
                ev["params"]["response"]
                for ev in seat2_events
                if ev.get("method") == "Network.responseReceived"
                and f"/api/console/escalations/{t2}/resolve" in ev["params"]["response"]["url"]
            ]
            self.assertEqual(len(resolve_responses), 1)
            self.assertEqual(resolve_responses[0]["status"], 200)

            # Seat 1 BEFORE reload: passive visibility return + on-panel Refresh check.
            passive = self._passive_visibility_return(
                self.seat1, self.seat1_target_id, self.seat1_helper_target_id
            )
            self.assertGreaterEqual(passive["whoami_count"], 1)
            self.assertEqual(passive["escalations_count"], 0)
            self.assertEqual(passive["dispatch_count"], 0)

            dom_pre_reload = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual(len(dom_pre_reload["rows"]), 2, "stale Row 2 stayed visible pre-reload")
            self.assertEqual(dom_pre_reload["rows"][0]["input_value"], draft_a1)
            self.assertEqual(dom_pre_reload["refresh_buttons"], [])

            # Keyboard check BEFORE reload from Seat 1's #walk-{t1}: Tab -> #close-{t1} -> Enter -> confirmstep for Row 1.
            self.seat1.focus_selector(f"#walk-{t1}")
            self.seat1.press_key("Tab")
            pre_tab_id = self.seat1.eval_js("document.activeElement?.id")
            self.assertEqual(pre_tab_id, f"close-{t1}")
            self.seat1.press_key("Enter")
            self.seat1.wait_js(f"document.querySelector('#close-{t1}-confirm') !== null", desc="pre-reload confirmstep")
            ax_pre_confirm = self.seat1.ax_node_for_selector(f"#close-{t1}-confirm")
            self.assertIn(MEMBER_A1, ax_pre_confirm["name"])
            self.seat1.press_key("Escape")
            self.seat1.wait_js(f"document.querySelector('#close-{t1}-confirm') === null", desc="confirmstep dismissed")
            self.assertEqual(self.seat1.eval_js("document.activeElement?.id"), f"close-{t1}")

            # Seat 1 AFTER normal refresh (Page.reload()) + real CDP Tab walk.
            self._reload_and_wait_escalations(self.seat1, expected_rows=1)
            dom_post_reload = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual(dom_post_reload["heading"], "1 unreached · a named human is owed")
            self.assertEqual([r["member_ref"] for r in dom_post_reload["rows"]], [MEMBER_A1])
            self.assertEqual(dom_post_reload["rows"][0]["input_id"], f"walk-{t1}")
            self.assertEqual(dom_post_reload["rows"][0]["input_value"], "", "in-memory draft lost on Page.reload()")
            self.assertTrue(dom_post_reload["rows"][0]["hold_btn_disabled"])

            tab_stops_empty = self._tab_walk_from_top(self.seat1, max_steps=10)
            tab_ids_empty = [s["id"] for s in tab_stops_empty]
            self.assertIn(f"walk-{t1}", tab_ids_empty)
            self.assertNotIn(f"close-{t1}", tab_ids_empty, "disabled hold button skipped when draft wiped on reload")

            # Now type a fresh reason on remaining Row 1 (do NOT submit) and verify Tab -> Enter confirmstep target.
            self.seat1.focus_selector(f"#walk-{t1}")
            self.seat1.insert_text("Re-typed reason after reload for resident one")
            self.seat1.press_key("Tab")
            post_tab_id = self.seat1.eval_js("document.activeElement?.id")
            self.assertEqual(post_tab_id, f"close-{t1}")
            self.seat1.press_key("Enter")
            self.seat1.wait_js(f"document.querySelector('#close-{t1}-confirm') !== null", desc="post-reload confirmstep")
            ax_post_confirm = self.seat1.ax_node_for_selector(f"#close-{t1}-confirm")
            self.assertIn(MEMBER_A1, ax_post_confirm["name"])
            self.seat1.press_key("Escape")
            self.seat1.wait_js(f"document.querySelector('#close-{t1}-confirm') === null", desc="post-reload confirm dismissed")

            # 4-way trace against PG18 + HTTP reads.
            pg_trace = self._pg_task_and_holder_trace(fx["notice_id"], fx["card_id"])
            t1_db = next(r for r in pg_trace["restore_reach_tasks"] if r["task_id"] == t1)
            t2_db = next(r for r in pg_trace["restore_reach_tasks"] if r["task_id"] == t2)
            self.assertIsNone(t1_db["resolved_at"])
            self.assertIsNotNone(t2_db["resolved_at"])
            self.assertEqual(t2_db["resolved_by"], SEAT2_HANDLE)
            self.assertEqual(t2_db["resolved_reason"], seat2_reason)

            resolved_seals = [e for e in pg_trace["event_staging"] if e["literal"] == "restore_reach.resolved"]
            self.assertEqual(len(resolved_seals), 1)
            self.assertEqual(resolved_seals[0]["payload"]["task_id"], t2)
            self.assertEqual(resolved_seals[0]["payload"]["_actor"], {"type": "human", "ref": SEAT2_HANDLE})

            disp_after = self._browser_fetch(self.seat1, "/api/console/dispatch")["json"]
            esc_after = self._browser_fetch(self.seat1, "/api/console/escalations")["json"]
            self.assertEqual([e["task_id"] for e in esc_after["escalations"]], [t1])
            self.assertEqual([f["task_id"] for f in disp_after["follow_ups"]], [t1])

            self.findings["scenarios"]["order_a"] = {
                "fixture": {"card_id": fx["card_id"], "notice_id": fx["notice_id"], "row1_task": t1, "row2_task": t2},
                "wrap_320": wrap_320,
                "wrap_1280": wrap_1280,
                "ax_before": ax_before,
                "passive_return": passive,
                "pre_reload_rows": len(dom_pre_reload["rows"]),
                "pre_reload_row1_draft_kept": dom_pre_reload["rows"][0]["input_value"] == draft_a1,
                "pre_reload_next_keyboard_target": {"hold_btn": pre_tab_id, "confirm_ax": ax_pre_confirm},
                "post_reload_rows": [r["member_ref"] for r in dom_post_reload["rows"]],
                "post_reload_row1_draft_wiped": dom_post_reload["rows"][0]["input_value"] == "",
                "post_reload_live_regions": dom_post_reload["live_regions"],
                "post_reload_tab_ids_when_empty": tab_ids_empty,
                "post_reload_next_keyboard_target_after_retype": {"hold_btn": post_tab_id, "confirm_ax": ax_post_confirm},
                "trace_4way": {
                    "selected_task": {"task_id": t2, "member_ref": MEMBER_A2, "seat": SEAT2_HANDLE},
                    "service_result": {
                        "http_status": resolve_responses[0]["status"],
                        "pg_task": t2_db,
                        "event_staging_resolved": resolved_seals,
                    },
                    "effect_on_untouched_row1": {
                        "pg_task": t1_db,
                        "holder_rows": [h for h in pg_trace["last_inch_holders"] if h["task_id"] == t1],
                        "seat1_pre_reload": "stale Row 2 stayed visible; Row 1 draft kept",
                        "seat1_post_reload": "Row 1 stayed slot 0; unsent draft wiped by reload",
                    },
                    "remaining_human_obligation": {
                        "open_escalations": [e["task_id"] for e in esc_after["escalations"]],
                        "open_dispatch_follow_ups": [f["task_id"] for f in disp_after["follow_ups"]],
                        "held_by": esc_after["escalations"][0]["held_by"],
                    },
                },
            }
        finally:
            self._cleanup_open_fixture(fx, close_tasks=(t1,))

    def test_03_order_b_seat1_types_row2_seat2_resolves_row1(self) -> None:
        """Row Order B (symmetric): Seat 1 starts an unsent reason on Row 2
        while Seat 2 resolves Row 1 on the same dispatch_expired notice."""
        fx = self._create_expired_notice_fixture(member_row1=MEMBER_B1, member_row2=MEMBER_B2)
        t1 = fx["row1"]["task_id"]
        t2 = fx["row2"]["task_id"]
        try:
            self._reload_and_wait_escalations(self.seat1, expected_rows=2)
            dom_initial = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual([r["member_ref"] for r in dom_initial["rows"]], [MEMBER_B1, MEMBER_B2])
            self.assertEqual([r["dom_index"] for r in dom_initial["rows"]], [0, 1])

            # Seat 1 focuses Row 2 (#walk-{t2}) and types an unsent reason (do NOT submit).
            draft_b2 = "Left relay note at south hall front desk for resident four on Order B"
            self.seat1.focus_selector(f"#walk-{t2}")
            self.seat1.insert_text(draft_b2)
            dom_typed = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual(dom_typed["rows"][1]["input_value"], draft_b2)
            self.assertTrue(dom_typed["rows"][0]["hold_btn_disabled"])
            self.assertFalse(dom_typed["rows"][1]["hold_btn_disabled"])

            # Seat 2 resolves Row 1 (#walk-{t1}) through the actual UI ceremony.
            self._reload_and_wait_escalations(self.seat2, expected_rows=2)
            seat2_reason = "Reached resident three directly at north annex on Order B"
            self.seat2.clear_events()
            self.seat2.focus_selector(f"#walk-{t1}")
            self.seat2.insert_text(seat2_reason)
            self.seat2.press_key("Tab")
            self.assertEqual(self.seat2.eval_js("document.activeElement?.id"), f"close-{t1}")
            self.seat2.press_key("Enter")
            self.seat2.wait_js(f"document.querySelector('#close-{t1}-confirm') !== null", desc="order B seat2 confirm")
            self.seat2.press_key("Tab")
            self.assertEqual(self.seat2.eval_js("document.activeElement?.id"), f"close-{t1}-confirm")
            self.seat2.press_key("Enter")
            self.seat2.wait_js(
                "document.querySelectorAll('section.escalations .esc').length === 1",
                desc="order B seat2 escalations refreshed to 1 row",
            )
            seat2_events = self.seat2.drain_events(0.3)
            resolve_responses = [
                ev["params"]["response"]
                for ev in seat2_events
                if ev.get("method") == "Network.responseReceived"
                and f"/api/console/escalations/{t1}/resolve" in ev["params"]["response"]["url"]
            ]
            self.assertEqual(len(resolve_responses), 1)
            self.assertEqual(resolve_responses[0]["status"], 200)

            # Seat 1 BEFORE reload: passive return does not refresh /escalations.
            passive = self._passive_visibility_return(
                self.seat1, self.seat1_target_id, self.seat1_helper_target_id
            )
            self.assertGreaterEqual(passive["whoami_count"], 1)
            self.assertEqual(passive["escalations_count"], 0)

            dom_pre_reload = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual([r["member_ref"] for r in dom_pre_reload["rows"]], [MEMBER_B1, MEMBER_B2])
            self.assertEqual(dom_pre_reload["rows"][1]["input_value"], draft_b2)
            # Pre-reload keyboard check from Row 2 input still addresses Row 2 (#close-{t2}).
            self.seat1.focus_selector(f"#walk-{t2}")
            self.seat1.press_key("Tab")
            pre_tab_id = self.seat1.eval_js("document.activeElement?.id")
            self.assertEqual(pre_tab_id, f"close-{t2}")
            self.seat1.press_key("Enter")
            self.seat1.wait_js(f"document.querySelector('#close-{t2}-confirm') !== null", desc="order B pre-reload confirm")
            ax_pre_confirm = self.seat1.ax_node_for_selector(f"#close-{t2}-confirm")
            self.assertIn(MEMBER_B2, ax_pre_confirm["name"])
            self.seat1.press_key("Escape")
            self.seat1.wait_js(f"document.querySelector('#close-{t2}-confirm') === null", desc="order B pre-reload dismiss")

            # Seat 1 AFTER normal refresh (Page.reload()): Row 2 shifts into slot 0!
            self._reload_and_wait_escalations(self.seat1, expected_rows=1)
            dom_post_reload = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual(dom_post_reload["heading"], "1 unreached · a named human is owed")
            self.assertEqual(len(dom_post_reload["rows"]), 1)
            shifted_row = dom_post_reload["rows"][0]
            self.assertEqual(shifted_row["dom_index"], 0, "Row 2 shifted into DOM slot 0")
            self.assertEqual(shifted_row["member_ref"], MEMBER_B2)
            self.assertEqual(shifted_row["input_id"], f"walk-{t2}", "task-keyed ID survived slot shift")
            self.assertEqual(shifted_row["hold_btn_id"], f"close-{t2}")
            self.assertEqual(shifted_row["input_value"], "", "unsent draft wiped on Page.reload()")
            self.assertTrue(shifted_row["hold_btn_disabled"])

            ax_post_input = self.seat1.ax_node_for_selector(f"#walk-{t2}")
            self.assertIn(MEMBER_B2, ax_post_input["name"])
            self.assertNotIn(MEMBER_B1, ax_post_input["name"])

            tab_stops_empty = self._tab_walk_from_top(self.seat1, max_steps=10)
            tab_ids_empty = [s["id"] for s in tab_stops_empty]
            self.assertIn(f"walk-{t2}", tab_ids_empty)
            self.assertNotIn(f"close-{t2}", tab_ids_empty)

            # Re-type reason into shifted slot 0 (#walk-{t2}) and verify Tab -> Enter confirms MEMBER_B2 (task2).
            self.seat1.focus_selector(f"#walk-{t2}")
            self.seat1.insert_text("Re-typed reason after reload for resident four")
            self.seat1.press_key("Tab")
            post_tab_id = self.seat1.eval_js("document.activeElement?.id")
            self.assertEqual(post_tab_id, f"close-{t2}")
            self.seat1.press_key("Enter")
            self.seat1.wait_js(f"document.querySelector('#close-{t2}-confirm') !== null", desc="order B post-reload confirm")
            ax_post_confirm = self.seat1.ax_node_for_selector(f"#close-{t2}-confirm")
            self.assertIn(MEMBER_B2, ax_post_confirm["name"])
            self.seat1.press_key("Escape")
            self.seat1.wait_js(f"document.querySelector('#close-{t2}-confirm') === null", desc="order B post-reload dismiss")

            pg_trace = self._pg_task_and_holder_trace(fx["notice_id"], fx["card_id"])
            t1_db = next(r for r in pg_trace["restore_reach_tasks"] if r["task_id"] == t1)
            t2_db = next(r for r in pg_trace["restore_reach_tasks"] if r["task_id"] == t2)
            self.assertIsNotNone(t1_db["resolved_at"])
            self.assertEqual(t1_db["resolved_by"], SEAT2_HANDLE)
            self.assertIsNone(t2_db["resolved_at"])
            resolved_seals = [e for e in pg_trace["event_staging"] if e["literal"] == "restore_reach.resolved"]
            self.assertEqual(len(resolved_seals), 1)
            self.assertEqual(resolved_seals[0]["payload"]["task_id"], t1)

            esc_after = self._browser_fetch(self.seat1, "/api/console/escalations")["json"]
            disp_after = self._browser_fetch(self.seat1, "/api/console/dispatch")["json"]
            self.assertEqual([e["task_id"] for e in esc_after["escalations"]], [t2])
            self.assertEqual([f["task_id"] for f in disp_after["follow_ups"]], [t2])

            self.findings["scenarios"]["order_b"] = {
                "fixture": {"card_id": fx["card_id"], "notice_id": fx["notice_id"], "row1_task": t1, "row2_task": t2},
                "passive_return": passive,
                "pre_reload_rows": [r["member_ref"] for r in dom_pre_reload["rows"]],
                "pre_reload_row2_draft_kept": dom_pre_reload["rows"][1]["input_value"] == draft_b2,
                "pre_reload_next_keyboard_target": {"hold_btn": pre_tab_id, "confirm_ax": ax_pre_confirm},
                "post_reload_row2_shifted_to_slot_0": shifted_row["dom_index"] == 0 and shifted_row["member_ref"] == MEMBER_B2,
                "post_reload_task_keyed_ids_preserved": shifted_row["input_id"] == f"walk-{t2}",
                "post_reload_row2_draft_wiped": shifted_row["input_value"] == "",
                "post_reload_ax_input": ax_post_input,
                "post_reload_tab_ids_when_empty": tab_ids_empty,
                "post_reload_next_keyboard_target_after_retype": {"hold_btn": post_tab_id, "confirm_ax": ax_post_confirm},
                "trace_4way": {
                    "selected_task": {"task_id": t1, "member_ref": MEMBER_B1, "seat": SEAT2_HANDLE},
                    "service_result": {
                        "http_status": resolve_responses[0]["status"],
                        "pg_task": t1_db,
                        "event_staging_resolved": resolved_seals,
                    },
                    "effect_on_untouched_row2": {
                        "pg_task": t2_db,
                        "holder_rows": [h for h in pg_trace["last_inch_holders"] if h["task_id"] == t2],
                        "seat1_pre_reload": "stale Row 1 stayed slot 0; Row 2 draft kept in slot 1",
                        "seat1_post_reload": "Row 2 shifted into slot 0 with task-keyed IDs; unsent draft wiped by reload",
                    },
                    "remaining_human_obligation": {
                        "open_escalations": [e["task_id"] for e in esc_after["escalations"]],
                        "open_dispatch_follow_ups": [f["task_id"] for f in disp_after["follow_ups"]],
                        "held_by": esc_after["escalations"][0]["held_by"],
                    },
                },
            }
        finally:
            self._cleanup_open_fixture(fx, close_tasks=(t2,))

    def test_04_transfer_reassign_and_a11y_long_refs_at_320_and_1280(self) -> None:
        """Verify per-duty transfer absence, exercise supported card-assignment
        reassign in Seat 2 while Seat 1 holds an unsent reason on Row 1, and
        verify AXTree names, focus, distinguishability, and post-#4034 wrapping
        at 320x568 and 1280x900."""
        fx = self._create_expired_notice_fixture(member_row1=MEMBER_C1, member_row2=MEMBER_C2)
        t1 = fx["row1"]["task_id"]
        t2 = fx["row2"]["task_id"]
        aid1 = fx["assignment_id"]
        try:
            # 1. Verify OpenAPI routes: ZERO per-duty transfer/take-over route exists on d32a9ca9.
            status, openapi = _http_json(f"{self.base_url}/openapi.json")
            self.assertEqual(status, 200)
            esc_paths = sorted(p for p in openapi["paths"] if "/escalations" in p)
            self.assertEqual(
                esc_paths,
                ["/api/console/escalations", "/api/console/escalations/{task_id}/resolve"],
            )
            assign_paths = sorted(p for p in openapi["paths"] if "/assignments" in p)
            self.assertIn("/api/console/assignments/{assignment_id}/reassign", assign_paths)
            self.findings["unsupported_paths"].append(
                {
                    "path": "Per-duty restore_reach_tasks / last_inch_holders transfer, reassign, take-over, or acknowledge",
                    "evidence": {
                        "openapi_escalation_paths": esc_paths,
                        "schema_note": "0152 CHECK admits ended_reason IN ('named','holder_left','taken_over','duty_moved'), but 0152:19-21 states nothing writes taken_over/duty_moved/acked_*; owed.py only writes 'named'/'holder_left'.",
                        "ui_note": "Escalations.tsx offers only ResolveAct + read-only HolderLine; Dispatch.tsx FollowUpRow offers zero buttons/inputs ('closed from the escalations list').",
                    },
                }
            )

            # 2. Load both seats and verify FollowUpRow has zero interactive controls.
            self._reload_and_wait_escalations(self.seat1, expected_rows=2)
            self._reload_and_wait_escalations(self.seat2, expected_rows=2)
            followup_controls = self.seat2.eval_js(
                "(() => { "
                "const cards = [...document.querySelectorAll('section.dispatch .esccard')]; "
                "const fu = cards.find((c) => /follow-up/i.test(c.querySelector('.escwhat')?.textContent || '')); "
                "if (!fu) return null; "
                "return { "
                "  heading: fu.querySelector('.escwhat')?.textContent?.trim(), "
                "  interactive_count: fu.querySelectorAll('button, input, select, textarea, a').length, "
                "  rows: [...fu.querySelectorAll('.esc')].map((r) => ({ "
                "    kicker: r.querySelector('.esckick')?.textContent?.trim(), "
                "    who: r.querySelector('.escwho')?.textContent?.trim(), "
                "    meta: r.querySelector('.escmeta')?.textContent?.trim(), "
                "  })), "
                "}; })()"
            )
            self.assertIsNotNone(followup_controls)
            self.assertEqual(followup_controls["interactive_count"], 0)
            # Both follow-ups on the same expired notice render the identical card_id in .escwho.
            self.assertEqual(followup_controls["rows"][0]["who"], fx["card_id"])
            self.assertEqual(followup_controls["rows"][1]["who"], fx["card_id"])

            # 3. Seat 1 types an unsent reason on Row 1 and opens confirmstep briefly
            #    at 320x568 and 1280x900 to audit AXTree + post-#4034 wrapping/overflow.
            draft_c1 = "Holding unsent reason on Row 1 while Seat 2 reassigns card"
            self.seat1.focus_selector(f"#walk-{t1}")
            self.seat1.insert_text(draft_c1)
            self.seat1.press_key("Tab")
            self.seat1.press_key("Enter")
            self.seat1.wait_js(f"document.querySelector('#close-{t1}-confirm') !== null", desc="seat1 confirmstep for a11y audit")

            # Also open Seat 2's Dispatch ReassignAct confirmstep after filling fields to audit
            # Dispatch wrapping on .reasonlabel[for^="behalf-"], .signhold > small, .confirmstep > small.
            reassign_reason = "Passing card handoff to west tower coordinator for shift coverage"
            self.seat2.focus_selector(f"#reseat-{aid1}")
            self.seat2.insert_text(SEAT3_HANDLE)
            self.seat2.focus_selector(f"#rewhy-{aid1}")
            self.seat2.insert_text(reassign_reason)
            self.seat2.press_key("Tab")
            self.assertEqual(self.seat2.eval_js("document.activeElement?.id"), f"reassign-hold-{aid1}")
            self.seat2.press_key("Enter")
            self.seat2.wait_js(f"document.querySelector('#reassign-hold-{aid1}-confirm') !== null", desc="seat2 reassign confirmstep")

            # Audit wrapping and 0px overflow on BOTH Seat 1 and Seat 2 at 320x568 and 1280x900.
            seat1_wrap_320 = self._measure_layout_and_wrapping(self.seat1, 320, 568)
            seat1_wrap_1280 = self._measure_layout_and_wrapping(self.seat1, 1280, 900)
            seat2_wrap_320 = self._measure_layout_and_wrapping(self.seat2, 320, 568)
            seat2_wrap_1280 = self._measure_layout_and_wrapping(self.seat2, 1280, 900)

            for label, m in (
                ("seat1@320", seat1_wrap_320),
                ("seat1@1280", seat1_wrap_1280),
                ("seat2@320", seat2_wrap_320),
                ("seat2@1280", seat2_wrap_1280),
            ):
                self.assertEqual(m["surface_overflow_px"], 0, f"{label}: {m}")
                self.assertEqual(m["escalations_overflow_px"], 0, f"{label}: {m}")
                self.assertEqual(m["escalations_card_overflow_px"], 0, f"{label}: {m}")
                self.assertEqual(m["dispatch_overflow_px"], 0, f"{label}: {m}")
                self.assertEqual(m["dispatch_cards_max_overflow_px"], 0, f"{label}: {m}")

            # Verify post-#4034 CSS `overflow-wrap: anywhere` on every covered selector.
            self.assertTrue(all(x["overflow_wrap"] == "anywhere" for x in seat1_wrap_320["esc_who"]))
            self.assertTrue(all(x["overflow_wrap"] == "anywhere" for x in seat1_wrap_320["esc_meta_mono"]))
            self.assertTrue(all(x["overflow_wrap"] == "anywhere" for x in seat1_wrap_320["esc_signhold_small"]))
            self.assertTrue(all(x["overflow_wrap"] == "anywhere" for x in seat1_wrap_320["esc_confirm_small"]))
            self.assertTrue(len(seat1_wrap_320["esc_confirm_small"]) >= 1)
            self.assertTrue(all(x["overflow_wrap"] == "anywhere" for x in seat2_wrap_320["disp_who"]))
            self.assertTrue(all(x["overflow_wrap"] == "anywhere" for x in seat2_wrap_320["disp_meta_mono"]))
            self.assertTrue(all(x["overflow_wrap"] == "anywhere" for x in seat2_wrap_320["disp_behalf_label"]))
            self.assertTrue(len(seat2_wrap_320["disp_behalf_label"]) >= 1)
            self.assertTrue(all(x["overflow_wrap"] == "anywhere" for x in seat2_wrap_320["disp_signhold_small"]))
            self.assertTrue(all(x["overflow_wrap"] == "anywhere" for x in seat2_wrap_320["disp_confirm_small"]))
            self.assertTrue(len(seat2_wrap_320["disp_confirm_small"]) >= 1)

            # Audit CDP AXTree names & descriptions on Escalations & Dispatch controls.
            ax_audit = {
                "esc_row1_input": self.seat1.ax_node_for_selector(f"#walk-{t1}"),
                "esc_row2_input": self.seat1.ax_node_for_selector(f"#walk-{t2}"),
                "esc_row1_signhold": self.seat1.ax_node_for_selector(f"#close-{t1}"),
                "esc_row2_signhold": self.seat1.ax_node_for_selector(f"#close-{t2}"),
                "esc_row1_confirm_group": self.seat1.ax_node_for_selector(f"#close-{t1}-confirm").copy(),
                "esc_row1_confirm_region": self.seat1.ax_node_for_selector(".escalations .confirmstep"),
                "esc_row1_cancel_btn": self.seat1.ax_node_for_selector(".escalations .confirmstep button.quiet"),
                "disp_behalf_input": self.seat2.ax_node_for_selector(f"#behalf-{aid1}"),
                "disp_behalf_hold": self.seat2.ax_node_for_selector(f"#behalf-hold-{aid1}"),
                "disp_reassign_seat_input": self.seat2.ax_node_for_selector(f"#reseat-{aid1}"),
                "disp_reassign_why_input": self.seat2.ax_node_for_selector(f"#rewhy-{aid1}"),
                "disp_reassign_hold": self.seat2.ax_node_for_selector(f"#reassign-hold-{aid1}"),
                "disp_reassign_confirm": self.seat2.ax_node_for_selector(f"#reassign-hold-{aid1}-confirm"),
            }
            # Verify distinguishability between the two rows on the SAME expired notice:
            self.assertNotEqual(ax_audit["esc_row1_input"]["name"], ax_audit["esc_row2_input"]["name"])
            self.assertNotEqual(ax_audit["esc_row1_signhold"]["name"], ax_audit["esc_row2_signhold"]["name"])
            self.assertIn(MEMBER_C1, ax_audit["esc_row1_input"]["name"])
            self.assertIn(MEMBER_C2, ax_audit["esc_row2_input"]["name"])
            self.assertIn(MEMBER_C1, ax_audit["esc_row1_confirm_region"]["name"])
            # Cancel button carries only generic "Cancel" (not member-scoped).
            self.assertEqual(ax_audit["esc_row1_cancel_btn"]["name"], "Cancel")
            # `aria-describedby` carries notice owner + urgency + waiting age (NOT holder_ref, NOT notice_id/task_id).
            self.assertIn(OWNER_REF, ax_audit["esc_row1_input"]["description"])
            self.assertNotIn(SEAT1_HANDLE, ax_audit["esc_row1_input"]["description"])
            self.assertNotIn(fx["notice_id"], ax_audit["esc_row1_input"]["description"])
            # Dispatch controls name the card_id + their label.
            self.assertIn(fx["card_id"], ax_audit["disp_behalf_input"]["name"])
            self.assertIn(SEAT1_HANDLE, ax_audit["disp_behalf_input"]["name"])
            self.assertIn(fx["card_id"], ax_audit["disp_reassign_confirm"]["name"])

            # Dismiss Seat 1's confirmstep so Seat 1 stays holding its unsent reason on Row 1.
            self.seat1.press_key("Escape")
            self.seat1.wait_js(f"document.querySelector('#close-{t1}-confirm') === null", desc="dismiss seat1 confirm")
            self.seat1.focus_selector(f"#walk-{t1}")

            # 4. Seat 2 commits POST /api/console/assignments/{aid1}/reassign via confirmstep!
            self.seat2.clear_events()
            self.seat2.focus_selector(f"#reassign-hold-{aid1}-confirm")
            self.seat2.press_key("Enter")
            self.seat2.wait_js(
                f"document.querySelector('section.dispatch')?.textContent?.includes({json.dumps(SEAT3_HANDLE)}) === true",
                desc="seat2 dispatch shows reassigned seat3",
            )
            seat2_events = self.seat2.drain_events(0.3)
            reassign_resps = [
                ev["params"]["response"]
                for ev in seat2_events
                if ev.get("method") == "Network.responseReceived"
                and f"/api/console/assignments/{aid1}/reassign" in ev["params"]["response"]["url"]
            ]
            self.assertEqual(len(reassign_resps), 1)
            self.assertEqual(reassign_resps[0]["status"], 200)

            # Check PG18 immediately after card reassignment:
            pg_after_reassign = self._pg_task_and_holder_trace(fx["notice_id"], fx["card_id"])
            old_a = next(a for a in pg_after_reassign["assignment_states"] if a["assignment_id"] == aid1)
            new_as = [a for a in pg_after_reassign["assignment_states"] if a["assignment_id"] != aid1]
            self.assertEqual(old_a["state"], "reassigned")
            self.assertEqual(len(new_as), 1)
            self.assertEqual(new_as[0]["state"], "assigned")
            self.assertEqual(new_as[0]["assignee_ref"], SEAT3_HANDLE)
            staged_literals = [e["literal"] for e in pg_after_reassign["event_staging"]]
            self.assertIn("assign.reassigned", staged_literals)
            self.assertEqual(staged_literals.count("assign.assigned"), 2)

            # BOTH duties' last_inch_holders rows are UNTOUCHED by card reassignment!
            live_holders_after = [h for h in pg_after_reassign["last_inch_holders"] if h["ended_at"] is None]
            self.assertEqual(len(live_holders_after), 2)
            for h in live_holders_after:
                self.assertEqual(h["holder_ref"], SEAT1_HANDLE)
                self.assertEqual(h["basis"], "card_assignee")
                self.assertIsNone(h["ended_reason"])

            # Even running real `owed.hold_unheld()` while SEAT1_HANDLE remains active
            # does NOT transfer either duty to SEAT3_HANDLE because SEAT_HOLDS is still TRUE!
            app_conn = self._open_app_conn(set_tenant=True)
            owed.hold_unheld(app_conn, tenant_id=TENANT, notice_id=fx["notice_id"])
            pg_after_hold_unheld = self._pg_task_and_holder_trace(fx["notice_id"], fx["card_id"])
            self.assertEqual(
                len(pg_after_hold_unheld["last_inch_holders"]),
                2,
                "owed.hold_unheld wrote zero new holdings while original seat remained active",
            )
            for h in pg_after_hold_unheld["last_inch_holders"]:
                self.assertEqual(h["holder_ref"], SEAT1_HANDLE)
                self.assertEqual(h["basis"], "card_assignee")
                self.assertIsNone(h["ended_at"])

            # Seat 1 BEFORE reload still holds its unsent draft on Row 1 and stale Dispatch assignment.
            passive = self._passive_visibility_return(
                self.seat1, self.seat1_target_id, self.seat1_helper_target_id
            )
            self.assertEqual(passive["escalations_count"], 0)
            self.assertEqual(passive["dispatch_count"], 0)
            dom_s1_pre = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual(dom_s1_pre["rows"][0]["input_value"], draft_c1)

            # Seat 1 AFTER Page.reload(): draft wiped; split-brain visible on /console!
            # Dispatch `assignments` says card -> SEAT3_HANDLE, while Dispatch `follow_ups`
            # AND Escalations BOTH still say held by SEAT1_HANDLE (basis card_assignee).
            self._reload_and_wait_escalations(self.seat1, expected_rows=2)
            dom_s1_post = self._snapshot_escalations_dom(self.seat1)
            self.assertEqual(dom_s1_post["rows"][0]["input_value"], "")
            self.assertIn(f"follow-up held by you · {SEAT1_HANDLE}", dom_s1_post["rows"][0]["holder_text"])
            self.assertIn(f"follow-up held by you · {SEAT1_HANDLE}", dom_s1_post["rows"][1]["holder_text"])

            disp_api = self._browser_fetch(self.seat1, "/api/console/dispatch")["json"]
            esc_api = self._browser_fetch(self.seat1, "/api/console/escalations")["json"]
            self.assertEqual(len(disp_api["assignments"]), 1)
            self.assertEqual(disp_api["assignments"][0]["assignee_ref"], SEAT3_HANDLE)
            self.assertEqual(len(disp_api["follow_ups"]), 2)
            self.assertEqual([f["held_by"] for f in disp_api["follow_ups"]], [SEAT1_HANDLE, SEAT1_HANDLE])
            self.assertEqual([e["held_by"] for e in esc_api["escalations"]], [SEAT1_HANDLE, SEAT1_HANDLE])
            self.assertEqual(
                [e["holder_basis"] for e in esc_api["escalations"]],
                ["card_assignee", "card_assignee"],
            )

            # Final zero-AI / zero-delivery invariant check.
            with self.owner_conn.cursor() as cur:
                cur.execute("SELECT count(*) FROM spine.ai_runs")
                self.assertEqual(cur.fetchone()[0], 0)
                cur.execute("SELECT count(*) FROM spine.delivery_projections")
                self.assertEqual(cur.fetchone()[0], 0)

            self.findings["scenarios"]["transfer_reassign_and_a11y"] = {
                "fixture": {
                    "card_id": fx["card_id"],
                    "notice_id": fx["notice_id"],
                    "initial_assignment_id": aid1,
                    "new_assignment_id": new_as[0]["assignment_id"],
                    "row1_task": t1,
                    "row2_task": t2,
                },
                "dispatch_follow_up_controls": followup_controls,
                "wrap_320_seat1": seat1_wrap_320,
                "wrap_1280_seat1": seat1_wrap_1280,
                "wrap_320_seat2": seat2_wrap_320,
                "wrap_1280_seat2": seat2_wrap_1280,
                "ax_audit": ax_audit,
                "trace_4way": {
                    "selected_target": {"assignment_id": aid1, "from": SEAT1_HANDLE, "to": SEAT3_HANDLE, "by": SEAT2_HANDLE},
                    "service_result": {
                        "http_status": reassign_resps[0]["status"],
                        "assignment_states": pg_after_reassign["assignment_states"],
                        "event_staging_literals": staged_literals,
                    },
                    "effect_on_duties_and_holders": {
                        "last_inch_holders_after_reassign": pg_after_reassign["last_inch_holders"],
                        "last_inch_holders_after_hold_unheld": pg_after_hold_unheld["last_inch_holders"],
                        "seat1_pre_reload_draft_kept": dom_s1_pre["rows"][0]["input_value"] == draft_c1,
                        "seat1_post_reload_draft_wiped": dom_s1_post["rows"][0]["input_value"] == "",
                        "split_brain_on_console": {
                            "dispatch_assignment_assignee_ref": disp_api["assignments"][0]["assignee_ref"],
                            "dispatch_follow_ups_held_by": [f["held_by"] for f in disp_api["follow_ups"]],
                            "escalations_held_by": [e["held_by"] for e in esc_api["escalations"]],
                            "escalations_holder_basis": [e["holder_basis"] for e in esc_api["escalations"]],
                        },
                    },
                    "remaining_human_obligation": {
                        "open_duties": [t1, t2],
                        "both_still_open_in_pg": all(r["resolved_at"] is None for r in pg_after_hold_unheld["restore_reach_tasks"]),
                        "both_still_held_by_seat1_despite_card_reassignment": True,
                    },
                },
            }
            print("\n=== JOURNEY_B_SECOND_PERSON_FINDINGS_JSON ===")
            print(json.dumps(self.findings, indent=2, sort_keys=True))
            print("=== END_JOURNEY_B_SECOND_PERSON_FINDINGS_JSON ===")
        finally:
            self._cleanup_open_fixture(fx, close_tasks=(t1, t2))


if __name__ == "__main__":
    unittest.main()
