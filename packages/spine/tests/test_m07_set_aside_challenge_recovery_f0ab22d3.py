"""Independent M07 set-aside challenge recovery investigation witness (f0ab22d3).

Exercises ONE real M07 disposition challenge / contest (on a `closed_not_campus`
disposed card) that gets set aside into `spine.staging_quarantine` under real
damper saturation and real drain set-aside conditions, through REAL operator
recovery (`POST /api/console/quarantine/{quarantine_id}/readmit` and Chrome
`/console` Quarantine UI — never hand-closing the quarantine row as a
substitute), against:

  * Live PostgreSQL 18 (`db_util`, honoring `SPINE_TEST_WORKER`),
  * Live FastAPI + uvicorn serving a freshly built Vite SPA in
    `tempfile.TemporaryDirectory()`,
  * Real headless Google Chrome (`--remote-debugging-pipe`, loopback-only
    `--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1`, real keyboard
    input via CDP `Input.dispatchKeyEvent`, and `Accessibility.getFullAXTree`).

Passing controls (`M07SetAsideChallengeRecoveryPassingControlsTest`) verify:
  1. Ordinary quarantined non-challenge report recovery via Chrome `/console`
     Quarantine UI + `POST /api/console/quarantine/{id}/readmit`.
  2. `#3997` baseline: open quarantine row for a set-aside M07 challenge
     protects the contested report across a due `retention.sweep_retention`.
  3. Normal undisturbed drain (`damper.py` `if "appeal" in payload:`) of the
     same queued M07 challenge attaches to the original card, routes to an
     uncontested named human in `spine.appeals` / `/api/console/appeals`,
     renders on `GET /r/{receipt}` in Chrome, and holds across retention sweep.

Failing witnesses (`M07SetAsideChallengeRecoveryFailingWitnessesTest`) assert
the four M07 recovery properties + Quarantine UI honesty/a11y invariants after
real operator recovery:
  1. Admitted recovery (`window has room`) must keep the challenge attached,
     due in `spine.appeals` & `/api/console/appeals`, visible on `GET /r/{receipt}`,
     and protected through the next due retention sweep.
  2. Overflowed recovery (keeping the saturated damper flood active) must not
     strip `payload["appeal"]`, close quarantine protection prematurely, or
     allow the next due retention sweep to erase the contested report.
  3. Recovery attempted while the set-aside condition (`tenants.synthetic = false`)
     is still unfixed must refuse (`409`) and keep the quarantine row open rather
     than closing it as a disconnected report.
  4. `/console` Quarantine UI + `GET /api/console/quarantine` must surface
     challenge context instead of mislabeling a set-aside contest as
     "never became a report", and must preserve keyboard focus + announce
     admitted recovery completion.

Fictional data only (`@example.edu`). Stdlib + repository dependencies only.
"""
from __future__ import annotations

from datetime import datetime, timezone
import http.cookiejar
import json
import os
import pathlib
import select
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock
import urllib.error
import urllib.parse
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import psycopg  # noqa: E402

from packages.spine import appeal, retention  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
MERIDIAN_PW = "meridian-sandbox"
CONTESTED_OP = "dean-rivera"
RECOVER_OP = "r-okafor"
SESSION_SECRET = "m07-readmit-investigation-session-secret"
RECEIPT_KEY = "m07-readmit-investigation-receipt-key"

EMERGENCY_CONTEST_WORDS = (
    "There is smoke in the stairwell and someone is trapped "
    "- closing this as not-campus was wrong."
)
ORIGINAL_REPORT_WORDS = (
    "North courtyard walkway curb tile is cracked near the west bike rack."
)
UNCONTESTED_REPORT_WORDS = (
    "Quiet hallway bulletin board glass needs tightening in east wing."
)
NORMAL_REPORT_WORDS = (
    "West courtyard exterior lamp post glass is cracked near bench four."
)


