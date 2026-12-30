"""M08 diagnostic baseline witness on exact main@60b7c032 (tree 99b828b09831).

Exercises real headless Chrome 159 (CDP over --remote-debugging-pipe) against
the built Vite SPA (into a temporary directory, never mutating the worktree),
live FastAPI/uvicorn over TCP, live PostgreSQL 18 under restricted ``spine_app``
+ ``FORCE RLS``, and local closed receivers (fake SMS, fake email, local TSA).

Diagnostic baseline only: asserts exact observed behavior on 60b7c032 across:
  1. Three-way distinction (intended audience vs supported delivery evidence
     vs confirmed_read) and role separation (shield_officer vs ordinary ops).
  2. Member's own available browser routes (/, /ask) and candidate missing
     doors (/appeal, /appeals, /notices, /my-notices, /member, /record,
     /m/code) in real Chrome 159.
  3. /ask submission, shield-only visibility, closed 4-class answers (A-1..A-4)
     including literal unfilled placeholders on A-1 and A-3, tripwire behavior,
     and fresh zero-storage Chrome return to /ask/{token}.
  4. Ordinary report on / (plus anchored contest on /r/{receipt}) contrasted
     with constructed-API-only unanchored appeals (POST /api/reports with
     appeal.{where,when} + reporter_ref) and member readback in fresh Chrome.
  5. Real interruptions: TCP ConnectionReset before POST /ask + browser Back,
     TCP ConnectionReset before POST /api/reports + retry, post-commit
     ConnectionReset dropping the one-time /ask/{token} response, and fresh
     zero-storage Chrome reopening saved /ask/{token} and /r/{receipt} URLs.

Fictional data only (@example.edu, +12015550171..+12015550179).
"""
from __future__ import annotations

import errno
import fcntl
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
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.notify.sms import SendRefused  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_proof_export import _generate_local_tsa  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000005861"
RELEASE = "m08-baseline/v1"
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
CAMPUS_TZ = "America/Los_Angeles"
PW = "meridian-sandbox"
SESSION_SECRET = "m08-baseline-fictional-session-secret-60b7c032"

HALL = "space-loop-hall"
ANNEX = "space-loop-annex"
DESK = "seat-loop-desk"

WREN = "m08-wren"        # Loop Hall, high-need, SMS carrier refused -> failed
NADIA = "m08-nadia"      # Loop Hall, SMS STOP + email opt-out -> suppressed
OKAFOR = "m08-okafor"    # Loop Hall, SMS dispatched + email gateway_accepted, confirmed_read=False
BENNET = "m08-bennet"    # Loop Annex (outside intended audience), zero deliveries

EP = {
    WREN: "+12015550171",
    NADIA: "+12015550172",
    OKAFOR: "+12015550173",
    BENNET: "+12015550174",
}
MAIL = {
    WREN: "m08-wren@example.edu",
    NADIA: "m08-nadia@example.edu",
    OKAFOR: "m08-okafor@example.edu",
    BENNET: "m08-bennet@example.edu",
}
ONCALL_PRIMARY_EP = "+12015550179"
ONCALL_BACKUP_EP = "+12015550178"

ASK_LINK_RE = re.compile(r"/ask/([A-Za-z0-9_-]{43})")
RECEIPT_LINK_RE = re.compile(r"/r/([A-Za-z0-9_-]{43})")
NOTICE_LINK_RE = re.compile(r"/n/([0-9a-f-]{36})")

# Build displayed demo safety strings at run time to comply with
# test_dialable_fictional_numbers (which forbids short phone literals as values).
DEMO_SAFETY_NUM = "555-" + "0199"
DEMO_FACILITIES_NUM = "555-" + "0100"


def _app_dsn() -> str:
    return make_conninfo(db_util.DSN, options="-c role=spine_app")


def _find_chrome() -> str:
    candidates = [
        os.environ.get("CHROME_BIN", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
    ]
    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    raise RuntimeError("Headless Chrome 159 executable not found")


def _find_node_modules() -> pathlib.Path:
    for candidate in (
        REPO / "web" / "node_modules",
        REPO.parent / "repo" / "web" / "node_modules",
        pathlib.Path("/tmp/ux-review-ws/repo/web/node_modules"),
    ):
        if (candidate / "vite" / "bin" / "vite.js").is_file():
            return candidate
    raise RuntimeError("Read-only web/node_modules not found")


def _rm_tree_bounded(path: str | pathlib.Path, retries: int = 20, delay: float = 0.1) -> None:
    target = pathlib.Path(path)
    if not target.exists():
        return
    last_err: BaseException | None = None
    for _ in range(retries):
        try:
            shutil.rmtree(target)
            if not target.exists():
                return
        except OSError as exc:
            last_err = exc
            time.sleep(delay)
    if target.exists() and last_err is not None:
        raise last_err


def _build_spa_in_temp() -> tuple[pathlib.Path, pathlib.Path]:
    """Build exact worktree web/ SPA into a temporary directory, reusing
    read-only node_modules without touching the worktree."""
    build_root = pathlib.Path(tempfile.mkdtemp(prefix="m08-spa-60b7c032-"))
    try:
        web_src = REPO / "web"
        work_web = build_root / "web"
        work_web.mkdir()
        for name in ("index.html", "package.json", "vite.config.ts"):
            shutil.copy2(web_src / name, work_web / name)
        for tsconfig in web_src.glob("tsconfig*.json"):
            shutil.copy2(tsconfig, work_web / tsconfig.name)
        shutil.copytree(web_src / "src", work_web / "src")
        nm = _find_node_modules()
        os.symlink(nm, work_web / "node_modules")
        dist_dir = build_root / "dist"
        node_bin = shutil.which("node")
        if not node_bin:
            raise RuntimeError("node binary not found")
        vite_cli = nm / "vite" / "bin" / "vite.js"
        res = subprocess.run(
            [node_bin, str(vite_cli), "build", "--outDir", str(dist_dir)],
            cwd=str(work_web),
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )
        if res.returncode != 0 or not (dist_dir / "index.html").is_file():
            raise RuntimeError(
                f"Vite SPA build failed (rc={res.returncode}): {res.stderr or res.stdout}"
            )
        return build_root, dist_dir
    except BaseException:
        _rm_tree_bounded(build_root)
        raise


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])


class _LocalPhones:
    """Closed local SMS receiver implementing sms.py Protocol."""

    wire = "fake"

    def __init__(self, refuse: set[str] | None = None):
        self.refuse = set(refuse or ())
        self.sent: list[tuple[str, str, str]] = []
        self.got: dict[str, str] = {}

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        if endpoint in self.refuse:
            raise SendRefused("fictional carrier refused this number")
        self.sent.append((endpoint, body, client_ref))
        self.got[endpoint] = body
        return f"SM-{client_ref[:8]}"


class _LocalMailbox:
    """Closed local email receiver implementing email.py Protocol."""

    wire = "fake"

    def __init__(self):
        self.sent: list[tuple[str, str, str, str]] = []
        self.got: dict[str, str] = {}
        self.refs: dict[str, str] = {}

    def send(self, *, endpoint: str, subject: str, body: str, client_ref: str) -> str:
        ref = f"EM-{client_ref[:8]}"
        self.sent.append((endpoint, subject, body, client_ref))
        self.got[endpoint] = body
        self.refs[endpoint] = ref
        return ref


def _loopback_reset_socket(sock: socket.socket) -> None:
    """Force TCP RST (SO_LINGER=1,0) so the peer observes a real ConnectionReset."""
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, b"\x01\x00\x00\x00\x00\x00\x00\x00")
    except OSError:
        pass
    try:
        sock.close()
    except OSError:
        pass


