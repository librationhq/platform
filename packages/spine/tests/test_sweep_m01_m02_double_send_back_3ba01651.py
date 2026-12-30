"""Bounded M01/M02 member-side baseline observation suite on pinned main@3ba01651.

Baseline / integration observation only (no remedies, no tracked-file edits).
Exercises real PostgreSQL 18 under runtime role `spine_app` (NOSUPERUSER,
NOBYPASSRLS, FORCE ROW LEVEL SECURITY verified on spine.reports, spine.cards,
spine.intake_overflow, spine.events, spine.restore_reach_tasks), live loopback
FastAPI/uvicorn serving built web/dist + live API behind a local loopback HTTP
fault-injection proxy, and real headless Google Chrome 159 with a disposable
--user-data-dir profile deleted and verified absent in tearDownClass.

Scenarios:
- Scenario 1: Ordinary admission (admitted), Attempt 1 commits on service (200)
  but reply is withheld from browser -> edit last location ("Building North" ->
  "Building West") -> submit Attempt 2 -> real operator view (API + Chrome
  Storm.tsx, Escalations.tsx, Dispatch.tsx) -> member follows /r/<redacted>,
  /ask, /emergency-help and presses real Browser Back -> missing-route probes.
- Scenario 2: Comparison control where Attempt 1 never arrives at service.
- Scenario 3a & 3b: Ordinary intake damper channel-cap queue/overflow path
  (disposition="queued") for both withheld-after-commit and never-arrives,
  including pre-drain and post-drain operator view comparison.

Fictional data only (@example.edu addresses and dialable NANP 555-017x numbers;
no personal names; zero external navigation; never activates tel: or mailto:).
"""

from __future__ import annotations

import json
import os
import pathlib
import re
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import psycopg  # noqa: E402
import uvicorn  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as api  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT_ID = db_util.TENANT
OPERATOR_HANDLE = "dean-rivera"
OPERATOR_PASSWORD = "meridian-sandbox"
APP_ROLE_PASSWORD = "sweep-m01-m02-local-app-role"

INITIAL_REPORT = "Broken hallway handrail outside room 204 in Building North"
CORRECTED_REPORT = "Broken hallway handrail outside room 204 in Building West"

RLS_REQUIRED_TABLES = (
    "reports",
    "cards",
    "intake_overflow",
    "events",
    "restore_reach_tasks",
)

_RECEIPT_PATH_RE = re.compile(r"/r/[A-Za-z0-9_-]{43}")


def _redact_receipt(text: str) -> str:
    return _RECEIPT_PATH_RE.sub("/r/<redacted>", text)


def _record_observation(section: str, payload: dict) -> None:
    """Optionally append redacted structured observations when SWEEP_OBSERVATIONS_OUT is set."""
    out_path = os.environ.get("SWEEP_OBSERVATIONS_OUT")
    if not out_path:
        return
    p = pathlib.Path(out_path)
    existing: dict = {}
    if p.is_file():
        existing = json.loads(p.read_text(encoding="utf-8"))
    existing[section] = payload
    p.write_text(json.dumps(existing, indent=2, sort_keys=True), encoding="utf-8")


def _find_chrome() -> str:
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
    raise RuntimeError("No local Chrome/Chromium executable found")


class _PipeChrome:
    """Stdlib-only headless Chrome 159 driver over --remote-debugging-pipe with disposable profile."""

    def __init__(self, chrome_bin: str) -> None:
        self.profile_parent = tempfile.mkdtemp(prefix="libration-m01-m02-chrome-")
        self.profile_dir = os.path.join(self.profile_parent, "profile")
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
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost",
            f"--user-data-dir={self.profile_dir}",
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
                        raise RuntimeError(f"CDP {method} error: {data['error']}")
                    return data.get("result", {})
            rem = deadline - time.monotonic()
            if rem <= 0:
                raise TimeoutError(f"CDP {method} timed out after {timeout}s")
            ready, _, _ = select.select([self._from_r], [], [], min(0.2, rem))
            if ready:
                chunk = os.read(self._from_r, 65536)
                if not chunk:
                    err = self.proc.stderr.read().decode("utf-8", "replace") if self.proc.stderr else ""
                    raise RuntimeError(f"Chrome CDP pipe closed early: {err[-1000:]}")
                self._buf.extend(chunk)

    def new_page(self, *, width: int = 1280, height: int = 900) -> tuple[str, str]:
        tid = self.call("Target.createTarget", {"url": "about:blank"})["targetId"]
        sid = self.call("Target.attachToTarget", {"targetId": tid, "flatten": True})["sessionId"]
        self.call("Page.enable", session_id=sid)
        self.call("Runtime.enable", session_id=sid)
        self.call("Network.enable", session_id=sid)
        self.call(
            "Emulation.setDeviceMetricsOverride",
            {"width": width, "height": height, "deviceScaleFactor": 1, "mobile": False},
            session_id=sid,
        )
        # Capture pageshow.persisted across full reloads and bfcache restorations.
        self.call(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": (
                    "window.__pageshowEvents = window.__pageshowEvents || [];"
                    "window.addEventListener('pageshow', (e) => {"
                    "  const nav = performance.getEntriesByType('navigation')[0];"
                    "  window.__pageshowEvents.push({"
                    "    persisted: Boolean(e.persisted),"
                    "    path: location.pathname,"
                    "    navType: nav ? nav.type : null,"
                    "  });"
                    "});"
                )
            },
            session_id=sid,
        )
        return tid, sid

    def close_page(self, tid: str) -> None:
        try:
            self.call("Target.closeTarget", {"targetId": tid}, timeout=5.0)
        except Exception:
            pass

    def navigate(self, sid: str, url: str) -> None:
        res = self.call("Page.navigate", {"url": url}, session_id=sid)
        if res.get("errorText"):
            raise RuntimeError(f"Page.navigate({url}) failed: {res['errorText']}")

    def go_back(self, sid: str) -> dict:
        """Invoke real Chrome browser Back navigation via Page.navigateToHistoryEntry."""
        hist = self.call("Page.getNavigationHistory", session_id=sid)
        cur_idx = hist["currentIndex"]
        entries = hist["entries"]
        if cur_idx <= 0:
            raise RuntimeError(f"Cannot navigate Back from history index {cur_idx}: {entries}")
        prev_entry = entries[cur_idx - 1]
        self.call("Page.navigateToHistoryEntry", {"entryId": prev_entry["id"]}, session_id=sid)
        return {
            "fromPath": _redact_receipt(entries[cur_idx].get("url", "")),
            "toPath": _redact_receipt(prev_entry.get("url", "")),
        }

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
            try:
                val = self.eval_js(sid, expr)
                if val:
                    return val
            except RuntimeError:
                pass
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
        shutil.rmtree(self.profile_parent, ignore_errors=False)