def _find_chrome() -> str:
    candidates = [
        os.environ.get("CHROME_BIN"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ]
    for path in candidates:
        if path and pathlib.Path(path).is_file():
            return path
    raise RuntimeError(
        "Headless Chrome binary not found; set CHROME_BIN or install Google Chrome."
    )


def _build_vite_spa(out_dir: pathlib.Path) -> pathlib.Path:
    vite_bin = REPO / "web" / "node_modules" / ".bin" / "vite"
    if not vite_bin.is_file():
        raise RuntimeError(f"Vite binary missing at {vite_bin}")
    res = subprocess.run(
        [str(vite_bin), "build", "--outDir", str(out_dir), "--emptyOutDir"],
        cwd=str(REPO / "web"),
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"Vite build failed ({res.returncode}): {res.stderr or res.stdout}"
        )
    index_html = out_dir / "index.html"
    if not index_html.is_file():
        raise RuntimeError(f"Vite build produced no {index_html}")
    return out_dir


def _free_loopback_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _start_uvicorn_server(
    *, dist_dir: pathlib.Path, port: int
) -> subprocess.Popen[bytes]:
    boot = (
        "import pathlib, sys, uvicorn; "
        f"sys.path.insert(0, {str(REPO)!r}); "
        "from packages.spine.api import app as app_mod; "
        f"app_mod.mount_console(app_mod.app, pathlib.Path({str(dist_dir)!r})); "
        f"uvicorn.run(app_mod.app, host='127.0.0.1', port={port}, log_level='warning')"
    )
    env = dict(os.environ)
    env.update(
        {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": SESSION_SECRET,
            "SPINE_RECEIPT_KEY": RECEIPT_KEY,
            "PYTHONPATH": str(REPO),
        }
    )
    proc = subprocess.Popen(
        [sys.executable, "-c", boot],
        cwd=str(REPO),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    deadline = time.monotonic() + 20.0
    health_url = f"http://127.0.0.1:{port}/healthz"
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            out, err = proc.communicate(timeout=5)
            raise RuntimeError(
                f"uvicorn exited early ({proc.returncode}): "
                f"{err.decode('utf-8', 'replace')} {out.decode('utf-8', 'replace')}"
            )
        try:
            with urllib.request.urlopen(health_url, timeout=1.0) as resp:
                if resp.status == 200:
                    return proc
        except Exception:
            time.sleep(0.1)
    proc.terminate()
    raise RuntimeError("uvicorn server never answered /healthz")


def _stop_uvicorn_server(proc: subprocess.Popen[bytes] | None) -> None:
    if proc is None:
        return
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)
    for stream in (proc.stdout, proc.stderr):
        if stream is not None:
            try:
                stream.close()
            except OSError:
                pass


class _ChromePipeSession:
    """Minimal stdlib CDP client over `--remote-debugging-pipe` (FDs 3 & 4)."""

    def __init__(self, *, user_data_dir: pathlib.Path) -> None:
        self._user_data_dir = user_data_dir
        self._proc: subprocess.Popen[bytes] | None = None
        self._write_fd: int | None = None
        self._read_fd: int | None = None
        self._buf = bytearray()
        self._next_id = 0
        self._session_id: str | None = None
        self.events: list[dict] = []

    def start(self) -> None:
        chrome = _find_chrome()
        to_chrome_r, to_chrome_w = os.pipe()
        from_chrome_r, from_chrome_w = os.pipe()
        profile_root = self._user_data_dir.parent

        def _preexec() -> None:
            os.setsid()
            in_fd = to_chrome_r
            out_fd = from_chrome_w
            if in_fd == 4:
                in_fd = os.dup(in_fd)
            if out_fd == 3:
                out_fd = os.dup(out_fd)
            if in_fd != 3:
                os.dup2(in_fd, 3)
            if out_fd != 4:
                os.dup2(out_fd, 4)
            os.set_inheritable(3, True)
            os.set_inheritable(4, True)
            for extra in (in_fd, out_fd, to_chrome_w, from_chrome_r):
                if extra not in (0, 1, 2, 3, 4):
                    try:
                        os.close(extra)
                    except OSError:
                        pass

        args = [
            chrome,
            "--headless=new",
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
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            f"--user-data-dir={self._user_data_dir}",
            "about:blank",
        ]
        chrome_env = {
            "PATH": os.environ.get("PATH", ""),
            "HOME": str(profile_root),
            "TMPDIR": str(profile_root),
            "MAC_CHROMIUM_TMPDIR": str(profile_root),
        }
        try:
            self._proc = subprocess.Popen(
                args,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                close_fds=False,
                preexec_fn=_preexec,
                env=chrome_env,
            )
        finally:
            os.close(to_chrome_r)
            os.close(from_chrome_w)

        self._write_fd = to_chrome_w
        self._read_fd = from_chrome_r

        listed = self._call_raw("Target.getTargets")
        targets = listed.get("targetInfos") or []
        page_target = next(
            (t["targetId"] for t in targets if t.get("type") == "page"),
            None,
        )
        if page_target is None:
            created = self._call_raw(
                "Target.createTarget", {"url": "about:blank"}
            )
            page_target = created["targetId"]
        attached = self._call_raw(
            "Target.attachToTarget", {"targetId": page_target, "flatten": True}
        )
        self._session_id = attached["sessionId"]
        self.call("Page.enable")
        self.call("Runtime.enable")
        self.call("Network.enable")
        self.call("Accessibility.enable")
        self.call("Page.bringToFront")
        self.call("Emulation.setFocusEmulationEnabled", {"enabled": True})

    def close(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            try:
                self._call_raw("Browser.close", timeout=3.0)
            except Exception:
                pass
            try:
                self._proc.wait(timeout=3.0)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(self._proc.pid, signal.SIGKILL)
                except OSError:
                    self._proc.kill()
                try:
                    self._proc.wait(timeout=3.0)
                except subprocess.TimeoutExpired:
                    pass
        for fd_attr in ("_write_fd", "_read_fd"):
            fd = getattr(self, fd_attr)
            if fd is not None:
                try:
                    os.close(fd)
                except OSError:
                    pass
                setattr(self, fd_attr, None)
        if self._proc is not None and self._proc.stderr is not None:
            try:
                self._proc.stderr.close()
            except OSError:
                pass
        self._proc = None

    def _send_packet(self, msg: dict) -> None:
        assert self._write_fd is not None
        raw = json.dumps(msg).encode("utf-8") + b"\x00"
        view = memoryview(raw)
        sent = 0
        while sent < len(raw):
            sent += os.write(self._write_fd, view[sent:])

    def _read_packet(self, deadline: float) -> dict:
        assert self._read_fd is not None
        while True:
            nul = self._buf.find(b"\x00")
            if nul != -1:
                chunk = bytes(self._buf[:nul])
                del self._buf[: nul + 1]
                return json.loads(chunk.decode("utf-8"))
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("Timed out reading CDP message from Chrome")
            ready, _, _ = select.select([self._read_fd], [], [], remaining)
            if not ready:
                raise TimeoutError("Timed out waiting on Chrome CDP pipe")
            data = os.read(self._read_fd, 65536)
            if not data:
                err = ""
                if self._proc is not None and self._proc.stderr is not None:
                    try:
                        err = self._proc.stderr.read().decode("utf-8", "replace")
                    except Exception:
                        pass
                raise RuntimeError(f"Chrome CDP pipe closed unexpectedly: {err}")
            self._buf.extend(data)

    def _call_raw(
        self,
        method: str,
        params: dict | None = None,
        *,
        session_id: str | None = None,
        timeout: float = 15.0,
    ) -> dict:
        self._next_id += 1
        req_id = self._next_id
        payload: dict = {"id": req_id, "method": method}
        if params is not None:
            payload["params"] = params
        if session_id is not None:
            payload["sessionId"] = session_id
        self._send_packet(payload)
        deadline = time.monotonic() + timeout
        while True:
            msg = self._read_packet(deadline)
            if msg.get("id") == req_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP {method} failed: {msg['error']}")
                return msg.get("result", {})
            self.events.append(msg)

    def call(
        self, method: str, params: dict | None = None, *, timeout: float = 15.0
    ) -> dict:
        assert self._session_id is not None
        return self._call_raw(
            method, params, session_id=self._session_id, timeout=timeout
        )

    def eval_js(self, expr: str, *, await_promise: bool = False):
        res = self.call(
            "Runtime.evaluate",
            {
                "expression": expr,
                "returnByValue": True,
                "awaitPromise": await_promise,
            },
        )
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS exception: {res['exceptionDetails']}")
        return res.get("result", {}).get("value")

    def navigate(self, url: str, *, timeout: float = 15.0) -> None:
        self.events.clear()
        self.call("Page.bringToFront")
        self.call("Page.navigate", {"url": url})
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            ready = self.eval_js("document.readyState")
            href = self.eval_js("window.location.href")
            if ready == "complete" and href and href.startswith(url.split("#")[0]):
                return
            time.sleep(0.05)
        raise TimeoutError(f"Navigation to {url} did not finish")

    def wait_for(self, js_predicate: str, *, timeout: float = 15.0):
        deadline = time.monotonic() + timeout
        last_err: Exception | None = None
        while time.monotonic() < deadline:
            try:
                val = self.eval_js(js_predicate)
                if val:
                    return val
            except RuntimeError as exc:
                last_err = exc
            time.sleep(0.05)
        try:
            body = self.eval_js("document.body ? document.body.innerText : ''")
        except Exception:
            body = "<unavailable>"
        raise TimeoutError(
            f"Timed out waiting for predicate `{js_predicate}`; "
            f"last_err={last_err!r}; body={body!r}"
        )

    def clear_cookies(self) -> None:
        self.call("Network.clearBrowserCookies")

    def press_key(self, key: str, code: str, key_code: int) -> None:
        self.call(
            "Input.dispatchKeyEvent",
            {
                "type": "rawKeyDown",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": key_code,
                "nativeVirtualKeyCode": key_code,
            },
        )
        if key == "Enter":
            self.call(
                "Input.dispatchKeyEvent",
                {
                    "type": "char",
                    "text": "\r",
                    "unmodifiedText": "\r",
                    "key": "Enter",
                    "code": "Enter",
                    "windowsVirtualKeyCode": 13,
                    "nativeVirtualKeyCode": 13,
                },
            )
        self.call(
            "Input.dispatchKeyEvent",
            {
                "type": "keyUp",
                "key": key,
                "code": code,
                "windowsVirtualKeyCode": key_code,
                "nativeVirtualKeyCode": key_code,
            },
        )

    def type_text(self, text: str) -> None:
        for ch in text:
            code_pt = ord(ch)
            self.call(
                "Input.dispatchKeyEvent",
                {
                    "type": "keyDown",
                    "key": ch,
                    "text": ch,
                    "unmodifiedText": ch,
                    "windowsVirtualKeyCode": code_pt if code_pt < 128 else 0,
                },
            )
            self.call(
                "Input.dispatchKeyEvent",
                {
                    "type": "keyUp",
                    "key": ch,
                    "windowsVirtualKeyCode": code_pt if code_pt < 128 else 0,
                },
            )

    def tab_until_id(self, target_id: str, *, max_tabs: int = 80) -> bool:
        for _ in range(max_tabs):
            if self.eval_js("document.activeElement && document.activeElement.id") == target_id:
                return True
            self.press_key("Tab", "Tab", 9)
            time.sleep(0.02)
        return self.eval_js("document.activeElement && document.activeElement.id") == target_id

    def ax_tree_summary(self) -> list[dict]:
        tree = self.call("Accessibility.getFullAXTree")
        out = []
        for node in tree.get("nodes", []):
            if node.get("ignored"):
                continue
            role = (node.get("role") or {}).get("value")
            name = (node.get("name") or {}).get("value")
            desc = (node.get("description") or {}).get("value")
            if role in ("RootWebArea", "generic", "none", "InlineTextBox"):
                continue
            entry: dict = {"role": role, "name": name}
            if desc:
                entry["description"] = desc
            props = {
                p["name"]: (p.get("value") or {}).get("value")
                for p in node.get("properties", [])
                if p.get("name") in ("focused", "live", "atomic", "disabled")
            }
            if props:
                entry["props"] = props
            out.append(entry)
        return out


# ── Module-level DB & HTTP helpers (kept outside TestCase for suite integrity) ──


def _open_pg_conn(tenant_id: str = T1):
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_id,))
    return conn


