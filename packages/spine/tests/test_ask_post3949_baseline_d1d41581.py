"""Independent live PG18 + FastAPI/uvicorn + real headless Chrome 159 Ask baseline on d1d41581 (post-#3949).

Standalone stdlib unittest diagnostic suite verifying the complete 72-response
Ask matrix (`synthetic=true`, `synthetic=false`, and DB outage), editable
refusal restoration (`_keepable(words)`), refused reports without a question
field (`POST /ask/report` 422), the `#3949` (`30e06cb6`) over-long whole-message
and concurrent unassessed (`_reading_overlong` lock held -> `_read_for_danger`
returns `None`) paths, server bytes vs. real Chrome 159 `Accessibility.getFullAXTree`,
and exact parity against the PR `#3886` offline map class split.

Wholly fictional test environments only (`synthetic=true` and `synthetic=false`
fictional campus fixtures plus simulated DB outage). Safe output only: emitted
diagnostics record only fixed counts, outcome categories, structural byte
lengths, digest counts, and AXTree structural flags (never response HTML/text
bodies, raw input strings, record/request/token identifiers, URLs, or contact
destinations).
"""
from __future__ import annotations

import fcntl
import hashlib
import html
import http.client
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
from collections import Counter
from html.parser import HTMLParser
from unittest import mock
from urllib.parse import quote

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
import uvicorn  # noqa: E402

from packages.spine import record_requests, ride_back  # noqa: E402
from packages.spine.api import app as api_app  # noqa: E402
from packages.spine.api import ask_door, receipt_door  # noqa: E402
from packages.spine.intake.tripwire import tripwire_hit  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_ask_door_fictional_first as ff  # noqa: E402

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000003949"
SESSION_SECRET = "fictional-ask-post3949-baseline-secret"

_LANDMARK_ROLES = frozenset({
    "banner",
    "complementary",
    "contentinfo",
    "form",
    "main",
    "navigation",
    "region",
    "search",
})

_DEFAULT_CHROME_CANDIDATES = (
    os.path.join(os.sep, "Applications", "Google Chrome.app", "Contents", "MacOS", "Google Chrome"),
)