class _LoopbackFaultProxy:
    """Local loopback HTTP/1.1 fault-injection reverse proxy recording every browser request."""

    def __init__(self, upstream_host: str, upstream_port: int) -> None:
        self.upstream_host = upstream_host
        self.upstream_port = upstream_port
        self._lock = threading.Lock()
        self._fault_mode: str | None = None
        self.records: list[dict] = []
        self._stop = False
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind(("127.0.0.1", 0))
        self._sock.listen(64)
        self.port = self._sock.getsockname()[1]
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()

    def arm_next_report_post(self, mode: str) -> None:
        if mode not in ("withhold_after_commit", "drop_before_upstream"):
            raise ValueError(f"Unsupported proxy fault mode: {mode}")
        with self._lock:
            self._fault_mode = mode

    def _consume_fault(self, method: str, path: str) -> str | None:
        if method == "POST" and path == "/api/reports":
            with self._lock:
                mode = self._fault_mode
                self._fault_mode = None
                return mode
        return None

    def post_report_count(self, *, upstream_only: bool = False) -> int:
        with self._lock:
            return sum(
                1
                for r in self.records
                if r["method"] == "POST"
                and r["path"] == "/api/reports"
                and (not upstream_only or r["upstream_reached"])
            )

    def snapshot_records(self) -> list[dict]:
        with self._lock:
            return [dict(r) for r in self.records]

    def _accept_loop(self) -> None:
        while not self._stop:
            try:
                client, _ = self._sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle_client, args=(client,), daemon=True).start()

    @staticmethod
    def _recv_http_message(sock: socket.socket) -> tuple[bytes, dict[str, str], bytes]:
        buf = bytearray()
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(65536)
            if not chunk:
                return b"", {}, b""
            buf.extend(chunk)
        sep = buf.index(b"\r\n\r\n")
        head_bytes = bytes(buf[:sep])
        body = bytearray(buf[sep + 4 :])
        lines = head_bytes.split(b"\r\n")
        headers: dict[str, str] = {}
        for line in lines[1:]:
            if b":" in line:
                k, v = line.split(b":", 1)
                headers[k.decode("latin-1").strip().lower()] = v.decode("latin-1").strip()
        if "content-length" in headers:
            needed = int(headers["content-length"])
            while len(body) < needed:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                body.extend(chunk)
        return head_bytes, headers, bytes(body)

    @staticmethod
    def _recv_upstream_response(sock: socket.socket) -> tuple[bytes, int, dict[str, str], bytes]:
        raw = bytearray()
        while True:
            chunk = sock.recv(65536)
            if not chunk:
                break
            raw.extend(chunk)
        data = bytes(raw)
        head, _, body = data.partition(b"\r\n\r\n")
        lines = head.split(b"\r\n")
        status_code = int(lines[0].split(b" ")[1]) if lines and len(lines[0].split(b" ")) >= 2 else 0
        headers: dict[str, str] = {}
        for line in lines[1:]:
            if b":" in line:
                k, v = line.split(b":", 1)
                headers[k.decode("latin-1").strip().lower()] = v.decode("latin-1").strip()
        return data, status_code, headers, body

    @staticmethod
    def _rewrite_head_connection_close(head_bytes: bytes) -> bytes:
        lines = head_bytes.split(b"\r\n")
        kept = [lines[0]]
        for line in lines[1:]:
            if line.lower().startswith(b"connection:"):
                continue
            kept.append(line)
        kept.append(b"Connection: close")
        return b"\r\n".join(kept)

    def _handle_client(self, client: socket.socket) -> None:
        client.settimeout(15.0)
        try:
            head_bytes, req_headers, req_body = self._recv_http_message(client)
            if not head_bytes:
                return
            req_line = head_bytes.split(b"\r\n", 1)[0].decode("latin-1")
            parts = req_line.split(" ")
            method = parts[0] if len(parts) >= 1 else ""
            raw_path = parts[1] if len(parts) >= 2 else ""
            path_only = raw_path.split("?", 1)[0]
            redacted_path = _redact_receipt(path_only)

            fault = self._consume_fault(method, path_only)
            if fault == "drop_before_upstream":
                with self._lock:
                    self.records.append(
                        {
                            "seq": len(self.records) + 1,
                            "method": method,
                            "path": redacted_path,
                            "req_body_len": len(req_body),
                            "upstream_reached": False,
                            "upstream_status": None,
                            "cache_control": None,
                            "action": "dropped_before_upstream",
                        }
                    )
                return

            forward_head = self._rewrite_head_connection_close(head_bytes)
            with socket.create_connection((self.upstream_host, self.upstream_port), timeout=15.0) as up:
                up.sendall(forward_head + b"\r\n\r\n" + req_body)
                resp_raw, status_code, resp_headers, resp_body = self._recv_upstream_response(up)

            upstream_disposition = None
            upstream_has_receipt = None
            if method == "POST" and path_only == "/api/reports" and status_code == 200:
                try:
                    parsed = json.loads(resp_body.decode("utf-8"))
                    upstream_disposition = parsed.get("disposition")
                    upstream_has_receipt = bool(parsed.get("receipt"))
                except Exception:
                    pass

            if fault == "withhold_after_commit":
                with self._lock:
                    self.records.append(
                        {
                            "seq": len(self.records) + 1,
                            "method": method,
                            "path": redacted_path,
                            "req_body_len": len(req_body),
                            "upstream_reached": True,
                            "upstream_status": status_code,
                            "upstream_disposition": upstream_disposition,
                            "upstream_has_receipt": upstream_has_receipt,
                            "cache_control": resp_headers.get("cache-control"),
                            "action": "withheld_after_commit",
                        }
                    )
                return

            # Preserve exact FastAPI response headers (including Cache-Control) and force close on this socket.
            resp_head, _, resp_payload = resp_raw.partition(b"\r\n\r\n")
            out_head = self._rewrite_head_connection_close(resp_head)
            client.sendall(out_head + b"\r\n\r\n" + resp_payload)
            with self._lock:
                self.records.append(
                    {
                        "seq": len(self.records) + 1,
                        "method": method,
                        "path": redacted_path,
                        "req_body_len": len(req_body),
                        "upstream_reached": True,
                        "upstream_status": status_code,
                        "upstream_disposition": upstream_disposition,
                        "upstream_has_receipt": upstream_has_receipt,
                        "cache_control": resp_headers.get("cache-control"),
                        "action": "forwarded",
                    }
                )
        except OSError:
            pass
        finally:
            try:
                client.close()
            except OSError:
                pass

    def close(self) -> None:
        self._stop = True
        try:
            self._sock.close()
        except OSError:
            pass
        self._thread.join(timeout=3.0)