def _db_now(conn) -> datetime:
    with conn.cursor() as cur:
        cur.execute("SELECT now()")
        ts = cur.fetchone()[0]
    assert isinstance(ts, datetime)
    return ts.astimezone(timezone.utc)


def _fresh_db_and_conn(old_conn=None, tenant_id: str = T1):
    """Clone a pristine template database via `db_util.start_db()` (reusing the
    warm PG18 template) so append-only tables (`spine.appeals`,
    `spine.retention_policies`, `spine.event_staging`) start 100% clean."""
    if old_conn is not None:
        try:
            old_conn.close()
        except Exception:
            pass
    db_util.start_db()
    damper._reset_claim_turns()
    return _open_pg_conn(tenant_id)


def _http_json(
    opener: urllib.request.OpenerDirector,
    method: str,
    url: str,
    body: dict | None = None,
) -> tuple[int, dict | str]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with opener.open(req, timeout=15) as resp:
            raw = resp.read().decode("utf-8")
            try:
                return resp.status, json.loads(raw)
            except json.JSONDecodeError:
                return resp.status, raw
    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read().decode("utf-8", "replace")
            code = exc.code
        finally:
            exc.close()
        try:
            return code, json.loads(raw)
        except json.JSONDecodeError:
            return code, raw


def _new_http_opener() -> urllib.request.OpenerDirector:
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def _api_sign_in(
    opener: urllib.request.OpenerDirector, base_url: str, handle: str
) -> None:
    status, payload = _http_json(
        opener,
        "POST",
        f"{base_url}/api/console/session/login",
        {"handle": handle, "password": MERIDIAN_PW},
    )
    if status != 200:
        raise AssertionError(f"Login for {handle!r} failed: {status} {payload!r}")


def _chrome_sign_in_console(
    chrome: _ChromePipeSession, base_url: str, handle: str
) -> None:
    chrome.clear_cookies()
    chrome.navigate(f"{base_url}/console")
    chrome.wait_for("document.getElementById('op-handle') !== null")
    chrome.eval_js("document.getElementById('op-handle').focus()")
    chrome.type_text(handle)
    chrome.press_key("Tab", "Tab", 9)
    assert (
        chrome.eval_js("document.activeElement && document.activeElement.id")
        == "op-password"
    ), "Tab from #op-handle did not land on #op-password"
    chrome.type_text(MERIDIAN_PW)
    chrome.press_key("Enter", "Enter", 13)
    chrome.wait_for(
        "document.querySelector('section.quarantine') !== null"
    )


def _saturate_member_web_window(
    opener: urllib.request.OpenerDirector,
    base_url: str,
    *,
    prefix: str,
    already_in_window: int = 0,
) -> int:
    cap = damper.ADMISSION["unverified_per_window"]
    needed = max(0, cap - already_in_window)
    admitted = 0
    for i in range(needed):
        status, body = _http_json(
            opener,
            "POST",
            f"{base_url}/api/reports",
            {
                "reporter_ref": f"filler-{prefix}-{i}@example.edu",
                "content_text": (
                    f"Filler report {prefix}-{i}: broken latch in hallway "
                    f"corridor section {i} building south."
                ),
            },
        )
        if status != 200:
            raise AssertionError(f"Filler report {i} failed: {status} {body!r}")
        if isinstance(body, dict) and body.get("disposition") == "admitted":
            admitted += 1
        elif isinstance(body, dict) and body.get("disposition") == "queued":
            break
    return admitted