def _find_chrome() -> tuple[str, str]:
    """Locate real Google Chrome binary and verify its version string."""
    env_bin = os.environ.get("CHROME_BIN")
    candidates: list[str] = []
    if env_bin:
        candidates.append(env_bin)
    for name in ("google-chrome", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            candidates.append(found)
    candidates.extend(_DEFAULT_CHROME_CANDIDATES)
    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            proc = subprocess.run(
                [path, "--version"],
                capture_output=True,
                text=True,
                timeout=30,
                check=False,
            )
            version = (proc.stdout or "").strip()
            if proc.returncode == 0 and version:
                return path, version
    raise RuntimeError("real headless Google Chrome binary not available")


def _encode_wire_path(path: str) -> str:
    """Encode only non-ASCII characters in `path` as UTF-8 `%XX`, preserving
    existing ASCII percent-escapes and path slashes identically to httpx."""
    parts: list[str] = []
    for ch in path:
        if ord(ch) < 128:
            parts.append(ch)
        else:
            parts.append(quote(ch, safe=""))
    return "".join(parts)


class _HtmlInspector(HTMLParser):
    """Extract strictly structural HTML metrics (zero prose retention)."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.form_count = 0
        self.textarea_count = 0
        self.h1_count = 0
        self.link_count = 0
        self.ask_link_count = 0
        self.aria_describedby_on_textarea = False
        self.textarea_maxlength: int | None = None
        self.textarea_required = False
        self.textarea_values: list[str] = []
        self._in_textarea = False
        self._ta_buf: list[str] = []
        self._in_p = False
        self._p_buf: list[str] = []
        self.paragraphs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "form":
            self.form_count += 1
        elif tag == "textarea":
            self.textarea_count += 1
            self._in_textarea = True
            self._ta_buf = []
            if "aria-describedby" in attr_map:
                self.aria_describedby_on_textarea = True
            if "required" in attr_map:
                self.textarea_required = True
            raw_max = attr_map.get("maxlength")
            if raw_max is not None and raw_max.isdigit():
                self.textarea_maxlength = int(raw_max)
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "a":
            self.link_count += 1
            if attr_map.get("href") == "/ask":
                self.ask_link_count += 1
        elif tag == "p":
            self._in_p = True
            self._p_buf = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "textarea" and self._in_textarea:
            self._in_textarea = False
            self.textarea_values.append("".join(self._ta_buf))
            self._ta_buf = []
        elif tag == "p" and self._in_p:
            self._in_p = False
            self.paragraphs.append("".join(self._p_buf))
            self._p_buf = []

    def handle_data(self, data: str) -> None:
        if self._in_textarea:
            self._ta_buf.append(data)
        if self._in_p:
            self._p_buf.append(data)


def _n6_fragments() -> tuple[str, ...]:
    """Full N-6 string plus every individual sentence of N-6 so standalone
    caution-fragment leakage on non-fictional/outage pages is impossible."""
    full = ask_door.ASK_DRAFTS["N-6"]
    sentences = tuple(
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+", full)
        if s.strip()
    )
    return (full, *sentences)


def _drafts_in(body: bytes, register: dict[str, str]) -> list[str]:
    raw = body.decode("utf-8", "replace")
    seen = html.unescape(raw)
    return sorted(
        name for name, text in register.items()
        if text in seen or text in raw
    )


def _inspect_server_body(body: bytes, register: dict[str, str]) -> dict[str, object]:
    """Return ONLY safe structural metrics from raw HTTP response bytes."""
    raw = body.decode("utf-8", "replace")
    decoded = html.unescape(raw)
    parser = _HtmlInspector()
    parser.feed(raw)
    parser.close()

    n6_text = ask_door.ASK_DRAFTS["N-6"]
    n6_p_count = sum(1 for p in parser.paragraphs if n6_text in p)
    n6_frag_hits = sum(
        1 for frag in _n6_fragments()
        if frag in decoded or frag in raw
    )
    guidance_flags = [
        (s in decoded) for s in receipt_door.DEFLECTION_SAYS
    ]
    drafts_found = _drafts_in(body, register)
    ta_len = len(parser.textarea_values[0]) if parser.textarea_values else None

    return {
        "byte_len": len(body),
        "form_count": parser.form_count,
        "textarea_count": parser.textarea_count,
        "h1_count": parser.h1_count,
        "link_count": parser.link_count,
        "ask_link_count": parser.ask_link_count,
        "aria_describedby_attr": parser.aria_describedby_on_textarea,
        "textarea_maxlength": parser.textarea_maxlength,
        "textarea_required": parser.textarea_required,
        "textarea_restored_len": ta_len,
        "n6_paragraph_count": n6_p_count,
        "n6_in_drafts": "ASK_DRAFTS[N-6]" in drafts_found,
        "n6_fragment_hits": n6_frag_hits,
        "draft_match_count": len(drafts_found),
        "not_seated_count": decoded.count(receipt_door.NOT_SEATED),
        "draft_mark_count": decoded.count(ride_back.DRAFT_MARK),
        "deflection_heading_present": receipt_door.DEFLECTION_HEADING in decoded,
        "guidance_sentence_count": sum(1 for flag in guidance_flags if flag),
        "guidance_first_sentence_present": guidance_flags[0],
        "guidance_second_sentence_present": guidance_flags[1],
        "why_empty_present": ask_door.WHY_EMPTY in decoded,
        "why_too_long_present": ask_door.WHY_TOO_LONG in decoded,
        "why_unkeepable_present": ask_door.WHY_UNKEEPABLE in decoded,
        "report_refused_present": ask_door.REPORT_REFUSED in decoded,
    }


def _digest_http(status: int, headers: list[tuple[str, str]], body: bytes) -> str:
    """Compute the same 16-hex SHA-256 digest as `test_ask_door_fictional_first._digest`."""
    norm_headers = tuple(sorted(
        (k.lower(), v) for k, v in headers
        if k.lower() not in ff.STAMPED
    ))
    head = f"{status}\n" + "".join(f"{k}: {v}\n" for k, v in norm_headers)
    return hashlib.sha256(head.encode("latin-1") + b"\n" + body).hexdigest()[:16]


class _LoopbackUvicornServer:
    """Real loopback-only (`127.0.0.1`) uvicorn server hosting `api_app.app`."""

    def __init__(self) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        self.port = sock.getsockname()[1]
        sock.close()
        self.config = uvicorn.Config(
            api_app.app,
            host="127.0.0.1",
            port=self.port,
            log_level="error",
            access_log=False,
        )
        self.server = uvicorn.Server(self.config)
        self.server.install_signal_handlers = lambda: None
        self._thread = threading.Thread(
            target=self.server.run,
            name="ask-baseline-uvicorn",
            daemon=True,
        )

    def start(self, timeout: float = 15.0) -> None:
        self._thread.start()
        deadline = time.monotonic() + timeout
        while not self.server.started:
            if time.monotonic() > deadline or not self._thread.is_alive():
                raise RuntimeError("loopback uvicorn server did not start")
            time.sleep(0.05)

    def stop(self, timeout: float = 10.0) -> None:
        self.server.should_exit = True
        self._thread.join(timeout=timeout)

    def request(
        self,
        method: str,
        path: str,
        body: bytes | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, list[tuple[str, str]], bytes]:
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            req_headers = dict(headers) if headers else {}
            wire_path = _encode_wire_path(path)
            conn.request(method, wire_path, body=body, headers=req_headers)
            resp = conn.getresponse()
            raw = resp.read()
            resp_headers = list(resp.getheaders())
            return resp.status, resp_headers, raw
        finally:
            conn.close()


class _ChromeCdpSession:
    """Real headless Google Chrome session over stdlib `--remote-debugging-pipe`."""

    def __init__(self, chrome_bin: str) -> None:
        self.chrome_bin = chrome_bin
        self.tmpdir = tempfile.mkdtemp(prefix="ask-post3949-chrome-")
        self.proc: subprocess.Popen[bytes] | None = None
        self._p2c_w: int | None = None
        self._c2p_r: int | None = None
        self._buf = bytearray()
        self._seq = 0
        self._session_id: str | None = None
        self._events: list[dict[str, object]] = []

    def start(self) -> None:
        p2c_r, p2c_w = os.pipe()
        c2p_r, c2p_w = os.pipe()
        hi_p2c_r = fcntl.fcntl(p2c_r, fcntl.F_DUPFD, 10)
        hi_c2p_w = fcntl.fcntl(c2p_w, fcntl.F_DUPFD, 11)
        os.close(p2c_r)
        os.close(c2p_w)
        os.set_inheritable(hi_p2c_r, True)
        os.set_inheritable(hi_c2p_w, True)

        profile_dir = os.path.join(self.tmpdir, "profile")
        cmd = [
            "/bin/sh",
            "-c",
            f'exec "$@" 3<&{hi_p2c_r} 4>&{hi_c2p_w} {hi_p2c_r}<&- {hi_c2p_w}>&-',
            "chrome-cdp-pipe",
            self.chrome_bin,
            "--headless",
            "--disable-gpu",
            "--remote-debugging-pipe",
            "--no-first-run",
            "--use-mock-keychain",
            "--password-store=basic",
            "--disable-background-networking",
            "--disable-component-update",
            "--disable-sync",
            "--disable-background-timer-throttling",
            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
            f"--user-data-dir={profile_dir}",
            "about:blank",
        ]
        try:
            self.proc = subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                pass_fds=(hi_p2c_r, hi_c2p_w),
                start_new_session=True,
            )
        finally:
            os.close(hi_p2c_r)
            os.close(hi_c2p_w)

        self._p2c_w = p2c_w
        self._c2p_r = c2p_r

        targets = self._call("Target.getTargets")
        infos = targets.get("targetInfos", [])
        target_id = next(
            (info["targetId"] for info in infos if info.get("type") == "page"),
            None,
        )
        if target_id is None:
            created = self._call("Target.createTarget", {"url": "about:blank"})
            target_id = created["targetId"]
        attached = self._call(
            "Target.attachToTarget",
            {"targetId": target_id, "flatten": True},
        )
        self._session_id = attached["sessionId"]
        self._call("Page.enable", {}, session=True)
        self._call("Network.enable", {}, session=True)
        self._call("Runtime.enable", {}, session=True)
        self._call("Accessibility.enable", {}, session=True)

    def close(self) -> None:
        if self._p2c_w is not None:
            try:
                self._call("Browser.close", timeout=2.0)
            except Exception:
                pass
            try:
                os.close(self._p2c_w)
            except OSError:
                pass
            self._p2c_w = None
        if self._c2p_r is not None:
            try:
                os.close(self._c2p_r)
            except OSError:
                pass
            self._c2p_r = None
        if self.proc is not None:
            try:
                self.proc.wait(timeout=3.0)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(self.proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                self.proc.wait(timeout=5.0)
            if self.proc.stderr is not None:
                self.proc.stderr.close()
            self.proc = None
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _read_message(self, deadline: float) -> dict[str, object]:
        assert self._c2p_r is not None
        while True:
            idx = self._buf.find(b"\x00")
            if idx != -1:
                raw = bytes(self._buf[:idx])
                del self._buf[: idx + 1]
                return json.loads(raw.decode("utf-8"))
            rem = deadline - time.monotonic()
            if rem <= 0:
                raise TimeoutError("CDP pipe read timed out")
            ready, _, _ = select.select([self._c2p_r], [], [], rem)
            if not ready:
                raise TimeoutError("CDP pipe select timed out")
            chunk = os.read(self._c2p_r, 65536)
            if not chunk:
                raise EOFError("CDP pipe closed unexpectedly")
            self._buf.extend(chunk)

    def _call(
        self,
        method: str,
        params: dict[str, object] | None = None,
        *,
        session: bool = False,
        timeout: float = 20.0,
    ) -> dict[str, object]:
        assert self._p2c_w is not None
        self._seq += 1
        msg_id = self._seq
        payload: dict[str, object] = {"id": msg_id, "method": method}
        if params is not None:
            payload["params"] = params
        if session:
            assert self._session_id is not None
            payload["sessionId"] = self._session_id
        encoded = (json.dumps(payload) + "\x00").encode("utf-8")
        view = memoryview(encoded)
        written = 0
        while written < len(view):
            written += os.write(self._p2c_w, view[written:])
        deadline = time.monotonic() + timeout
        while True:
            msg = self._read_message(deadline)
            if msg.get("id") == msg_id:
                if "error" in msg:
                    raise RuntimeError(f"CDP error on {method}: {msg['error']}")
                return msg.get("result", {})
            self._events.append(msg)

    def _wait_for_load(self, timeout: float = 20.0) -> int | None:
        """Wait until `Page.loadEventFired` arrives; return document HTTP status."""
        doc_status: int | None = None
        deadline = time.monotonic() + timeout
        while True:
            while self._events:
                ev = self._events.pop(0)
                method = ev.get("method")
                params = ev.get("params") or {}
                if method == "Network.responseReceived" and params.get("type") == "Document":
                    resp = params.get("response") or {}
                    status = resp.get("status")
                    if isinstance(status, int):
                        doc_status = status
                elif method == "Page.loadEventFired":
                    return doc_status
            msg = self._read_message(deadline)
            self._events.append(msg)

    def get_page(self, url: str) -> dict[str, object]:
        self._events.clear()
        self._call("Page.navigate", {"url": url}, session=True)
        http_status = self._wait_for_load()
        return self._inspect_current_document(http_status)

    def post_form(
        self,
        origin_url: str,
        action_path: str,
        words: str,
        *,
        hold_overlong_lock: bool = False,
    ) -> dict[str, object]:
        """Submit a real same-origin HTML POST form in Chrome over loopback TCP."""
        self._events.clear()
        self._call("Page.navigate", {"url": origin_url}, session=True)
        self._wait_for_load()
        self._events.clear()

        js = (
            "(function(actionPath, payload) {"
            "  const form = document.createElement('form');"
            "  form.method = 'POST';"
            "  form.action = actionPath;"
            "  form.enctype = 'application/x-www-form-urlencoded';"
            "  form.noValidate = true;"
            "  const input = document.createElement('input');"
            "  input.type = 'hidden';"
            "  input.name = 'words';"
            "  input.value = payload;"
            "  form.appendChild(input);"
            "  document.body.appendChild(form);"
            "  form.submit();"
            "  return true;"
            f"}})({json.dumps(action_path)}, {json.dumps(words)})"
        )
        if hold_overlong_lock:
            acquired = ask_door._reading_overlong.acquire(blocking=False)
            if not acquired:
                raise RuntimeError("_reading_overlong unexpectedly already held")
            try:
                self._call(
                    "Runtime.evaluate",
                    {"expression": js, "returnByValue": True},
                    session=True,
                )
                http_status = self._wait_for_load()
            finally:
                ask_door._reading_overlong.release()
        else:
            self._call(
                "Runtime.evaluate",
                {"expression": js, "returnByValue": True},
                session=True,
            )
            http_status = self._wait_for_load()
        return self._inspect_current_document(http_status)

    def _inspect_current_document(self, http_status: int | None) -> dict[str, object]:
        dom_expr = """
        (function() {
            const ta = document.querySelector('textarea');
            return {
                dom_form_count: document.querySelectorAll('form').length,
                dom_textarea_count: document.querySelectorAll('textarea').length,
                dom_h1_count: document.querySelectorAll('h1').length,
                dom_link_count: document.querySelectorAll('a').length,
                textarea_aria_describedby_attr: ta ? ta.hasAttribute('aria-describedby') : false,
                textarea_dom_value_len: ta ? ta.value.length : null,
                textarea_maxlength: ta ? ta.maxLength : null,
                textarea_required: ta ? Boolean(ta.required) : null
            };
        })()
        """
        dom_res = self._call(
            "Runtime.evaluate",
            {"expression": dom_expr, "returnByValue": True},
            session=True,
        )
        dom_info = dom_res.get("result", {}).get("value", {})

        ax_res = self._call("Accessibility.getFullAXTree", {}, session=True)
        nodes = ax_res.get("nodes", [])

        heading_count = 0
        landmark_count = 0
        form_ax_count = 0
        link_ax_count = 0
        textboxes: list[dict[str, object]] = []

        for node in nodes:
            if node.get("ignored"):
                continue
            role = (node.get("role") or {}).get("value", "")
            if role == "heading":
                heading_count += 1
            if role in _LANDMARK_ROLES:
                landmark_count += 1
            if role == "form":
                form_ax_count += 1
            if role == "link":
                link_ax_count += 1
            if role in ("textbox", "textarea"):
                name_val = (node.get("name") or {}).get("value")
                desc_val = (node.get("description") or {}).get("value")
                val_obj = (node.get("value") or {}).get("value")
                props = node.get("properties") or []
                has_describedby_prop = any(
                    p.get("name") == "describedby"
                    and bool(((p.get("value") or {}).get("relatedNodes")))
                    for p in props
                )
                textboxes.append({
                    "role": role,
                    "ax_name_present": bool(name_val),
                    "ax_name_len": len(name_val) if isinstance(name_val, str) else 0,
                    "ax_description_present": bool(desc_val),
                    "ax_description_len": len(desc_val) if isinstance(desc_val, str) else 0,
                    "ax_describedby_rel_present": has_describedby_prop,
                    "ax_value_len": len(val_obj) if isinstance(val_obj, str) else None,
                })

        tb = textboxes[0] if textboxes else None
        return {
            "chrome_http_status": http_status,
            "dom_form_count": dom_info.get("dom_form_count", 0),
            "dom_textarea_count": dom_info.get("dom_textarea_count", 0),
            "dom_h1_count": dom_info.get("dom_h1_count", 0),
            "dom_link_count": dom_info.get("dom_link_count", 0),
            "textarea_aria_describedby_attr": dom_info.get("textarea_aria_describedby_attr", False),
            "textarea_dom_value_len": dom_info.get("textarea_dom_value_len"),
            "ax_node_count": len(nodes),
            "ax_heading_count": heading_count,
            "ax_landmark_count": landmark_count,
            "ax_form_role_count": form_ax_count,
            "ax_link_role_count": link_ax_count,
            "ax_textbox_count": len(textboxes),
            "ax_control_role": tb["role"] if tb else "none",
            "ax_name_present": tb["ax_name_present"] if tb else False,
            "ax_name_len": tb["ax_name_len"] if tb else 0,
            "ax_description_present": tb["ax_description_present"] if tb else False,
            "ax_description_len": tb["ax_description_len"] if tb else 0,
            "ax_describedby_rel_present": tb["ax_describedby_rel_present"] if tb else False,
            "ax_value_len": tb["ax_value_len"] if tb else None,
        }


class AskPost3949BaselineLiveTest(unittest.TestCase):
    """Live PG18 + loopback uvicorn + real headless Chrome 159 baseline on d1d41581."""

    maxDiff = None
    _metrics: dict[str, object] = {}

    @classmethod
    def setUpClass(cls) -> None:
        cls._prior_env = {
            key: os.environ.get(key)
            for key in ("SPINE_DATABASE_URL", "SPINE_TENANT_ID", "SPINE_SESSION_SECRET")
        }
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = SESSION_SECRET

        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.conn.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, synthetic) "
            "VALUES (%s, 'ask-post3949-two', 'Ask Post3949 Two College', true) "
            "ON CONFLICT DO NOTHING",
            (T2,),
        )
        cls.register = ff._register()
        cls.server = _LoopbackUvicornServer()
        cls.server.start()
        chrome_bin, chrome_version = _find_chrome()
        cls.chrome_version = chrome_version
        cls.chrome = _ChromeCdpSession(chrome_bin)
        cls.chrome.start()
        cls._metrics = {
            "chrome_version": chrome_version,
            "deflection_says_count": len(receipt_door.DEFLECTION_SAYS),
            "deflection_sentence_0_drafted_bytes": len(
                receipt_door._drafted(receipt_door.DEFLECTION_SAYS[0]).encode("utf-8")
            ),
            "keepable_max_escaped_bytes": receipt_door._KEEPABLE_MAX_ESCAPED_BYTES,
            "words_max": record_requests.WORDS_MAX,
            "report_max_chars": ask_door._report_max_chars(api_app),
        }

    @classmethod
    def tearDownClass(cls) -> None:
        metrics_out = os.environ.get("ASK_BASELINE_METRICS_OUT")
        if metrics_out and cls._metrics:
            pathlib.Path(metrics_out).write_text(
                json.dumps(cls._metrics, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        if getattr(cls, "chrome", None) is not None:
            cls.chrome.close()
        if getattr(cls, "server", None) is not None:
            cls.server.stop()
        if getattr(cls, "conn", None) is not None:
            cls.conn.close()
        db_util.stop_db()
        for key, prev in cls._prior_env.items():
            if prev is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = prev

    def setUp(self) -> None:
        os.environ["SPINE_TENANT_ID"] = T1
        self._set_fictional(True)
        self.assertTrue(tripwire_hit(ff.HIT), "fixture crisis phrase must trip wire")

    def _set_fictional(self, fictional: bool) -> None:
        self.conn.execute(
            "UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s",
            (fictional, T1),
        )
        if not fictional:
            self.addCleanup(self._set_fictional, True)

    def _url(self, path: str) -> str:
        return f"http://127.0.0.1:{self.server.port}{path}"

    def _send_form(
        self,
        path: str,
        words: str,
        *,
        hold_overlong_lock: bool = False,
    ) -> tuple[int, list[tuple[str, str]], bytes]:
        body = f"words={quote(words, safe='')}".encode("ascii")
        headers = {"content-type": "application/x-www-form-urlencoded"}
        if hold_overlong_lock:
            acquired = ask_door._reading_overlong.acquire(blocking=False)
            self.assertTrue(acquired, "_reading_overlong unexpectedly held")
            try:
                return self.server.request("POST", path, body=body, headers=headers)
            finally:
                ask_door._reading_overlong.release()
        return self.server.request("POST", path, body=body, headers=headers)

    def _count_table(self, table: str) -> int:
        row = self.conn.execute(
            f"SELECT count(*) FROM {table} WHERE tenant_id = %s",
            (T1,),
        ).fetchone()
        assert row is not None
        return int(row[0])

    # ── A & E: Complete 72-response matrix + non-fictional + outage + #3886 map ──

    def test_a_complete_72_response_matrix_live_pg18_and_3886_map_parity(self) -> None:
        rows_72 = ff._rows(hit=False)
        rows_90 = ff._rows(hit=True)
        self.assertEqual(len(rows_72), 72)
        self.assertEqual(len(rows_90), 90)

        # 1. Fictional campus (synthetic=true): all 72 rows over live loopback HTTP.
        class_counts: Counter[str] = Counter()
        class_stats: dict[str, dict[str, object]] = {}
        applicable_rows = 0
        non_applicable_rows = 0

        for key, method, path, body in rows_72:
            headers = (
                {}
                if body is None
                else {"content-type": "application/x-www-form-urlencoded"}
            )
            status, resp_headers, raw = self.server.request(
                method, path, body=body, headers=headers
            )
            expected_class = ff.FICTIONAL[key]
            digest = _digest_http(status, resp_headers, raw)
            self.assertEqual(
                digest,
                ff.MAIN[expected_class],
                f"digest drift on fictional matrix row {key}",
            )
            metrics = _inspect_server_body(raw, self.register)
            class_counts[expected_class] += 1

            is_applicable = expected_class in (ff.FORM, ff.EMPTY, ff.LONG)
            if is_applicable:
                applicable_rows += 1
                self.assertEqual(metrics["form_count"], 1, key)
                self.assertEqual(metrics["textarea_count"], 1, key)
                self.assertEqual(metrics["n6_paragraph_count"], 1, key)
                self.assertTrue(metrics["n6_in_drafts"], key)
                self.assertFalse(metrics["aria_describedby_attr"], key)
            else:
                non_applicable_rows += 1
                self.assertEqual(metrics["form_count"], 0, key)
                self.assertEqual(metrics["textarea_count"], 0, key)
                self.assertEqual(metrics["n6_paragraph_count"], 0, key)
                self.assertFalse(metrics["n6_in_drafts"], key)
                self.assertEqual(metrics["n6_fragment_hits"], 0, key)

            summary = {
                "http_status": status,
                "byte_len": metrics["byte_len"],
                "form_count": metrics["form_count"],
                "textarea_count": metrics["textarea_count"],
                "n6_paragraph_count": metrics["n6_paragraph_count"],
                "n6_in_drafts": metrics["n6_in_drafts"],
                "aria_describedby_attr": metrics["aria_describedby_attr"],
                "h1_count": metrics["h1_count"],
                "not_seated_count": metrics["not_seated_count"],
                "draft_match_count": metrics["draft_match_count"],
                "digest_matches_main_pin": True,
            }
            if expected_class in class_stats:
                self.assertEqual(class_stats[expected_class], summary, key)
            else:
                class_stats[expected_class] = summary

        # Exact class counts summing to 72 and matching PR #3886's 22/50 offline map split.
        expected_counts = {
            ff.FORM: 16,
            ff.EMPTY: 3,
            ff.LONG: 3,
            ff.REFUSED: 32,
            ff.PRESS: 6,
            ff.UNSUPPORTED_MEDIA: 6,
            ff.BAD_ENCODING: 6,
        }
        self.assertEqual(dict(class_counts), expected_counts)
        self.assertEqual(sum(class_counts.values()), 72)
        self.assertEqual(applicable_rows, 22)
        self.assertEqual(non_applicable_rows, 50)

        # Representative Chrome 159 AXTree checks for REFUSED (404) & PRESS (422).
        chrome_refused = self.chrome.get_page(self._url("/ask/short"))
        self.assertEqual(chrome_refused["chrome_http_status"], 404)
        self.assertEqual(chrome_refused["dom_form_count"], 0)
        self.assertEqual(chrome_refused["dom_textarea_count"], 0)
        self.assertEqual(chrome_refused["ax_textbox_count"], 0)
        self.assertEqual(chrome_refused["ax_heading_count"], 1)

        # 2. Non-fictional campus (synthetic=false): all 72 + 18 = 90 rows.
        self._set_fictional(False)
        ref_status, ref_headers, ref_body = self.server.request("GET", "/ask")
        ref_digest = _digest_http(ref_status, ref_headers, ref_body)
        self.assertEqual(ref_status, 404)
        self.assertEqual(ref_digest, ff.NOT_FICTIONAL_GET_ASK)
        ref_metrics = _inspect_server_body(ref_body, self.register)
        self.assertEqual(ref_metrics["draft_match_count"], 0)
        self.assertEqual(ref_metrics["not_seated_count"], 0)
        self.assertEqual(ref_metrics["n6_fragment_hits"], 0)
        self.assertEqual(ref_metrics["form_count"], 0)
        self.assertEqual(ref_metrics["textarea_count"], 0)

        non_fictional_identical = 0
        for key, method, path, body in rows_90:
            headers = (
                {}
                if body is None
                else {"content-type": "application/x-www-form-urlencoded"}
            )
            status, resp_headers, raw = self.server.request(
                method, path, body=body, headers=headers
            )
            self.assertEqual(status, 404, key)
            self.assertEqual(raw, ref_body, key)
            self.assertEqual(_digest_http(status, resp_headers, raw), ref_digest, key)
            m = _inspect_server_body(raw, self.register)
            self.assertEqual(m["draft_match_count"], 0, key)
            self.assertEqual(m["not_seated_count"], 0, key)
            self.assertEqual(m["n6_fragment_hits"], 0, key)
            non_fictional_identical += 1
        self.assertEqual(non_fictional_identical, 90)

        # Non-fictional Chrome 159 AXTree check on GET /ask (404).
        chrome_non_fictional = self.chrome.get_page(self._url("/ask"))
        self.assertEqual(chrome_non_fictional["chrome_http_status"], 404)
        self.assertEqual(chrome_non_fictional["dom_form_count"], 0)
        self.assertEqual(chrome_non_fictional["dom_textarea_count"], 0)
        self.assertEqual(chrome_non_fictional["ax_textbox_count"], 0)
        self.assertEqual(chrome_non_fictional["ax_heading_count"], 0)

        # Second fictional campus T2 stayed untouched.
        row_t2 = self.conn.execute(
            "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s",
            (T2,),
        ).fetchone()
        self.assertEqual(row_t2, (True,))

        # 3. DB outage before fictional() succeeds: all 90 rows on both synthetic=false & synthetic=true.
        outage_results: dict[str, dict[str, object]] = {}
        for campus_label, is_fictional in (("synthetic_false", False), ("synthetic_true", True)):
            self._set_fictional(is_fictional)
            with mock.patch.object(
                ask_door, "_conn", side_effect=psycopg.OperationalError("down")
            ):
                o_status, o_headers, o_body = self.server.request("GET", "/ask")
                o_digest = _digest_http(o_status, o_headers, o_body)
                self.assertEqual(o_status, 503)
                self.assertEqual(o_digest, ff.MAIN[ff.DOWN])
                o_metrics = _inspect_server_body(o_body, self.register)
                self.assertEqual(o_metrics["draft_match_count"], 0)
                self.assertEqual(o_metrics["not_seated_count"], 0)
                self.assertEqual(o_metrics["draft_mark_count"], 0)
                self.assertEqual(o_metrics["n6_fragment_hits"], 0)
                self.assertEqual(o_metrics["form_count"], 0)
                self.assertEqual(o_metrics["textarea_count"], 0)
                self.assertEqual(o_metrics["h1_count"], 1)

                matched_90 = 0
                for key, method, path, body in rows_90:
                    headers = (
                        {}
                        if body is None
                        else {"content-type": "application/x-www-form-urlencoded"}
                    )
                    st, hdrs, raw = self.server.request(
                        method, path, body=body, headers=headers
                    )
                    self.assertEqual(st, 503, f"{campus_label}: {key}")
                    self.assertEqual(raw, o_body, f"{campus_label}: {key}")
                    self.assertEqual(_digest_http(st, hdrs, raw), o_digest, key)
                    matched_90 += 1
                self.assertEqual(matched_90, 90)

                chrome_outage = self.chrome.get_page(self._url("/ask"))
                self.assertEqual(chrome_outage["chrome_http_status"], 503)
                self.assertEqual(chrome_outage["dom_form_count"], 0)
                self.assertEqual(chrome_outage["dom_textarea_count"], 0)
                self.assertEqual(chrome_outage["ax_textbox_count"], 0)
                self.assertEqual(chrome_outage["ax_heading_count"], 1)

                outage_results[campus_label] = {
                    "rows_checked": matched_90,
                    "http_status": o_status,
                    "byte_len": o_metrics["byte_len"],
                    "draft_match_count": o_metrics["draft_match_count"],
                    "not_seated_count": o_metrics["not_seated_count"],
                    "n6_fragment_hits": o_metrics["n6_fragment_hits"],
                    "chrome": chrome_outage,
                }

        self._set_fictional(True)
        self._metrics["section_a_matrix"] = {
            "total_fictional_rows": len(rows_72),
            "applicable_rows": applicable_rows,
            "non_applicable_rows": non_applicable_rows,
            "class_counts": dict(class_counts),
            "class_stats": class_stats,
            "chrome_refused_404": chrome_refused,
            "non_fictional": {
                "rows_checked": non_fictional_identical,
                "http_status": ref_status,
                "byte_len": ref_metrics["byte_len"],
                "draft_match_count": ref_metrics["draft_match_count"],
                "not_seated_count": ref_metrics["not_seated_count"],
                "n6_fragment_hits": ref_metrics["n6_fragment_hits"],
                "chrome": chrome_non_fictional,
            },
            "outage": outage_results,
            "shift_vs_3886_72_row_map": 0,
        }

    # ── B: Editable refusals & _keepable(words) restoration on PG18 + Chrome 159 ──

    def test_b_editable_refusals_keepable_restoration_and_chrome_axtree(self) -> None:
        rr_before = self._count_table("spine.record_requests")
        results: dict[str, dict[str, object]] = {}

        # B1. Ordinary form: GET /ask (200)
        st, _hdrs, raw = self.server.request("GET", "/ask")
        self.assertEqual(st, 200)
        srv = _inspect_server_body(raw, self.register)
        self.assertEqual(srv["form_count"], 1)
        self.assertEqual(srv["textarea_count"], 1)
        self.assertEqual(srv["textarea_restored_len"], 0)
        self.assertEqual(srv["n6_paragraph_count"], 1)
        self.assertFalse(srv["aria_describedby_attr"])
        self.assertEqual(srv["guidance_sentence_count"], 0)

        chr_form = self.chrome.get_page(self._url("/ask"))
        self.assertEqual(chr_form["chrome_http_status"], 200)
        self.assertEqual(chr_form["dom_form_count"], 1)
        self.assertEqual(chr_form["dom_textarea_count"], 1)
        self.assertEqual(chr_form["textarea_dom_value_len"], 0)
        self.assertFalse(chr_form["textarea_aria_describedby_attr"])
        self.assertEqual(chr_form["ax_textbox_count"], 1)
        self.assertEqual(chr_form["ax_control_role"], "textbox")
        self.assertTrue(chr_form["ax_name_present"])
        self.assertFalse(chr_form["ax_description_present"])
        self.assertFalse(chr_form["ax_describedby_rel_present"])
        self.assertEqual(chr_form["ax_heading_count"], 1)
        results["ordinary_form_get_ask"] = {
            "submitted_len": 0,
            "http_status": st,
            "server": srv,
            "chrome": chr_form,
        }

        # Build fictional payloads without echoing any prose to outputs.
        cap = receipt_door._KEEPABLE_MAX_ESCAPED_BYTES
        hit_phrase = ff.HIT
        calm_fill = "c"
        mid_pad = calm_fill * 2_400
        tail_pad = calm_fill * (5_000 - len(mid_pad) - len(hit_phrase) - 2)
        overlong_crisis_middle = f"{mid_pad} {hit_phrase} {tail_pad}"
        self.assertEqual(len(overlong_crisis_middle), 5_000)

        end_pad = calm_fill * (2_500 - len(hit_phrase) - 1)
        overlong_crisis_end = f"{end_pad} {hit_phrase}"
        self.assertEqual(len(overlong_crisis_end), 2_500)

        overcap_mid_a = calm_fill * 12_000
        overcap_mid_b = calm_fill * (26_000 - len(overcap_mid_a) - len(hit_phrase) - 2)
        overlong_crisis_overcap = f"{overcap_mid_a} {hit_phrase} {overcap_mid_b}"
        self.assertEqual(len(overlong_crisis_overcap), 26_000)

        # B2 & B3: Editable refusals (without guidance and with guidance)
        cases = (
            ("refusal_no_guidance_empty", "", 0, "why_empty_present", 0, False),
            ("refusal_no_guidance_whitespace", "   ", 3, "why_empty_present", 0, False),
            (
                "refusal_no_guidance_non_storable_nul",
                ("a" * 16) + "\x00" + ("b" * 8),
                24,
                "why_unkeepable_present",
                0,
                False,
            ),
            (
                "refusal_no_guidance_non_storable_nul_only",
                "\x00",
                0,
                "why_unkeepable_present",
                0,
                False,
            ),
            (
                "refusal_no_guidance_overlong_2001",
                calm_fill * 2_001,
                2_001,
                "why_too_long_present",
                0,
                False,
            ),
            (
                "refusal_no_guidance_overlong_26000_capped",
                calm_fill * 26_000,
                cap,
                "why_too_long_present",
                0,
                False,
            ),
            (
                "refusal_no_guidance_quote_amp_5000_capped",
                '"' * 5_000,
                cap // 6,
                "why_too_long_present",
                0,
                False,
            ),
            (
                "refusal_with_guidance_overlong_crisis_middle_5000",
                overlong_crisis_middle,
                5_000,
                "why_too_long_present",
                len(receipt_door.DEFLECTION_SAYS),
                False,
            ),
            (
                "refusal_with_guidance_overlong_crisis_end_2500",
                overlong_crisis_end,
                2_500,
                "why_too_long_present",
                len(receipt_door.DEFLECTION_SAYS),
                False,
            ),
            (
                "refusal_with_guidance_overlong_crisis_26000_capped",
                overlong_crisis_overcap,
                cap,
                "why_too_long_present",
                len(receipt_door.DEFLECTION_SAYS),
                False,
            ),
            # B4: Unassessed #3949 concurrent over-long editable refusals (lock held)
            (
                "refusal_unassessed_3949_concurrent_5000",
                overlong_crisis_middle,
                5_000,
                "why_too_long_present",
                len(receipt_door.DEFLECTION_SAYS) - 1,
                True,
            ),
            (
                "refusal_unassessed_3949_concurrent_calm_2001",
                calm_fill * 2_001,
                2_001,
                "why_too_long_present",
                len(receipt_door.DEFLECTION_SAYS) - 1,
                True,
            ),
            (
                "refusal_unassessed_3949_concurrent_26000_capped",
                overlong_crisis_overcap,
                cap,
                "why_too_long_present",
                len(receipt_door.DEFLECTION_SAYS) - 1,
                True,
            ),
        )

        raw_bodies: dict[str, bytes] = {}
        for label, payload, expected_kept, why_flag, expected_guidance, hold_lock in cases:
            with self.subTest(case=label):
                st, _hdrs, raw = self._send_form(
                    "/ask", payload, hold_overlong_lock=hold_lock
                )
                raw_bodies[label] = raw
                self.assertEqual(st, 422, label)
                srv = _inspect_server_body(raw, self.register)
                self.assertEqual(srv["form_count"], 1, label)
                self.assertEqual(srv["textarea_count"], 1, label)
                self.assertEqual(srv["n6_paragraph_count"], 1, label)
                self.assertTrue(srv["n6_in_drafts"], label)
                self.assertFalse(srv["aria_describedby_attr"], label)
                self.assertEqual(srv["textarea_restored_len"], expected_kept, label)
                self.assertTrue(srv[why_flag], label)
                self.assertEqual(srv["guidance_sentence_count"], expected_guidance, label)
                if expected_guidance == 0:
                    self.assertFalse(srv["deflection_heading_present"], label)
                    self.assertFalse(srv["guidance_first_sentence_present"], label)
                    self.assertFalse(srv["guidance_second_sentence_present"], label)
                elif expected_guidance == len(receipt_door.DEFLECTION_SAYS):
                    self.assertTrue(srv["deflection_heading_present"], label)
                    self.assertTrue(srv["guidance_first_sentence_present"], label)
                    self.assertTrue(srv["guidance_second_sentence_present"], label)
                else:
                    self.assertTrue(srv["deflection_heading_present"], label)
                    self.assertFalse(srv["guidance_first_sentence_present"], label)
                    self.assertTrue(srv["guidance_second_sentence_present"], label)

                # Drive the exact same live POST over loopback TCP in real Chrome 159.
                chr_info = self.chrome.post_form(
                    self._url("/ask"),
                    "/ask",
                    payload,
                    hold_overlong_lock=hold_lock,
                )
                self.assertEqual(chr_info["chrome_http_status"], 422, label)
                self.assertEqual(chr_info["dom_form_count"], 1, label)
                self.assertEqual(chr_info["dom_textarea_count"], 1, label)
                self.assertEqual(chr_info["textarea_dom_value_len"], expected_kept, label)
                self.assertFalse(chr_info["textarea_aria_describedby_attr"], label)
                self.assertEqual(chr_info["ax_textbox_count"], 1, label)
                self.assertEqual(chr_info["ax_control_role"], "textbox", label)
                self.assertTrue(chr_info["ax_name_present"], label)
                self.assertFalse(chr_info["ax_description_present"], label)
                self.assertFalse(chr_info["ax_describedby_rel_present"], label)
                self.assertEqual(chr_info["ax_heading_count"], 1, label)

                results[label] = {
                    "submitted_len": len(payload),
                    "expected_restored_len": expected_kept,
                    "hold_overlong_lock": hold_lock,
                    "http_status": st,
                    "server": srv,
                    "chrome": chr_info,
                }

        # Exact #3949 byte-length delta between read-and-matched vs. concurrent unassessed.
        first_sentence_bytes = len(
            receipt_door._drafted(receipt_door.DEFLECTION_SAYS[0]).encode("utf-8")
        )
        delta_5000 = (
            len(raw_bodies["refusal_with_guidance_overlong_crisis_middle_5000"])
            - len(raw_bodies["refusal_unassessed_3949_concurrent_5000"])
        )
        delta_26000 = (
            len(raw_bodies["refusal_with_guidance_overlong_crisis_26000_capped"])
            - len(raw_bodies["refusal_unassessed_3949_concurrent_26000_capped"])
        )
        self.assertEqual(delta_5000, first_sentence_bytes)
        self.assertEqual(delta_26000, first_sentence_bytes)

        # Verify zero DB writes occurred across all editable 422 refusals.
        self.assertEqual(self._count_table("spine.record_requests"), rr_before)

        # Non-fictional campus check on concurrent over-long POST /ask -> 404 not_here, 0 drafts.
        self._set_fictional(False)
        nf_st, _nf_hdrs, nf_raw = self._send_form(
            "/ask", overlong_crisis_middle, hold_overlong_lock=True
        )
        self.assertEqual(nf_st, 404)
        nf_srv = _inspect_server_body(nf_raw, self.register)
        self.assertEqual(nf_srv["draft_match_count"], 0)
        self.assertEqual(nf_srv["not_seated_count"], 0)
        self.assertEqual(nf_srv["n6_fragment_hits"], 0)
        self.assertEqual(nf_srv["guidance_sentence_count"], 0)
        self.assertEqual(nf_srv["form_count"], 0)
        self.assertEqual(nf_srv["textarea_count"], 0)
        self._set_fictional(True)

        self._metrics["section_b_editable_refusals"] = {
            "cases": results,
            "byte_delta_matched_minus_unassessed_5000": delta_5000,
            "byte_delta_matched_minus_unassessed_26000": delta_26000,
            "non_fictional_concurrent_overlong_ask": {
                "http_status": nf_st,
                "server": nf_srv,
            },
        }

    # ── C: Refused reports WITHOUT a question field (POST /ask/report 422) ──

    def test_c_refused_reports_without_question_field_and_chrome_axtree(self) -> None:
        reports_before = self._count_table("spine.reports")
        overflow_before = self._count_table("spine.intake_overflow")
        results: dict[str, dict[str, object]] = {}

        hit_phrase = ff.HIT
        calm_fill = "c"
        # Place crisis words squarely in the middle of 45,000 chars (past 20,000 head
        # window and before 25,000 tail window) to exercise #3949 whole-message read.
        rep_mid_a = calm_fill * 22_500
        rep_mid_b = calm_fill * (45_000 - len(rep_mid_a) - len(hit_phrase) - 2)
        overlong_report_crisis_middle = f"{rep_mid_a} {hit_phrase} {rep_mid_b}"
        self.assertEqual(len(overlong_report_crisis_middle), 45_000)

        nul_crisis_report = (calm_fill * 2_100) + "\x00 " + hit_phrase

        cases = (
            ("report_refused_no_guidance_empty", "", 0, False),
            ("report_refused_no_guidance_whitespace", "   ", 0, False),
            ("report_refused_no_guidance_nul", ("a" * 20) + "\x00" + ("b" * 5), 0, False),
            ("report_refused_no_guidance_overlong_calm_20500", calm_fill * 20_500, 0, False),
            (
                "report_refused_with_guidance_nul_crisis",
                nul_crisis_report,
                len(receipt_door.DEFLECTION_SAYS),
                False,
            ),
            (
                "report_refused_with_guidance_overlong_crisis_middle_45000",
                overlong_report_crisis_middle,
                len(receipt_door.DEFLECTION_SAYS),
                False,
            ),
            (
                "report_refused_unassessed_3949_concurrent_45000",
                overlong_report_crisis_middle,
                len(receipt_door.DEFLECTION_SAYS) - 1,
                True,
            ),
            (
                "report_refused_unassessed_3949_concurrent_calm_20500",
                calm_fill * 20_500,
                len(receipt_door.DEFLECTION_SAYS) - 1,
                True,
            ),
        )

        raw_bodies: dict[str, bytes] = {}
        for label, payload, expected_guidance, hold_lock in cases:
            with self.subTest(case=label):
                st, _hdrs, raw = self._send_form(
                    "/ask/report", payload, hold_overlong_lock=hold_lock
                )
                raw_bodies[label] = raw
                self.assertEqual(st, 422, label)
                srv = _inspect_server_body(raw, self.register)
                self.assertEqual(srv["form_count"], 0, label)
                self.assertEqual(srv["textarea_count"], 0, label)
                self.assertEqual(srv["n6_paragraph_count"], 0, label)
                self.assertFalse(srv["n6_in_drafts"], label)
                self.assertEqual(srv["n6_fragment_hits"], 0, label)
                self.assertFalse(srv["aria_describedby_attr"], label)
                self.assertTrue(srv["report_refused_present"], label)
                self.assertEqual(srv["ask_link_count"], 1, label)
                self.assertEqual(srv["h1_count"], 1, label)
                self.assertEqual(srv["guidance_sentence_count"], expected_guidance, label)
                if expected_guidance == 0:
                    self.assertFalse(srv["deflection_heading_present"], label)
                    self.assertFalse(srv["guidance_first_sentence_present"], label)
                    self.assertFalse(srv["guidance_second_sentence_present"], label)
                elif expected_guidance == len(receipt_door.DEFLECTION_SAYS):
                    self.assertTrue(srv["deflection_heading_present"], label)
                    self.assertTrue(srv["guidance_first_sentence_present"], label)
                    self.assertTrue(srv["guidance_second_sentence_present"], label)
                else:
                    self.assertTrue(srv["deflection_heading_present"], label)
                    self.assertFalse(srv["guidance_first_sentence_present"], label)
                    self.assertTrue(srv["guidance_second_sentence_present"], label)

                # Live Chrome 159 verification via real same-origin HTTP POST.
                chr_info = self.chrome.post_form(
                    self._url("/ask"),
                    "/ask/report",
                    payload,
                    hold_overlong_lock=hold_lock,
                )
                self.assertEqual(chr_info["chrome_http_status"], 422, label)
                self.assertEqual(chr_info["dom_form_count"], 0, label)
                self.assertEqual(chr_info["dom_textarea_count"], 0, label)
                self.assertEqual(chr_info["ax_textbox_count"], 0, label)
                self.assertEqual(chr_info["ax_control_role"], "none", label)
                self.assertFalse(chr_info["ax_description_present"], label)
                self.assertEqual(chr_info["ax_heading_count"], 1, label)
                self.assertEqual(chr_info["dom_link_count"], 1, label)

                results[label] = {
                    "submitted_len": len(payload),
                    "hold_overlong_lock": hold_lock,
                    "http_status": st,
                    "server": srv,
                    "chrome": chr_info,
                }

        # Exact #3949 byte-length delta on refused report path.
        first_sentence_bytes = len(
            receipt_door._drafted(receipt_door.DEFLECTION_SAYS[0]).encode("utf-8")
        )
        delta_report_45000 = (
            len(raw_bodies["report_refused_with_guidance_overlong_crisis_middle_45000"])
            - len(raw_bodies["report_refused_unassessed_3949_concurrent_45000"])
        )
        self.assertEqual(delta_report_45000, first_sentence_bytes)

        # Non-fictional campus check across refused report paths (including crisis & lock held).
        self._set_fictional(False)
        ref_st, _ref_hdrs, ref_body = self.server.request("GET", "/ask")
        self.assertEqual(ref_st, 404)
        nf_cases = (
            ("non_fictional_report_empty", "", False),
            ("non_fictional_report_overlong_crisis_middle", overlong_report_crisis_middle, False),
            ("non_fictional_report_concurrent_overlong", overlong_report_crisis_middle, True),
        )
        nf_checked = 0
        for nf_label, nf_payload, nf_lock in nf_cases:
            with self.subTest(case=nf_label):
                st, _hdrs, raw = self._send_form(
                    "/ask/report", nf_payload, hold_overlong_lock=nf_lock
                )
                self.assertEqual(st, 404, nf_label)
                self.assertEqual(raw, ref_body, nf_label)
                m = _inspect_server_body(raw, self.register)
                self.assertEqual(m["draft_match_count"], 0, nf_label)
                self.assertEqual(m["not_seated_count"], 0, nf_label)
                self.assertEqual(m["n6_fragment_hits"], 0, nf_label)
                self.assertEqual(m["guidance_sentence_count"], 0, nf_label)
                self.assertEqual(m["form_count"], 0, nf_label)
                self.assertEqual(m["textarea_count"], 0, nf_label)
                nf_checked += 1

        chrome_nf_report = self.chrome.post_form(
            self._url("/ask"),
            "/ask/report",
            overlong_report_crisis_middle,
            hold_overlong_lock=True,
        )
        self.assertEqual(chrome_nf_report["chrome_http_status"], 404)
        self.assertEqual(chrome_nf_report["dom_form_count"], 0)
        self.assertEqual(chrome_nf_report["dom_textarea_count"], 0)
        self.assertEqual(chrome_nf_report["ax_textbox_count"], 0)
        self.assertEqual(chrome_nf_report["ax_heading_count"], 0)
        self._set_fictional(True)

        # Confirm zero reports or overflow rows written.
        self.assertEqual(self._count_table("spine.reports"), reports_before)
        self.assertEqual(self._count_table("spine.intake_overflow"), overflow_before)

        self._metrics["section_c_refused_reports"] = {
            "cases": results,
            "byte_delta_matched_minus_unassessed_45000": delta_report_45000,
            "non_fictional_report_paths_checked": nf_checked,
            "non_fictional_chrome_concurrent_report": chrome_nf_report,
        }


if __name__ == "__main__":
    unittest.main()
