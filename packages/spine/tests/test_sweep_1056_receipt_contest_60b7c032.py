"""Baseline evidence witness for #1056 on main@60b7c0324dfd6428b999f3f0d960d02665078ae0.

Establishes live PostgreSQL 18 (`spine_app` NOSUPERUSER + FORCE RLS + real
migrations + real `worker.beat` / `retention.sweep_retention`), real loopback
FastAPI (`uvicorn`), and headless Chrome 159 CDP baseline behavior for:
  1. Ordered submission of a genuine new ordinary fact immediately BEFORE a
     human answer while the card is in `reopened_for_correction` (live Chrome).
  2. Ordered submission immediately AFTER a human answer (`handling_was_wrong`)
     comparing an older pre-answer tab kept open without reload vs. a deliberate
     new filing after reading the answer, plus fresh zero-storage Chrome return
     and browser Back navigation.
  3. Reopen (`card.reopened` in `_NON_FOLD_BREAKING_ACTS`) vs. a subsequent
     substantive human seat act (`claim.ratified` via `POST /cards/{id}/ratify`)
     breaking `_SAME_IDENTITY_OPEN`, plus un-reopened `closed_not_campus`
     `handling_stands` ("the way your report was handled was right") before vs.
     after answer.
  4. Actual concurrent submission races on PG18 (`threading.Barrier`):
     - Race 1A: unconstrained barrier-synchronized HTTP race between
       `POST /api/console/appeals/{appeal_1}/answer` and `POST /r/{receipt_A}`.
     - Race 1B: explicitly labeled PG18 lock-contention proofs demonstrating
       both complementary serialization winners (never mislabeled as an
       unconstrained race).
     - Race 2: two simultaneous `POST /r/{receipt_A}` submissions with distinct
       ordinary facts on a card with 0 open appeals (`pg_advisory_xact_lock`).
  5. Supported-interface and authority boundaries (forged/foreign 404,
     empty/overlong 422, non-form 415, contested-seat / non-holder 403, lawful
     take-over, and live 240-minute `spine.appeal_clocks` escalation via
     `worker.beat` + `GET /api/console/stale`).

Fictional local fixtures only (`@example.edu`, `+12015550191`..`+12015550199`).
"""
from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
import pathlib
import secrets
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
from unittest import mock
import urllib.parse
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import httpx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import appeal, escalation, retention, worker  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.api.app import app  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PW = "meridian-sandbox"
APP_PW = "spine-app-1056-local"
DEAN, OPS, MORGAN = "dean-rivera", "ops-lead", "case-morgan"
EP_PRIMARY, EP_BACKUP = "+12015550191", "+12015550192"
SESSION_SECRET = "baseline-1056-session-secret-60b7c032"
BOUND = 30.0