def _setup_disposed_card_and_set_aside_challenge(
    *,
    conn,
    chrome: _ChromePipeSession,
    base_url: str,
    policy_ref: str,
    prefix: str,
    restore_synthetic: bool = True,
) -> dict:
    """Create a real 60s retention policy, admit a report + uncontested control,
    dispose the target card as `closed_not_campus` by `dean-rivera`, saturate
    the real `member_web` damper window (20 reports), submit an M07 disposition
    challenge via real Chrome keyboard input on `GET /r/{receipt}`, and drain
    while `tenants.synthetic = false` so `damper.drain_overflow` sets the
    challenge aside into `spine.staging_quarantine`."""
    t0 = _db_now(conn)
    retention.establish_retention_policy(
        conn,
        tenant_id=T1,
        policy_ref=policy_ref,
        retention_seconds=60,
        established_by="shield-officer",
        now=t0,
    )

    member_http = _new_http_opener()
    s1, target = _http_json(
        member_http,
        "POST",
        f"{base_url}/api/reports",
        {
            "reporter_ref": f"member-{prefix}@example.edu",
            "content_text": ORIGINAL_REPORT_WORDS,
        },
    )
    assert s1 == 200 and target["disposition"] == "admitted", (s1, target)
    assert target.get("receipt"), f"No receipt minted: {target!r}"

    s2, plain = _http_json(
        member_http,
        "POST",
        f"{base_url}/api/reports",
        {
            "reporter_ref": f"plain-{prefix}@example.edu",
            "content_text": UNCONTESTED_REPORT_WORDS,
        },
    )
    assert s2 == 200 and plain["disposition"] == "admitted", (s2, plain)

    op_http = _new_http_opener()
    _api_sign_in(op_http, base_url, CONTESTED_OP)
    s3, disposed = _http_json(
        op_http,
        "POST",
        f"{base_url}/api/console/cards/{target['card_id']}/not-campus",
        {"reason": "Off-campus municipal street outside Meridian perimeter"},
    )
    assert s3 == 200 and disposed.get("disposed") == "not_campus", (s3, disposed)

    # Confirm the receipt page renders the disposed not-campus status in Chrome.
    receipt_url = f"{base_url}/r/{target['receipt']}"
    chrome.clear_cookies()
    chrome.navigate(receipt_url)
    chrome.wait_for("document.getElementById('why') !== null")
    pre_text = chrome.eval_js("document.body.innerText")
    assert "Your report is not something the campus can act on." in pre_text, pre_text

    # Saturate the real member_web damper window (already 2 admitted reports).
    _saturate_member_web_window(
        member_http, base_url, prefix=prefix, already_in_window=2
    )

    # Submit the M07 disposition challenge via real Chrome keyboard input.
    chrome.eval_js("document.getElementById('why').focus()")
    chrome.type_text(EMERGENCY_CONTEST_WORDS)
    chrome.press_key("Tab", "Tab", 9)
    assert (
        chrome.eval_js(
            "document.activeElement && document.activeElement.tagName === 'BUTTON'"
        )
        is True
    ), "Tab from #why did not land on the contest submit button"
    chrome.press_key("Enter", "Enter", 13)
    chrome.wait_for(
        "Boolean(document.body && document.body.innerText.includes('still waiting in line'))"
    )
    queued_page_text = chrome.eval_js("document.body.innerText")

    # Verify the queued challenge sits in spine.intake_overflow anchored to target.
    with conn.cursor() as cur:
        cur.execute(
            "SELECT overflow_id::text, priority, contested_report_id::text, "
            "payload->'appeal'->>'report_id' "
            "FROM spine.intake_overflow "
            "WHERE tenant_id = %s AND drained_at IS NULL "
            "  AND payload ? 'appeal'",
            (T1,),
        )
        ov_rows = cur.fetchall()
    assert len(ov_rows) == 1, f"Expected 1 queued M07 appeal row, got {ov_rows!r}"
    overflow_id, ov_priority, ov_contested_id, ov_appeal_rid = ov_rows[0]
    assert ov_priority == "tripwire_lexicon", ov_rows[0]
    assert ov_contested_id == target["report_id"], ov_rows[0]
    assert ov_appeal_rid == target["report_id"], ov_rows[0]

    # Real set-aside during drain: tenants.synthetic = false triggers appeal.NotYours
    # (exact #3997 mechanism), moving the row into spine.staging_quarantine.
    with conn.cursor() as cur:
        cur.execute(
            "UPDATE spine.tenants SET synthetic = false WHERE tenant_id = %s",
            (T1,),
        )
    try:
        drained = damper.drain_overflow(
            conn, tenant_id=T1, source_channel="member_web", limit=5
        )
    finally:
        if restore_synthetic:
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE spine.tenants SET synthetic = true WHERE tenant_id = %s",
                    (T1,),
                )

    with conn.cursor() as cur:
        cur.execute(
            "SELECT quarantine_id::text, reason, staging_row->>'source', "
            "staging_row->'payload'->'appeal'->>'report_id', reconciled_at "
            "FROM spine.staging_quarantine "
            "WHERE tenant_id = %s AND reconciled_at IS NULL "
            "  AND staging_row->'payload' ? 'appeal'",
            (T1,),
        )
        q_rows = cur.fetchall()
    assert len(q_rows) == 1, f"Expected 1 quarantined appeal row, got {q_rows!r}"
    qid, q_reason, q_source, q_appeal_rid, q_rec = q_rows[0]
    assert q_source == damper.INTAKE_SOURCE, q_rows[0]
    assert "NotYours" in q_reason, q_rows[0]
    assert q_appeal_rid == target["report_id"], q_rows[0]
    assert q_rec is None, q_rows[0]

    return {
        "target_card_id": target["card_id"],
        "target_report_id": target["report_id"],
        "receipt": target["receipt"],
        "receipt_url": receipt_url,
        "plain_card_id": plain["card_id"],
        "plain_report_id": plain["report_id"],
        "overflow_id": overflow_id,
        "quarantine_id": qid,
        "quarantine_reason": q_reason,
        "drained_on_set_aside": drained,
        "queued_page_text": queued_page_text,
    }


def _chrome_recover_quarantine_row(
    chrome: _ChromePipeSession,
    *,
    base_url: str,
    quarantine_id: str,
    reason_text: str,
) -> dict:
    """Sign in as uncontested `r-okafor` on `/console`, inspect Quarantine UI +
    AXTree, and execute REAL keyboard operator recovery through the Confirm
    step (`POST /api/console/quarantine/{id}/readmit`)."""
    _chrome_sign_in_console(chrome, base_url, RECOVER_OP)
    input_id = f"put-{quarantine_id}"
    hold_id = f"readmit-{quarantine_id}"
    confirm_id = f"readmit-{quarantine_id}-confirm"

    chrome.wait_for(f"document.getElementById({input_id!r}) !== null")
    pre_section_text = chrome.eval_js(
        "document.querySelector('section.quarantine').innerText"
    )
    pre_ax = chrome.ax_tree_summary()

    # Intercept fetch ONLY passively to record the exact HTTP status & JSON body
    # returned by the real backend without altering request/response behavior.
    chrome.eval_js(
        """
        (() => {
          if (window.__m07ReadmitCaptureInstalled) return;
          window.__m07ReadmitCaptureInstalled = true;
          window.__m07ReadmitResponse = null;
          const origFetch = window.fetch.bind(window);
          window.fetch = async (...args) => {
            const resp = await origFetch(...args);
            const url = typeof args[0] === 'string' ? args[0] : (args[0] && args[0].url) || '';
            if (url.includes('/api/console/quarantine/') && url.endsWith('/readmit')) {
              const cloned = resp.clone();
              let jsonBody = null;
              try { jsonBody = await cloned.json(); } catch {}
              window.__m07ReadmitResponse = { status: resp.status, body: jsonBody };
            }
            return resp;
          };
        })()
        """
    )

    chrome.eval_js(f"document.getElementById({input_id!r}).focus()")
    chrome.type_text(reason_text)
    chrome.press_key("Tab", "Tab", 9)
    assert (
        chrome.eval_js("document.activeElement && document.activeElement.id")
        == hold_id
    ), f"Tab from #{input_id} did not land on #{hold_id}"

    # Issue 961 two-separate-presses accessible confirm step: Enter opens confirm group.
    chrome.press_key("Enter", "Enter", 13)
    chrome.wait_for(f"document.getElementById({confirm_id!r}) !== null")
    group_focused = chrome.eval_js(
        "document.activeElement && document.activeElement.getAttribute('role')"
    )
    assert group_focused == "group", f"Confirm step focus was {group_focused!r}"

    chrome.press_key("Tab", "Tab", 9)
    assert (
        chrome.eval_js("document.activeElement && document.activeElement.id")
        == confirm_id
    ), f"Tab from confirm group did not land on #{confirm_id}"

    chrome.press_key("Enter", "Enter", 13)
    chrome.wait_for("window.__m07ReadmitResponse !== null")
    readmit_resp = chrome.eval_js("window.__m07ReadmitResponse")

    # Wait for the follow-up quarantine re-read to settle (either calm line or overflowed banner).
    chrome.wait_for(
        f"document.getElementById({input_id!r}) === null && "
        "("
        "document.querySelector('section.quarantine .esccalm') !== null || "
        "document.querySelector('section.quarantine .qqueued') !== null || "
        "document.querySelector('section.quarantine .escrefused') !== null"
        ")"
    )
    post_active_el = chrome.eval_js(
        """
        (() => {
          const el = document.activeElement;
          if (!el) return null;
          return {
            tag: el.tagName,
            id: el.id || null,
            className: typeof el.className === 'string' ? el.className : null,
            role: el.getAttribute('role'),
            text: (el.innerText || '').slice(0, 120),
          };
        })()
        """
    )
    post_section_text = chrome.eval_js(
        "document.querySelector('section.quarantine') "
        "? document.querySelector('section.quarantine').innerText : null"
    )
    post_status_nodes = chrome.eval_js(
        "Array.from(document.querySelectorAll('section.quarantine [role=\"status\"]'))"
        ".map(el => el.innerText)"
    )
    post_ax = chrome.ax_tree_summary()

    return {
        "pre_section_text": pre_section_text,
        "pre_ax": pre_ax,
        "readmit_response": readmit_resp,
        "post_active_element": post_active_el,
        "post_section_text": post_section_text,
        "post_status_nodes": post_status_nodes,
        "post_ax": post_ax,
    }


