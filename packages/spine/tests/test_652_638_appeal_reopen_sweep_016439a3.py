"""INDEPENDENT FULL-STACK + REAL-CHROME UX SWEEP FOR #652 & #638 ON 016439a3.

Walks two fictional end-to-end member-appeal/operator-reopen journeys against
live local PostgreSQL 18 (via `db_util`), a live local FastAPI/uvicorn server
serving the Vite-built console SPA from a temporary directory, and real
headless Chrome via offline/loopback CDP (`--remote-debugging-pipe`) with
`Accessibility.getFullAXTree` and keyboard navigation:

  * Case 1 (Turned-away report that should be reconsidered): fictional member
    submits a report (`POST /api/reports`), operator marks it not-campus
    (`POST /api/console/cards/{id}/not-campus`), member reads `GET /r/{receipt}`
    (zero login) and contests via `POST /r/{receipt}`.
  * Case 2 (Worked/closed report contested): fictional member submits a report,
    the real worker and operator walk it to terminal `resolved`, and the member
    contests via `POST /r/{receipt}` (plus standing-question and emergency
    contest controls).

Passing controls verify what works on `016439a3` today. Failing witnesses
sharply isolate:
  * First Missing Step (`#638` Act 9 Reopen UI absent -> `#652` Catch-22),
  * Functional Failures (`FF-1` missing calm-appeal card link, `FF-2` card view
    missing summary route and rendering misleading `no case` on a real
    not-campus card), and
  * Product Gaps (`PG-2` answer/reopen decoupling and Case 2 reopened-resolved
    dead-end, `PG-3` zero proactive member delivery on answer or reopen,
    `PG-4` post-answer operator verification blind spot).

Every identity, campus, seat, email, and telephone number in this file is
strictly fictional (`@example.edu` and dialable NANP fiction numbers).
"""
from __future__ import annotations

import json
import os
import pathlib
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import unittest
import uuid
from datetime import datetime, timedelta, timezone
from unittest import mock

# Honor PGPORT when SPINE_TEST_WORKER is not explicitly set so isolated runs
# can pin an exact PostgreSQL port (e.g. PGPORT=9107 -> SPINE_TEST_WORKER=3606)
# while staying portable under default db_util and sharded runners.
if "SPINE_TEST_WORKER" not in os.environ and os.environ.get("PGPORT"):
    _requested_port = int(os.environ["PGPORT"])
    if _requested_port >= 5501:
        os.environ["SPINE_TEST_WORKER"] = str(_requested_port - 5501)

REPO = pathlib.Path(__file__).resolve().parents[3]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import httpx  # noqa: E402
import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.understand.health_store import (  # noqa: E402
    DbProviderHealth,
    health_provider,
)

T1 = db_util.TENANT
PW = "meridian-sandbox"
DEAN = "dean-rivera"
OPS = "ops-lead"
OKAFOR = "r-okafor"
SHIELD = "shield-officer"
EP_PRIMARY = "+12015550171"
EP_BACKUP = "+12015550172"
EP_REPORTER_1 = "+12015550141"
EP_REPORTER_2 = "+12015550142"
REPORTER_1 = "nora.chen@example.edu"
REPORTER_2 = "sam.patel@example.edu"
HALL = "space-loop-hall"
ANNEX = "space-loop-annex"
DESK = "seat-loop-desk"
GRAPH_RELEASE = "sweep-652-638/v1"
STORY_NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)

HELD = "You said this was wrong. A named human holds that."
NOT_CAMPUS_SEATED = "Your report is not something the campus can act on."
NOT_CAMPUS_POINTER = "If you think that is wrong, say why in the form below."
REOPENED_TEXT = (
    "Your report was opened again. We do not know yet what happens next."
)
NO_NEED_TEXT = "You do not need to report it again."
REENTERED_TEXT = (
    "Your report was looked at again. The campus had decided it was not "
    "something the campus can act on, and that decision was wrong. It is "
    "back with the campus, and a person will look at it next. We do not "
    "know yet who will handle it. You do not need to report it again."
)
WRONG_ANSWER_TEXT = (
    "Answered: the way your report was handled was wrong. "
    "The person who checked what you said found that your report had been "
    "handled wrongly."
)
RIGHT_ANSWER_TEXT = (
    "Answered: the way your report was handled was right. "
    "The person who checked what you said found that your report had been "
    "handled correctly."
)
SHOULD_HAVE_BEEN_TEXT = (
    "Answered: you should have been covered, and a correction follows. "
    "The person who checked found that you should have been told, and that "
    "we did not tell you."
)
STILL_CLOSED_REFUSAL = (
    "her report is still closed; reopen it for correction (the card's "
    "…/reopen) before answering that its handling was wrong"
)
HANDLING_WRONG_CAVEAT = (
    "Recording that handling was wrong requires the report to be reopened "
    "for correction first from the card."
)

_CDP_EXEC_SHIM = """
import os, sys
r_in, w_out = int(sys.argv[1]), int(sys.argv[2])
t1, t2 = os.dup(r_in), os.dup(w_out)
os.close(r_in)
os.close(w_out)
os.dup2(t1, 3)
os.dup2(t2, 4)
if t1 not in (3, 4):
    os.close(t1)
if t2 not in (3, 4):
    os.close(t2)
os.set_inheritable(3, True)
os.set_inheritable(4, True)
os.execv(sys.argv[3], sys.argv[3:])
"""


def _find_chrome_binary() -> str:
    """Locate a local Chromium/Chrome executable portably without hardcoded
    user or temporary directories."""
    for env_key in ("LIBRATION_BROWSER_SHELL", "CHROME_BIN"):
        configured = os.environ.get(env_key)
        if configured and os.path.isfile(configured) and os.access(
            configured, os.X_OK
        ):
            return configured
    for cmd in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(cmd)
        if found:
            return found
    if sys.platform == "darwin":
        for app_path in (
            pathlib.Path(
                "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
            ),
            pathlib.Path(
                "/Applications/Chromium.app/Contents/MacOS/Chromium"
            ),
        ):
            if app_path.is_file() and os.access(app_path, os.X_OK):
                return str(app_path)
    raise RuntimeError(
        "No local Chromium/Chrome binary found (set CHROME_BIN or install "
        "Google Chrome / Chromium)."
    )


def _pick_ephemeral_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _build_console_spa(out_dir: pathlib.Path) -> None:
    """Build the Vite console SPA into an isolated temporary output directory
    so zero tracked or worktree files are created or modified."""
    web_dir = REPO / "web"
    vite_bin = web_dir / "node_modules" / ".bin" / "vite"
    if not vite_bin.exists():
        raise RuntimeError(f"Vite binary missing at {vite_bin}")
    res = subprocess.run(
        [str(vite_bin), "build", "--outDir", str(out_dir), "--emptyOutDir"],
        cwd=str(web_dir),
        capture_output=True,
        text=True,
        timeout=120,
    )
    if res.returncode != 0:
        raise RuntimeError(
            f"Vite build failed (rc={res.returncode}):\n"
            f"{res.stdout}\n{res.stderr}"
        )
    if not (out_dir / "index.html").is_file():
        raise RuntimeError(f"Vite build produced no index.html in {out_dir}")


class _LocalUvicornServer:
    """Runs the real FastAPI app on 127.0.0.1:<ephemeral_port> in a thread."""

    def __init__(self, asgi_app, port: int) -> None:
        self.port = port
        self.base_url = f"http://127.0.0.1:{port}"
        config = uvicorn.Config(
            asgi_app,
            host="127.0.0.1",
            port=port,
            log_level="warning",
            access_log=False,
        )
        self._server = uvicorn.Server(config)
        self._server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(
            target=self._server.run, daemon=True, name="sweep-uvicorn"
        )

    def start(self) -> None:
        self._thread.start()
        deadline = time.monotonic() + 15.0
        while time.monotonic() < deadline:
            if self._server.started:
                return
            if not self._thread.is_alive():
                raise RuntimeError("Local uvicorn server exited before ready")
            time.sleep(0.05)
        raise TimeoutError("Local uvicorn server did not start within 15s")

    def stop(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=10.0)