class _BaselineRuntime:
    """Isolated runtime with PG18 spine_app role, FastAPI/uvicorn, loopback proxy, and Chrome 159."""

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
        os.environ["SPINE_SESSION_SECRET"] = "sweep-m01-m02-fixed-local-secret"

        self.app_conn = psycopg.connect(self.app_dsn, autocommit=True)
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,))

        # Verify web/dist already built from pinned commit 3ba01651 and mounted on api.app.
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

        self.proxy = _LoopbackFaultProxy("127.0.0.1", self.api_port)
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
            raise RuntimeError("FastAPI server failed to listen on local loopback")

        self.client = TestClient(api.app)
        self.chrome = _PipeChrome(_find_chrome())
        self.profile_parent = self.chrome.profile_parent

    def verify_spine_app_and_rls(self, case: unittest.TestCase) -> dict:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT current_user")
            current_role = cur.fetchone()[0]
        case.assertEqual(current_role, "spine_app")

        with self.owner_conn.cursor() as cur:
            cur.execute(
                "SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = 'spine_app'"
            )
            rolsuper, rolbypassrls = cur.fetchone()
            case.assertFalse(rolsuper, "spine_app must be NOSUPERUSER")
            case.assertFalse(rolbypassrls, "spine_app must be NOBYPASSRLS")

            rls_status = {}
            for table in RLS_REQUIRED_TABLES:
                cur.execute(
                    "SELECT c.relrowsecurity, c.relforcerowsecurity "
                    "FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                    "WHERE n.nspname = 'spine' AND c.relname = %s",
                    (table,),
                )
                rls_on, force_on = cur.fetchone()
                case.assertTrue(rls_on, f"RLS must be enabled on spine.{table}")
                case.assertTrue(force_on, f"FORCE ROW LEVEL SECURITY required on spine.{table}")
                rls_status[f"spine.{table}"] = {"rls": rls_on, "force_rls": force_on}
        return {
            "runtime_role": current_role,
            "rolsuper": rolsuper,
            "rolbypassrls": rolbypassrls,
            "tables": rls_status,
        }

    def db_counts(self) -> dict:
        with self.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (TENANT_ID,))
            cur.execute(
                "SELECT report_id::text, card_id::text, content_text FROM spine.reports "
                "WHERE tenant_id = %s ORDER BY received_at, report_id",
                (TENANT_ID,),
            )
            reports = cur.fetchall()
            cur.execute(
                "SELECT card_id::text, base, resolve, protect, overlay FROM spine.cards "
                "WHERE tenant_id = %s ORDER BY created_at, card_id",
                (TENANT_ID,),
            )
            cards = cur.fetchall()
            cur.execute(
                "SELECT overflow_id::text, priority, payload->>'content_text', "
                "drained_at IS NOT NULL, not_before IS NOT NULL "
                "FROM spine.intake_overflow WHERE tenant_id = %s ORDER BY enqueued_at, overflow_id",
                (TENANT_ID,),
            )
            overflow = cur.fetchall()
            cur.execute(
                "SELECT payload->>'cause' FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'degrade.entered' "
                "ORDER BY created_at, staging_id",
                (TENANT_ID,),
            )
            throttle_causes = [row[0] for row in cur.fetchall()]
            cur.execute(
                "SELECT count(*), "
                "count(*) FILTER (WHERE payload->>'scope' = 'receipt_door') "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND literal = 'access.member_view'",
                (TENANT_ID,),
            )
            member_views_total, member_views_receipt_door = cur.fetchone()
        return {
            "report_count": len(reports),
            "card_count": len(cards),
            "distinct_card_ids": len({r[1] for r in reports}),
            "north_reports": sum(1 for r in reports if r[2] == INITIAL_REPORT),
            "west_reports": sum(1 for r in reports if r[2] == CORRECTED_REPORT),
            "active_overflow_total": sum(1 for o in overflow if not o[3]),
            "active_overflow_north": sum(1 for o in overflow if not o[3] and o[2] == INITIAL_REPORT),
            "active_overflow_west": sum(1 for o in overflow if not o[3] and o[2] == CORRECTED_REPORT),
            "drained_overflow_total": sum(1 for o in overflow if o[3]),
            "overflow_priorities": sorted({o[1] for o in overflow if not o[3]}),
            "overflow_deferred_count": sum(1 for o in overflow if not o[3] and o[4]),
            "overflow_causes": sorted({c for c in throttle_causes if c}),
            "throttle_event_count": len(throttle_causes),
            "access_member_view_staged": member_views_total,
            "access_member_view_receipt_door": member_views_receipt_door,
        }

    def operator_api_snapshot(self) -> dict:
        self.client.cookies.clear()
        login = self.client.post(
            "/api/console/session/login",
            json={"handle": OPERATOR_HANDLE, "password": OPERATOR_PASSWORD},
        )
        assert login.status_code == 200, login.text
        q = self.client.get("/api/console/queue")
        assert q.status_code == 200, q.text
        q_json = q.json()
        esc = self.client.get("/api/console/escalations")
        assert esc.status_code == 200, esc.text
        disp = self.client.get("/api/console/dispatch")
        assert disp.status_code == 200, disp.text
        stale = self.client.get("/api/console/stale")
        assert stale.status_code == 200, stale.text
        rows = q_json["rows"]
        return {
            "queue_total": q_json["total"],
            "queue_rows_returned": len(rows),
            "queue_north_rows": sum(1 for r in rows if r.get("content_text") == INITIAL_REPORT),
            "queue_west_rows": sum(1 for r in rows if r.get("content_text") == CORRECTED_REPORT),
            "queue_report_counts_for_north_west": [
                {"text": r.get("content_text"), "report_count": r.get("report_count"), "base": r.get("base")}
                for r in rows
                if r.get("content_text") in (INITIAL_REPORT, CORRECTED_REPORT)
            ],
            "backlog": q_json["backlog"],
            "escalations_count": len(esc.json().get("escalations", [])),
            "dispatch_pages": len(disp.json().get("pages", [])),
            "dispatch_assignments": len(disp.json().get("assignments", [])),
            "dispatch_follow_ups": len(disp.json().get("follow_ups", [])),
            "stale_tasks": len(stale.json().get("tasks", [])),
        }

    def operator_chrome_snapshot(self) -> dict:
        """Sign into /console in real Chrome 159 and inspect rendered Storm, Escalations, and Dispatch."""
        tid, sid = self.chrome.new_page(width=1280, height=900)
        try:
            self.chrome.navigate(sid, f"{self.base_url}/console")
            self.chrome.wait_for(
                sid,
                "document.querySelector('#op-handle') !== null "
                "|| document.querySelector('section.storm .stormbrief, section.storm .esccalm') !== null",
            )
            if self.chrome.eval_js(sid, "document.querySelector('#op-handle') !== null"):
                self.chrome.eval_js(sid, "document.querySelector('#op-handle').focus()")
                self.chrome.insert_text(sid, OPERATOR_HANDLE)
                self.chrome.eval_js(sid, "document.querySelector('#op-password').focus()")
                self.chrome.insert_text(sid, OPERATOR_PASSWORD)
                self.chrome.press_key(sid, "Enter")
            self.chrome.wait_for(
                sid,
                "document.querySelector('section.storm .stormbrief, section.storm .esccalm') !== null",
            )
            self.chrome.wait_for(
                sid,
                "document.querySelector('section.escalations, section[aria-label*=\"Escalations\"], section.dispatch') !== null",
            )
            time.sleep(0.15)
            return self.chrome.eval_js(
                sid,
                """(() => {
                    const storm = document.querySelector('section.storm');
                    const brief = storm?.querySelector('.stormbrief')?.innerText?.trim() || null;
                    const calm = storm?.querySelector('.esccalm')?.innerText?.trim() || null;
                    const cardTexts = [...(storm?.querySelectorAll('.esccard .escwhy') || [])]
                        .map((el) => el.innerText.trim());
                    const escSection = [...document.querySelectorAll('section')]
                        .find((s) => (s.getAttribute('aria-label') || '').toLowerCase().includes('last inch')
                            || (s.getAttribute('aria-label') || '').toLowerCase().includes('escalation'));
                    const dispSection = document.querySelector('section.dispatch');
                    return {
                        stormBrief: brief,
                        stormCalm: calm,
                        stormRenderedCards: cardTexts.length,
                        stormNorthCards: cardTexts.filter((t) => t.endsWith('Building North')).length,
                        stormWestCards: cardTexts.filter((t) => t.endsWith('Building West')).length,
                        escalationsRows: escSection ? escSection.querySelectorAll('.esc').length : 0,
                        escalationsCalm: escSection?.querySelector('.esccalm')?.innerText?.trim() || null,
                        dispatchRows: dispSection ? dispSection.querySelectorAll('.esc').length : 0,
                        dispatchCalm: dispSection?.querySelector('.esccalm')?.innerText?.trim() || null,
                    };
                })()""",
            )
        finally:
            self.chrome.close_page(tid)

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
            self.client.close()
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