def _report_snapshot(conn, report_id: str) -> dict:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT r.report_id::text, r.card_id::text, r.content_text, "
            "r.reporter_ref, c.base, c.overlay, "
            "(SELECT d.shredded_at FROM spine.dek_registry d "
            " WHERE d.tenant_id = r.tenant_id AND d.card_id = r.card_id "
            "   AND d.data_class = 'report_content' "
            "   AND COALESCE(NULLIF(d.person_ref, ''), 'anonymous') = "
            "       COALESCE(NULLIF(r.reporter_ref, ''), 'anonymous') "
            " LIMIT 1) "
            "FROM spine.reports r "
            "JOIN spine.cards c ON c.tenant_id = r.tenant_id AND c.card_id = r.card_id "
            "WHERE r.tenant_id = %s AND r.report_id = %s::uuid",
            (T1, report_id),
        )
        row = cur.fetchone()
    assert row is not None, f"Report {report_id} not found"
    return {
        "report_id": row[0],
        "card_id": row[1],
        "content_text": row[2],
        "reporter_ref": row[3],
        "base": row[4],
        "overlay": row[5],
        "dek_shredded_at": row[6].isoformat() if row[6] is not None else None,
    }


class M07SetAsideChallengeRecoveryPassingControlsTest(unittest.TestCase):
    """Verified passing controls for quarantine recovery and #3997 protection."""

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

        cls._spa_tmp = tempfile.TemporaryDirectory(prefix="m07-readmit-ctrl-spa-")
        cls.addClassCleanup(cls._spa_tmp.cleanup)
        cls.dist_dir = _build_vite_spa(pathlib.Path(cls._spa_tmp.name))

        cls.port = _free_loopback_port()
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls._uvicorn = _start_uvicorn_server(dist_dir=cls.dist_dir, port=cls.port)
        cls.addClassCleanup(_stop_uvicorn_server, cls._uvicorn)

        cls._chrome_tmp = tempfile.TemporaryDirectory(
            prefix="m07-readmit-ctrl-chrome-"
        )
        cls.addClassCleanup(cls._chrome_tmp.cleanup)
        cls.chrome = _ChromePipeSession(
            user_data_dir=pathlib.Path(cls._chrome_tmp.name) / "profile"
        )
        cls.chrome.start()
        cls.addClassCleanup(cls.chrome.close)

        cls.conn = None

    def setUp(self) -> None:
        self.conn = _fresh_db_and_conn(self.conn, T1)

    def tearDown(self) -> None:
        if self.conn is not None:
            db_util.reset_clock(self.conn)
            self.conn.close()
            self.conn = None

    def test_control_1_normal_quarantined_report_recovery_via_console_ui(self) -> None:
        """Control 1: an ordinary non-challenge report quarantined past the
        damper cap recovers cleanly through real Chrome `/console` Quarantine UI
        and `POST /api/console/quarantine/{id}/readmit`."""
        http_client = _new_http_opener()
        _saturate_member_web_window(http_client, self.base_url, prefix="ctrl1")

        status, queued = _http_json(
            http_client,
            "POST",
            f"{self.base_url}/api/reports",
            {
                "reporter_ref": "member-ctrl1@example.edu",
                "content_text": NORMAL_REPORT_WORDS,
            },
        )
        self.assertEqual(status, 200, queued)
        self.assertEqual(queued["disposition"], "queued", queued)

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT overflow_id::text, payload->>'queued_report_id' "
                "FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND drained_at IS NULL "
                "  AND payload->>'content_text' = %s",
                (T1, NORMAL_REPORT_WORDS),
            )
            ov = cur.fetchone()
        self.assertIsNotNone(ov)
        reserved_report_id = ov[1]

        with mock.patch(
            "packages.spine.intake.damper.intake_report",
            side_effect=ValueError("transient drain rejection in control 1"),
        ):
            damper.drain_overflow(
                self.conn, tenant_id=T1, source_channel="member_web", limit=5
            )

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT quarantine_id::text, reason "
                "FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND reconciled_at IS NULL",
                (T1,),
            )
            q_rows = cur.fetchall()
        self.assertEqual(len(q_rows), 1, q_rows)
        qid, q_reason = q_rows[0]
        self.assertEqual(q_reason, "undrainable intake_overflow row: ValueError")

        # Step past the 60s damper window so recovery admits onto the desk.
        db_util.step_clock(70, self.conn)

        ui = _chrome_recover_quarantine_row(
            self.chrome,
            base_url=self.base_url,
            quarantine_id=qid,
            reason_text="Transient drain defect cured; recovering ordinary report",
        )
        resp = ui["readmit_response"]
        self.assertEqual(resp["status"], 200, resp)
        self.assertEqual(resp["body"]["disposition"], "admitted", resp)
        self.assertEqual(resp["body"]["readmitted_by"], RECOVER_OP, resp)
        self.assertEqual(resp["body"]["report_id"], reserved_report_id, resp)

        # Verify landed report, scrubbed quarantine copy, sealed reversal, and calm UI.
        landed = _report_snapshot(self.conn, reserved_report_id)
        self.assertEqual(landed["content_text"], NORMAL_REPORT_WORDS)
        self.assertEqual(landed["reporter_ref"], "member-ctrl1@example.edu")

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT reconciled_by, reconciled_reason, staging_row "
                "FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND quarantine_id = %s::uuid",
                (T1, qid),
            )
            rec_by, rec_reason, scrubbed = cur.fetchone()
            cur.execute(
                "SELECT payload->>'readmitted_by', payload->'_actor'->>'ref' "
                "FROM spine.event_staging "
                "WHERE tenant_id = %s AND card_id = %s::uuid "
                "  AND literal = 'quarantine.readmitted'",
                (T1, landed["card_id"]),
            )
            staged = cur.fetchall()
        self.assertEqual(rec_by, RECOVER_OP)
        self.assertIn("ordinary report", rec_reason)
        self.assertNotIn("content_text", scrubbed.get("payload", {}))
        self.assertEqual(staged, [(RECOVER_OP, RECOVER_OP)])
        self.assertIn(
            "The machine has destroyed nothing that is still unreconciled.",
            ui["post_section_text"],
        )

    def test_control_2_open_quarantine_m07_challenge_protects_report_across_due_sweep(
        self,
    ) -> None:
        """Control 2 (#3997 baseline): while a set-aside M07 challenge stays
        OPEN in `spine.staging_quarantine`, a due retention sweep holds the
        contested report and shreds an uncontested sibling report."""
        ctx = _setup_disposed_card_and_set_aside_challenge(
            conn=self.conn,
            chrome=self.chrome,
            base_url=self.base_url,
            policy_ref="m07-ctrl2-60s",
            prefix="ctrl2",
            restore_synthetic=True,
        )

        db_util.step_clock(75, self.conn)
        sweep = retention.sweep_retention(
            self.conn, tenant_id=T1, now=_db_now(self.conn)
        )
        held_by_report = {
            d["report_id"]: d["reasons"] for d in sweep.get("held_details", [])
        }
        self.assertIn(ctx["target_report_id"], held_by_report, sweep)
        self.assertEqual(
            held_by_report[ctx["target_report_id"]], ["active_appeal"], sweep
        )

        target_after = _report_snapshot(self.conn, ctx["target_report_id"])
        plain_after = _report_snapshot(self.conn, ctx["plain_report_id"])
        self.assertEqual(target_after["content_text"], ORIGINAL_REPORT_WORDS)
        self.assertIsNone(target_after["dek_shredded_at"])
        self.assertEqual(plain_after["content_text"], "")
        self.assertIsNotNone(plain_after["dek_shredded_at"])

    def test_control_3_undisturbed_m07_challenge_drain_preserves_all_four_invariants(
        self,
    ) -> None:
        """Control 3 (normal drain baseline): when the same queued M07
        challenge drains via `damper.py` (`if 'appeal' in payload:`) without
        quarantine set-aside, all four invariants hold end-to-end."""
        t0 = _db_now(self.conn)
        retention.establish_retention_policy(
            self.conn,
            tenant_id=T1,
            policy_ref="m07-ctrl3-60s",
            retention_seconds=60,
            established_by="shield-officer",
            now=t0,
        )
        member_http = _new_http_opener()
        s1, target = _http_json(
            member_http,
            "POST",
            f"{self.base_url}/api/reports",
            {
                "reporter_ref": "member-ctrl3@example.edu",
                "content_text": ORIGINAL_REPORT_WORDS,
            },
        )
        self.assertEqual(s1, 200, target)
        op_http = _new_http_opener()
        _api_sign_in(op_http, self.base_url, CONTESTED_OP)
        s2, disp = _http_json(
            op_http,
            "POST",
            f"{self.base_url}/api/console/cards/{target['card_id']}/not-campus",
            {"reason": "Off-campus street"},
        )
        self.assertEqual(s2, 200, disp)
        _saturate_member_web_window(
            member_http, self.base_url, prefix="ctrl3", already_in_window=1
        )

        receipt_url = f"{self.base_url}/r/{target['receipt']}"
        self.chrome.clear_cookies()
        self.chrome.navigate(receipt_url)
        self.chrome.wait_for("document.getElementById('why') !== null")
        self.chrome.eval_js("document.getElementById('why').focus()")
        self.chrome.type_text(EMERGENCY_CONTEST_WORDS)
        self.chrome.press_key("Tab", "Tab", 9)
        self.chrome.press_key("Enter", "Enter", 13)
        self.chrome.wait_for(
            "Boolean(document.body && document.body.innerText.includes('still waiting in line'))"
        )

        # Drain normally with synthetic=true -> damper._open_queued_appeal runs.
        db_util.step_clock(75, self.conn)
        drained = damper.drain_overflow(
            self.conn, tenant_id=T1, source_channel="member_web", limit=5
        )
        self.assertEqual(len(drained), 1, drained)

        # (1) Attached to original card/report in spine.appeals.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT appeal_id::text, card_id::text, state, routed_to, "
                "concerns->>'report_id' "
                "FROM spine.appeals WHERE tenant_id = %s",
                (T1,),
            )
            appeals_rows = cur.fetchall()
        self.assertEqual(len(appeals_rows), 1, appeals_rows)
        appeal_id, appeal_card_id, appeal_state, routed_to, appeal_rid = appeals_rows[0]
        self.assertEqual(appeal_card_id, target["card_id"])
        self.assertEqual(appeal_rid, target["report_id"])
        self.assertEqual(appeal_state, "routed")
        self.assertEqual(routed_to, RECOVER_OP)

        # (2) Due in GET /api/console/appeals for uncontested seat r-okafor.
        rec_http = _new_http_opener()
        _api_sign_in(rec_http, self.base_url, RECOVER_OP)
        s_ap, ap_json = _http_json(
            rec_http, "GET", f"{self.base_url}/api/console/appeals"
        )
        self.assertEqual(s_ap, 200, ap_json)
        listed_ids = [a["appeal_id"] for a in ap_json["appeals"]]
        self.assertIn(appeal_id, listed_ids, ap_json)
        matched = next(a for a in ap_json["appeals"] if a["appeal_id"] == appeal_id)
        self.assertEqual(matched["held_by"], RECOVER_OP)
        self.assertEqual(matched["card_id"], target["card_id"])

        # (3) Reloading the SAME receipt in Chrome shows a named human holds it.
        self.chrome.clear_cookies()
        self.chrome.navigate(receipt_url)
        self.chrome.wait_for(
            "Boolean(document.body && document.body.innerText.includes('Report status'))"
        )
        receipt_text = self.chrome.eval_js("document.body.innerText")
        self.assertIn(appeal.HELD, receipt_text)

        # (4) Due retention sweep holds original contested report.
        sweep = retention.sweep_retention(
            self.conn, tenant_id=T1, now=_db_now(self.conn)
        )
        held_by_report = {
            d["report_id"]: d["reasons"] for d in sweep.get("held_details", [])
        }
        self.assertIn(target["report_id"], held_by_report, sweep)
        self.assertEqual(held_by_report[target["report_id"]], ["active_appeal"])
        snap = _report_snapshot(self.conn, target["report_id"])
        self.assertEqual(snap["content_text"], ORIGINAL_REPORT_WORDS)
        self.assertIsNone(snap["dek_shredded_at"])


