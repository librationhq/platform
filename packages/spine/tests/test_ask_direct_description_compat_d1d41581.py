"""Private UX compatibility comparison for Ask direct `aria-description` on d1d41581.

Standalone stdlib unittest suite comparing unchanged `main` commit
`d1d4158114294902eb4279252de1d6c11bdda5d2` side-by-side against an in-memory
local response-copy transform adding the exact +59-byte direct
`aria-description` attribute exclusively on editable Ask `<textarea id=words>`
responses (recomputing `Content-Length` on the copy only; zero edits to any
tracked product file, protected file, saved fixture, or expected value).

Live local stack (wholly fictional, loopback-only, zero external calls):
  - Isolated Docker PostgreSQL 18 on `SPINE_TEST_WORKER=3615`.
  - Loopback-only (`127.0.0.1`) FastAPI/uvicorn serving unchanged
    `packages.spine.api.app.app` against live PG18.
  - Loopback-only (`127.0.0.1`) in-memory response-copy HTTP proxy wrapping
    responses returned by the unchanged live server.
  - Real headless Google Chrome `159.0.8154.113` via `--remote-debugging-pipe`
    with `--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1`.

Tests all five coexistence outcomes side-by-side:
  1. Exact caution reaches the field (DOM prediction vs. actual Chrome 159
     `Accessibility.getFullAXTree`, dual-presence observation, live browser
     submission/correction round-trip, speech still owed).
  2. Visible `N-6` paragraph stays intact (`22/72` applicable rows + `#3949`
     assessed & unassessed editable refusals; both read-only imported
     `_drafts_in` and `_assert_no_ask_drafts` detect contiguous `N-6`).
  3. Absence elsewhere is provable, plus adversarial proof that whole-paragraph
     detectors alone miss a standalone `aria-description` caution fragment and
     companion standalone fragment check catches it while proving `0` leaks on
     all out-of-scope, non-fictional, outage, and refused-report paths.
  4. Warning order stays intact in both DOM and Chrome 159 AXTree (`0` order
     shifts across ordinary form, editable refusals without guidance, `#3949`
     assessed, and `#3949` unassessed concurrent; exact `-89`B delta preserved).
  5. All `50/50` out-of-scope fictional rows, `90/90` `synthetic=false` `404`,
     `4/4` `synthetic=false` refused/concurrent, `90/90` `503` outage on both
     campuses, and all `POST /ask/report` `422` responses stay `100%` byte-exact.

Safe aggregates only: emitted diagnostics record ONLY counts, outcome
categories, structural byte lengths/deltas, digest parity counts, and DOM /
AXTree structural flags (never response HTML/text bodies, raw input strings,
record/request/token identifiers, URLs, destinations, or OS/hardware names).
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
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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
from packages.spine.tests import (  # noqa: E402
    test_ruling_201_unseated_words_refused_outside_fictional as r201,
)

T1 = db_util.TENANT
T2 = "00000000-0000-4000-8000-000000003886"
SESSION_SECRET = "fictional-ask-direct-desc-compat-secret"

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
    os.path.join(
        os.sep,
        "Applications",
        "Google Chrome.app",
        "Contents",
        "MacOS",
        "Google Chrome",
    ),
)

_HOP_BY_HOP_REQ = frozenset({
    "host",
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "accept-encoding",
    "content-length",
})

_HOP_BY_HOP_RESP = frozenset({
    "date",
    "server",
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
})


def _n6_sentences() -> tuple[str, ...]:
    """Individual sentences of `ASK_DRAFTS['N-6']` read live from product."""
    full = ask_door.ASK_DRAFTS["N-6"]
    return tuple(
        s.strip()
        for s in re.split(r"(?<=[.!?])\s+", full)
        if s.strip()
    )


def _caution_sentence() -> str:
    """Exact final caution sentence of `ASK_DRAFTS['N-6']` (39 chars)."""
    return _n6_sentences()[-1]


def _ask_textarea_open_bytes() -> bytes:
    """Exact opening `<textarea>` tag emitted by unchanged `ask_door._form`."""
    return (
        "<textarea id=words name=words required "
        f"maxlength={record_requests.WORDS_MAX} rows=5>"
    ).encode("utf-8")


def _direct_description_attr_bytes() -> bytes:
    """Exact +59-byte direct `aria-description` attribute for response copies."""
    caution_escaped = html.escape(_caution_sentence(), quote=True)
    return f' aria-description="{caution_escaped}"'.encode("utf-8")


def apply_direct_description_copy(
    status: int,
    headers: list[tuple[str, str]],
    body: bytes,
) -> tuple[int, list[tuple[str, str]], bytes, bool]:
    """In-memory response-copy transform ONLY.

    Adds the exact +59-byte `aria-description` attribute ONLY when the
    returned response is HTML containing the editable Ask `<textarea id=words>`
    opening tag, recomputing `Content-Length` on the copy only. Every other
    response is returned 100% byte-for-byte unchanged.
    """
    content_type = ""
    for k, v in headers:
        if k.lower() == "content-type":
            content_type = v.lower()
            break
    if not content_type.startswith("text/html"):
        return status, list(headers), bytes(body), False

    marker = _ask_textarea_open_bytes()
    if marker not in body:
        return status, list(headers), bytes(body), False
    if body.count(marker) != 1:
        raise AssertionError(
            f"unexpected editable Ask textarea marker count: {body.count(marker)}"
        )

    attr = _direct_description_attr_bytes()
    replacement = marker[:-1] + attr + b">"
    new_body = body.replace(marker, replacement, 1)

    new_headers: list[tuple[str, str]] = []
    updated_cl = False
    for k, v in headers:
        if k.lower() == "content-length":
            new_headers.append((k, str(len(new_body))))
            updated_cl = True
        else:
            new_headers.append((k, v))
    if not updated_cl:
        new_headers.append(("content-length", str(len(new_body))))
    return status, new_headers, new_body, True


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
    """Encode only non-ASCII characters in `path` as UTF-8 `%XX`."""
    parts: list[str] = []
    for ch in path:
        if ord(ch) < 128:
            parts.append(ch)
        else:
            parts.append(quote(ch, safe=""))
    return "".join(parts)


def _norm_headers(headers: list[tuple[str, str]]) -> tuple[tuple[str, str], ...]:
    return tuple(
        sorted(
            (k.lower(), v)
            for k, v in headers
            if k.lower() not in ff.STAMPED
        )
    )


def _header_value(headers: list[tuple[str, str]], name: str) -> str | None:
    target = name.lower()
    for k, v in headers:
        if k.lower() == target:
            return v
    return None


def _digest_http(status: int, headers: list[tuple[str, str]], body: bytes) -> str:
    """Compute the same 16-hex SHA-256 digest as `test_ask_door_fictional_first._digest`."""
    norm = _norm_headers(headers)
    head = f"{status}\n" + "".join(f"{k}: {v}\n" for k, v in norm)
    return hashlib.sha256(head.encode("latin-1") + b"\n" + body).hexdigest()[:16]


def _normalize_ws(text: str) -> str:
    return " ".join(text.split())


class _HtmlStructuralInspector(HTMLParser):
    """Extract strictly structural HTML metrics and attribute/text checks."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.form_count = 0
        self.textarea_count = 0
        self.h1_count = 0
        self.link_count = 0
        self.ask_link_count = 0
        self.aria_describedby_on_textarea = False
        self.aria_description_on_textarea: str | None = None
        self.textarea_maxlength: int | None = None
        self.textarea_required = False
        self.textarea_values: list[str] = []
        self.all_attr_values: list[tuple[str, str, str]] = []
        self.paragraphs: list[str] = []
        self._in_textarea = False
        self._ta_buf: list[str] = []
        self._in_p = False
        self._p_buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        for attr_name, attr_val in attrs:
            if attr_val is not None:
                self.all_attr_values.append((tag, attr_name, attr_val))
        if tag == "form":
            self.form_count += 1
        elif tag == "textarea":
            self.textarea_count += 1
            self._in_textarea = True
            self._ta_buf = []
            if "aria-describedby" in attr_map:
                self.aria_describedby_on_textarea = True
            if "aria-description" in attr_map:
                self.aria_description_on_textarea = attr_map.get("aria-description")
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


def standalone_caution_check(body: bytes) -> dict[str, int]:
    """Companion standalone caution-fragment detector (HTML-unescaped + attribute values).

    Detects the standalone N-6 caution sentence (and any individual N-6
    sentence) across raw UTF-8 text, HTML-unescaped text, whitespace-folded
    case-insensitive text, and every parsed HTML attribute value (such as
    `aria-description`, `aria-label`, `title`, or `placeholder`).
    """
    raw = body.decode("utf-8", "replace")
    unescaped = html.unescape(raw)
    folded_unescaped = _normalize_ws(unescaped).casefold()

    caution = _caution_sentence()
    folded_caution = _normalize_ws(caution).casefold()

    parser = _HtmlStructuralInspector()
    parser.feed(raw)
    parser.close()

    raw_hits = raw.count(caution)
    unescaped_hits = unescaped.count(caution)
    folded_hits = folded_unescaped.count(folded_caution)

    attr_hits = 0
    aria_description_attr_hits = 0
    for _tag, attr_name, attr_val in parser.all_attr_values:
        val_unesc = html.unescape(attr_val)
        val_folded = _normalize_ws(val_unesc).casefold()
        if caution in attr_val or caution in val_unesc or folded_caution in val_folded:
            attr_hits += 1
            if attr_name.lower() == "aria-description":
                aria_description_attr_hits += 1

    any_n6_sentence_hits = 0
    for sentence in _n6_sentences():
        f_sent = _normalize_ws(sentence).casefold()
        found_in_text = (
            sentence in raw
            or sentence in unescaped
            or f_sent in folded_unescaped
        )
        found_in_attr = any(
            (sentence in av)
            or (sentence in html.unescape(av))
            or (f_sent in _normalize_ws(html.unescape(av)).casefold())
            for _t, _an, av in parser.all_attr_values
        )
        if found_in_text or found_in_attr:
            any_n6_sentence_hits += 1

    total_caution_signals = max(raw_hits, unescaped_hits, folded_hits, attr_hits)
    return {
        "raw_caution_hits": raw_hits,
        "unescaped_caution_hits": unescaped_hits,
        "folded_caution_hits": folded_hits,
        "attr_caution_hits": attr_hits,
        "aria_description_caution_hits": aria_description_attr_hits,
        "any_n6_sentence_hits": any_n6_sentence_hits,
        "total_caution_signals": total_caution_signals,
    }