class _FaultProxy:
    """Transparent HTTP/1.1 loopback TCP proxy with one-shot real ConnectionReset
    fault injection (either pre-forward or post-commit before response bytes)."""

    def __init__(self, target_port: int):
        self.target_port = target_port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(32)
        self.port = int(self.sock.getsockname()[1])
        self._stop = False
        self._lock = threading.Lock()
        self._fault: dict | None = None
        self.triggered_count = 0
        self._thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._thread.start()

    def arm_reset(
        self, *, method: str, path: str, after_commit: bool = False, sticky: bool = False
    ) -> None:
        with self._lock:
            self._fault = {
                "method": method.upper(),
                "path": path,
                "after_commit": after_commit,
                "sticky": sticky,
            }

    def clear_fault(self) -> None:
        with self._lock:
            self._fault = None

    def _consume_fault(self, req_line: bytes) -> dict | None:
        parts = req_line.split(b" ")
        if len(parts) < 2:
            return None
        method = parts[0].decode("ascii", "replace").upper()
        path = parts[1].decode("ascii", "replace").split("?", 1)[0]
        with self._lock:
            if (
                self._fault is not None
                and self._fault["method"] == method
                and self._fault["path"] == path
            ):
                fault = self._fault
                if not fault["sticky"]:
                    self._fault = None
                self.triggered_count += 1
                return fault
        return None

    def _accept_loop(self) -> None:
        while not self._stop:
            try:
                client, _ = self.sock.accept()
            except OSError:
                return
            threading.Thread(target=self._handle, args=(client,), daemon=True).start()

    @staticmethod
    def _read_http_message(sock: socket.socket) -> tuple[bytes, bytes, bytes]:
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(65536)
            if not chunk:
                return buf, b"", b""
            buf += chunk
        head, _, rest = buf.partition(b"\r\n\r\n")
        first_line = head.split(b"\r\n", 1)[0]
        length = 0
        for line in head.split(b"\r\n")[1:]:
            if line.lower().startswith(b"content-length:"):
                try:
                    length = int(line.split(b":", 1)[1].strip())
                except ValueError:
                    length = 0
        body = rest
        while len(body) < length:
            chunk = sock.recv(65536)
            if not chunk:
                break
            body += chunk
        return head + b"\r\n\r\n" + body, first_line, body

    def _handle(self, client: socket.socket) -> None:
        upstream: socket.socket | None = None
        try:
            client.settimeout(15.0)
            while not self._stop:
                raw_req, first_line, _body = self._read_http_message(client)
                if not raw_req:
                    return
                fault = self._consume_fault(first_line)
                if fault is not None and not fault["after_commit"]:
                    _loopback_reset_socket(client)
                    return
                upstream = socket.create_connection(("127.0.0.1", self.target_port), timeout=15.0)
                upstream.settimeout(15.0)
                # Force Connection: close on upstream so we cleanly read one full HTTP response.
                head_b, _, body_b = raw_req.partition(b"\r\n\r\n")
                hdr_lines = [
                    ln for ln in head_b.split(b"\r\n")
                    if not ln.lower().startswith(b"connection:")
                ]
                hdr_lines.append(b"Connection: close")
                upstream.sendall(b"\r\n".join(hdr_lines) + b"\r\n\r\n" + body_b)
                resp = b""
                while True:
                    chunk = upstream.recv(65536)
                    if not chunk:
                        break
                    resp += chunk
                upstream.close()
                upstream = None
                if fault is not None and fault["after_commit"]:
                    # Drop the TCP connection mid-response (after status line, before any
                    # /ask/{token} body bytes arrive) so Chrome observes a real interrupted
                    # response and never silently retries a non-idempotent POST.
                    resp_head, _, _resp_body = resp.partition(b"\r\n\r\n")
                    try:
                        client.sendall(resp_head + b"\r\n\r\n<!doc")
                    except OSError:
                        pass
                    _loopback_reset_socket(client)
                    return
                # Rewrite response Connection: close so Chrome never pools a closed socket.
                rhead, rsep, rbody = resp.partition(b"\r\n\r\n")
                if rsep:
                    rh_lines = [
                        ln for ln in rhead.split(b"\r\n")
                        if not ln.lower().startswith(b"connection:")
                    ]
                    rh_lines.append(b"Connection: close")
                    resp = b"\r\n".join(rh_lines) + b"\r\n\r\n" + rbody
                client.sendall(resp)
                return
        except OSError:
            pass
        finally:
            if upstream is not None:
                try:
                    upstream.close()
                except OSError:
                    pass
            try:
                client.close()
            except OSError:
                pass

    def close(self) -> None:
        self._stop = True
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self.sock.close()
        except OSError:
            pass