def _snapshot_member_form(chrome: _PipeChrome, sid: str) -> dict:
    raw = chrome.eval_js(
        sid,
        """(() => {
            const ta = document.querySelector('#content');
            const submit = document.querySelector('button[data-action-key="report-submit"]');
            const retry = document.querySelector('button[data-action-key="report-retry"]');
            const status = document.querySelector('#report-status');
            const prior = document.querySelector('.prior-receipt');
            const ae = document.activeElement;
            const links = [...document.querySelectorAll('a[href]')].map((a) => ({
                href: a.getAttribute('href') || '',
                text: (a.innerText || '').trim(),
                inHeader: Boolean(a.closest('#standing-safety')),
            }));
            const value = ta ? ta.value : null;
            const lines = value !== null ? value.split('\\n') : [];
            return {
                pathname: location.pathname,
                title: document.title,
                draftValue: value,
                lastLineVisible: lines.length ? lines[lines.length - 1] : null,
                submitPresent: submit !== null,
                submitDisabled: submit ? submit.disabled : null,
                submitText: submit ? submit.innerText.trim() : null,
                retryPresent: retry !== null,
                retryDisabled: retry ? retry.disabled : null,
                retryText: retry ? retry.innerText.trim() : null,
                failureBannerPresent: document.querySelector('.report-failure') !== null,
                statusText: status ? status.innerText.trim() : null,
                priorReceiptPresent: prior !== null,
                priorReceiptText: prior ? prior.innerText.trim() : null,
                receiptLinkCount: document.querySelectorAll('a[href^="/r/"]').length,
                contestFormPresent: document.querySelector('#contest-why') !== null,
                askLinkPresent: document.querySelector('a[href="/ask"]') !== null,
                activeTag: ae ? ae.tagName : null,
                activeId: ae ? ae.id : null,
                activeHref: ae ? ae.getAttribute('href') : null,
                activeText: ae ? (ae.innerText || '').trim().slice(0, 80) : null,
                localStorageLen: window.localStorage.length,
                sessionStorageLen: window.sessionStorage.length,
                cookieLen: document.cookie.length,
                links,
                pageshowEvents: window.__pageshowEvents || [],
            };
        })()""",
    )
    for item in raw.get("links", []):
        item["href"] = _redact_receipt(item["href"])
    for ev in raw.get("pageshowEvents", []):
        if isinstance(ev, dict) and ev.get("path"):
            ev["path"] = _redact_receipt(ev["path"])
    if raw.get("activeHref"):
        raw["activeHref"] = _redact_receipt(raw["activeHref"])
    return raw


def _tab_to_element(chrome: _PipeChrome, sid: str, predicate_js: str, max_tabs: int = 20) -> list[dict]:
    trail: list[dict] = []
    for _ in range(max_tabs):
        chrome.press_key(sid, "Tab")
        cur = chrome.eval_js(
            sid,
            """(() => {
                const a = document.activeElement;
                return a ? {
                    tag: a.tagName,
                    id: a.id || '',
                    href: a.getAttribute('href') || '',
                    actionKey: a.getAttribute('data-action-key') || '',
                    text: (a.innerText || '').trim().slice(0, 60),
                } : null;
            })()""",
        )
        if cur and cur.get("href"):
            cur["href"] = _redact_receipt(cur["href"])
        trail.append(cur)
        if chrome.eval_js(sid, predicate_js):
            return trail
    raise AssertionError(f"Tab did not reach target ({predicate_js}); trail={trail}")


def _keyboard_edit_north_to_west(chrome: _PipeChrome, sid: str) -> None:
    """Focus #content at end of text and replace trailing 'North' with 'West' using real keyboard keys."""
    chrome.eval_js(
        sid,
        """(() => {
            const ta = document.querySelector('#content');
            ta.focus();
            ta.setSelectionRange(ta.value.length, ta.value.length);
        })()""",
    )
    for _ in range(len("North")):
        chrome.press_key(sid, "Backspace", "Backspace", 8)
    chrome.insert_text(sid, "West")