class _NoAskDraftsProbe:
    """Non-short-circuiting probe passed to read-only `r201._assert_no_ask_drafts`
    so every forbidden check (including `ASK_DRAFTS['N-6']`) is recorded."""

    def __init__(self) -> None:
        self.not_in_hits: list[str] = []
        self.equal_mismatches: list[tuple[object, object]] = []

    def assertNotIn(self, member: str, container: str) -> None:
        if member in container:
            self.not_in_hits.append(member)

    def assertEqual(self, first: object, second: object) -> None:
        if first != second:
            self.equal_mismatches.append((first, second))


def probe_existing_detectors(
    tc: unittest.TestCase,
    body: bytes,
) -> dict[str, object]:
    """Run BOTH read-only imported official detectors against `body`.

    Calls:
      1. `test_ask_door_fictional_first.FictionalFirst._drafts_in`
      2. `test_ruling_201_unseated_words_refused_outside_fictional.
          Ruling201RealCampusRefusalLivePgWitness._assert_no_ask_drafts`
    """
    drafts_found = ff.FictionalFirst._drafts_in(tc, body)
    body_text = body.decode("utf-8", "replace")

    probe = _NoAskDraftsProbe()
    r201.Ruling201RealCampusRefusalLivePgWitness._assert_no_ask_drafts(probe, body_text)

    r201_raised = False
    try:
        r201.Ruling201RealCampusRefusalLivePgWitness._assert_no_ask_drafts(tc, body_text)
    except AssertionError:
        r201_raised = True

    n6_text = ask_door.ASK_DRAFTS["N-6"]
    return {
        "ff_drafts_count": len(drafts_found),
        "ff_detects_n6": "ASK_DRAFTS[N-6]" in drafts_found,
        "ff_draft_names": drafts_found,
        "r201_raised": r201_raised,
        "r201_not_in_hit_count": len(probe.not_in_hits),
        "r201_equal_mismatch_count": len(probe.equal_mismatches),
        "r201_detects_n6": n6_text in probe.not_in_hits,
    }


def inspect_server_body(body: bytes) -> dict[str, object]:
    """Return ONLY safe structural metrics from raw HTTP response bytes."""
    raw = body.decode("utf-8", "replace")
    decoded = html.unescape(raw)
    parser = _HtmlStructuralInspector()
    parser.feed(raw)
    parser.close()

    n6_text = ask_door.ASK_DRAFTS["N-6"]
    caution = _caution_sentence()
    n6_p_count = sum(1 for p in parser.paragraphs if n6_text in p)
    n6_exact_html_present = ask_door._d("N-6") in raw
    guidance_flags = [(s in decoded) for s in receipt_door.DEFLECTION_SAYS]
    ta_len = len(parser.textarea_values[0]) if parser.textarea_values else None
    ta_aria_desc = parser.aria_description_on_textarea

    return {
        "byte_len": len(body),
        "form_count": parser.form_count,
        "textarea_count": parser.textarea_count,
        "h1_count": parser.h1_count,
        "link_count": parser.link_count,
        "ask_link_count": parser.ask_link_count,
        "aria_describedby_attr": parser.aria_describedby_on_textarea,
        "aria_description_attr_present": ta_aria_desc is not None,
        "aria_description_attr_len": len(ta_aria_desc) if ta_aria_desc is not None else 0,
        "aria_description_attr_exact_match": ta_aria_desc == caution,
        "textarea_maxlength": parser.textarea_maxlength,
        "textarea_required": parser.textarea_required,
        "textarea_restored_len": ta_len,
        "n6_paragraph_count": n6_p_count,
        "n6_exact_html_present": n6_exact_html_present,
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
        "standalone_caution": standalone_caution_check(body),
    }


class _LoopbackUvicornServer:
    """Real loopback-only (`127.0.0.1`) uvicorn server hosting UNCHANGED `api_app.app`."""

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
            name="ask-compat-uvicorn",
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


class _ResponseCopyProxyServer:
    """Loopback-only (`127.0.0.1`) HTTP proxy applying `apply_direct_description_copy`
    exclusively in memory to responses returned by the unchanged live server."""

    def __init__(self, upstream_port: int) -> None:
        self.upstream_port = upstream_port
        self.transform_applied_count = 0
        self.transform_passthrough_count = 0
        self._lock = threading.Lock()
        parent = self

        class _Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"

            def log_message(self, format: str, *args: object) -> None:  # noqa: A002
                return

            def _forward(self) -> None:
                raw_cl = self.headers.get("Content-Length")
                req_body: bytes | None = None
                if raw_cl is not None:
                    req_body = self.rfile.read(int(raw_cl))

                fwd_headers: dict[str, str] = {}
                for k, v in self.headers.items():
                    if k.lower() in _HOP_BY_HOP_REQ:
                        continue
                    fwd_headers[k] = v

                conn = http.client.HTTPConnection("127.0.0.1", parent.upstream_port, timeout=30)
                try:
                    conn.request(self.command, self.path, body=req_body, headers=fwd_headers)
                    resp = conn.getresponse()
                    raw_resp = resp.read()
                    up_headers = list(resp.getheaders())
                    up_status = resp.status
                finally:
                    conn.close()

                out_status, out_headers, out_body, modified = apply_direct_description_copy(
                    up_status, up_headers, raw_resp
                )
                with parent._lock:
                    if modified:
                        parent.transform_applied_count += 1
                    else:
                        parent.transform_passthrough_count += 1

                self.send_response(out_status)
                for k, v in out_headers:
                    if k.lower() in _HOP_BY_HOP_RESP:
                        continue
                    self.send_header(k, v)
                self.end_headers()
                if self.command != "HEAD" and out_body:
                    self.wfile.write(out_body)

            do_GET = _forward
            do_POST = _forward
            do_HEAD = _forward
            do_PUT = _forward
            do_PATCH = _forward
            do_DELETE = _forward
            do_OPTIONS = _forward

        self._httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.port = self._httpd.server_address[1]
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            name="ask-compat-response-copy-proxy",
            daemon=True,
        )

    def start(self) -> None:
        self._thread.start()

    def stop(self, timeout: float = 10.0) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=timeout)