# Expected member-facing sentences verified directly against live DOM/HTML.
SAFETY = "If this is an emergency, call 911 or campus safety now."
TITLE = "Report status"
MARK = "DRAFT — not seated"
HELD = "You said this was wrong. A named human holds that."
UNHELD = "You said this was wrong."
NOT_CAMPUS = "Your report is not something the campus can act on."
NOT_CAMPUS_POINTER = "If you think that is wrong, say why in the form below."
REOPENED = "Your report was opened again. We do not know yet what happens next."
NO_NEED = "You do not need to report it again."
D12 = (
    "Anyone with this link can see this page and contest in your name, so "
    "keep it to yourself."
)
REENTERED = (
    "Your report was looked at again. The campus had decided it was not "
    "something the campus can act on, and that decision was wrong. It is "
    "back with the campus, and a person will look at it next. We do not "
    "know yet who will handle it. You do not need to report it again."
)
ANSWER_WRONG = (
    "Answered: the way your report was handled was wrong. The person who "
    "checked what you said found that your report had been handled wrongly."
)
ANSWER_RIGHT = (
    "Answered: the way your report was handled was right. The person who "
    "checked what you said found that your report had been handled correctly."
)
CONTEST_LIST = "Your contests"
CONTEST_LABEL = "What is wrong with how this was handled?"
CONTEST_BUTTON = "Say this is wrong"
RECEIVED_DRAFT = (
    "We have your report. It is with the campus. This page will say what "
    "happens next."
)


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class _FakePagerWire:
    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class _LoopbackUvicornServer:
    """Real FastAPI app served over loopback TCP via uvicorn in a thread."""

    def __init__(self) -> None:
        self.port = _free_port()
        self.base_url = f"http://127.0.0.1:{self.port}"
        config = uvicorn.Config(
            app,
            host="127.0.0.1",
            port=self.port,
            log_level="error",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(target=self._server.run, daemon=True)

    def start(self) -> None:
        self._thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if self._server.started:
                try:
                    with socket.create_connection(("127.0.0.1", self.port), timeout=0.5):
                        return
                except OSError:
                    pass
            time.sleep(0.05)
        raise RuntimeError("uvicorn loopback server failed to start")

    def stop(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10.0)


class _CdpWebSocket:
    """Minimal stdlib RFC-6455 WebSocket client for loopback Chrome CDP."""

    def __init__(self, host: str, port: int, path: str, timeout: float = 20.0) -> None:
        self._sock = socket.create_connection((host, port), timeout=timeout)
        self._sock.settimeout(timeout)
        key = base64.b64encode(secrets.token_bytes(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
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
                raise RuntimeError("CDP WebSocket handshake closed early")
            buf += chunk
        header_block, self._buf = buf.split(b"\r\n\r\n", 1)
        status_line = header_block.split(b"\r\n", 1)[0]
        if b" 101 " not in status_line:
            raise RuntimeError(f"CDP WebSocket handshake failed: {status_line!r}")
        expected = base64.b64encode(
            hashlib.sha1(
                (key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode("ascii")
            ).digest()
        ).decode("ascii")
        if expected.encode("ascii") not in header_block:
            raise RuntimeError("CDP WebSocket Sec-WebSocket-Accept mismatch")

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._sock.recv(max(4096, n - len(self._buf)))
            if not chunk:
                raise RuntimeError("CDP WebSocket closed unexpectedly")
            self._buf += chunk
        out = self._buf[:n]
        self._buf = self._buf[n:]
        return out

    def _send_frame(self, opcode: int, payload: bytes) -> None:
        header = bytearray([0x80 | opcode])
        length = len(payload)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        mask = secrets.token_bytes(4)
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self._sock.sendall(bytes(header) + masked)

    def send_json(self, obj: dict) -> None:
        self._send_frame(0x1, json.dumps(obj).encode("utf-8"))

    def recv_json(self, timeout: float | None = None) -> dict:
        if timeout is not None:
            self._sock.settimeout(timeout)
        fragments: list[bytes] = []
        while True:
            b1, b2 = self._recv_exact(2)
            fin = bool(b1 & 0x80)
            opcode = b1 & 0x0F
            masked = bool(b2 & 0x80)
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            mask = self._recv_exact(4) if masked else b""
            payload = self._recv_exact(length)
            if masked:
                payload = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
            if opcode == 0x9:  # ping
                self._send_frame(0xA, payload)
                continue
            if opcode == 0xA:  # pong
                continue
            if opcode == 0x8:  # close
                raise RuntimeError("CDP WebSocket closed by Chrome")
            fragments.append(payload)
            if fin:
                return json.loads(b"".join(fragments).decode("utf-8"))

    def close(self) -> None:
        try:
            self._send_frame(0x8, b"")
        except OSError:
            pass
        try:
            self._sock.close()
        except OSError:
            pass


class _HeadlessChromeSession:
    """Live headless Chrome 159 CDP session with hardened PGID teardown."""

    def __init__(self) -> None:
        if not os.path.isfile(CHROME_BIN):
            raise RuntimeError(f"Chrome binary not found at {CHROME_BIN}")
        self.profile_dir = tempfile.mkdtemp(prefix="libration-1056-chrome-")
        self._stderr_path = os.path.join(self.profile_dir, "chrome-stderr.log")
        self._stderr_fp = open(self._stderr_path, "wb")
        self.proc = subprocess.Popen(
            [
                CHROME_BIN,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--disable-extensions",
                "--disable-background-networking",
                "--disable-sync",
                "--disable-default-apps",
                "--disable-translate",
                "--disable-component-update",
                "--no-first-run",
                "--no-default-browser-check",
                "--metrics-recording-only",
                "--mute-audio",
                "--remote-debugging-port=0",
                "--remote-allow-origins=*",
                f"--user-data-dir={self.profile_dir}",
                "about:blank",
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=self._stderr_fp,
            preexec_fn=os.setsid,
        )
        self.pgid = self.proc.pid
        self.ws: _CdpWebSocket | None = None
        self._next_id = 0
        self._events: list[dict] = []
        try:
            port, ws_path = self._wait_devtools_port()
            self.ws = _CdpWebSocket("127.0.0.1", port, ws_path, timeout=20.0)
        except BaseException:
            self.close()
            raise

    def _wait_devtools_port(self) -> tuple[int, str]:
        active_file = os.path.join(self.profile_dir, "DevToolsActivePort")
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            if self.proc.poll() is not None:
                raise RuntimeError(
                    f"Chrome exited prematurely with code {self.proc.returncode}"
                )
            if os.path.isfile(active_file):
                raw = pathlib.Path(active_file).read_text(encoding="utf-8").splitlines()
                if len(raw) >= 2 and raw[0].strip().isdigit():
                    return int(raw[0].strip()), raw[1].strip()
            time.sleep(0.05)
        raise RuntimeError("Timed out waiting for Chrome DevToolsActivePort")

    def call(
        self, method: str, params: dict | None = None, *, session_id: str | None = None
    ) -> dict:
        assert self.ws is not None
        self._next_id += 1
        cmd_id = self._next_id
        msg: dict = {"id": cmd_id, "method": method}
        if params is not None:
            msg["params"] = params
        if session_id is not None:
            msg["sessionId"] = session_id
        self.ws.send_json(msg)
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            rem = max(0.1, deadline - time.monotonic())
            resp = self.ws.recv_json(timeout=rem)
            if resp.get("id") == cmd_id:
                if "error" in resp:
                    raise RuntimeError(f"CDP {method} error: {resp['error']}")
                return resp.get("result", {})
            self._events.append(resp)
        raise RuntimeError(f"CDP {method} timed out")

    def wait_event(
        self, method: str, *, session_id: str, timeout: float = 15.0
    ) -> dict:
        assert self.ws is not None
        for idx, ev in enumerate(self._events):
            if ev.get("method") == method and ev.get("sessionId") == session_id:
                return self._events.pop(idx)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            rem = max(0.1, deadline - time.monotonic())
            ev = self.ws.recv_json(timeout=rem)
            if ev.get("method") == method and ev.get("sessionId") == session_id:
                return ev
            self._events.append(ev)
        raise RuntimeError(f"Timed out waiting for CDP event {method}")

    def drain_events(self, session_id: str) -> None:
        self._events = [e for e in self._events if e.get("sessionId") != session_id]

    def new_tab(self) -> tuple[str, str]:
        created = self.call("Target.createTarget", {"url": "about:blank"})
        target_id = created["targetId"]
        attached = self.call(
            "Target.attachToTarget", {"targetId": target_id, "flatten": True}
        )
        session_id = attached["sessionId"]
        self.call("Page.enable", session_id=session_id)
        self.call("Runtime.enable", session_id=session_id)
        self.call("Network.enable", session_id=session_id)
        return target_id, session_id

    def navigate(self, session_id: str, url: str) -> dict:
        self.drain_events(session_id)
        self.call("Page.navigate", {"url": url}, session_id=session_id)
        self.wait_event("Page.loadEventFired", session_id=session_id, timeout=15.0)
        return self.snapshot_dom(session_id)

    def eval_js(self, session_id: str, expr: str):
        res = self.call(
            "Runtime.evaluate",
            {"expression": expr, "returnByValue": True, "awaitPromise": True},
            session_id=session_id,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def snapshot_dom(self, session_id: str) -> dict:
        js = """(() => {
            const form = document.querySelector('form');
            const inputs = form
              ? Array.from(form.querySelectorAll('input')).map(el => ({
                  name: el.name, type: el.type, value: el.value
                }))
              : [];
            const textarea = form ? form.querySelector('textarea#why') : null;
            const button = form ? form.querySelector('button[type="submit"]') : null;
            const listItems = Array.from(document.querySelectorAll('ul[aria-labelledby="contests"] li'))
              .map(li => li.innerText.trim());
            return {
              url: window.location.href,
              title: document.title,
              bodyText: document.body ? document.body.innerText : '',
              html: document.documentElement ? document.documentElement.outerHTML : '',
              hasForm: Boolean(form),
              formMethod: form ? (form.getAttribute('method') || '').toLowerCase() : null,
              formActionAttr: form ? form.getAttribute('action') : null,
              hiddenOrOtherInputs: inputs,
              hasTextareaWhy: Boolean(textarea),
              textareaValue: textarea ? textarea.value : null,
              submitButtonText: button ? button.innerText.trim() : null,
              contestListItems: listItems,
              cookie: document.cookie,
              localStorageLen: window.localStorage ? window.localStorage.length : -1,
              sessionStorageLen: window.sessionStorage ? window.sessionStorage.length : -1,
              historyLen: window.history.length
            };
        })()"""
        return self.eval_js(session_id, js)

    def submit_contest_form(self, session_id: str, words: str) -> dict:
        self.drain_events(session_id)
        filled = self.eval_js(
            session_id,
            f"""(() => {{
                const ta = document.querySelector('form textarea#why');
                const btn = document.querySelector('form button[type="submit"]');
                if (!ta || !btn) return false;
                ta.value = {json.dumps(words)};
                ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
                btn.click();
                return true;
            }})()""",
        )
        if not filled:
            raise RuntimeError("Could not find #why textarea or submit button in DOM")
        self.wait_event("Page.loadEventFired", session_id=session_id, timeout=15.0)
        return self.snapshot_dom(session_id)

    def history_back(self, session_id: str) -> dict:
        self.drain_events(session_id)
        self.eval_js(session_id, "window.history.back(); true")
        self.wait_event("Page.loadEventFired", session_id=session_id, timeout=15.0)
        return self.snapshot_dom(session_id)

    def close(self) -> None:
        if self.ws is not None:
            self.ws.close()
            self.ws = None
        if self._stderr_fp is not None:
            try:
                self._stderr_fp.close()
            except OSError:
                pass
            self._stderr_fp = None
        try:
            os.killpg(self.pgid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        try:
            self.proc.wait(timeout=3.0)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(self.pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            try:
                self.proc.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                pass
        for _ in range(20):
            try:
                os.killpg(self.pgid, 0)
                try:
                    os.killpg(self.pgid, signal.SIGKILL)
                except ProcessLookupError:
                    break
                time.sleep(0.1)
            except ProcessLookupError:
                break
        for _ in range(20):
            if not os.path.exists(self.profile_dir):
                break
            try:
                shutil.rmtree(self.profile_dir)
                break
            except OSError:
                time.sleep(0.1)
        if os.path.exists(self.profile_dir):
            raise RuntimeError(f"Failed to remove Chrome profile dir {self.profile_dir}")


class Sweep1056ReceiptContestBaselineTest(unittest.TestCase):
    """Independent baseline evidence for #1056 on main@60b7c032."""

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

        cls.admin = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.admin.close)
        with cls.admin.cursor() as cur:
            cur.execute(f"ALTER ROLE spine_app LOGIN PASSWORD '{APP_PW}'")
        cls.addClassCleanup(cls._revoke_app_login)

        cls.app_dsn = f"postgresql://spine_app:{APP_PW}@127.0.0.1:{db_util.PORT}/postgres"
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-1056-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls.tsa_dir, True)
        _generate_local_tsa(cls.tsa_dir)

        cls._env = mock.patch.dict(
            os.environ,
            {
                "SPINE_DATABASE_URL": cls.app_dsn,
                "SPINE_TENANT_ID": db_util.TENANT,
                "SPINE_SESSION_SECRET": SESSION_SECRET,
            },
        )
        cls._env.start()
        cls.addClassCleanup(cls._env.stop)

        cls.server = _LoopbackUvicornServer()
        cls.server.start()
        cls.addClassCleanup(cls.server.stop)

    @classmethod
    def _revoke_app_login(cls) -> None:
        try:
            with cls.admin.cursor() as cur:
                cur.execute("ALTER ROLE spine_app NOLOGIN PASSWORD NULL")
        except psycopg.Error:
            pass

    def _app_conn(self, tenant_id: str, *, autocommit: bool = True) -> psycopg.Connection:
        conn = psycopg.connect(self.app_dsn, autocommit=autocommit)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
            who = cur.execute(
                "SELECT current_user, r.rolsuper, r.rolbypassrls "
                "FROM pg_roles r WHERE r.rolname = current_user"
            ).fetchone()
        if not autocommit:
            conn.commit()
        self.assertEqual(who, ("spine_app", False, False))
        return conn

    def _seed_campus(self, tag: str) -> str:
        """Seed a fresh fictional campus (`synthetic=true`) with 3 ordinary operators."""
        tid = str(uuid.uuid4())
        slug = f"fictional-1056-{tag}-{tid[:8]}"
        with self.admin.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
                "VALUES (%s, %s, %s, true)",
                (tid, slug, f"Fictional Campus {tag}"),
            )
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tid,))
            for handle, display in (
                (DEAN, "Dean Rivera (fictional)"),
                (OPS, "Ops Lead (fictional)"),
                (MORGAN, "Case Morgan (fictional)"),
            ):
                cur.execute(
                    "INSERT INTO spine.operators (tenant_id, handle, display_name, "
                    "password_hash) VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')))",
                    (tid, handle, display, PW),
                )
            for handle, role in (
                (DEAN, "approver"),
                (OPS, "on_call"),
                (MORGAN, "approver"),
            ):
                cur.execute(
                    "INSERT INTO spine.operator_roles (tenant_id, handle, role, zone, "
                    "granted_by) VALUES (%s, %s, %s, NULL, 'fixture:1056')",
                    (tid, handle, role),
                )
        os.environ["SPINE_TENANT_ID"] = tid
        r = self._as_operator(
            DEAN,
            "PUT",
            "/api/console/oncall/roster",
            json={
                "primary_ref": DEAN,
                "primary_endpoint": EP_PRIMARY,
                "backup_ref": OPS,
                "backup_endpoint": EP_BACKUP,
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        return tid

    def _establish_retention_policy(self, policy_ref: str, seconds: int = 60) -> dict:
        prop = self._as_operator(
            DEAN,
            "POST",
            "/api/console/retention/policies/proposals",
            json={
                "policy_ref": policy_ref,
                "retention_seconds": seconds,
                "reason": "Fictional baseline retention schedule for 1056.",
                "data_class": "report_content",
            },
        )
        self.assertEqual(prop.status_code, 200, prop.text)
        pdata = prop.json()
        cosign = self._as_operator(
            MORGAN,
            "POST",
            f"/api/console/retention/policies/proposals/{pdata['proposal_id']}/co-sign",
            json={
                "expected_commitment": pdata["action_commitment"],
                "reason": "Fictional second-human co-sign for 1056 baseline.",
            },
        )
        self.assertEqual(cosign.status_code, 200, cosign.text)
        return cosign.json()

    def _http(self) -> httpx.Client:
        c = httpx.Client(base_url=self.server.base_url, timeout=BOUND)
        self.addCleanup(c.close)
        return c

    def _signed_in_client(self, handle: str) -> httpx.Client:
        c = self._http()
        r = c.post("/api/console/session/login", json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def _as_operator(
        self, handle: str, method: str, path: str, *, json: dict | None = None
    ) -> httpx.Response:
        with httpx.Client(base_url=self.server.base_url, timeout=BOUND) as c:
            lr = c.post(
                "/api/console/session/login", json={"handle": handle, "password": PW}
            )
            self.assertEqual(lr.status_code, 200, lr.text)
            return c.request(method, path, json=json)

    def _file_report(self, email: str, text: str) -> dict:
        self.assertFalse(tripwire_hit(text), "fixture report unexpectedly hit tripwire")
        with httpx.Client(base_url=self.server.base_url, timeout=BOUND) as c:
            r = c.post(
                "/api/reports",
                json={"reporter_ref": email, "content_text": text},
            )
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        self.assertEqual(data["disposition"], "admitted", data)
        self.assertIsNotNone(data["receipt"])
        return data

    def _close_not_campus(self, handle: str, card_id: str, reason: str) -> dict:
        r = self._as_operator(
            handle,
            "POST",
            f"/api/console/cards/{card_id}/not-campus",
            json={"reason": reason},
        )
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _reopen_card(self, handle: str, card_id: str, reason: str) -> dict:
        r = self._as_operator(
            handle,
            "POST",
            f"/api/console/cards/{card_id}/reopen",
            json={"reason": reason},
        )
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _answer_appeal(
        self, handle: str, appeal_id: str, outcome: str, reason: str
    ) -> httpx.Response:
        return self._as_operator(
            handle,
            "POST",
            f"/api/console/appeals/{appeal_id}/answer",
            json={"outcome": outcome, "reason": reason},
        )

    def _open_appeals_for(self, handle: str, card_id: str) -> list[dict]:
        r = self._as_operator(handle, "GET", "/api/console/appeals")
        self.assertEqual(r.status_code, 200, r.text)
        return [a for a in r.json()["appeals"] if a["card_id"] == card_id]

    def _q_ro(self, conn: psycopg.Connection, sql: str, *params) -> list[tuple]:
        with conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _wait_pg_after(self, conn: psycopg.Connection, target: datetime) -> None:
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            now_pg = self._q_ro(conn, "SELECT clock_timestamp()")[0][0]
            if now_pg >= target:
                return
            time.sleep(0.05)
        raise AssertionError("PG clock did not reach target timestamp")

    def _external_holds(
        self,
        conn: psycopg.Connection,
        tenant_id: str,
        card_id: str,
        report_id: str,
        person_ref: str,
    ) -> tuple[list[str], list[str], list[str]]:
        with conn.cursor() as cur:
            base, overlay = cur.execute(
                "SELECT base, overlay FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                (tenant_id, card_id),
            ).fetchone()
            return retention._collect_slice_external_holds(
                cur,
                tenant_id=tenant_id,
                card_id=card_id,
                slice_report_ids=[report_id],
                person_ref=person_ref,
                card_base=base,
                card_overlay=overlay,
            )

    def _audit_phrase_absent(
        self, conn: psycopg.Connection, tenant_id: str, phrase: str
    ) -> None:
        in_appeals = self._q_ro(
            conn,
            "SELECT count(*) FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns::text LIKE %s",
            tenant_id,
            f"%{phrase}%",
        )[0][0]
        in_staging = self._q_ro(
            conn,
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND payload::text LIKE %s",
            tenant_id,
            f"%{phrase}%",
        )[0][0]
        in_events = self._q_ro(
            conn,
            "SELECT count(*) FROM spine.events "
            "WHERE tenant_id = %s AND payload::text LIKE %s",
            tenant_id,
            f"%{phrase}%",
        )[0][0]
        self.assertEqual((in_appeals, in_staging, in_events), (0, 0, 0))

    def _snapshot_control_b(
        self, conn: psycopg.Connection, tenant_id: str, card_b: str
    ) -> dict:
        row = self._q_ro(
            conn,
            "SELECT base, overlay, stale_pending, created_at FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            tenant_id,
            card_b,
        )[0]
        appeals_cnt = self._q_ro(
            conn,
            "SELECT count(*) FROM spine.appeals "
            "WHERE tenant_id = %s AND card_id = %s",
            tenant_id,
            card_b,
        )[0][0]
        clocks_cnt = self._q_ro(
            conn,
            "SELECT count(*) FROM spine.appeal_clocks k "
            "JOIN spine.appeals a ON a.tenant_id = k.tenant_id "
            "AND a.appeal_id = k.appeal_id "
            "WHERE k.tenant_id = %s AND a.card_id = %s",
            tenant_id,
            card_b,
        )[0][0]
        esc_cnt = self._q_ro(
            conn,
            "SELECT count(*) FROM spine.escalation_tasks "
            "WHERE tenant_id = %s AND card_id = %s",
            tenant_id,
            card_b,
        )[0][0]
        return {
            "base": row[0],
            "overlay": row[1],
            "stale_pending": row[2],
            "created_at": row[3],
            "appeals": appeals_cnt,
            "appeal_clocks": clocks_cnt,
            "escalation_tasks": esc_cnt,
        }

    def _chrome(self) -> _HeadlessChromeSession:
        session = _HeadlessChromeSession()
        self.addCleanup(session.close)
        return session

    def _verify_fresh_chrome_person_b(self, receipt_b: str, forbidden_phrases: list[str]) -> None:
        fresh = _HeadlessChromeSession()
        try:
            _tid, sid = fresh.new_tab()
            dom = fresh.navigate(sid, f"{self.server.base_url}/r/{receipt_b}")
            self.assertEqual(dom["title"], TITLE)
            self.assertIn(SAFETY, dom["bodyText"])
            self.assertIn(RECEIVED_DRAFT, dom["bodyText"])
            self.assertNotIn(HELD, dom["bodyText"])
            self.assertNotIn(CONTEST_LIST, dom["bodyText"])
            self.assertEqual(dom["cookie"], "")
            self.assertEqual(dom["localStorageLen"], 0)
            self.assertEqual(dom["sessionStorageLen"], 0)
            for phrase in forbidden_phrases:
                self.assertNotIn(phrase, dom["html"])
        finally:
            fresh.close()

    def _run_beat(self, conn: psycopg.Connection, tenant_id: str, *, with_tsa: bool) -> dict:
        sign = None
        ca_pem = None
        if with_tsa:
            sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": self.tsa_dir})
            ca_pem = pathlib.Path(self.tsa_dir, "ca.crt").read_bytes()
        out = worker.beat(
            conn,
            tenant_id=tenant_id,
            adapter=_FakePagerWire(),
            window_at=lambda _now: "business_hours",
            sign=sign,
            trusted_ca_pem=ca_pem,
        )
        self.assertEqual(out["errors"], {}, out)
        return out

    # ── TEST 1 ────────────────────────────────────────────────────────────
    def test_01_ordered_before_answer_during_reconsideration_live_chrome(self) -> None:
        tid = self._seed_campus("t01")
        conn = self._app_conn(tid)
        self._establish_retention_policy("pol-1056-t01", seconds=60)

        person_a_email = "person-a-t01@example.edu"
        person_b_email = "person-b-t01@example.edu"
        rep_a = self._file_report(
            person_a_email,
            "Fictional Cedar Hall north walkway lamp has been out since Monday.",
        )
        card_a, report_a, receipt_a = rep_a["card_id"], rep_a["report_id"], rep_a["receipt"]
        rep_a_created = self._q_ro(
            conn,
            "SELECT received_at FROM spine.reports WHERE tenant_id = %s AND report_id = %s",
            tid,
            report_a,
        )[0][0]
        self._wait_pg_after(conn, rep_a_created + timedelta(seconds=1.5))

        rep_b = self._file_report(
            person_b_email,
            "Fictional Birch Hall west entry bench bolt is loose.",
        )
        card_b, receipt_b = rep_b["card_id"], rep_b["receipt"]
        control_b_before = self._snapshot_control_b(conn, tid, card_b)
        self.assertEqual(control_b_before["base"], "received")
        self.assertEqual(control_b_before["appeals"], 0)
        self.assertEqual(control_b_before["appeal_clocks"], 0)
        self.assertEqual(control_b_before["escalation_tasks"], 0)

        # dean-rivera closes Card A as not-campus
        self._close_not_campus(
            DEAN, card_a, "Fictional: walkway lamp initially marked off-campus."
        )

        # Person A visits /r/{receipt_A} in live Chrome 159 and submits Contest 1
        chrome = self._chrome()
        _tid_tab, tab_a = chrome.new_tab()
        dom_not_campus = chrome.navigate(tab_a, f"{self.server.base_url}/r/{receipt_a}")
        self.assertIn(NOT_CAMPUS, dom_not_campus["bodyText"])
        self.assertIn(NOT_CAMPUS_POINTER, dom_not_campus["bodyText"])
        self.assertTrue(dom_not_campus["hasForm"])
        self.assertEqual(dom_not_campus["formMethod"], "post")
        self.assertEqual(dom_not_campus["hiddenOrOtherInputs"], [])

        contest_1_words = (
            "Contest 1 ordinary fact: Cedar Hall north walkway is inside campus "
            "gates and maintained by campus facilities."
        )
        dom_after_c1 = chrome.submit_contest_form(tab_a, contest_1_words)
        self.assertIn(HELD, dom_after_c1["bodyText"])
        self.assertIn(NOT_CAMPUS, dom_after_c1["bodyText"])
        self.assertNotIn(NOT_CAMPUS_POINTER, dom_after_c1["bodyText"])
        self.assertTrue(dom_after_c1["hasForm"])

        # Verify appeal_1 holder on GET /api/console/appeals and clocks
        ops_list = self._open_appeals_for(OPS, card_a)
        self.assertEqual(len(ops_list), 1)
        appeal_1 = ops_list[0]["appeal_id"]
        self.assertEqual(ops_list[0]["held_by"], OPS)
        self.assertTrue(ops_list[0]["this_seat"]["may_answer"])
        self.assertEqual(ops_list[0]["concerns"]["description"], contest_1_words)

        dean_list = self._open_appeals_for(DEAN, card_a)
        self.assertEqual(dean_list[0]["this_seat"]["code"], "contested")
        self.assertFalse(dean_list[0]["this_seat"]["may_answer"])

        # Verify appeal_1 started spine.appeal_clocks (0 rows in spine.escalation_tasks)
        ac_rows_c1 = self._q_ro(
            conn,
            "SELECT appeal_id::text, started_at, escalated_at, clock_minutes, clock_version "
            "FROM spine.appeal_clocks WHERE tenant_id = %s",
            tid,
        )
        self.assertEqual(len(ac_rows_c1), 1)
        self.assertEqual(ac_rows_c1[0][0], appeal_1)
        self.assertIsNotNone(ac_rows_c1[0][1])
        self.assertIsNone(ac_rows_c1[0][2])
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s",
                tid,
            )[0][0],
            0,
        )

        # Activate live active_appeal retention hold via real sweep_retention
        # at rep_a_created + 60.5s (due for Card A, not yet due for Control B)
        sweep_res = retention.sweep_retention(
            conn, tenant_id=tid, now=rep_a_created + timedelta(seconds=60.5)
        )
        self.assertEqual(sweep_res["held"], 1, sweep_res)
        self.assertNotIn("shredded", sweep_res, sweep_res)
        self.assertEqual(sweep_res["held_details"][0]["card_id"], card_a)
        self.assertEqual(sweep_res["held_details"][0]["report_id"], report_a)
        self.assertEqual(sweep_res["held_details"][0]["reasons"], ["active_appeal"])
        holds_c1 = self._external_holds(conn, tid, card_a, report_a, person_a_email)
        self.assertEqual(holds_c1[0], ["active_appeal"])
        self.assertEqual(holds_c1[2], [appeal_1])
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND shredded_at IS NOT NULL",
                tid,
            )[0][0],
            0,
        )
        ret_overview = self._as_operator(DEAN, "GET", "/api/console/retention")
        self.assertEqual(ret_overview.status_code, 200, ret_overview.text)
        clocks_by_card = {c["card_id"]: c for c in ret_overview.json()["clocks"]}
        self.assertEqual(clocks_by_card[card_a]["state"], "paused")
        self.assertEqual(len(clocks_by_card[card_a]["open_pauses"]), 1)
        self.assertTrue(clocks_by_card[card_a]["open_pauses"][0]["is_worker_pause"])
        self.assertEqual(clocks_by_card[card_b]["state"], "running")
        self.assertEqual(clocks_by_card[card_b]["open_pauses"], [])

        # Campus reconsiders: ops-lead lawfully reopens Card A -> reopened_for_correction
        reopened = self._reopen_card(
            OPS, card_a, "Fictional: reconsidering campus boundary map for Cedar Hall."
        )
        self.assertEqual(reopened["base"], "reopened_for_correction")
        self.assertEqual(reopened["prior_terminal"], "closed_not_campus")
        self.assertEqual(reopened["reopened_by"], OPS)

        # ops-lead remains eligible to answer appeal_1 after reopening
        ops_list_reopen = self._open_appeals_for(OPS, card_a)
        self.assertEqual(len(ops_list_reopen), 1)
        self.assertEqual(ops_list_reopen[0]["held_by"], OPS)
        self.assertTrue(ops_list_reopen[0]["this_seat"]["may_answer"])

        # Person A views /r/{receipt_A} in live Chrome 159 while reopened_for_correction
        dom_reopened = chrome.navigate(tab_a, f"{self.server.base_url}/r/{receipt_a}")
        self.assertIn(HELD, dom_reopened["bodyText"])
        self.assertIn(REOPENED, dom_reopened["bodyText"])
        self.assertIn(NO_NEED, dom_reopened["bodyText"])
        self.assertIn(D12, dom_reopened["bodyText"])
        self.assertIn(CONTEST_LABEL, dom_reopened["bodyText"])
        self.assertEqual(dom_reopened["submitButtonText"], CONTEST_BUTTON)
        self.assertTrue(dom_reopened["hasForm"])
        self.assertEqual(dom_reopened["formMethod"], "post")
        self.assertIsNone(dom_reopened["formActionAttr"])
        self.assertEqual(dom_reopened["hiddenOrOtherInputs"], [])
        self.assertNotIn("fold", dom_reopened["bodyText"].lower())
        self.assertNotIn("drop", dom_reopened["bodyText"].lower())
        self.assertNotIn("ignore", dom_reopened["bodyText"].lower())

        # Verify folds_her_next_contest == True while receipt_door.Status.folds == False
        with conn.cursor() as cur:
            folds_now = appeal.folds_her_next_contest(
                cur, tenant_id=tid, report_id=report_a
            )
        self.assertTrue(folds_now)
        st_reopened = receipt_door.status(conn, tid, report_a)
        self.assertIsNotNone(st_reopened)
        self.assertEqual(st_reopened.key, "reopened")
        self.assertFalse(st_reopened.folds)

        # Snapshot exact clocks and counts BEFORE exact-repeat and new-fact submits
        card_a_created_before = self._q_ro(
            conn,
            "SELECT created_at FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            tid,
            card_a,
        )[0][0]
        appeal_1_created_before = self._q_ro(
            conn,
            "SELECT created_at FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
            tid,
            appeal_1,
        )[0][0]
        ac_before = self._q_ro(
            conn,
            "SELECT appeal_id::text, started_at, escalated_at, clock_minutes, clock_version "
            "FROM spine.appeal_clocks WHERE tenant_id = %s ORDER BY appeal_id",
            tid,
        )
        card_events_before = self._q_ro(
            conn,
            "SELECT staging_seq, literal FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY staging_seq",
            tid,
            card_a,
        )
        pauses_before = self._q_ro(
            conn,
            "SELECT pause_id::text, cause, paused_at, resumed_at "
            "FROM spine.retention_pauses WHERE tenant_id = %s ORDER BY pause_id",
            tid,
        )
        holds_before = self._external_holds(conn, tid, card_a, report_a, person_a_email)
        self.assertEqual(holds_before[0], ["active_appeal", "harm_correction_reopen"])
        self.assertEqual(holds_before[2], [appeal_1])

        # Exact-repeat control first from live Chrome 159
        dom_repeat = chrome.submit_contest_form(tab_a, contest_1_words)
        self.assertIn(HELD, dom_repeat["bodyText"])
        self.assertNotIn(CONTEST_LIST, dom_repeat["bodyText"])
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a,
            )[0][0],
            1,
        )
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT appeal_id::text, started_at, escalated_at, clock_minutes, clock_version "
                "FROM spine.appeal_clocks WHERE tenant_id = %s ORDER BY appeal_id",
                tid,
            ),
            ac_before,
        )

        # Genuine NEW ordinary fact IMMEDIATELY BEFORE the human answer (live Chrome 159)
        new_fact_before = (
            "New ordinary fact before answer: work-order plaque 412B on pole 7 "
            "lists Meridian Campus Maintenance as the responsible unit."
        )
        self.assertFalse(tripwire_hit(new_fact_before))
        dom_after_new_fact = chrome.submit_contest_form(tab_a, new_fact_before)

        # 1) Survival for Person A (live Chrome 159)
        self.assertIn(HELD, dom_after_new_fact["bodyText"])
        self.assertIn(REOPENED, dom_after_new_fact["bodyText"])
        self.assertNotIn(CONTEST_LIST, dom_after_new_fact["bodyText"])
        self.assertNotIn("Contest 2:", dom_after_new_fact["bodyText"])
        self.assertEqual(dom_after_new_fact["contestListItems"], [])
        self.assertNotIn(new_fact_before, dom_after_new_fact["html"])
        self.assertNotIn("plaque 412B", dom_after_new_fact["html"])
        self.assertNotIn("fold", dom_after_new_fact["bodyText"].lower())
        self.assertNotIn("not kept", dom_after_new_fact["bodyText"].lower())

        # 2) Survival for Authorized Human (console API + read-only DB audit)
        ops_list_after = self._open_appeals_for(OPS, card_a)
        self.assertEqual(len(ops_list_after), 1)
        self.assertEqual(ops_list_after[0]["appeal_id"], appeal_1)
        self.assertEqual(ops_list_after[0]["concerns"]["description"], contest_1_words)

        # Seal staged events into spine.events via real worker.beat (without TSA so
        # reopened_for_correction stays reopened) and audit GET /ledger + spine.events
        self._run_beat(conn, tid, with_tsa=False)
        ledger_r = self._as_operator(OPS, "GET", f"/api/console/cards/{card_a}/ledger")
        self.assertEqual(ledger_r.status_code, 200, ledger_r.text)
        ledger_body = ledger_r.json()
        self.assertEqual(ledger_body["chain"]["breaks"], 0, ledger_body)
        self.assertIsNone(ledger_body["chain"]["first_break"], ledger_body)
        self.assertGreaterEqual(
            ledger_body["chain"]["entries"], len(ledger_body["entries"])
        )
        ledger_literals = [e["literal"] for e in ledger_body["entries"]]
        self.assertEqual(ledger_literals.count("appeal.opened"), 1, ledger_literals)
        self.assertEqual(ledger_literals.count("appeal.routed"), 1, ledger_literals)
        self.assertEqual(ledger_literals.count("card.reopened"), 1, ledger_literals)
        self.assertNotIn("plaque 412B", ledger_r.text)

        holds_api_r = self._as_operator(OPS, "GET", f"/api/console/cards/{card_a}/holds")
        self.assertEqual(holds_api_r.status_code, 200, holds_api_r.text)
        self.assertEqual(holds_api_r.json()["open_tasks"], [])

        self._audit_phrase_absent(conn, tid, "plaque 412B")
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a,
            )[0][0],
            "reopened_for_correction",
        )
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT staging_seq, literal FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s ORDER BY staging_seq",
                tid,
                card_a,
            ),
            card_events_before,
        )
        # Card-free access.member_view IS staged for POST /r/{receipt}
        post_views = self._q_ro(
            conn,
            "SELECT count(*) FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id IS NULL "
            "AND literal = 'access.member_view' "
            "AND payload->>'route' = 'POST /r/{receipt}'",
            tid,
        )[0][0]
        self.assertEqual(post_views, 3)  # Contest 1 + repeat + new_fact_before

        # 3) Survival for Each Clock (exact before/after equality: 0 reset, 0 new clock)
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT created_at FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
                tid,
                card_a,
            )[0][0],
            card_a_created_before,
        )
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT created_at FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s",
                tid,
                appeal_1,
            )[0][0],
            appeal_1_created_before,
        )
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT appeal_id::text, started_at, escalated_at, clock_minutes, clock_version "
                "FROM spine.appeal_clocks WHERE tenant_id = %s ORDER BY appeal_id",
                tid,
            ),
            ac_before,
        )
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s",
                tid,
            )[0][0],
            0,
        )
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT pause_id::text, cause, paused_at, resumed_at "
                "FROM spine.retention_pauses WHERE tenant_id = %s ORDER BY pause_id",
                tid,
            ),
            pauses_before,
        )
        self.assertEqual(
            self._external_holds(conn, tid, card_a, report_a, person_a_email),
            holds_before,
        )

        # 4) Person B control untouched (DB + fresh zero-storage Chrome 159)
        self.assertEqual(self._snapshot_control_b(conn, tid, card_b), control_b_before)
        b_clock = self._q_ro(
            conn,
            "SELECT state FROM spine.retention_clocks "
            "WHERE tenant_id = %s AND subject_ref = %s",
            tid,
            f"report:{rep_b['report_id']}",
        )[0][0]
        self.assertEqual(b_clock, "running")
        self._verify_fresh_chrome_person_b(
            receipt_b, ["plaque 412B", "Cedar Hall", contest_1_words]
        )

    # ── TEST 2 ────────────────────────────────────────────────────────────
    def test_02_ordered_after_answer_older_tab_vs_deliberate_new_filing_live_chrome(
        self,
    ) -> None:
        tid = self._seed_campus("t02")
        conn = self._app_conn(tid)
        self._establish_retention_policy("pol-1056-t02", seconds=60)

        email_a1 = "person-a1-t02@example.edu"
        email_a2 = "person-a2-t02@example.edu"
        email_b = "person-b-t02@example.edu"

        rep_a1 = self._file_report(
            email_a1,
            "Fictional Maple Hall east courtyard drain cover is cracked.",
        )
        rep_a2 = self._file_report(
            email_a2,
            "Fictional Elm Hall south courtyard drain cover is cracked.",
        )
        rep_a2_created = self._q_ro(
            conn,
            "SELECT received_at FROM spine.reports WHERE tenant_id = %s AND report_id = %s",
            tid,
            rep_a2["report_id"],
        )[0][0]
        self._wait_pg_after(conn, rep_a2_created + timedelta(seconds=1.5))

        rep_b = self._file_report(
            email_b,
            "Fictional Spruce Hall courtyard bike rack is tilted.",
        )
        control_b_before = self._snapshot_control_b(conn, tid, rep_b["card_id"])

        # Seed matched pre-answer state on Arm A (A1) and Arm B (A2)
        chrome = self._chrome()
        _, tab_1 = chrome.new_tab()
        _, tab_2 = chrome.new_tab()

        c1_a1 = "Arm A Contest 1: Maple courtyard drain sits on campus parcel 14."
        c1_a2 = "Arm B Contest 1: Elm courtyard drain sits on campus parcel 19."
        for rep, tab, c1_words in ((rep_a1, tab_1, c1_a1), (rep_a2, tab_2, c1_a2)):
            self._close_not_campus(
                DEAN, rep["card_id"], "Fictional: initially marked outside parcel."
            )
            chrome.navigate(tab, f"{self.server.base_url}/r/{rep['receipt']}")
            chrome.submit_contest_form(tab, c1_words)
            self._reopen_card(
                OPS, rep["card_id"], "Fictional: parcel map re-checked on appeal."
            )

        a1_ap1 = self._open_appeals_for(OPS, rep_a1["card_id"])[0]["appeal_id"]
        a2_ap1 = self._open_appeals_for(OPS, rep_a2["card_id"])[0]["appeal_id"]
        a1_card_created = self._q_ro(
            conn,
            "SELECT created_at FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            tid,
            rep_a1["card_id"],
        )[0][0]
        a2_card_created = self._q_ro(
            conn,
            "SELECT created_at FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            tid,
            rep_a2["card_id"],
        )[0][0]
        a1_ap1_clock_before = self._q_ro(
            conn,
            "SELECT started_at, escalated_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            tid,
            a1_ap1,
        )[0]
        a2_ap1_clock_before = self._q_ro(
            conn,
            "SELECT started_at, escalated_at FROM spine.appeal_clocks "
            "WHERE tenant_id = %s AND appeal_id = %s",
            tid,
            a2_ap1,
        )[0]

        # Arm A: Tab 1 loads /r/{receipt_A1} BEFORE ops-lead answers appeal_1
        with self._http() as client:
            raw_get_a1 = client.get(f"/r/{rep_a1['receipt']}")
        self.assertEqual(raw_get_a1.status_code, 200)
        self.assertEqual(raw_get_a1.headers.get("cache-control"), "no-store")
        self.assertIsNone(raw_get_a1.headers.get("etag"))
        self.assertIsNone(raw_get_a1.headers.get("last-modified"))

        tab1_pre = chrome.navigate(tab_1, f"{self.server.base_url}/r/{rep_a1['receipt']}")
        self.assertIn(HELD, tab1_pre["bodyText"])
        self.assertIn(REOPENED, tab1_pre["bodyText"])
        self.assertNotIn("Answered:", tab1_pre["bodyText"])
        self.assertTrue(tab1_pre["hasForm"])
        self.assertEqual(tab1_pre["hiddenOrOtherInputs"], [])

        # Human answers appeal_1 on BOTH Arm A and Arm B (handling_was_wrong)
        ans_reason_a = "Fictional: Maple parcel 14 is campus-owned; reopened."
        ans_reason_b = "Fictional: Elm parcel 19 is campus-owned; reopened."
        ra = self._answer_appeal(OPS, a1_ap1, "handling_was_wrong", ans_reason_a)
        rb = self._answer_appeal(OPS, a2_ap1, "handling_was_wrong", ans_reason_b)
        self.assertEqual(ra.status_code, 200, ra.text)
        self.assertEqual(rb.status_code, 200, rb.text)

        # Immediately after answer: active_appeal clears while harm_correction_reopen remains
        holds_a1_post_ans = self._external_holds(
            conn, tid, rep_a1["card_id"], rep_a1["report_id"], email_a1
        )
        self.assertEqual(holds_a1_post_ans[0], ["harm_correction_reopen"])
        self.assertEqual(holds_a1_post_ans[2], [])

        # ARM A: WITHOUT refreshing Tab 1, Person A submits a genuine new fact
        fact_arm_a = (
            "Arm A post-answer ordinary fact from older tab: standing water "
            "now pools across the Maple doorway threshold."
        )
        tab1_post = chrome.submit_contest_form(tab_1, fact_arm_a)

        # ARM B: Tab 2 loads /r/{receipt_A2} AFTER answer, visibly reads it, then submits
        tab2_after_ans = chrome.navigate(
            tab_2, f"{self.server.base_url}/r/{rep_a2['receipt']}"
        )
        self.assertIn(HELD, tab2_after_ans["bodyText"])
        self.assertIn(ANSWER_WRONG, tab2_after_ans["bodyText"])
        self.assertIn(REOPENED, tab2_after_ans["bodyText"])
        self.assertNotIn(ans_reason_b, tab2_after_ans["html"])
        self.assertTrue(tab2_after_ans["hasForm"])

        fact_arm_b = (
            "Arm B deliberate post-answer ordinary fact: Elm courtyard drain "
            "grate corner lifted two centimeters after rain."
        )
        tab2_post = chrome.submit_contest_form(tab_2, fact_arm_b)

        # Compare Arm A vs Arm B: BOTH open appeal_2 with identical #624 structure
        expected_c1_item = f"Contest 1: {HELD} {ANSWER_WRONG} {MARK}"
        expected_c2_item = f"Contest 2: {HELD} {MARK}"
        for arm_name, dom, rep, ap1_id, c1_words, new_fact, ans_reason, email, c_created, ap1_clk in (
            ("Arm A (stale tab)", tab1_post, rep_a1, a1_ap1, c1_a1, fact_arm_a, ans_reason_a, email_a1, a1_card_created, a1_ap1_clock_before),
            ("Arm B (deliberate)", tab2_post, rep_a2, a2_ap1, c1_a2, fact_arm_b, ans_reason_b, email_a2, a2_card_created, a2_ap1_clock_before),
        ):
            with self.subTest(arm=arm_name):
                self.assertIn(CONTEST_LIST, dom["bodyText"])
                self.assertEqual(
                    dom["contestListItems"],
                    [expected_c1_item, expected_c2_item],
                    dom["contestListItems"],
                )
                self.assertIn(REOPENED, dom["bodyText"])
                self.assertNotIn(ans_reason, dom["html"])
                self.assertNotIn(new_fact, dom["html"])

                # DB: exactly 2 appeals (appeal_1 permanently answered, appeal_2 routed to case-morgan)
                ap_rows = self._q_ro(
                    conn,
                    "SELECT appeal_id::text, state, routed_to, answer_class, answered_by, "
                    "concerns->>'description', created_at FROM spine.appeals "
                    "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at, appeal_id",
                    tid,
                    rep["card_id"],
                )
                self.assertEqual(len(ap_rows), 2)
                self.assertEqual(ap_rows[0][0], ap1_id)
                self.assertEqual(
                    ap_rows[0][1:6],
                    ("answered", OPS, "handling_was_wrong", OPS, c1_words),
                )
                ap2_id = ap_rows[1][0]
                self.assertNotEqual(ap2_id, ap1_id)
                self.assertEqual(
                    ap_rows[1][1:6],
                    ("routed", MORGAN, None, None, new_fact),
                )

                # Console routing & contested-seat checks for appeal_2
                morgan_open = self._open_appeals_for(MORGAN, rep["card_id"])
                self.assertEqual(len(morgan_open), 1)
                self.assertEqual(morgan_open[0]["appeal_id"], ap2_id)
                self.assertEqual(morgan_open[0]["held_by"], MORGAN)
                self.assertEqual(morgan_open[0]["concerns"]["description"], new_fact)
                self.assertTrue(morgan_open[0]["this_seat"]["may_answer"])

                ops_open = self._open_appeals_for(OPS, rep["card_id"])
                self.assertEqual(ops_open[0]["this_seat"]["code"], "contested")
                self.assertFalse(ops_open[0]["this_seat"]["may_answer"])
                self.assertFalse(ops_open[0]["this_seat"]["may_take_over"])

                dean_open = self._open_appeals_for(DEAN, rep["card_id"])
                self.assertEqual(dean_open[0]["this_seat"]["code"], "contested")

                # Clocks: immutable card created_at, unchanged appeal_1 clock, brand-new appeal_2 clock
                self.assertEqual(
                    self._q_ro(
                        conn,
                        "SELECT created_at FROM spine.cards "
                        "WHERE tenant_id = %s AND card_id = %s",
                        tid,
                        rep["card_id"],
                    )[0][0],
                    c_created,
                )
                ap1_clk_now = self._q_ro(
                    conn,
                    "SELECT started_at, escalated_at FROM spine.appeal_clocks "
                    "WHERE tenant_id = %s AND appeal_id = %s",
                    tid,
                    ap1_id,
                )[0]
                self.assertEqual(ap1_clk_now, ap1_clk)

                ap2_clk = self._q_ro(
                    conn,
                    "SELECT started_at, escalated_at, clock_minutes, clock_version "
                    "FROM spine.appeal_clocks WHERE tenant_id = %s AND appeal_id = %s",
                    tid,
                    ap2_id,
                )[0]
                self.assertGreater(ap2_clk[0], ap1_clk[0])
                self.assertIsNone(ap2_clk[1])
                self.assertIsNone(ap2_clk[2])
                self.assertIsNone(ap2_clk[3])

                self.assertEqual(
                    self._q_ro(
                        conn,
                        "SELECT count(*) FROM spine.escalation_tasks "
                        "WHERE tenant_id = %s AND card_id = %s",
                        tid,
                        rep["card_id"],
                    )[0][0],
                    0,
                )

                # Retention active_appeal hold REACTIVATED pointing strictly to appeal_2
                holds_after = self._external_holds(
                    conn, tid, rep["card_id"], rep["report_id"], email
                )
                self.assertEqual(
                    holds_after[0], ["active_appeal", "harm_correction_reopen"]
                )
                self.assertEqual(holds_after[2], [ap2_id])

        # Live sweep_retention proves reactivated active_appeal blocks erasure on A1 & A2
        # while Control B (expires_B > check_now) remains untouched
        sweep_after = retention.sweep_retention(
            conn, tenant_id=tid, now=rep_a2_created + timedelta(seconds=60.5)
        )
        self.assertEqual(sweep_after["held"], 2, sweep_after)
        self.assertNotIn("shredded", sweep_after, sweep_after)
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT count(*) FROM spine.dek_registry "
                "WHERE tenant_id = %s AND shredded_at IS NOT NULL",
                tid,
            )[0][0],
            0,
        )
        held_by_card = {d["card_id"]: d for d in sweep_after["held_details"]}
        self.assertIn("active_appeal", held_by_card[rep_a1["card_id"]]["reasons"])
        self.assertIn("active_appeal", held_by_card[rep_a2["card_id"]]["reasons"])
        self.assertNotIn(rep_b["card_id"], held_by_card)

        # Fresh zero-storage Chrome 159 return on both receipts
        fresh = _HeadlessChromeSession()
        try:
            _, fsid = fresh.new_tab()
            for rep in (rep_a1, rep_a2):
                fdom = fresh.navigate(fsid, f"{self.server.base_url}/r/{rep['receipt']}")
                self.assertEqual(
                    fdom["contestListItems"], [expected_c1_item, expected_c2_item]
                )
                self.assertEqual(fdom["cookie"], "")
                self.assertEqual(fdom["localStorageLen"], 0)
                self.assertEqual(fdom["sessionStorageLen"], 0)
        finally:
            fresh.close()

        # Browser Back navigation in Tab 1 (Arm A) and Tab 2 (Arm B) after POST:
        # Cache-Control: no-store forces fresh GET re-fetch showing current 2-contest state
        # with 0 duplicate appeals written, while Chrome 159 form-state restoration
        # repopulates #why with the previously submitted draft text.
        for tab, rep, submitted_fact in (
            (tab_1, rep_a1, fact_arm_a),
            (tab_2, rep_a2, fact_arm_b),
        ):
            back_dom = chrome.history_back(tab)
            self.assertEqual(
                back_dom["contestListItems"], [expected_c1_item, expected_c2_item]
            )
            self.assertEqual(back_dom["textareaValue"], submitted_fact)
            self.assertEqual(
                self._q_ro(
                    conn,
                    "SELECT count(*) FROM spine.appeals "
                    "WHERE tenant_id = %s AND card_id = %s",
                    tid,
                    rep["card_id"],
                )[0][0],
                2,
            )

        # Person B control untouched (DB + fresh zero-storage Chrome 159)
        self.assertEqual(
            self._snapshot_control_b(conn, tid, rep_b["card_id"]), control_b_before
        )
        self._verify_fresh_chrome_person_b(
            rep_b["receipt"], [fact_arm_a, fact_arm_b, "Maple", "Elm"]
        )

    # ── TEST 3 ────────────────────────────────────────────────────────────
    def test_03_reopened_vs_substantive_act_and_handling_was_right_boundaries(
        self,
    ) -> None:
        tid = self._seed_campus("t03")
        conn = self._app_conn(tid)

        rep_r1 = self._file_report(
            "person-r1-t03@example.edu",
            "Fictional Aspen Hall south staircase handrail is loose.",
        )
        rep_r2 = self._file_report(
            "person-r2-t03@example.edu",
            "Fictional off-property sidewalk paver near bus stop is uneven.",
        )
        rep_b = self._file_report(
            "person-b-t03@example.edu",
            "Fictional Oak Hall bicycle shed door latch sticks.",
        )
        control_b_before = self._snapshot_control_b(conn, tid, rep_b["card_id"])

        # --- Part A: card.reopened keeps folding active vs substantive claim.ratified breaks it ---
        self._close_not_campus(
            DEAN, rep_r1["card_id"], "Fictional: closed not-campus before verification."
        )
        with self._http() as client:
            r_c1 = client.post(
                f"/r/{rep_r1['receipt']}",
                data={"why": "R1 Contest 1: Aspen Hall staircase is inside campus."},
            )
            self.assertEqual(r_c1.status_code, 200)
        ap1_r1 = self._open_appeals_for(OPS, rep_r1["card_id"])[0]["appeal_id"]

        # ops-lead reopens (card.reopened is in _NON_FOLD_BREAKING_ACTS)
        self._reopen_card(
            OPS, rep_r1["card_id"], "Fictional: reopening Aspen Hall card for review."
        )
        with conn.cursor() as cur:
            self.assertTrue(
                appeal.folds_her_next_contest(
                    cur, tenant_id=tid, report_id=rep_r1["report_id"]
                )
            )
        fact_during_reopen = "R1 fact during reopen: south handrail anchor bolt 3 is missing."
        with self._http() as client:
            r_fold = client.post(
                f"/r/{rep_r1['receipt']}", data={"why": fact_during_reopen}
            )
            self.assertEqual(r_fold.status_code, 200)
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT count(*) FROM spine.appeals "
                "WHERE tenant_id = %s AND card_id = %s",
                tid,
                rep_r1["card_id"],
            )[0][0],
            1,
        )
        self._audit_phrase_absent(conn, tid, "anchor bolt 3")

        # worker.beat seals card.reopened and returns card to triaged (system_job act)
        self._run_beat(conn, tid, with_tsa=True)
        r1_base_after_beat = self._q_ro(
            conn,
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            tid,
            rep_r1["card_id"],
        )[0][0]
        self.assertEqual(r1_base_after_beat, "triaged")
        with conn.cursor() as cur:
            # system_job card.reterminalized does NOT break folding
            self.assertTrue(
                appeal.folds_her_next_contest(
                    cur, tenant_id=tid, report_id=rep_r1["report_id"]
                )
            )
        with self._http() as client:
            get_returned = client.get(f"/r/{rep_r1['receipt']}")
            self.assertIn(REENTERED, get_returned.text)

        # Now uncontested seat ops-lead performs a SUBSTANTIVE human act: POST /cards/{id}/ratify
        ratify_r = self._as_operator(
            OPS,
            "POST",
            f"/api/console/cards/{rep_r1['card_id']}/ratify",
            json={
                "issue_class": "facilities.handrail",
                "entity_ref": "bldg-aspen",
                "urgency": "routine",
                "safety_adjacent": False,
                "reason": "Fictional: ratified Aspen Hall handrail work after reopen.",
            },
        )
        self.assertEqual(ratify_r.status_code, 200, ratify_r.text)

        # Substantive human act (claim.ratified) breaks _SAME_IDENTITY_OPEN immediately
        with conn.cursor() as cur:
            self.assertFalse(
                appeal.folds_her_next_contest(
                    cur, tenant_id=tid, report_id=rep_r1["report_id"]
                )
            )

        # New ordinary fact opens appeal_2 EVEN BEFORE appeal_1 is answered!
        fact_after_ratify = (
            "R1 new fact after ratify: landing guard plate at step 6 is also loose."
        )
        with self._http() as client:
            r_open2 = client.post(
                f"/r/{rep_r1['receipt']}", data={"why": fact_after_ratify}
            )
            self.assertEqual(r_open2.status_code, 200)
            self.assertIn(CONTEST_LIST, r_open2.text)
            self.assertIn(f"Contest 1: {HELD}", r_open2.text)
            self.assertIn(f"Contest 2: {HELD}", r_open2.text)

        r1_appeals = self._q_ro(
            conn,
            "SELECT appeal_id::text, state, routed_to, concerns->>'description' "
            "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY created_at, appeal_id",
            tid,
            rep_r1["card_id"],
        )
        self.assertEqual(len(r1_appeals), 2)
        self.assertEqual(r1_appeals[0][0], ap1_r1)
        self.assertEqual(r1_appeals[0][1:3], ("routed", OPS))
        self.assertEqual(r1_appeals[1][1:3], ("routed", MORGAN))
        self.assertEqual(r1_appeals[1][3], fact_after_ratify)
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT count(*) FROM spine.appeal_clocks k "
                "JOIN spine.appeals a ON a.tenant_id = k.tenant_id "
                "AND a.appeal_id = k.appeal_id "
                "WHERE k.tenant_id = %s AND a.card_id = %s",
                tid,
                rep_r1["card_id"],
            )[0][0],
            2,
        )

        # --- Part B: Un-reopened closed_not_campus + handling_stands ("was right") ---
        self._close_not_campus(
            DEAN, rep_r2["card_id"], "Fictional: municipal sidewalk outside campus."
        )
        with self._http() as client:
            pre_c1_r2 = client.get(f"/r/{rep_r2['receipt']}")
            self.assertIn(NOT_CAMPUS, pre_c1_r2.text)
            self.assertIn(NOT_CAMPUS_POINTER, pre_c1_r2.text)

            c1_r2_words = "R2 Contest 1: bus stop paver sits next to campus curb."
            post_c1_r2 = client.post(
                f"/r/{rep_r2['receipt']}", data={"why": c1_r2_words}
            )
            self.assertEqual(post_c1_r2.status_code, 200)
            self.assertIn(HELD, post_c1_r2.text)
            self.assertNotIn(NOT_CAMPUS_POINTER, post_c1_r2.text)  # #1048 hides pointer
            self.assertIn("<form method=post>", post_c1_r2.text)  # form still rendered

        ap1_r2 = self._open_appeals_for(OPS, rep_r2["card_id"])[0]["appeal_id"]

        # Immediately BEFORE answer: new ordinary fact folds and drops
        fact_before_right = "R2 fact before handling_stands: curb marker 9 is blue."
        with self._http() as client:
            fold_r2 = client.post(
                f"/r/{rep_r2['receipt']}", data={"why": fact_before_right}
            )
            self.assertEqual(fold_r2.status_code, 200)
            self.assertNotIn(CONTEST_LIST, fold_r2.text)
        self._audit_phrase_absent(conn, tid, "curb marker 9")

        # handling_was_wrong refused 409 while still closed_not_campus
        refused_wrong = self._answer_appeal(
            OPS, ap1_r2, "handling_was_wrong", "Fictional: should refuse while closed."
        )
        self.assertEqual(refused_wrong.status_code, 409, refused_wrong.text)
        self.assertIn("still closed", refused_wrong.json()["detail"])

        # ops-lead answers handling_stands ("the way your report was handled was right")
        ans_right = self._answer_appeal(
            OPS,
            ap1_r2,
            "handling_stands",
            "Fictional: city parcel map confirms sidewalk is municipal.",
        )
        self.assertEqual(ans_right.status_code, 200, ans_right.text)

        # Immediately AFTER answer: pointer reappears and new fact opens appeal_2
        with self._http() as client:
            after_right = client.get(f"/r/{rep_r2['receipt']}")
            self.assertEqual(after_right.status_code, 200)
            self.assertIn(ANSWER_RIGHT, after_right.text)
            self.assertIn(NOT_CAMPUS_POINTER, after_right.text)

            fact_after_right = (
                "R2 new fact after handling_stands: inner curb lip inside campus "
                "fence line is also broken."
            )
            post_c2_r2 = client.post(
                f"/r/{rep_r2['receipt']}", data={"why": fact_after_right}
            )
            self.assertEqual(post_c2_r2.status_code, 200)
            self.assertIn(CONTEST_LIST, post_c2_r2.text)
            self.assertIn(f"Contest 1: {HELD} {ANSWER_RIGHT}", post_c2_r2.text)
            self.assertIn(f"Contest 2: {HELD}", post_c2_r2.text)

        r2_appeals = self._q_ro(
            conn,
            "SELECT appeal_id::text, state, routed_to, answer_class, concerns->>'description' "
            "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY created_at, appeal_id",
            tid,
            rep_r2["card_id"],
        )
        self.assertEqual(len(r2_appeals), 2)
        self.assertEqual(
            r2_appeals[0], (ap1_r2, "answered", OPS, "handling_stands", c1_r2_words)
        )
        self.assertEqual(r2_appeals[1][1:4], ("routed", MORGAN, None))
        self.assertEqual(r2_appeals[1][4], fact_after_right)

        # Person B control untouched
        self.assertEqual(
            self._snapshot_control_b(conn, tid, rep_b["card_id"]), control_b_before
        )

    # ── TEST 4 ────────────────────────────────────────────────────────────
    def test_04_actual_concurrent_submission_race_pg18(self) -> None:
        # --- Race 1A: Pure unconstrained barrier-synchronized multi-trial HTTP+PG18 race ---
        # Split into 2 fresh campuses (4 trials + 1 Person B control each) to remain strictly
        # below the production 20/min damper cap without patching damper.ADMISSION.
        trial_winners: list[str] = []
        folded_saw_answer_in_post_html = 0
        for batch in range(2):
            tid = self._seed_campus(f"t04-r1a-b{batch}")
            conn = self._app_conn(tid)
            rep_b = self._file_report(
                f"person-b-r1a-{batch}@example.edu",
                f"Fictional control B batch {batch} stairwell sign tilted.",
            )
            control_b_before = self._snapshot_control_b(conn, tid, rep_b["card_id"])

            for idx in range(4):
                trial_no = batch * 4 + idx + 1
                rep = self._file_report(
                    f"person-a-r1a-{trial_no}@example.edu",
                    f"Fictional Race 1A trial {trial_no} courtyard lamp out.",
                )
                self._close_not_campus(
                    DEAN, rep["card_id"], f"Fictional trial {trial_no} not-campus."
                )
                c1_words = f"Race 1A trial {trial_no} Contest 1 original words."
                with self._http() as c:
                    r1 = c.post(f"/r/{rep['receipt']}", data={"why": c1_words})
                    self.assertEqual(r1.status_code, 200)
                self._reopen_card(
                    OPS, rep["card_id"], f"Fictional trial {trial_no} reopen."
                )
                ap1_id = self._open_appeals_for(OPS, rep["card_id"])[0]["appeal_id"]

                ops_client = self._signed_in_client(OPS)
                member_client = self._http()
                new_fact = (
                    f"Race 1A trial {trial_no} concurrent ordinary fact token_{trial_no}_uniq."
                )
                barrier = threading.Barrier(2)
                results: dict[str, httpx.Response] = {}
                errors: list[BaseException] = []

                def _do_answer() -> None:
                    try:
                        barrier.wait(timeout=10.0)
                        results["answer"] = ops_client.post(
                            f"/api/console/appeals/{ap1_id}/answer",
                            json={
                                "outcome": "handling_was_wrong",
                                "reason": f"Fictional concurrent answer trial {trial_no}.",
                            },
                        )
                    except BaseException as exc:  # noqa: BLE001
                        errors.append(exc)

                def _do_submit() -> None:
                    try:
                        barrier.wait(timeout=10.0)
                        results["submit"] = member_client.post(
                            f"/r/{rep['receipt']}",
                            data={"why": new_fact},
                        )
                    except BaseException as exc:  # noqa: BLE001
                        errors.append(exc)

                t_ans = threading.Thread(target=_do_answer)
                t_sub = threading.Thread(target=_do_submit)
                t_ans.start()
                t_sub.start()
                t_ans.join(timeout=BOUND)
                t_sub.join(timeout=BOUND)
                self.assertEqual(errors, [], f"trial {trial_no} errors: {errors}")
                self.assertEqual(results["answer"].status_code, 200)
                self.assertEqual(results["submit"].status_code, 200)

                ap_rows = self._q_ro(
                    conn,
                    "SELECT appeal_id::text, state, routed_to, answer_class, "
                    "concerns->>'description' FROM spine.appeals "
                    "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at, appeal_id",
                    tid,
                    rep["card_id"],
                )
                clk_cnt = self._q_ro(
                    conn,
                    "SELECT count(*) FROM spine.appeal_clocks k "
                    "JOIN spine.appeals a ON a.tenant_id = k.tenant_id "
                    "AND a.appeal_id = k.appeal_id "
                    "WHERE k.tenant_id = %s AND a.card_id = %s",
                    tid,
                    rep["card_id"],
                )[0][0]
                if len(ap_rows) == 1:
                    self.assertEqual(
                        ap_rows[0],
                        (ap1_id, "answered", OPS, "handling_was_wrong", c1_words),
                    )
                    self.assertEqual(clk_cnt, 1)
                    self._audit_phrase_absent(conn, tid, f"token_{trial_no}_uniq")
                    if ANSWER_WRONG in results["submit"].text:
                        folded_saw_answer_in_post_html += 1
                    trial_winners.append("new_fact_folded")
                elif len(ap_rows) == 2:
                    self.assertEqual(
                        ap_rows[0],
                        (ap1_id, "answered", OPS, "handling_was_wrong", c1_words),
                    )
                    self.assertEqual(
                        ap_rows[1][1:], ("routed", MORGAN, None, new_fact)
                    )
                    self.assertEqual(clk_cnt, 2)
                    trial_winners.append("answer_first_appeal2_opened")
                else:
                    self.fail(f"Unexpected appeal count {len(ap_rows)} on trial {trial_no}")

            self.assertEqual(
                self._snapshot_control_b(conn, tid, rep_b["card_id"]), control_b_before
            )

        self.assertEqual(len(trial_winners), 8)
        print(
            f"[1056-race-1a-unconstrained] trials=8 "
            f"new_fact_folded={trial_winners.count('new_fact_folded')} "
            f"answer_first_appeal2_opened={trial_winners.count('answer_first_appeal2_opened')} "
            f"folded_saw_answer_in_post_html={folded_saw_answer_in_post_html}",
            flush=True,
        )

        # --- Race 1B: Explicitly labeled PG18 lock-contention serialization proofs ---
        # Proves BOTH complementary serialization winners deterministically via rolled-back
        # read-only PG18 lock holds (every product write stays strictly HTTP).
        tid_lock = self._seed_campus("t04-r1b-lockproof")
        conn_lock = self._app_conn(tid_lock)
        rep_b_lock = self._file_report(
            "person-b-r1b@example.edu", "Fictional control B lockproof bench."
        )
        control_b_lock = self._snapshot_control_b(conn_lock, tid_lock, rep_b_lock["card_id"])

        # Proof 1B-i: New fact wins while answer_appeal is blocked on appeal_1 FOR UPDATE
        rep_fold_win = self._file_report(
            "person-a-r1b-fold@example.edu", "Fictional Proof 1B-i walkway sign bent."
        )
        self._close_not_campus(DEAN, rep_fold_win["card_id"], "Fictional 1B-i close.")
        c1_fold_win = "Proof 1B-i Contest 1 original words."
        with self._http() as c:
            self.assertEqual(
                c.post(f"/r/{rep_fold_win['receipt']}", data={"why": c1_fold_win}).status_code,
                200,
            )
        self._reopen_card(OPS, rep_fold_win["card_id"], "Fictional 1B-i reopen.")
        ap1_fold_win = self._open_appeals_for(OPS, rep_fold_win["card_id"])[0]["appeal_id"]

        holder_conn = self._app_conn(tid_lock, autocommit=False)
        with holder_conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM spine.appeals WHERE tenant_id = %s AND appeal_id = %s "
                "FOR UPDATE",
                (tid_lock, ap1_fold_win),
            )
            self.assertEqual(cur.fetchone(), (1,))

        ops_client_1bi = self._signed_in_client(OPS)
        ans_box: dict[str, httpx.Response] = {}
        ans_errs: list[BaseException] = []

        def _blocked_answer() -> None:
            try:
                ans_box["resp"] = ops_client_1bi.post(
                    f"/api/console/appeals/{ap1_fold_win}/answer",
                    json={
                        "outcome": "handling_was_wrong",
                        "reason": "Fictional 1B-i answer blocked on appeal_1 lock.",
                    },
                )
            except BaseException as exc:  # noqa: BLE001
                ans_errs.append(exc)

        t_blocked_ans = threading.Thread(target=_blocked_answer)
        t_blocked_ans.start()
        try:
            # Wait until PG18 shows answer_appeal waiting on the appeal_1 row lock
            deadline = time.monotonic() + 10.0
            waited = False
            while time.monotonic() < deadline:
                w = self.admin.execute(
                    "SELECT count(*) FROM pg_stat_activity "
                    "WHERE wait_event_type = 'Lock' AND query LIKE '%FROM spine.appeals%FOR UPDATE%'"
                ).fetchone()[0]
                if w >= 1:
                    waited = True
                    break
                time.sleep(0.03)
            self.assertTrue(waited, "answer_appeal did not block on appeal_1 FOR UPDATE")

            # While answer_appeal is blocked on appeal_1, POST /r/{receipt} does NOT wait
            # on spine.appeals; it completes 200 immediately, silently folding & dropping!
            fact_1bi = "Proof 1B-i new fact dropped while answer waited: marker_1bi_lost."
            with self._http() as c:
                r_sub_1bi = c.post(
                    f"/r/{rep_fold_win['receipt']}", data={"why": fact_1bi}
                )
            self.assertEqual(r_sub_1bi.status_code, 200)
            self.assertTrue(t_blocked_ans.is_alive())
        finally:
            holder_conn.rollback()

        t_blocked_ans.join(timeout=BOUND)
        self.assertEqual(ans_errs, [])
        self.assertEqual(ans_box["resp"].status_code, 200, ans_box["resp"].text)

        rows_1bi = self._q_ro(
            conn_lock,
            "SELECT appeal_id::text, state, answer_class, concerns->>'description' "
            "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s",
            tid_lock,
            rep_fold_win["card_id"],
        )
        self.assertEqual(
            rows_1bi, [(ap1_fold_win, "answered", "handling_was_wrong", c1_fold_win)]
        )
        self._audit_phrase_absent(conn_lock, tid_lock, "marker_1bi_lost")

        # Proof 1B-ii: Answer wins while open_appeal waits on advisory(tid:appeal)
        rep_open_win = self._file_report(
            "person-a-r1b-open@example.edu", "Fictional Proof 1B-ii gate hinge loose."
        )
        self._close_not_campus(DEAN, rep_open_win["card_id"], "Fictional 1B-ii close.")
        c1_open_win = "Proof 1B-ii Contest 1 original words."
        with self._http() as c:
            self.assertEqual(
                c.post(f"/r/{rep_open_win['receipt']}", data={"why": c1_open_win}).status_code,
                200,
            )
        self._reopen_card(OPS, rep_open_win["card_id"], "Fictional 1B-ii reopen.")
        ap1_open_win = self._open_appeals_for(OPS, rep_open_win["card_id"])[0]["appeal_id"]

        adv_holder = self._app_conn(tid_lock, autocommit=False)
        with adv_holder.cursor() as cur:
            cur.execute(
                "SELECT pg_advisory_xact_lock(hashtext(%s))",
                (f"{tid_lock}:appeal",),
            )

        fact_1bii = "Proof 1B-ii new fact opens appeal_2 after answer commits: marker_1bii_kept."
        sub_box: dict[str, httpx.Response] = {}
        sub_errs: list[BaseException] = []

        def _blocked_submit() -> None:
            try:
                with httpx.Client(base_url=self.server.base_url, timeout=BOUND) as c:
                    sub_box["resp"] = c.post(
                        f"/r/{rep_open_win['receipt']}", data={"why": fact_1bii}
                    )
            except BaseException as exc:  # noqa: BLE001
                sub_errs.append(exc)

        t_blocked_sub = threading.Thread(target=_blocked_submit)
        t_blocked_sub.start()
        try:
            deadline = time.monotonic() + 10.0
            waited_adv = False
            while time.monotonic() < deadline:
                w = self.admin.execute(
                    "SELECT count(*) FROM pg_stat_activity "
                    "WHERE wait_event_type = 'Lock' AND wait_event = 'advisory'"
                ).fetchone()[0]
                if w >= 1:
                    waited_adv = True
                    break
                time.sleep(0.03)
            self.assertTrue(waited_adv, "open_appeal did not wait on advisory :appeal lock")

            # answer_appeal does NOT take :appeal advisory lock -> commits 200 immediately!
            r_ans_1bii = self._answer_appeal(
                OPS, ap1_open_win, "handling_was_wrong", "Fictional 1B-ii answer commits first."
            )
            self.assertEqual(r_ans_1bii.status_code, 200, r_ans_1bii.text)
            self.assertTrue(t_blocked_sub.is_alive())
        finally:
            adv_holder.rollback()

        t_blocked_sub.join(timeout=BOUND)
        self.assertEqual(sub_errs, [])
        self.assertEqual(sub_box["resp"].status_code, 200, sub_box["resp"].text)
        self.assertIn(CONTEST_LIST, sub_box["resp"].text)

        rows_1bii = self._q_ro(
            conn_lock,
            "SELECT appeal_id::text, state, routed_to, answer_class, concerns->>'description' "
            "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s "
            "ORDER BY created_at, appeal_id",
            tid_lock,
            rep_open_win["card_id"],
        )
        self.assertEqual(len(rows_1bii), 2)
        self.assertEqual(
            rows_1bii[0], (ap1_open_win, "answered", OPS, "handling_was_wrong", c1_open_win)
        )
        self.assertEqual(rows_1bii[1][1:], ("routed", MORGAN, None, fact_1bii))
        self.assertEqual(
            self._snapshot_control_b(conn_lock, tid_lock, rep_b_lock["card_id"]),
            control_b_lock,
        )

        # --- Race 2: Two simultaneous POST /r/{receipt_A} with distinct ordinary facts (0 open appeals) ---
        tid_r2 = self._seed_campus("t04-race2")
        conn_r2 = self._app_conn(tid_r2)
        rep_r2 = self._file_report(
            "person-a-race2@example.edu", "Fictional Race 2 library ramp rail loose."
        )
        rep_b_r2 = self._file_report(
            "person-b-race2@example.edu", "Fictional Race 2 control B lawn sign."
        )
        control_b_r2 = self._snapshot_control_b(conn_r2, tid_r2, rep_b_r2["card_id"])

        self._close_not_campus(DEAN, rep_r2["card_id"], "Fictional Race 2 close.")
        self._reopen_card(DEAN, rep_r2["card_id"], "Fictional Race 2 reopen before any contest.")

        fact_alpha = "Race 2 distinct fact ALPHA: north entrance ramp bolt 11 sheared."
        fact_beta = "Race 2 distinct fact BETA: east stairwell landing lamp 14 flickers."
        barrier2 = threading.Barrier(2)
        r2_res: dict[str, httpx.Response] = {}
        r2_errs: list[BaseException] = []

        def _post_fact(label: str, text: str) -> None:
            try:
                with httpx.Client(base_url=self.server.base_url, timeout=BOUND) as c:
                    barrier2.wait(timeout=10.0)
                    r2_res[label] = c.post(f"/r/{rep_r2['receipt']}", data={"why": text})
            except BaseException as exc:  # noqa: BLE001
                r2_errs.append(exc)

        t_alpha = threading.Thread(target=_post_fact, args=("alpha", fact_alpha))
        t_beta = threading.Thread(target=_post_fact, args=("beta", fact_beta))
        t_alpha.start()
        t_beta.start()
        t_alpha.join(timeout=BOUND)
        t_beta.join(timeout=BOUND)

        self.assertEqual(r2_errs, [])
        self.assertEqual(r2_res["alpha"].status_code, 200)
        self.assertEqual(r2_res["beta"].status_code, 200)

        r2_rows = self._q_ro(
            conn_r2,
            "SELECT appeal_id::text, state, routed_to, concerns->>'description' "
            "FROM spine.appeals WHERE tenant_id = %s AND card_id = %s",
            tid_r2,
            rep_r2["card_id"],
        )
        self.assertEqual(len(r2_rows), 1)
        self.assertEqual(r2_rows[0][1:3], ("routed", OPS))
        kept_fact = r2_rows[0][3]
        self.assertIn(kept_fact, (fact_alpha, fact_beta))
        dropped_marker = "bolt 11 sheared" if kept_fact == fact_beta else "lamp 14 flickers"
        self._audit_phrase_absent(conn_r2, tid_r2, dropped_marker)

        self.assertEqual(
            self._q_ro(
                conn_r2,
                "SELECT count(*) FROM spine.appeal_clocks WHERE tenant_id = %s",
                tid_r2,
            )[0][0],
            1,
        )
        self.assertEqual(
            self._q_ro(
                conn_r2,
                "SELECT count(*) FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s AND literal = 'appeal.opened'",
                tid_r2,
                rep_r2["card_id"],
            )[0][0],
            1,
        )
        self.assertEqual(
            self._snapshot_control_b(conn_r2, tid_r2, rep_b_r2["card_id"]),
            control_b_r2,
        )
        print(
            f"[1056-race-2-simultaneous-posts] kept={'alpha' if kept_fact == fact_alpha else 'beta'} "
            "appeals=1 appeal_clocks=1 dropped_log_rows=0",
            flush=True,
        )

    # ── TEST 5 ────────────────────────────────────────────────────────────
    def test_05_supported_interface_and_authority_boundaries_plus_clocks(self) -> None:
        tid = self._seed_campus("t05-main")
        conn = self._app_conn(tid)

        rep_a = self._file_report(
            "person-a-t05@example.edu", "Fictional Willow Hall entry ramp tile cracked."
        )
        rep_b = self._file_report(
            "person-b-t05@example.edu", "Fictional Willow Hall control B planter chipped."
        )
        control_b_before = self._snapshot_control_b(conn, tid, rep_b["card_id"])

        self._close_not_campus(DEAN, rep_a["card_id"], "Fictional T05 initial close.")
        with self._http() as c:
            self.assertEqual(
                c.post(
                    f"/r/{rep_a['receipt']}",
                    data={"why": "T05 Contest 1: Willow Hall ramp is campus property."},
                ).status_code,
                200,
            )
        self._reopen_card(OPS, rep_a["card_id"], "Fictional T05 reopen for correction.")
        ap1 = self._open_appeals_for(OPS, rep_a["card_id"])[0]["appeal_id"]

        def _snap_state() -> tuple:
            return (
                self._q_ro(
                    conn,
                    "SELECT base, overlay, stale_pending, created_at FROM spine.cards "
                    "WHERE tenant_id = %s AND card_id = %s",
                    tid,
                    rep_a["card_id"],
                ),
                self._q_ro(
                    conn,
                    "SELECT appeal_id::text, state, routed_to, answer_class, answered_by, "
                    "created_at FROM spine.appeals WHERE tenant_id = %s ORDER BY appeal_id",
                    tid,
                ),
                self._q_ro(
                    conn,
                    "SELECT appeal_id::text, started_at, escalated_at, clock_minutes "
                    "FROM spine.appeal_clocks WHERE tenant_id = %s ORDER BY appeal_id",
                    tid,
                ),
                self._q_ro(
                    conn,
                    "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s",
                    tid,
                ),
                self._q_ro(
                    conn,
                    "SELECT count(*) FROM spine.event_staging "
                    "WHERE tenant_id = %s AND card_id = %s",
                    tid,
                    rep_a["card_id"],
                ),
            )

        baseline = _snap_state()
        total_staging_before_404 = self._q_ro(
            conn,
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s",
            tid,
        )[0][0]

        # 1) Forged / nonexistent / foreign-campus receipts -> flat 404 (byte-identical, 0 rows)
        forged_bad_mac = rep_a["receipt"][:-1] + ("A" if rep_a["receipt"][-1] != "A" else "B")
        nonexistent_signed = receipt_door.token(tid, str(uuid.uuid4()))
        foreign_campus_signed = receipt_door.token(str(uuid.uuid4()), rep_a["report_id"])
        expected_refused_html = receipt_door.refused_page()

        with self._http() as c:
            for bad_rcpt in (forged_bad_mac, nonexistent_signed, foreign_campus_signed):
                g = c.get(f"/r/{bad_rcpt}")
                self.assertEqual(g.status_code, 404)
                self.assertEqual(g.text, expected_refused_html)
                p = c.post(f"/r/{bad_rcpt}", data={"why": "Should never land."})
                self.assertEqual(p.status_code, 404)
                self.assertEqual(p.text, expected_refused_html)

        self.assertEqual(_snap_state(), baseline)
        self.assertEqual(
            self._q_ro(
                conn,
                "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s",
                tid,
            )[0][0],
            total_staging_before_404,
        )

        # 2) Empty / whitespace-only / overlong why (>20,000 chars) -> 422 preserving state & clocks
        with self._http() as c:
            for bad_why in ("", "   \t\n  ", "a" * 20_001):
                r422 = c.post(f"/r/{rep_a['receipt']}", data={"why": bad_why})
                self.assertEqual(r422.status_code, 422)
        self.assertEqual(_snap_state(), baseline)

        # 3) Non-form Content-Type -> 415 preserving state & clocks
        with self._http() as c:
            r415_json = c.post(
                f"/r/{rep_a['receipt']}",
                content=json.dumps({"why": "json rejected"}),
                headers={"Content-Type": "application/json"},
            )
            self.assertEqual(r415_json.status_code, 415)
            r415_text = c.post(
                f"/r/{rep_a['receipt']}",
                content="why=plain+text+rejected",
                headers={"Content-Type": "text/plain"},
            )
            self.assertEqual(r415_text.status_code, 415)
        self.assertEqual(_snap_state(), baseline)

        # 4) Contested-seat & non-holder authority refusals -> 403 preserving authority & clocks
        r_dean_ans = self._answer_appeal(
            DEAN, ap1, "handling_was_wrong", "Fictional: contested seat must be refused."
        )
        self.assertEqual(r_dean_ans.status_code, 403, r_dean_ans.text)
        self.assertEqual(r_dean_ans.json()["detail"]["code"], "contested")
        self.assertEqual(r_dean_ans.json()["detail"]["held_by"], OPS)
        self.assertFalse(r_dean_ans.json()["detail"]["may_take_over"])

        r_dean_take = self._as_operator(
            DEAN,
            "POST",
            f"/api/console/appeals/{ap1}/take-over",
            json={"reason": "Fictional: contested seat take-over must be refused."},
        )
        self.assertEqual(r_dean_take.status_code, 403, r_dean_take.text)
        self.assertEqual(r_dean_take.json()["detail"]["code"], "contested")

        r_morgan_ans = self._answer_appeal(
            MORGAN, ap1, "handling_was_wrong", "Fictional: non-holder must take over first."
        )
        self.assertEqual(r_morgan_ans.status_code, 403, r_morgan_ans.text)
        self.assertEqual(r_morgan_ans.json()["detail"]["code"], "not_yours")
        self.assertEqual(r_morgan_ans.json()["detail"]["held_by"], OPS)
        self.assertTrue(r_morgan_ans.json()["detail"]["may_take_over"])

        self.assertEqual(_snap_state(), baseline)

        # Answer appeal_1 lawfully -> open appeal_2 -> verify ops-lead is now 403 contested on appeal_2
        self.assertEqual(
            self._answer_appeal(
                OPS, ap1, "handling_was_wrong", "Fictional T05 lawful answer."
            ).status_code,
            200,
        )
        with self._http() as c:
            self.assertEqual(
                c.post(
                    f"/r/{rep_a['receipt']}",
                    data={"why": "T05 post-answer second fact after Willow reopen."},
                ).status_code,
                200,
            )
        ap2 = self._open_appeals_for(MORGAN, rep_a["card_id"])[0]["appeal_id"]
        r_ops_on_ap2 = self._answer_appeal(
            OPS, ap2, "handling_was_wrong", "Fictional: appeal_1 answerer is contested on appeal_2."
        )
        self.assertEqual(r_ops_on_ap2.status_code, 403, r_ops_on_ap2.text)
        self.assertEqual(r_ops_on_ap2.json()["detail"]["code"], "contested")
        self.assertEqual(r_ops_on_ap2.json()["detail"]["held_by"], MORGAN)
        self.assertFalse(r_ops_on_ap2.json()["detail"]["may_take_over"])

        # Person B control untouched on main tenant
        self.assertEqual(
            self._snapshot_control_b(conn, tid, rep_b["card_id"]), control_b_before
        )

        # 5) Live 240m appeal_clocks escalation via real worker.beat + GET /api/console/stale
        # Run on a fresh clock-probe campus so Control B above is never aged.
        # Step PG database clock back 241 minutes during setup, then restore real PG clock
        # BEFORE worker.beat, take-over, and answer so migration 0143's pg_catalog.clock_timestamp()
        # and session clock_timestamp() stay in full agreement.
        tid_clk = self._seed_campus("t05-clock")
        conn_clk = self._app_conn(tid_clk)
        self.addCleanup(db_util.reset_clock, conn_clk)
        db_util.step_clock(-241 * 60, conn_clk)
        try:
            rep_clk = self._file_report(
                "person-clk-t05@example.edu", "Fictional clock probe stairwell light out."
            )
            self._close_not_campus(DEAN, rep_clk["card_id"], "Fictional clock probe close.")
            with self._http() as c:
                self.assertEqual(
                    c.post(
                        f"/r/{rep_clk['receipt']}",
                        data={"why": "Clock probe Contest 1: stairwell light is ours."},
                    ).status_code,
                    200,
                )
            self._reopen_card(OPS, rep_clk["card_id"], "Fictional clock probe reopen.")
            ap_clk = self._open_appeals_for(OPS, rep_clk["card_id"])[0]["appeal_id"]
            started_before = self._q_ro(
                conn_clk,
                "SELECT started_at FROM spine.appeal_clocks "
                "WHERE tenant_id = %s AND appeal_id = %s",
                tid_clk,
                ap_clk,
            )[0][0]
        finally:
            db_util.reset_clock(conn_clk)

        # Now at real wall clock (241 minutes after started_before), run real worker.beat
        beat_out = self._run_beat(conn_clk, tid_clk, with_tsa=False)
        self.assertEqual(beat_out["appeal_clock"]["escalated"], 1, beat_out)

        clk_row = self._q_ro(
            conn_clk,
            "SELECT started_at, escalated_at, clock_minutes, clock_version "
            "FROM spine.appeal_clocks WHERE tenant_id = %s AND appeal_id = %s",
            tid_clk,
            ap_clk,
        )[0]
        self.assertEqual(clk_row[0], started_before)
        self.assertIsNotNone(clk_row[1])
        self.assertEqual(int(clk_row[2]), 240)
        self.assertEqual(clk_row[3], 1)

        # spine.escalation_tasks has 0 rows and stale_pending stays False
        self.assertEqual(
            self._q_ro(
                conn_clk,
                "SELECT count(*) FROM spine.escalation_tasks WHERE tenant_id = %s",
                tid_clk,
            )[0][0],
            0,
        )
        self.assertFalse(
            self._q_ro(
                conn_clk,
                "SELECT stale_pending FROM spine.cards "
                "WHERE tenant_id = %s AND card_id = %s",
                tid_clk,
                rep_clk["card_id"],
            )[0][0]
        )

        # GET /api/console/stale lists the overdue appeal with task_id=None
        stale_before = self._as_operator(OPS, "GET", "/api/console/stale")
        self.assertEqual(stale_before.status_code, 200, stale_before.text)
        stale_items = [
            t for t in stale_before.json()["tasks"] if t.get("appeal_id") == ap_clk
        ]
        self.assertEqual(len(stale_items), 1)
        self.assertIsNone(stale_items[0]["task_id"])
        self.assertEqual(stale_items[0]["kind"], escalation.APPEAL_KIND)
        self.assertEqual(stale_items[0]["held_by"], OPS)

        # Lawful take-over by case-morgan updates held_by on /stale without resetting clock
        take_r = self._as_operator(
            MORGAN,
            "POST",
            f"/api/console/appeals/{ap_clk}/take-over",
            json={"reason": "Fictional: covering overdue appeal while ops-lead is out."},
        )
        self.assertEqual(take_r.status_code, 200, take_r.text)
        self.assertEqual(take_r.json()["held_by"], MORGAN)
        self.assertEqual(take_r.json()["taken_from"], OPS)

        stale_taken = self._as_operator(MORGAN, "GET", "/api/console/stale")
        stale_taken_items = [
            t for t in stale_taken.json()["tasks"] if t.get("appeal_id") == ap_clk
        ]
        self.assertEqual(stale_taken_items[0]["held_by"], MORGAN)

        # Answering closes the stale entry immediately while appeal_clocks row stays immutable
        ans_clk = self._answer_appeal(
            MORGAN, ap_clk, "handling_was_wrong", "Fictional: answered after take-over."
        )
        self.assertEqual(ans_clk.status_code, 200, ans_clk.text)

        stale_after = self._as_operator(MORGAN, "GET", "/api/console/stale")
        self.assertEqual(
            [t for t in stale_after.json()["tasks"] if t.get("appeal_id") == ap_clk],
            [],
        )
        self.assertEqual(
            self._q_ro(
                conn_clk,
                "SELECT started_at, escalated_at, clock_minutes, clock_version "
                "FROM spine.appeal_clocks WHERE tenant_id = %s AND appeal_id = %s",
                tid_clk,
                ap_clk,
            )[0],
            clk_row,
        )

        # Because all 3 seats acted on rep_clk before a post-answer Contest 2,
        # Contest 2 opens UNHELD (state='opened', routed_to=None) with its own fresh clock
        with self._http() as c:
            r_unheld = c.post(
                f"/r/{rep_clk['receipt']}",
                data={"why": "Clock probe post-answer Contest 2 after all 3 seats acted."},
            )
            self.assertEqual(r_unheld.status_code, 200)
            self.assertIn(f"Contest 2: {UNHELD}", r_unheld.text)
            self.assertNotIn(f"Contest 2: {HELD}", r_unheld.text)

        ap2_clk_row = self._q_ro(
            conn_clk,
            "SELECT a.appeal_id::text, a.state, a.routed_to, k.started_at, k.escalated_at "
            "FROM spine.appeals a JOIN spine.appeal_clocks k "
            "ON k.tenant_id = a.tenant_id AND k.appeal_id = a.appeal_id "
            "WHERE a.tenant_id = %s AND a.card_id = %s AND a.appeal_id <> %s",
            tid_clk,
            rep_clk["card_id"],
            ap_clk,
        )[0]
        self.assertEqual(ap2_clk_row[1], "opened")
        self.assertIsNone(ap2_clk_row[2])
        self.assertGreater(ap2_clk_row[3], started_before)
        self.assertIsNone(ap2_clk_row[4])


if __name__ == "__main__":
    unittest.main()