def _drive_double_send_flow(
    case: unittest.TestCase,
    rt: _BaselineRuntime,
    *,
    fault_mode: str,
    expected_disposition: str,
) -> tuple[str, str, dict]:
    """Run the exact keyboard flow: Attempt 1 (faulted) -> edit North->West -> Attempt 2."""
    c = rt.chrome
    tid, sid = c.new_page(width=1280, height=900)
    c.navigate(sid, f"{rt.base_url}/")
    c.wait_for(sid, "document.querySelector('main h1')?.textContent === 'Report a campus issue'")
    c.wait_for(sid, "document.querySelector('section.intake-emergency-guidance') === null")

    # Keyboard-only entry into #content.
    _tab_to_element(c, sid, "document.activeElement?.id === 'content'")
    c.insert_text(sid, INITIAL_REPORT)

    rt.proxy.arm_next_report_post(fault_mode)
    _tab_to_element(c, sid, "document.activeElement?.getAttribute('data-action-key') === 'report-submit'")
    c.press_key(sid, "Enter")

    c.wait_for(sid, "document.querySelector('#report-status .report-failure') !== null")
    time.sleep(0.08)
    after_attempt1 = _snapshot_member_form(c, sid)
    case.assertEqual(after_attempt1["draftValue"], INITIAL_REPORT)
    case.assertTrue(after_attempt1["submitDisabled"])
    case.assertTrue(after_attempt1["retryPresent"])
    case.assertFalse(after_attempt1["retryDisabled"])
    case.assertEqual(after_attempt1["activeId"], "report-status")
    case.assertEqual(after_attempt1["receiptLinkCount"], 0)
    case.assertIn("We could not confirm that your report was received.", after_attempt1["statusText"])

    # Keyboard-edit ONLY the last location ("Building North" -> "Building West").
    _keyboard_edit_north_to_west(c, sid)
    time.sleep(0.08)
    after_edit = _snapshot_member_form(c, sid)
    case.assertEqual(after_edit["draftValue"], CORRECTED_REPORT)
    case.assertFalse(after_edit["retryPresent"], "Send report again must disappear once text is edited")
    case.assertFalse(after_edit["submitDisabled"], "Send report must re-enable once text is edited")
    case.assertTrue(
        after_edit["failureBannerPresent"],
        "Failure banner stays visible until the edited report is submitted",
    )

    # Deliberately submit Attempt 2 via keyboard on Send report.
    _tab_to_element(c, sid, "document.activeElement?.getAttribute('data-action-key') === 'report-submit'")
    c.press_key(sid, "Enter")
    if expected_disposition == "admitted":
        c.wait_for(sid, "document.querySelector('#report-status .banner--ok a[href^=\"/r/\"]') !== null")
    else:
        c.wait_for(
            sid,
            "(document.querySelector('#report-status')?.innerText || '').includes('Received, and waiting in line.')",
        )
    time.sleep(0.08)
    after_attempt2 = _snapshot_member_form(c, sid)
    case.assertEqual(after_attempt2["activeId"], "report-status")
    case.assertEqual(after_attempt2["draftValue"], CORRECTED_REPORT)

    return tid, sid, {
        "after_attempt1_failure": after_attempt1,
        "after_location_edit": after_edit,
        "after_attempt2_done": after_attempt2,
    }


def _fill_member_web_channel_cap(case: unittest.TestCase, rt: _BaselineRuntime) -> int:
    """Honestly fill the ordinary member_web damper cap (ADMISSION['unverified_per_window'] == 20)."""
    cap = damper.ADMISSION["unverified_per_window"]
    for idx in range(1, cap + 1):
        resp = rt.client.post(
            "/api/reports",
            json={
                "content_text": f"Routine campus walkway marker inspection item {idx:02d} at Courtyard Annex",
            },
        )
        case.assertEqual(resp.status_code, 200, resp.text)
        body = resp.json()
        case.assertEqual(body["disposition"], "admitted", f"cap fill #{idx} unexpected disposition: {body}")
    return cap