class _ChromeCDP:
    """Minimal, self-contained headless Chrome CDP client over
    `--remote-debugging-pipe` with loopback-only host rules."""

    def __init__(self) -> None:
        self._chrome_bin = _find_chrome_binary()
        self._profile_dir = tempfile.TemporaryDirectory(
            prefix="libration-652-638-chrome-"
        )
        self._proc: subprocess.Popen | None = None
        self._w_fd: int | None = None
        self._r_fd: int | None = None
        self._buf = b""
        self._seq = 0
        self._events: list[dict] = []
        self.version_info: dict = {}

    def start(self) -> None:
        p2c_r, p2c_w = os.pipe()
        c2p_r, c2p_w = os.pipe()
        profile = os.path.join(self._profile_dir.name, "profile")
        args = [
            self._chrome_bin,
            "--headless=new",
            "--disable-gpu",
            "--remote-debugging-pipe",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-background-timer-throttling",
            "--window-size=1280,960",
            "--host-resolver-rules="
            "MAP * ~NOTFOUND, EXCLUDE 127.0.0.1, EXCLUDE localhost",
            f"--user-data-dir={profile}",
            "about:blank",
        ]
        if sys.platform != "darwin":
            args.insert(2, "--no-sandbox")
        self._proc = subprocess.Popen(
            [sys.executable, "-c", _CDP_EXEC_SHIM, str(p2c_r), str(c2p_w), *args],
            pass_fds=(p2c_r, c2p_w),
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            start_new_session=True,
        )
        os.close(p2c_r)
        os.close(c2p_w)
        self._w_fd = p2c_w
        self._r_fd = c2p_r
        self.version_info = self.send("Browser.getVersion")

    def close(self) -> None:
        try:
            if self._proc is not None and self._proc.poll() is None:
                try:
                    self.send("Browser.close", timeout=5.0)
                except Exception:
                    pass
                try:
                    self._proc.wait(timeout=5.0)
                except subprocess.TimeoutExpired:
                    self._proc.kill()
                    self._proc.wait(timeout=5.0)
        finally:
            for fd in (self._w_fd, self._r_fd):
                if fd is not None:
                    try:
                        os.close(fd)
                    except OSError:
                        pass
            self._w_fd = None
            self._r_fd = None
            if self._proc is not None and self._proc.stderr is not None:
                try:
                    self._proc.stderr.close()
                except OSError:
                    pass
            self._proc = None
            self._profile_dir.cleanup()

    def send(
        self,
        method: str,
        params: dict | None = None,
        *,
        session_id: str | None = None,
        timeout: float = 20.0,
    ) -> dict:
        if self._w_fd is None or self._r_fd is None:
            raise RuntimeError("Chrome CDP pipe is closed")
        self._seq += 1
        req_id = self._seq
        payload: dict = {"id": req_id, "method": method}
        if params is not None:
            payload["params"] = params
        if session_id is not None:
            payload["sessionId"] = session_id
        os.write(self._w_fd, (json.dumps(payload) + "\0").encode("utf-8"))
        deadline = time.monotonic() + timeout
        while True:
            while b"\0" in self._buf:
                raw, self._buf = self._buf.split(b"\0", 1)
                if not raw:
                    continue
                msg = json.loads(raw.decode("utf-8"))
                if msg.get("id") == req_id:
                    if "error" in msg:
                        raise RuntimeError(
                            f"CDP {method} failed: {msg['error']}"
                        )
                    return msg.get("result", {})
                if "method" in msg:
                    self._events.append(msg)
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(f"CDP {method} timed out after {timeout}s")
            ready, _, _ = select.select([self._r_fd], [], [], remaining)
            if not ready:
                raise TimeoutError(f"CDP {method} timed out after {timeout}s")
            chunk = os.read(self._r_fd, 65536)
            if not chunk:
                err = ""
                if self._proc and self._proc.stderr:
                    err = self._proc.stderr.read().decode(errors="replace")
                raise RuntimeError(f"Chrome CDP pipe closed during {method}: {err}")
            self._buf += chunk

    def new_page(self) -> "_ChromePage":
        ctx = self.send("Target.createBrowserContext")
        ctx_id = ctx["browserContextId"]
        target = self.send(
            "Target.createTarget",
            {"url": "about:blank", "browserContextId": ctx_id},
        )
        target_id = target["targetId"]
        attached = self.send(
            "Target.attachToTarget",
            {"targetId": target_id, "flatten": True},
        )
        session_id = attached["sessionId"]
        page = _ChromePage(self, ctx_id, target_id, session_id)
        page.call("Page.enable")
        page.call("Runtime.enable")
        page.call("Accessibility.enable")
        page.call("Emulation.setDeviceMetricsOverride", {
            "width": 1280,
            "height": 960,
            "deviceScaleFactor": 1,
            "mobile": False,
        })
        return page


class _ChromePage:
    """Isolated Chrome browser context + page session."""

    def __init__(
        self, cdp: _ChromeCDP, ctx_id: str, target_id: str, session_id: str
    ) -> None:
        self._cdp = cdp
        self._ctx_id = ctx_id
        self._target_id = target_id
        self._session_id = session_id

    def call(
        self, method: str, params: dict | None = None, timeout: float = 20.0
    ) -> dict:
        return self._cdp.send(
            method, params, session_id=self._session_id, timeout=timeout
        )

    def close(self) -> None:
        try:
            self._cdp.send("Target.closeTarget", {"targetId": self._target_id})
        except Exception:
            pass
        try:
            self._cdp.send(
                "Target.disposeBrowserContext",
                {"browserContextId": self._ctx_id},
            )
        except Exception:
            pass

    def navigate(self, url: str, timeout: float = 20.0) -> None:
        res = self.call("Page.navigate", {"url": url}, timeout=timeout)
        if res.get("errorText"):
            raise RuntimeError(f"Page.navigate({url}) failed: {res['errorText']}")
        self.wait_for(
            "document.readyState === 'complete'",
            timeout=timeout,
            label=f"load {url}",
        )

    def eval(self, expression: str, timeout: float = 20.0):
        res = self.call(
            "Runtime.evaluate",
            {
                "expression": expression,
                "returnByValue": True,
                "awaitPromise": True,
            },
            timeout=timeout,
        )
        if "exceptionDetails" in res:
            raise RuntimeError(
                f"JS exception in page: {res['exceptionDetails']}"
            )
        return res.get("result", {}).get("value")

    def wait_for(
        self, expression: str, *, timeout: float = 15.0, label: str = "condition"
    ):
        deadline = time.monotonic() + timeout
        last_val = None
        while time.monotonic() < deadline:
            last_val = self.eval(expression)
            if last_val:
                return last_val
            time.sleep(0.05)
        raise TimeoutError(
            f"Timed out waiting for {label} after {timeout}s (last={last_val!r})"
        )

    def press_key(
        self, key: str, code: str, key_code: int, *, shift: bool = False
    ) -> None:
        modifiers = 8 if shift else 0
        self.call("Input.dispatchKeyEvent", {
            "type": "keyDown",
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": key_code,
            "nativeVirtualKeyCode": key_code,
            "modifiers": modifiers,
        })
        self.call("Input.dispatchKeyEvent", {
            "type": "keyUp",
            "key": key,
            "code": code,
            "windowsVirtualKeyCode": key_code,
            "nativeVirtualKeyCode": key_code,
            "modifiers": modifiers,
        })

    def ax_nodes(self) -> list[dict]:
        """Return simplified Accessibility.getFullAXTree nodes."""
        raw = self.call("Accessibility.getFullAXTree").get("nodes", [])
        out = []
        for node in raw:
            if node.get("ignored"):
                continue
            role = (node.get("role") or {}).get("value")
            name = (node.get("name") or {}).get("value")
            desc = (node.get("description") or {}).get("value")
            out.append({
                "role": role,
                "name": name or "",
                "description": desc or "",
            })
        return out


class _FakeSmsWire:
    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str]] = []

    def send(self, *, endpoint: str, body: str, client_ref: str) -> str:
        self.sent.append((endpoint, body, client_ref))
        return f"SM-{client_ref[:8]}"


class _FakeEmailWire:
    wire = "fake"

    def __init__(self) -> None:
        self.sent: list[tuple[str, str, str, str]] = []

    def send(
        self, *, endpoint: str, subject: str, body: str, client_ref: str
    ) -> str:
        self.sent.append((endpoint, subject, body, client_ref))
        return f"EM-{client_ref[:8]}"