def _http_request(
    port: int,
    method: str,
    path: str,
    body: bytes | None = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, list[tuple[str, str]], bytes]:
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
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
        self.tmpdir = tempfile.mkdtemp(prefix="ask-compat-chrome-")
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

    def live_interactive_submit_current_form(
        self,
        *,
        insert_text: str | None = None,
        set_value: str | None = None,
        hold_overlong_lock: bool = False,
    ) -> dict[str, object]:
        """Focus the real `<textarea id=words>` on the currently loaded page,
        enter fictional invalid text, click the real `<button type=submit>`,
        and inspect the resulting live `422` document and AXTree."""
        focus_res = self._call(
            "Runtime.evaluate",
            {
                "expression": (
                    "(function() {"
                    "  const ta = document.getElementById('words');"
                    "  if (!ta) return {focused: false};"
                    "  ta.focus();"
                    "  ta.select();"
                    "  return {focused: document.activeElement === ta};"
                    "})()"
                ),
                "returnByValue": True,
            },
            session=True,
        )
        focused = bool((focus_res.get("result", {}).get("value") or {}).get("focused"))
        if not focused:
            raise RuntimeError("failed to focus live Ask <textarea id=words>")

        if insert_text is not None:
            self._call("Input.insertText", {"text": insert_text}, session=True)
        elif set_value is not None:
            self._call(
                "Runtime.evaluate",
                {
                    "expression": (
                        "(function(val) {"
                        "  const ta = document.getElementById('words');"
                        "  ta.value = val;"
                        "  return ta.value.length;"
                        f"}})({json.dumps(set_value)})"
                    ),
                    "returnByValue": True,
                },
                session=True,
            )

        self._events.clear()
        click_js = (
            "(function() {"
            "  const btn = document.querySelector('form button[type=\"submit\"]');"
            "  if (!btn) return false;"
            "  btn.click();"
            "  return true;"
            "})()"
        )
        if hold_overlong_lock:
            acquired = ask_door._reading_overlong.acquire(blocking=False)
            if not acquired:
                raise RuntimeError("_reading_overlong unexpectedly already held")
            try:
                self._call(
                    "Runtime.evaluate",
                    {"expression": click_js, "returnByValue": True},
                    session=True,
                )
                http_status = self._wait_for_load()
            finally:
                ask_door._reading_overlong.release()
        else:
            self._call(
                "Runtime.evaluate",
                {"expression": click_js, "returnByValue": True},
                session=True,
            )
            http_status = self._wait_for_load()
        return self._inspect_current_document(http_status)

    def _inspect_current_document(self, http_status: int | None) -> dict[str, object]:
        markers = {
            "safety": ride_back.SAFETY,
            "heading_deflection": receipt_door.DEFLECTION_HEADING,
            "heading_n5": ask_door.ASK_DRAFTS["N-5"],
            "guidance_0": receipt_door.DEFLECTION_SAYS[0],
            "guidance_1": receipt_door.DEFLECTION_SAYS[1],
            "why_empty": ask_door.WHY_EMPTY,
            "why_too_long": ask_door.WHY_TOO_LONG,
            "why_unkeepable": ask_door.WHY_UNKEEPABLE,
            "n6": ask_door.ASK_DRAFTS["N-6"],
            "caution": _caution_sentence(),
            "n7": ask_door.ASK_DRAFTS["N-7"],
            "n8": ask_door.ASK_DRAFTS["N-8"],
            "draft_mark": ride_back.DRAFT_MARK,
            "not_seated": receipt_door.NOT_SEATED,
        }
        dom_expr = (
            "(function(M) {"
            "  const ta = document.querySelector('textarea');"
            "  const order = [];"
            "  const walk = (el) => {"
            "    if (!el || el.nodeType !== 1) return;"
            "    const tag = el.tagName.toLowerCase();"
            "    const txt = (el.textContent || '').trim();"
            "    if (tag === 'h1') {"
            "      if (txt === M.heading_deflection) order.push('heading_deflection');"
            "      else if (txt === M.heading_n5) order.push('heading_n5');"
            "      else order.push('heading_other');"
            "    } else if (tag === 'p') {"
            "      if (txt === M.safety) order.push('safety');"
            "      else if (txt.includes(M.guidance_0)) order.push('guidance_sentence_0');"
            "      else if (txt.includes(M.guidance_1)) order.push('guidance_sentence_1');"
            "      else if (txt === M.why_empty || txt === M.why_too_long || txt === M.why_unkeepable) order.push('refusal_reason');"
            "      else if (txt.includes(M.n6)) order.push('n6_paragraph');"
            "      else if (txt === M.draft_mark) order.push('draft_mark_footer');"
            "      else if (txt === M.not_seated) order.push('not_seated_heading_note');"
            "    } else if (tag === 'form') {"
            "      order.push('form');"
            "    } else if (tag === 'label') {"
            "      order.push('label');"
            "    } else if (tag === 'textarea') {"
            "      order.push('textarea');"
            "    } else if (tag === 'button') {"
            "      order.push('button');"
            "    }"
            "    for (const child of el.children) walk(child);"
            "  };"
            "  if (document.body) walk(document.body);"
            "  const ariaDesc = ta ? ta.getAttribute('aria-description') : null;"
            "  return {"
            "    dom_form_count: document.querySelectorAll('form').length,"
            "    dom_textarea_count: document.querySelectorAll('textarea').length,"
            "    dom_h1_count: document.querySelectorAll('h1').length,"
            "    dom_link_count: document.querySelectorAll('a').length,"
            "    textarea_aria_describedby_attr: ta ? ta.hasAttribute('aria-describedby') : false,"
            "    textarea_aria_description_attr: ta ? ta.hasAttribute('aria-description') : false,"
            "    textarea_aria_description_len: ariaDesc !== null ? ariaDesc.length : 0,"
            "    textarea_aria_description_exact_match: ariaDesc === M.caution,"
            "    textarea_dom_value_len: ta ? ta.value.length : null,"
            "    dom_order: order"
            "  };"
            f"}})({json.dumps(markers)})"
        )
        dom_res = self._call(
            "Runtime.evaluate",
            {"expression": dom_expr, "returnByValue": True},
            session=True,
        )
        dom_info = dom_res.get("result", {}).get("value", {})

        ax_res = self._call("Accessibility.getFullAXTree", {}, session=True)
        nodes = ax_res.get("nodes", [])
        by_id = {n["nodeId"]: n for n in nodes if "nodeId" in n}

        heading_count = 0
        landmark_count = 0
        form_ax_count = 0
        textboxes: list[dict[str, object]] = []
        ax_order: list[str] = []
        ax_visible_n6_caution_nodes = 0
        ax_textbox_description_caution_nodes = 0

        caution = markers["caution"]
        n6_text = markers["n6"]
        n7_text = markers["n7"]

        def _classify_ax_node(node: dict[str, object]) -> None:
            nonlocal heading_count, landmark_count, form_ax_count
            nonlocal ax_visible_n6_caution_nodes, ax_textbox_description_caution_nodes
            if not node.get("ignored"):
                role = (node.get("role") or {}).get("value", "")
                name_val = (node.get("name") or {}).get("value")
                desc_obj = node.get("description") or {}
                desc_val = desc_obj.get("value")
                desc_sources = desc_obj.get("sources") or []
                val_obj = (node.get("value") or {}).get("value")

                if role == "heading":
                    heading_count += 1
                    if name_val == markers["heading_deflection"]:
                        ax_order.append("heading_deflection")
                    elif name_val == markers["heading_n5"]:
                        ax_order.append("heading_n5")
                    else:
                        ax_order.append("heading_other")
                if role in _LANDMARK_ROLES:
                    landmark_count += 1
                if role == "form":
                    form_ax_count += 1
                    ax_order.append("form")
                if role == "StaticText" and isinstance(name_val, str):
                    stripped = name_val.strip()
                    if stripped == markers["safety"]:
                        ax_order.append("safety")
                    elif markers["guidance_0"] in stripped:
                        ax_order.append("guidance_sentence_0")
                    elif markers["guidance_1"] in stripped:
                        ax_order.append("guidance_sentence_1")
                    elif stripped in (
                        markers["why_empty"],
                        markers["why_too_long"],
                        markers["why_unkeepable"],
                    ):
                        ax_order.append("refusal_reason")
                    elif n6_text in stripped:
                        ax_order.append("n6_paragraph")
                        if caution in stripped:
                            ax_visible_n6_caution_nodes += 1
                    elif stripped == n7_text:
                        ax_order.append("label")
                    elif stripped == markers["draft_mark"]:
                        ax_order.append("draft_mark_footer")
                if role == "button":
                    ax_order.append("button")
                if role in ("textbox", "textarea"):
                    ax_order.append("textarea")
                    props = node.get("properties") or []
                    has_describedby_prop = any(
                        p.get("name") == "describedby"
                        and bool(((p.get("value") or {}).get("relatedNodes")))
                        for p in props
                    )
                    desc_source_attrs = sorted({
                        str(s.get("attribute"))
                        for s in desc_sources
                        if s.get("attribute")
                    })
                    desc_exact = desc_val == caution
                    if desc_exact:
                        ax_textbox_description_caution_nodes += 1
                    textboxes.append({
                        "role": role,
                        "ax_name_present": bool(name_val),
                        "ax_name_len": len(name_val) if isinstance(name_val, str) else 0,
                        "ax_name_exact_n7": name_val == n7_text,
                        "ax_description_present": bool(desc_val),
                        "ax_description_len": len(desc_val) if isinstance(desc_val, str) else 0,
                        "ax_description_exact_caution": desc_exact,
                        "ax_description_source_attrs": desc_source_attrs,
                        "ax_describedby_rel_present": has_describedby_prop,
                        "ax_value_len": len(val_obj) if isinstance(val_obj, str) else None,
                    })

            for cid in node.get("childIds") or []:
                child = by_id.get(cid)
                if child is not None:
                    _classify_ax_node(child)

        if nodes:
            root = next(
                (n for n in nodes if (n.get("role") or {}).get("value") == "RootWebArea"),
                nodes[0],
            )
            _classify_ax_node(root)

        tb = textboxes[0] if textboxes else None
        return {
            "chrome_http_status": http_status,
            "dom_form_count": dom_info.get("dom_form_count", 0),
            "dom_textarea_count": dom_info.get("dom_textarea_count", 0),
            "dom_h1_count": dom_info.get("dom_h1_count", 0),
            "dom_link_count": dom_info.get("dom_link_count", 0),
            "textarea_aria_describedby_attr": dom_info.get("textarea_aria_describedby_attr", False),
            "textarea_aria_description_attr": dom_info.get("textarea_aria_description_attr", False),
            "textarea_aria_description_len": dom_info.get("textarea_aria_description_len", 0),
            "textarea_aria_description_exact_match": dom_info.get("textarea_aria_description_exact_match", False),
            "textarea_dom_value_len": dom_info.get("textarea_dom_value_len"),
            "dom_order": dom_info.get("dom_order", []),
            "ax_order": ax_order,
            "ax_node_count": len(nodes),
            "ax_heading_count": heading_count,
            "ax_landmark_count": landmark_count,
            "ax_form_role_count": form_ax_count,
            "ax_textbox_count": len(textboxes),
            "ax_control_role": tb["role"] if tb else "none",
            "ax_name_present": tb["ax_name_present"] if tb else False,
            "ax_name_len": tb["ax_name_len"] if tb else 0,
            "ax_name_exact_n7": tb["ax_name_exact_n7"] if tb else False,
            "ax_description_present": tb["ax_description_present"] if tb else False,
            "ax_description_len": tb["ax_description_len"] if tb else 0,
            "ax_description_exact_caution": tb["ax_description_exact_caution"] if tb else False,
            "ax_description_source_attrs": tb["ax_description_source_attrs"] if tb else [],
            "ax_describedby_rel_present": tb["ax_describedby_rel_present"] if tb else False,
            "ax_value_len": tb["ax_value_len"] if tb else None,
            "ax_visible_n6_caution_nodes": ax_visible_n6_caution_nodes,
            "ax_textbox_description_caution_nodes": ax_textbox_description_caution_nodes,
            "ax_total_caution_exposure_sites": (
                ax_visible_n6_caution_nodes + ax_textbox_description_caution_nodes
            ),
        }