class Scenario1AdmittedWithheldAfterCommitTest(unittest.TestCase):
    """Scenario 1: Admitted report where Attempt 1 commits (200) with reply withheld -> edit -> Attempt 2 -> Back."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rt = _BaselineRuntime()

    @classmethod
    def tearDownClass(cls) -> None:
        profile_parent = cls.rt.profile_parent
        cls.rt.close()
        assert not os.path.exists(profile_parent), f"Disposable Chrome profile dir leaked: {profile_parent}"

    def test_scenario1_withheld_after_commit_operator_view_receipt_and_browser_back(self) -> None:
        rls_info = self.rt.verify_spine_app_and_rls(self)
        tid, sid, flow = _drive_double_send_flow(
            self,
            self.rt,
            fault_mode="withhold_after_commit",
            expected_disposition="admitted",
        )
        self.addCleanup(self.rt.chrome.close_page, tid)

        # Verify Attempt 1 committed durably before withheld reply and Attempt 2 created a 2nd unlinked card.
        proxy_after_a2 = self.rt.proxy.snapshot_records()
        posts_a2 = [r for r in proxy_after_a2 if r["method"] == "POST" and r["path"] == "/api/reports"]
        self.assertEqual(len(posts_a2), 2)
        self.assertEqual(posts_a2[0]["action"], "withheld_after_commit")
        self.assertEqual(posts_a2[0]["upstream_status"], 200)
        self.assertEqual(posts_a2[0]["upstream_disposition"], "admitted")
        self.assertEqual(posts_a2[1]["action"], "forwarded")
        self.assertEqual(posts_a2[1]["upstream_status"], 200)
        self.assertEqual(posts_a2[1]["upstream_disposition"], "admitted")

        db_state = self.rt.db_counts()
        self.assertEqual(db_state["report_count"], 2)
        self.assertEqual(db_state["card_count"], 2)
        self.assertEqual(db_state["distinct_card_ids"], 2)
        self.assertEqual(db_state["north_reports"], 1)
        self.assertEqual(db_state["west_reports"], 1)
        self.assertEqual(db_state["access_member_view_receipt_door"], 0)
        self.assertEqual(flow["after_attempt2_done"]["localStorageLen"], 0)
        self.assertEqual(flow["after_attempt2_done"]["sessionStorageLen"], 0)
        self.assertEqual(flow["after_attempt2_done"]["cookieLen"], 0)

        # Real operator view: API + Chrome 159 Storm.tsx, Escalations.tsx, Dispatch.tsx.
        op_api = self.rt.operator_api_snapshot()
        self.assertEqual(op_api["queue_total"], 2)
        self.assertEqual(op_api["queue_north_rows"], 1)
        self.assertEqual(op_api["queue_west_rows"], 1)
        self.assertEqual(op_api["escalations_count"], 0)
        self.assertEqual(op_api["dispatch_pages"], 0)
        self.assertEqual(op_api["dispatch_assignments"], 0)
        self.assertEqual(op_api["dispatch_follow_ups"], 0)
        self.assertEqual(op_api["stale_tasks"], 0)

        op_chrome = self.rt.operator_chrome_snapshot()
        self.assertEqual(op_chrome["stormRenderedCards"], 2)
        self.assertEqual(op_chrome["stormNorthCards"], 1)
        self.assertEqual(op_chrome["stormWestCards"], 1)
        self.assertEqual(op_chrome["escalationsRows"], 0)
        self.assertEqual(op_chrome["dispatchRows"], 0)

        # Member activates ONLY returned "Your report's status" link via keyboard Enter.
        c = self.rt.chrome
        _tab_to_element(c, sid, "(document.activeElement?.getAttribute('href') || '').startsWith('/r/')")
        c.press_key(sid, "Enter")
        c.wait_for(sid, "location.pathname.startsWith('/r/') && document.readyState === 'complete'")
        time.sleep(0.08)

        receipt_page = c.eval_js(
            sid,
            """(() => ({
                title: document.title,
                h1: document.querySelector('h1')?.innerText?.trim() || null,
                bodyText: document.body.innerText.trim(),
                contestFormPresent: document.querySelector('form textarea#why') !== null,
                activeTag: document.activeElement?.tagName || null,
                activeId: document.activeElement?.id || null,
                pageshowEvents: window.__pageshowEvents || [],
            }))()""",
        )
        for ev in receipt_page.get("pageshowEvents", []):
            if isinstance(ev, dict) and ev.get("path"):
                ev["path"] = _redact_receipt(ev["path"])
        self.assertEqual(receipt_page["title"], "Report status")
        self.assertIn("We have your report. It is with the campus.", receipt_page["bodyText"])
        self.assertIn(
            "Anyone with this link can see this page and contest in your name, so keep it to yourself.",
            receipt_page["bodyText"],
        )
        self.assertIn("DRAFT, not locked", receipt_page["bodyText"])
        self.assertTrue(receipt_page["contestFormPresent"])
        self.assertNotIn("Building North", receipt_page["bodyText"])
        self.assertNotIn("Building West", receipt_page["bodyText"])

        db_after_receipt = self.rt.db_counts()
        self.assertEqual(db_after_receipt["access_member_view_receipt_door"], 1)
        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=False), 2)

        # Real Browser Back from /r/<redacted> back to /.
        back_from_receipt_meta = c.go_back(sid)
        c.wait_for(sid, "location.pathname === '/' && document.querySelector('main h1') !== null")
        time.sleep(0.2)
        after_back_receipt = _snapshot_member_form(c, sid)
        tab_after_back_receipt = _tab_to_element(
            c, sid, "document.activeElement?.id === 'content'"
        )
        self.assertNotIn("Building North", after_back_receipt["draftValue"] or "")
        self.assertNotIn("Building North", after_back_receipt["statusText"] or "")
        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=False), 2)

        # Also follow /ask -> real Browser Back, and /emergency-help -> real Browser Back.
        _tab_to_element(c, sid, "document.activeElement?.getAttribute('href') === '/ask'")
        c.press_key(sid, "Enter")
        c.wait_for(sid, "location.pathname === '/ask' && document.readyState === 'complete'")
        time.sleep(0.08)
        ask_h1 = c.eval_js(sid, "document.querySelector('h1')?.innerText?.trim()")
        back_from_ask_meta = c.go_back(sid)
        c.wait_for(sid, "location.pathname === '/' && document.querySelector('main h1') !== null")
        time.sleep(0.15)
        after_back_ask = _snapshot_member_form(c, sid)
        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=False), 2)

        # Follow standing /emergency-help -> real Browser Back (never activating tel:).
        c.eval_js(sid, "document.body.focus()")
        _tab_to_element(c, sid, "document.activeElement?.getAttribute('href') === '/emergency-help'")
        c.press_key(sid, "Enter")
        c.wait_for(sid, "location.pathname === '/emergency-help' && document.querySelector('main[data-emergency-help]') !== null")
        time.sleep(0.08)
        back_from_help_meta = c.go_back(sid)
        c.wait_for(sid, "location.pathname === '/' && document.querySelector('main h1') !== null")
        time.sleep(0.15)
        after_back_help = _snapshot_member_form(c, sid)
        self.assertEqual(after_back_help["draftValue"], "")
        self.assertEqual(after_back_help["statusText"], "")
        self.assertEqual(after_back_help["receiptLinkCount"], 0)
        self.assertFalse(after_back_help["contestFormPresent"])
        self.assertEqual(after_back_help["activeHref"], "/emergency-help")
        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=False), 2)

        # Probe missing member routes and invalid receipt route explicitly.
        missing_routes: dict[str, dict] = {}
        for path in ("/my-reports", "/receipts", "/status", "/notices"):
            c.navigate(sid, f"{self.rt.base_url}{path}")
            c.wait_for(sid, "document.querySelector('main[data-standing-safety-fallback] h1') !== null")
            missing_routes[path] = c.eval_js(
                sid,
                """(() => ({
                    title: document.title,
                    h1: document.querySelector('main h1')?.innerText?.trim() || '',
                    fallback: document.querySelector('main[data-standing-safety-fallback]') !== null,
                }))()""",
            )
            self.assertTrue(missing_routes[path]["fallback"])
            self.assertEqual(missing_routes[path]["h1"], "That page does not exist")

        invalid_r_http = self.rt.client.get("/r/invalid")
        self.assertEqual(invalid_r_http.status_code, 404)
        c.navigate(sid, f"{self.rt.base_url}/r/invalid")
        c.wait_for(sid, "document.readyState === 'complete'")
        missing_routes["/r/invalid"] = {
            "http_status": invalid_r_http.status_code,
            "title": c.eval_js(sid, "document.title"),
            "h1": c.eval_js(sid, "document.querySelector('h1')?.innerText?.trim()"),
            "body_snippet": c.eval_js(sid, "document.body.innerText.trim().slice(0, 160)"),
        }

        all_proxy = self.rt.proxy.snapshot_records()
        root_cache_controls = sorted(
            {r["cache_control"] for r in all_proxy if r["method"] == "GET" and r["path"] == "/"},
            key=lambda x: "" if x is None else x,
        )
        receipt_cache_controls = sorted(
            {r["cache_control"] for r in all_proxy if r["method"] == "GET" and r["path"] == "/r/<redacted>"},
            key=lambda x: "" if x is None else x,
        )
        ask_cache_controls = sorted(
            {r["cache_control"] for r in all_proxy if r["method"] == "GET" and r["path"] == "/ask"},
            key=lambda x: "" if x is None else x,
        )
        self.assertEqual(receipt_cache_controls, ["no-store"])
        self.assertEqual(ask_cache_controls, ["no-store"])

        _record_observation(
            "scenario_1_admitted_withheld_after_commit",
            {
                "chrome_product": self.rt.chrome.product,
                "rls": rls_info,
                "flow": flow,
                "db_state": db_after_receipt,
                "operator_api": op_api,
                "operator_chrome": op_chrome,
                "receipt_page": receipt_page,
                "back_from_receipt": {
                    "meta": back_from_receipt_meta,
                    "state": after_back_receipt,
                    "tab_to_content_steps": len(tab_after_back_receipt),
                },
                "back_from_ask": {"ask_h1": ask_h1, "meta": back_from_ask_meta, "state": after_back_ask},
                "back_from_emergency_help": {"meta": back_from_help_meta, "state": after_back_help},
                "missing_routes": missing_routes,
                "headers": {
                    "root_cache_control": root_cache_controls,
                    "receipt_cache_control": receipt_cache_controls,
                    "ask_cache_control": ask_cache_controls,
                },
                "proxy_post_reports_total": self.rt.proxy.post_report_count(upstream_only=False),
                "proxy_post_reports_upstream": self.rt.proxy.post_report_count(upstream_only=True),
                "proxy_trace": [
                    {
                        "seq": r["seq"],
                        "method": r["method"],
                        "path": r["path"],
                        "upstream_reached": r["upstream_reached"],
                        "upstream_status": r["upstream_status"],
                        "cache_control": r["cache_control"],
                        "action": r["action"],
                    }
                    for r in all_proxy
                    if not r["path"].startswith("/assets/") and r["path"] != "/favicon.ico"
                ],
            },
        )


class Scenario2AdmittedNeverArrivesControlTest(unittest.TestCase):
    """Scenario 2 Comparison Control: Attempt 1 never reaches service -> edit -> Attempt 2 -> Back."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rt = _BaselineRuntime()

    @classmethod
    def tearDownClass(cls) -> None:
        profile_parent = cls.rt.profile_parent
        cls.rt.close()
        assert not os.path.exists(profile_parent), f"Disposable Chrome profile dir leaked: {profile_parent}"

    def test_scenario2_never_arrives_control_comparison(self) -> None:
        rls_info = self.rt.verify_spine_app_and_rls(self)
        tid, sid, flow = _drive_double_send_flow(
            self,
            self.rt,
            fault_mode="drop_before_upstream",
            expected_disposition="admitted",
        )
        self.addCleanup(self.rt.chrome.close_page, tid)

        # Verify Attempt 1 never arrived at FastAPI; only Attempt 2 ("Building West") exists in PG18 and operator views.
        db_state = self.rt.db_counts()
        self.assertEqual(db_state["report_count"], 1)
        self.assertEqual(db_state["card_count"], 1)
        self.assertEqual(db_state["north_reports"], 0)
        self.assertEqual(db_state["west_reports"], 1)

        op_api = self.rt.operator_api_snapshot()
        self.assertEqual(op_api["queue_total"], 1)
        self.assertEqual(op_api["queue_north_rows"], 0)
        self.assertEqual(op_api["queue_west_rows"], 1)
        self.assertEqual(op_api["escalations_count"], 0)
        self.assertEqual(op_api["dispatch_pages"], 0)
        self.assertEqual(op_api["dispatch_assignments"], 0)
        self.assertEqual(op_api["dispatch_follow_ups"], 0)
        self.assertEqual(op_api["stale_tasks"], 0)

        op_chrome = self.rt.operator_chrome_snapshot()
        self.assertEqual(op_chrome["stormRenderedCards"], 1)
        self.assertEqual(op_chrome["stormNorthCards"], 0)
        self.assertEqual(op_chrome["stormWestCards"], 1)

        # Follow returned /r/<redacted> via keyboard Enter, then real Browser Back.
        c = self.rt.chrome
        _tab_to_element(c, sid, "(document.activeElement?.getAttribute('href') || '').startsWith('/r/')")
        c.press_key(sid, "Enter")
        c.wait_for(sid, "location.pathname.startsWith('/r/') && document.readyState === 'complete'")
        time.sleep(0.08)

        back_meta = c.go_back(sid)
        c.wait_for(sid, "location.pathname === '/' && document.querySelector('main h1') !== null")
        time.sleep(0.2)
        after_back = _snapshot_member_form(c, sid)

        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=False), 2)
        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=True), 1)
        self.assertNotIn("Building North", after_back["draftValue"] or "")
        self.assertNotIn("Building North", after_back["statusText"] or "")

        _record_observation(
            "scenario_2_admitted_never_arrives_control",
            {
                "rls": rls_info,
                "flow": flow,
                "db_state": self.rt.db_counts(),
                "operator_api": op_api,
                "operator_chrome": op_chrome,
                "back_from_receipt": {"meta": back_meta, "state": after_back},
                "proxy_post_reports_total": self.rt.proxy.post_report_count(upstream_only=False),
                "proxy_post_reports_upstream": self.rt.proxy.post_report_count(upstream_only=True),
            },
        )