class AppealReopenFullStackSweepTest(unittest.TestCase):
    """Full-stack PG18 + live FastAPI + real Chrome 159 sweep for #652 & #638."""

    @classmethod
    def setUpClass(cls) -> None:
        cls._env = mock.patch.dict(os.environ, {
            "SPINE_DATABASE_URL": db_util.DSN,
            "SPINE_TENANT_ID": T1,
            "SPINE_SESSION_SECRET": "fictional-sweep-session-secret-652-638",
        })
        cls._env.start()
        cls.addClassCleanup(cls._env.stop)

        cls._damper_patch = mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}
        )
        cls._damper_patch.start()
        cls.addClassCleanup(cls._damper_patch.stop)

        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.addClassCleanup(cls.conn.close)
        cls._seed_fictional_campus()

        cls._tsa_dir = tempfile.mkdtemp(prefix="libration-652-638-tsa-")
        cls.addClassCleanup(shutil.rmtree, cls._tsa_dir, True)
        _generate_local_tsa(cls._tsa_dir)
        sign_fn, _ = worker.assemble_signer(
            {"SPINE_LOCAL_TSA_DIR": cls._tsa_dir}
        )
        ca_pem = (pathlib.Path(cls._tsa_dir) / "ca.crt").read_bytes()
        # Tuple on the class so instance access never binds sign_fn as a method.
        cls._authority = (sign_fn, ca_pem)

        cls._dist_dir = tempfile.TemporaryDirectory(
            prefix="libration-652-638-dist-"
        )
        cls.addClassCleanup(cls._dist_dir.cleanup)
        _build_console_spa(pathlib.Path(cls._dist_dir.name))

        from packages.spine.api import app as api_app

        if api_app._mounted_console_index(api_app.app) is None:
            api_app.mount_console(
                api_app.app, pathlib.Path(cls._dist_dir.name)
            )

        cls.server = _LocalUvicornServer(api_app.app, _pick_ephemeral_port())
        cls.server.start()
        cls.addClassCleanup(cls.server.stop)
        cls.base_url = cls.server.base_url

        cls.chrome = _ChromeCDP()
        cls.chrome.start()
        cls.addClassCleanup(cls.chrome.close)

    @classmethod
    def _seed_fictional_campus(cls) -> None:
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "SELECT release_id FROM spine.ontology_types "
                "WHERE kind = 'edge' LIMIT 1"
            )
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases "
                "(release_id, kind, ratified_by, ratified_at, note) "
                "VALUES (%s, 'graph', 'fictional-sweep', '2026-08-12', "
                "'fictional sweep campus')",
                (GRAPH_RELEASE,),
            )
            cur.execute(
                "INSERT INTO spine.graph_releases "
                "(tenant_id, release_id, ontology_release, compiled_from) "
                "VALUES (%s, %s, %s, %s)",
                (
                    T1,
                    GRAPH_RELEASE,
                    ontology,
                    '{"source":"synthetic sweep","run":"652-638"}',
                ),
            )
            for node_id, node_type, label in (
                (HALL, "space", "Loop Hall"),
                (ANNEX, "space", "Loop Annex"),
                (DESK, "duty_seat", "Loop Facilities"),
            ):
                cur.execute(
                    "INSERT INTO spine.graph_nodes "
                    "(tenant_id, release_id, ontology_release, node_id, "
                    "node_type, label, epistemic_class, provenance) "
                    "VALUES (%s, %s, %s, %s, %s, %s, 'asserted_fact', "
                    "'{\"source_document\":\"campus-plan.pdf\"}')",
                    (T1, GRAPH_RELEASE, ontology, node_id, node_type, label),
                )
            cur.execute(
                "INSERT INTO spine.graph_edges "
                "(tenant_id, release_id, ontology_release, edge_type, "
                "src_node, dst_node, epistemic_class, provenance, attrs) "
                "VALUES (%s, %s, %s, 'route_to', %s, %s, 'asserted_fact', "
                "'{\"source_document\":\"campus-plan.pdf\"}', "
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, GRAPH_RELEASE, ontology, HALL, DESK),
            )
            for member_ref, phone in (
                (REPORTER_1, EP_REPORTER_1),
                (REPORTER_2, EP_REPORTER_2),
            ):
                cur.execute(
                    "INSERT INTO spine.memberships "
                    "(tenant_id, member_ref, entity_ref, relation, valid_from, "
                    "source, as_of, mirrored_at) "
                    "VALUES (%s, %s, %s, 'residence', %s, 'sis.housing', %s, %s)",
                    (
                        T1,
                        member_ref,
                        HALL,
                        STORY_NOW - timedelta(days=30),
                        STORY_NOW - timedelta(hours=1),
                        STORY_NOW,
                    ),
                )
                cur.execute(
                    "INSERT INTO spine.member_contacts "
                    "(tenant_id, member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) "
                    "VALUES (%s, %s, 'sms', %s, 'sis.contacts', %s, %s), "
                    "(%s, %s, 'email', %s, 'sis.contacts', %s, %s)",
                    (
                        T1,
                        member_ref,
                        phone,
                        STORY_NOW - timedelta(hours=1),
                        STORY_NOW,
                        T1,
                        member_ref,
                        member_ref,
                        STORY_NOW - timedelta(hours=1),
                        STORY_NOW,
                    ),
                )
            cur.execute(
                "UPDATE spine.tenants SET timezone = %s WHERE tenant_id = %s",
                ("America/Los_Angeles", T1),
            )

    def setUp(self) -> None:
        os.environ["SPINE_TENANT_ID"] = T1
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(
                "DELETE FROM spine.provider_health WHERE provider = %s",
                (health_provider(self.conn),),
            )
        # Ensure dean-rivera is on-call with no backup so when dean-rivera is
        # contested on Case 1 & Case 2, appeals route cleanly to r-okafor
        # (campus-wide on-call role) and ops-lead stays available for take-over.
        self._set_oncall(DEAN)

    def _http(self) -> httpx.Client:
        c = httpx.Client(base_url=self.base_url, timeout=20.0)
        self.addCleanup(c.close)
        return c

    def _q(self, sql: str, *params):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []

    def _signed_in(self, handle: str) -> httpx.Client:
        c = self._http()
        r = c.post(
            "/api/console/session/login",
            json={"handle": handle, "password": PW},
        )
        self.assertEqual(r.status_code, 200, r.text)
        return c

    def _set_oncall(self, primary: str, backup: str | None = None) -> None:
        c = self._signed_in(DEAN)
        body: dict = {"primary_ref": primary, "primary_endpoint": EP_PRIMARY}
        if backup is not None:
            body.update(backup_ref=backup, backup_endpoint=EP_BACKUP)
        r = c.put("/api/console/oncall/roster", json=body)
        self.assertEqual(r.status_code, 200, r.text)

    def _mind(self, mode: str = "confident"):
        def _call(step, prompt, on_progress):
            ans = living._confident(step)
            if step == "u3":
                ans = {
                    **ans,
                    "graph_release_ref": GRAPH_RELEASE,
                    "candidates": [
                        {"entity_ref": HALL, "rank": 1, "score": 0.95},
                        {"entity_ref": ANNEX, "rank": 2, "score": 0.10},
                    ],
                }
            if mode == "not_campus" and step == "u1":
                ans = {**ans, "campus_relevant": False, "emergency_like": False}
            return ans

        return worker.Understanding(
            call=_call,
            prompts_for=living._scripted_prompt,
            model_for=lambda step: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            window_at=lambda now: "business_hours",
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)
            ),
        )

    def _beat(
        self,
        *,
        mode: str | None = None,
        sms: _FakeSmsWire | None = None,
        email: _FakeEmailWire | None = None,
        now: datetime = STORY_NOW,
    ) -> dict:
        out = worker.beat(
            self.conn,
            tenant_id=T1,
            adapter=sms if sms is not None else _FakeSmsWire(),
            email_adapter=email if email is not None else _FakeEmailWire(),
            understanding=self._mind(mode) if mode is not None else None,
            sign=self._authority[0],
            window_at=lambda _now: "business_hours",
            now=now,
            trusted_ca_pem=self._authority[1],
        )
        self.assertEqual(out["errors"], {}, out)
        return out

    def _submit_report(self, reporter_ref: str, text: str) -> dict:
        r = self._http().post(
            "/api/reports",
            json={"reporter_ref": reporter_ref, "content_text": text},
        )
        self.assertEqual(r.status_code, 200, r.text)
        data = r.json()
        self.assertEqual(data["disposition"], "admitted", data)
        return data

    def _contest_via_receipt_door(self, receipt: str, why: str) -> httpx.Response:
        return self._http().post(
            f"/r/{receipt}",
            data={"why": why},
            headers={
                "Content-Type": "application/x-www-form-urlencoded; charset=utf-8"
            },
        )

    def _read_receipt(self, receipt: str) -> httpx.Response:
        return self._http().get(f"/r/{receipt}")

    def _case1_turned_away_contested(
        self,
        tag: str,
        *,
        contest_words: str | None = None,
    ) -> dict:
        """Create Case 1: member submits report -> worker hands to human ->
        dean-rivera closes not-campus -> member contests via POST /r/{receipt}."""
        filed = self._submit_report(
            REPORTER_1,
            f"Loop Hall east wing lights ({tag}) are out on the second floor.",
        )
        self._beat(mode="not_campus")
        card_id = filed["card_id"]
        self.assertEqual(self._card_base(card_id), "triage_review")
        dean = self._signed_in(DEAN)
        nc = dean.post(
            f"/api/console/cards/{card_id}/not-campus",
            json={"reason": f"Fictional ({tag}): marked off-campus road light."},
        )
        self.assertEqual(nc.status_code, 200, nc.text)
        self.assertEqual(self._card_base(card_id), "closed_not_campus")

        before_contest = self._read_receipt(filed["receipt"])
        self.assertEqual(before_contest.status_code, 200)
        self.assertIn(NOT_CAMPUS_SEATED, before_contest.text)
        self.assertIn(NOT_CAMPUS_POINTER, before_contest.text)

        words = contest_words or (
            f"Case 1 ({tag}): Loop Hall east wing is campus housing, "
            "not city property."
        )
        posted = self._contest_via_receipt_door(filed["receipt"], words)
        self.assertEqual(posted.status_code, 200, posted.text)

        [(appeal_id, state, routed_to)] = self._q(
            "SELECT appeal_id::text, state, routed_to FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s "
            "ORDER BY created_at DESC LIMIT 1",
            T1,
            filed["report_id"],
        )
        return {
            **filed,
            "appeal_id": appeal_id,
            "appeal_state": state,
            "held_by": routed_to,
            "contest_words": words,
            "before_contest_html": before_contest.text,
            "after_contest_html": posted.text,
        }

    def _case2_resolved_contested(
        self,
        tag: str,
        *,
        contest_words: str | None = None,
    ) -> dict:
        """Create Case 2: member submits report -> real worker + dean-rivera
        walk it all the way to terminal `resolved` -> member contests via
        POST /r/{receipt}."""
        filed = self._submit_report(
            REPORTER_2,
            f"Loop Hall corridor power ({tag}) dropped and exit signs are dark.",
        )
        card_id = filed["card_id"]
        self._beat(mode="confident")
        self.assertEqual(self._card_tuple(card_id)[:2], ("active", "owner_assigned"))

        dean = self._signed_in(DEAN)
        assigned = dean.post(
            f"/api/console/cards/{card_id}/assign",
            json={"assignee_ref": DEAN, "ack_minutes": 30},
        )
        self.assertEqual(assigned.status_code, 200, assigned.text)
        ack_resp = dean.post(
            f"/api/console/assignments/{assigned.json()['assignment_id']}/acknowledge",
            json={},
        )
        self.assertEqual(ack_resp.status_code, 200, ack_resp.text)
        self.assertEqual(self._card_tuple(card_id)[:2], ("active", "acknowledged"))

        notices = dean.get(f"/api/console/cards/{card_id}/notices")
        self.assertEqual(notices.status_code, 200, notices.text)
        [notice] = notices.json()["notices"]
        notice_id = notice["notice_id"]
        r_hash = notice["rendering_hash"]

        approved = dean.post(
            f"/api/console/notices/{notice_id}/approve",
            json={
                "reason": f"Fictional ({tag}): warn Loop Hall residents.",
                "rendering_hash": r_hash,
            },
        )
        self.assertEqual(approved.status_code, 200, approved.text)
        # Dispatch the notice via the real worker + fake wires.
        self._beat()
        resolved_notice = dean.post(
            f"/api/console/notices/{notice_id}/resolve",
            json={"reason": f"Fictional ({tag}): notice window completed."},
        )
        self.assertEqual(resolved_notice.status_code, 200, resolved_notice.text)

        [(wo_id,)] = self._q(
            "SELECT wo_id::text FROM spine.work_orders "
            "WHERE tenant_id = %s AND card_id = %s ORDER BY created_at LIMIT 1",
            T1,
            card_id,
        )
        wo_closed = dean.post(
            f"/api/console/work-orders/{wo_id}/close",
            json={"cause": "done", "note": f"Fictional ({tag}): panel reset."},
        )
        self.assertEqual(wo_closed.status_code, 200, wo_closed.text)

        attested = dean.post(
            f"/api/console/cards/{card_id}/attest-verification",
            json={
                "reason_code": "effect_requires_instrumented_or_regulated_test",
                "evidence": f"Fictional ({tag}): corridor panel load-tested.",
                "override_reason": "Fictional: instrumented panel verification.",
            },
        )
        self.assertEqual(attested.status_code, 200, attested.text)

        # Clear any stale escalation task opened by the past-clock routing beat
        # (matches test_living_loop._to_the_gate).
        for task in dean.get("/api/console/stale").json()["tasks"]:
            if task["card_id"] == card_id:
                cleared = dean.post(
                    f"/api/console/stale/{task['task_id']}/resolve",
                    json={"reason": f"Fictional ({tag}): assigned and worked."},
                )
                self.assertEqual(cleared.status_code, 200, cleared.text)

        # Beat twice to fold + anchor + move active -> resolved_pending_proof
        # -> resolved.
        self._beat()
        self._beat()
        self.assertEqual(self._card_base(card_id), "resolved")

        before_contest = self._read_receipt(filed["receipt"])
        self.assertEqual(before_contest.status_code, 200)
        self.assertIn("Your report about Loop Hall is closed. The fix held.",
                      before_contest.text)

        words = contest_words or (
            f"Case 2 ({tag}): the Loop Hall exit signs went dark again "
            "right after closure."
        )
        posted = self._contest_via_receipt_door(filed["receipt"], words)
        self.assertEqual(posted.status_code, 200, posted.text)

        [(appeal_id, state, routed_to)] = self._q(
            "SELECT appeal_id::text, state, routed_to FROM spine.appeals "
            "WHERE tenant_id = %s AND concerns->>'report_id' = %s "
            "ORDER BY created_at DESC LIMIT 1",
            T1,
            filed["report_id"],
        )
        return {
            **filed,
            "appeal_id": appeal_id,
            "appeal_state": state,
            "held_by": routed_to,
            "contest_words": words,
            "before_contest_html": before_contest.text,
            "after_contest_html": posted.text,
        }

    def _card_base(self, card_id: str) -> str:
        [(base,)] = self._q(
            "SELECT base FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            T1,
            card_id,
        )
        return base

    def _card_tuple(self, card_id: str) -> tuple[str, str, str, str | None]:
        [row] = self._q(
            "SELECT base, resolve, overlay, prior_terminal FROM spine.cards "
            "WHERE tenant_id = %s AND card_id = %s",
            T1,
            card_id,
        )
        return row

    def _delivery_snapshot(self) -> dict[str, int]:
        tables = (
            ("notices", "spine.notices"),
            ("delivery_projections", "spine.delivery_projections"),
            ("outbox", "spine.outbox"),
            ("pages", "spine.pages"),
            ("page_deliveries", "spine.page_deliveries"),
            ("ride_back_asks", "spine.ride_back_asks"),
        )
        snap: dict[str, int] = {}
        for label, table in tables:
            [(cnt,)] = self._q(
                f"SELECT count(*) FROM {table} WHERE tenant_id = %s", T1
            )
            snap[label] = int(cnt)
        return snap

    def _chrome_sign_in(self, page: _ChromePage, handle: str) -> None:
        page.navigate(f"{self.base_url}/console")
        page.wait_for(
            "Boolean(document.getElementById('op-handle'))",
            label="sign-in form",
        )
        page.eval(
            f"""
            (() => {{
              const setVal = (el, v) => {{
                const proto = Object.getOwnPropertyDescriptor(
                  window.HTMLInputElement.prototype, 'value'
                ).set;
                proto.call(el, v);
                el.dispatchEvent(new Event('input', {{ bubbles: true }}));
              }};
              setVal(document.getElementById('op-handle'), {json.dumps(handle)});
              setVal(document.getElementById('op-password'), {json.dumps(PW)});
              document.querySelector('section.signin button[type="submit"]').click();
            }})()
            """
        )
        page.wait_for(
            "Boolean(document.querySelector('section[aria-label=\"Open appeals\"]'))",
            label="Open appeals section after sign-in",
        )

    def _chrome_wait_for_appeal(
        self, page: _ChromePage, appeal_id: str
    ) -> None:
        page.wait_for(
            f"Boolean(document.getElementById({json.dumps(f'appeal-who-{appeal_id}')}))",
            label=f"appeal row {appeal_id}",
        )

    # ── PASSING CONTROLS (MUST PASS ON 016439a3) ────────────────────────────

    def test_01_control_report_receipt_forged_refusal_and_member_contests(self):
        """Passing Control 1: report submission & receipt issuance, flat
        refusal for forged/tampered/unknown receipts, Case 1 (turned-away) and
        Case 2 (resolved) member contests via POST /r/{receipt}, plus standing
        question and emergency contest deflection controls."""
        # Forged, truncated, and tampered receipts get identical flat 404.
        bad_len = self._read_receipt("not-a-valid-receipt")
        tampered = self._read_receipt("A" * 43)
        post_bad = self._contest_via_receipt_door("A" * 43, "Forged contest")
        self.assertEqual(
            (bad_len.status_code, tampered.status_code, post_bad.status_code),
            (404, 404, 404),
        )
        self.assertEqual(bad_len.text, tampered.text)
        self.assertEqual(bad_len.text, post_bad.text)
        self.assertIn(receipt_door.REFUSED, bad_len.text)

        # Case 1 (turned-away not-campus) & Case 2 (worked/resolved).
        c1 = self._case1_turned_away_contested("ctrl1-c1")
        c2 = self._case2_resolved_contested("ctrl1-c2")
        for label, case in (("case1", c1), ("case2", c2)):
            with self.subTest(case=label):
                self.assertEqual(case["appeal_state"], "routed")
                self.assertEqual(case["held_by"], OKAFOR)
                page_html = self._read_receipt(case["receipt"]).text
                self.assertIn(HELD, page_html)
                self.assertNotIn("Answered:", page_html)
                for seat in (DEAN, OPS, OKAFOR):
                    self.assertNotIn(seat, page_html)
                self.assertNotIn(case["receipt"], page_html)
        # Case 1 hides the pointer to the form while her contest is open.
        self.assertNotIn(
            NOT_CAMPUS_POINTER, self._read_receipt(c1["receipt"]).text
        )

        # Standing question (un-anchored) control.
        asked = self._http().post(
            "/api/reports",
            json={
                "reporter_ref": REPORTER_1,
                "content_text": "Nobody told me Loop Annex closed early.",
                "appeal": {"where": "Loop Annex", "when": "Tuesday evening"},
            },
        )
        self.assertEqual(asked.status_code, 200, asked.text)
        ask_data = asked.json()
        self.assertEqual(ask_data["disposition"], "appealed")
        ask_page = self._read_receipt(ask_data["receipt"])
        self.assertEqual(ask_page.status_code, 200)
        self.assertIn(HELD, ask_page.text)

        # Emergency contest on a terminal card returns 911 deflection page and
        # spawns a #1063 born-emergency card listed ahead of calm appeals.
        em_resp = self._contest_via_receipt_door(
            c1["receipt"],
            "There is smoke in Loop Hall stairwell right now!",
        )
        self.assertEqual(em_resp.status_code, 200)
        self.assertIn(receipt_door.DEFLECTION_HEADING, em_resp.text)
        holder_client = self._signed_in(OKAFOR)
        listed = holder_client.get("/api/console/appeals").json()["appeals"]
        em_rows = [
            a for a in listed
            if a["concerns"].get("report_id") == c1["report_id"]
            and a["emergency"] is True
        ]
        self.assertEqual(len(em_rows), 1)
        self.assertIsNotNone(em_rows[0]["concerns"].get("emergency"))

    def test_02_control_backend_appeal_routing_conflict_isolation_and_takeover(
        self,
    ):
        """Passing Control 2: GET /api/console/appeals routes away from
        contested seat (dean-rivera) to authorized holder (r-okafor), withholds
        reporter identity, enforces 403 on contested and shield seats, and
        permits take-over by another uncontested seat (ops-lead)."""
        c1 = self._case1_turned_away_contested("ctrl2-c1")
        aid = c1["appeal_id"]

        # Contested seat (dean-rivera) cannot answer or take over.
        dean = self._signed_in(DEAN)
        dean_list = dean.get("/api/console/appeals").json()["appeals"]
        [dean_row] = [a for a in dean_list if a["appeal_id"] == aid]
        self.assertEqual(
            (
                dean_row["this_seat"]["may_answer"],
                dean_row["this_seat"]["may_take_over"],
                dean_row["this_seat"]["code"],
            ),
            (False, False, "contested"),
        )
        self.assertNotIn(REPORTER_1, json.dumps(dean_row))
        self.assertEqual(
            dean.post(
                f"/api/console/appeals/{aid}/answer",
                json={"outcome": "handling_stands", "reason": "Fictional."},
            ).status_code,
            403,
        )
        self.assertEqual(
            dean.post(
                f"/api/console/appeals/{aid}/take-over",
                json={"reason": "Fictional take-over attempt."},
            ).status_code,
            403,
        )

        # Shield seat refused 403 on non-elevated appeal.
        shield = self._signed_in(SHIELD)
        self.assertEqual(
            shield.post(
                f"/api/console/appeals/{aid}/answer",
                json={"outcome": "handling_stands", "reason": "Fictional."},
            ).status_code,
            403,
        )

        # Authorized holder (r-okafor) sees may_answer=True.
        okafor = self._signed_in(OKAFOR)
        [ok_row] = [
            a for a in okafor.get("/api/console/appeals").json()["appeals"]
            if a["appeal_id"] == aid
        ]
        self.assertEqual(
            (
                ok_row["held_by"],
                ok_row["this_seat"]["may_answer"],
                ok_row["this_seat"]["may_take_over"],
            ),
            (OKAFOR, True, False),
        )

        # Uncontested non-holder (ops-lead) sees may_take_over=True and can
        # take over; r-okafor is then refused 403 not_yours.
        ops = self._signed_in(OPS)
        [ops_row] = [
            a for a in ops.get("/api/console/appeals").json()["appeals"]
            if a["appeal_id"] == aid
        ]
        self.assertEqual(
            (
                ops_row["this_seat"]["may_answer"],
                ops_row["this_seat"]["may_take_over"],
                ops_row["this_seat"]["code"],
            ),
            (False, True, "not_yours"),
        )
        took = ops.post(
            f"/api/console/appeals/{aid}/take-over",
            json={"reason": "Fictional: ops-lead covering for r-okafor."},
        )
        self.assertEqual(took.status_code, 200, took.text)
        self.assertEqual(took.json()["held_by"], OPS)
        self.assertEqual(
            okafor.post(
                f"/api/console/appeals/{aid}/answer",
                json={"outcome": "handling_stands", "reason": "Fictional."},
            ).status_code,
            403,
        )

    def test_03_control_real_chrome_signin_appeals_panel_and_handling_stands(
        self,
    ):
        """Passing Control 3: Real Chrome 159 witnessed operator sign-in at
        /console, DOM + Accessibility.getFullAXTree inspection of Open appeals,
        and end-to-end keyboard answer (`handling_stands`) reflected on the
        member's zero-cookie GET /r/{receipt} page in Chrome."""
        c1 = self._case1_turned_away_contested("ctrl3-c1")
        aid = c1["appeal_id"]

        op_page = self.chrome.new_page()
        self.addCleanup(op_page.close)

        # Before sign-in: masthead shows signed out, Open appeals absent.
        op_page.navigate(f"{self.base_url}/console")
        op_page.wait_for(
            "Boolean(document.getElementById('op-handle'))",
            label="signed-out sign-in form",
        )
        signed_out_meta = op_page.eval(
            "document.querySelector('header.mast .meta')?.textContent || ''"
        )
        self.assertEqual(signed_out_meta, "no operator signed in")
        self.assertFalse(
            op_page.eval(
                "Boolean(document.querySelector('section[aria-label=\"Open appeals\"]'))"
            )
        )

        # Witnessed sign-in as authorized holder (r-okafor).
        self._chrome_sign_in(op_page, OKAFOR)
        self._chrome_wait_for_appeal(op_page, aid)

        ax = op_page.ax_nodes()
        region_names = [n["name"] for n in ax if n["role"] == "region"]
        self.assertIn("Open appeals", region_names)
        combobox_names = [n["name"] for n in ax if n["role"] == "combobox"]
        self.assertTrue(
            any(aid in name and "Outcome" in name for name in combobox_names),
            f"Outcome combobox missing from AXTree: {combobox_names}",
        )
        # Reporter identity never leaks into the rendered console DOM.
        body_text = op_page.eval("document.body.innerText")
        self.assertNotIn(REPORTER_1, body_text)
        self.assertIn(c1["contest_words"], body_text)

        # Select handling_stands + fill reason + trigger keyboard confirm step
        # (Enter opens .confirmstep -> Confirm commits).
        op_page.eval(
            f"""
            (() => {{
              const sel = document.getElementById({json.dumps(f'appeal-outcome-{aid}')});
              const sProto = Object.getOwnPropertyDescriptor(
                window.HTMLSelectElement.prototype, 'value'
              ).set;
              sProto.call(sel, 'handling_stands');
              sel.dispatchEvent(new Event('change', {{ bubbles: true }}));

              const inp = document.getElementById({json.dumps(f'appeal-answer-reason-{aid}')});
              const iProto = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype, 'value'
              ).set;
              iProto.call(inp, 'Fictional: checked campus parcel map; road light is municipal.');
              inp.dispatchEvent(new Event('input', {{ bubbles: true }}));
              document.getElementById({json.dumps(f'appeal-answer-act-{aid}')}).focus();
            }})()
            """
        )
        op_page.press_key("Enter", "Enter", 13)
        op_page.wait_for(
            f"Boolean(document.getElementById({json.dumps(f'appeal-answer-act-{aid}-confirm')}))",
            label="issue 961 confirm step",
        )
        op_page.eval(
            f"document.getElementById({json.dumps(f'appeal-answer-act-{aid}-confirm')}).click()"
        )
        op_page.wait_for(
            f"!document.getElementById({json.dumps(f'appeal-who-{aid}')})",
            label="answered appeal removed from Open appeals list",
        )

        # Follow back to member's receipt page in a fresh ZERO-cookie Chrome
        # context (holding ONLY the receipt URL).
        member_page = self.chrome.new_page()
        self.addCleanup(member_page.close)
        member_page.navigate(f"{self.base_url}/r/{c1['receipt']}")
        member_text = member_page.eval("document.body.innerText")
        self.assertIn(HELD, member_text)
        self.assertIn(RIGHT_ANSWER_TEXT, member_text)
        self.assertNotIn("municipal", member_text)
        self.assertNotIn(OKAFOR, member_text)

    def test_04_control_backend_api_reopen_works_on_not_campus_and_resolved(
        self,
    ):
        """Passing Control 4: Backend API POST /cards/{id}/reopen accepts BOTH
        closed_not_campus (Case 1) and resolved (Case 2), unblocking
        handling_was_wrong, and worker.beat returns reopened Case 1 to triage
        with REENTERED_TRIAGE on GET /r/{receipt}."""
        c1 = self._case1_turned_away_contested("ctrl4-c1")
        c2 = self._case2_resolved_contested("ctrl4-c2")
        okafor = self._signed_in(OKAFOR)

        # Before reopen: handling_was_wrong is refused 409 on both cases.
        for label, case in (("case1", c1), ("case2", c2)):
            with self.subTest(phase="before_reopen", case=label):
                r = okafor.post(
                    f"/api/console/appeals/{case['appeal_id']}/answer",
                    json={
                        "outcome": "handling_was_wrong",
                        "reason": "Fictional: should be reconsidered.",
                    },
                )
                self.assertEqual(r.status_code, 409, r.text)
                self.assertEqual(r.json()["detail"], STILL_CLOSED_REFUSAL)

        # Reopen both Case 1 (closed_not_campus) and Case 2 (resolved).
        r1 = okafor.post(
            f"/api/console/cards/{c1['card_id']}/reopen",
            json={"reason": "Fictional: Loop Hall east wing is campus property."},
        )
        self.assertEqual(r1.status_code, 200, r1.text)
        self.assertEqual(
            (r1.json()["base"], r1.json()["prior_terminal"]),
            ("reopened_for_correction", "closed_not_campus"),
        )
        r2 = okafor.post(
            f"/api/console/cards/{c2['card_id']}/reopen",
            json={"reason": "Fictional: corridor exit signs failed again."},
        )
        self.assertEqual(r2.status_code, 200, r2.text)
        self.assertEqual(
            (r2.json()["base"], r2.json()["prior_terminal"]),
            ("reopened_for_correction", "resolved"),
        )

        # After reopen, BEFORE answering: receipt shows reopened case but
        # appeal is still unanswered.
        for label, case in (("case1", c1), ("case2", c2)):
            with self.subTest(phase="reopened_before_answer", case=label):
                html_text = self._read_receipt(case["receipt"]).text
                self.assertIn(HELD, html_text)
                self.assertNotIn("Answered:", html_text)
                self.assertIn(REOPENED_TEXT, html_text)
                self.assertIn(NO_NEED_TEXT, html_text)

        # Now handling_was_wrong succeeds on both reopened cases.
        for label, case in (("case1", c1), ("case2", c2)):
            with self.subTest(phase="answer_after_reopen", case=label):
                ans = okafor.post(
                    f"/api/console/appeals/{case['appeal_id']}/answer",
                    json={
                        "outcome": "handling_was_wrong",
                        "reason": f"Fictional ({label}): reopened after review.",
                    },
                )
                self.assertEqual(ans.status_code, 200, ans.text)
                html_text = self._read_receipt(case["receipt"]).text
                self.assertIn(WRONG_ANSWER_TEXT, html_text)
                self.assertIn(REOPENED_TEXT, html_text)
                self.assertNotIn(OKAFOR, html_text)

        # Worker beat returns Case 1 (closed_not_campus, no dispatched notice)
        # to triaged and renders REENTERED_TRIAGE on GET /r/{receipt}.
        self._beat()
        self.assertEqual(self._card_base(c1["card_id"]), "triaged")
        c1_after_beat = self._read_receipt(c1["receipt"]).text
        self.assertIn(WRONG_ANSWER_TEXT, c1_after_beat)
        self.assertIn(REENTERED_TEXT, c1_after_beat)

    # ── FAILING WITNESSES (FIRST MISSING STEP, FF, PG ON 016439a3) ──────────

    def test_05_FIRST_MISSING_STEP_chrome_reopen_absent_and_catch22_deadlock(
        self,
    ):
        """FIRST MISSING STEP (#638 Act 9 + #652 Catch-22, preserved
        independently): In Real Chrome 159, selecting `handling_was_wrong` in
        Appeals.tsx tells the holder to reopen the card first and server
        returns 409; yet neither /console nor /console?card=<id> has ANY reopen
        control in the DOM, AXTree, or keyboard Tab order."""
        c1 = self._case1_turned_away_contested("fms-c1")
        c2 = self._case2_resolved_contested("fms-c2")
        aid = c1["appeal_id"]

        page = self.chrome.new_page()
        self.addCleanup(page.close)
        self._chrome_sign_in(page, OKAFOR)
        self._chrome_wait_for_appeal(page, aid)

        # Select handling_was_wrong -> verify exact caveat in DOM.
        page.eval(
            f"""
            (() => {{
              const sel = document.getElementById({json.dumps(f'appeal-outcome-{aid}')});
              const sProto = Object.getOwnPropertyDescriptor(
                window.HTMLSelectElement.prototype, 'value'
              ).set;
              sProto.call(sel, 'handling_was_wrong');
              sel.dispatchEvent(new Event('change', {{ bubbles: true }}));

              const inp = document.getElementById({json.dumps(f'appeal-answer-reason-{aid}')});
              const iProto = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype, 'value'
              ).set;
              iProto.call(inp, 'Fictional: Loop Hall east wing is campus property.');
              inp.dispatchEvent(new Event('input', {{ bubbles: true }}));
              document.getElementById({json.dumps(f'appeal-answer-act-{aid}')}).focus();
            }})()
            """
        )
        caveat_text = page.eval(
            f"document.getElementById({json.dumps(f'appeal-caveat-{aid}')})?.textContent || ''"
        )
        self.assertEqual(caveat_text, HANDLING_WRONG_CAVEAT)

        # Attempt to commit via keyboard confirm step -> live HTTP 409 refusal.
        page.press_key("Enter", "Enter", 13)
        page.wait_for(
            f"Boolean(document.getElementById({json.dumps(f'appeal-answer-act-{aid}-confirm')}))",
            label="confirm step for handling_was_wrong",
        )
        page.eval(
            f"document.getElementById({json.dumps(f'appeal-answer-act-{aid}-confirm')}).click()"
        )
        refusal_text = page.wait_for(
            f"""
            (() => {{
              const el = document.querySelector(
                'p.refused[data-refusal-appeal-id="{aid}"]'
              );
              return el && el.textContent.trim() ? el.textContent.trim() : null;
            }})()
            """,
            label="409 refusal for handling_was_wrong on closed card",
        )
        self.assertEqual(refusal_text, STILL_CLOSED_REFUSAL)

        # Now open BOTH Case 1 (?card=c1) and Case 2 (?card=c2) directly in
        # Chrome and inspect DOM + AXTree + keyboard Tab stops for any Reopen
        # control (including expanding collapsed <details> sections).
        observed_cards = {}
        for label, case in (("case1_not_campus", c1), ("case2_resolved", c2)):
            page.navigate(f"{self.base_url}/console?card={case['card_id']}")
            page.wait_for(
                "Boolean(document.querySelector('section[aria-label=\"Card work actions\"]'))"
                " && Boolean(document.querySelector('section[aria-label=\"What holds this card open\"]'))"
                " && Boolean(document.querySelector('section[aria-label=\"Card and notice actions\"]'))",
                label=f"card view settled for {label}",
            )
            # Expand collapsed <details> so CardNoticeActions and LateDisposition
            # controls are fully mounted before DOM + AXTree + Tab inspection.
            page.eval(
                """
                (() => {
                  for (const d of document.querySelectorAll('details')) {
                    if (!d.open) d.querySelector('summary')?.click();
                  }
                })()
                """
            )
            time.sleep(0.3)
            ax = page.ax_nodes()
            ax_buttons = [n["name"] for n in ax if n["role"] == "button"]
            reopen_buttons = [
                b for b in ax_buttons if "reopen" in b.lower()
            ]
            # Real keyboard Tab walk over the card-scoped sections.
            tab_labels = page.eval(
                """
                (() => {
                  const sel = 'section.caseroom, section[aria-label="Card and notice actions"], '
                    + 'section[aria-label="What holds this card open"], '
                    + 'section[aria-label="Late disposition facts"], '
                    + 'section[aria-label="Card work actions"], section.ledgrid';
                  const nodes = [];
                  for (const sec of document.querySelectorAll(sel)) {
                    for (const el of sec.querySelectorAll(
                      'a[href], button, input, select, textarea, summary'
                    )) {
                      nodes.push((el.tagName + ':' + (el.textContent || el.id || '')).trim().replace(/\\s+/g, ' ').slice(0, 80));
                    }
                  }
                  return nodes;
                })()
                """
            )
            # Real keyboard Tab walk via CDP Input.dispatchKeyEvent starting
            # from the first card-scoped <summary> control.
            page.eval(
                "document.querySelector('section[aria-label=\"Card and notice actions\"] summary')?.focus()"
            )
            keyboard_tab_stops = []
            for _ in range(30):
                active_desc = page.eval(
                    """
                    (() => {
                      const el = document.activeElement;
                      if (!el || el === document.body) return 'BODY';
                      const sec = el.closest('section');
                      const secLabel = sec ? (sec.getAttribute('aria-label') || sec.className) : '';
                      const label = (el.getAttribute('aria-label') || el.textContent || el.id || '')
                        .trim().replace(/\\s+/g, ' ').slice(0, 60);
                      return secLabel + ' > ' + el.tagName + ':' + label;
                    })()
                    """
                )
                keyboard_tab_stops.append(active_desc)
                page.press_key("Tab", "Tab", 9)
                if active_desc.startswith("ledgrid > A:Export sealed proof"):
                    break
            observed_cards[label] = {
                "card_id": case["card_id"],
                "base": self._card_base(case["card_id"]),
                "ax_buttons_in_page": ax_buttons,
                "reopen_buttons_found": reopen_buttons,
                "keyboard_tab_stops": keyboard_tab_stops,
                "card_section_interactive_controls": tab_labels,
            }

        self.assertTrue(
            all(v["reopen_buttons_found"] for v in observed_cards.values()),
            "FIRST MISSING STEP (#638 Act 9 + #652 Catch-22 deadlock on "
            "016439a3): Appeals.tsx explicitly tells the holder "
            f"{HANDLING_WRONG_CAVEAT!r} and backend refuses handling_was_wrong "
            f"with HTTP 409 ({STILL_CLOSED_REFUSAL!r}), yet ZERO Reopen "
            "control exists anywhere in /console or /console?card=<id> DOM, "
            "AXTree, or keyboard Tab order (nor Corrections/Confessions). "
            f"Observed Chrome 159 card views: {json.dumps(observed_cards)}",
        )

    def test_06_FF1_calm_appeal_missing_open_card_link_and_storm_omits_closed(
        self,
    ):
        """FF-1 (Functional Failure in Appeals.tsx): Calm appeals on closed or
        turned-away cards render NO link to /console?card=<card_id> (gated on
        hasEmergency in Appeals.tsx), and Storm (GET /api/console/queue) omits
        terminal cards, leaving zero clickable/keyboard navigation from
        /console to the card the operator is told to reopen."""
        c1 = self._case1_turned_away_contested("ff1-c1")
        c2 = self._case2_resolved_contested("ff1-c2")
        # Add an emergency contest on c1 as a positive control showing that
        # emergency appeals DO render an Open card link while calm ones do not.
        em_resp = self._contest_via_receipt_door(
            c1["receipt"],
            "Emergency control: smoke seen in Loop Hall corridor.",
        )
        self.assertEqual(em_resp.status_code, 200)

        page = self.chrome.new_page()
        self.addCleanup(page.close)
        self._chrome_sign_in(page, OKAFOR)
        self._chrome_wait_for_appeal(page, c1["appeal_id"])
        self._chrome_wait_for_appeal(page, c2["appeal_id"])

        nav_audit = page.eval(
            f"""
            (() => {{
              const sec = document.querySelector('section[aria-label="Open appeals"]');
              const articles = [...sec.querySelectorAll('article.esc')].map((art) => ({{
                who: art.querySelector('.escwho')?.textContent?.trim(),
                kicker: art.querySelector('.esckick')?.textContent?.trim(),
                links: [...art.querySelectorAll('a[href]')].map((a) => ({{
                  text: a.textContent.trim(),
                  href: a.getAttribute('href'),
                }})),
              }}));
              const allPageLinksToC1 = [...document.querySelectorAll('a[href]')]
                .filter((a) => (a.getAttribute('href') || '').includes({json.dumps(c1['card_id'])}))
                .map((a) => ({{ text: a.textContent.trim(), href: a.getAttribute('href') }}));
              const allPageLinksToC2 = [...document.querySelectorAll('a[href]')]
                .filter((a) => (a.getAttribute('href') || '').includes({json.dumps(c2['card_id'])}))
                .map((a) => ({{ text: a.textContent.trim(), href: a.getAttribute('href') }}));
              return {{ articles, allPageLinksToC1, allPageLinksToC2 }};
            }})()
            """
        )
        ax_links = [
            n["name"] for n in page.ax_nodes() if n["role"] == "link"
        ]
        # Verify Storm queue excludes both terminal cards.
        queue_ids = [
            row["card_id"]
            for row in self._signed_in(OKAFOR)
            .get("/api/console/queue")
            .json()["rows"]
        ]
        self.assertNotIn(c1["card_id"], queue_ids)
        self.assertNotIn(c2["card_id"], queue_ids)

        c1_article = next(
            a for a in nav_audit["articles"] if a["who"] == c1["appeal_id"]
        )
        c2_article = next(
            a for a in nav_audit["articles"] if a["who"] == c2["appeal_id"]
        )
        em_articles = [
            a for a in nav_audit["articles"]
            if "emergency" in (a["kicker"] or "").lower()
        ]
        # Positive control: emergency appeal DOES carry an Open card link.
        self.assertTrue(
            em_articles and len(em_articles[0]["links"]) >= 1,
            f"Expected emergency control appeal to render Open card link: {em_articles}",
        )

        self.assertTrue(
            bool(c1_article["links"]) and bool(c2_article["links"]),
            "FF-1 (Appeals.tsx:2357 calm-appeal navigation defect): Calm "
            "appeals for Case 1 (closed_not_campus) and Case 2 (resolved) "
            "render ZERO <a href='/console?card=...'> links in DOM/AXTree "
            "(gated behind hasEmergency), and Storm omits terminal cards — "
            "only emergency appeals get Open card links. "
            f"c1_article={c1_article}, c2_article={c2_article}, "
            f"emergency_control={em_articles}, "
            f"allPageLinksToC2={nav_audit['allPageLinksToC2']}, "
            f"ax_links={ax_links}",
        )

    def test_07_FF2_card_view_missing_summary_endpoint_and_misleading_no_case(
        self,
    ):
        """FF-2 (Functional Failure on /console?card=<id>): GET
        /api/console/cards/{id} does not exist (404); CaseRoom displays
        '✕ no case' on a real contested closed_not_campus card; CardWorkActions
        exposes 5 inapplicable 409-bound active forms; and Holds renders raw
        'returns_to_triage / 0 harmed / blocks closure' after reopen."""
        c1 = self._case1_turned_away_contested("ff2-c1")
        okafor = self._signed_in(OKAFOR)

        # Direct card summary endpoint does not exist.
        card_get = okafor.get(f"/api/console/cards/{c1['card_id']}")
        notices_get = okafor.get(f"/api/console/cards/{c1['card_id']}/notices")
        ledger_before_fold = okafor.get(
            f"/api/console/cards/{c1['card_id']}/ledger"
        )
        pre_fold_literals = (
            [e["literal"] for e in ledger_before_fold.json()["entries"]]
            if ledger_before_fold.status_code == 200
            else []
        )

        page = self.chrome.new_page()
        self.addCleanup(page.close)
        self._chrome_sign_in(page, OKAFOR)
        page.navigate(f"{self.base_url}/console?card={c1['card_id']}")
        page.wait_for(
            "Boolean(document.querySelector('section.caseroom'))"
            " && Boolean(document.querySelector('section[aria-label=\"Card work actions\"]'))"
            " && Boolean(document.querySelector('section[aria-label=\"What holds this card open\"]'))",
            label="Case 1 card view panels",
        )
        caseroom_text = page.eval(
            "document.querySelector('section.caseroom')?.innerText?.trim() || ''"
        )
        holds_text_closed = page.eval(
            "document.querySelector('section[aria-label=\"What holds this card open\"]')?.innerText?.trim() || ''"
        )
        work_actions_titles = page.eval(
            """
            [...document.querySelectorAll(
              'section[aria-label="Card work actions"] .escwho'
            )].map((el) => el.textContent.trim())
            """
        )

        # Reopen via backend API and inspect Chrome card view again.
        reopen = okafor.post(
            f"/api/console/cards/{c1['card_id']}/reopen",
            json={"reason": "Fictional: reopen to inspect Chrome Holds view."},
        )
        self.assertEqual(reopen.status_code, 200, reopen.text)
        page.navigate(f"{self.base_url}/console?card={c1['card_id']}")
        page.wait_for(
            "(document.querySelector('section[aria-label=\"What holds this card open\"]')?.innerText || '').includes('returns_to_triage')",
            label="Holds section showing returns_to_triage after reopen",
        )
        holds_text_reopened = page.eval(
            "document.querySelector('section[aria-label=\"What holds this card open\"]')?.innerText?.trim() || ''"
        )

        self.assertTrue(
            card_get.status_code == 200 and "no case" not in caseroom_text.lower(),
            "FF-2 (Card View UX defect on closed_not_campus card): "
            f"GET /api/console/cards/{{id}} -> HTTP {card_get.status_code}; "
            f"GET /notices -> HTTP {notices_get.status_code}; "
            f"GET /ledger (pre-fold) -> HTTP {ledger_before_fold.status_code} "
            f"(literals={pre_fold_literals!r}; unfolded report.dispositioned & "
            "appeal.opened invisible until next worker fold); "
            f"CaseRoom renders {caseroom_text!r} on a real contested card; "
            f"CardWorkActions renders 5 inapplicable active-card forms "
            f"{work_actions_titles!r} with zero Reopen form; "
            f"Holds (closed)={holds_text_closed!r}; "
            f"Holds (reopened)={holds_text_reopened!r}.",
        )

    def test_08_PG2_answer_reopen_decoupling_and_case2_reopened_dead_end(self):
        """PG-2 (Product Gap): (1) Answering should_have_been on an unreopened
        closed_not_campus card succeeds 200 and tells the member 'a correction
        follows' while leaving the card closed; (2) answer-then-reopen permits
        a direct contradiction on GET /r/{receipt}; (3) reopening Case 2
        (resolved) leaves it trapped in reopened_for_correction
        (awaiting_confession) with no path back to active work."""
        # (1) Coverage outcome bypass on closed_not_campus card.
        c1_cov = self._case1_turned_away_contested("pg2-cov")
        okafor = self._signed_in(OKAFOR)
        cov_ans = okafor.post(
            f"/api/console/appeals/{c1_cov['appeal_id']}/answer",
            json={
                "outcome": "should_have_been",
                "reason": "Fictional: coverage answer accepted on closed card.",
            },
        )
        self.assertEqual(cov_ans.status_code, 200, cov_ans.text)
        cov_card_base = self._card_base(c1_cov["card_id"])
        cov_receipt_html = self._read_receipt(c1_cov["receipt"]).text
        self.assertIn(SHOULD_HAVE_BEEN_TEXT, cov_receipt_html)

        # (2) Answer handling_stands then reopen -> contradictory receipt page.
        c1_contra = self._case1_turned_away_contested("pg2-contra")
        stands_ans = okafor.post(
            f"/api/console/appeals/{c1_contra['appeal_id']}/answer",
            json={
                "outcome": "handling_stands",
                "reason": "Fictional: initially affirmed.",
            },
        )
        self.assertEqual(stands_ans.status_code, 200, stands_ans.text)
        contra_reopen = okafor.post(
            f"/api/console/cards/{c1_contra['card_id']}/reopen",
            json={"reason": "Fictional: later reconsidered."},
        )
        self.assertEqual(contra_reopen.status_code, 200, contra_reopen.text)
        self._beat()
        contra_html = self._read_receipt(c1_contra["receipt"]).text
        has_contradiction = (
            RIGHT_ANSWER_TEXT in contra_html and REENTERED_TEXT in contra_html
        )

        # (3) Case 2 (resolved) reopened -> stuck in reopened_for_correction
        # with awaiting_confession; cannot re-assign or re-ratify; worker.beat
        # cannot return it to active work.
        c2 = self._case2_resolved_contested("pg2-c2")
        reopen_c2 = okafor.post(
            f"/api/console/cards/{c2['card_id']}/reopen",
            json={"reason": "Fictional: fix did not hold after closure."},
        )
        self.assertEqual(reopen_c2.status_code, 200, reopen_c2.text)
        ans_c2 = okafor.post(
            f"/api/console/appeals/{c2['appeal_id']}/answer",
            json={
                "outcome": "handling_was_wrong",
                "reason": "Fictional: corridor power dropped again.",
            },
        )
        self.assertEqual(ans_c2.status_code, 200, ans_c2.text)
        # Run worker beat twice to fold and run terminal/return organs.
        self._beat()
        self._beat()
        c2_tuple = self._card_tuple(c2["card_id"])
        c2_holds = okafor.get(
            f"/api/console/cards/{c2['card_id']}/holds"
        ).json()
        c2_ratify_rc = okafor.post(
            f"/api/console/cards/{c2['card_id']}/ratify",
            json={
                "issue_class": "utility.electric_power",
                "entity_ref": HALL,
                "urgency": "elevated",
                "safety_adjacent": False,
                "reason": "Fictional: try to re-triage reopened resolved card.",
            },
        ).status_code
        c2_assign_rc = okafor.post(
            f"/api/console/cards/{c2['card_id']}/assign",
            json={"assignee_ref": OPS, "ack_minutes": 30},
        ).status_code
        c2_receipt_html = self._read_receipt(c2["receipt"]).text

        self.fail(
            "PG-2 (Answer/Reopen decoupling + Case 2 reopened-resolved "
            "dead-end): "
            f"(1) should_have_been on closed_not_campus returned HTTP 200 and "
            f"renders {SHOULD_HAVE_BEEN_TEXT!r} while base stayed "
            f"{cov_card_base!r}; "
            f"(2) handling_stands followed by /reopen + beat leaves "
            f"contradiction={has_contradiction} (both 'handled was right' AND "
            "'that decision was wrong' on GET /r/{receipt}); "
            f"(3) reopened Case 2 (resolved) after 2 worker beats stays "
            f"trapped at tuple={c2_tuple!r}, "
            f"correction_holds={c2_holds['correction_holds']!r}, "
            f"ratify_status={c2_ratify_rc}, assign_status={c2_assign_rc}, "
            f"receipt still shows REOPENED_TEXT={REOPENED_TEXT in c2_receipt_html} "
            "with zero transition back to active repair and zero console UI "
            "for corrections/confessions."
        )

    def test_09_PG3_zero_proactive_delivery_on_appeal_answer_or_case_reopen(
        self,
    ):
        """PG-3 (Product Gap — Answer vs. Reopened Case vs. Delivery):
        Proves live that answering an appeal, reopening a closed_not_campus or
        resolved case, and running worker.beat (reopen_verdict_error + dispatch)
        create ZERO outbound deliveries, notices, outbox items, or fake wire
        messages to members with registered SMS and email contacts — passive
        pull on GET /r/{receipt} is the sole mechanism."""
        c1 = self._case1_turned_away_contested("pg3-c1")
        c2 = self._case2_resolved_contested("pg3-c2")
        okafor = self._signed_in(OKAFOR)

        # Fold pre-existing setup state cleanly so our delta measures ONLY
        # reopen + answer + verdict-error return.
        self._beat()
        before = self._delivery_snapshot()
        sms_wire = _FakeSmsWire()
        email_wire = _FakeEmailWire()

        # Reopen and answer both Case 1 and Case 2.
        self.assertEqual(
            okafor.post(
                f"/api/console/cards/{c1['card_id']}/reopen",
                json={"reason": "Fictional: reconsider Case 1."},
            ).status_code,
            200,
        )
        self.assertEqual(
            okafor.post(
                f"/api/console/appeals/{c1['appeal_id']}/answer",
                json={
                    "outcome": "handling_was_wrong",
                    "reason": "Fictional: Case 1 answer.",
                },
            ).status_code,
            200,
        )
        self.assertEqual(
            okafor.post(
                f"/api/console/cards/{c2['card_id']}/reopen",
                json={"reason": "Fictional: reconsider Case 2."},
            ).status_code,
            200,
        )
        self.assertEqual(
            okafor.post(
                f"/api/console/appeals/{c2['appeal_id']}/answer",
                json={
                    "outcome": "handling_was_wrong",
                    "reason": "Fictional: Case 2 answer.",
                },
            ).status_code,
            200,
        )

        # Run worker beats with live fake SMS and email receivers.
        self._beat(sms=sms_wire, email=email_wire)
        self._beat(sms=sms_wire, email=email_wire)
        after = self._delivery_snapshot()
        deltas = {k: after[k] - before[k] for k in before}

        # Confirm passive pull DOES show both answer and reopened/returned state.
        c1_page = self._read_receipt(c1["receipt"]).text
        c2_page = self._read_receipt(c2["receipt"]).text
        self.assertIn(WRONG_ANSWER_TEXT, c1_page)
        self.assertIn(REENTERED_TEXT, c1_page)
        self.assertIn(WRONG_ANSWER_TEXT, c2_page)
        self.assertIn(REOPENED_TEXT, c2_page)

        total_outbound = (
            len(sms_wire.sent)
            + len(email_wire.sent)
            + deltas["notices"]
            + deltas["delivery_projections"]
            + deltas["outbox"]
            + deltas["ride_back_asks"]
        )
        self.assertGreater(
            total_outbound,
            0,
            "PG-3 (ZERO proactive delivery on appeal answer OR case reopen): "
            "After reopening & answering both Case 1 (turned-away -> triaged) "
            "and Case 2 (resolved -> reopened_for_correction) and running 2 "
            "worker beats for reporters with registered SMS+email contacts "
            f"({REPORTER_1}, {REPORTER_2}), outbound deltas={deltas}, "
            f"sms_wire.sent={sms_wire.sent}, email_wire.sent={email_wire.sent}. "
            "Member notification is 100% passive pull via GET /r/{receipt}.",
        )

    def test_10_PG4_post_answer_operator_verification_blind_spot(self):
        """PG-4 (Product Gap): After answering an appeal and folding the chain,
        the appeal disappears from GET /api/console/appeals (Appeals.tsx), and
        the card Ledger in Chrome (/console?card=<id>) shows only literal
        `appeal.answered` + actor_ref, hiding both `outcome` and `reason`."""
        c1 = self._case1_turned_away_contested("pg4-c1")
        okafor = self._signed_in(OKAFOR)
        secret_reason = "Fictional audit reason 652-pg4: east wing is campus."
        self.assertEqual(
            okafor.post(
                f"/api/console/cards/{c1['card_id']}/reopen",
                json={"reason": "Fictional: reopen for PG4."},
            ).status_code,
            200,
        )
        self.assertEqual(
            okafor.post(
                f"/api/console/appeals/{c1['appeal_id']}/answer",
                json={
                    "outcome": "handling_was_wrong",
                    "reason": secret_reason,
                },
            ).status_code,
            200,
        )
        self._beat()

        # Answered appeal is absent from GET /api/console/appeals.
        open_ids = [
            a["appeal_id"]
            for a in okafor.get("/api/console/appeals").json()["appeals"]
        ]
        self.assertNotIn(c1["appeal_id"], open_ids)

        # Ledger API shows literal + actor_ref, NOT outcome or reason; export
        # JSON is the only place outcome/reason appear.
        ledger = okafor.get(
            f"/api/console/cards/{c1['card_id']}/ledger"
        ).json()
        [ans_entry] = [
            e for e in ledger["entries"] if e["literal"] == "appeal.answered"
        ]
        self.assertEqual(ans_entry["actor_ref"], OKAFOR)
        export_events = [
            e
            for e in okafor.get(
                f"/api/console/cards/{c1['card_id']}/export"
            ).json()["events"]
            if e["literal"] == "appeal.answered"
            and e["payload"].get("appeal_id") == c1["appeal_id"]
        ]
        self.assertEqual(len(export_events), 1)
        self.assertEqual(
            export_events[0]["payload"]["outcome"], "handling_was_wrong"
        )

        # Inspect Real Chrome /console?card=<id> after fold: neither outcome
        # nor reason is displayed anywhere on screen.
        page = self.chrome.new_page()
        self.addCleanup(page.close)
        self._chrome_sign_in(page, OKAFOR)
        page.navigate(f"{self.base_url}/console?card={c1['card_id']}")
        page.wait_for(
            "(document.querySelector('section.ledgrid')?.innerText || '').includes('appeal.answered')",
            label="Ledger showing appeal.answered",
        )
        full_text = page.eval("document.body.innerText")
        ledger_text = page.eval(
            "document.querySelector('section.ledgrid')?.innerText || ''"
        )
        self.assertIn("appeal.answered", ledger_text)
        self.assertIn(OKAFOR, ledger_text)

        self.assertTrue(
            ("handling_was_wrong" in full_text
             or "Report handling was wrong" in full_text)
            and secret_reason in full_text,
            "PG-4 (Post-answer operator visibility blind spot): After "
            "answering, the appeal vanishes from GET /api/console/appeals and "
            "Appeals.tsx; Ledger on /console?card=<id> renders only "
            f"'appeal.answered' + 'act of {OKAFOR}' with ZERO outcome and ZERO "
            "sealed reason visible anywhere in the console UI (only raw JSON "
            f"export carries them). Ledger text snippet={ledger_text[:400]!r}",
        )


if __name__ == "__main__":
    unittest.main()