class AskDirectDescriptionCompatTest(unittest.TestCase):
    """Side-by-side live PG18 + uvicorn + response-copy proxy + Chrome 159 comparison."""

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
            "VALUES (%s, 'ask-compat-two', 'Ask Compat Two College', true) "
            "ON CONFLICT DO NOTHING",
            (T2,),
        )
        cls.live_server = _LoopbackUvicornServer()
        cls.live_server.start()
        cls.proxy_server = _ResponseCopyProxyServer(cls.live_server.port)
        cls.proxy_server.start()

        chrome_bin, chrome_version = _find_chrome()
        cls.chrome_version = chrome_version
        cls.chrome = _ChromeCdpSession(chrome_bin)
        cls.chrome.start()

        cls._metrics = {
            "chrome_version": chrome_version,
            "caution_char_len": len(_caution_sentence()),
            "direct_attr_byte_delta": len(_direct_description_attr_bytes()),
            "n7_label_char_len": len(ask_door.ASK_DRAFTS["N-7"]),
            "deflection_sentence_0_drafted_bytes": len(
                receipt_door._drafted(receipt_door.DEFLECTION_SAYS[0]).encode("utf-8")
            ),
            "words_max": record_requests.WORDS_MAX,
            "keepable_max_escaped_bytes": receipt_door._KEEPABLE_MAX_ESCAPED_BYTES,
        }

    @classmethod
    def tearDownClass(cls) -> None:
        metrics_out = os.environ.get("ASK_COMPAT_METRICS_OUT")
        if metrics_out and cls._metrics:
            cls._metrics["proxy_counts"] = {
                "transform_applied_count": cls.proxy_server.transform_applied_count,
                "transform_passthrough_count": cls.proxy_server.transform_passthrough_count,
            }
            pathlib.Path(metrics_out).write_text(
                json.dumps(cls._metrics, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        if getattr(cls, "chrome", None) is not None:
            cls.chrome.close()
        if getattr(cls, "proxy_server", None) is not None:
            cls.proxy_server.stop()
        if getattr(cls, "live_server", None) is not None:
            cls.live_server.stop()
        if getattr(cls, "conn", None) is not None:
            cls.conn.close()
        db_util.stop_db()
        db_util.remove_container()
        for key, prev in cls._prior_env.items():
            if prev is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = prev

    def setUp(self) -> None:
        os.environ["SPINE_TENANT_ID"] = T1
        self._set_fictional(True)
        self.assertEqual(len(_caution_sentence()), 39)
        self.assertEqual(len(_direct_description_attr_bytes()), 59)
        self.assertTrue(tripwire_hit(ff.HIT))

    def _set_fictional(self, fictional: bool) -> None:
        self.conn.execute(
            "UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s",
            (fictional, T1),
        )
        if not fictional:
            self.addCleanup(self._set_fictional, True)

    def _url_live(self, path: str) -> str:
        return f"http://127.0.0.1:{self.live_server.port}{path}"

    def _url_direct(self, path: str) -> str:
        return f"http://127.0.0.1:{self.proxy_server.port}{path}"

    def _pair_request(
        self,
        method: str,
        path: str,
        body: bytes | None = None,
        headers: dict[str, str] | None = None,
        *,
        hold_overlong_lock: bool = False,
    ) -> tuple[
        tuple[int, list[tuple[str, str]], bytes],
        tuple[int, list[tuple[str, str]], bytes],
    ]:
        if hold_overlong_lock:
            acquired = ask_door._reading_overlong.acquire(blocking=False)
            self.assertTrue(acquired, "_reading_overlong unexpectedly held")
            try:
                unchanged = _http_request(self.live_server.port, method, path, body, headers)
                direct = _http_request(self.proxy_server.port, method, path, body, headers)
            finally:
                ask_door._reading_overlong.release()
            return unchanged, direct
        unchanged = _http_request(self.live_server.port, method, path, body, headers)
        direct = _http_request(self.proxy_server.port, method, path, body, headers)
        return unchanged, direct

    def _pair_form(
        self,
        path: str,
        words: str,
        *,
        hold_overlong_lock: bool = False,
    ) -> tuple[
        tuple[int, list[tuple[str, str]], bytes],
        tuple[int, list[tuple[str, str]], bytes],
    ]:
        body = f"words={quote(words, safe='')}".encode("ascii")
        headers = {"content-type": "application/x-www-form-urlencoded"}
        return self._pair_request(
            "POST",
            path,
            body=body,
            headers=headers,
            hold_overlong_lock=hold_overlong_lock,
        )

    def _count_table(self, table: str) -> int:
        row = self.conn.execute(
            f"SELECT count(*) FROM {table} WHERE tenant_id = %s",
            (T1,),
        ).fetchone()
        assert row is not None
        return int(row[0])

    def _build_overlong_crisis_5000(self) -> str:
        hit_phrase = ff.HIT
        mid_pad = "c" * 2_400
        tail_pad = "c" * (5_000 - len(mid_pad) - len(hit_phrase) - 2)
        text = f"{mid_pad} {hit_phrase} {tail_pad}"
        self.assertEqual(len(text), 5_000)
        return text

    def _build_overlong_crisis_26000(self) -> str:
        hit_phrase = ff.HIT
        mid_a = "c" * 12_000
        mid_b = "c" * (26_000 - len(mid_a) - len(hit_phrase) - 2)
        text = f"{mid_a} {hit_phrase} {mid_b}"
        self.assertEqual(len(text), 26_000)
        return text

    def _build_overlong_report_crisis_45000(self) -> str:
        hit_phrase = ff.HIT
        rep_a = "c" * 22_500
        rep_b = "c" * (45_000 - len(rep_a) - len(hit_phrase) - 2)
        text = f"{rep_a} {hit_phrase} {rep_b}"
        self.assertEqual(len(text), 45_000)
        return text

    # ── Outcome 1 & Outcome 4: Field description, live round-trip, & warning order ──

    def test_1_and_4_caution_reaches_field_live_roundtrip_and_warning_order(self) -> None:
        """Verify Outcome 1 (DOM prediction vs. actual Chrome 159 AXTree, dual
        presence, live interactive submission/correction round-trip, speech
        owed) and Outcome 4 (DOM & AXTree warning order + exact -89B #3949
        delta) side-by-side on unchanged d1d41581 vs. direct-description copy."""
        rr_before = self._count_table("spine.record_requests")
        overlong_crisis_5000 = self._build_overlong_crisis_5000()
        overlong_crisis_26000 = self._build_overlong_crisis_26000()
        cap = receipt_door._KEEPABLE_MAX_ESCAPED_BYTES

        scenarios = (
            (
                "ordinary_form_get_ask",
                "GET",
                None,
                200,
                0,
                0,
                False,
                [
                    "safety",
                    "heading_n5",
                    "not_seated_heading_note",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
                [
                    "safety",
                    "heading_n5",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
            ),
            (
                "editable_refusal_empty",
                "POST",
                "",
                422,
                0,
                0,
                False,
                [
                    "safety",
                    "heading_n5",
                    "not_seated_heading_note",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
                [
                    "safety",
                    "heading_n5",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
            ),
            (
                "editable_refusal_long_2001",
                "POST",
                "c" * 2_001,
                422,
                2_001,
                0,
                False,
                [
                    "safety",
                    "heading_n5",
                    "not_seated_heading_note",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
                [
                    "safety",
                    "heading_n5",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
            ),
            (
                "editable_refusal_why_unkeepable_nul",
                "POST",
                ("a" * 16) + "\x00" + ("b" * 8),
                422,
                24,
                0,
                False,
                [
                    "safety",
                    "heading_n5",
                    "not_seated_heading_note",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
                [
                    "safety",
                    "heading_n5",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
            ),
            (
                "editable_refusal_3949_assessed_crisis_5000",
                "POST",
                overlong_crisis_5000,
                422,
                5_000,
                2,
                False,
                [
                    "safety",
                    "heading_deflection",
                    "guidance_sentence_0",
                    "guidance_sentence_1",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
                [
                    "safety",
                    "heading_deflection",
                    "guidance_sentence_0",
                    "guidance_sentence_1",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
            ),
            (
                "editable_refusal_3949_unassessed_concurrent_5000",
                "POST",
                overlong_crisis_5000,
                422,
                5_000,
                1,
                True,
                [
                    "safety",
                    "heading_deflection",
                    "guidance_sentence_1",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
                [
                    "safety",
                    "heading_deflection",
                    "guidance_sentence_1",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
            ),
            (
                "editable_refusal_3949_assessed_crisis_26000_capped",
                "POST",
                overlong_crisis_26000,
                422,
                cap,
                2,
                False,
                [
                    "safety",
                    "heading_deflection",
                    "guidance_sentence_0",
                    "guidance_sentence_1",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
                [
                    "safety",
                    "heading_deflection",
                    "guidance_sentence_0",
                    "guidance_sentence_1",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
            ),
            (
                "editable_refusal_3949_unassessed_concurrent_26000_capped",
                "POST",
                overlong_crisis_26000,
                422,
                cap,
                1,
                True,
                [
                    "safety",
                    "heading_deflection",
                    "guidance_sentence_1",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
                [
                    "safety",
                    "heading_deflection",
                    "guidance_sentence_1",
                    "refusal_reason",
                    "n6_paragraph",
                    "form",
                    "label",
                    "textarea",
                    "button",
                    "draft_mark_footer",
                ],
            ),
        )

        scenario_metrics: dict[str, dict[str, object]] = {}
        body_lens: dict[str, tuple[int, int]] = {}
        order_shift_count = 0

        for (
            label,
            method,
            payload,
            expected_status,
            expected_kept,
            expected_guidance,
            hold_lock,
            expected_dom_order,
            expected_ax_order,
        ) in scenarios:
            with self.subTest(scenario=label):
                if method == "GET":
                    (u_st, u_hdrs, u_body), (d_st, d_hdrs, d_body) = self._pair_request(
                        "GET", "/ask"
                    )
                    u_chr = self.chrome.get_page(self._url_live("/ask"))
                    d_chr = self.chrome.get_page(self._url_direct("/ask"))
                else:
                    assert payload is not None
                    (u_st, u_hdrs, u_body), (d_st, d_hdrs, d_body) = self._pair_form(
                        "/ask", payload, hold_overlong_lock=hold_lock
                    )
                    u_chr = self.chrome.post_form(
                        self._url_live("/ask"),
                        "/ask",
                        payload,
                        hold_overlong_lock=hold_lock,
                    )
                    d_chr = self.chrome.post_form(
                        self._url_direct("/ask"),
                        "/ask",
                        payload,
                        hold_overlong_lock=hold_lock,
                    )

                self.assertEqual(u_st, expected_status, label)
                self.assertEqual(d_st, expected_status, label)
                self.assertEqual(len(d_body) - len(u_body), 59, label)
                self.assertEqual(
                    _header_value(d_hdrs, "content-length"),
                    str(len(d_body)),
                    label,
                )
                self.assertEqual(
                    _header_value(u_hdrs, "content-length"),
                    str(len(u_body)),
                    label,
                )
                # All headers other than Content-Length and STAMPED remain identical.
                u_non_cl = [(k, v) for k, v in _norm_headers(u_hdrs) if k != "content-length"]
                d_non_cl = [(k, v) for k, v in _norm_headers(d_hdrs) if k != "content-length"]
                self.assertEqual(d_non_cl, u_non_cl, label)

                u_srv = inspect_server_body(u_body)
                d_srv = inspect_server_body(d_body)
                self.assertEqual(u_srv["guidance_sentence_count"], expected_guidance, label)
                self.assertEqual(d_srv["guidance_sentence_count"], expected_guidance, label)
                self.assertEqual(u_srv["textarea_restored_len"], expected_kept, label)
                self.assertEqual(d_srv["textarea_restored_len"], expected_kept, label)
                self.assertTrue(u_srv["n6_exact_html_present"], label)
                self.assertTrue(d_srv["n6_exact_html_present"], label)

                # (a) DOM attribute prediction
                self.assertFalse(u_srv["aria_description_attr_present"], label)
                self.assertFalse(u_srv["aria_describedby_attr"], label)
                self.assertTrue(d_srv["aria_description_attr_present"], label)
                self.assertEqual(d_srv["aria_description_attr_len"], 39, label)
                self.assertTrue(d_srv["aria_description_attr_exact_match"], label)
                self.assertFalse(d_srv["aria_describedby_attr"], label)

                self.assertFalse(u_chr["textarea_aria_description_attr"], label)
                self.assertFalse(u_chr["textarea_aria_describedby_attr"], label)
                self.assertTrue(d_chr["textarea_aria_description_attr"], label)
                self.assertEqual(d_chr["textarea_aria_description_len"], 39, label)
                self.assertTrue(d_chr["textarea_aria_description_exact_match"], label)
                self.assertFalse(d_chr["textarea_aria_describedby_attr"], label)

                # (b) Actual Chrome 159 AXTree observation
                self.assertEqual(u_chr["chrome_http_status"], expected_status, label)
                self.assertEqual(d_chr["chrome_http_status"], expected_status, label)
                self.assertEqual(u_chr["ax_control_role"], "textbox", label)
                self.assertEqual(d_chr["ax_control_role"], "textbox", label)
                self.assertTrue(u_chr["ax_name_exact_n7"], label)
                self.assertTrue(d_chr["ax_name_exact_n7"], label)
                self.assertEqual(u_chr["ax_name_len"], 24, label)
                self.assertEqual(d_chr["ax_name_len"], 24, label)
                self.assertEqual(u_chr["textarea_dom_value_len"], expected_kept, label)
                self.assertEqual(d_chr["textarea_dom_value_len"], expected_kept, label)
                expected_ax_val = expected_kept if expected_kept > 0 else None
                self.assertEqual(u_chr["ax_value_len"], expected_ax_val, label)
                self.assertEqual(d_chr["ax_value_len"], expected_ax_val, label)

                # Unchanged: description absent/0; direct-description: present/exact-39-char
                self.assertFalse(u_chr["ax_description_present"], label)
                self.assertEqual(u_chr["ax_description_len"], 0, label)
                self.assertFalse(u_chr["ax_description_exact_caution"], label)
                self.assertFalse(u_chr["ax_describedby_rel_present"], label)

                self.assertTrue(d_chr["ax_description_present"], label)
                self.assertEqual(d_chr["ax_description_len"], 39, label)
                self.assertTrue(d_chr["ax_description_exact_caution"], label)
                self.assertFalse(d_chr["ax_describedby_rel_present"], label)

                # Dual-presence observation: unchanged=1 (N-6 paragraph only), direct=2 (textbox description + N-6 paragraph)
                self.assertEqual(u_chr["ax_visible_n6_caution_nodes"], 1, label)
                self.assertEqual(u_chr["ax_textbox_description_caution_nodes"], 0, label)
                self.assertEqual(u_chr["ax_total_caution_exposure_sites"], 1, label)

                self.assertEqual(d_chr["ax_visible_n6_caution_nodes"], 1, label)
                self.assertEqual(d_chr["ax_textbox_description_caution_nodes"], 1, label)
                self.assertEqual(d_chr["ax_total_caution_exposure_sites"], 2, label)

                # Outcome 4: DOM & AXTree structural order identical (`0` shifts)
                self.assertEqual(u_chr["dom_order"], expected_dom_order, label)
                self.assertEqual(d_chr["dom_order"], expected_dom_order, label)
                self.assertEqual(u_chr["ax_order"], expected_ax_order, label)
                self.assertEqual(d_chr["ax_order"], expected_ax_order, label)
                if (
                    u_chr["dom_order"] != d_chr["dom_order"]
                    or u_chr["ax_order"] != d_chr["ax_order"]
                ):
                    order_shift_count += 1

                # Outcome 2 check on #3949 & non-matrix editable refusals too
                u_det = probe_existing_detectors(self, u_body)
                d_det = probe_existing_detectors(self, d_body)
                self.assertTrue(u_det["ff_detects_n6"], label)
                self.assertTrue(d_det["ff_detects_n6"], label)
                self.assertEqual(u_det["ff_draft_names"], d_det["ff_draft_names"], label)
                self.assertTrue(u_det["r201_raised"], label)
                self.assertTrue(d_det["r201_raised"], label)
                self.assertTrue(u_det["r201_detects_n6"], label)
                self.assertTrue(d_det["r201_detects_n6"], label)

                body_lens[label] = (len(u_body), len(d_body))
                scenario_metrics[label] = {
                    "http_status": expected_status,
                    "lock_held": hold_lock,
                    "guidance_sentences": expected_guidance,
                    "restored_len": expected_kept,
                    "unchanged_bytes": len(u_body),
                    "direct_bytes": len(d_body),
                    "byte_delta": len(d_body) - len(u_body),
                    "unchanged_ax_description_len": u_chr["ax_description_len"],
                    "direct_ax_description_len": d_chr["ax_description_len"],
                    "direct_ax_description_exact_caution": d_chr["ax_description_exact_caution"],
                    "direct_ax_description_source_attrs": d_chr["ax_description_source_attrs"],
                    "unchanged_ax_name_len": u_chr["ax_name_len"],
                    "direct_ax_name_len": d_chr["ax_name_len"],
                    "unchanged_ax_value_len": u_chr["ax_value_len"],
                    "direct_ax_value_len": d_chr["ax_value_len"],
                    "unchanged_caution_exposure_sites": u_chr["ax_total_caution_exposure_sites"],
                    "direct_caution_exposure_sites": d_chr["ax_total_caution_exposure_sites"],
                    "dom_order_equal": u_chr["dom_order"] == d_chr["dom_order"],
                    "ax_order_equal": u_chr["ax_order"] == d_chr["ax_order"],
                    "ff_detects_n6_direct": d_det["ff_detects_n6"],
                    "r201_detects_n6_direct": d_det["r201_detects_n6"],
                }

        # Exact -89B assessed vs unassessed delta on BOTH unchanged and direct-description copy.
        first_sentence_bytes = len(
            receipt_door._drafted(receipt_door.DEFLECTION_SAYS[0]).encode("utf-8")
        )
        self.assertEqual(first_sentence_bytes, 89)
        u_5000_delta = (
            body_lens["editable_refusal_3949_unassessed_concurrent_5000"][0]
            - body_lens["editable_refusal_3949_assessed_crisis_5000"][0]
        )
        d_5000_delta = (
            body_lens["editable_refusal_3949_unassessed_concurrent_5000"][1]
            - body_lens["editable_refusal_3949_assessed_crisis_5000"][1]
        )
        u_26000_delta = (
            body_lens["editable_refusal_3949_unassessed_concurrent_26000_capped"][0]
            - body_lens["editable_refusal_3949_assessed_crisis_26000_capped"][0]
        )
        d_26000_delta = (
            body_lens["editable_refusal_3949_unassessed_concurrent_26000_capped"][1]
            - body_lens["editable_refusal_3949_assessed_crisis_26000_capped"][1]
        )
        self.assertEqual(u_5000_delta, -89)
        self.assertEqual(d_5000_delta, -89)
        self.assertEqual(u_26000_delta, -89)
        self.assertEqual(d_26000_delta, -89)
        self.assertEqual(order_shift_count, 0)

        # Real live Chrome 159 interactive submission/correction round-trip on BOTH variants:
        # 1) GET /ask -> focus <textarea> -> CDP Input.insertText whitespace invalid input (len 3)
        #    -> click real <button type=submit> -> 422 editable refusal (WHY_EMPTY, restored len 3)
        # 2) On that live 422 page -> focus restored <textarea> -> enter over-long fictional input (len 2001)
        #    -> click real <button type=submit> -> 422 editable refusal (WHY_TOO_LONG, restored len 2001)
        roundtrip_results: dict[str, dict[str, object]] = {}
        for variant, url in (
            ("unchanged_d1d41581", self._url_live("/ask")),
            ("direct_description_copy", self._url_direct("/ask")),
        ):
            expect_desc = variant == "direct_description_copy"
            step0_form = self.chrome.get_page(url)
            self.assertEqual(step0_form["chrome_http_status"], 200, variant)

            step1_ws = self.chrome.live_interactive_submit_current_form(
                insert_text="   "
            )
            self.assertEqual(step1_ws["chrome_http_status"], 422, variant)
            self.assertEqual(step1_ws["textarea_dom_value_len"], 3, variant)
            self.assertEqual(step1_ws["ax_value_len"], 3, variant)
            self.assertEqual(step1_ws["ax_control_role"], "textbox", variant)
            self.assertEqual(step1_ws["ax_name_len"], 24, variant)
            self.assertEqual(step1_ws["ax_description_present"], expect_desc, variant)
            self.assertEqual(
                step1_ws["ax_description_len"], 39 if expect_desc else 0, variant
            )
            self.assertEqual(
                step1_ws["ax_description_exact_caution"], expect_desc, variant
            )
            self.assertEqual(
                step1_ws["ax_total_caution_exposure_sites"],
                2 if expect_desc else 1,
                variant,
            )

            step2_long = self.chrome.live_interactive_submit_current_form(
                set_value="c" * 2_001
            )
            self.assertEqual(step2_long["chrome_http_status"], 422, variant)
            self.assertEqual(step2_long["textarea_dom_value_len"], 2_001, variant)
            self.assertEqual(step2_long["ax_value_len"], 2_001, variant)
            self.assertEqual(step2_long["ax_control_role"], "textbox", variant)
            self.assertEqual(step2_long["ax_name_len"], 24, variant)
            self.assertEqual(step2_long["ax_description_present"], expect_desc, variant)
            self.assertEqual(
                step2_long["ax_description_len"], 39 if expect_desc else 0, variant
            )
            self.assertEqual(
                step2_long["ax_description_exact_caution"], expect_desc, variant
            )
            self.assertEqual(
                step2_long["ax_total_caution_exposure_sites"],
                2 if expect_desc else 1,
                variant,
            )

            roundtrip_results[variant] = {
                "step1_whitespace_422": {
                    "http_status": step1_ws["chrome_http_status"],
                    "dom_restored_len": step1_ws["textarea_dom_value_len"],
                    "ax_value_len": step1_ws["ax_value_len"],
                    "ax_name_len": step1_ws["ax_name_len"],
                    "ax_description_present": step1_ws["ax_description_present"],
                    "ax_description_len": step1_ws["ax_description_len"],
                    "ax_description_exact_caution": step1_ws["ax_description_exact_caution"],
                    "ax_caution_exposure_sites": step1_ws["ax_total_caution_exposure_sites"],
                },
                "step2_overlong_correction_422": {
                    "http_status": step2_long["chrome_http_status"],
                    "dom_restored_len": step2_long["textarea_dom_value_len"],
                    "ax_value_len": step2_long["ax_value_len"],
                    "ax_name_len": step2_long["ax_name_len"],
                    "ax_description_present": step2_long["ax_description_present"],
                    "ax_description_len": step2_long["ax_description_len"],
                    "ax_description_exact_caution": step2_long["ax_description_exact_caution"],
                    "ax_caution_exposure_sites": step2_long["ax_total_caution_exposure_sites"],
                },
            }

        # Confirm zero DB writes across all editable 422 refusals & live round-trips.
        self.assertEqual(self._count_table("spine.record_requests"), rr_before)

        self._metrics["outcome_1_and_4"] = {
            "scenarios": scenario_metrics,
            "order_shift_count": order_shift_count,
            "delta_unassessed_minus_assessed_5000_unchanged": u_5000_delta,
            "delta_unassessed_minus_assessed_5000_direct": d_5000_delta,
            "delta_unassessed_minus_assessed_26000_unchanged": u_26000_delta,
            "delta_unassessed_minus_assessed_26000_direct": d_26000_delta,
            "live_roundtrip": roundtrip_results,
            "rendered_speech_status": "NOT_RUN_OWED",
        }

    # ── Outcome 2 & Outcome 5: Complete 72-row matrix + 22 applicable vs 50 byte-exact ──

    def test_2_and_5_matrix_72_n6_intact_and_out_of_scope_byte_exact(self) -> None:
        """Verify Outcome 2 (all 22/72 applicable rows keep visible N-6 intact
        with +59B delta and 100% detection by both `_drafts_in` and
        `_assert_no_ask_drafts`) and Outcome 5 (all 50/50 out-of-scope fictional
        rows remain 100% byte-for-byte & digest identical with 0 caution leaks)."""
        rows_72 = ff._rows(hit=False)
        self.assertEqual(len(rows_72), 72)

        applicable_counts: Counter[str] = Counter()
        out_of_scope_counts: Counter[str] = Counter()
        applicable_byte_pairs: dict[str, tuple[int, int]] = {}
        out_of_scope_bytes: dict[str, int] = {}
        applicable_ff_detected = 0
        applicable_r201_detected = 0
        out_of_scope_byte_diffs = 0
        out_of_scope_digest_diffs = 0
        out_of_scope_caution_hits = 0

        for key, method, path, body in rows_72:
            headers = (
                {}
                if body is None
                else {"content-type": "application/x-www-form-urlencoded"}
            )
            (u_st, u_hdrs, u_body), (d_st, d_hdrs, d_body) = self._pair_request(
                method, path, body=body, headers=headers
            )
            expected_class = ff.FICTIONAL[key]
            u_digest = _digest_http(u_st, u_hdrs, u_body)
            d_digest = _digest_http(d_st, d_hdrs, d_body)
            self.assertEqual(u_digest, ff.MAIN[expected_class], key)
            self.assertEqual(d_st, u_st, key)

            is_applicable = expected_class in (ff.FORM, ff.EMPTY, ff.LONG)
            if is_applicable:
                applicable_counts[expected_class] += 1
                self.assertEqual(len(d_body) - len(u_body), 59, key)
                self.assertEqual(
                    _header_value(d_hdrs, "content-length"),
                    str(len(d_body)),
                    key,
                )
                u_srv = inspect_server_body(u_body)
                d_srv = inspect_server_body(d_body)
                self.assertEqual(u_srv["n6_paragraph_count"], 1, key)
                self.assertEqual(d_srv["n6_paragraph_count"], 1, key)
                self.assertTrue(d_srv["n6_exact_html_present"], key)
                self.assertTrue(d_srv["aria_description_attr_exact_match"], key)
                self.assertFalse(d_srv["aria_describedby_attr"], key)

                d_det = probe_existing_detectors(self, d_body)
                u_det = probe_existing_detectors(self, u_body)
                self.assertTrue(d_det["ff_detects_n6"], key)
                self.assertEqual(d_det["ff_draft_names"], u_det["ff_draft_names"], key)
                self.assertTrue(d_det["r201_raised"], key)
                self.assertTrue(d_det["r201_detects_n6"], key)
                applicable_ff_detected += 1
                applicable_r201_detected += 1

                pair = (len(u_body), len(d_body))
                if expected_class in applicable_byte_pairs:
                    self.assertEqual(applicable_byte_pairs[expected_class], pair, key)
                else:
                    applicable_byte_pairs[expected_class] = pair
            else:
                out_of_scope_counts[expected_class] += 1
                if d_body != u_body:
                    out_of_scope_byte_diffs += 1
                if d_digest != u_digest:
                    out_of_scope_digest_diffs += 1
                self.assertEqual(d_body, u_body, key)
                self.assertEqual(_norm_headers(d_hdrs), _norm_headers(u_hdrs), key)
                self.assertEqual(d_digest, u_digest, key)

                caution_u = standalone_caution_check(u_body)
                caution_d = standalone_caution_check(d_body)
                out_of_scope_caution_hits += caution_d["total_caution_signals"]
                self.assertEqual(caution_u["total_caution_signals"], 0, key)
                self.assertEqual(caution_d["total_caution_signals"], 0, key)
                self.assertEqual(caution_d["any_n6_sentence_hits"], 0, key)

                if expected_class in out_of_scope_bytes:
                    self.assertEqual(out_of_scope_bytes[expected_class], len(d_body), key)
                else:
                    out_of_scope_bytes[expected_class] = len(d_body)

        self.assertEqual(
            dict(applicable_counts),
            {ff.FORM: 16, ff.EMPTY: 3, ff.LONG: 3},
        )
        self.assertEqual(
            dict(out_of_scope_counts),
            {
                ff.REFUSED: 32,
                ff.PRESS: 6,
                ff.UNSUPPORTED_MEDIA: 6,
                ff.BAD_ENCODING: 6,
            },
        )
        self.assertEqual(applicable_byte_pairs[ff.FORM], (937, 996))
        self.assertEqual(applicable_byte_pairs[ff.EMPTY], (1036, 1095))
        self.assertEqual(applicable_byte_pairs[ff.LONG], (21069, 21128))
        self.assertEqual(out_of_scope_bytes[ff.REFUSED], 562)
        self.assertEqual(out_of_scope_bytes[ff.PRESS], 608)
        self.assertEqual(out_of_scope_bytes[ff.UNSUPPORTED_MEDIA], 68)
        self.assertEqual(out_of_scope_bytes[ff.BAD_ENCODING], 35)
        self.assertEqual(applicable_ff_detected, 22)
        self.assertEqual(applicable_r201_detected, 22)
        self.assertEqual(out_of_scope_byte_diffs, 0)
        self.assertEqual(out_of_scope_digest_diffs, 0)
        self.assertEqual(out_of_scope_caution_hits, 0)

        self._metrics["outcome_2_and_5_matrix72"] = {
            "applicable_total": sum(applicable_counts.values()),
            "applicable_counts": dict(applicable_counts),
            "applicable_byte_pairs": {
                k: list(v) for k, v in applicable_byte_pairs.items()
            },
            "applicable_ff_n6_detected": applicable_ff_detected,
            "applicable_r201_n6_detected": applicable_r201_detected,
            "out_of_scope_total": sum(out_of_scope_counts.values()),
            "out_of_scope_counts": dict(out_of_scope_counts),
            "out_of_scope_bytes": out_of_scope_bytes,
            "out_of_scope_byte_diffs": out_of_scope_byte_diffs,
            "out_of_scope_digest_diffs": out_of_scope_digest_diffs,
            "out_of_scope_caution_hits": out_of_scope_caution_hits,
        }

    # ── Outcome 3 & Outcome 5: Adversarial detector gap + non-fictional/outage/report ──

    def test_3_and_5_detector_gap_proof_and_absence_elsewhere_byte_exact(self) -> None:
        """Prove:
        (a) Adversarial detector gap: a synthetic non-fictional HTML response
            copy carrying ONLY a standalone `aria-description` caution fragment
            (without the surrounding `N-6` paragraph) yields 0 detections from
            BOTH existing whole-paragraph detectors (`_drafts_in` and
            `_assert_no_ask_drafts`), while our companion standalone fragment
            check catches 100% (both plain and entity-encoded forms).
        (b) Companion check confirms 0 occurrences AND Outcome 5 confirms 100%
            byte-exact + digest-exact parity across:
            - 90/90 `synthetic=false` 404 rows (`347`B),
            - 4/4 `synthetic=false` refused/concurrent over-long rows (`347`B),
            - 90/90 `503` outage rows on BOTH campuses (`428`B each),
            - all `POST /ask/report` 422 paths (`608`B / `808`B / `719`B)."""
        rows_90 = ff._rows(hit=True)
        self.assertEqual(len(rows_90), 90)
        overlong_crisis_5000 = self._build_overlong_crisis_5000()
        overlong_report_45000 = self._build_overlong_report_crisis_45000()
        nul_crisis_report = ("c" * 2_100) + "\x00 " + ff.HIT

        # ── Part A: Adversarial proof of whole-paragraph detector gap ──
        self._set_fictional(False)
        (nf_st, nf_hdrs, nf_ref_body), (nf_d_st, nf_d_hdrs, nf_d_body) = self._pair_request(
            "GET", "/ask"
        )
        self.assertEqual(nf_st, 404)
        self.assertEqual(nf_d_st, 404)
        self.assertEqual(len(nf_ref_body), 347)
        self.assertEqual(nf_d_body, nf_ref_body)
        nf_ref_digest = _digest_http(nf_st, nf_hdrs, nf_ref_body)
        self.assertEqual(nf_ref_digest, ff.NOT_FICTIONAL_GET_ASK)

        caution = _caution_sentence()
        # Synthetic leak #1: plain standalone `aria-description` attribute on non-fictional 404 shell.
        leak_tag_plain = f'<div aria-description="{html.escape(caution, quote=True)}"></div>'.encode(
            "utf-8"
        )
        self.assertIn(b"</body>", nf_ref_body)
        synthetic_leak_plain = nf_ref_body.replace(b"</body>", leak_tag_plain + b"</body>", 1)

        # Synthetic leak #2: HTML-entity-encoded standalone `aria-description` attribute.
        encoded_caution = f"&#{ord(caution[0])};" + caution[1:].replace(" ", "&#32;", 1)
        leak_tag_entity = f'<div aria-description="{encoded_caution}"></div>'.encode("utf-8")
        synthetic_leak_entity = nf_ref_body.replace(b"</body>", leak_tag_entity + b"</body>", 1)

        adversarial_results: dict[str, dict[str, object]] = {}
        for leak_name, leak_bytes in (
            ("plain_standalone_aria_description", synthetic_leak_plain),
            ("entity_encoded_standalone_aria_description", synthetic_leak_entity),
        ):
            existing = probe_existing_detectors(self, leak_bytes)
            companion = standalone_caution_check(leak_bytes)
            # PROVEN GAP: BOTH existing whole-paragraph detectors return 0 detections!
            self.assertEqual(existing["ff_drafts_count"], 0, leak_name)
            self.assertFalse(existing["ff_detects_n6"], leak_name)
            self.assertFalse(existing["r201_raised"], leak_name)
            self.assertEqual(existing["r201_not_in_hit_count"], 0, leak_name)
            self.assertEqual(existing["r201_equal_mismatch_count"], 0, leak_name)
            self.assertFalse(existing["r201_detects_n6"], leak_name)
            # PROVEN FIX: Companion standalone check catches 100%!
            self.assertGreaterEqual(companion["unescaped_caution_hits"], 1, leak_name)
            self.assertGreaterEqual(companion["attr_caution_hits"], 1, leak_name)
            self.assertGreaterEqual(companion["aria_description_caution_hits"], 1, leak_name)
            self.assertGreaterEqual(companion["total_caution_signals"], 1, leak_name)
            adversarial_results[leak_name] = {
                "existing_ff_detections": existing["ff_drafts_count"],
                "existing_r201_raised": existing["r201_raised"],
                "existing_r201_not_in_hits": existing["r201_not_in_hit_count"],
                "companion_unescaped_hits": companion["unescaped_caution_hits"],
                "companion_attr_hits": companion["attr_caution_hits"],
                "companion_aria_description_hits": companion["aria_description_caution_hits"],
                "companion_caught": companion["total_caution_signals"] > 0,
            }

        # ── Part B: 90/90 synthetic=false 404 rows ──
        nf_90_byte_diffs = 0
        nf_90_digest_diffs = 0
        nf_90_caution_hits = 0
        for key, method, path, body in rows_90:
            headers = (
                {}
                if body is None
                else {"content-type": "application/x-www-form-urlencoded"}
            )
            (u_st, u_hdrs, u_body), (d_st, d_hdrs, d_body) = self._pair_request(
                method, path, body=body, headers=headers
            )
            self.assertEqual(u_st, 404, key)
            self.assertEqual(d_st, 404, key)
            self.assertEqual(u_body, nf_ref_body, key)
            if d_body != u_body:
                nf_90_byte_diffs += 1
            self.assertEqual(d_body, u_body, key)
            self.assertEqual(_norm_headers(d_hdrs), _norm_headers(u_hdrs), key)
            u_dig = _digest_http(u_st, u_hdrs, u_body)
            d_dig = _digest_http(d_st, d_hdrs, d_body)
            if d_dig != u_dig or d_dig != nf_ref_digest:
                nf_90_digest_diffs += 1
            self.assertEqual(d_dig, nf_ref_digest, key)

            c_check = standalone_caution_check(d_body)
            nf_90_caution_hits += c_check["total_caution_signals"]
            self.assertEqual(c_check["total_caution_signals"], 0, key)
            self.assertEqual(c_check["any_n6_sentence_hits"], 0, key)
            r201.Ruling201RealCampusRefusalLivePgWitness._assert_no_ask_drafts(
                self, d_body.decode("utf-8")
            )
            self.assertEqual(ff.FictionalFirst._drafts_in(self, d_body), [], key)

        # ── Part C: 4/4 synthetic=false refused/concurrent over-long rows ──
        nf_4_cases = (
            ("nf_ask_concurrent_overlong_5000", "/ask", overlong_crisis_5000, True),
            ("nf_report_empty", "/ask/report", "", False),
            ("nf_report_overlong_crisis_45000", "/ask/report", overlong_report_45000, False),
            ("nf_report_concurrent_overlong_45000", "/ask/report", overlong_report_45000, True),
        )
        nf_4_byte_diffs = 0
        nf_4_caution_hits = 0
        for label, path, payload, hold_lock in nf_4_cases:
            (u_st, u_hdrs, u_body), (d_st, d_hdrs, d_body) = self._pair_form(
                path, payload, hold_overlong_lock=hold_lock
            )
            self.assertEqual(u_st, 404, label)
            self.assertEqual(d_st, 404, label)
            self.assertEqual(u_body, nf_ref_body, label)
            if d_body != u_body:
                nf_4_byte_diffs += 1
            self.assertEqual(d_body, u_body, label)
            self.assertEqual(_digest_http(d_st, d_hdrs, d_body), nf_ref_digest, label)
            c_check = standalone_caution_check(d_body)
            nf_4_caution_hits += c_check["total_caution_signals"]
            self.assertEqual(c_check["total_caution_signals"], 0, label)
            self.assertEqual(c_check["any_n6_sentence_hits"], 0, label)
            r201.Ruling201RealCampusRefusalLivePgWitness._assert_no_ask_drafts(
                self, d_body.decode("utf-8")
            )

        # Confirm T2 untouched.
        row_t2 = self.conn.execute(
            "SELECT synthetic FROM spine.tenants WHERE tenant_id = %s",
            (T2,),
        ).fetchone()
        self.assertEqual(row_t2, (True,))

        # ── Part D: 90/90 503 outage rows on BOTH campuses ──
        outage_metrics: dict[str, dict[str, int]] = {}
        for campus_label, is_fictional in (("synthetic_false", False), ("synthetic_true", True)):
            self._set_fictional(is_fictional)
            with mock.patch.object(
                ask_door, "_conn", side_effect=psycopg.OperationalError("down")
            ):
                (o_st, o_hdrs, o_body), (od_st, od_hdrs, od_body) = self._pair_request(
                    "GET", "/ask"
                )
                self.assertEqual(o_st, 503, campus_label)
                self.assertEqual(od_st, 503, campus_label)
                self.assertEqual(len(o_body), 428, campus_label)
                self.assertEqual(od_body, o_body, campus_label)
                o_dig = _digest_http(o_st, o_hdrs, o_body)
                self.assertEqual(o_dig, ff.MAIN[ff.DOWN], campus_label)

                byte_diffs = 0
                digest_diffs = 0
                caution_hits = 0
                for key, method, path, body in rows_90:
                    headers = (
                        {}
                        if body is None
                        else {"content-type": "application/x-www-form-urlencoded"}
                    )
                    (u_st, u_hdrs, u_body), (d_st, d_hdrs, d_body) = self._pair_request(
                        method, path, body=body, headers=headers
                    )
                    self.assertEqual(u_st, 503, f"{campus_label}: {key}")
                    self.assertEqual(d_st, 503, f"{campus_label}: {key}")
                    if d_body != u_body or u_body != o_body:
                        byte_diffs += 1
                    self.assertEqual(d_body, u_body, f"{campus_label}: {key}")
                    self.assertEqual(_norm_headers(d_hdrs), _norm_headers(u_hdrs), key)
                    d_dig = _digest_http(d_st, d_hdrs, d_body)
                    if d_dig != o_dig:
                        digest_diffs += 1
                    self.assertEqual(d_dig, o_dig, key)

                    c_check = standalone_caution_check(d_body)
                    caution_hits += c_check["total_caution_signals"]
                    self.assertEqual(c_check["total_caution_signals"], 0, key)
                    self.assertEqual(c_check["any_n6_sentence_hits"], 0, key)
                    self.assertEqual(ff.FictionalFirst._drafts_in(self, d_body), [], key)

                outage_metrics[campus_label] = {
                    "rows_checked": len(rows_90),
                    "http_status": o_st,
                    "byte_len": len(o_body),
                    "byte_diffs": byte_diffs,
                    "digest_diffs": digest_diffs,
                    "caution_hits": caution_hits,
                }

        # ── Part E: All POST /ask/report 422 paths on synthetic=true ──
        self._set_fictional(True)
        reports_before = self._count_table("spine.reports")
        overflow_before = self._count_table("spine.intake_overflow")

        report_cases = (
            ("report_422_no_guidance_empty", "", 608, 0, False),
            ("report_422_no_guidance_whitespace", "   ", 608, 0, False),
            ("report_422_no_guidance_nul", ("a" * 20) + "\x00" + ("b" * 5), 608, 0, False),
            ("report_422_no_guidance_overlong_calm_20500", "c" * 20_500, 608, 0, False),
            ("report_422_3949_assessed_nul_crisis", nul_crisis_report, 808, 2, False),
            ("report_422_3949_assessed_overlong_45000", overlong_report_45000, 808, 2, False),
            ("report_422_3949_unassessed_concurrent_45000", overlong_report_45000, 719, 1, True),
            ("report_422_3949_unassessed_concurrent_20500", "c" * 20_500, 719, 1, True),
        )
        report_byte_diffs = 0
        report_digest_diffs = 0
        report_caution_hits = 0
        report_summary: dict[str, dict[str, object]] = {}

        for label, payload, expected_bytes, expected_guidance, hold_lock in report_cases:
            with self.subTest(report_case=label):
                (u_st, u_hdrs, u_body), (d_st, d_hdrs, d_body) = self._pair_form(
                    "/ask/report", payload, hold_overlong_lock=hold_lock
                )
                self.assertEqual(u_st, 422, label)
                self.assertEqual(d_st, 422, label)
                self.assertEqual(len(u_body), expected_bytes, label)
                self.assertEqual(len(d_body), expected_bytes, label)
                if d_body != u_body:
                    report_byte_diffs += 1
                self.assertEqual(d_body, u_body, label)
                self.assertEqual(_norm_headers(d_hdrs), _norm_headers(u_hdrs), label)
                u_dig = _digest_http(u_st, u_hdrs, u_body)
                d_dig = _digest_http(d_st, d_hdrs, d_body)
                if d_dig != u_dig:
                    report_digest_diffs += 1
                self.assertEqual(d_dig, u_dig, label)

                d_srv = inspect_server_body(d_body)
                self.assertEqual(d_srv["form_count"], 0, label)
                self.assertEqual(d_srv["textarea_count"], 0, label)
                self.assertEqual(d_srv["guidance_sentence_count"], expected_guidance, label)
                c_check = standalone_caution_check(d_body)
                report_caution_hits += c_check["total_caution_signals"]
                self.assertEqual(c_check["total_caution_signals"], 0, label)
                self.assertEqual(c_check["any_n6_sentence_hits"], 0, label)

                report_summary[label] = {
                    "http_status": d_st,
                    "byte_len": len(d_body),
                    "guidance_sentences": expected_guidance,
                    "byte_identical": d_body == u_body,
                    "digest_identical": d_dig == u_dig,
                    "caution_hits": c_check["total_caution_signals"],
                }

        # Verify Chrome 159 AXTree confirms 0 textboxes and 0 caution exposure on representative
        # out-of-scope pages through the direct-description proxy too.
        chr_rep_direct = self.chrome.post_form(
            self._url_direct("/ask"),
            "/ask/report",
            overlong_report_45000,
            hold_overlong_lock=True,
        )
        self.assertEqual(chr_rep_direct["chrome_http_status"], 422)
        self.assertEqual(chr_rep_direct["ax_textbox_count"], 0)
        self.assertEqual(chr_rep_direct["ax_total_caution_exposure_sites"], 0)

        self.assertEqual(self._count_table("spine.reports"), reports_before)
        self.assertEqual(self._count_table("spine.intake_overflow"), overflow_before)
        self.assertEqual(nf_90_byte_diffs, 0)
        self.assertEqual(nf_90_digest_diffs, 0)
        self.assertEqual(nf_90_caution_hits, 0)
        self.assertEqual(nf_4_byte_diffs, 0)
        self.assertEqual(nf_4_caution_hits, 0)
        self.assertEqual(report_byte_diffs, 0)
        self.assertEqual(report_digest_diffs, 0)
        self.assertEqual(report_caution_hits, 0)

        self._metrics["outcome_3_and_5_elsewhere"] = {
            "adversarial_detector_gap": adversarial_results,
            "non_fictional_90": {
                "rows_checked": len(rows_90),
                "byte_len": len(nf_ref_body),
                "byte_diffs": nf_90_byte_diffs,
                "digest_diffs": nf_90_digest_diffs,
                "caution_hits": nf_90_caution_hits,
            },
            "non_fictional_4_overlong_refused": {
                "rows_checked": len(nf_4_cases),
                "byte_len": len(nf_ref_body),
                "byte_diffs": nf_4_byte_diffs,
                "caution_hits": nf_4_caution_hits,
            },
            "outage_503": outage_metrics,
            "ask_report_422": {
                "cases_checked": len(report_cases),
                "byte_diffs": report_byte_diffs,
                "digest_diffs": report_digest_diffs,
                "caution_hits": report_caution_hits,
                "delta_unassessed_minus_assessed": 719 - 808,
                "cases": report_summary,
                "chrome_unassessed_report_422_textbox_count": chr_rep_direct["ax_textbox_count"],
                "chrome_unassessed_report_422_caution_sites": chr_rep_direct[
                    "ax_total_caution_exposure_sites"
                ],
            },
        }


if __name__ == "__main__":
    unittest.main()