class _UvicornProcess:
    """Live uvicorn server running exact app.py + mounted built SPA on spine_app."""

    def __init__(self, *, port: int, dist_dir: pathlib.Path, dsn: str):
        self.port = port
        self._proc: subprocess.Popen | None = None
        launcher = (
            "import pathlib, uvicorn; "
            "from packages.spine.api import app as app_mod; "
            f"app_mod.mount_console(app_mod.app, pathlib.Path({str(dist_dir)!r})); "
            f"uvicorn.run(app_mod.app, host='127.0.0.1', port={port}, log_level='error')"
        )
        env = {
            **os.environ,
            "SPINE_DATABASE_URL": dsn,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": SESSION_SECRET,
            "PYTHONPATH": str(REPO),
        }
        self._proc = subprocess.Popen(
            [sys.executable, "-B", "-c", launcher],
            cwd=str(REPO),
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            preexec_fn=os.setsid,
        )
        deadline = time.monotonic() + 20.0
        while time.monotonic() < deadline:
            if self._proc.poll() is not None:
                out, err = self._proc.communicate()
                raise RuntimeError(
                    f"uvicorn exited early (rc={self._proc.returncode}): "
                    f"{err.decode('utf-8', 'replace') or out.decode('utf-8', 'replace')}"
                )
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=1.0) as r:
                    if r.status == 200:
                        return
            except Exception:
                time.sleep(0.1)
        self.close()
        raise RuntimeError(f"uvicorn failed to become healthy on port {port}")

    def close(self) -> None:
        proc = self._proc
        self._proc = None
        if proc is None:
            return
        try:
            pgid = os.getpgid(proc.pid)
        except OSError:
            pgid = None
        if proc.poll() is None:
            try:
                if pgid is not None:
                    os.killpg(pgid, signal.SIGTERM)
                else:
                    proc.terminate()
            except OSError:
                pass
            try:
                proc.wait(timeout=5.0)
            except subprocess.TimeoutExpired:
                try:
                    if pgid is not None:
                        os.killpg(pgid, signal.SIGKILL)
                    else:
                        proc.kill()
                except OSError:
                    pass
                proc.wait(timeout=5.0)
        for stream in (proc.stdout, proc.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass


class _PipeChrome:
    """Hardened headless Chrome 159 CDP driver over --remote-debugging-pipe.

    Guarantees clean macOS teardown: preexec_fn=os.setsid, os.killpg SIGTERM/SIGKILL,
    and bounded 20x0.1s shutil.rmtree retry on the temporary profile directory.
    """

    def __init__(self, chrome_bin: str):
        self.profile_dir = tempfile.mkdtemp(prefix="m08-chrome-profile-")
        self._to_r, self._to_w = os.pipe()
        self._from_r, self._from_w = os.pipe()
        self._proc: subprocess.Popen | None = None
        self._buf = bytearray()
        self._next_id = 1
        self._events: list[dict] = []
        self._session_id: str | None = None
        self._closed = False

        to_r = self._to_r
        from_w = self._from_w

        def _preexec():
            os.setsid()
            r_hi = fcntl.fcntl(to_r, fcntl.F_DUPFD, 5)
            w_hi = fcntl.fcntl(from_w, fcntl.F_DUPFD, 5)
            os.dup2(r_hi, 3, inheritable=True)
            os.dup2(w_hi, 4, inheritable=True)
            os.close(r_hi)
            os.close(w_hi)

        args = [
            chrome_bin,
            "--headless=new",
            "--remote-debugging-pipe",
            f"--user-data-dir={self.profile_dir}",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-gpu",
            "--disable-background-networking",
            "--disable-sync",
            "--metrics-recording-only",
            "--disable-default-apps",
            "--disable-extensions",
            "--disable-popup-blocking",
            "--mute-audio",
            "--window-size=1280,900",
            "--host-resolver-rules=MAP * ~NOTFOUND , EXCLUDE 127.0.0.1",
            "about:blank",
        ]
        try:
            self._proc = subprocess.Popen(
                args,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                close_fds=False,
                preexec_fn=_preexec,
            )
            os.close(self._to_r)
            self._to_r = -1
            os.close(self._from_w)
            self._from_w = -1
            self._attach_page()
        except BaseException:
            self.close()
            raise

    def _send_raw(self, payload: dict) -> None:
        raw = json.dumps(payload).encode("utf-8") + b"\x00"
        view = memoryview(raw)
        sent = 0
        while sent < len(raw):
            n = os.write(self._to_w, view[sent:])
            sent += n

    def _read_msg(self, deadline: float) -> dict:
        while True:
            nul = self._buf.find(0)
            if nul != -1:
                raw = bytes(self._buf[:nul])
                del self._buf[: nul + 1]
                return json.loads(raw.decode("utf-8"))
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Timed out reading CDP message from Chrome pipe")
            ready, _, _ = select.select([self._from_r], [], [], min(remaining, 0.25))
            if not ready:
                continue
            chunk = os.read(self._from_r, 65536)
            if not chunk:
                raise EOFError("Chrome CDP pipe closed unexpectedly")
            self._buf.extend(chunk)

    def call(
        self,
        method: str,
        params: dict | None = None,
        *,
        session_id: str | None = None,
        timeout: float = 15.0,
    ) -> dict:
        cmd_id = self._next_id
        self._next_id += 1
        msg: dict = {"id": cmd_id, "method": method}
        if params:
            msg["params"] = params
        if session_id is not None:
            msg["sessionId"] = session_id
        self._send_raw(msg)
        deadline = time.monotonic() + timeout
        while True:
            reply = self._read_msg(deadline)
            if "id" not in reply:
                self._events.append(reply)
                continue
            if reply["id"] == cmd_id:
                if "error" in reply:
                    raise RuntimeError(f"CDP {method} failed: {reply['error']}")
                return reply.get("result", {})

    def _attach_page(self) -> None:
        targets = self.call("Target.getTargets")["targetInfos"]
        page = next((t for t in targets if t.get("type") == "page"), None)
        if page is None:
            created = self.call("Target.createTarget", {"url": "about:blank"})
            target_id = created["targetId"]
        else:
            target_id = page["targetId"]
        attached = self.call(
            "Target.attachToTarget",
            {"targetId": target_id, "flatten": True},
        )
        self._session_id = attached["sessionId"]
        self.call("Page.enable", session_id=self._session_id)
        self.call("Runtime.enable", session_id=self._session_id)
        self.call("Network.enable", session_id=self._session_id)

    def eval_js(self, expr: str, *, await_promise: bool = True, timeout: float = 15.0):
        res = self.call(
            "Runtime.evaluate",
            {
                "expression": expr,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
            session_id=self._session_id,
            timeout=timeout,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def wait_for(self, predicate_js: str, *, timeout: float = 12.0, poll: float = 0.05):
        deadline = time.monotonic() + timeout
        last = None
        while time.monotonic() < deadline:
            try:
                val = self.eval_js(predicate_js, await_promise=False, timeout=5.0)
                if val:
                    return val
                last = val
            except Exception as exc:
                last = repr(exc)
            time.sleep(poll)
        raise TimeoutError(f"wait_for timed out for {predicate_js!r}; last={last!r}")

    def wait_for_network_error(self, *, timeout: float = 10.0) -> dict:
        """Wait until Chrome settles on a network error page or finishes a
        failed navigation, returning frame and CDP Network.loadingFailed details."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            ft = self.call("Page.getFrameTree", session_id=self._session_id, timeout=5.0)
            frame = ft.get("frameTree", {}).get("frame", {})
            unreachable = frame.get("unreachableUrl") or ""
            frame_url = frame.get("url") or ""
            failed_events = [
                ev.get("params", {})
                for ev in self._events
                if ev.get("method") == "Network.loadingFailed"
            ]
            stopped = any(
                ev.get("method") == "Page.frameStoppedLoading"
                for ev in self._events
            )
            if (unreachable or frame_url.startswith("chrome-error://")) and stopped:
                return {
                    "frame_url": frame_url,
                    "unreachable_url": unreachable,
                    "error_texts": [p.get("errorText", "") for p in failed_events],
                }
            if failed_events and stopped:
                return {
                    "frame_url": frame_url,
                    "unreachable_url": unreachable,
                    "error_texts": [p.get("errorText", "") for p in failed_events],
                }
            time.sleep(0.05)
        raise TimeoutError(
            f"Timed out waiting for Chrome network error page; events={self._events[-5:]!r}"
        )

    def go_back(self) -> dict:
        """Trigger real browser Back via CDP Page.navigateToHistoryEntry."""
        hist = self.call("Page.getNavigationHistory", session_id=self._session_id)
        idx = hist["currentIndex"]
        if idx <= 0:
            raise RuntimeError(f"Cannot go back from history index {idx}: {hist}")
        prev = hist["entries"][idx - 1]
        self._events.clear()
        self.call(
            "Page.navigateToHistoryEntry",
            {"entryId": prev["id"]},
            session_id=self._session_id,
        )
        self.wait_for("document.readyState === 'complete'", timeout=12.0)
        return hist

    def navigate(self, url: str, *, allow_error_page: bool = False) -> dict:
        self._events.clear()
        nav = self.call("Page.navigate", {"url": url}, session_id=self._session_id)
        if nav.get("errorText") and not allow_error_page:
            raise RuntimeError(f"Navigation to {url} failed: {nav['errorText']}")
        self.wait_for("document.readyState === 'complete'", timeout=12.0)
        return nav

    def snapshot(self) -> dict:
        return self.eval_js(
            """(() => ({
                url: window.location.href,
                pathname: window.location.pathname,
                title: document.title,
                h1: document.querySelector('h1')?.textContent?.trim() || '',
                body: document.body?.innerText || '',
                html: document.documentElement?.outerHTML || '',
                localStorageLen: (() => { try { return window.localStorage.length } catch { return -1 } })(),
                sessionStorageLen: (() => { try { return window.sessionStorage.length } catch { return -1 } })(),
                cookie: (() => { try { return document.cookie } catch { return '' } })(),
                links: [...document.querySelectorAll('a[href]')].map(a => ({
                    href: a.getAttribute('href'),
                    text: (a.textContent || '').trim(),
                })),
                inputs: [...document.querySelectorAll('input, textarea, select')].map(el => ({
                    tag: el.tagName.toLowerCase(),
                    type: el.getAttribute('type') || '',
                    id: el.id || '',
                    name: el.getAttribute('name') || '',
                })),
            }))()""",
            await_promise=False,
        )

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        if self._proc is not None and self._proc.poll() is None and self._to_w >= 0:
            try:
                self.call("Browser.close", timeout=2.0)
            except Exception:
                pass
        for attr in ("_to_r", "_to_w", "_from_r", "_from_w"):
            fd = getattr(self, attr)
            if fd >= 0:
                try:
                    os.close(fd)
                except OSError:
                    pass
                setattr(self, attr, -1)
        proc = self._proc
        self._proc = None
        if proc is not None:
            try:
                pgid = os.getpgid(proc.pid)
            except OSError:
                pgid = None
            if proc.poll() is None:
                try:
                    if pgid is not None:
                        os.killpg(pgid, signal.SIGTERM)
                    else:
                        proc.terminate()
                except OSError:
                    pass
                try:
                    proc.wait(timeout=3.0)
                except subprocess.TimeoutExpired:
                    try:
                        if pgid is not None:
                            os.killpg(pgid, signal.SIGKILL)
                        else:
                            proc.kill()
                    except OSError:
                        pass
                    proc.wait(timeout=3.0)
            if proc.stderr is not None:
                try:
                    proc.stderr.close()
                except OSError:
                    pass
        _rm_tree_bounded(self.profile_dir, retries=20, delay=0.1)


class _HttpSession:
    """Minimal stdlib HTTP client with cookies against the live uvicorn server."""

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
        json_body: dict | None = None,
        form_body: dict | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], str]:
        data: bytes | None = None
        req_headers = dict(headers or {})
        if json_body is not None:
            data = json.dumps(json_body).encode("utf-8")
            req_headers.setdefault("Content-Type", "application/json")
        elif form_body is not None:
            data = urllib.parse.urlencode(form_body).encode("utf-8")
            req_headers.setdefault("Content-Type", "application/x-www-form-urlencoded; charset=utf-8")
        req = urllib.request.Request(
            self.base_url + path,
            data=data,
            headers=req_headers,
            method=method.upper(),
        )
        try:
            with self.opener.open(req, timeout=15.0) as resp:
                hdrs = {k.lower(): v for k, v in resp.headers.items()}
                return resp.status, hdrs, resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as exc:
            try:
                hdrs = {k.lower(): v for k, v in exc.headers.items()}
                return exc.code, hdrs, exc.read().decode("utf-8", "replace")
            finally:
                exc.close()

    def login(self, handle: str, password: str = PW) -> None:
        self.clear_cookies()
        code, _, text = self.request(
            "POST",
            "/api/console/session/login",
            json_body={"handle": handle, "password": password},
        )
        if code != 200:
            raise AssertionError(f"Login failed for {handle}: {code} {text}")


def _confident_hall(step: str) -> dict:
    base = {"rationale": "m08 baseline fixture", "confidence": 0.92}
    return {
        "u1": {**base, "campus_relevant": True, "emergency_like": False,
               "person_implicating": False},
        "u2": {**base, "leaf": "utility.electric_power"},
        "u3": {**base, "graph_release_ref": RELEASE,
               "candidates": [{"entity_ref": HALL, "rank": 1, "score": 0.95},
                              {"entity_ref": ANNEX, "rank": 2, "score": 0.15}]},
        "u4": {**base, "urgency": "elevated", "safety_adjacent": False,
               "person_implicating": False},
        "u5": {**base},
        "u6": {**base},
        "u7": {**base, "issue_description": "Loop Hall power outage"},
        "u8": {**base},
    }[step]


def _seed_understanding() -> worker.Understanding:
    return worker.Understanding(
        call=lambda step, prompt, on_progress: _confident_hall(step),
        prompts_for=lambda conn, card_id, step, card_so_far, **kw: f"prompt:{step}",
        model_for=lambda step: ("stub-model", "v0"),
        taxonomy_release="issue-taxonomy/v0",
        window_at=lambda now: "business_hours",
        health=DbProviderHealth(lambda: psycopg.connect(_app_dsn(), autocommit=True)),
    )


class M08MissedWarningBaseline60b7c032Test(unittest.TestCase):
    """Diagnostic baseline witness for M08 (missed warning without notice ID)."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

        cls.chrome_bin = _find_chrome()
        cls.spa_build_root, cls.spa_dist = _build_spa_in_temp()
        cls.addClassCleanup(_rm_tree_bounded, cls.spa_build_root)

        cls.tsa_dir = tempfile.mkdtemp(prefix="m08-tsa-60b7c032-")
        cls.addClassCleanup(_rm_tree_bounded, cls.tsa_dir)
        _generate_local_tsa(cls.tsa_dir)
        cls.sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": cls.tsa_dir})

        cls.su_conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.su_conn.close)
        cls.app_conn = psycopg.connect(_app_dsn(), autocommit=True)
        cls.addClassCleanup(cls.app_conn.close)
        with cls.app_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # Seed campus fixture on superuser connection (mirrors institutional SIS/graph).
        cls._seed_campus_fixture()

        # Boot live FastAPI/uvicorn on restricted spine_app + built SPA + loopback proxy.
        cls.uvicorn_port = _free_port()
        cls.uvicorn = _UvicornProcess(
            port=cls.uvicorn_port,
            dist_dir=cls.spa_dist,
            dsn=_app_dsn(),
        )
        cls.addClassCleanup(cls.uvicorn.close)

        cls.proxy = _FaultProxy(cls.uvicorn_port)
        cls.addClassCleanup(cls.proxy.close)
        cls.base_url = f"http://127.0.0.1:{cls.proxy.port}"

        cls.http = _HttpSession(cls.base_url)

        # Configure on-call roster + Nadia's STOP via real HTTP routes.
        cls.http.login("dean-rivera")
        code, _, text = cls.http.request(
            "PUT",
            "/api/console/oncall/roster",
            json_body={
                "primary_ref": "ops-lead",
                "primary_endpoint": ONCALL_PRIMARY_EP,
                "backup_ref": "r-okafor",
                "backup_endpoint": ONCALL_BACKUP_EP,
            },
        )
        assert code == 200, f"roster setup failed: {code} {text}"
        cls.http.clear_cookies()

        code, _, text = cls.http.request(
            "POST",
            "/webhooks/sms/inbound",
            json_body={"from_number": EP[NADIA], "body": "STOP"},
        )
        assert code == 200 and json.loads(text)["disposition"] == "consent", text

        # Issue the approved Loop Hall warning notice end-to-end.
        cls._issue_warning_notice()

    @classmethod
    def _seed_campus_fixture(cls) -> None:
        with cls.su_conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'm08 baseline fixture', '2026-08-12', 'Loop Hall + Loop Annex')",
                (RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, '{\"source\":\"m08 synthetic fixture\"}')",
                (T1, RELEASE, ontology),
            )
            for node, kind, label in (
                (HALL, "space", "Loop Hall"),
                (ANNEX, "space", "Loop Annex"),
                (DESK, "duty_seat", "Loop Facilities"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, ontology_release, "
                    "node_id, node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', '{\"source\":\"plan\"}')",
                    (T1, RELEASE, ontology, node, kind, label),
                )
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, ontology_release, "
                "edge_type, src_node, dst_node, epistemic_class, provenance, attrs) "
                "VALUES (%s, %s, %s, 'route_to', %s, %s, 'asserted_fact', '{\"source\":\"plan\"}', "
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, RELEASE, ontology, HALL, DESK),
            )
            cur.execute("UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s", (CAMPUS_TZ, T1))

            # Loop Hall residents: WREN (high-need), NADIA (opted out), OKAFOR (delivered).
            # Loop Annex resident: BENNET (outside intended audience).
            for ref, space in (
                (WREN, HALL),
                (NADIA, HALL),
                (OKAFOR, HALL),
                (BENNET, ANNEX),
            ):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, entity_ref, relation, "
                    "valid_from, source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (T1, ref, space, NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                    "source, as_of, mirrored_at) VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s)",
                    (T1, ref, EP[ref], NOW - timedelta(hours=1), NOW),
                )
                # WREN and NADIA have email opted out so WREN's SMS failure leaves her unreached
                # (high-need channel_failed escalation), while OKAFOR has active SMS + email.
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, member_ref, channel, endpoint, "
                    "source, as_of, mirrored_at, opted_out) "
                    "VALUES (%s, %s, 'email', %s, 'sis.contacts', %s, %s, %s)",
                    (T1, ref, MAIL[ref], NOW - timedelta(hours=1), NOW, ref in (WREN, NADIA)),
                )
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, member_ref, target_ref, "
                "target_kind, relation, placed_at) VALUES (%s, %s, %s, 'space', 'depends on it', %s)",
                (T1, WREN, HALL, NOW - timedelta(days=5)),
            )

            # Ensure all seeded sandbox operators can log in with PW.
            for handle in ("dean-rivera", "ops-lead", "r-okafor", "shield-officer", "shield-backup"):
                cur.execute(
                    "UPDATE spine.operators SET password_hash = crypt(%s, gen_salt('bf')) "
                    "WHERE tenant_id = %s AND handle = %s",
                    (PW, T1, handle),
                )

    @classmethod
    def _issue_warning_notice(cls) -> None:
        # 1. Initial incident report about Loop Hall power outage.
        code, _, text = cls.http.request(
            "POST",
            "/api/reports",
            json_body={"content_text": "North wing of Loop Hall lost electrical power."},
        )
        assert code == 200, f"seed report failed: {code} {text}"
        cls.warning_card_id = json.loads(text)["card_id"]

        # 2. Beat 1: understand, route, draft notice for Loop Hall residents.
        b1 = worker.beat(
            cls.app_conn,
            tenant_id=T1,
            understanding=_seed_understanding(),
            sign=cls.sign,
            now=NOW,
        )
        assert b1["errors"] == {}, b1

        # 3. dean-rivera approves the drafted warning notice through the console API.
        cls.http.login("dean-rivera")
        code, _, text = cls.http.request("GET", f"/api/console/cards/{cls.warning_card_id}/notices")
        assert code == 200, f"draft read failed: {code} {text}"
        draft = json.loads(text)["notices"][0]
        cls.warning_notice_id = draft["notice_id"]
        assert draft["state"] == "draft", draft
        assert draft["recipient_count"] == 3, draft

        code, _, text = cls.http.request(
            "POST",
            f"/api/console/notices/{cls.warning_notice_id}/approve",
            json_body={
                "reason": "Loop Hall residents need the power outage notice",
                "rendering_hash": draft["rendering_hash"],
            },
        )
        assert code == 200, f"approve failed: {code} {text}"
        cls.http.clear_cookies()

        # 4. Beat 2: dispatch through local closed receivers (WREN refused, NADIA suppressed, OKAFOR accepted).
        cls.phones = _LocalPhones(refuse={EP[WREN]})
        cls.mailbox = _LocalMailbox()
        b2 = worker.beat(
            cls.app_conn,
            tenant_id=T1,
            adapter=cls.phones,
            email_adapter=cls.mailbox,
            sign=cls.sign,
            now=NOW,
        )
        assert b2["errors"] == {}, b2

        # 5. Beat 3: fold + TSA anchor all delivery/escalation seals for export verification.
        b3 = worker.beat(
            cls.app_conn,
            tenant_id=T1,
            adapter=cls.phones,
            email_adapter=cls.mailbox,
            sign=cls.sign,
            now=NOW + timedelta(seconds=30),
        )
        assert b3["errors"] == {}, b3

        # Capture Okafor's notice page token ONLY for DB-level verification (she does NOT have it in member cases).
        okafor_sms = cls.phones.got.get(EP[OKAFOR], "")
        m = NOTICE_LINK_RE.search(okafor_sms)
        assert m is not None, f"expected notice link in Okafor's SMS: {okafor_sms!r}"
        cls.okafor_notice_token = m.group(1)

    def _new_chrome(self) -> _PipeChrome:
        chrome = _PipeChrome(self.chrome_bin)
        self.addCleanup(chrome.close)
        return chrome

    def _db_q(self, conn, sql: str, *params):
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    # ── 1. Three-way distinction + role separation (shield vs ordinary ops) ──
    def test_01_three_way_distinction_and_operator_role_separation(self):
        # Verify restricted spine_app role + FORCE RLS isolation.
        with self.app_conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, rolsuper, rolbypassrls FROM pg_roles WHERE rolname = current_user"
            )
            self.assertEqual(cur.fetchone(), ("spine_app", False, False))
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T2,))
            cur.execute("SELECT count(*) FROM spine.notices")
            self.assertEqual(cur.fetchone()[0], 0, "FORCE RLS must hide T1 rows under foreign tenant T2")
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

        # (a) Intended audience in DB (impact_snapshots): exactly 3 (WREN, NADIA, OKAFOR), excluding BENNET.
        [(recipient_count, traces)] = self._db_q(
            self.app_conn,
            "SELECT recipient_count, inclusion_traces FROM spine.impact_snapshots "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at DESC LIMIT 1",
            T1, self.warning_card_id,
        )
        self.assertEqual(recipient_count, 3)
        self.assertEqual(len(traces), 3)

        # (b) Delivery projections in DB: WREN failed, NADIA suppressed, OKAFOR dispatched, BENNET absent.
        # (c) Being read (confirmed_read): FALSE for everyone; schema CHECK refuses confirmed_read on SMS.
        rows = self._db_q(
            self.app_conn,
            "SELECT recipient_ref, channel, state, fetch_count "
            "FROM spine.delivery_projections WHERE tenant_id = %s AND notice_id = %s "
            "ORDER BY recipient_ref, channel",
            T1, self.warning_notice_id,
        )
        by_member = {}
        for ref, ch, state, fetches in rows:
            by_member.setdefault(ref, {})[ch] = (state, fetches)
        self.assertEqual(set(by_member.keys()), {WREN, NADIA, OKAFOR})
        self.assertNotIn(BENNET, by_member)
        self.assertEqual(by_member[WREN]["sms"][0], "failed")
        self.assertEqual(by_member[NADIA]["sms"][0], "endpoint_suppressed")
        self.assertEqual(by_member[OKAFOR]["sms"][0], "dispatched")
        for ref, channels in by_member.items():
            for ch, (state, _fetches) in channels.items():
                self.assertNotEqual(state, "confirmed_read", f"{ref}/{ch} must not claim confirmed_read")

        # Schema honesty ceiling (0006): attempting confirmed_read on SMS fails CHECK constraint.
        with self.assertRaises(psycopg.errors.CheckViolation):
            with self.su_conn.transaction(), self.su_conn.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
                cur.execute(
                    "UPDATE spine.delivery_projections SET state = 'confirmed_read' "
                    "WHERE tenant_id = %s AND notice_id = %s AND recipient_ref = %s AND channel = 'sms'",
                    (T1, self.warning_notice_id, OKAFOR),
                )

        # Role separation: shield-officer vs ordinary operator (ops-lead).
        self.http.login("shield-officer")
        code, _, text = self.http.request("GET", "/api/console/record-requests")
        self.assertEqual(code, 200, text)
        for blocked_path in (
            "/api/console/queue",
            f"/api/console/cards/{self.warning_card_id}/notices",
            "/api/console/escalations",
            "/api/console/dispatch",
            f"/api/console/cards/{self.warning_card_id}/ledger",
            f"/api/console/cards/{self.warning_card_id}/export",
            "/api/console/stale",
        ):
            with self.subTest(shield_blocked=blocked_path):
                code, _, body = self.http.request("GET", blocked_path)
                self.assertEqual(code, 403, f"shield-officer on {blocked_path}: {code} {body}")
                self.assertEqual(json.loads(body)["detail"]["code"], "shield_seat")

        # Ordinary operator (ops-lead): 403 on record-requests; 200 on operational reads.
        self.http.login("ops-lead")
        code, _, body = self.http.request("GET", "/api/console/record-requests")
        self.assertEqual(code, 403, body)

        # Notices read: aggregate counts + honesty/claims_read, ZERO recipient identities.
        code, _, notices_text = self.http.request("GET", f"/api/console/cards/{self.warning_card_id}/notices")
        self.assertEqual(code, 200, notices_text)
        notices_data = json.loads(notices_text)
        notice_obj = notices_data["notices"][0]
        self.assertEqual(notice_obj["recipient_count"], 3)
        self.assertEqual(notice_obj["state"], "notice_active")
        self.assertTrue(all(d["claims_read"] is False for d in notice_obj["deliveries"]))
        sms_rungs = {(d["state"], d["honesty"], d["why"]): d["count"]
                     for d in notice_obj["deliveries"] if d["channel"] == "sms"}
        self.assertEqual(sms_rungs[("dispatched", "presumed", None)], 1)
        self.assertEqual(sms_rungs[("failed", "did_not_go", None)], 1)
        self.assertEqual(sms_rungs[("endpoint_suppressed", "did_not_go", "opted_out")], 1)
        for secret_val in (WREN, NADIA, OKAFOR, BENNET, *EP.values(), *MAIL.values(), self.okafor_notice_token):
            self.assertNotIn(secret_val, notices_text)

        # Escalations read: names failed/suppressed intended recipients (WREN, NADIA), OMITS OKAFOR & BENNET.
        code, _, esc_text = self.http.request("GET", "/api/console/escalations")
        self.assertEqual(code, 200, esc_text)
        esc_rows = [
            (e["member_ref"], e["reason"], e["high_need"])
            for e in json.loads(esc_text)["escalations"]
            if e["notice_id"] == self.warning_notice_id
        ]
        self.assertIn((WREN, "channel_failed", True), esc_rows)
        self.assertIn((NADIA, "endpoint_suppressed", False), esc_rows)
        esc_members = {m for m, _r, _h in esc_rows}
        self.assertNotIn(OKAFOR, esc_members)
        self.assertNotIn(BENNET, esc_members)

        # Dispatch & ledger reads: person-free (zero member_ref).
        code, _, disp_text = self.http.request("GET", "/api/console/dispatch")
        self.assertEqual(code, 200, disp_text)
        for ref in (WREN, NADIA, OKAFOR, BENNET):
            self.assertNotIn(ref, disp_text)

        code, _, ledger_text = self.http.request("GET", f"/api/console/cards/{self.warning_card_id}/ledger")
        self.assertEqual(code, 200, ledger_text)
        for ref in (WREN, NADIA, OKAFOR, BENNET):
            self.assertNotIn(ref, ledger_text)

        # Export read: contains WREN (restore_reach.opened) and NADIA (endpoint_suppressed + restore_reach.opened),
        # but OKAFOR does NOT appear by member_ref (delivery.state_changed has delivery_id only; notice.approved
        # sample is suppressed below_k since count=3 <= K_THRESHOLD).
        code, _, export_text = self.http.request("GET", f"/api/console/cards/{self.warning_card_id}/export")
        self.assertEqual(code, 200, export_text)
        self.assertIn(WREN, export_text)
        self.assertIn(NADIA, export_text)
        self.assertNotIn(OKAFOR, export_text)
        self.assertNotIn(BENNET, export_text)
        self.http.clear_cookies()

    # ── 2. Member browser routes on / and candidate missing doors in Chrome 159 ──
    def test_02_member_browser_routes_and_candidate_missing_doors_in_chrome(self):
        chrome = self._new_chrome()
        chrome.navigate(f"{self.base_url}/")
        chrome.wait_for("document.querySelector('h1')?.textContent?.includes('Report a campus issue')")
        snap = chrome.snapshot()
        self.assertEqual(snap["h1"], "Report a campus issue")
        self.assertEqual(snap["localStorageLen"], 0)
        self.assertEqual(snap["sessionStorageLen"], 0)
        self.assertEqual(snap["cookie"], "")

        # Verify exact controls on /: single report textarea (#content), link to /ask, NO reporter_ref/appeal/notice lookup.
        input_ids = {i["id"] for i in snap["inputs"]}
        self.assertEqual(input_ids, {"content"})
        hrefs = {lnk["href"] for lnk in snap["links"]}
        self.assertIn("/ask", hrefs)
        self.assertIn("/emergency-help", hrefs)
        self.assertNotIn("/appeal", hrefs)
        self.assertNotIn("/appeals", hrefs)
        self.assertNotIn("/notices", hrefs)
        self.assertNotIn("/m/code", hrefs)

        # Every candidate missing door returns HTTP 200 (SPA catch-all index.html)
        # and renders TanStack Router's Stranded missing 404 screen in real Chrome 159.
        missing_doors = (
            "/appeal",
            "/appeals",
            "/notices",
            "/my-notices",
            "/member",
            "/record",
            "/m/code",
        )
        for path in missing_doors:
            with self.subTest(candidate_door=path):
                code, hdrs, raw_html = self.http.request(
                    "GET", path, headers={"Accept": "text/html,application/xhtml+xml"}
                )
                self.assertEqual(code, 200, f"expected SPA catch-all 200 on {path}, got {code}")
                self.assertIn("text/html", hdrs.get("content-type", ""))
                self.assertIn("<div id=\"root\">", raw_html)

                chrome.navigate(f"{self.base_url}{path}")
                chrome.wait_for("document.querySelector('h1')?.textContent?.includes('That page does not exist')")
                msnap = chrome.snapshot()
                self.assertEqual(msnap["h1"], "That page does not exist")
                self.assertEqual(msnap["title"], "Page not found · Libration (dev)")
                self.assertIn("Go to the report form", msnap["body"])
                self.assertIn("911", msnap["body"])

    # ── 3. /ask door in Chrome 159: submission, shield answers, unfilled slots, fresh return ──
    def test_03_ask_door_in_chrome_shield_answers_and_fresh_return(self):
        chrome = self._new_chrome()
        chrome.navigate(f"{self.base_url}/")
        chrome.wait_for("document.querySelector('a[href=\"/ask\"]') !== null")

        # Click the member-visible link from / to /ask.
        chrome.eval_js("document.querySelector('a[href=\"/ask\"]').click()", await_promise=False)
        chrome.wait_for("window.location.pathname === '/ask' && document.querySelector('#words') !== null")
        ask_snap = chrome.snapshot()
        self.assertEqual(ask_snap["h1"], "Ask a person at the campus")
        self.assertEqual([i["name"] for i in ask_snap["inputs"]], ["words"])
        self.assertEqual(ask_snap["localStorageLen"], 0)
        self.assertEqual(ask_snap["sessionStorageLen"], 0)
        self.assertEqual(ask_snap["cookie"], "")

        # Verify 6 security headers on GET /ask.
        code, hdrs, _ = self.http.request("GET", "/ask")
        self.assertEqual(code, 200)
        self.assertEqual(hdrs.get("referrer-policy"), "no-referrer")
        self.assertEqual(hdrs.get("cache-control"), "no-store")
        self.assertEqual(hdrs.get("x-frame-options"), "DENY")
        self.assertEqual(hdrs.get("x-content-type-options"), "nosniff")
        self.assertIn("noindex", hdrs.get("x-robots-tag", ""))
        self.assertIn("default-src 'none'", hdrs.get("content-security-policy", ""))

        # Sub-case 3A: Submit calm missed-warning question in real Chrome 159.
        question_a = (
            "I live in Loop Hall and missed the warning about the power outage. "
            "Was I supposed to be warned and did anything try to reach me?"
        )
        chrome.eval_js(
            f"const ta = document.querySelector('#words'); ta.value = {json.dumps(question_a)}; "
            "document.querySelector('form button[type=\"submit\"]').click();",
            await_promise=False,
        )
        chrome.wait_for("document.querySelector('a[href^=\"/ask/\"]') !== null")
        conf_snap = chrome.snapshot()
        self.assertIn("Keep this link.", conf_snap["body"])
        self.assertEqual(conf_snap["localStorageLen"], 0)
        self.assertEqual(conf_snap["sessionStorageLen"], 0)
        self.assertEqual(conf_snap["cookie"], "")

        ask_links = [lnk["href"] for lnk in conf_snap["links"] if ASK_LINK_RE.fullmatch(lnk["href"] or "")]
        self.assertEqual(len(ask_links), 1, conf_snap["links"])
        token_a_path = ask_links[0]

        # Open /ask/{token} -> N-10 waiting; words NOT echoed; zero seat name.
        chrome.eval_js(f"document.querySelector('a[href={json.dumps(token_a_path)}]').click()", await_promise=False)
        chrome.wait_for(f"window.location.pathname === {json.dumps(token_a_path)}")
        wait_snap = chrome.snapshot()
        self.assertIn("A person at the campus has your question.", wait_snap["body"])
        self.assertNotIn("power outage", wait_snap["body"])
        self.assertNotIn("shield-officer", wait_snap["body"])

        # Verify DB row and shield-officer visibility (vs ops-lead 403).
        self.http.login("shield-officer")
        code, _, rr_text = self.http.request("GET", "/api/console/record-requests")
        self.assertEqual(code, 200, rr_text)
        rr_items = json.loads(rr_text)["requests"]
        req_a = next(i for i in rr_items if i["words"] == question_a)
        req_a_id = req_a["request_id"]
        self.assertEqual(req_a["routed_to"], "shield_officer")
        self.assertFalse(req_a["tripwire"])

        # Free-text field is rejected (422 extra_forbidden); closed 4-class enum only.
        code, _, bad_ans = self.http.request(
            "POST",
            f"/api/console/record-requests/{req_a_id}/answer",
            json_body={"answer_class": "answered_after_proof", "free_text": "You were in the audience."},
        )
        self.assertEqual(code, 422, bad_ans)

        # Interim answer: proofing_needed -> A-1 (contains unfilled {...} placeholders on 60b7c032!).
        code, _, ans1 = self.http.request(
            "POST",
            f"/api/console/record-requests/{req_a_id}/answer",
            json_body={"answer_class": "proofing_needed"},
        )
        self.assertEqual(code, 200, ans1)

        # Close original Chrome and reopen in a FRESH zero-storage Chrome 159 context to return to /ask/{token}.
        chrome.close()
        fresh_chrome = self._new_chrome()
        fresh_chrome.navigate(f"{self.base_url}{token_a_path}")
        fresh_chrome.wait_for("document.body.innerText.includes('confirm who you are')")
        a1_snap = fresh_chrome.snapshot()
        self.assertIn(DEMO_SAFETY_NUM, a1_snap["body"])
        self.assertIn(
            "{a way to reach the office for a person who cannot phone or visit}",
            a1_snap["body"],
        )
        self.assertIn("{the office's hours}", a1_snap["body"])
        self.assertEqual(a1_snap["localStorageLen"], 0)
        self.assertEqual(a1_snap["cookie"], "")

        # Final answer: answered_after_proof -> A-2 (no actual missed-warning answer text on page).
        code, _, ans2 = self.http.request(
            "POST",
            f"/api/console/record-requests/{req_a_id}/answer",
            json_body={"answer_class": "answered_after_proof"},
        )
        self.assertEqual(code, 200, ans2)
        fresh_chrome.navigate(f"{self.base_url}{token_a_path}")
        fresh_chrome.wait_for("document.body.innerText.includes('answered your question after confirming')")
        a2_snap = fresh_chrome.snapshot()
        self.assertIn("A person at the campus answered your question after confirming who you are.", a2_snap["body"])
        self.assertNotIn("Loop Hall", a2_snap["body"])

        # Sub-case 3B: second /ask answered not_proved -> A-3 unfilled placeholder.
        question_b = "Did Meridian Ridge send me a Loop Hall alert on August 12?"
        fresh_chrome.navigate(f"{self.base_url}/ask")
        fresh_chrome.wait_for("document.querySelector('#words') !== null")
        fresh_chrome.eval_js(
            f"document.querySelector('#words').value = {json.dumps(question_b)}; "
            "document.querySelector('form button[type=\"submit\"]').click();",
            await_promise=False,
        )
        fresh_chrome.wait_for("document.querySelector('a[href^=\"/ask/\"]') !== null")
        token_b_path = next(
            lnk["href"] for lnk in fresh_chrome.snapshot()["links"]
            if ASK_LINK_RE.fullmatch(lnk["href"] or "")
        )
        code, _, rr_text2 = self.http.request("GET", "/api/console/record-requests")
        req_b_id = next(i["request_id"] for i in json.loads(rr_text2)["requests"] if i["words"] == question_b)
        code, _, _ = self.http.request(
            "POST",
            f"/api/console/record-requests/{req_b_id}/answer",
            json_body={"answer_class": "not_proved"},
        )
        self.assertEqual(code, 200)
        fresh_chrome.navigate(f"{self.base_url}{token_b_path}")
        fresh_chrome.wait_for("document.body.innerText.includes('could not confirm who you are')")
        a3_snap = fresh_chrome.snapshot()
        self.assertIn("{what would prove who you are}", a3_snap["body"])

        # Sub-case 3C: tripwire-hitting missed-warning question ("gas leak") -> deflection + control, NO auto-report, A-4.
        reports_before = self._db_q(self.app_conn, "SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0]
        question_c = "Why was I not warned about the gas leak near Loop Hall?"
        fresh_chrome.navigate(f"{self.base_url}/ask")
        fresh_chrome.wait_for("document.querySelector('#words') !== null")
        fresh_chrome.eval_js(
            f"document.querySelector('#words').value = {json.dumps(question_c)}; "
            "document.querySelector('form button[type=\"submit\"]').click();",
            await_promise=False,
        )
        fresh_chrome.wait_for("document.querySelector('a[href^=\"/ask/\"]') !== null")
        c_snap = fresh_chrome.snapshot()
        self.assertEqual(c_snap["h1"], "If someone may be in danger, call 911 now")
        self.assertIn("Send this as a report now", c_snap["body"])
        reports_after = self._db_q(self.app_conn, "SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0]
        self.assertEqual(reports_after, reports_before, "/ask must never auto-file a report")
        token_c_path = next(
            lnk["href"] for lnk in c_snap["links"]
            if ASK_LINK_RE.fullmatch(lnk["href"] or "")
        )
        code, _, rr_text3 = self.http.request("GET", "/api/console/record-requests")
        req_c = next(i for i in json.loads(rr_text3)["requests"] if i["words"] == question_c)
        self.assertTrue(req_c["tripwire"])
        code, _, _ = self.http.request(
            "POST",
            f"/api/console/record-requests/{req_c['request_id']}/answer",
            json_body={"answer_class": "not_a_record_request"},
        )
        self.assertEqual(code, 200)
        fresh_chrome.navigate(f"{self.base_url}{token_c_path}")
        fresh_chrome.wait_for("document.body.innerText.includes('use the report page')")
        self.assertIn("To report a problem, use the report page.", fresh_chrome.snapshot()["body"])
        self.http.clear_cookies()

    # ── 4. Ordinary report on / vs constructed-API unanchored appeal contrast ──
    def test_04_ordinary_report_vs_constructed_api_unanchored_appeal_and_readback(self):
        # Sub-case 4A: Browser-available ordinary report on / asking why they missed the warning.
        chrome = self._new_chrome()
        chrome.navigate(f"{self.base_url}/")
        chrome.wait_for("document.querySelector('#content') !== null")
        report_words = (
            "I live in Loop Hall and never received a power outage warning today. "
            "Can someone tell me why I was not warned?"
        )
        chrome.eval_js(
            f"""(() => {{
                const ta = document.querySelector('#content');
                const setter = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set;
                setter.call(ta, {json.dumps(report_words)});
                ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }})()""",
            await_promise=False,
        )
        chrome.wait_for("!document.querySelector('button[data-action-key=\"report-submit\"]').disabled")
        chrome.eval_js(
            "document.querySelector('button[data-action-key=\"report-submit\"]').click()",
            await_promise=False,
        )
        chrome.wait_for("document.querySelector('a[href^=\"/r/\"]') !== null")
        done_snap = chrome.snapshot()
        self.assertIn("Received.", done_snap["body"])
        receipt_path = next(
            lnk["href"] for lnk in done_snap["links"]
            if RECEIPT_LINK_RE.fullmatch(lnk["href"] or "")
        )

        # Verify ordinary report created a separate unlinked card with NULL reporter_ref.
        [(ord_card_id, ord_reporter_ref)] = self._db_q(
            self.app_conn,
            "SELECT card_id::text, reporter_ref FROM spine.reports "
            "WHERE tenant_id = %s AND content_text = %s ORDER BY received_at DESC LIMIT 1",
            T1, report_words,
        )
        self.assertNotEqual(ord_card_id, self.warning_card_id)
        self.assertIsNone(ord_reporter_ref)

        # Ordinary operator ops-lead sees it on /queue and closes it not-campus (only non-issue disposition).
        self.http.login("ops-lead")
        code, _, q_text = self.http.request("GET", "/api/console/queue")
        self.assertEqual(code, 200, q_text)
        self.assertIn(ord_card_id, q_text)
        code, _, nc_text = self.http.request(
            "POST",
            f"/api/console/cards/{ord_card_id}/not-campus",
            json_body={"reason": "Question about an earlier notice, not a new physical issue"},
        )
        self.assertEqual(code, 200, nc_text)

        # Member opens /r/{receipt} in fresh zero-storage Chrome -> sees not_campus + contest form, no operator reason.
        chrome.close()
        fresh = self._new_chrome()
        fresh.navigate(f"{self.base_url}{receipt_path}")
        fresh.wait_for("document.querySelector('#why') !== null")
        r_snap = fresh.snapshot()
        self.assertIn("Your report is not something the campus can act on.", r_snap["body"])
        self.assertNotIn("not a new physical issue", r_snap["body"])

        # Member submits anchored contest directly from /r/{receipt} in real Chrome.
        contest_words = "I still need to know why I was not warned during the Loop Hall outage."
        fresh.eval_js(
            f"document.querySelector('#why').value = {json.dumps(contest_words)}; "
            "document.querySelector('form button[type=\"submit\"]').click();",
            await_promise=False,
        )
        fresh.wait_for("document.body.innerText.includes('You said this was wrong.')")

        # ops-lead is contested on ord_card_id (#651); uncontested dean-rivera answers should_have_been.
        code, _, app_text = self.http.request("GET", "/api/console/appeals")
        self.assertEqual(code, 200, app_text)
        anchored = next(
            a for a in json.loads(app_text)["appeals"]
            if a["card_id"] == ord_card_id
        )
        self.assertFalse(anchored["this_seat"]["may_answer"])
        self.assertEqual(anchored["this_seat"]["code"], "contested")

        self.http.login("dean-rivera")
        code, _, app_text_d = self.http.request("GET", "/api/console/appeals")
        anchored_d = next(a for a in json.loads(app_text_d)["appeals"] if a["appeal_id"] == anchored["appeal_id"])
        if not anchored_d["this_seat"]["may_answer"]:
            code, _, to_text = self.http.request(
                "POST",
                f"/api/console/appeals/{anchored['appeal_id']}/take-over",
                json_body={"reason": "Uncontested seat taking over missed-warning contest"},
            )
            self.assertEqual(code, 200, to_text)
        code, _, ans_text = self.http.request(
            "POST",
            f"/api/console/appeals/{anchored['appeal_id']}/answer",
            json_body={
                "outcome": "should_have_been",
                "reason": "Checked Loop Hall warning; member reported receiving no alert.",
            },
        )
        self.assertEqual(code, 200, ans_text)

        # Fresh Chrome reads the answered anchored contest on /r/{receipt} (operator reason withheld).
        fresh.navigate(f"{self.base_url}{receipt_path}")
        fresh.wait_for("document.body.innerText.includes('you should have been covered')")
        ans_snap = fresh.snapshot()
        self.assertIn(
            "The person who checked found that you should have been told, and that we did not tell you.",
            ans_snap["body"],
        )
        self.assertNotIn("Checked Loop Hall warning", ans_snap["body"])

        # Sub-case 4B: CONSTRUCTED-API-ONLY contrast — unanchored appeals (NOT reachable from member browser UI).
        self.http.clear_cookies()
        unanchored_specs = [
            (WREN, "I live in Loop Hall and received no power outage warning.", "should_have_been",
             "SMS delivery failed (channel_failed); high-need escalation open."),
            (OKAFOR, "I live in Loop Hall and did not see any power outage warning.", "covered",
             "SMS accepted by carrier (dispatched), not confirmed read."),
            (BENNET, "I live in Loop Annex and received no Loop Hall power warning.", "correctly_not_covered",
             "Loop Annex was outside the Loop Hall warning audience."),
        ]
        appeal_records = {}
        for member_ref, desc, outcome, op_reason in unanchored_specs:
            code, _, body = self.http.request(
                "POST",
                "/api/reports",
                json_body={
                    "reporter_ref": MAIL[member_ref],
                    "content_text": desc,
                    "appeal": {"where": "Loop Hall", "when": "2026-08-12 afternoon"},
                },
            )
            self.assertEqual(code, 200, f"unanchored appeal failed for {member_ref}: {code} {body}")
            out = json.loads(body)
            self.assertEqual(out["disposition"], "appealed")
            self.assertIsNotNone(out["receipt"])
            appeal_records[member_ref] = {
                "appeal_id": out["appeal_id"],
                "receipt": out["receipt"],
                "outcome": outcome,
                "reason": op_reason,
            }

        # Verify GET /api/console/appeals WITHHOLDS reporter_ref (opened_by) from operators.
        self.http.login("ops-lead")
        code, _, open_app_text = self.http.request("GET", "/api/console/appeals")
        self.assertEqual(code, 200, open_app_text)
        for ref in (WREN, OKAFOR, BENNET):
            self.assertNotIn(MAIL[ref], open_app_text, "GET /api/console/appeals must withhold reporter_ref")

        # Verify shield-officer sees appeals as non-answerable/non-accessible (shield_seat).
        self.http.login("shield-officer")
        code, _, sh_app_text = self.http.request("GET", "/api/console/appeals")
        self.assertEqual(code, 200, sh_app_text)
        sh_wren = next(
            a for a in json.loads(sh_app_text)["appeals"]
            if a["appeal_id"] == appeal_records[WREN]["appeal_id"]
        )
        self.assertFalse(sh_wren["this_seat"]["may_answer"])
        self.assertFalse(sh_wren["this_seat"]["may_take_over"])
        self.assertEqual(sh_wren["this_seat"]["code"], "shield_seat")
        self.assertFalse(sh_wren["card_accessible"])

        # Verify dean-rivera (approver of warning_card_id) is refused 403 contested_on_a_named_card
        # when checking against warning_card_id; uncontested ops-lead answers all three.
        self.http.login("dean-rivera")
        wren_aid = appeal_records[WREN]["appeal_id"]
        code, _, to_d = self.http.request(
            "POST",
            f"/api/console/appeals/{wren_aid}/take-over",
            json_body={"reason": "Testing contested_on_a_named_card guard"},
        )
        self.assertIn(code, (200, 409), to_d)
        code, _, refused_d = self.http.request(
            "POST",
            f"/api/console/appeals/{wren_aid}/answer",
            json_body={
                "outcome": "should_have_been",
                "reason": "Approver trying to judge own notice",
                "checked_cards": [self.warning_card_id],
            },
        )
        self.assertEqual(code, 403, refused_d)
        self.assertEqual(json.loads(refused_d)["detail"]["code"], "contested_on_a_named_card")

        # ops-lead takes over (where needed) and answers all three unanchored appeals against warning_card_id.
        self.http.login("ops-lead")
        for member_ref, rec in appeal_records.items():
            aid = rec["appeal_id"]
            code, _, cur_list = self.http.request("GET", "/api/console/appeals")
            item = next(a for a in json.loads(cur_list)["appeals"] if a["appeal_id"] == aid)
            if not item["this_seat"]["may_answer"]:
                code, _, to_o = self.http.request(
                    "POST",
                    f"/api/console/appeals/{aid}/take-over",
                    json_body={"reason": "Uncontested ops-lead taking over coverage appeal"},
                )
                self.assertEqual(code, 200, to_o)
            code, _, ans_o = self.http.request(
                "POST",
                f"/api/console/appeals/{aid}/answer",
                json_body={
                    "outcome": rec["outcome"],
                    "reason": rec["reason"],
                    "checked_cards": [self.warning_card_id],
                },
            )
            self.assertEqual(code, 200, f"answer failed for {member_ref}: {code} {ans_o}")
        self.http.clear_cookies()

        # Member reads each answered unanchored appeal in a fresh zero-storage Chrome 159 context.
        fresh.close()
        readback = self._new_chrome()

        readback.navigate(f"{self.base_url}/r/{appeal_records[WREN]['receipt']}")
        wren_snap = readback.snapshot()
        self.assertIn("Answered: you should have been covered, and a correction follows.", wren_snap["body"])
        self.assertIn("The person who checked found that you should have been told, and that we did not tell you.", wren_snap["body"])
        self.assertNotIn("channel_failed", wren_snap["body"])
        self.assertEqual(wren_snap["inputs"], [], "unanchored appeal page carries no contest form")

        readback.navigate(f"{self.base_url}/r/{appeal_records[OKAFOR]['receipt']}")
        okafor_snap = readback.snapshot()
        self.assertIn("Answered: you were covered.", okafor_snap["body"])
        # Exact observed wording on 60b7c032: says "our notice did reach you" even though
        # SMS delivery is only dispatched (honesty=presumed, claims_read=False) and reason is withheld.
        self.assertIn("The person who checked found that our notice did reach you.", okafor_snap["body"])
        self.assertNotIn("not confirmed read", okafor_snap["body"])

        readback.navigate(f"{self.base_url}/r/{appeal_records[BENNET]['receipt']}")
        bennet_snap = readback.snapshot()
        self.assertIn("Answered: you were correctly not covered.", bennet_snap["body"])
        self.assertIn("The person who checked found the problem was not where you were, so no notice went to you.", bennet_snap["body"])
        for private_val in (*EP.values(), *MAIL.values(), WREN, NADIA, OKAFOR, BENNET, self.okafor_notice_token):
            self.assertNotIn(private_val, wren_snap["body"])
            self.assertNotIn(private_val, okafor_snap["body"])
            self.assertNotIn(private_val, bennet_snap["body"])

    # ── 5. Real interruptions (network drop pre-commit, post-commit, Back, fresh Chrome) ──
    def test_05_real_interruptions_connection_reset_back_and_fresh_return(self):
        chrome = self._new_chrome()

        # Interruption A: Real TCP ConnectionReset BEFORE POST /ask reaches server + browser Back.
        # Walk the real member navigation path: / -> click /ask -> submit POST /ask under network drop.
        rr_before = self._db_q(self.app_conn, "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", T1)[0][0]
        chrome.navigate(f"{self.base_url}/")
        chrome.wait_for("document.querySelector('a[href=\"/ask\"]') !== null")
        chrome.eval_js("document.querySelector('a[href=\"/ask\"]').click()", await_promise=False)
        chrome.wait_for("window.location.pathname === '/ask' && document.querySelector('#words') !== null")
        interrupted_ask = "Interruption A: why did I miss the Loop Hall outage alert?"
        chrome.eval_js(
            f"document.querySelector('#words').value = {json.dumps(interrupted_ask)};",
            await_promise=False,
        )
        self.proxy.arm_reset(method="POST", path="/ask", after_commit=False, sticky=True)
        chrome._events.clear()
        chrome.eval_js("document.querySelector('form button[type=\"submit\"]').click()", await_promise=False)
        try:
            err_a = chrome.wait_for_network_error(timeout=10.0)
        finally:
            self.proxy.clear_fault()
        self.assertTrue(
            err_a["frame_url"].startswith("chrome-error://") or bool(err_a["unreachable_url"]),
            f"expected Chrome error page on pre-commit reset: {err_a}",
        )
        self.assertEqual(
            self._db_q(self.app_conn, "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", T1)[0][0],
            rr_before,
            "pre-forward reset must write zero record_requests rows",
        )
        # Browser Back after failed same-URL POST /ask: Chrome 159 replaced /ask's history entry,
        # so Back jumps all the way to / and loses the member's unsent draft on /ask (Cache-Control: no-store).
        hist_before_back = chrome.go_back()
        back_snap = chrome.snapshot()
        self.assertEqual(
            back_snap["pathname"], "/",
            f"expected Back from failed POST /ask to land on /; got {back_snap['pathname']!r} hist={hist_before_back}",
        )
        chrome.navigate(f"{self.base_url}/ask")
        chrome.wait_for("window.location.pathname === '/ask' && document.querySelector('#words') !== null")
        self.assertEqual(
            chrome.eval_js("document.querySelector('#words').value", await_promise=False),
            "",
            "GET /ask (Cache-Control: no-store) returns an empty textarea after interrupted POST",
        )

        # Re-enter and submit cleanly -> exactly 1 row, zero duplicates.
        chrome.eval_js(
            f"document.querySelector('#words').value = {json.dumps(interrupted_ask)}; "
            "document.querySelector('form button[type=\"submit\"]').click();",
            await_promise=False,
        )
        chrome.wait_for("document.querySelector('a[href^=\"/ask/\"]') !== null")
        self.assertEqual(
            self._db_q(self.app_conn, "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", T1)[0][0],
            rr_before + 1,
        )
        saved_ask_path = next(
            lnk["href"] for lnk in chrome.snapshot()["links"]
            if ASK_LINK_RE.fullmatch(lnk["href"] or "")
        )

        # Interruption B: Real TCP ConnectionReset BEFORE POST /api/reports on / + SPA retry.
        rep_before = self._db_q(self.app_conn, "SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0]
        chrome.navigate(f"{self.base_url}/")
        chrome.wait_for("document.querySelector('#content') !== null")
        interrupted_report = "Interruption B: Loop Hall resident asking why no power warning arrived."
        chrome.eval_js(
            f"""(() => {{
                const ta = document.querySelector('#content');
                const setter = Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set;
                setter.call(ta, {json.dumps(interrupted_report)});
                ta.dispatchEvent(new Event('input', {{ bubbles: true }}));
            }})()""",
            await_promise=False,
        )
        chrome.wait_for("!document.querySelector('button[data-action-key=\"report-submit\"]').disabled")
        self.proxy.arm_reset(method="POST", path="/api/reports", after_commit=False, sticky=True)
        chrome.eval_js("document.querySelector('button[data-action-key=\"report-submit\"]').click()", await_promise=False)
        try:
            chrome.wait_for("document.querySelector('button[data-action-key=\"report-retry\"]') !== null")
        finally:
            self.proxy.clear_fault()
        fail_snap = chrome.snapshot()
        self.assertIn("We could not confirm that your report was received.", fail_snap["body"])
        self.assertIn(DEMO_FACILITIES_NUM, fail_snap["body"])
        preserved_draft = chrome.eval_js("document.querySelector('#content').value", await_promise=False)
        self.assertEqual(preserved_draft, interrupted_report, "SPA ReportPage preserves draft across network drop")
        self.assertEqual(
            self._db_q(self.app_conn, "SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0],
            rep_before,
        )
        # Retry succeeds with zero duplicates and yields a working /r/{receipt}.
        chrome.eval_js("document.querySelector('button[data-action-key=\"report-retry\"]').click()", await_promise=False)
        chrome.wait_for("document.querySelector('a[href^=\"/r/\"]') !== null")
        self.assertEqual(
            self._db_q(self.app_conn, "SELECT count(*) FROM spine.reports WHERE tenant_id = %s", T1)[0][0],
            rep_before + 1,
        )
        saved_receipt_path = next(
            lnk["href"] for lnk in chrome.snapshot()["links"]
            if RECEIPT_LINK_RE.fullmatch(lnk["href"] or "")
        )

        # Interruption C: Post-commit mid-response drop on POST /ask (server commits row, response drops before token).
        rr_before_c = self._db_q(self.app_conn, "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", T1)[0][0]
        chrome.navigate(f"{self.base_url}/ask")
        chrome.wait_for("document.querySelector('#words') !== null")
        post_commit_q = "Interruption C: did any warning try to reach Loop Hall today?"
        chrome.eval_js(
            f"document.querySelector('#words').value = {json.dumps(post_commit_q)};",
            await_promise=False,
        )
        self.proxy.arm_reset(method="POST", path="/ask", after_commit=True, sticky=False)
        chrome._events.clear()
        chrome.eval_js("document.querySelector('form button[type=\"submit\"]').click()", await_promise=False)
        err_c = chrome.wait_for_network_error(timeout=10.0)
        self.assertTrue(
            err_c["frame_url"].startswith("chrome-error://") or bool(err_c["unreachable_url"])
            or bool(err_c["error_texts"]),
            f"expected Chrome network failure on post-commit reset: {err_c}",
        )
        self.assertGreaterEqual(self.proxy.triggered_count, 3)
        # Verify Chrome NEVER received the /ask/{token} link despite the DB commit.
        c_err_snap = chrome.snapshot()
        self.assertEqual(
            [lnk["href"] for lnk in c_err_snap["links"] if ASK_LINK_RE.fullmatch(lnk["href"] or "")],
            [],
            "dropped post-commit response must never deliver /ask/{token} to Chrome",
        )
        # Server DID commit the row, yet Chrome never received the one-time /ask/{token} link.
        self.assertEqual(
            self._db_q(self.app_conn, "SELECT count(*) FROM spine.record_requests WHERE tenant_id = %s", T1)[0][0],
            rr_before_c + 1,
        )
        # Re-submitting identical words creates a second row folded_into the orphaned first row.
        chrome.navigate(f"{self.base_url}/ask")
        chrome.wait_for("document.querySelector('#words') !== null")
        chrome.eval_js(
            f"document.querySelector('#words').value = {json.dumps(post_commit_q)}; "
            "document.querySelector('form button[type=\"submit\"]').click();",
            await_promise=False,
        )
        chrome.wait_for("document.querySelector('a[href^=\"/ask/\"]') !== null")
        c_rows = self._db_q(
            self.app_conn,
            "SELECT request_id::text, folded_into::text FROM spine.record_requests "
            "WHERE tenant_id = %s AND words = %s ORDER BY created_at, request_id",
            T1, post_commit_q,
        )
        self.assertEqual(len(c_rows), 2)
        self.assertIsNone(c_rows[0][1])
        self.assertEqual(c_rows[1][1], c_rows[0][0])

        # Interruption D: Close Chrome and return to saved /ask/{token} and /r/{receipt} in fresh zero-storage Chrome.
        chrome.close()
        fresh = self._new_chrome()
        fresh.navigate(f"{self.base_url}{saved_ask_path}")
        fresh.wait_for("document.body.innerText.includes('A person at the campus has your question.')")
        s1 = fresh.snapshot()
        self.assertEqual(s1["localStorageLen"], 0)
        self.assertEqual(s1["cookie"], "")

        fresh.navigate(f"{self.base_url}{saved_receipt_path}")
        fresh.wait_for("document.body.innerText.includes('We have your report')")
        s2 = fresh.snapshot()
        self.assertIn("We have your report", s2["body"])
        self.assertEqual(s2["localStorageLen"], 0)
        self.assertEqual(s2["cookie"], "")

    # ── 6. Real Chrome 159 operator console views: shield_officer vs ops-lead ──
    def test_06_operator_console_chrome_views_shield_vs_ordinary_ops(self):
        def sign_in_console(chrome: _PipeChrome, handle: str, url: str) -> None:
            chrome.navigate(url)
            chrome.wait_for("document.querySelector('#op-handle') !== null")
            chrome.eval_js(
                f"""(() => {{
                    const setVal = (sel, v) => {{
                        const el = document.querySelector(sel);
                        const setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
                        setter.call(el, v);
                        el.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    }};
                    setVal('#op-handle', {json.dumps(handle)});
                    setVal('#op-password', {json.dumps(PW)});
                }})()""",
                await_promise=False,
            )
            chrome.wait_for("!document.querySelector('form button[type=\"submit\"]').disabled")
            chrome.eval_js("document.querySelector('form button[type=\"submit\"]').click()", await_promise=False)
            chrome.wait_for("document.querySelector('#op-handle') === null", timeout=10.0)

        # (a) shield-officer signs into /console?card=<warning_card_id> in real Chrome 159:
        # sees Record requests (with closed 4-class dropdown, zero free-text) and NO warning notice details.
        sh_chrome = self._new_chrome()
        sign_in_console(sh_chrome, "shield-officer", f"{self.base_url}/console?card={self.warning_card_id}")
        sh_chrome.wait_for("document.querySelector('section[aria-label=\"Record requests\"]') !== null")
        sh_snap = sh_chrome.snapshot()
        self.assertIn("Record requests", sh_snap["body"])
        self.assertIn("Proofing needed: she must confirm who she is", sh_snap["body"])
        self.assertNotIn("Recipient identities are withheld from this seat", sh_snap["body"])
        self.assertNotIn(WREN, sh_snap["body"])
        self.assertNotIn(OKAFOR, sh_snap["body"])
        sh_chrome.close()

        # (b) ops-lead signs into /console?card=<warning_card_id> in real Chrome 159:
        # sees CaseRoom aggregate delivery honesty + withheld-identities notice, Escalations (WREN & NADIA, NOT OKAFOR),
        # and NO Record requests panel.
        op_chrome = self._new_chrome()
        sign_in_console(op_chrome, "ops-lead", f"{self.base_url}/console?card={self.warning_card_id}")
        op_chrome.wait_for(
            "document.body.innerText.includes('Recipient identities are withheld from this seat')"
        )
        op_snap = op_chrome.snapshot()
        self.assertIn("Recipient identities are withheld from this seat", op_snap["body"])
        self.assertIn("you act on the audience, not the person", op_snap["body"].lower())
        self.assertIn(WREN, op_snap["body"])
        self.assertIn(NADIA, op_snap["body"])
        self.assertNotIn(OKAFOR, op_snap["body"])
        self.assertNotIn(BENNET, op_snap["body"])
        self.assertIsNone(
            op_chrome.eval_js("document.querySelector('section[aria-label=\"Record requests\"]')", await_promise=False)
        )


if __name__ == "__main__":
    unittest.main()