class M07SetAsideChallengeRecoveryFailingWitnessesTest(unittest.TestCase):
    """Failing witnesses proving M07 set-aside challenge recovery defects."""

    maxDiff = None

    @classmethod
    def setUpClass(cls) -> None:
        db_util.start_db()
        cls.addClassCleanup(db_util.stop_db)

        cls._spa_tmp = tempfile.TemporaryDirectory(prefix="m07-readmit-fail-spa-")
        cls.addClassCleanup(cls._spa_tmp.cleanup)
        cls.dist_dir = _build_vite_spa(pathlib.Path(cls._spa_tmp.name))

        cls.port = _free_loopback_port()
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls._uvicorn = _start_uvicorn_server(dist_dir=cls.dist_dir, port=cls.port)
        cls.addClassCleanup(_stop_uvicorn_server, cls._uvicorn)

        cls._chrome_tmp = tempfile.TemporaryDirectory(
            prefix="m07-readmit-fail-chrome-"
        )
        cls.addClassCleanup(cls._chrome_tmp.cleanup)
        cls.chrome = _ChromePipeSession(
            user_data_dir=pathlib.Path(cls._chrome_tmp.name) / "profile"
        )
        cls.chrome.start()
        cls.addClassCleanup(cls.chrome.close)

        cls.conn = None

    def setUp(self) -> None:
        self.conn = _fresh_db_and_conn(self.conn, T1)

    def tearDown(self) -> None:
        if self.conn is not None:
            db_util.reset_clock(self.conn)
            self.conn.close()
            self.conn = None

    def test_witness_1_admitted_operator_recovery_breaks_attachment_due_receipt_and_retention(
        self,
    ) -> None:
        """Witness 1 (admitted recovery via Chrome `/console` Quarantine UI):
        recovering a set-aside M07 challenge via real operator readmission
        must keep it (1) attached to the original card/report, (2) due in
        `spine.appeals` and `/api/console/appeals`, (3) visible on the same
        `GET /r/{receipt}` page in Chrome, and (4) protected across the next
        due retention sweep."""
        ctx = _setup_disposed_card_and_set_aside_challenge(
            conn=self.conn,
            chrome=self.chrome,
            base_url=self.base_url,
            policy_ref="m07-w1-60s",
            prefix="w1",
            restore_synthetic=True,
        )

        # Step past 60s retention + 60s damper window; verify #3997 holds while open.
        db_util.step_clock(75, self.conn)
        pre_sweep = retention.sweep_retention(
            self.conn, tenant_id=T1, now=_db_now(self.conn)
        )
        pre_held = {
            d["report_id"]: d["reasons"] for d in pre_sweep.get("held_details", [])
        }
        self.assertEqual(
            pre_held.get(ctx["target_report_id"]), ["active_appeal"], pre_sweep
        )

        # REAL operator recovery via Chrome /console Quarantine UI keyboard flow.
        ui = _chrome_recover_quarantine_row(
            self.chrome,
            base_url=self.base_url,
            quarantine_id=ctx["quarantine_id"],
            reason_text="Campus synthetic flag restored; recovering set-aside M07 challenge",
        )
        readmit_http = ui["readmit_response"]
        self.assertEqual(readmit_http["status"], 200, readmit_http)
        self.assertEqual(readmit_http["body"]["disposition"], "admitted", readmit_http)

        # Inspect PG18 state right after operator recovery.
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT appeal_id::text, card_id::text, state, routed_to, concerns "
                "FROM spine.appeals WHERE tenant_id = %s",
                (T1,),
            )
            appeals_rows = cur.fetchall()
            cur.execute(
                "SELECT reconciled_at IS NOT NULL, reconciled_by, staging_row "
                "FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND quarantine_id = %s::uuid",
                (T1, ctx["quarantine_id"]),
            )
            q_after = cur.fetchone()

        # Check GET /api/console/appeals as uncontested seat r-okafor.
        op_http = _new_http_opener()
        _api_sign_in(op_http, self.base_url, RECOVER_OP)
        s_ap, appeals_api = _http_json(
            op_http, "GET", f"{self.base_url}/api/console/appeals"
        )
        self.assertEqual(s_ap, 200, appeals_api)

        # Reload the SAME original receipt in Chrome 159.
        self.chrome.clear_cookies()
        self.chrome.navigate(ctx["receipt_url"])
        self.chrome.wait_for(
            "Boolean(document.body && document.body.innerText.includes('Report status'))"
        )
        receipt_text_after = self.chrome.eval_js("document.body.innerText")
        receipt_ax_after = self.chrome.ax_tree_summary()

        # Step clock forward again and run the next due retention sweep.
        db_util.step_clock(75, self.conn)
        post_sweep = retention.sweep_retention(
            self.conn, tenant_id=T1, now=_db_now(self.conn)
        )
        target_after_sweep = _report_snapshot(self.conn, ctx["target_report_id"])
        readmitted_card_id = readmit_http["body"].get("card_id")
        readmitted_report_id = readmit_http["body"].get("report_id")

        evidence = {
            "original_card_id": ctx["target_card_id"],
            "original_report_id": ctx["target_report_id"],
            "quarantine_id": ctx["quarantine_id"],
            "readmit_http": readmit_http,
            "quarantine_after": {
                "reconciled": q_after[0],
                "reconciled_by": q_after[1],
                "staging_row": q_after[2],
            },
            "spine_appeals_count": len(appeals_rows),
            "console_appeals_api": appeals_api,
            "receipt_text_after": receipt_text_after,
            "receipt_ax_names_after": [n.get("name") for n in receipt_ax_after],
            "post_recovery_sweep": post_sweep,
            "original_report_after_sweep": target_after_sweep,
            "disconnected_new_card_id": readmitted_card_id,
            "disconnected_new_report_id": readmitted_report_id,
        }

        failures = []
        if readmitted_card_id != ctx["target_card_id"]:
            failures.append(
                f"Q1 ATTACHED BROKEN: readmit minted disconnected card "
                f"{readmitted_card_id!r} (report {readmitted_report_id!r}) "
                f"instead of attaching to original card {ctx['target_card_id']!r}"
            )
        if not appeals_rows or not appeals_api.get("appeals"):
            failures.append(
                f"Q2 DUE BROKEN: spine.appeals count={len(appeals_rows)}, "
                f"GET /api/console/appeals={appeals_api!r}"
            )
        if appeal.HELD not in receipt_text_after:
            failures.append(
                f"Q3 RECEIPT BROKEN: GET /r/{{receipt}} omits {appeal.HELD!r}; "
                f"rendered={receipt_text_after!r}"
            )
        if (
            target_after_sweep["content_text"] != ORIGINAL_REPORT_WORDS
            or target_after_sweep["dek_shredded_at"] is not None
        ):
            failures.append(
                "Q4 RETENTION SPOLIATION: next due sweep erased original report "
                f"(content_text={target_after_sweep['content_text']!r}, "
                f"dek_shredded_at={target_after_sweep['dek_shredded_at']!r}, "
                f"sweep={post_sweep!r})"
            )

        self.assertEqual(
            failures,
            [],
            "Real admitted operator recovery broke M07 challenge invariants:\n"
            + "\n".join(f"  - {f}" for f in failures)
            + "\nVerbatim evidence: "
            + json.dumps(evidence, default=str),
        )

    def test_witness_2_overflowed_operator_recovery_keeping_damper_flood_strips_appeal_and_spoliates(
        self,
    ) -> None:
        """Witness 2 (overflowed recovery, keeping the saturated damper flood
        in force): recovering a set-aside M07 challenge while the 20-report
        damper window is still full must preserve the appeal anchor in overflow
        and protect the original report across the next due retention sweep."""
        ctx = _setup_disposed_card_and_set_aside_challenge(
            conn=self.conn,
            chrome=self.chrome,
            base_url=self.base_url,
            policy_ref="m07-w2-60s",
            prefix="w2",
            restore_synthetic=True,
        )

        # DO NOT roll the 60s damper window: keep the exact 20-report saturation
        # condition that caused queueing/set-aside in force during recovery!
        ui = _chrome_recover_quarantine_row(
            self.chrome,
            base_url=self.base_url,
            quarantine_id=ctx["quarantine_id"],
            reason_text="Recovering set-aside M07 challenge while flood window is still full",
        )
        readmit_http = ui["readmit_response"]
        self.assertEqual(readmit_http["status"], 200, readmit_http)
        self.assertEqual(
            readmit_http["body"]["disposition"], "overflowed", readmit_http
        )
        new_overflow_id = readmit_http["body"]["overflow_id"]

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT reconciled_at IS NOT NULL, reconciled_by "
                "FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND quarantine_id = %s::uuid",
                (T1, ctx["quarantine_id"]),
            )
            q_reconciled, q_reconciled_by = cur.fetchone()
            cur.execute(
                "SELECT priority, contested_report_id::text, payload ? 'appeal', "
                "payload->>'queued_report_id' "
                "FROM spine.intake_overflow "
                "WHERE tenant_id = %s AND overflow_id = %s::uuid",
                (T1, new_overflow_id),
            )
            ov_priority, ov_contested_id, ov_has_appeal, ov_queued_rid = cur.fetchone()

        # Step past 60s retention window and run sweep BEFORE draining new overflow row.
        db_util.step_clock(75, self.conn)
        sweep_before_drain = retention.sweep_retention(
            self.conn, tenant_id=T1, now=_db_now(self.conn)
        )
        target_after_sweep = _report_snapshot(self.conn, ctx["target_report_id"])

        # Drain the re-enqueued overflow row and inspect where it lands.
        drained = damper.drain_overflow(
            self.conn, tenant_id=T1, source_channel="member_web", limit=5
        )
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s",
                (T1,),
            )
            appeals_count = cur.fetchone()[0]

        self.chrome.clear_cookies()
        self.chrome.navigate(ctx["receipt_url"])
        self.chrome.wait_for(
            "Boolean(document.body && document.body.innerText.includes('Report status'))"
        )
        receipt_text_after = self.chrome.eval_js("document.body.innerText")

        evidence = {
            "quarantine_reconciled": q_reconciled,
            "quarantine_reconciled_by": q_reconciled_by,
            "chrome_overflow_status_banner": ui["post_status_nodes"],
            "readmit_http": readmit_http,
            "re_enqueued_overflow": {
                "overflow_id": new_overflow_id,
                "priority": ov_priority,
                "contested_report_id": ov_contested_id,
                "payload_has_appeal": ov_has_appeal,
                "queued_report_id": ov_queued_rid,
            },
            "sweep_before_drain": sweep_before_drain,
            "original_report_after_sweep": target_after_sweep,
            "drained_after_window_roll": drained,
            "spine_appeals_count": appeals_count,
            "receipt_text_after": receipt_text_after,
        }

        failures = []
        if not ov_has_appeal or ov_contested_id != ctx["target_report_id"]:
            failures.append(
                f"Q1/Q2 OVERFLOW APPEAL STRIPPED: re-enqueued row {new_overflow_id!r} "
                f"has payload ? 'appeal'={ov_has_appeal}, "
                f"contested_report_id={ov_contested_id!r} (expected {ctx['target_report_id']!r})"
            )
        if (
            target_after_sweep["content_text"] != ORIGINAL_REPORT_WORDS
            or target_after_sweep["dek_shredded_at"] is not None
        ):
            failures.append(
                "Q4 PRE-DRAIN RETENTION SPOLIATION: original report erased while "
                f"re-enqueued overflow waited (content_text={target_after_sweep['content_text']!r}, "
                f"dek_shredded_at={target_after_sweep['dek_shredded_at']!r})"
            )
        if appeals_count == 0 or appeal.HELD not in receipt_text_after:
            failures.append(
                f"Q2/Q3 POST-DRAIN CHALLENGE LOST: spine.appeals={appeals_count}, "
                f"drained={drained!r}, receipt_omits_HELD={appeal.HELD not in receipt_text_after}"
            )

        self.assertEqual(
            failures,
            [],
            "Overflowed operator recovery under flood broke M07 challenge invariants:\n"
            + "\n".join(f"  - {f}" for f in failures)
            + "\nVerbatim evidence: "
            + json.dumps(evidence, default=str),
        )

    def test_witness_3_operator_recovery_while_set_aside_cause_unfixed_closes_quarantine(
        self,
    ) -> None:
        """Witness 3 (keeping the `tenants.synthetic = false` set-aside cause
        unfixed): real `POST /api/console/quarantine/{id}/readmit` must refuse
        with 409 and keep the quarantine row open when `appeal._proved` would
        still reject with `NotYours`, rather than closing quarantine and filing
        a disconnected report."""
        ctx = _setup_disposed_card_and_set_aside_challenge(
            conn=self.conn,
            chrome=self.chrome,
            base_url=self.base_url,
            policy_ref="m07-w3-60s",
            prefix="w3",
            restore_synthetic=False,  # KEEP the exact NotYours set-aside cause active!
        )
        db_util.step_clock(75, self.conn)

        op_http = _new_http_opener()
        _api_sign_in(op_http, self.base_url, RECOVER_OP)
        status, body = _http_json(
            op_http,
            "POST",
            f"{self.base_url}/api/console/quarantine/{ctx['quarantine_id']}/readmit",
            {"reason": "Attempted recovery while synthetic flag is still false"},
        )

        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT reconciled_at IS NOT NULL, reconciled_by "
                "FROM spine.staging_quarantine "
                "WHERE tenant_id = %s AND quarantine_id = %s::uuid",
                (T1, ctx["quarantine_id"]),
            )
            q_reconciled, q_reconciled_by = cur.fetchone()
            cur.execute(
                "SELECT count(*) FROM spine.appeals WHERE tenant_id = %s",
                (T1,),
            )
            appeals_count = cur.fetchone()[0]

        sweep = retention.sweep_retention(
            self.conn, tenant_id=T1, now=_db_now(self.conn)
        )
        target_after = _report_snapshot(self.conn, ctx["target_report_id"])

        self.assertEqual(
            status,
            409,
            "Recovery while set-aside cause (tenants.synthetic=false -> NotYours) "
            f"remained active returned HTTP {status} instead of 409 rollback: "
            f"body={body!r}, quarantine_reconciled={q_reconciled} "
            f"(by={q_reconciled_by!r}), spine_appeals={appeals_count}, "
            f"post_sweep_original_report={target_after!r}, sweep={sweep!r}",
        )

    def test_witness_4_console_quarantine_ui_mislabels_challenge_and_drops_focus_on_admit(
        self,
    ) -> None:
        """Witness 4 (Console Quarantine UI UX & a11y): verifies in real Chrome
        159 whether `/console` Quarantine UI surfaces that a set-aside row is
        an anchored M07 disposition challenge (vs. a new report), and checks
        focus recovery + live status announcement after `Confirm: put it back`
        succeeds with `disposition='admitted'`."""
        ctx = _setup_disposed_card_and_set_aside_challenge(
            conn=self.conn,
            chrome=self.chrome,
            base_url=self.base_url,
            policy_ref="m07-w4-60s",
            prefix="w4",
            restore_synthetic=True,
        )
        db_util.step_clock(75, self.conn)

        op_http = _new_http_opener()
        _api_sign_in(op_http, self.base_url, RECOVER_OP)
        s_q, q_api = _http_json(
            op_http, "GET", f"{self.base_url}/api/console/quarantine"
        )
        self.assertEqual(s_q, 200, q_api)

        ui = _chrome_recover_quarantine_row(
            self.chrome,
            base_url=self.base_url,
            quarantine_id=ctx["quarantine_id"],
            reason_text="Inspecting Quarantine UI challenge context and post-admit focus",
        )

        ux_failures = []
        pre_text = ui["pre_section_text"] or ""
        q_row = q_api["quarantined"][0]
        if "never became a report" in pre_text or not any(
            tok in pre_text.lower() for tok in ("appeal", "challenge", "contest")
        ):
            ux_failures.append(
                "UX-1 MISSING/MISLEADING CHALLENGE CONTEXT: GET /api/console/quarantine "
                f"row keys={sorted(q_row.keys())} omit appeal/contest metadata, and "
                f"Quarantine UI rendered {pre_text!r}"
            )
        active = ui["post_active_element"] or {}
        if active.get("tag") in (None, "BODY"):
            ux_failures.append(
                "UX-2 POST-ADMIT FOCUS LOSS: after Confirm: put it back succeeded "
                f"with disposition='admitted', document.activeElement fell to {active!r}"
            )
        if not ui["post_status_nodes"]:
            ux_failures.append(
                "UX-3 NO POST-ADMIT LIVE ANNOUNCEMENT: section.quarantine rendered "
                f"zero role='status' elements after admitted recovery "
                f"(post_section_text={ui['post_section_text']!r})"
            )

        self.assertEqual(
            ux_failures,
            [],
            "Real Chrome 159 /console Quarantine UI UX defects observed:\n"
            + "\n".join(f"  - {f}" for f in ux_failures),
        )


if __name__ == "__main__":
    unittest.main()