class Scenario3aQueuedWithheldAfterCommitTest(unittest.TestCase):
    """Scenario 3a: Ordinary channel-cap overflow where Attempt 1 queues (200) with reply withheld -> edit -> Attempt 2 queues."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rt = _BaselineRuntime()

    @classmethod
    def tearDownClass(cls) -> None:
        profile_parent = cls.rt.profile_parent
        cls.rt.close()
        assert not os.path.exists(profile_parent), f"Disposable Chrome profile dir leaked: {profile_parent}"

    def test_scenario3a_queued_withheld_after_commit_pre_and_post_drain(self) -> None:
        rls_info = self.rt.verify_spine_app_and_rls(self)
        cap = _fill_member_web_channel_cap(self, self.rt)
        self.assertEqual(cap, 20)

        tid, sid, flow = _drive_double_send_flow(
            self,
            self.rt,
            fault_mode="withhold_after_commit",
            expected_disposition="queued",
        )
        self.addCleanup(self.rt.chrome.close_page, tid)

        # Queued disposition shows waiting-in-line copy, NO /r/{receipt} link, NO contest form.
        done = flow["after_attempt2_done"]
        self.assertIn("Received, and waiting in line.", done["statusText"])
        self.assertEqual(done["receiptLinkCount"], 0)
        self.assertFalse(done["contestFormPresent"])
        self.assertTrue(done["askLinkPresent"])

        # Follow returned /ask control -> real Browser Back, confirming zero extra POST /api/reports.
        c = self.rt.chrome
        _tab_to_element(c, sid, "document.activeElement?.getAttribute('href') === '/ask'")
        c.press_key(sid, "Enter")
        c.wait_for(sid, "location.pathname === '/ask' && document.readyState === 'complete'")
        time.sleep(0.08)
        back_ask_meta = c.go_back(sid)
        c.wait_for(sid, "location.pathname === '/' && document.querySelector('main h1') !== null")
        time.sleep(0.2)
        after_back_ask = _snapshot_member_form(c, sid)
        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=False), 2)
        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=True), 2)
        self.assertNotIn("Building North", after_back_ask["draftValue"] or "")

        # Pre-drain DB & operator views: 20 admitted cap-fill cards + 2 active overflow rows (North & West).
        db_pre = self.rt.db_counts()
        self.assertEqual(db_pre["report_count"], 20)
        self.assertEqual(db_pre["card_count"], 20)
        self.assertEqual(db_pre["active_overflow_total"], 2)
        self.assertEqual(db_pre["active_overflow_north"], 1)
        self.assertEqual(db_pre["active_overflow_west"], 1)
        self.assertEqual(db_pre["overflow_causes"], ["channel_cap"])

        op_api_pre = self.rt.operator_api_snapshot()
        self.assertEqual(op_api_pre["queue_total"], 20)
        self.assertEqual(op_api_pre["backlog"]["waiting"], 2)
        self.assertEqual(op_api_pre["backlog"]["waiting_deferred"], 0)
        self.assertEqual(op_api_pre["backlog"]["waiting_tripwire"], 0)
        self.assertEqual(op_api_pre["escalations_count"], 0)
        self.assertEqual(op_api_pre["dispatch_pages"], 0)
        self.assertEqual(op_api_pre["dispatch_assignments"], 0)
        self.assertEqual(op_api_pre["dispatch_follow_ups"], 0)
        self.assertEqual(op_api_pre["stale_tasks"], 0)

        op_chrome_pre = self.rt.operator_chrome_snapshot()
        self.assertEqual(op_chrome_pre["stormRenderedCards"], 20)
        self.assertEqual(op_chrome_pre["stormNorthCards"], 0)
        self.assertEqual(op_chrome_pre["stormWestCards"], 0)
        self.assertIn("2 more submissions wait behind it.", op_chrome_pre["stormBrief"] or "")

        # Run real damper.drain_overflow under spine_app runtime role.
        drained = damper.drain_overflow(
            self.rt.app_conn,
            tenant_id=TENANT_ID,
            source_channel="member_web",
            limit=10,
        )
        self.assertEqual(len(drained), 2)

        db_post = self.rt.db_counts()
        self.assertEqual(db_post["report_count"], 22)
        self.assertEqual(db_post["card_count"], 22)
        self.assertEqual(db_post["north_reports"], 1)
        self.assertEqual(db_post["west_reports"], 1)
        self.assertEqual(db_post["active_overflow_total"], 0)
        self.assertEqual(db_post["drained_overflow_total"], 2)

        op_api_post = self.rt.operator_api_snapshot()
        self.assertEqual(op_api_post["queue_total"], 22)
        self.assertEqual(op_api_post["queue_north_rows"], 1)
        self.assertEqual(op_api_post["queue_west_rows"], 1)
        self.assertEqual(op_api_post["backlog"]["waiting"], 0)

        op_chrome_post = self.rt.operator_chrome_snapshot()
        self.assertEqual(op_chrome_post["stormRenderedCards"], 22)
        self.assertEqual(op_chrome_post["stormNorthCards"], 1)
        self.assertEqual(op_chrome_post["stormWestCards"], 1)

        _record_observation(
            "scenario_3a_queued_withheld_after_commit",
            {
                "rls": rls_info,
                "channel_cap_filled": cap,
                "flow": flow,
                "back_from_ask": {"meta": back_ask_meta, "state": after_back_ask},
                "db_pre_drain": db_pre,
                "operator_api_pre_drain": op_api_pre,
                "operator_chrome_pre_drain": op_chrome_pre,
                "drained_count": len(drained),
                "db_post_drain": db_post,
                "operator_api_post_drain": op_api_post,
                "operator_chrome_post_drain": op_chrome_post,
                "proxy_post_reports_total": self.rt.proxy.post_report_count(upstream_only=False),
                "proxy_post_reports_upstream": self.rt.proxy.post_report_count(upstream_only=True),
            },
        )


class Scenario3bQueuedNeverArrivesTest(unittest.TestCase):
    """Scenario 3b: Ordinary channel-cap overflow where Attempt 1 never arrives -> edit -> Attempt 2 queues."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.rt = _BaselineRuntime()

    @classmethod
    def tearDownClass(cls) -> None:
        profile_parent = cls.rt.profile_parent
        cls.rt.close()
        assert not os.path.exists(profile_parent), f"Disposable Chrome profile dir leaked: {profile_parent}"

    def test_scenario3b_queued_never_arrives_pre_and_post_drain(self) -> None:
        rls_info = self.rt.verify_spine_app_and_rls(self)
        cap = _fill_member_web_channel_cap(self, self.rt)
        self.assertEqual(cap, 20)

        tid, sid, flow = _drive_double_send_flow(
            self,
            self.rt,
            fault_mode="drop_before_upstream",
            expected_disposition="queued",
        )
        self.addCleanup(self.rt.chrome.close_page, tid)

        done = flow["after_attempt2_done"]
        self.assertIn("Received, and waiting in line.", done["statusText"])
        self.assertEqual(done["receiptLinkCount"], 0)
        self.assertFalse(done["contestFormPresent"])

        # Follow /ask -> real Browser Back.
        c = self.rt.chrome
        _tab_to_element(c, sid, "document.activeElement?.getAttribute('href') === '/ask'")
        c.press_key(sid, "Enter")
        c.wait_for(sid, "location.pathname === '/ask' && document.readyState === 'complete'")
        time.sleep(0.08)
        back_ask_meta = c.go_back(sid)
        c.wait_for(sid, "location.pathname === '/' && document.querySelector('main h1') !== null")
        time.sleep(0.2)
        after_back_ask = _snapshot_member_form(c, sid)
        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=False), 2)
        self.assertEqual(self.rt.proxy.post_report_count(upstream_only=True), 1)

        # Pre-drain: 20 cap-fill cards + 1 active overflow row ("Building West" ONLY).
        db_pre = self.rt.db_counts()
        self.assertEqual(db_pre["report_count"], 20)
        self.assertEqual(db_pre["active_overflow_total"], 1)
        self.assertEqual(db_pre["active_overflow_north"], 0)
        self.assertEqual(db_pre["active_overflow_west"], 1)
        self.assertEqual(db_pre["overflow_causes"], ["channel_cap"])

        op_api_pre = self.rt.operator_api_snapshot()
        self.assertEqual(op_api_pre["queue_total"], 20)
        self.assertEqual(op_api_pre["backlog"]["waiting"], 1)
        self.assertEqual(op_api_pre["backlog"]["waiting_deferred"], 0)
        self.assertEqual(op_api_pre["backlog"]["waiting_tripwire"], 0)

        op_chrome_pre = self.rt.operator_chrome_snapshot()
        self.assertEqual(op_chrome_pre["stormRenderedCards"], 20)
        self.assertIn("1 more submission waits behind it.", op_chrome_pre["stormBrief"] or "")

        drained = damper.drain_overflow(
            self.rt.app_conn,
            tenant_id=TENANT_ID,
            source_channel="member_web",
            limit=10,
        )
        self.assertEqual(len(drained), 1)

        db_post = self.rt.db_counts()
        self.assertEqual(db_post["report_count"], 21)
        self.assertEqual(db_post["card_count"], 21)
        self.assertEqual(db_post["north_reports"], 0)
        self.assertEqual(db_post["west_reports"], 1)
        self.assertEqual(db_post["active_overflow_total"], 0)

        op_api_post = self.rt.operator_api_snapshot()
        self.assertEqual(op_api_post["queue_total"], 21)
        self.assertEqual(op_api_post["queue_north_rows"], 0)
        self.assertEqual(op_api_post["queue_west_rows"], 1)
        self.assertEqual(op_api_post["backlog"]["waiting"], 0)

        op_chrome_post = self.rt.operator_chrome_snapshot()
        self.assertEqual(op_chrome_post["stormRenderedCards"], 21)
        self.assertEqual(op_chrome_post["stormNorthCards"], 0)
        self.assertEqual(op_chrome_post["stormWestCards"], 1)

        _record_observation(
            "scenario_3b_queued_never_arrives",
            {
                "rls": rls_info,
                "channel_cap_filled": cap,
                "flow": flow,
                "back_from_ask": {"meta": back_ask_meta, "state": after_back_ask},
                "db_pre_drain": db_pre,
                "operator_api_pre_drain": op_api_pre,
                "operator_chrome_pre_drain": op_chrome_pre,
                "drained_count": len(drained),
                "db_post_drain": db_post,
                "operator_api_post_drain": op_api_post,
                "operator_chrome_post_drain": op_chrome_post,
                "proxy_post_reports_total": self.rt.proxy.post_report_count(upstream_only=False),
                "proxy_post_reports_upstream": self.rt.proxy.post_report_count(upstream_only=True),
            },
        )


if __name__ == "__main__":
    unittest.main()
